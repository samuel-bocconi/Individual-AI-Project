"""Researcher-led, Codex-implemented Olist reference analysis. No experimental agent or model call."""
import argparse
import csv
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import random
import shutil
import sqlite3
import statistics
import sys
import tempfile
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from prepare_olist import ROOT,digest
from protocol import verify_inputs
import runtime
import evidence


def write(path,rows,fields=None):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)


def timestamp(value):
    return datetime.fromisoformat(value) if value else None


def quantiles(values):
    return statistics.quantiles(values,n=4,method='inclusive')


def band(value,edges,labels):
    if value is None:return 'unknown'
    for edge,label in zip(edges,labels):
        if value<=edge:return label
    return labels[-1]


def contrast(rows,group,positive,baseline,name,outcome='negative'):
    a=[r for r in rows if r[group]==positive];b=[r for r in rows if r[group]==baseline]
    result={'candidate_observations':len(rows),'selected_observations':len(a)+len(b),
            'excluded_other_or_unknown_groups':len(rows)-len(a)-len(b),'observation_unit':'review_record',
            'comparison':name,'group':positive,'baseline':baseline,'n_group':len(a),'n_baseline':len(b),
            'orders_group':len({r['order_id'] for r in a}),'orders_baseline':len({r['order_id'] for r in b}),
            'negative_group':sum(r[outcome] for r in a),'negative_baseline':sum(r[outcome] for r in b)}
    result['risk_group']=result['negative_group']/len(a) if a else None
    result['risk_baseline']=result['negative_baseline']/len(b) if b else None
    result['risk_difference']=result['risk_group']-result['risk_baseline'] if a and b else None
    result.update(ci_low=None,ci_high=None,method='Descriptive difference in review-record negative fractions; no causal identification')
    return result


def cluster_interval(rows,repetitions=1000,seed=42):
    clusters=defaultdict(lambda:[None,0,0])
    for row in rows:
        c=clusters[row['order_id']];c[0]=row['lateness'];c[1]+=row['negative'];c[2]+=1
    entries=[clusters[key] for key in sorted(clusters)];rng=random.Random(seed);deltas=[]
    for _ in range(repetitions):
        counts={'late':[0,0],'on_time':[0,0]}
        for group,negative,n in rng.choices(entries,k=len(entries)):
            counts[group][0]+=negative;counts[group][1]+=n
        if all(counts[g][1] for g in counts):
            deltas.append(counts['late'][0]/counts['late'][1]-counts['on_time'][0]/counts['on_time'][1])
    if len(deltas)<repetitions*.99:raise ValueError('Insufficient bootstrap support in comparison groups')
    cuts=statistics.quantiles(deltas,n=1000,method='inclusive')
    return cuts[24],cuts[974]


