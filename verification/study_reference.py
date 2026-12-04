"""Independent researcher calculations from original CSVs; inaccessible to experimental agents."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from prepare_olist import digest


def read(name):
    with (ROOT/"data/raw"/name).open(encoding="utf-8-sig",newline="") as file:
        return list(csv.DictReader(file))


def timestamp(value):
    return datetime.fromisoformat(value) if value else None


def main():
    study=Path(sys.argv[1]).resolve()
    out=study/"verification"
    out.mkdir(exist_ok=False)
    orders=read("olist_orders_dataset.csv")
    reviews=read("olist_order_reviews_dataset.csv")
    customers={r["customer_id"]:r for r in read("olist_customers_dataset.csv")}
    products={r["product_id"]:r for r in read("olist_products_dataset.csv")}
    items=read("olist_order_items_dataset.csv")
    payments=read("olist_order_payments_dataset.csv")
    by_order={r["order_id"]:r for r in orders}
    if len(by_order)!=len(orders):
        raise ValueError("Orders are not unique")
    item_stats=defaultdict(lambda:{"price":0.0,"freight":0.0,"items":0,"categories":[],"sellers":[]})
    for item in items:
        s=item_stats[item["order_id"]]
        s["price"]+=float(item["price"])
        s["freight"]+=float(item["freight_value"])
        s["items"]+=1
        s["categories"].append(products[item["product_id"]]["product_category_name"] or "(missing)")
        s["sellers"].append(item["seller_id"])
    payment_totals=defaultdict(float)
    for r in payments:
        payment_totals[r["order_id"]]+=float(r["payment_value"])
    score_counts=Counter(int(r["review_score"]) for r in reviews)
    reviews_per_order=Counter(r["order_id"] for r in reviews)
    stats={
        "orders":len(orders),"review_records":len(reviews),"reviewed_order_ids":len(reviews_per_order),
        "orders_without_reviews":sum(r["order_id"] not in reviews_per_order for r in orders),
        "orders_with_multiple_reviews":sum(n>1 for n in reviews_per_order.values()),
        "review_score_counts":dict(sorted(score_counts.items())),
        "negative_definition":"review_score <= 2; review-record grain",
        "negative_review_records":sum(n for score,n in score_counts.items() if score<=2),
        "negative_review_percent":100*sum(n for score,n in score_counts.items() if score<=2)/len(reviews),
        "script":"verification/study_reference.py",
        "source_sha256":{p.name:digest(p) for p in (ROOT/"data/raw").glob("*.csv")},
        "decisions":["Keep every original review record; do not silently select one review per order.",
                     "Use timestamp and calendar-day lateness as separate definitions.",
                     "Compare negative thresholds 1, 2 and 3 separately for verification.",
                     "One-to-many item/review outputs explicitly retain their weighting.",
                     "Missing delivery timestamps form an unknown group; do not impute on-time delivery."]}
    groups=defaultdict(lambda:[0,0,0.0])
    means=defaultdict(lambda:[0,0.0])
    detail=[]
    for review in reviews:
        order=by_order[review["order_id"]]
        customer=customers[order["customer_id"]]
        delivered=timestamp(order["order_delivered_customer_date"])
        estimate=timestamp(order["order_estimated_delivery_date"])
        purchase=timestamp(order["order_purchase_timestamp"])
        score=int(review["review_score"])
        late="unknown" if not delivered or not estimate else "late" if delivered>estimate else "on_time"
        calendar="unknown" if not delivered or not estimate else "late" if delivered.date()>estimate.date() else "on_time"
        dimensions=[("all","all","review-record"),("late_timestamp",late,"review-record"),
                    ("late_calendar",calendar,"review-record"),
                    ("customer_state",customer["customer_state"],"review-record"),
                    ("order_status",order["order_status"],"review-record")]
        commercial=item_stats.get(order["order_id"])
        if commercial:
            dimensions.extend(("category_item_weighted",cat,"item-review-pair")
                              for cat in commercial["categories"])
            dimensions.extend(("category_distinct_per_review",cat,"review-category")
                              for cat in set(commercial["categories"]))
            dimensions.extend(("seller_item_weighted",seller,"item-review-pair")
                              for seller in commercial["sellers"])
        for threshold in (1,2,3):
            negative=score<=threshold
            for dimension,group,grain in dimensions:
                row=groups[(dimension,group,grain,threshold)]
                row[0]+=1;row[1]+=negative;row[2]+=score
            features={}
            if delivered:
                features["purchase_to_delivery_days"]=(delivered-purchase).total_seconds()/86400
                features["lateness_days"]=(delivered-estimate).total_seconds()/86400
            if commercial:
                features.update(order_item_price=commercial["price"],order_freight=commercial["freight"],
                                items_per_order=commercial["items"])
            if order["order_id"] in payment_totals:
                features["order_payment_value"]=payment_totals[order["order_id"]]
            for metric,value in features.items():
                m=means[(threshold,"negative" if negative else "other",metric)]
                m[0]+=1;m[1]+=value
        detail.append((review["review_id"],order["order_id"],score,late,calendar))
    with (out/"groups.csv").open("x",newline="") as file:
        writer=csv.writer(file)
        writer.writerow(["dimension","group","grain","negative_score_at_most","n","negative_n",
                         "negative_percent","mean_review_score"])
        for key,(n,negative,total) in sorted(groups.items()):
            writer.writerow([*key,n,negative,100*negative/n,total/n])
    with (out/"means.csv").open("x",newline="") as file:
        writer=csv.writer(file);writer.writerow(["negative_score_at_most","outcome","metric","n","mean"])
        for key,(n,total) in sorted(means.items()):
            writer.writerow([*key,n,total/n])
    with (out/"review_delivery.csv").open("x",newline="") as file:
        writer=csv.writer(file)
        writer.writerow(["review_id","order_id","review_score","late_timestamp","late_calendar"])
        writer.writerows(detail)
    (out/"reference.json").write_text(json.dumps(stats,indent=2)+"\n")
    (out/"transformation-ledger.jsonl").write_text(
        json.dumps({"action":"lookup reviews to unique orders","before":len(reviews),"after":len(detail),
                    "reason":"Preserve review-record population while adding delivery attributes."})+"\n"+
        json.dumps({"action":"lookup items to unique products","before":len(items),"after":len(items),
                    "reason":"Retain every item; preserve missing category as an explicit group."})+"\n")
    assert all(digest(ROOT/"data/raw"/name)==value for name,value in stats["source_sha256"].items())
    print(out)


if __name__=="__main__":
    main()
