"""Recalculate the study's review denominators and spot-check initial analyst features."""
import ast
import csv
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT / 'results/experiments/study-94c2e764b9194829bdc2c65219e783b6'


def read(path):
    with path.open(encoding='utf-8', newline='') as source:
        return list(csv.DictReader(source))


def measure():
    selected = {row['order_id'] for row in read(ROOT / 'sample/order_ids.csv')}
    def sample(name):
        return [r for r in read(ROOT / f'data/raw/olist_{name}_dataset.csv') if r['order_id'] in selected]
    orders = {r['order_id']: r for r in sample('orders')}
    reviews = sample('order_reviews')
    items = Counter(r['order_id'] for r in sample('order_items'))
    payments = Counter(r['order_id'] for r in sample('order_payments'))
    script = (PARENT / 'C/customer.independent/step-09.py').read_text()
    keywords = next(ast.literal_eval(n.value) for n in ast.parse(script).body
                    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                    and n.targets[0].id == 'positive_keywords')
    groups = {}
    timestamp_counts = Counter()
    def tally(label, negative):
        counts = groups.setdefault(label, {'negative': 0, 'reviews': 0})
        counts['negative'] += negative
        counts['reviews'] += 1
    for r in reviews:
        negative = int(r['review_score']) <= 2
        order = orders[r['order_id']]
        tally('all', negative)
        actual = order['order_delivered_customer_date']
        expected = order['order_estimated_delivery_date']
        if order['order_status'] != 'delivered' or not actual or not expected:
            continue
        if negative and actual > expected:
            timestamp_counts['late_by_full_timestamp'] += 1
            timestamp_counts['same_promised_calendar_date'] += actual[:10] == expected[:10]
            timestamp_counts['after_item_expansion'] += max(1, items[r['order_id']])
        group = 'late' if actual[:10] > expected[:10] else 'on_time'
        tally(group, negative)
        if r['review_answer_timestamp'] >= actual:
            tally('answered_after_or_at_delivery/' + group, negative)
        if group == 'on_time' and items[r['order_id']]:
            tally(group + ('/multiple_items' if items[r['order_id']] > 1 else '/single_item'), negative)
    return dict(review_groups=groups, timestamp_counts=dict(timestamp_counts), complete_review_rows=sum(all(r.values()) for r in reviews),
                comments_present=sum(bool(r['review_comment_message']) for r in reviews),
                english_keyword_matches=sum(any(w in r['review_comment_message'] for w in keywords) for r in reviews),
                item_rows=sum(items.values()), item_orders=len(items),
                item_payment_left_join_rows=sum(n * max(1,payments[k]) for k,n in items.items()))


if __name__ == '__main__':
    print(json.dumps(measure(), indent=2))
