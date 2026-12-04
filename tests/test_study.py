"""Engineering checks of routes and frozen snapshots; no model calls."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import study


class StudyTests(unittest.TestCase):
    def exercise(self,condition):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root=Path(temp.name)
        calls=[]
        def fake(cfg,folder,c,r,label,budget,sources=(),message="",clarification=False):
            if label not in ("independent","synthesis","clarification","final"):
                self.assertTrue((folder/c/"initial-freeze.json").exists())
            if label=="audit":
                self.assertTrue((folder/c/"pre-audit.md").exists())
            path=folder/c/f"{r}.{label}"
            path.mkdir()
            (path/"report.md").write_text(f"Engineering fixture {r} {label}")
            study.core.save(path/"seal.json",{})
            calls.append((r,label,[x.name for x in sources]))
            questions=[{"to":"customer","question":"Check your denominator"}] if clarification else []
            return path,{"questions":questions,"status":"report"}
        with patch.object(study,"phase",side_effect=fake):
            study.condition_run({"initial_calls":2,"reply_calls":1},root,condition)
        return root,calls

    def test_central_routes_and_clarification(self):
        root,calls=self.exercise("A")
        rows=[json.loads(x) for x in (root/"communications.jsonl").read_text().splitlines()]
        self.assertTrue(all(x.get("recipients")==["supervisor"] or
                            x.get("label")=="supervisor clarification" or x["kind"]=="freeze" for x in rows))
        reply=next(x for x in calls if x[1]=="clarification")
        self.assertEqual(["customer.independent"],reply[2])

    def test_peer_condition_has_no_supervisor_or_auditor(self):
        root,calls=self.exercise("B")
        self.assertFalse(any(r in ("auditor","supervisor") for r,_,_ in calls))
        self.assertEqual(3,sum(label=="exchange" for _,label,_ in calls))
        self.assertEqual((root/"B/pre-audit.md").read_bytes(),(root/"B/final.md").read_bytes())

    def test_audit_follows_preliminary_report(self):
        root,calls=self.exercise("C")
        self.assertEqual(1,sum(r=="auditor" for r,_,_ in calls))
        self.assertEqual(3,sum(label=="revision" for _,label,_ in calls))
        self.assertNotEqual((root/"C/pre-audit.md").read_bytes(),(root/"C/final.md").read_bytes())

    def test_baseline_is_one_actor(self):
        _,calls=self.exercise("D")
        self.assertEqual([("full","independent",[])],calls)
