"""Outcome-blind, reproducible Olist order sampling and lossless restricted views. No model call."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
from contextlib import closing
from datetime import datetime, timezone

from prepare_olist import ROOT, POLICY, ROLES, digest, validate_archive, project, verify_views, quality

ALGORITHM='olist-order-sample-v1'

def select_ids(ids, fraction=.05, seed=42):
    if len(set(ids))!=len(ids) or not ids or not 0<fraction<=1:
        raise ValueError('Sampling requires unique nonempty order IDs and fraction in (0,1]')
    n=max(1,round(len(ids)*fraction))
    rank=lambda key:(hashlib.sha256(f'{ALGORITHM}|{seed}|{key}'.encode()).hexdigest(),key)
    return sorted(sorted(ids,key=rank)[:n])


def records(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)


def extract(raw, destination, policy, selected):
    """Keep source order, cells and duplicates; select whole linked records, not independent table samples."""
    counts={}
    def keep(table, predicate, reason, collect=True):
        spec=policy[table];source=raw/spec['file'];total=kept=0;output=[]
        with (destination/spec['file']).open('x',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=spec['columns']);writer.writeheader()
            for row in records(source):
                total+=1
                if predicate(row):
                    writer.writerow(row);kept+=1
                    if collect:output.append(row)
        counts[table]={'source_rows':total,'sample_rows':kept,'excluded_rows':total-kept,'reason':reason}
        print(f'{table}: {total} -> {kept}; {reason}',flush=True)
        return output
    orders=keep('orders',lambda r:r['order_id'] in selected,'Selected order IDs; no outcome/status filter')
    customer_ids={r['customer_id'] for r in orders}
    customers=keep('customers',lambda r:r['customer_id'] in customer_ids,'Customers linked by customer_id, not all orders of the same person')
    items=keep('order_items',lambda r:r['order_id'] in selected,'All items belonging to selected orders')
    for table in ('order_reviews','order_payments'):
        keep(table,lambda r:r['order_id'] in selected,'All linked rows; preserve repeated reviews/payments')
    product_ids={x['product_id'] for x in items};seller_ids={x['seller_id'] for x in items}
    products=keep('products',lambda r:r['product_id'] in product_ids,'Products used by selected items')
    sellers=keep('sellers',lambda r:r['seller_id'] in seller_ids,'Sellers used by selected items')
    categories={r['product_category_name'] for r in products if r['product_category_name']}
    keep('product_category_name_translation',lambda r:r['product_category_name'] in categories,'Translations for retained categories; unmatched categories stay in products')
    prefixes={r['customer_zip_code_prefix'] for r in customers}|{r['seller_zip_code_prefix'] for r in sellers}
    keep('geolocation',lambda r:r['geolocation_zip_code_prefix'] in prefixes,'All geolocation rows for retained customer/seller postal prefixes; duplicates preserved',False)
    return counts


def build(root=ROOT, metadata=None, fraction=.05, seed=42):
    root=root.resolve();metadata=metadata or root/'sample'
    raw=root/'data/raw';policy_path=root/'config/olist-views.json'
    policy=json.loads(policy_path.read_text());hashes=validate_archive(raw,policy)
    selected=select_ids([r['order_id'] for r in records(raw/policy['orders']['file'])],fraction,seed)
    ids_text='order_id\r\n'+''.join(key+'\r\n' for key in selected)
    selection_hash=hashlib.sha256(ids_text.encode()).hexdigest()
    specification={'algorithm':ALGORITHM,'fraction':fraction,'seed':seed,'source_sha256':hashes,
                   'policy_sha256':digest(policy_path),'selection_sha256':selection_hash}
    prep='prep-'+hashlib.sha256(json.dumps(specification,sort_keys=True).encode()).hexdigest()[:32]
    path=root/'data/derived/restricted'/prep
    old=json.loads((metadata/'manifest.json').read_text()) if (metadata/'manifest.json').exists() else None
    if old:
        if old['specification']!=specification or digest(metadata/'order_ids.csv')!=selection_hash:
            raise ValueError('Recorded sample differs. Do not overwrite it; choose a fresh metadata folder.')
        if path.exists():
            profile=json.loads((path/'profile.json').read_text())
            if digest(path/'profile.json')!=old['profile_sha256']:raise ValueError('Prepared sample profile changed')
            for name,value in profile['view_sha256'].items():
                if digest(path/name)!=value or (path/name).is_symlink():raise ValueError('Prepared view changed: '+name)
            print('Existing frozen sample verified:',prep);return old
    elif path.exists():raise ValueError('Prepared input exists without selected sample metadata')
    created=old['created_utc'] if old else datetime.now(timezone.utc).isoformat()
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        stage=Path(tmp);filtered=stage/'filtered';filtered.mkdir();views=stage/'views'
        for role in (*ROLES,'full'):(views/role).mkdir(parents=True)
        counts=extract(raw,filtered,policy,set(selected))
        with closing(sqlite3.connect(stage/'profile.sqlite')) as db:
            tables={t:project(t,s,filtered,views,db) for t,s in policy.items()}
            diagnostics=quality(db)
        verify_views(policy,filtered,views)
        if validate_archive(raw,policy)!=hashes:raise ValueError('Original files changed during extraction')
        profile={'kind':'sample','id':prep,'utc':created,'source_sha256':hashes,
                 'archive_sha256':digest(raw/'olist.zip'),'policy_sha256':digest(policy_path),
                 'sampling':specification,'tables':tables,'diagnostics':diagnostics,
                 'view_sha256':{str(p.relative_to(views)):digest(p) for p in sorted(views.glob('*/*.csv'))}}
        (views/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
        manifest={'created_utc':created,'preparation':prep,'specification':specification,
                  'source_orders':counts['orders']['source_rows'],'selected_orders':len(selected),
                  'actual_fraction':len(selected)/counts['orders']['source_rows'],'table_selection':counts,
                  'profile_sha256':digest(views/'profile.json'),'view_sha256':profile['view_sha256'],
                  'source':'Olist Brazilian E-Commerce Public Dataset; original archive validated byte-for-byte',
                  'license':'CC BY-NC-SA 4.0; original data not redistributed here',
                  'script_sha256':digest(Path(__file__)),
                  'rules':'Order-ID hash ranking, no review/status stratification. Linked dimensions and geolocation can exceed 5% of their original tables. No deduplication, imputation or outcome filtering.'}
        if old and manifest!=old:raise ValueError('Regeneration differs from frozen sample metadata')
        views.rename(path)
    if not old:
        metadata.mkdir(parents=True,exist_ok=True)
        with (metadata/'order_ids.csv').open('x',newline='') as f:f.write(ids_text)
        with (metadata/'manifest.json').open('x') as f:json.dump(manifest,f,indent=2)
    print('Sample ready:',prep,flush=True)
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata',type=Path,default=ROOT/'sample')
    args=parser.parse_args();build(metadata=args.metadata)
