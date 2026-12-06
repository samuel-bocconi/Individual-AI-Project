"""Check benchmark outputs against original Olist CSVs, not its derived feature matrix or SQL."""
import argparse
from collections import Counter,defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import json
import math
import hashlib
from pathlib import Path
import random
import shutil
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from prepare_olist import ROOT,digest
import evidence,runtime


def read(path):
    with path.open(newline='',encoding='utf-8-sig') as f:yield from csv.DictReader(f)


def date(value):
    return datetime.strptime(value,'%Y-%m-%d %H:%M:%S') if value else None


def q(values):
    data=sorted(values);out=[]
    for p in (.25,.5,.75):
        x=(len(data)-1)*p;i=int(x);out.append(data[i]+(data[min(i+1,len(data)-1)]-data[i])*(x-i))
    return out


def label(value,cuts,names):
    if value is None:return 'unknown'
    for index,edge in enumerate(cuts):
        if value<=edge:return names[index]
    return names[-1]


def reconstruct(raw,ids,policy):
    source=lambda table:read(raw/policy[table]['file'])
    orders={r['order_id']:r for r in source('orders') if r['order_id'] in ids}
    customerids={r['customer_id'] for r in orders.values()}
    customers={r['customer_id']:r for r in source('customers') if r['customer_id'] in customerids}
    items=defaultdict(list);payments=defaultdict(list)
    for r in source('order_items'):
        if r['order_id'] in ids:items[r['order_id']].append(r)
    for r in source('order_payments'):
        if r['order_id'] in ids:payments[r['order_id']].append(r)
    products={r['product_id']:r['product_category_name'] for r in source('products')}
    translations={r['product_category_name']:r['product_category_name_english'] for r in source('product_category_name_translation')}
    features={}
    for key,order in orders.items():
        group=items[key];pay=payments[key]
        total=lambda col:float(sum(Decimal(r[col]) for r in group)) if group and all(r[col] for r in group) else None
        price=total('price');freight=total('freight_value')
        cats=[products.get(r['product_id'],'') for r in group]
        category=(translations.get(cats[0],cats[0]) if cats and all(cats) and len(set(cats))==1 else ('multiple_or_unknown' if group else 'no_items'))
        installment=max((int(r['payment_installments']) for r in pay if r['payment_installments']),default=None)
        types={r['payment_type'] for r in pay}
        p=date(order['order_purchase_timestamp']);a=date(order['order_delivered_customer_date']);e=date(order['order_estimated_delivery_date']);carrier=date(order['order_delivered_carrier_date'])
        valid=p is not None and a is not None and e is not None and (a-p).total_seconds()>=0 and e.date()>=p.date()
        days=(a.date()-e.date()).days if valid else None;elapsed=(a-p).total_seconds()/86400 if valid else None
        state=customers.get(order['customer_id'],{}).get('customer_state') or 'unknown'
        features[key]={'order_id':key,'order_status':order['order_status'],'price':price,'freight':freight,
            'lateness':'unknown' if days is None else ('late' if days>0 else 'on_time'),
            'delay_band':label(days,[0,7,float('inf')],['on_time','1_to_7_days_late','8plus_days_late']),
            'duration_band':label(elapsed,[7,14,30,float('inf')],['<=7_days','(7,14]_days','(14,30]_days','>30_days']),
            'item_group':'no_items' if not group else ('1' if len(group)==1 else '2plus'),
            'seller_group':'no_items' if not group else ('1' if len({r['seller_id'] for r in group})==1 else '2plus'),
            'state':state,'region':'SP' if state=='SP' else 'other','purchase_year':p.year if p else 'unknown',
            'category':category,'payment_method':next(iter(types)) if len(types)==1 else ('multiple_types' if types else 'unknown'),
            'installment_group':label(installment,[0,1,6,float('inf')],['0','1','2_to_6','7plus']),
            'carrier_after_delivery':int(bool(carrier and a and carrier>a)),'actual':a}
    price_edges=q([r['price'] for r in features.values() if r['price'] is not None])
    share_edges=q([r['freight']/(r['price']+r['freight']) for r in features.values() if r['freight'] is not None and r['price'] is not None and r['price']+r['freight']>0])
    for row in features.values():
        row['price_quartile']=label(row['price'],[*price_edges,float('inf')],['Q1','Q2','Q3','Q4'])
        share=row['freight']/(row['price']+row['freight']) if row['freight'] is not None and row['price'] is not None and row['price']+row['freight']>0 else None
        row['freight_share_quartile']=label(share,[*share_edges,float('inf')],['Q1','Q2','Q3','Q4'])
    rows=[]
    for review in source('order_reviews'):
        if review['order_id'] not in ids or review['review_score'] not in ('1','2','3','4','5'):continue
        base=features[review['order_id']];created=date(review['review_creation_date']);answered=date(review['review_answer_timestamp']);actual=base['actual']
        rows.append({**base,'negative':int(review['review_score'] in ('1','2')),'negative_le3':int(review['review_score'] in ('1','2','3')),
            'post_delivery_response':int(bool(answered and actual and answered>=actual)),
            'pre_delivery_response':int(bool(answered and actual and answered<actual)),
            'survey_created_after_delivery_date':int(bool(created and actual and created.date()>=actual.date()))})
    return rows,orders,price_edges,share_edges


