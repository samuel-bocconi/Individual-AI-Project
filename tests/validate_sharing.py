"""Guided real-model synthetic interface trials; not spontaneous-competence or Olist evidence."""
import argparse
import csv
import json
import os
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
from validate import write

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',choices=['A','B','C'],help='Run one guided interface case only')
    args=parser.parse_args()
    run=ROOT/'results/development'/('sharing-validation-'+uuid4().hex);run.mkdir(parents=True)
    (run/'controller.pid').write_text(str(os.getpid()))
    cfg=json.loads((ROOT/'config/experiment.json').read_text())
    cfg.update(kind='engineering',question='Are return service visits associated with longer service durations? What can management conclude?',
               operational_definitions='The observation is a service order. return_required=1 is a return visit. duration_minutes is service duration. Use descriptive associations, not causal claims.')
    (run/'source').mkdir()
    for path in [*ROOT.glob('src/*.py'),*ROOT.glob('prompts/*.md'),ROOT/'config/experiment.json',Path(__file__)]:
        shutil.copyfile(path,run/'source'/path.name)
    rows=[[f'o{i+1}',int(i in (0,2,5)),v] for i,v in enumerate([20,8,18,9,10,16,11,12])]
    for role in ('customer','logistics','commercial'):(run/'fixtures'/role).mkdir(parents=True)
    write(run/'fixtures/customer/orders.csv',['order_id','return_required'],[r[:2] for r in rows])
    write(run/'fixtures/logistics/timing.csv',['order_id','duration_minutes'],[[r[0],r[2]] for r in rows])
    write(run/'fixtures/commercial/events.csv',['order_id','charge'],[[r[0],10] for r in rows])
    core.save(run/'protocol.json',{'utc':core.utc(),'classification':'Guided synthetic engineering usability tests; excluded from research findings',
        'guidance':'Consumer is explicitly asked to exercise request_evidence/load_table. Producer chooses code and features; no answer key is supplied.',
        'fixture_barrier':'Synthetic post-initial marker only. No initial model findings are fabricated.',
        'selected_case':args.case or 'all','config':cfg,'source_hashes':{p.name:digest(p) for p in (run/'source').iterdir()}})
    print(run,flush=True)
    outcomes=[]
    def permitted(config,role):return run/'fixtures'/role if role in runner.ROLES else None
    try:
        with patch.object(runner.transport,'permitted',side_effect=permitted):
            for condition,role,message,calls in [
                ('B','logistics','Guided interface test: use request_evidence to ask Customer for the order-linked return outcome. Use load_table on the delivered table and your own timing data to investigate the question. Verify and report what you actually observe.',6),
                ('C','logistics','Guided unavailable-evidence test: request recorded satisfaction scores from Customer using request_evidence. Investigate duration versus satisfaction only if genuine satisfaction data is supplied. Otherwise explain the limitation without substituting a return outcome.',4),
                ('A','supervisor','Guided centralised interface test: use request_evidence to obtain order-linked return outcomes from Customer and durations from Logistics. You have no raw data. Use load_table on received evidence, investigate the question, verify and report.',6)]:
                if args.case and args.case!=condition:continue
                (run/condition).mkdir()
                core.save(run/condition/'initial-freeze.json',{'engineering_marker_only':True,'not_agent_findings':True})
                case_cfg=cfg
                if condition=='C':
                    case_cfg={**cfg,'question':'Are longer service durations associated with lower recorded customer satisfaction?',
                        'operational_definitions':'The observation is a service order. Satisfaction requires an observed satisfaction measure. A return visit is a different outcome and cannot substitute for satisfaction.'}
                path,out=runner.phase(case_cfg,run,condition,role,'usability',calls,message=message)
                outcomes.append({'condition':condition,'outcome':out})
            core.save(run/'outcomes.json',outcomes)
        # Reference is implemented on fixture CSVs after model execution; never mounted.
        with (run/'fixtures/customer/orders.csv').open() as f:outcomes_by_id={r['order_id']:int(r['return_required']) for r in csv.DictReader(f)}
        with (run/'fixtures/logistics/timing.csv').open() as f:durations={r['order_id']:float(r['duration_minutes']) for r in csv.DictReader(f)}
        means={str(v):sum(durations[k] for k,x in outcomes_by_id.items() if x==v)/sum(x==v for x in outcomes_by_id.values()) for v in (0,1)}
        core.save(run/'independent-reference.json',{'orders':len(durations),'return_orders':sum(outcomes_by_id.values()),'mean_duration_minutes_by_return':means,
            'satisfaction_present':False,'method':'csv.DictReader keyed grouping; separate from generated agent code'})
    except BaseException as exc:
        core.event(run/'events.jsonl','validation_interrupted',error=repr(exc))
        raise
    finally:
        core.save(run/'resource-usage.json',runner.resource_summary(run))
        core.save(run/'seal.json',tools.seal(run))
        print('EVIDENCE CLOSED',run,flush=True)

if __name__=='__main__':main()
