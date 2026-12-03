"""Engineering fixtures only. No model or real data is used by these tests."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "src"))
import run_analyst as runner


class AnalystTests(unittest.TestCase):
    def test_bad_evidence_reference_rejected(self):
        action = dict.fromkeys(runner.FIELDS, "fixture")
        action.update(action="report", report="fixture", claims=[
            {"statement":"fixture", "script":"step-01.py", "output":"step-02.stdout"}])
        with self.assertRaisesRegex(ValueError, "matching"):
            runner.validate(action,{("step-01.py","step-01.stdout"),("step-02.py","step-02.stdout")})

    def test_incomplete_decision_rejected(self):
        with self.assertRaisesRegex(ValueError, "decision fields"):
            runner.validate({"action":"python","code":"print(1)"},set())

    def test_worker_stderr_and_exit_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            stem = Path(tmp)/"synthetic"
            result = runner.execute([sys.executable,"-c","raise ValueError('synthetic fault')"],
                                    "unused","fixture",stem)
            self.assertNotEqual(0,result["exit"])
            self.assertIn("synthetic fault",stem.with_suffix(".stderr").read_text())

    def test_timeout_and_output_limit(self):
        # The cleanup executable only stands in for Docker; the child processes are real.
        for code,options,reason in [("import time; time.sleep(3)",{"timeout":0.1},"timeout"),
                                    ("print('x'*2000)",{"limit":64},"output_limit")]:
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as tmp:
                stem=Path(tmp)/"synthetic"
                result=runner.execute([sys.executable,"-c",code],"/usr/bin/true","fixture",stem,**options)
                self.assertEqual(reason,result["stop"])
                if reason=="output_limit":
                    self.assertEqual(64,stem.with_suffix(".stdout").stat().st_size)

    def test_incomplete_run_sealed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"results/development").mkdir(parents=True)
            config=root/"config.json"
            config.write_text("{}")
            with patch.object(runner,"ROOT",root), patch.object(sys,"argv",["test","--config",str(config)]):
                with self.assertRaises(KeyError):
                    runner.main()
            run=next((root/"results/development").iterdir())
            self.assertEqual("incomplete",json.loads((run/"events.jsonl").read_text())["kind"])
            self.assertEqual(runner.digest(run/"events.jsonl"),json.loads((run/"seal.json").read_text())["events.jsonl"])
