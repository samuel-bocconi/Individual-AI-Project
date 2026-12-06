"""Actual subprocess failure, timeout and output-bound checks; no model calls."""
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import runtime as runner

class RuntimeTests(unittest.TestCase):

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