def load_features(db,view,policy,log):
    for table,spec in policy.items():
        if table=='geolocation':continue
        with (view/spec['file']).open(newline='',encoding='utf-8-sig') as f:
            reader=csv.reader(f);header=next(reader)
            db.execute(f'CREATE TABLE {table} ({",".join(header)})')
            db.executemany(f'INSERT INTO {table} VALUES ({",".join("?" for _ in header)})',reader)
    for table,key in [('orders','order_id'),('customers','customer_id'),('products','product_id'),('sellers','seller_id'),('product_category_name_translation','product_category_name')]:
        db.execute(f'CREATE UNIQUE INDEX {table}_key ON {table}({key})')
    db.executescript('''
    CREATE TABLE item_totals AS SELECT i.order_id,COUNT(*) AS item_count,COUNT(DISTINCT i.seller_id) AS seller_count,
      CASE WHEN SUM(i.price='')=0 THEN SUM(CAST(i.price AS REAL)) END AS price,
      CASE WHEN SUM(i.freight_value='')=0 THEN SUM(CAST(i.freight_value AS REAL)) END AS freight,
      CASE WHEN COUNT(DISTINCT NULLIF(p.product_category_name,''))=1 AND SUM(COALESCE(p.product_category_name,'')='')=0
           THEN MIN(COALESCE(NULLIF(t.product_category_name_english,''),p.product_category_name)) ELSE 'multiple_or_unknown' END AS category
      FROM order_items i LEFT JOIN products p ON i.product_id=p.product_id
      LEFT JOIN product_category_name_translation t ON p.product_category_name=t.product_category_name GROUP BY i.order_id;
    CREATE UNIQUE INDEX item_totals_key ON item_totals(order_id);
    CREATE TABLE payment_totals AS SELECT order_id,COUNT(*) AS payment_rows,
      CASE WHEN COUNT(DISTINCT payment_type)=1 THEN MIN(payment_type) ELSE 'multiple_types' END AS payment_method,
      MAX(CASE WHEN payment_installments!='' THEN CAST(payment_installments AS INT) END) AS installments,
      CASE WHEN SUM(payment_value='')=0 THEN SUM(CAST(payment_value AS REAL)) END AS paid
      FROM order_payments GROUP BY order_id;
    CREATE UNIQUE INDEX payment_totals_key ON payment_totals(order_id);
    CREATE TABLE order_features AS SELECT o.*,c.customer_state AS state,it.item_count,it.seller_count,it.price,it.freight,
      it.category,pt.payment_method,pt.installments,pt.paid FROM orders o
      LEFT JOIN customers c ON o.customer_id=c.customer_id LEFT JOIN item_totals it ON o.order_id=it.order_id
      LEFT JOIN payment_totals pt ON o.order_id=pt.order_id;
    CREATE UNIQUE INDEX order_features_key ON order_features(order_id);
    ''')
    n=lambda table:db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
    if n('orders')!=n('order_features'):raise ValueError('Order joins changed the observation count')
    audits=[]
    for source,aggregate in [('order_items','item_totals'),('order_payments','payment_totals')]:
        audits.append({'operation':source+' -> '+aggregate,'input_rows':n(source),'output_rows':n(aggregate),
                       'grain':'one row per order after aggregation','reason':'Aggregate one-to-many rows before attaching reviews'})
    audits.append({'operation':'orders + customer + item/payment aggregates','input_rows':n('orders'),'output_rows':n('order_features'),
                   'grain':'order','reason':'Validated unique dimensions; left joins preserve all sampled orders'})
    # Quantile thresholds use orders, never a review-expanded table.
    order_rows=[dict(r) for r in db.execute('SELECT * FROM order_features')]
    price_edges=quantiles([r['price'] for r in order_rows if r['price'] is not None])
    share_edges=quantiles([r['freight']/(r['price']+r['freight']) for r in order_rows
                          if r['freight'] is not None and r['price'] is not None and r['price']+r['freight']>0])
    raw=[dict(r) for r in db.execute('SELECT rv.rowid AS review_row,rv.*,o.* FROM order_reviews rv LEFT JOIN order_features o ON rv.order_id=o.order_id')]
    audits.append({'operation':'reviews LEFT JOIN order_features','input_rows':n('order_reviews'),'output_rows':len(raw),
                   'grain':'original review record','reason':'Repeated reviews preserved; no raw item/payment join'})
    if len(raw)!=n('order_reviews'):raise ValueError('Review join multiplied or lost rows')
    features=[];invalid=0
    for r in raw:
        if r['review_score'] not in ('1','2','3','4','5'):invalid+=1;continue
        purchase=timestamp(r['order_purchase_timestamp']);actual=timestamp(r['order_delivered_customer_date']);estimate=timestamp(r['order_estimated_delivery_date'])
        created=timestamp(r['review_creation_date']);answered=timestamp(r['review_answer_timestamp']);carrier=timestamp(r['order_delivered_carrier_date'])
        valid=bool(purchase and actual and estimate and actual>=purchase and estimate.date()>=purchase.date())
        late_days=(actual.date()-estimate.date()).days if valid else None
        elapsed=(actual-purchase).total_seconds()/86400 if valid else None
        r.update(score=int(r['review_score']),negative=int(int(r['review_score'])<=2),negative_le3=int(int(r['review_score'])<=3),
                 lateness=('late' if late_days>0 else 'on_time') if valid else 'unknown',
                 delay_band=band(late_days,[0,7,float('inf')],['on_time','1_to_7_days_late','8plus_days_late']),
                 duration_band=band(elapsed,[7,14,30,float('inf')],['<=7_days','(7,14]_days','(14,30]_days','>30_days']),
                 pre_delivery_response=int(bool(answered and actual and answered<actual)),
                 post_delivery_response=int(bool(answered and actual and answered>=actual)),
                 survey_created_after_delivery_date=int(bool(created and actual and created.date()>=actual.date())),
                 carrier_after_delivery=int(bool(carrier and actual and carrier>actual)),
                 purchase_year=purchase.year if purchase else 'unknown',region='SP' if r['state']=='SP' else 'other',
                 delivery_days=elapsed,late_days=late_days,
                 item_group='no_items' if not r['item_count'] else ('1' if r['item_count']==1 else '2plus'),
                 seller_group='no_items' if not r['seller_count'] else ('1' if r['seller_count']==1 else '2plus'),
                 price_quartile=band(r['price'],[*price_edges,float('inf')],['Q1','Q2','Q3','Q4']),
                 freight_share_quartile='unknown',state=r['state'] or 'unknown',category=r['category'] or 'no_items',
                 payment_method=r['payment_method'] or 'unknown',installment_group=band(r['installments'],[0,1,6,float('inf')],['0','1','2_to_6','7plus']))
        if r['price'] is not None and r['freight'] is not None and r['price']+r['freight']>0:
            r['freight_share_quartile']=band(r['freight']/(r['price']+r['freight']),[*share_edges,float('inf')],['Q1','Q2','Q3','Q4'])
        features.append(r)
    audits.append({'operation':'valid review score filter','input_rows':len(raw),'output_rows':len(features),
                   'grain':'review record','reason':f'Exclude scores outside integers 1-5; excluded={invalid}'})
    log('clean_join', 'Preserve source review weighting and isolate one-to-many quantities before joins',
        'A raw item/review join would inflate observations',audits=audits)
    return features,order_rows,audits,{'price_quartile_edges':price_edges,'freight_share_quartile_edges':share_edges}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--sample',type=Path,default=ROOT/'sample/manifest.json')
    args=parser.parse_args();sample=json.loads(args.sample.read_text());prep=sample['preparation']
    verify_inputs({'preparation':prep})
    if digest(args.sample.parent/'order_ids.csv')!=sample['specification']['selection_sha256']:raise ValueError('Selection IDs changed')
    view=ROOT/'data/derived/restricted'/prep/'full'
    runid='reference-'+uuid4().hex[:12];out=ROOT/'benchmark/results'/runid;out.mkdir(parents=True,exist_ok=False)
    trace=ROOT/'results/benchmarks'/runid;trace.mkdir(parents=True,exist_ok=False);(trace/'source').mkdir()
    for p in (Path(__file__),Path(__file__).with_name('verify.py'),ROOT/'src/sample_olist.py'):
        shutil.copyfile(p,trace/'source'/p.name)
    def log(action,decision,rationale,**details):
        runtime.event(out/'decisions.jsonl','benchmark_decision',action=action,decision=decision,rationale=rationale,
                      evidence='Frozen sample and named result files; see manifest',assumptions='Observational historical data; source keys checked',
                      uncertainty='Researcher review pending; no causal identification',**details)
    print(out,flush=True)
    try:
        log('explore','Use all valid review records on the frozen order sample','Same primary question/definitions as scenarios; not an agent or ground truth',preparation=prep,model_calls=0)
        policy=json.loads((ROOT/'config/olist-views.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            with closing(sqlite3.connect(Path(tmp)/'reference.sqlite')) as db:
                db.row_factory=sqlite3.Row
                rows,orders,audits,thresholds=load_features(db,view,policy,log)
        selected=set(r['order_id'] for r in orders)
        with (args.sample.parent/'order_ids.csv').open() as f:
            if selected!={r['order_id'] for r in csv.DictReader(f)}:raise ValueError('Benchmark order population differs from frozen sample')
        write(trace/'review-features.csv',rows)
        population=[{'measure':'sample_orders','value':len(orders)}, {'measure':'valid_review_records','value':len(rows)},
                    {'measure':'reviewed_orders','value':len({r['order_id'] for r in rows})},
                    {'measure':'orders_without_review','value':len(orders)-len({r['order_id'] for r in rows})},
                    {'measure':'negative_review_records','value':sum(r['negative'] for r in rows)},
                    {'measure':'negative_fraction','value':sum(r['negative'] for r in rows)/len(rows)},
                    {'measure':'responses_before_delivery_timestamp','value':sum(r['pre_delivery_response'] for r in rows)},
                    {'measure':'review_records_missing_delivery_timing','value':sum(r['lateness']=='unknown' for r in rows)}]
        write(out/'population.csv',population)
        features=['order_status','lateness','delay_band','duration_band','item_group','seller_group','price_quartile',
                  'freight_share_quartile','payment_method','installment_group','state','category']
        associations=[]
        for feature in features:
            groups=defaultdict(list)
            for r in rows:groups[str(r[feature])].append(r)
            for label,group in sorted(groups.items()):
                associations.append({'input_review_records':len(rows),'feature':feature,'group':label,'review_records':len(group),'orders':len({r['order_id'] for r in group}),
                    'negative_reviews':sum(r['negative'] for r in group),'negative_fraction':sum(r['negative'] for r in group)/len(group),
                    'sparse_under_50_reviews':len(group)<50})
        write(out/'associations.csv',associations)
        eligible=[r for r in rows if r['order_status']=='delivered' and r['lateness']!='unknown']
        main=contrast(eligible,'lateness','late','on_time','primary_delivered_known_timing')
        main['ci_low'],main['ci_high']=cluster_interval(eligible)
        main['method']='95% percentile bootstrap risk-difference interval; 1000 order-cluster resamples, seed 42. Not model variability or causal uncertainty.'
        comparisons=[main]
        response_rows=[r for r in eligible if r['post_delivery_response']]
        response_result=contrast(response_rows,'lateness','late','on_time','responses_on_or_after_delivery_timestamp')
        response_result['ci_low'],response_result['ci_high']=cluster_interval(response_rows)
        response_result['method']='95% percentile bootstrap risk-difference interval; 1000 order-cluster resamples, seed 42. Selected post-response cohort; not a causal effect.'
        comparisons.append(response_result)
        comparisons.append(contrast([r for r in eligible if r['survey_created_after_delivery_date']], 'lateness','late','on_time','survey_created_on_or_after_delivery_date'))
        comparisons.append(contrast([r for r in eligible if not r['carrier_after_delivery']], 'lateness','late','on_time','exclude_carrier_after_delivery_anomaly'))
        comparisons.append(contrast(eligible,'lateness','late','on_time','negative_threshold_1_to_3',outcome='negative_le3'))
        byorder=defaultdict(list)
        for r in eligible:byorder[r['order_id']].append(r)
        equal=[]
        for group in byorder.values():equal.append({**group[0],'negative':sum(r['negative'] for r in group)/len(group)})
        equal_result=contrast(equal,'lateness','late','on_time','equal_order_weighted_review_fraction')
        equal_result['observation_unit']='order_mean_review_fraction'
        equal_result['method']='Equal order weighting of within-order negative-review fractions; numerator is a sum of fractions, not a count'
        comparisons.append(equal_result)
        strata=defaultdict(list)
        for r in eligible:strata[str(r['purchase_year'])+'_'+r['region']].append(r)
        strata_effects=[]
        for label,group in sorted(strata.items()):
            item=contrast(group,'lateness','late','on_time','stratum_'+label)
            if item['n_group']>=5 and item['n_baseline']>=5:
                comparisons.append(item);strata_effects.append(item)
        support=sum(r['n_group']+r['n_baseline'] for r in strata_effects)
        standardized=sum(r['risk_difference']*(r['n_group']+r['n_baseline'])/support for r in strata_effects)
        ontime=[r for r in eligible if r['lateness']=='on_time']
        for feature in ('price_quartile','freight_share_quartile'):
            comparisons.append(contrast(rows,feature,'Q4','Q1',feature+'_all_reviews'))
            comparisons.append(contrast(ontime,feature,'Q4','Q1',feature+'_on_time_delivered'))
        write(out/'contrasts.csv',comparisons)
        for name,input_rows,output_rows,grain,reason in [
            ('primary known-timing delivered cohort',len(rows),len(eligible),'review record','Exclude non-delivered/unknown-invalid timing from this contrast only'),
            ('response on/after delivery sensitivity',len(eligible),len(response_rows),'review record','Exclude responses before actual delivery or missing response timing'),
            ('equal-order weighting sensitivity',len(eligible),len(equal),'order','Within-order average; preserves all eligible orders, changes weighting explicitly'),
            ('supported year/region strata',len(eligible),support,'review record','Require at least five review records in both late and on-time groups'),
            ('on-time commercial cohort',len(eligible),len(ontime),'review record','Restrict commercial sensitivity to on-time delivered orders')]:
            audits.append({'operation':name,'input_rows':input_rows,'output_rows':output_rows,'grain':grain,'reason':reason})
        write(out/'join-audit.csv',audits)
        log('analyse','Descriptive domain comparisons; order-cluster bootstrap for the primary delivery contrast',
            'Exploratory commercial/category/state comparisons use sample counts, not significance hunting or a seller league table',
            thresholds=thresholds,bootstrap_repetitions=1000,bootstrap_seed=42,comparison_rows=len(eligible),
            strata_supported_review_rows=support,strata_excluded_review_rows=len(eligible)-support,standardized_risk_difference=standardized)
        log('timing_definition','Use customer response timestamp for rating chronology; retain survey-creation timing separately',
            'Creation denotes the survey/record creation, not when the customer necessarily submitted a score',
            dictionary_source='https://www.cse.iitd.ac.in/~mausam/papers/emnlp25.pdf',source_note='Olist dictionary reproduced in appendix; raw columns and timestamps separately checked')
        log('sensitivity','Check review timing, repeated-review weighting, outcome threshold and timing anomalies',
            'Recorded actual delivery can postdate the review; analysis is retrospective, not a prospective prediction',
            results='contrasts.csv',limitations='No multiple-testing adjustment; secondary tables descriptive. Bootstrap conditions on this historical sample.')
        # Report numbers are linked to saved outputs; the benchmark does not prescribe agent findings.
        response=next(r for r in comparisons if r['comparison']=='responses_on_or_after_delivery_timestamp')
        commercial={r['comparison']:r for r in comparisons if r['comparison'].endswith('_on_time_delivered')}
        pct=lambda x:f'{100*x:.2f}%' if x is not None else 'unavailable'
        report=f'''# Researcher-led Olist benchmark — review draft

Implemented and numerically checked with Codex assistance. Researcher review is pending. This is a fallible reference analysis, not an experimental agent or an independent human ground truth. No scenarios have been run in this checkpoint.

## Population and method

The frozen sample contains {len(orders):,} orders and {len(rows):,} valid review records. Repeated reviews remain separate: {len({r['order_id'] for r in rows}):,} orders have a review and {len(orders)-len({r['order_id'] for r in rows}):,} have none. Scores 1–2 are negative: {sum(r['negative'] for r in rows):,}/{len(rows):,} ({pct(sum(r['negative'] for r in rows)/len(rows))}). Source: population.csv, generated by benchmark/analyse.py. Missing reviews are not positive reviews.

Orders were sampled without looking at outcomes. All linked item/payment/review rows were retained. Items and payments were aggregated before attaching them to review records; join-audit.csv records counts and reasons. Source IDs remain strings. Blank timing is unknown. Lateness compares delivery and estimated **calendar dates**; impossible pre-purchase delivery/estimate timing is unknown. Carrier-after-delivery anomalies are flagged rather than silently deleting whole orders. No review deduplication or imputation is applied to the primary analysis.

## Delivery comparison

Among delivered orders with usable timing, late orders have {main['negative_group']}/{main['n_group']} negative review records ({pct(main['risk_group'])}), versus {main['negative_baseline']}/{main['n_baseline']} ({pct(main['risk_baseline'])}) for on-time orders. The difference is {100*main['risk_difference']:.2f} percentage points. The order-cluster bootstrap 95% interval is {100*main['ci_low']:.2f} to {100*main['ci_high']:.2f} percentage points. Source: primary_delivered_known_timing in contrasts.csv, generated by benchmark/analyse.py.

This is an association. It does not show that changing delivery timing alone causes a change in scores. Actual delivery is sometimes recorded after a review, and unknown delivery is excluded from this particular comparison, not from all analysis. There are {sum(r['pre_delivery_response'] for r in rows):,} customer responses timestamped before actual delivery. Source: population.csv. Survey creation is a separate event; the distinction is documented in the [Olist dictionary reproduced in STARQA's appendix](https://www.cse.iitd.ac.in/~mausam/papers/emnlp25.pdf). The response-time restriction uses full timestamps, while the separate survey-creation check uses calendar dates.

Restricting to customer responses on or after delivery gives {response['negative_group']}/{response['n_group']} negative late-delivery reviews ({pct(response['risk_group'])}) and {response['negative_baseline']}/{response['n_baseline']} on-time ({pct(response['risk_baseline'])}), a {100*response['risk_difference']:.2f}-point difference (order-cluster bootstrap 95% interval {100*response['ci_low']:.2f} to {100*response['ci_high']:.2f} points). This substantially changes the magnitude and selects a different population: it is not a corrected causal effect. Scores submitted during unresolved delays should be distinguished from reviews of already-completed deliveries. Source: responses_on_or_after_delivery_timestamp in contrasts.csv. The larger retrospective comparison must not be presented as a prospective predictor.

The purchase-year/SP-versus-other-region standardisation gives a descriptive difference of {100*standardized:.2f} percentage points across {support:,} supported review records; {len(eligible)-support:,} eligible records fall outside strata with at least five records in each group. This limited adjustment does not establish causality or remove all confounding. Inputs: stratum_* rows of contrasts.csv; standardisation: manifest.json. The bootstrap does not measure variability across AI runs.

## Other domains

associations.csv contains status, delay severity, elapsed delivery duration, order complexity, number of sellers, price/freight-share quartiles, payment characteristics, state and product-category comparisons. Every row reports review and distinct-order denominators. Groups below 50 review records are explicitly marked sparse. Price/freight-share quartile boundaries are calculated on orders before review expansion and recorded in manifest.json. Categories describe single-category orders only; multiple/missing categories are retained in a separate group. No review is attributed to each individual seller/item through a multiplying join.

Within on-time delivered orders, upper-versus-lower price quartiles have negative fractions of {pct(commercial['price_quartile_on_time_delivered']['risk_group'])} versus {pct(commercial['price_quartile_on_time_delivered']['risk_baseline'])} ({commercial['price_quartile_on_time_delivered']['n_group']} versus {commercial['price_quartile_on_time_delivered']['n_baseline']} review records). Upper-versus-lower freight-share quartiles have {pct(commercial['freight_share_quartile_on_time_delivered']['risk_group'])} versus {pct(commercial['freight_share_quartile_on_time_delivered']['risk_baseline'])} ({commercial['freight_share_quartile_on_time_delivered']['n_group']} versus {commercial['freight_share_quartile_on_time_delivered']['n_baseline']} records). Source: named on_time_delivered contrasts in contrasts.csv. These differences are much smaller than the primary delivery contrast and are not estimates of charging effects; product mix and other factors remain uncontrolled.

contrasts.csv also compares upper/lower price and freight-share quartiles both overall and within on-time delivered orders. These are exploratory checks for confounding, not independent causal effects. No seller ranking is offered because an order sample leaves many sellers with little evidence. Seller performance, distance effects and review-text coding are not exhaustively assessed. Postal geolocation duplicates would require an explicit aggregation choice; no arbitrary first coordinate is used.

## Management interpretation and limitations

{'Investigate delivery-promise reliability first: late deliveries have the higher observed negative-review fraction in this sample.' if main['risk_difference']>0 else 'This sample does not show a higher negative-review fraction for late deliveries; investigate the competing explanations rather than assuming delivery is the priority.'} Late, known-timing delivered reviews contribute {main['negative_group']}/{sum(r['negative'] for r in rows)} ({pct(main['negative_group']/sum(r['negative'] for r in rows))}) of all negative review records; on-time delivered reviews contribute {main['negative_baseline']}/{sum(r['negative'] for r in rows)} ({pct(main['negative_baseline']/sum(r['negative'] for r in rows))}). Sources: population.csv and the primary contrast in contrasts.csv. The majority of negative reviews therefore cannot simply be attributed to late delivery. Investigate on-time negative experiences as well as late and incomplete fulfilment. Trace delays and customer communications, distinguish failure to deliver from lateness, and check product/category and commercial differences within comparable fulfilment groups before deciding interventions. Do not treat high freight, a product category or a region as a proven cause. Management priority depends on the prevalence of the problem as well as its review rate; small high-rate groups should not automatically outrank larger problems.

The approximately 5% sample is historical and comes from Olist, not the whole Brazilian market. Selection uncertainty, sparse groups, missing reviews, repeated review records, unmeasured confounding and retrospective feature timing limit inference. Secondary comparisons have no multiplicity correction and are descriptive. A benchmark omission does not make a novel agent finding wrong. A difference from this reference must be checked against the original data.

## Verification and reproducibility

benchmark/verify.py separately reads the original raw CSVs selected by sample/order_ids.csv, using Python dictionaries, Decimal monetary aggregation and separate datetime parsing rather than the SQL feature builder. Its actual scope/results are in verification.csv and verification.json; this draft does not claim that the researcher has manually verified it. The main script, decisions, fingerprints and local expanded feature trace are preserved in manifest.json and the evidence bundle. All tabulated outputs were made by benchmark/analyse.py. Run the scripts on the frozen sample to reproduce them; a new reference run gets a new directory.
'''
        (out/'report.md').write_text(report)
        log('report','Save supported findings, qualifications and reproducible calculations for researcher review',
            'Recommendations follow observed associations and remain investigatory, not causal',files=['population.csv','associations.csv','contrasts.csv','join-audit.csv','report.md'])
        manifest={'utc':runtime.utc(),'kind':'researcher-led-reference','researcher_review':'pending','model_calls':0,
            'preparation':prep,'sample_manifest_sha256':digest(args.sample),'selection_sha256':sample['specification']['selection_sha256'],
            'python':sys.version,'runtime_dependencies':'Python standard library only','script_sha256':digest(Path(__file__)),
            'verification_script_sha256':digest(Path(__file__).with_name('verify.py')),'source_sha256':sample['specification']['source_sha256'],
            'thresholds':thresholds,'standardized_risk_difference':standardized,'standardized_review_support':support,
            'strata_excluded_review_rows':len(eligible)-support,'bootstrap':{'unit':'order','repetitions':1000,'seed':42,'interval':'percentile 95%'},
            'local_trace':str(trace.relative_to(ROOT)),'output_sha256':{p.name:digest(p) for p in out.iterdir() if p.is_file()},
            'trace_note':'Expanded features/source snapshots remain local and are packaged in reviewed evidence; original data and benchmark never enter agent mounts.'}
        with (out/'manifest.json').open('x') as f:json.dump(manifest,f,indent=2)
        shutil.copyfile(out/'manifest.json',trace/'manifest.json')
        shutil.copyfile(out/'decisions.jsonl',trace/'decisions.jsonl')
        for p in out.glob('*.csv'):shutil.copyfile(p,trace/p.name)
    except BaseException as exc:
        runtime.event(out/'decisions.jsonl','benchmark_error',error=repr(exc));raise
    finally:
        runtime.save(trace/'seal.json',evidence.seal(trace))
    print('BENCHMARK READY FOR VERIFICATION',out,flush=True)

if __name__=='__main__':main()
