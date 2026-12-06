"""Synthetic engineering tests only: routes, provenance, stages and actual transport constraints."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import evidence as tools
import experiment as runner


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def feature(self, content):
        folder = self.root / 'export'; folder.mkdir(exist_ok=True)
        (folder / 'features.csv').write_text(content)
        return folder

    def test_feature_releases_check_grain_keys_and_bounds(self):
        run = self.root / 'run'; run.mkdir()
        folder = self.feature('order_id,feature\no1,3\no2,4\n')
        released = tools.collect_features(folder, run, 'step-01', {'o1', 'o2'})
        self.assertEqual(2, released[0]['rows'])
        self.assertEqual(tools.digest(run / released[0]['file']), released[0]['sha256'])
        for content in ['order_id,x\no1,1\no1,2\n', 'order_id,x\nforged,1\n',
                        'order_id\no1\n', 'order_id,x\no1,' + 'a'*257 + '\n']:
            with self.subTest(content=content[:40]):
                (folder / 'features.csv').write_text(content)
                with self.assertRaises(ValueError):
                    tools.collect_features(folder, run, 'step-02', {'o1', 'o2'})
        (folder / 'features.csv').write_text('order_id,x\no1,1\no2,2\n')
        with self.assertRaisesRegex(ValueError, 'row limit'):
            tools.collect_features(folder, run, 'step-03', {'o1', 'o2'}, max_rows=1)
        with self.assertRaisesRegex(ValueError, 'byte limit'):
            tools.collect_features(folder, run, 'step-04', {'o1', 'o2'}, max_bytes=8)

    def test_full_dataset_sized_keyed_release(self):
        run=self.root/'large';run.mkdir()
        folder=self.root/'export-large';folder.mkdir()
        keys={f'{i:032x}' for i in range(100001)}
        with (folder/'features.csv').open('w',newline='') as stream:
            writer=csv.writer(stream);writer.writerow(['order_id','feature'])
            writer.writerows((key,1) for key in sorted(keys))
        released=tools.collect_features(folder,run,'step-01',keys)
        self.assertEqual(100001,released[0]['rows'])

    def test_feature_symlink_and_extra_file_rejected(self):
        folder = self.root / 'export'; folder.mkdir()
        secret = self.root / 'secret'; secret.write_text('order_id,x\no1,1\n')
        (folder / 'features.csv').symlink_to(secret)
        with self.assertRaisesRegex(ValueError, 'without links'):
            tools.collect_features(folder, self.root, 'step-01', {'o1'})
        (folder / 'features.csv').unlink()
        (folder / 'other.txt').write_text('not a permitted artifact')
        with self.assertRaisesRegex(ValueError, 'no other'):
            tools.collect_features(folder, self.root, 'step-01', {'o1'})

    def test_inventory_counts_csv_records_not_lines_and_only_local_schema(self):
        view = self.root / 'view'; view.mkdir()
        (view / 'reviews.csv').write_text('order_id,comment\no1,"two\nlines"\n')
        info = tools.inventory(view)
        self.assertEqual(1, info[0]['csv_records'])
        self.assertEqual(['order_id', 'comment'], info[0]['columns'])
        self.assertNotIn('other_role', json.dumps(info))

    def test_process_status_is_distinct_from_measurement_and_diagnostics(self):
        status = tools.execution_status({'exit': 0, 'stop': None}, "Error: unhashable type: list", '')
        self.assertEqual(0, status['process_exit'])
        self.assertTrue(status['diagnostics'])
        self.assertIn('not established', status['analytical_validity'])

    def test_report_stage_review_and_correction_structure(self):
        action = {'stage': 'report', 'stage_note': 'Missing outcome', 'action': 'unresolved',
                  'corrections': [], 'workflow_review': []}
        tools.validate_decision(action)  # Incomplete accounting is a report warning, not a blocking quota.
        action['workflow_review'] = [{'stage': s, 'status': 'blocked', 'evidence_reason': 'fixture'} for s in tools.STAGES]
        tools.validate_decision(action)
        action['corrections'] = [{'problem': 'missing fields'}]
        with self.assertRaisesRegex(ValueError, 'Correction entries'):
            tools.validate_decision(action)

    def test_seal_has_no_self_reference_but_includes_nested_seals(self):
        nested = self.root / 'phase'; nested.mkdir(); (nested / 'seal.json').write_text('{}')
        (self.root / 'seal.json').write_text('{}')
        self.assertEqual({'phase/seal.json'}, set(tools.seal(self.root)))

    def exercise(self, condition, inject_reply=False):
        folder = self.root / condition; folder.mkdir()
        calls = []
        def fake(cfg, study, c, role, label, calls_limit, sources=(), message='', clarification=False):
            if label != 'independent':
                self.assertTrue((study / c / 'initial-freeze.json').exists())
            if label == 'audit':
                self.assertTrue((study / c / 'pre-audit-report.json').exists())
            phase = study / c / f'{role}.{label}'; phase.mkdir()
            (phase / 'report.md').write_text('Synthetic routing fixture: ' + role + '.' + label)
            (phase / 'seal.json').write_text('{}')
            if inject_reply and role=='customer' and label in ('position','revision'):
                number=1 if label=='position' else 2
                reply=study/c/f'customer.evidence_reply_{number:04d}';reply.mkdir()
                (reply/'seal.json').write_text('{}')
            calls.append((role, label, [p.name for p in sources]))
            questions = [{'to': 'customer', 'question': 'Check permitted evidence'}] if clarification else []
            return phase, {'status': 'report', 'questions': questions}
        cfg = {'seed': 42, 'initial_calls': 10, 'reply_calls': 4, 'synthesis_calls': 3,
               'discussion_calls': 3, 'audit_calls': 5}
        with patch.object(runner, 'phase', side_effect=fake):
            runner.condition_run(cfg, folder, condition)
        return folder, calls

    def test_a_routes_through_supervisor_and_supplied_features(self):
        folder, calls = self.exercise('A')
        for row in map(json.loads, (folder / 'communications.jsonl').read_text().splitlines()):
            if row['kind'] == 'delivery':
                self.assertTrue(row['recipients'] == ['supervisor'] or row['label'] == 'supervisor clarification')
        clarification = next(c for c in calls if c[1] == 'clarification')
        self.assertIn('supervisor.synthesis', clarification[2])
        self.assertNotIn('logistics.independent', clarification[2])

    def test_b_has_peer_reviewed_synthesis_without_supervisor(self):
        folder, calls = self.exercise('B')
        self.assertFalse(any(c[0] in ('supervisor', 'auditor') for c in calls))
        self.assertEqual(2, sum(c[1] == 'joint-review' for c in calls))
        self.assertEqual(1, sum(c[1] == 'joint-final' for c in calls))
        self.assertEqual((folder/'B/final.md').read_bytes(), (folder/'B/pre-audit.md').read_bytes())

    def test_c_freezes_preliminary_and_revises_after_audit(self):
        folder, calls = self.exercise('C')
        audit = next(c for c in calls if c[1] == 'audit')
        self.assertTrue(any('joint-draft' in s for s in audit[2]))
        self.assertEqual(3, sum(c[1] == 'revision' for c in calls))
        self.assertNotEqual((folder/'C/final.md').read_bytes(), (folder/'C/pre-audit.md').read_bytes())

    def test_d_is_one_full_information_analyst(self):
        _, calls = self.exercise('D')
        self.assertEqual([('full', 'independent', [])], calls)

    def test_new_replies_broadcast_at_barriers_not_mid_round(self):
        for condition in 'BC':
            _,calls=self.exercise(condition,inject_reply=True)
            for role,label,sources in calls:
                if label=='position':self.assertNotIn('customer.evidence_reply_0001',sources)
                if label=='joint-draft':self.assertIn('customer.evidence_reply_0001',sources)
                if label=='revision':self.assertNotIn('customer.evidence_reply_0002',sources)
                if label=='corrected-draft':self.assertIn('customer.evidence_reply_0002',sources)

    def test_feature_packet_keeps_origin_and_rejects_tampering(self):
        source = self.root / 'customer.independent'; source.mkdir()
        (source / 'report.md').write_text('Engineering fixture')
        feature = source / 'step-01--features.csv'; feature.write_text('order_id,value\no1,2\n')
        (source / 'outgoing-features.json').write_text(json.dumps([
            {'file': feature.name, 'sha256': tools.digest(feature), 'rows': 1, 'columns': ['order_id','value']}]))
        _, _, features = runner.packet([source], self.root / 'incoming', 2000)
        self.assertEqual('customer.independent', features[0]['origin_phase'])
        self.assertTrue((self.root/'incoming'/features[0]['file']).exists())
        feature.write_text('order_id,value\no1,999\n')
        with self.assertRaisesRegex(ValueError, 'changed'):
            runner.packet([source], self.root / 'incoming2', 2000)

    def test_missing_outcome_can_report_without_forced_calculations(self):
        form=runner.schema(['python','report','unresolved'],set(),[])
        self.assertIn('unresolved',form['properties']['action']['enum'])
        self.assertNotIn('workflow_review',form['required'])
        self.assertEqual(set(tools.STAGES),set(runner.schema(['report'],set(),[])['properties']['stage']['enum']))


class PhaseIntegrationTests(unittest.TestCase):
    def test_real_controller_records_stages_release_and_mechanical_warning(self, initial_stage="verify"):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp); view = folder / 'view'; view.mkdir()
            (view / 'reviews.csv').write_text('order_id,score\no1,1\n')
            cfg = {'preparation': 'fixture', 'packet_characters': 2000, 'question': 'Engineering fixture',
                   'operational_definitions': 'Synthetic outcome', 'model': 'engineering-stub', 'think': False,
                   'options': {}, 'feature_bytes': 1024, 'feature_rows': 10}
            actions = []
            for action_type in ('python', 'report'):
                action = dict.fromkeys(runner.core.FIELDS, 'synthetic engineering decision')
                action.update(action=action_type, stage=initial_stage if action_type=='python' else 'report',
                              stage_note='fixture', corrections=[], feature_notes='synthetic feature',
                              code="print('Observed count: 1')" if action_type=='python' else '', target='', questions=[],
                              report='Claimed count: 2' if action_type=='report' else '', claims=[], workflow_review=[])
                if action_type=='report':
                    action['workflow_review']=[{'stage':st,'status':'not_needed','evidence_reason':'fixture'} for st in tools.STAGES]
                    action['claims']=[{'statement':'Claimed count: 2','script':'step-01.py','output':'step-01.stdout','evidence_line':'Observed count: 1'}]
                actions.append(action)
            def api(endpoint, body=None):
                if endpoint=='version': return {'version':'engineering-stub'}
                return {'message': {'content':json.dumps(actions.pop(0))}, 'prompt_eval_count':1,'eval_count':1}
            def execute(command,docker,name,stem,**kwargs):
                stem.with_suffix('.stdout').write_text('Observed count: 1\n')
                stem.with_suffix('.stderr').write_text('')
                mount=next(v for v in command if 'target=/exports' in v)
                export=Path(mount.split('source=')[1].split(',target=')[0])
                (export/'features.csv').write_text('order_id,synthetic_feature\no1,1\n')
                return {'exit':0,'stop':None,'seconds':0.01}
            with patch.object(runner.transport,'permitted',return_value=view), \
                 patch.object(runner.core,'local_runtime',return_value=('docker','image',{'name':'engineering-stub'})), \
                 patch.object(runner.core,'api',side_effect=api), patch.object(runner.core,'execute',side_effect=execute):
                phase,result=runner.phase(cfg,folder,'B','customer','independent',2)
            if initial_stage=='analyse':
                self.assertEqual('report',result['status'])
                self.assertTrue((phase/'report.md').exists())
                self.assertIn('No successful verification', (phase/'evidence-warnings.json').read_text())
                return
            self.assertEqual('report',result['status'])
            self.assertEqual(1,len(json.loads((phase/'outgoing-features.json').read_text())))
            self.assertTrue(json.loads((phase/'evidence-warnings.json').read_text()))
            self.assertEqual(['verify','report'],json.loads((phase/'workflow.json').read_text())['observed_stages'])
            for name,expected in json.loads((phase/'seal.json').read_text()).items():
                self.assertEqual(expected,tools.digest(phase/name))

    def test_unchecked_report_is_preserved_with_visible_warning(self):
        self.test_real_controller_records_stages_release_and_mechanical_warning(initial_stage='analyse')


class VerificationRecordTests(unittest.TestCase):
    def test_a_claimed_check_requires_successful_observed_execution(self):
        for exit_code,stop,expected in [(1,None,False),(0,'output_limit',False),(0,None,True)]:
            with self.subTest(exit=exit_code,stop=stop), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                (root/'decisions.jsonl').write_text(json.dumps({'kind':'stated_decision','stage':'verify','action':'python','step':1})+'\n')
                self.assertFalse(tools.recorded_verification(root))
                (root/'events.jsonl').write_text(json.dumps({'kind':'python_returned','step':1,'exit':exit_code,'stop':stop})+'\n')
                (root/'step-01.stdout').write_text('Synthetic check: 1\n')
                self.assertEqual(expected,tools.recorded_verification(root))
