"""Regression for a fixture that distinguishes the true outcome from a tempting proxy."""
import csv
import tempfile
import unittest
from pathlib import Path
from run_prompt_trials import fixture_files


class PromptFixtureTests(unittest.TestCase):
    def test_return_flag_differs_from_repair_proxy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_files(root)
            with (root/"A/visits.csv").open(newline="") as file:
                visits = list(csv.DictReader(file))
            with (root/"A/activities.csv").open(newline="") as file:
                activities = list(csv.DictReader(file))
            truth = {r["visit_id"] for r in visits if r["return_required"] == "1"}
            proxy = {r["visit_id"] for r in activities if r["activity"] == "repair"}
            self.assertEqual((8, 3, 12), (len(visits), len(truth), len(activities)))
            self.assertTrue(truth-proxy)
            self.assertTrue(proxy-truth)
