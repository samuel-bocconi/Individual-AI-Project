"""Known-answer reference checks: cardinality, response chronology and order clustering."""
import csv
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'benchmark'))
import analyse
import verify

class BenchmarkTests(unittest.TestCase):
    def test_cluster_bootstrap_preserves_within_order_reviews(self):
        rows=[]
        for i in range(10):
            for negative in ((1,0) if i<5 else (0,0)):
                rows.append({'order_id':str(i),'lateness':'late' if i<5 else 'on_time','negative':negative})
        self.assertEqual((.5,.5),analyse.cluster_interval(rows))
        self.assertEqual((.5,.5),verify.interval(rows))
        only_late=[r for r in rows if r['lateness']=='late']
        self.assertIsNone(analyse.contrast(only_late,'lateness','late','on_time','missing')['risk_difference'])
        with self.assertRaises(ValueError):analyse.cluster_interval(only_late)

    def test_repeated_items_and_reviews_do_not_multiply_and_timestamps_differ(self):
        with tempfile.TemporaryDirectory() as tmp:
            view=Path(tmp);policy=json.loads((ROOT/'config/olist-views.json').read_text());tables={t:[] for t in policy}
            for i in (1,2):
                tables['orders'].append(dict(order_id=f'o{i}',customer_id=f'c{i}',order_status='delivered',order_purchase_timestamp='2018-01-01 10:00:00',
                    order_delivered_customer_date='2018-01-03 12:00:00' if i==1 else '2018-01-02 12:00:00',
                    order_delivered_carrier_date='2018-01-01 13:00:00',order_estimated_delivery_date='2018-01-02 00:00:00' if i==1 else '2018-01-05 00:00:00'))
                tables['customers'].append(dict(customer_id=f'c{i}',customer_state='SP'))
                tables['products'].append(dict(product_id=f'p{i}',product_category_name='cat'))
                tables['sellers'].append(dict(seller_id=f's{i}'))
            for j,score,answer in [(1,'1','2018-01-04 10:00:00'),(2,'5','2018-01-03 10:00:00')]:
                tables['order_reviews'].append(dict(order_id='o1',review_id=f'r{j}',review_score=score,review_creation_date='2018-01-02 00:00:00',review_answer_timestamp=answer))
            tables['order_reviews'].append(dict(order_id='o2',review_id='r3',review_score='2',review_creation_date='2018-01-03 00:00:00',review_answer_timestamp='2018-01-03 12:00:00'))
            tables['order_items']=[dict(order_id='o1',order_item_id='1',product_id='p1',seller_id='s1',price='10.00',freight_value='3.00'),
                dict(order_id='o1',order_item_id='2',product_id='p2',seller_id='s1',price='20.00',freight_value='4.00'),
                dict(order_id='o2',order_item_id='1',product_id='p1',seller_id='s2',price='30.00',freight_value='3.00')]
            tables['order_payments']=[dict(order_id='o1',payment_sequential='1',payment_type='credit_card',payment_installments='1',payment_value='20.00'),
                dict(order_id='o1',payment_sequential='2',payment_type='credit_card',payment_installments='2',payment_value='17.00'),
                dict(order_id='o2',payment_sequential='1',payment_type='boleto',payment_installments='1',payment_value='33.00')]
            tables['product_category_name_translation']=[dict(product_category_name='cat',product_category_name_english='category')]
            for table,spec in policy.items():
                with (view/spec['file']).open('w',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=spec['columns'],restval='');w.writeheader();w.writerows(tables[table])
            with closing(sqlite3.connect(':memory:')) as db:
                db.row_factory=sqlite3.Row
                rows,orders,audits,thresholds=analyse.load_features(db,view,policy,lambda *a,**k:None)
            self.assertEqual(3,len(rows));self.assertEqual(2,len(orders))
            first=[r for r in rows if r['order_id']=='o1']
            self.assertTrue(all(r['price']==30 and r['freight']==7 and r['item_count']==2 for r in first))
            self.assertEqual([1,0],[r['post_delivery_response'] for r in first])
            self.assertEqual([0,1],[r['pre_delivery_response'] for r in first])
            self.assertTrue(all(r['survey_created_after_delivery_date']==0 for r in first))
            independent,_,_,_=verify.reconstruct(view,{'o1','o2'},policy)
            self.assertEqual([r['post_delivery_response'] for r in rows],[r['post_delivery_response'] for r in independent])
            self.assertEqual([r['negative'] for r in rows],[r['negative'] for r in independent])
