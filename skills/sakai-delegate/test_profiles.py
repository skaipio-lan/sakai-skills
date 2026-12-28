"""Run with a Python interpreter that provides PyYAML."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


SKILL = Path(__file__).resolve().parent


class ProfileHistoryTest(unittest.TestCase):
    def test_reuse_reviewers_prefer_distinct_models(self):
        profiles = yaml.safe_load((SKILL / "profiles.yaml").read_text())["profiles"]
        self.assertIn("sol", profiles["Library Reviewer"]["model"])
        self.assertRegex(profiles["Code Reuse Reviewer"]["model"], r"^claude-(opus|sonnet)-")

    def test_every_profile_can_record_an_outcome(self):
        catalogue = yaml.safe_load((SKILL / "profiles.yaml").read_text())
        self.assertEqual(catalogue["version"], 1)
        profiles = catalogue["profiles"]
        self.assertIn("PR Summary Writer", profiles)
        with tempfile.TemporaryDirectory() as home:
            for role in profiles:
                with self.subTest(role=role):
                    subprocess.run(
                        [
                            sys.executable, SKILL / "history.py", "--role", role,
                            "--model", "unknown", "--effort", "unknown",
                            "--category", "docs", "--spec", "clear",
                            "--complexity", "routine", "--verification", "manual",
                            "--corrections", "none", "--outcome", "accepted",
                            "--reason", "none",
                        ],
                        cwd=home, env={**os.environ, "HOME": home},
                        check=True, stdout=subprocess.DEVNULL,
                    )
            log, = (Path(home) / ".local/state/sakai-delegate").glob("*.jsonl")
            recorded = [json.loads(row)["role"] for row in log.read_text().splitlines()]
            self.assertCountEqual(recorded, profiles.keys())


if __name__ == "__main__":
    unittest.main()
