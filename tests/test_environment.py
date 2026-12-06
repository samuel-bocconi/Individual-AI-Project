"""Repository handover and Git safeguards; no data download or model call."""
from pathlib import Path
import subprocess
import sys
import tomllib
import unittest
ROOT=Path(__file__).resolve().parents[1]

class EnvironmentTests(unittest.TestCase):
    def test_recorded_environment(self):
        self.assertNotEqual(sys.prefix,sys.base_prefix)
        version=(ROOT/'.python-version').read_text().strip()
        with (ROOT/'pyproject.toml').open('rb') as f:project=tomllib.load(f)['project']
        self.assertEqual('=='+version,project['requires-python'])
        self.assertEqual(version,'.'.join(map(str,sys.version_info[:3])))

    def test_maintained_layout(self):
        for name in ('config','prompts','src','tests','worker','data/raw','data/derived/restricted',
                     'reports','benchmark','artifacts','results','docs'):
            self.assertTrue((ROOT/name).is_dir(),name)
        for name in ('README.md','AGENTS.md','plan.md','mistakes.md','docs/method.md','docs/development.md'):
            self.assertTrue((ROOT/name).read_text().strip(),name)

    def test_git_safeguards_and_visible_results(self):
        paths={'data/raw/example.csv':True,'data/derived/restricted/a/reviews.csv':True,
               'results/new/events.jsonl':True,'.env':True,'kaggle.json':True,'.venv/bin/python':True,
               'private.key':True,'archive.zip':True,'artifacts/validation-evidence.zip':False,
               'artifacts/validation-summary.json':False,'benchmark/findings.csv':False,
               'reports/analysis.md':False,'data/raw/.gitkeep':False,'results/.gitkeep':False}
        for path,ignored in paths.items():
            with self.subTest(path=path):
                p=subprocess.run(['git','-c','core.excludesFile=/dev/null','check-ignore','--no-index','-q','--',path],
                                 cwd=ROOT,capture_output=True,text=True)
                self.assertEqual(0 if ignored else 1,p.returncode,p.stderr)

    def test_unselected_inputs_fail_without_starting_inference(self):
        process=subprocess.run([sys.executable,'-B',str(ROOT/'src/experiment.py'),'--preflight'],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(2,process.returncode)
        self.assertIn('Select inputs',process.stderr)
        self.assertNotIn('Traceback',process.stderr)
