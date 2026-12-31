"""Exercise the supervised launcher without showing a screen or opening a browser."""

from http.client import HTTPConnection
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).parent / "skills/sakai-brainstorming/scripts/start-server.sh"


@unittest.skipUnless(os.name == "posix" and shutil.which("node") and shutil.which("bash"),
                     "requires a Unix shell and Node.js")
class CompanionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.env = {**os.environ, "TMPDIR": temp.name, "BRAINSTORM_IDLE_TIMEOUT_MS": "10000"}

    def start(self):
        proc = subprocess.Popen(
            ["bash", SCRIPT, "--approved"], env=self.env, stdout=subprocess.PIPE, text=True,
        )
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait, timeout=5)
        self.addCleanup(proc.kill)
        self.assertTrue(select.select([proc.stdout], [], [], 5)[0], "no startup output")
        line = proc.stdout.readline()
        self.assertNotRegex(line, r"key=|[0-9a-f]{64}")
        return proc, json.loads(line)

    def test_requires_consent_and_rejects_detachment(self):
        for args in ([], ["--approved", "--background"], ["--approved", "--daemon"]):
            with self.subTest(args=args):
                result = subprocess.run(["bash", SCRIPT, *args], env=self.env,
                                        capture_output=True, timeout=5)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(list(self.temp.iterdir()), [])

    def test_private_session_exits_with_foreground_command(self):
        proc, info = self.start()
        self.assertEqual(info["host"], "127.0.0.1")
        state = Path(info["state_dir"])
        self.assertEqual(state.parent.parent.resolve(), self.temp.resolve())
        self.assertEqual(state.parent.stat().st_mode & 0o077, 0)
        self.assertEqual(json.loads((state / "server-info").read_text()), info)
        self.assertEqual(list(state.iterdir()), [state / "server-info"])
        connection = HTTPConnection(info["host"], info["port"], timeout=3)
        self.addCleanup(connection.close)
        connection.request("GET", "/")
        self.assertEqual(connection.getresponse().status, 403)
        proc.terminate()
        self.assertEqual(proc.wait(timeout=5), 0)
        self.assertFalse(state.parent.exists())

    def test_idle_shutdown_removes_screens_and_feedback(self):
        self.env["BRAINSTORM_IDLE_TIMEOUT_MS"] = "500"
        proc, info = self.start()
        (Path(info["state_dir"]) / "events").write_text("private feedback")
        (Path(info["screen_dir"]) / "example.png").write_bytes(b"fixture")
        self.assertEqual(proc.wait(timeout=5), 0)
        self.assertIn("idle timeout", proc.stdout.read())
        self.assertEqual(list(self.temp.iterdir()), [])
