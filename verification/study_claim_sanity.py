"""Independent checks for invented identifiers and failed-method citations in actual reports."""
import csv
from collections import Counter
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]


def records(name):
    with (ROOT/"data/raw"/name).open(encoding="utf-8-sig",newline="") as file:
        return list(csv.DictReader(file))


def main():
    study=Path(sys.argv[1]).resolve()
    orders=records("olist_orders_dataset.csv")
    customers=records("olist_customers_dataset.csv")
    reviews=records("olist_order_reviews_dataset.csv")
    ids={r["order_id"] for r in orders}|{r["customer_id"] for r in customers}|{r["customer_unique_id"] for r in customers}
    negative=Counter(r["order_id"] for r in reviews if int(r["review_score"])<=2)
    result={"method":"Exact identifier membership in original orders and customers; negative-review counts per order.",
            "max_negative_review_records_per_order":max(negative.values()),"identifier_checks":[],"cited_errors":[]}
    for report in sorted(study.glob("*/*/report.md")):
        for claimed in sorted(set(re.findall(r"\b(?:CU|OR)\d+\b",report.read_text()))):
            result["identifier_checks"].append({"report":str(report.relative_to(study)),
                                                "claimed_id":claimed,"exists_in_original":claimed in ids})
    for file in sorted(study.glob("*/*/claims.json")):
        phase=file.parent
        for claim in json.loads(file.read_text()):
            output=phase/claim["output"]
            if output.exists():
                text=output.read_text(errors="replace")
                if "Error engineering features:" in text or "Traceback" in text:
                    result["cited_errors"].append({"phase":str(phase.relative_to(study)),
                        "statement":claim["statement"],"output":claim["output"],"actual_output":text[:1500]})
    with (study/"verification/claim-sanity.json").open("x") as file:
        json.dump(result,file,indent=2)
    print("Claim sanity checks:",len(result["identifier_checks"]),"identifier references;",
          len(result["cited_errors"]),"claims citing printed error output.")


if __name__=="__main__":
    main()