def interval(rows):
    clusters=defaultdict(lambda:[None,0,0])
    for r in rows:
        c=clusters[r['order_id']];c[0]=r['lateness'];c[1]+=r['negative'];c[2]+=1
    groups=[clusters[key] for key in sorted(clusters)]
    rng=random.Random(42);deltas=[]
    for _ in range(1000):
        multiplicity=Counter(rng.choices(range(len(groups)),k=len(groups)))
        num=defaultdict(int);den=defaultdict(int)
        for i,k in multiplicity.items():
            label,n,d=groups[i];num[label]+=k*n;den[label]+=k*d
        if den['late'] and den['on_time']:deltas.append(num['late']/den['late']-num['on_time']/den['on_time'])
    # Independent interpolation, rather than statistics.quantiles.
    deltas.sort()
    def percentile(p):
        x=(len(deltas)-1)*p;i=int(x)
        return deltas[i]+(deltas[min(i+1,len(deltas)-1)]-deltas[i])*(x-i)
    return percentile(.025),percentile(.975)


def sample_fingerprints(raw,full,ids,policy):
    """Independent ordered-record checks; include repeated geo/review/payment rows."""
    source=lambda t:read(raw/policy[t]['file'])
    orders=[r for r in source('orders') if r['order_id'] in ids]
    customerids={r['customer_id'] for r in orders}
    items=[r for r in source('order_items') if r['order_id'] in ids]
    productids={r['product_id'] for r in items};sellerids={r['seller_id'] for r in items}
    categories={r['product_category_name'] for r in source('products') if r['product_id'] in productids and r['product_category_name']}
    prefixes={r['customer_zip_code_prefix'] for r in source('customers') if r['customer_id'] in customerids}
    prefixes|={r['seller_zip_code_prefix'] for r in source('sellers') if r['seller_id'] in sellerids}
    selections={t:('order_id',ids) for t in ('orders','order_items','order_payments','order_reviews')}
    selections.update(customers=('customer_id',customerids),products=('product_id',productids),sellers=('seller_id',sellerids),
                      product_category_name_translation=('product_category_name',categories),geolocation=('geolocation_zip_code_prefix',prefixes))
    checks=[]
    def fingerprint(rows,columns):
        h=hashlib.sha256();n=0
        for row in rows:
            h.update((json.dumps([row[c] for c in columns],ensure_ascii=False,separators=(',',':'))+'\n').encode());n+=1
        return n,h.hexdigest()
    for table,(key,allowed) in selections.items():
        expected=fingerprint((r for r in source(table) if r[key] in allowed),policy[table]['columns'])
        actual=fingerprint(read(full/policy[table]['file']),policy[table]['columns'])
        for field,index in [('record_count',0),('ordered_cell_fingerprint',1)]:
            checks.append({'claim':'sample:'+table+':'+field,'observed':actual[index],'expected':expected[index],
                           'status':'pass' if actual[index]==expected[index] else 'FAIL',
                           'method':'Independent original-CSV membership extraction and streaming ordered-cell SHA-256; duplicates/order preserved'})
    return checks


