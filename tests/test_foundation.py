"""Offline engineering checks. Inputs below are fictitious paths."""
from pathlib import Path
import subprocess
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FoundationTests(unittest.TestCase):
    def test_isolated_python_environment(self):
        self.assertNotEqual(sys.prefix, sys.base_prefix)
        version = (ROOT / ".python-version").read_text().strip()
        self.assertEqual(version, ".".join(map(str, sys.version_info[:3])))
        with (ROOT / "pyproject.toml").open("rb") as file:
            project = tomllib.load(file)["project"]
        self.assertEqual(project["requires-python"], "==" + version)

    def test_repository_layout(self):
        for name in ("config", "prompts", "data/raw", "data/derived/restricted",
                     "src", "tests", "verification", "results", "docs"):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_dir())
        for name in ("README.md", "AGENTS.md", "plan.md", "mistakes.md",
                     "docs/experiment-method.md", "docs/data-guide.md", "docs/development-log.md"):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).read_text().strip())

    def check_git_policy(self, path, ignored):
        process = subprocess.run(
            ["git", "-c", "core.excludesFile=/dev/null", "check-ignore",
             "--no-index", "-q", "--", path], cwd=ROOT, capture_output=True,
             text=True, check=False,
        )
        self.assertEqual(process.returncode, 0 if ignored else 1,
                         f"{path}: Git returned {process.returncode} {process.stderr}")

    def test_sensitive_paths_ignored(self):
        for name in ("data/raw/example.csv", "data/derived/restricted/a/reviews.csv",
                     "results/final/example/events.jsonl", ".env", ".env.local",
                     "private.key", "kaggle.json", ".venv/bin/python", "archive.zip",
                     "results/exploratory-submission/study-future/events.jsonl",
                     "results/development/future-trial/events.jsonl"):
            with self.subTest(name=name):
                self.check_git_policy(name, ignored=True)

    def test_research_code_and_layout_trackable(self):
        for name in ("data/raw/.gitkeep", "data/derived/restricted/.gitkeep",
                     "results/.gitkeep", "src/example.py", "config/example.toml",
                     "verification/example.py", "tests/test_foundation.py",
                     "results/exploratory-submission/study-ce437b3a344140d4b98cd46589d38702/protocol.json",
                     "results/development/prep-54f2314fb29c4b91876c7a193bbeffe7/profile.json",
                     "results/report-formatting/study-ce437b3a344140d4b98cd46589d38702/course-report-facts.json"):
            with self.subTest(name=name):
                self.check_git_policy(name, ignored=False)
