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


class ProfileSelectionTest(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.env = {**os.environ, "HOME": home.name, "XDG_CONFIG_HOME": ""}

    def profiles(self, *args, check=True):
        return subprocess.run(
            ["sh", SKILL / "profiles.sh", *args], env=self.env, cwd=self.home,
            text=True, capture_output=True, check=check,
        )

    def test_default_lookup_reads_bundled_roles_without_creating_config(self):
        default = yaml.safe_load((SKILL / "profiles.yaml").read_text())["profiles"]
        listing = self.profiles().stdout
        for name, profile in default.items():
            with self.subTest(role=name):
                self.assertIn(name + ":", listing)
                self.assertEqual(yaml.safe_load(self.profiles(name).stdout), {name: profile})
        self.assertFalse((self.home / ".config").exists())

    def test_personal_copy_controls_both_lookups_and_survives_reinitialisation(self):
        self.env["XDG_CONFIG_HOME"] = str(self.home / "custom config")
        path = self.home / "custom config/sakai-delegate/profiles.yaml"
        self.profiles("--init")
        self.assertEqual(path.read_bytes(), (SKILL / "profiles.yaml").read_bytes())
        custom = 'version: 1\nprofiles:\n  Code Reviewer:\n    when: "Local review"\n    model: "custom"\n'
        path.write_text(custom)
        self.profiles("--init")
        self.assertEqual(path.read_text(), custom)
        self.assertIn("Local review", self.profiles().stdout)
        self.assertIn('"custom"', self.profiles("Code Reviewer").stdout)
        self.assertNotEqual(self.profiles("Implementer", check=False).returncode, 0)

    def test_relative_config_directory_cannot_select_profiles_from_target_project(self):
        self.env["XDG_CONFIG_HOME"] = "project"
        self.profiles("--init")
        self.assertTrue((self.home / ".config/sakai-delegate/profiles.yaml").is_file())
        self.assertFalse((self.home / "project").exists())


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
