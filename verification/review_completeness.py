"""Researcher-side independent counts from the original CSVs in the publisher ZIP."""
import argparse
import csv
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def calculate(raw, expected_zip_digest):
    with raw.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest() != expected_zip_digest:
            raise ValueError("ZIP digest differs from the preparation record")
    with ZipFile(raw) as z:
        with z.open("olist_orders_dataset.csv") as f:
            orders = {r["order_id"] for r in csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""))}
        per_order, blanks, empty = Counter(), Counter(), Counter()
        ids = set()
        orders_with_any_text = set()
        total = 0
        with z.open("olist_order_reviews_dataset.csv") as f:
            reader = csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""))
            columns = reader.fieldnames
            for row in reader:
                total += 1
                ids.add(row["review_id"])
                per_order[row["order_id"]] += 1
                if row["review_comment_title"] or row["review_comment_message"]:
                    orders_with_any_text.add(row["order_id"])
                for key in columns:
                    blanks[key] += int(not row[key].strip())
                    empty[key] += int(row[key] == '')
        return {"source":"publisher ZIP / original orders and reviews",
                "review_rows":total,"all_order_ids":len(orders),"reviewed_order_ids":len(per_order),
                "unique_review_ids":len(ids),
                "reviewed_orders_with_no_title_or_message":len(per_order.keys()-orders_with_any_text),"orders_without_reviews":len(orders-per_order.keys()),
                "orders_with_multiple_reviews":sum(n>1 for n in per_order.values()),
                "blank_by_column":dict(blanks), "empty_by_column":dict(empty),
                "percent_empty_by_column":{k:100*n/total for k,n in empty.items()},
                "percent_blank_by_column":{k:100*n/total for k,n in blanks.items()},
                "percent_orders_with_reviews":100*len(orders & per_order.keys())/len(orders)}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile",type=Path)
    args=parser.parse_args()
    digest=json.loads(args.profile.read_text())["archive_sha256"]
    print(json.dumps(calculate(ROOT/"data/raw/olist.zip",digest),indent=2))
