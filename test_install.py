"""Exercise installation and discovery without touching live profiles or history."""

from html.parser import HTMLParser
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / "skills"


class OfflinePreviewTest(unittest.TestCase):
    def test_brainstorming_preview_is_self_contained(self):
        class Preview(HTMLParser):
            def __init__(self):
                super().__init__()
                self.policies = []
                self.active_content = []

            def handle_starttag(self, tag, attrs):
                attributes = dict(attrs)
                directive = attributes.get("http-equiv", "").lower()
                if tag == "meta" and directive == "content-security-policy":
                    self.policies.append(attributes["content"])
                if (tag in {"script", "iframe", "object", "embed", "form", "link"}
                        or directive == "refresh"
                        or any(name in {"src", "srcset", "href"} or name.startswith("on")
                               for name in attributes)):
                    self.active_content.append(tag)

        preview = Preview()
        preview.feed((SKILLS / "sakai-brainstorming/assets/preview.html").read_text())
        preview.close()
        self.assertEqual(preview.active_content, [])
        self.assertEqual(len(preview.policies), 1)
        directives = {part.strip() for part in preview.policies[0].split(";") if part.strip()}
        self.assertEqual(directives, {
            "default-src 'none'", "img-src data:", "style-src 'unsafe-inline'",
            "base-uri 'none'", "form-action 'none'",
        })


class InstallationTest(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        self.shared = self.home / ".agents/skills"
        self.claude = self.home / ".claude/skills"

    def run_script(self, script, *args, check=True):
        return subprocess.run(
            [sys.executable, script, *args], cwd=self.home, check=check,
            env={**os.environ, "HOME": str(self.home)}, text=True, capture_output=True,
        )

    def test_links_and_metadata(self):
        personal = self.home / ".claude-personal"
        personal.mkdir()
        self.assertNotEqual(self.run_script(ROOT / "install.py", "--check", check=False).returncode, 0)
        self.assertFalse(self.shared.exists())
        for args in ([], [], ["--check"]):
            self.run_script(ROOT / "install.py", *args)
        self.assertFalse((self.home / ".codex/skills").exists())
        for folder in SKILLS.iterdir():
            with self.subTest(skill=folder.name):
                self.assertRegex(folder.name, r"^sakai-[a-z0-9]+(-[a-z0-9]+)*$")
                for root in (self.shared, self.claude, personal / "skills"):
                    self.assertTrue((root / folder.name).is_symlink())
                    self.assertTrue((root / folder.name).samefile(folder))
                text = (folder / "SKILL.md").read_text()
                meta = yaml.safe_load(text.split("---", 2)[1])
                self.assertEqual(meta["name"], folder.name)
                self.assertTrue(meta["description"].strip())
                if folder.name == "sakai-issue-audit":
                    self.assertIs(meta["disable-model-invocation"], True)
                    policy = yaml.safe_load((folder / "agents/openai.yaml").read_text())["policy"]
                    self.assertIs(policy["allow_implicit_invocation"], False)
                for doc in folder.glob("*.md"):
                    for path in re.findall(r"\]\(([\w.-]+\.(?:md|yaml))(?:#[^)]*)?\)", doc.read_text()):
                        self.assertTrue((folder / path).is_file(), path)

    def test_conflicts_abort_before_writing_links(self):
        self.claude.mkdir(parents=True)
        existing = self.claude / "sakai-pr-review"
        existing.mkdir()
        result = self.run_script(ROOT / "install.py", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(existing), result.stderr)
        self.assertFalse(existing.is_symlink())
        self.assertFalse(self.shared.exists())

    def test_legacy_humanizer_blocks_duplicate_registration(self):
        old = self.shared / "my-humanizer"
        old.mkdir(parents=True)
        result = self.run_script(ROOT / "install.py", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(old), result.stderr)
        self.assertTrue(old.is_dir())
        self.assertFalse((self.shared / "sakai-humanize").is_symlink())

    def test_existing_history_remains_readable_and_writable(self):
        script = SKILLS / "sakai-delegate/history.py"
        work = self.run_script(
            script, "start", "--repo", "example/project", "--thread", "test",
            "--workflow-version", "1", "--category", "code", "--complexity", "routine",
            "--model", "unknown", "--effort", "unknown",
        ).stdout.strip()
        current = self.home / ".local/state/sakai-delegate"
        previous = current.rename(current.with_name("my-delegate"))
        self.run_script(ROOT / "install.py")
        self.run_script(ROOT / "install.py", "--check")
        self.assertTrue(current.samefile(previous))
        installed = self.shared / "sakai-delegate/history.py"
        self.run_script(installed, "link", work, "--pr", "42")
        self.assertIn("Agent assignments", self.run_script(installed, "summary", work).stdout)


if __name__ == "__main__":
    unittest.main()
