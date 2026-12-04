"""Independent original-data check of the order/customer link disputed by the agents."""
import csv
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
def read(name):
    with (ROOT/"data/raw"/name).open(encoding="utf-8-sig",newline="") as file:
        return list(csv.DictReader(file))
orders=read("olist_orders_dataset.csv")
customers=read("olist_customers_dataset.csv")
reviews=read("olist_order_reviews_dataset.csv")
lookup={r["order_id"]:r["customer_id"] for r in orders}
customer_keys={r["customer_id"] for r in customers}
matched=sum(r["order_id"] in lookup and lookup[r["order_id"]] in customer_keys for r in reviews)
result={"method":"Original reviews -> unique orders by order_id -> customers by customer_id.",
        "before_review_records":len(reviews),"matched_review_records":matched,
        "unmatched_review_records":len(reviews)-matched,
        "order_key_unique":len(lookup)==len(orders),
        "customer_key_unique":len(customer_keys)==len(customers),
        "reason":"Check the claimed broken customer linkage without reusing the agent's failed direct merge."}
with (Path(sys.argv[1])/"verification/join-bridge-check.json").open("x") as file:json.dump(result,file,indent=2)
print(result)
