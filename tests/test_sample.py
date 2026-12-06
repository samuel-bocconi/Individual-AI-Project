"""Synthetic sample closure, preservation and release-coverage regression checks."""
import csv
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import evidence
import sample_olist as sample
from prepare_olist import digest

class SampleTests(unittest.TestCase):
    def test_hash_selection_is_reorder_invariant_and_blind(self):
        ids=[f'o{i}' for i in range(100)]
        self.assertEqual(sample.select_ids(ids),sample.select_ids(list(reversed(ids))))
        self.assertEqual(5,len(sample.select_ids(ids)))
        self.assertEqual(100,len(sample.select_ids(ids,1)))
        with self.assertRaises(ValueError):sample.select_ids(['same','same'])

    def test_linked_sample_preserves_multiplicity_and_regenerates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'config').mkdir();raw=root/'data/raw';raw.mkdir(parents=True)
            policy=json.loads((sample.ROOT/'config/olist-views.json').read_text())
            (root/'config/olist-views.json').write_text(json.dumps(policy))
            tables={t:[] for t in policy}
            for i in range(10):
                order=f'o{i}';customer=f'c{i}';product=f'p{i}';seller=f's{i}';prefix=str(i)
                tables['orders'].append(dict(order_id=order,customer_id=customer,order_status='delivered'))
                tables['customers'].append(dict(customer_id=customer,customer_zip_code_prefix=prefix))
                tables['products'].append(dict(product_id=product,product_category_name='cat'))
                tables['sellers'].append(dict(seller_id=seller,seller_zip_code_prefix=prefix))
                for j in (1,2):
                    tables['order_reviews'].append(dict(order_id=order,review_id=f'r{i}',review_score=str(j)))
                    tables['order_items'].append(dict(order_id=order,order_item_id=str(j),product_id=product,seller_id=seller))
                    tables['order_payments'].append(dict(order_id=order,payment_sequential=str(j)))
                    tables['geolocation'].append(dict(geolocation_zip_code_prefix=prefix,geolocation_lat='1'))
            tables['product_category_name_translation']=[dict(product_category_name='cat',product_category_name_english='category')]
            for table,spec in policy.items():
                with (raw/spec['file']).open('w',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=spec['columns'],restval='');w.writeheader();w.writerows(tables[table])
            with zipfile.ZipFile(raw/'olist.zip','w') as archive:
                for spec in policy.values():archive.write(raw/spec['file'],spec['file'])
            hashes={p.name:digest(p) for p in raw.iterdir()}
            m=sample.build(root,fraction=.2)
            self.assertEqual(2,m['selected_orders'])
            for name in ('order_items','order_payments','order_reviews','geolocation'):
                self.assertEqual(4,m['table_selection'][name]['sample_rows'])
            path=root/'data/derived/restricted'/m['preparation']
            self.assertEqual(m,sample.build(root,fraction=.2))
            shutil.move(path,root/'saved-views')
            self.assertEqual(m,sample.build(root,fraction=.2))
            self.assertEqual(hashes,{p.name:digest(p) for p in raw.iterdir()})

    def test_partial_constant_release_warns_without_altering_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);export=root/'export';export.mkdir();run=root/'run';run.mkdir()
            original='order_id,outcome\no1,1\no2,1\n'
            (export/'features.csv').write_text(original)
            item=evidence.collect_features(export,run,'step-01',{'o1','o2','o3'})[0]
            self.assertEqual(1,item['omitted_available_order_ids'])
            self.assertEqual({'1':2},item['column_profiles']['outcome']['value_counts'])
            self.assertEqual(2,len(item['coverage_warnings']))
            self.assertEqual(original,(run/item['file']).read_text())
