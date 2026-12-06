"""Synthetic transport checks; never research findings or model-performance tests."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import evidence as tools
import experiment as runner
import protocol

class SharingTests(unittest.TestCase):
    def test_request_permissions(self):
        for condition in 'ABCD':
            for role in (*protocol.ROLES,'supervisor','auditor','full'):
                for frozen in (False,True):
                    actual=protocol.request_targets(condition,role,'exchange',frozen)
                    expected=[]
                    if frozen and condition=='A' and role=='supervisor':expected=list(protocol.ROLES)
                    if frozen and condition in 'BC' and role in protocol.ROLES:expected=[r for r in protocol.ROLES if r!=role]
                    self.assertEqual(expected,actual)
                    self.assertEqual([],protocol.request_targets(condition,role,'independent',frozen))
                    self.assertEqual([],protocol.request_targets(condition,role,'reply',frozen,True))

    def test_form_keeps_all_fields_required_and_empty_target(self):
        form=runner.schema(['request_evidence','python'],set(),['customer'])
        self.assertEqual(set(form['properties']),set(form['required']))
        self.assertEqual(['','customer'],form['properties']['target']['enum'])
        self.assertIn('request',form['required'])

    def test_reply_sources_do_not_leak_other_roles_or_conditions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);sources=[]
            for condition,role in [('B','customer'),('B','logistics'),('C','customer')]:
                phase=root/condition/(role+'.independent');phase.mkdir(parents=True)
                (phase/'seal.json').write_text('{}');sources.append(phase)
            self.assertEqual([sources[0]],protocol.response_sources(sources[:2],root,'B','customer'))
            with self.assertRaises(ValueError):protocol.response_sources(sources,root,'B','customer')
            (sources[0]/'seal.json').unlink()
            self.assertEqual([],protocol.response_sources(sources[:2],root,'B','customer'))

    def test_wrapper_contains_no_analysis_and_unknown_id_rejected(self):
        program=tools.worker_program("print(load_table('not_delivered'))",[])
        with self.assertRaisesRegex(ValueError,'Unknown delivered'):
            from types import SimpleNamespace
            stub=SimpleNamespace(merge=lambda left,right:None,DataFrame=type('Frame',(),{}))
            with patch.dict(sys.modules,{'pandas':stub}):exec(program,{})
        publication=tools.worker_program("result = 'not_a_dataframe'",[],True)
        self.assertIn('/exports/features.csv',publication)
        self.assertIn('DataFrame named result',publication)

    def test_snapshot_replay_preserves_prior_evidence_and_detects_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            phase=Path(tmp);incoming=phase/'incoming';incoming.mkdir();received=phase/'received';received.mkdir()
            (incoming/'first.csv').write_text('order_id,x\no1,3\n')
            snapshot=phase/'step-01-evidence'
            hashes=tools.snapshot_evidence(incoming,received,[],snapshot)
            (phase/'step-01.evidence.json').write_text(json.dumps({'directory':snapshot.name,'sha256':hashes}))
            origin={'origin_phase':str(phase),'script_path':str(phase/'step-01.py')}
            (received/'later.csv').write_text('order_id,y\no1,7\n')
            self.assertEqual(snapshot,tools.replay_evidence(origin))
            self.assertFalse((snapshot/'later.csv').exists())
            (snapshot/'first.csv').write_text('altered')
            with self.assertRaisesRegex(ValueError,'changed'):tools.replay_evidence(origin)

    def test_request_counters_are_per_condition(self):
        with tempfile.TemporaryDirectory() as tmp:
            study=Path(tmp)
            for condition in ['B','B','C']:
                runner.core.event(study/'evidence-requests.jsonl','evidence_requested',condition=condition)
                runner.core.event(study/'evidence-requests.jsonl','evidence_delivered',condition=condition)
            self.assertEqual(2,protocol.request_count(study,'B'))
            self.assertEqual(1,protocol.request_count(study,'C'))

    def test_unavailable_reply_preserves_actual_reason_without_invented_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            study=Path(tmp);view=study/'view';view.mkdir()
            (view/'orders.csv').write_text('order_id,flag\no1,1\n')
            action={k:'stated engineering explanation' for k in runner.core.FIELDS}
            action.update(action='unresolved',stage='explore',stage_note='Unavailable measure',code='',report='',
                          target='',request='',feature_notes='',claims=[],questions=[],corrections=[])
            cfg={'packet_characters':2000,'question':'Fixture','operational_definitions':'Fixture',
                 'model':'stub','think':False,'options':{}}
            def api(endpoint,body=None):
                if endpoint=='version':return {'version':'stub'}
                self.assertEqual(['publish_table','unresolved'],body['format']['properties']['action']['enum'])
                self.assertNotIn('report',body['format']['properties'])
                self.assertNotIn('request',body['format']['properties'])
                self.assertEqual(set(body['format']['properties']),set(body['format']['required']))
                self.assertIn('DIRECT read access',body['messages'][1]['content'])
                self.assertNotIn('Fixture',body['messages'][1]['content'].split('COMMON DEFINITIONS')[0])
                return {'message':{'content':json.dumps(action)}}
            with patch.object(runner.transport,'permitted',return_value=view), \
                 patch.object(runner.core,'local_runtime',return_value=('docker','image',{})), \
                 patch.object(runner.core,'api',side_effect=api):
                phase,out=runner.phase(cfg,study,'B','customer','evidence_reply_0001',1,
                    message='Requested measure is satisfaction',publication_only=True)
            self.assertEqual('unresolved',out['status'])
            self.assertEqual(action['rationale'],out['reason'])
            self.assertEqual(action,json.loads((phase/'request-declined.json').read_text()))
            self.assertFalse((phase/'unresolved.md').exists())

    def test_multi_case_driver_saves_combined_outcomes_once(self):
        import contextlib
        import io
        import validate_sharing
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'config').mkdir()
            (root/'config/experiment.json').write_text('{}')
            def phase(cfg,study,condition,role,label,*args,**kwargs):
                if condition=='C':
                    self.assertIn('satisfaction',cfg['question'])
                    self.assertNotIn('return service visits',cfg['question'])
                return study/condition/(role+'.'+label),{'status':'offline-stub'}
            with patch.object(validate_sharing,'ROOT',root),patch.object(validate_sharing.runner,'phase',side_effect=phase), \
                 patch.object(sys,'argv',['validate_sharing.py']),contextlib.redirect_stdout(io.StringIO()):
                validate_sharing.main()
            run=next((root/'results/development').iterdir())
            self.assertEqual(['B','C','A'],[item['condition'] for item in json.loads((run/'outcomes.json').read_text())])
            self.assertTrue((run/'seal.json').exists())
            self.assertEqual({'0':10.0,'1':18.0},json.loads((run/'independent-reference.json').read_text())['mean_duration_minutes_by_return'])