def verify(out):
    manifest=json.loads((out/'manifest.json').read_text());sample=json.loads((ROOT/'sample/manifest.json').read_text())
    if manifest['sample_manifest_sha256']!=digest(ROOT/'sample/manifest.json'):raise ValueError('Different sample manifest')
    for name,value in manifest['source_sha256'].items():
        if digest(ROOT/'data/raw'/name)!=value:raise ValueError('Raw source changed: '+name)
    for name,value in manifest['output_sha256'].items():
        if digest(out/name)!=value:raise ValueError('Analysis result changed: '+name)
    if digest(ROOT/'sample/order_ids.csv')!=sample['specification']['selection_sha256']:raise ValueError('Selected IDs changed')
    ids={r['order_id'] for r in read(ROOT/'sample/order_ids.csv')}
    rows,orders,price_edges,share_edges=reconstruct(ROOT/'data/raw',ids,json.loads((ROOT/'config/olist-views.json').read_text()))
    checks=sample_fingerprints(ROOT/'data/raw',ROOT/'data/derived/restricted'/manifest['preparation']/'full',ids,json.loads((ROOT/'config/olist-views.json').read_text()))
    def check(claim,observed,expected,method='Original CSVs, dictionary linkage, Decimal amounts and separate datetime parsing'):
        same=(observed in ('',None) and expected is None)
        if observed not in ('',None) and expected is not None:same=math.isclose(float(observed),float(expected),rel_tol=1e-9,abs_tol=1e-9)
        checks.append({'claim':claim,'observed':observed,'expected':expected,'status':'pass' if same else 'FAIL','method':method})
    counts={'sample_orders':len(orders),'valid_review_records':len(rows),'reviewed_orders':len({r['order_id'] for r in rows}),
            'orders_without_review':len(orders)-len({r['order_id'] for r in rows}),'negative_review_records':sum(r['negative'] for r in rows),
            'negative_fraction':sum(r['negative'] for r in rows)/len(rows),'responses_before_delivery_timestamp':sum(r['pre_delivery_response'] for r in rows),
            'review_records_missing_delivery_timing':sum(r['lateness']=='unknown' for r in rows)}
    for r in read(out/'population.csv'):check('population:'+r['measure'],r['value'],counts[r['measure']])
    for r in read(out/'associations.csv'):
        group=[x for x in rows if str(x[r['feature']])==r['group']]
        expected={'input_review_records':len(rows),'review_records':len(group),'orders':len({x['order_id'] for x in group}),'negative_reviews':sum(x['negative'] for x in group),
                  'negative_fraction':sum(x['negative'] for x in group)/len(group) if group else None}
        for field,value in expected.items():check('association:'+r['feature']+':'+r['group']+':'+field,r[field],value)
    eligible=[r for r in rows if r['order_status']=='delivered' and r['lateness']!='unknown']
    for r in read(out/'contrasts.csv'):
        name=r['comparison'];group='lateness';candidate=eligible;outcome='negative'
        if name=='responses_on_or_after_delivery_timestamp':candidate=[x for x in eligible if x['post_delivery_response']]
        elif name=='survey_created_on_or_after_delivery_date':candidate=[x for x in eligible if x['survey_created_after_delivery_date']]
        elif name=='exclude_carrier_after_delivery_anomaly':candidate=[x for x in eligible if not x['carrier_after_delivery']]
        elif name=='negative_threshold_1_to_3':outcome='negative_le3'
        elif name=='equal_order_weighted_review_fraction':
            byorder=defaultdict(list)
            for x in eligible:byorder[x['order_id']].append(x)
            candidate=[{**g[0],'negative':sum(x['negative'] for x in g)/len(g)} for g in byorder.values()]
        elif name.startswith('stratum_'):
            candidate=[x for x in eligible if str(x['purchase_year'])+'_'+x['region']==name.removeprefix('stratum_')]
        elif name.endswith('_all_reviews') or name.endswith('_on_time_delivered'):
            group='freight_share_quartile' if name.startswith('freight_share') else 'price_quartile'
            candidate=rows if name.endswith('_all_reviews') else [x for x in eligible if x['lateness']=='on_time']
        a=[x for x in candidate if x[group]==r['group']];b=[x for x in candidate if x[group]==r['baseline']]
        neg_a=sum(x[outcome] for x in a);neg_b=sum(x[outcome] for x in b)
        risk_a=neg_a/len(a) if a else None;risk_b=neg_b/len(b) if b else None
        expected={'candidate_observations':len(candidate),'selected_observations':len(a)+len(b),
                  'excluded_other_or_unknown_groups':len(candidate)-len(a)-len(b),'n_group':len(a),'n_baseline':len(b),'orders_group':len({x['order_id'] for x in a}),'orders_baseline':len({x['order_id'] for x in b}),
                  'negative_group':neg_a,'negative_baseline':neg_b,'risk_group':risk_a,'risk_baseline':risk_b,
                  'risk_difference':risk_a-risk_b if a and b else None}
        for field,value in expected.items():check('contrast:'+name+':'+field,r[field],value)
        if name in ('primary_delivered_known_timing','responses_on_or_after_delivery_timestamp'):
            low,high=interval(candidate)
            check(name+':bootstrap_ci_low',r['ci_low'],low,'Separate Counter-weighted order-cluster bootstrap and percentile interpolation; same declared seed/design')
            check(name+':bootstrap_ci_high',r['ci_high'],high,'Separate Counter-weighted order-cluster bootstrap and percentile interpolation; same declared seed/design')
    strata=defaultdict(list)
    for r in eligible:strata[str(r['purchase_year'])+'_'+r['region']].append(r)
    supported=[]
    for g in strata.values():
        a=[r for r in g if r['lateness']=='late'];b=[r for r in g if r['lateness']=='on_time']
        if len(a)>=5 and len(b)>=5:supported.append((len(g),sum(r['negative'] for r in a)/len(a)-sum(r['negative'] for r in b)/len(b)))
    support=sum(n for n,delta in supported)
    check('standardisation:supported_rows',manifest['standardized_review_support'],support)
    check('standardisation:excluded_rows',manifest['strata_excluded_review_rows'],len(eligible)-support)
    check('standardisation:risk_difference',manifest['standardized_risk_difference'],sum(n*delta for n,delta in supported)/support)
    for kind,actual,expected in [('price',manifest['thresholds']['price_quartile_edges'],price_edges),('freight_share',manifest['thresholds']['freight_share_quartile_edges'],share_edges)]:
        for i,(a,b) in enumerate(zip(actual,expected)):check('threshold:'+kind+':'+str(i),a,b)
    with (out/'verification.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(checks[0]));writer.writeheader();writer.writerows(checks)
    failed=sum(r['status']=='FAIL' for r in checks)
    result={'utc':runtime.utc(),'checks':len(checks),'failed':failed,'status':'passed' if not failed else 'FAILED',
            'analysis_manifest_sha256':digest(out/'manifest.json'),'verification_script_sha256':digest(Path(__file__)),
            'verification_csv_sha256':digest(out/'verification.csv'),
            'analysis_planned_verifier_sha256':manifest['verification_script_sha256'],
            'verification_scope_extended_after_analysis':manifest['verification_script_sha256']!=digest(Path(__file__)),'researcher_review':'pending',
            'method':'Separately implemented calculations against original CSVs selected by frozen IDs; no SQL feature-builder functions or expanded feature matrix reused.',
            'limits':'Same Codex assistant authored both implementations and shared definitions. This checks specified numerical outputs and bootstrap computation, not causal identification, completeness of hypotheses or every narrative judgement.'}
    with (out/'verification.json').open('x') as f:json.dump(result,f,indent=2)
    trace=ROOT/manifest['local_trace']/'verification';trace.mkdir()
    for p in [out/'verification.csv',out/'verification.json',Path(__file__)]:shutil.copyfile(p,trace/p.name)
    runtime.save(trace/'seal.json',evidence.seal(trace))
    print(json.dumps(result,indent=2));return failed

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('run',type=Path);args=parser.parse_args()
    sys.exit(1 if verify(args.run.resolve()) else 0)
