"""Synthetic Docker engineering checks. No Olist analysis and no language-model call."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import evidence as tools
import runtime as core
import protocol as transport
import experiment as experiment
from isolation import PROBE
from prepare_olist import ROOT


def main():
    docker=shutil.which('docker') or '/Applications/Docker.app/Contents/Resources/bin/docker'
    import os
    if sys.platform=='darwin' and 'DOCKER_HOST' not in os.environ:
        os.environ['DOCKER_HOST']='unix://'+str(Path.home()/'.docker/run/docker.sock')
    image=subprocess.check_output([docker,'image','inspect','-f','{{.Id}}','olist-analyst:current'],text=True).strip()
    run=ROOT/'results/development'/('protocol-v2-engineering-'+uuid4().hex)
    run.mkdir(parents=True)
    core.save(run/'protocol.json',{'kind':'synthetic-engineering','utc':core.utc(),'model_calls':0,
        'image':image,'purpose':'Actual Docker boundary, feature release and integration; excluded from research findings'})
    views=run/'fixtures';views.mkdir()
    inputs={'customer':('reviews.csv','order_id,score\no1,1\no2,5\no3,2\n'),
            'logistics':('deliveries.csv','order_id,late\no1,1\no2,0\no3,0\n'),
            'commercial':('prices.csv','order_id,price\no1,30\no2,20\no3,10\n')}
    for role,(name,text) in inputs.items():
        (views/role).mkdir();(views/role/name).write_text(text)
    (views/'full').mkdir()
    for name,text in inputs.values():(views/'full'/name).write_text(text)
    incoming=run/'incoming';incoming.mkdir();(incoming/'allowed.txt').write_text('engineering marker')
    observations=[]
    try:
        for role in (*inputs,'full'):
            view=views/role
            phase=run/role;phase.mkdir();export=phase/'export';export.mkdir();export.chmod(0o777)
            headers={entry['file']:entry['columns'] for entry in tools.inventory(view)}
            spec={'headers':headers,'forbidden':[str(views),str(ROOT/'data/raw'),str(ROOT/'.git'),'/var/run/docker.sock']}
            code=PROBE.replace('spec = json.load(sys.stdin)','spec = '+repr(spec))
            code+="\nassert Path('/evidence/allowed.txt').read_text() == 'engineering marker'\n"
            code+="try:\n Path('/evidence/forbidden').write_text('x')\nexcept OSError:\n pass\nelse:\n raise AssertionError('evidence writable')\n"
            if role=='customer':
                code+="import pandas as pd\nd=pd.read_csv('/data/reviews.csv',dtype={'order_id':str});d['negative']=(d.score<=2).astype(int);d[['order_id','negative']].to_csv('/exports/features.csv',index=False)\n"
            elif role=='logistics':
                code+="import pandas as pd\nd=pd.read_csv('/data/deliveries.csv',dtype={'order_id':str});d.to_csv('/exports/features.csv',index=False)\n"
            stem=phase/'step-01';stem.with_suffix('.py').write_text(code)
            name='v2-probe-'+uuid4().hex
            command=experiment.launch(docker,image,view,incoming,export,code,name)
            result=core.execute(command,docker,name,stem,timeout=60)
            assert result['exit']==0 and not result['stop'],(role,result,stem.with_suffix('.stderr').read_text())
            released=tools.collect_features(export,phase,stem.name,tools.allowed_order_ids(view,incoming))
            for meta in released:shutil.copyfile(phase/meta['file'],incoming/(role+'--'+meta['file']))
            observations.append({'role':role,'execution':result,'released':released})
        # An empty-data synthesis worker can join only the explicitly released features.
        empty=run/'empty-data';empty.mkdir()
        code="""import pandas as pd
from pathlib import Path
assert not list(Path('/data').iterdir())
assert not Path('/evidence/later.csv').exists()
a=load_table('table_001')
b=load_table('table_002')
try:
 load_table('not_delivered')
except ValueError:
 pass
else:
 raise AssertionError('Unknown table ID accepted')
d=a.merge(b,on='order_id',validate='one_to_one')
assert len(d)==3
assert d.loc[d.late==1,'negative'].mean()==1
assert d.loc[d.late==0,'negative'].mean()==0.5
# Engineering test only: emulate a published outcome table containing positives alone.
incomplete=a.loc[a.negative==1].merge(b,on='order_id',validate='one_to_one')
assert len(incomplete)==2 and not (incomplete.negative==0).any()
print('MISSING_COMPARISON: no negative=0 group; between-group association unsupported')
print('synthetic integration: passed; 3 orders; source CSVs unavailable to synthesis worker')
"""
        stem=run/'integration';stem.with_suffix('.py').write_text(code);name='v2-integration-'+uuid4().hex
        integration_export=run/'integration-export';integration_export.mkdir();integration_export.chmod(0o777)
        tables=[{'table_id':'table_001','file':'customer--step-01--features.csv'},
                {'table_id':'table_002','file':'logistics--step-01--features.csv'}]
        received=run/'received';received.mkdir()
        snapshot=run/'integration-evidence'
        hashes=tools.snapshot_evidence(incoming,received,tables,snapshot)
        core.save(stem.with_suffix('.evidence.json'),{'directory':snapshot.name,'sha256':hashes})
        program=tools.worker_program(code,tables)
        stem.with_suffix('.executed.py').write_text(program)
        result=core.execute(experiment.launch(docker,image,empty,snapshot,integration_export,program,name),docker,name,stem)
        assert result['exit']==0 and not result['stop'],stem.with_suffix('.stderr').read_text()
        diagnostics=[json.loads(line.split(':',1)[1]) for line in stem.with_suffix('.stdout').read_text().splitlines() if line.startswith('COVERAGE_JOIN_RESULT:')]
        assert any(row.get('right_order_ids_absent_after_join')==1 and row['low_cardinality_columns']['negative']['nonmissing_value_counts']=={'1':2} for row in diagnostics)
        (incoming/'later.csv').write_text('order_id,extra\no1,9\n')
        exact=tools.replay_evidence({'origin_phase':str(run),'script_path':str(stem.with_suffix('.py'))})
        replay_stem=run/'replay';replay_stem.with_suffix('.py').write_text(program)
        replay_name='v2-replay-'+uuid4().hex
        replay=core.execute(experiment.launch(docker,image,empty,exact,integration_export,program,replay_name),docker,replay_name,replay_stem)
        assert replay['exit']==0 and not replay['stop'],replay_stem.with_suffix('.stderr').read_text()
        core.save(run/'checks.json',{'boundary_probes':observations,'integration':result,'snapshot_replay':replay,'model_calls':0,'status':'passed'})
        print(run)
        print('Four actual launcher boundaries and restricted feature integration, load_table and fixed-snapshot replay passed; zero model calls')
    except BaseException as exc:
        core.event(run/'events.jsonl','engineering_failure',error=repr(exc))
        raise
    finally:
        core.save(run/'seal.json',tools.seal(run))


if __name__=='__main__':main()
