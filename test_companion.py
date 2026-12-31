"""Exercise the supervised companion with a stand-in for the desktop browser."""

import base64
from http.client import HTTPConnection, RemoteDisconnected
import json
import os
from pathlib import Path
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlsplit


SCRIPT = Path(__file__).parent / "skills/sakai-brainstorming/scripts/start-server.sh"


@unittest.skipUnless(os.name == "posix" and shutil.which("node") and shutil.which("bash"),
                     "requires a Unix shell and Node.js")
class CompanionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.env = {**os.environ, "TMPDIR": temp.name, "BRAINSTORM_IDLE_TIMEOUT_MS": "10000"}

    def start(self, command=None):
        proc = subprocess.Popen(
            command or ["bash", SCRIPT, "--approved"], env=self.env, start_new_session=True,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True,
        )
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait, timeout=5)
        self.addCleanup(proc.kill)
        self.assertTrue(select.select([proc.stdout], [], [], 5)[0], "no startup output")
        line = proc.stdout.readline()
        self.assertNotRegex(line, r"key=|[0-9a-f]{64}")
        return proc, json.loads(line)

    def stub_browser(self, fail=False):
        # Hand off the private URL in memory. Keep the launcher alive until
        # the test closes the socket, like a browser started by xdg-open.
        listener = socket.socket(socket.AF_UNIX)
        self.addCleanup(listener.close)
        listener.bind(str(self.temp / "browser"))
        listener.settimeout(4)
        listener.listen()
        for name in ("xdg-open", "open", "rundll32.exe"):
            stub = self.temp / name
            stub.write_text(f"""#!{sys.executable}
import os, socket, sys
if {fail}:
    sys.exit(1)
with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(10)
    s.connect(os.path.join(os.environ['TMPDIR'], 'browser'))
    s.sendall(str(os.getpid()).encode() + b'\\n' + sys.argv[-1].encode() + b'\\n')
    if s.recv(1):
        s.sendall(b'ok')
""")
            stub.chmod(0o700)
        self.env.update(DISPLAY=":0", PATH=f"{self.temp}:{os.environ['PATH']}")
        return listener

    def open_screen(self):
        listener = self.stub_browser()
        proc, info = self.start()
        (Path(info["screen_dir"]) / "first.html").write_text("<h1>First</h1>")
        client, _ = listener.accept()
        self.addCleanup(client.close)
        client.settimeout(4)
        with client.makefile("rb") as stream:
            self.browser_pid = int(stream.readline())
            url = urlsplit(stream.readline().decode().strip())
        return proc, info, client, url

    @unittest.skipUnless(shutil.which("ps"), "wrapper supervision requires ps")
    def test_supervisor_loss_with_and_without_shell_wrapper(self):
        for wrapped in (False, True):
            with self.subTest(wrapped=wrapped):
                # The host can disappear while a wrapper is still waiting for Node.
                command = ["bash", SCRIPT, "--approved"]
                if wrapped:
                    command = ["bash", "-c", '"$@"; exit $?', "wrapper", *command]
                host, info = self.start([
                    sys.executable, "-c",
                    "import subprocess, sys; subprocess.run(sys.argv[1:])", *command,
                ])
                host.kill()
                host.wait(timeout=3)
                try:
                    self.assertTrue(select.select([host.stdout], [], [], 7)[0], "orphan server")
                    self.assertIn("owner process exited", host.stdout.readline())
                    self.assertEqual(host.stdout.read(), "")
                    self.assertFalse(Path(info["state_dir"]).exists())
                finally:
                    # The group was created exclusively for this simulated host.
                    try:
                        os.killpg(host.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass

    def test_stopping_command_group_spares_browser(self):
        proc, info, browser, _ = self.open_screen()
        os.killpg(proc.pid, signal.SIGINT)
        self.assertEqual(proc.wait(timeout=4), 0)
        self.assertFalse(Path(info["state_dir"]).exists())
        browser.sendall(b'?')
        self.assertEqual(browser.recv(2), b'ok')

    @unittest.skipUnless(shutil.which("ps"), "requires ps to check process ancestry")
    def test_browser_leaves_managed_task_tree(self):
        proc, info, browser, _ = self.open_screen()

        # A host like Claude Code stops descendants even in other process
        # groups. Allow the desktop handoff to finish before checking.
        def in_task_tree():
            rows = subprocess.check_output(["ps", "-eo", "pid=,ppid="], text=True)
            parents = {int(pid): int(parent) for pid, parent in
                       (row.split() for row in rows.splitlines())}
            self.assertIn(self.browser_pid, parents)
            self.assertIn(proc.pid, parents)
            pid = self.browser_pid
            while pid > 1:
                if pid == proc.pid:
                    return True
                pid = parents.get(pid, 0)
            return False

        deadline = time.monotonic() + 2
        while in_task_tree():
            if time.monotonic() >= deadline:
                self.fail("browser is still a descendant of the managed server")
            time.sleep(0.05)
        self.assertIsNone(proc.poll())
        proc.terminate()
        self.assertEqual(proc.wait(timeout=4), 0)
        self.assertFalse(Path(info["state_dir"]).exists())
        browser.sendall(b'?')
        self.assertEqual(browser.recv(2), b'ok')

    def test_failed_launch_stops_session(self):
        # Cap the connection wait just as for a short-lived live session.
        self.env["BRAINSTORM_IDLE_TIMEOUT_MS"] = "1000"
        self.stub_browser(fail=True)
        proc, info = self.start()
        (Path(info["screen_dir"]) / "first.html").write_text("screen")
        proc.wait(timeout=4)
        output = proc.stdout.read()
        self.assertIn("browser launch failed", output)
        self.assertNotIn("browser-connected", output)
        self.assertFalse(Path(info["state_dir"]).exists())

    def test_browser_handoff_feedback_and_reload(self):
        proc, info, _, url = self.open_screen()
        self.assertEqual((url.hostname, url.port), (info["host"], info["port"]))
        self.assertTrue(url.query.startswith("key="))
        page = HTTPConnection(info["host"], info["port"], timeout=4)
        self.addCleanup(page.close)
        page.request("GET", "/?" + url.query)
        with page.getresponse() as redirect:
            self.assertEqual(redirect.status, 303)
            self.assertEqual(redirect.getheader("Location"), "/")
            cookie, flags = redirect.getheader("Set-Cookie").split(";", 1)
            self.assertIn("HttpOnly", flags)
            self.assertIn("SameSite=Strict", flags)
            redirect.read()

        def screen():
            page.request("GET", "/", headers={"Cookie": cookie})
            with page.getresponse() as response:
                self.assertEqual(response.status, 200)
                html = response.read()
                self.assertFalse(url.query[4:].encode() in html)
                return html

        def upgrade(origin, session):
            ws = HTTPConnection(info["host"], info["port"], timeout=4)
            self.addCleanup(ws.close)
            ws.request("GET", "/", headers={
                "Connection": "Upgrade", "Upgrade": "websocket", "Origin": origin,
                "Cookie": session, "Sec-WebSocket-Version": "13",
                "Sec-WebSocket-Key": base64.b64encode(os.urandom(16)).decode(),
            })
            with ws.getresponse() as response:
                self.assertEqual(response.status, 101)
                response.read()
            return ws.sock

        self.assertIn(b"<h1>First</h1>", screen())
        origin = f"http://{url.netloc}"
        with self.assertRaises(RemoteDisconnected):
            upgrade(origin, "")
        with self.assertRaises(RemoteDisconnected):
            upgrade("https://example.invalid", cookie)
        sock = upgrade(origin, cookie)

        # Send one short masked click frame. A following ping lets us wait
        # for the write to finish without sleeping or polling the events file.
        click = b'{"type":"click","choice":"left"}'
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(click))
        click_frame = bytes([0x81, 0x80 | len(click)]) + mask + masked
        ping = b"\x89\x80" + os.urandom(4)
        sock.sendall(click_frame + ping)
        events = Path(info["state_dir"]) / "events"
        with sock.makefile("rb") as frames:
            self.assertEqual(frames.read(2), b"\x8a\x00")
            self.assertEqual(json.loads(events.read_text()), json.loads(click))
            (Path(info["screen_dir"]) / "second.html").write_text("<h1>Second</h1>")
            opcode, size = frames.read(2)
            self.assertEqual(opcode, 0x81)
            self.assertEqual(json.loads(frames.read(size)), {"type": "reload"})
        self.assertFalse(events.exists())
        self.assertIn(b"<h1>Second</h1>", screen())
        proc.terminate()
        proc.wait(timeout=4)
        output = proc.stdout.read()
        self.assertFalse(url.query[4:] in output)
        self.assertIn("browser-connected", output)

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
