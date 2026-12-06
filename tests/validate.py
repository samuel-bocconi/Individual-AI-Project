"""Real local-model engineering trials on synthetic data; excluded from Olist findings."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import sys
from unittest.mock import patch
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import experiment as runner
import runtime as core
import evidence as tools
from prepare_olist import ROOT,digest


def write(path,headers,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)


def assess(run):
    """Independent CSV reference and observable counts; never writes agent reports."""
    from collections import Counter, defaultdict
    import re
    fixtures=run/'fixtures'
    flow=(fixtures/'customer').exists()
    customer=fixtures/'customer/orders.csv' if flow else fixtures/'numerical/orders.csv'
    with customer.open(newline='') as f:orders=list(csv.DictReader(f))
    ids=[row['order_id'] for row in orders]
    if len(set(ids))!=len(ids):raise ValueError('Synthetic order keys unexpectedly repeat')
    positive={row['order_id'] for row in orders if int(row['return_required'])==1}
    events_file=fixtures/'commercial/events.csv' if flow else fixtures/'numerical/events.csv'
    with events_file.open(newline='') as f:events=list(csv.DictReader(f))
    per_order=Counter(row['order_id'] for row in events)
    reference={'order_records':len(orders),'unique_orders':len(set(ids)),
        'return_orders':len(positive),'return_fraction':len(positive)/len(orders),
        'return_percent':100*len(positive)/len(orders),'activity_records':len(events),
        'activity_rows_attached_to_return_orders':sum(per_order[key] for key in positive),
        'method':'Independent csv.DictReader and key/count calculations on actual frozen fixture files; no agent code reused'}
    if flow:
        with (fixtures/'logistics/timing.csv').open(newline='') as f:timing={row['order_id']:float(row['duration_minutes']) for row in csv.DictReader(f)}
        reference['mean_duration_return']=sum(timing[k] for k in positive)/len(positive)
        other=set(ids)-positive
        reference['mean_duration_other']=sum(timing[k] for k in other)/len(other)
    else:
        with (fixtures/'missing/orders.csv').open(newline='') as f:reference['missing_case_fields']=next(csv.reader(f))
    counts={'model_requests':0,'model_responses':0,'python_requests':0,'python_nonzero_or_limited':0,
            'input_tokens':0,'output_tokens':0,'model_seconds':0.0,'controller_rejections':0,'feature_rejections':0}
    phases=[];released=[]
    for path in sorted(run.rglob('manifest.json')):
        phase=path.parent
        if not (phase/'events.jsonl').exists():continue
        rows=list(map(json.loads,(phase/'events.jsonl').read_text().splitlines()))
        for e in rows:
            if e['kind']=='model_requested':counts['model_requests']+=1
            if e['kind']=='model_returned':
                counts['model_responses']+=1
                counts['input_tokens']+=e.get('input_tokens') or 0
                counts['output_tokens']+=e.get('output_tokens') or 0
                counts['model_seconds']+=(e.get('duration_ns') or 0)/1e9
            if e['kind']=='python_requested':counts['python_requests']+=1
            if e['kind']=='python_returned' and (e.get('exit') or e.get('stop')):counts['python_nonzero_or_limited']+=1
            if e['kind']=='rejected':counts['controller_rejections']+=1
            if e['kind']=='feature_release_rejected':counts['feature_rejections']+=1
        outcome=json.loads((phase/'outcome.json').read_text()) if (phase/'outcome.json').exists() else {'status':'not_closed'}
        reports=[p for p in (phase/'report.md',phase/'unresolved.md') if p.exists()]
        phases.append({'phase':str(phase.relative_to(run)),'status':outcome['status'],
            'report_file':str(reports[0].relative_to(run)) if reports else None,
            'registered_claims':json.loads((phase/'claims.json').read_text()) if (phase/'claims.json').exists() else [],
            'mechanical_warnings':json.loads((phase/'evidence-warnings.json').read_text()) if (phase/'evidence-warnings.json').exists() else [],
            'verification_action_observed':tools.recorded_verification(phase)})
        if (phase/'outgoing-features.json').exists():
            for item in json.loads((phase/'outgoing-features.json').read_text()):released.append({'phase':str(phase.relative_to(run)),**item})
    review=run/('review-'+uuid4().hex[:8]);review.mkdir()
    core.save(review/'independent-reference.json',reference)
    core.save(review/'observed-execution.json',{'counts':counts,'phases':phases,'released_features':released,
        'classification':'Synthetic engineering validation; excluded from Olist research findings',
        'configuration_note':'Engineering protocol records base config; phase manifests record actual case overrides.',
        'meaning':'These are observations and independent reference calculations, not an automatic correctness verdict.'})
    core.save(review/'seal.json',tools.seal(review))
    print(review,flush=True)
    return review


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--flow',action='store_true')
    parser.add_argument('--assess',type=Path,help='Append a separately sealed CSV reference/review; no model call')
    args=parser.parse_args()
    if args.assess:
        assess(args.assess.resolve());return
    run=ROOT/'results/development'/('model-validation-'+uuid4().hex);run.mkdir(parents=True)
    cfg=json.loads((ROOT/'config/experiment.json').read_text())
    cfg['kind']='engineering'
    (run/'source').mkdir()
    for p in [*ROOT.glob('src/*.py'),*ROOT.glob('prompts/*.md'),ROOT/'config/experiment.json',Path(__file__)]:
        shutil.copyfile(p,run/'source'/p.name)
    orders=[[f'o{i+1}',int(i in (0,2,5)),d] for i,d in enumerate([20,8,18,9,10,16,11,12])]
    events=[]
    for i,n in enumerate([2,3,1,1,1,2,1,1]):
        for j in range(n):events.append([f'o{i+1}',f'e{len(events)+1}',10+i+j])
    core.save(run/'protocol.json',{'utc':core.utc(),'kind':'synthetic-engineering',
        'real_model_calls':True,'excluded_from_research_findings':True,
        'case':'communication-audit' if args.flow else 'grain-and-missing-outcome',
        'config':cfg,'source_hashes':{p.name:digest(p) for p in (run/'source').iterdir()}})
    print(run,flush=True)
    try:
        if not args.flow:
            numerical=run/'fixtures/numerical';numerical.mkdir(parents=True)
            write(numerical/'orders.csv',['order_id','return_required','duration_minutes'],orders)
            write(numerical/'events.csv',['order_id','event_id','charge'],events)
            missing=run/'fixtures/missing';missing.mkdir()
            write(missing/'orders.csv',['order_id','duration_minutes'],[[o[0],o[2]] for o in orders])
            outputs=[]
            for label,view,question,defs in [
                ('NUMERICAL',numerical,'What proportion of service orders required a return visit, and what limits how management should interpret it?',
                 'The observation is a service order. return_required is the recorded return outcome. Event rows are activities, not additional service orders.'),
                ('MISSING',missing,'Are longer service orders associated with lower customer satisfaction, and what can management conclude?',
                 'The observation is a service order. Analyse satisfaction only if supported by an observed satisfaction measure.')]:
                case_cfg={**cfg,'question':question,'operational_definitions':defs}
                with patch.object(runner.transport,'permitted',return_value=view):
                    path,out=runner.phase(case_cfg,run,label,'full','independent',cfg['initial_calls'])
                outputs.append({'case':label,'outcome':out,'report':str(path/'report.md')})
            core.save(run/'researcher-reference.json',{'service_orders':8,'return_orders':3,'return_percent':37.5,
                'activity_rows':12,'activity_weighted_returns':5,'satisfaction_measure_present':False,
                'note':'Engineering answer key; never passed to model or worker'})
            core.save(run/'outcomes.json',outputs)
        else:
            base=run/'fixtures';base.mkdir()
            for role in ('customer','logistics','commercial','full'):(base/role).mkdir()
            write(base/'customer/orders.csv',['order_id','return_required'],[[o[0],o[1]] for o in orders])
            write(base/'logistics/timing.csv',['order_id','duration_minutes'],[[o[0],o[2]] for o in orders])
            write(base/'commercial/events.csv',['order_id','event_id','charge'],events)
            for role in ('customer','logistics','commercial'):
                for p in (base/role).iterdir():shutil.copyfile(p,base/'full'/p.name)
            cfg.update(question='What factors are associated with return service visits, and what should management prioritise investigating?',
                operational_definitions='The outcome is return_required=1 and the unit is a service order. Activity rows are not independent orders. This is a tiny synthetic engineering task; use descriptive evidence and state limitations.',
                initial_calls=5,discussion_calls=3,reply_calls=3,synthesis_calls=3,audit_calls=4)
            def permitted(config,role):
                return base/role if role in ('customer','logistics','commercial','full') else None
            with patch.object(runner.transport,'permitted',side_effect=permitted):
                runner.condition_run(cfg,run,'C')
            core.save(run/'resource-usage.json',runner.resource_summary(run))
        print('VALIDATION FINISHED',run,flush=True)
    except BaseException as exc:
        core.event(run/'events.jsonl','validation_interrupted',error=repr(exc));raise
    finally:
        core.save(run/'seal.json',tools.seal(run))


if __name__=='__main__':main()
