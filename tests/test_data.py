import csv
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

from src.prepare_olist import POLICY, ROLES, project, validate_archive, verify_views


class PreparationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raw = Path(temp.name) / "raw"
        self.views = Path(temp.name) / "views"
        self.raw.mkdir()
        for role in (*ROLES, "full"):
            (self.views / role).mkdir(parents=True)
        self.policy = {"items":{"file":"items.csv", "columns":["id","txt","amount"],
                                "roles":{"customer":["id","txt"], "commercial":["id","amount"]}}}
        with (self.raw / "items.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id","txt","amount"])
            writer.writerows([["001","with, comma\nand newline",""],["001","","0"],["001","","0"]])
        with ZipFile(self.raw / "olist.zip","w") as archive:
            archive.write(self.raw / "items.csv", "items.csv")

    def build(self):
        with closing(sqlite3.connect(":memory:")) as db:
            return project("items", self.policy["items"], self.raw, self.views, db)

    def test_lossless_projections(self):
        self.assertEqual(self.build()["rows"], 3)
        verify_views(self.policy, self.raw, self.views)

    def test_changed_role_value_rejected(self):
        self.build()
        p = self.views / "commercial/items.csv"
        p.write_text(p.read_text().replace("001", "002"))
        with self.assertRaisesRegex(ValueError, "Projection mismatch"):
            verify_views(self.policy, self.raw, self.views)

    def test_foreign_file_rejected(self):
        self.build()
        (self.views / "logistics/foreign.csv").touch()
        with self.assertRaisesRegex(ValueError, "inventory"):
            verify_views(self.policy, self.raw, self.views)

    def test_raw_change_detected(self):
        validate_archive(self.raw, self.policy)
        (self.raw / "items.csv").write_text("changed")
        with self.assertRaisesRegex(ValueError, "differs from ZIP"):
            validate_archive(self.raw, self.policy)

    def test_review_scores_only_in_customer_fragment(self):
        policy = json.loads(POLICY.read_text())
        self.assertEqual(set(policy["order_reviews"]["roles"]), {"customer"})
        for table in policy.values():
            self.assertEqual(set().union(*table["roles"].values()), set(table["columns"]))
            for role in ("logistics", "commercial"):
                self.assertNotIn("review_score", table["roles"].get(role, []))
