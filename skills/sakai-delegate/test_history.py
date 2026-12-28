"""Run the history recorder with a temporary home directory."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parent / "history.py"
OUTCOME = {
    "--role": "Implementer", "--model": "claude-sonnet-5-6", "--effort": "medium",
    "--category": "code", "--spec": "clear", "--complexity": "ordinary",
    "--verification": "tests", "--corrections": "none", "--outcome": "accepted", "--reason": "none",
}


def options(values):
    return [part for pair in values.items() for part in pair]


class HistoryCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.state = self.home / ".local/state/sakai-delegate"

    def command(self, *arguments):
        return [sys.executable, "-B", str(SCRIPT), *arguments]

    def run_command(self, *arguments):
        return subprocess.run(
            self.command(*arguments), env={**os.environ, "HOME": str(self.home)},
            cwd=self.home, capture_output=True, text=True,
        )

    def succeed(self, *arguments):
        result = self.run_command(*arguments)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def log(self, key=None):
        name = hashlib.sha256(os.fsencode(key or f"root:{self.home}")).hexdigest()
        return self.state / f"{name}.jsonl"

    def rows(self):
        return [json.loads(line) for line in self.log().read_text().splitlines()]


class OutcomeWithoutPullRequestTest(HistoryCase):
    # Existing callers and existing history must keep working without PR grouping.
    def test_an_outcome_appends_the_same_unversioned_row_to_the_project_log(self):
        self.state.mkdir(parents=True)
        self.log().write_text('{"old":"row"}\n')
        task = self.succeed(*options(OUTCOME))
        self.assertRegex(task, "^[0-9a-f]{32}$")
        self.succeed(*options(OUTCOME), "--task", task, "--claims", "1", "2", "3", "4")

        old, first, retry = self.rows()
        self.assertEqual(old, {"old": "row"})
        fields = ["task", *(name[2:] for name in OUTCOME)]
        self.assertEqual(list(first), [*fields, "time"])
        self.assertEqual(list(retry), [*fields, "claims", "time"])
        self.assertEqual((first["task"], retry["task"]), (task, task))


START = {
    "--repo": "example/game", "--thread": "thread-secret", "--workflow-version": "7", "--category": "code",
    "--complexity": "complex", "--model": "gpt-6.3-astra", "--effort": "high",
}


class GroupedCase(HistoryCase):
    def start(self, **changes):
        return self.succeed("start", *options({**START, **changes}))

    def arguments(self, work, run, *extra, phase="implementation", status="completed", **outcome):
        values = {**OUTCOME, **{"--" + name: value for name, value in outcome.items()}}
        return [*options(values), "--work", work, "--run", run, "--phase", phase, "--status", status, *extra]

    def record(self, work, run, *extra, **facts):
        return self.succeed(*self.arguments(work, run, *extra, **facts))

    def files(self):
        return {str(path.relative_to(self.state)): path.read_bytes()
                for path in self.state.rglob("*") if path.suffix in (".json", ".jsonl")}

    def assert_refuses(self, message, *arguments):
        """The command must explain the refusal and leave every record as it was."""
        before = self.files()
        result = self.run_command(*arguments)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(message, result.stderr)
        self.assertEqual(self.files(), before)


class PullRequestGroupingTest(GroupedCase):
    def test_each_run_is_one_combined_row_and_the_summary_aggregates_them(self):
        work = self.start()
        self.assertRegex(work, "^[0-9a-f]{32}$")
        task = self.record(work, "run-1")
        self.record(work, "run-2", phase="correction", status="failed", outcome="failed")
        self.record(work, "run-3", role="Code Reviewer", phase="discovery", model="unknown", effort="unknown")

        first = self.rows()[0]
        self.assertEqual(
            {name: first[name] for name in ("format_version", "work", "run", "task", "outcome", "status")},
            {"format_version": 1, "work": work, "run": "run-1", "task": task,
             "outcome": "accepted", "status": "completed"},
        )
        self.assertEqual(len(self.rows()), 3)
        self.assertEqual(self.succeed("summary", work), "\n".join([
            "<details>",
            "<summary>Agent assignments</summary>",
            "",
            "- Category: code",
            "- Complexity: complex",
            "- Workflow version: 7",
            "- Initial coordinator: `gpt-6.3-astra`, effort `high`",
            "- Implementation attempts: 2",
            "- Review rounds: 0",
            "",
            "| Role | Model | Effort | Runs |",
            "| --- | --- | --- | ---: |",
            "| Implementer | `claude-sonnet-5-6` | `medium` | 2 |",
            "| Code Reviewer | `unknown` | `unknown` | 1 |",
            "",
            "</details>",
        ]))


    # A replayed run may fill in an unknown fact but must never change a known one.
    def test_replaying_a_run_adds_no_row_and_a_retry_reuses_the_task(self):
        work = self.start()
        self.succeed(*options(OUTCOME))
        unrelated = self.log().read_bytes()
        unassessed = {"model": "unknown", "spec": "unknown", "corrections": "unknown"}
        run = "task:child%3Aabc:1"
        task = self.record(work, run, **unassessed)
        recorded = self.rows()[1]["time"]
        claims = ("--claims", "1", "0", "0", "0", "--thread", "child")
        self.assertEqual(self.record(work, run, *claims), task)
        self.assertEqual(self.record(work, run, "--task", task, **unassessed), task)

        self.assertEqual(len(self.rows()), 2)
        stored = self.rows()[1]
        self.assertEqual(
            [stored[name] for name in ("model", "spec", "corrections", "thread", "time")],
            ["claude-sonnet-5-6", "clear", "none", "child", recorded],
        )
        self.assertEqual(stored["claims"]["confirmed"], 1)
        self.assertTrue(self.log().read_bytes().startswith(unrelated))

        for change in ({"model": "claude-opus-5-6"}, {"outcome": "failed"}, {"status": "failed"},
                       {"role": "Debugger"}):
            with self.subTest(change=change):
                self.assert_refuses("conflicts", *self.arguments(work, run, **change))
        for extra in (("--task", "0" * 32), ("--thread", "other"), ("--claims", "2", "0", "0", "0")):
            with self.subTest(extra=extra):
                self.assert_refuses("conflicts", *self.arguments(work, run, *extra))

        self.assertEqual(self.record(work, "retry", "--task", task), task)
        self.assertEqual([row.get("task") for row in self.rows()[1:]], [task, task])
        self.assertIn("| Implementer | `claude-sonnet-5-6` | `medium` | 2 |", self.succeed("summary", work))

    def test_work_items_keep_their_runs_apart(self):
        first, second = self.start(), self.start()
        self.assertNotEqual(first, second)
        self.record(first, "shared-run")
        self.record(second, "shared-run", role="Debugger")
        self.record(second, "another-run", role="Debugger")

        self.assertNotIn("Debugger", self.succeed("summary", first))
        self.assertIn("| Debugger | `claude-sonnet-5-6` | `medium` | 2 |", self.succeed("summary", second))


    def test_review_rounds_count_distinct_examined_commits_in_first_seen_order(self):
        work = self.start()
        first, second = "a" * 40, "b" * 40
        review = {"phase": "review", "role": "Code Reviewer"}
        recheck = {**review, "phase": "recheck"}
        self.record(work, "explore", "--revision", "c" * 40, phase="discovery")
        self.record(work, "spec", "--revision", first, status="incomplete", **review)
        self.assertIn("Review rounds: 1", self.succeed("summary", work))
        self.record(work, "code", "--revision", first.upper(), **review)
        self.record(work, "fix", "--revision", "d" * 40, "--source", "review-a#1", "review-a#2",
                    phase="correction")
        self.record(work, "follow-up", "--revision", second, status="failed", **recheck)
        self.record(work, "late", "--revision", first, **recheck)

        self.assertIn("Review rounds: 2", self.succeed("summary", work))
        runs = {row["run"]: row for row in self.rows()}
        self.assertEqual({name: row["round"] for name, row in runs.items()},
                         {"explore": None, "spec": 1, "code": 1, "fix": None, "follow-up": 2, "late": 1})
        self.assertEqual(runs["fix"]["source"], ["review-a#1", "review-a#2"])

        for phase in ("review", "recheck"):
            for revision in ((), ("--revision", "abc1234"), ("--revision", "unknown")):
                with self.subTest(phase=phase, revision=revision):
                    self.assert_refuses("full commit", *self.arguments(
                        work, "short", *revision, phase=phase, role="Code Reviewer"))

    def test_reviews_without_an_examined_commit_count_as_runs_only(self):
        work = self.start()
        reviewer = {"role": "Code Reviewer", "phase": "review"}
        self.record(work, "local", "--revision", "none", **reviewer)
        task = self.record(work, "interrupted", "--revision", "none", status="incomplete", **reviewer)
        self.record(work, "quota", "--revision", "none", phase="recheck", status="failed", role="Code Reviewer")
        summary = self.succeed("summary", work)
        self.assertIn("Review rounds: 0", summary)
        self.assertIn("| Code Reviewer | `claude-sonnet-5-6` | `medium` | 3 |", summary)
        self.record(work, "retry", "--revision", "e" * 40, "--task", task, **reviewer)
        self.assertEqual([row["round"] for row in self.rows()], [None, None, None, 1])
        self.assertIn("Review rounds: 1", self.succeed("summary", work))

    # A launch that never started is a run, but neither an implementation attempt nor a review.
    def test_a_failed_launch_counts_only_as_a_run(self):
        work = self.start()
        revision = "f" * 40
        never = {"status": "launch_failed", "model": "unknown", "effort": "unknown",
                 "outcome": "blocked", "verification": "unverified", "reason": "unavailable"}
        self.record(work, "launch", **never)
        task = self.record(work, "review", "--revision", revision, phase="review", role="Code Reviewer", **never)
        summary = self.succeed("summary", work)
        self.assertIn("Implementation attempts: 0", summary)
        self.assertIn("Review rounds: 0", summary)
        self.assertIn("| Code Reviewer | `unknown` | `unknown` | 1 |", summary)

        self.record(work, "retry", "--revision", revision, "--task", task, phase="review", role="Code Reviewer")
        self.assertEqual([row["round"] for row in self.rows()], [None, None, 1])
        self.assertIn("Review rounds: 1", self.succeed("summary", work))


    def test_a_pull_request_links_late_and_never_moves(self):
        work = self.start()
        self.record(work, "run-1")
        before = self.succeed("summary", work)
        self.succeed("link", work, "--pr", "41")
        self.succeed("link", work, "--pr", "41")

        self.assertEqual(self.succeed("summary", work), before)
        self.assert_refuses("already linked", "link", work, "--pr", "42")

    def test_a_second_link_to_the_same_pull_request_identifies_the_original_work(self):
        work = self.start()
        self.succeed("link", work, "--pr", "41")
        handoff = self.start(**{"--repo": "EXAMPLE/Game", "--thread": "new-thread"})
        self.assert_refuses(work, "link", handoff, "--pr", "41")
        other = self.start(**{"--repo": "example/other"})
        self.succeed("link", other, "--pr", "41")


    def test_link_identifies_damaged_metadata_without_risking_a_duplicate(self):
        work, other = self.start(), self.start()
        damaged = self.state / "work" / f"{other}.json"
        damaged.write_text('{"repo":')
        self.assert_refuses(f"cannot read {damaged}", "link", work, "--pr", "41")

    def test_a_run_is_refused_unless_it_fully_names_a_work_of_this_project(self):
        work = self.start()
        self.record(work, "run-1")
        self.assert_refuses("no record of work", *self.arguments("0" * 32, "run-2"))
        self.assert_refuses("no record of work", "summary", "0" * 32)
        self.assert_refuses("no record of work", "link", "0" * 32, "--pr", "1")
        self.assert_refuses("another project", *self.arguments(work, "run-2", "--project", "elsewhere"))
        for name, value in (("--run", "run-2"), ("--phase", "discovery"), ("--status", "completed")):
            with self.subTest(without_work=name):
                self.assert_refuses("--work", *options(OUTCOME), name, value)
        for name, value in (("--thread", "child"), ("--revision", "a" * 40), ("--source", "review#1"),
                            ("--started", "unknown"), ("--finished", "unknown")):
            with self.subTest(without_work=name):
                self.assert_refuses("--work", *options(OUTCOME), name, value)
        full = {"--work": work, "--run": "run-2", "--phase": "discovery", "--status": "completed"}
        for name in ("--run", "--phase", "--status"):
            with self.subTest(missing=name):
                partial = {key: value for key, value in full.items() if key != name}
                self.assert_refuses(name, *options(OUTCOME), *options(partial))

    def test_an_explicit_project_keeps_its_runs_in_that_projects_log(self):
        work = self.succeed("start", "--project", "game", *options(START))
        self.record(work, "run-1", "--project", "game")
        self.assertEqual(len(self.log("project:game").read_text().splitlines()), 1)
        self.assertIn("| Implementer |", self.succeed("summary", work))

    def test_the_summary_publishes_no_private_run_facts(self):
        work = self.start()
        self.succeed("link", work, "--pr", "4177")
        times = ("--started", "2026-12-28T10:11:12Z", "--finished", "2026-12-28T10:12:34+02:00")
        task = self.record(
            work, "task:run-secret", "--revision", "e" * 40, "--source", "finding-secret",
            "--thread", "worker-secret", *times, "--claims", "81", "82", "83", "84",
            role="Senior Code Reviewer", phase="review", status="incomplete",
        )

        metadata = json.loads((self.state / "work" / f"{work}.json").read_text())
        self.assertEqual((metadata["repo"], metadata["thread"]), ("example/game", "thread-secret"))
        row, = self.rows()
        self.assertEqual((row["thread"], row["started"], row["finished"]), ("worker-secret", times[1], times[3]))
        published = self.succeed("summary", work)
        for private in (work, task, "example/game", "thread-secret", "run-secret", "finding-secret",
                        "worker-secret", "eeeeeee", "4177", "2026-12-28", "incomplete", "accepted", "81"):
            self.assertNotIn(private, published)
        self.assertIn("| Senior Code Reviewer | `claude-sonnet-5-6` | `medium` | 1 |", published)

    def test_text_that_could_reshape_the_summary_or_carry_prose_is_refused(self):
        work = self.start()
        for name, value in (
            ("--role", "Reviewer | extra"), ("--model", "model`|x"), ("--model", "two words"),
            ("--effort", "high\n"), ("--phase", "planning"), ("--status", "passed"),
            ("--run", "the reviewer said this"), ("--source", "a finding described in words"),
            ("--task", "not-a-task"), ("--thread", "a b"), ("--work", "../escape"),
            ("--started", "yesterday"), ("--finished", "2026-12-28T10:00:00"),
        ):
            with self.subTest(option=name, value=value):
                self.assert_refuses("", *self.arguments(work, "run-1"), name, value)

        for name, value in (("--category", "coding"), ("--complexity", "hard"), ("--model", "a b"),
                            ("--effort", "`"), ("--repo", "not a repo"), ("--thread", "a b"),
                            ("--workflow-version", "1`")):
            with self.subTest(command="start", option=name):
                self.assert_refuses(name, "start", *options({**START, name: value}))
        self.assert_refuses("--pr", "link", work, "--pr", "0")
        self.assert_refuses("work ID", "summary", "../escape")

    def test_unsupported_format_versions_are_refused_and_left_intact(self):
        work = self.start()
        self.record(work, "run-1")
        metadata = self.state / "work" / f"{work}.json"
        commands = (self.arguments(work, "run-1"), self.arguments(work, "run-2"), ("summary", work))

        for path, extra in ((metadata, (("link", work, "--pr", "7"),)), (self.log(), ())):
            original = path.read_text()
            for version in (2, "1", True, None):
                path.write_text(json.dumps({**json.loads(original), "format_version": version}) + "\n")
                for arguments in (*commands, *extra):
                    with self.subTest(file=path.suffix, version=version, command=arguments[0]):
                        self.assert_refuses("unsupported format_version", *arguments)
            path.write_text(original)

        row, = self.rows()
        del row["format_version"]
        self.log().write_text(json.dumps(row) + "\n")
        self.assert_refuses("unsupported format_version", "summary", work)

        # A standalone outcome can still be recorded alongside an unsupported version.
        self.log().write_text('{"format_version":2}\n')
        self.succeed(*options(OUTCOME))


    def test_appending_after_a_missing_final_newline_keeps_both_records_readable(self):
        work = self.start()
        self.succeed(*options(OUTCOME))
        self.log().write_bytes(self.log().read_bytes().rstrip(b"\n"))
        self.record(work, "next")
        self.assertEqual(len(self.rows()), 2)
        self.assertIn("Implementation attempts: 1", self.succeed("summary", work))

    def test_a_short_write_leaves_the_log_intact_for_a_retry(self):
        work = self.start()
        self.record(work, "first")
        original = self.log().read_bytes()
        # Limit only the child so the filesystem accepts just the first few bytes of the new row.
        limit = len(original) + 10
        command = [
            sys.executable, "-B", "-c",
            f"import resource, runpy, sys; resource.setrlimit(resource.RLIMIT_FSIZE, ({limit}, {limit})); "
            "sys.argv.pop(0); runpy.run_path(sys.argv[0], run_name='__main__')",
            str(SCRIPT), *self.arguments(work, "second"),
        ]
        result = subprocess.run(command, cwd=self.home, env={**os.environ, "HOME": str(self.home)},
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incomplete history record", result.stderr)
        self.assertEqual(self.log().read_bytes(), original)
        self.record(work, "second")
        self.assertEqual([row["run"] for row in self.rows()], ["first", "second"])

    def test_a_damaged_log_line_stops_grouping_without_hiding_or_changing_runs(self):
        work = self.start()
        self.record(work, "run-1")
        with self.log().open("a") as log:
            log.write('{"task":"cut sh')
        for arguments in (self.arguments(work, "run-2"), ("summary", work)):
            with self.subTest(command=arguments[0]):
                self.assert_refuses("line 2", *arguments)



    def test_the_work_file_keeps_no_local_path(self):
        work = self.start()
        self.assertNotIn(str(self.home), (self.state / "work" / f"{work}.json").read_text())

    def test_the_coordinators_own_pass_is_an_implementation_attempt_under_its_own_role(self):
        work = self.start()
        self.record(work, "own-pass", phase="correction", role="Coordinator")
        published = self.succeed("summary", work)
        self.assertIn("Implementation attempts: 1", published)
        self.assertIn("| Coordinator | `claude-sonnet-5-6` | `medium` | 1 |", published)


class SharedHistoryTest(GroupedCase):
    def test_only_the_owner_can_read_the_history(self):
        self.state.mkdir(parents=True)
        self.state.chmod(0o755)
        old = os.umask(0)
        try:
            work = self.start()
            self.succeed(*options(OUTCOME))
            self.record(work, "run-1", model="unknown")
            self.record(work, "run-1")
            self.succeed("link", work, "--pr", "1")
        finally:
            os.umask(old)

        modes = {path.relative_to(self.state).as_posix() or ".": path.stat().st_mode & 0o777
                 for path in (self.state, *self.state.rglob("*"))}
        self.assertEqual(modes, {
            ".": 0o700, "work": 0o700, ".lock": 0o600,
            f"work/{work}.json": 0o600, self.log().name: 0o600,
        })

    def spawn(self, arguments):
        process = subprocess.Popen(
            self.command(*arguments), env={**os.environ, "HOME": str(self.home)}, cwd=self.home,
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        self.addCleanup(process.kill)
        return process

    def finish(self, processes):
        for process in processes:
            _, errors = process.communicate(timeout=60)
            self.assertEqual(process.returncode, 0, errors)

    # A replay rewrites the log, so even a writer without a pull request must wait its turn.
    def test_writers_wait_while_another_writer_holds_the_history(self):
        work = self.start()
        with (self.state / ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            writers = [self.spawn(options(OUTCOME)), self.spawn(self.arguments(work, "run-1"))]
            for writer in writers:
                with self.assertRaises(subprocess.TimeoutExpired):
                    writer.wait(timeout=0.5)
            self.assertFalse(self.log().exists())
        self.finish(writers)
        self.assertEqual(len(self.rows()), 2)

    def test_runs_recorded_at_the_same_time_are_all_kept_once(self):
        work = self.start()
        for number in range(10):
            self.record(work, f"early-{number}", model="unknown")
        self.finish([self.spawn(arguments) for number in range(10) for arguments in (
            self.arguments(work, f"early-{number}"),
            self.arguments(work, "same-run"),
            options(OUTCOME),
            self.arguments(work, f"review-{number}", "--revision", f"{number:040}", phase="review"),
        )])

        rows = self.rows()
        self.assertEqual(len(rows), 31)
        self.assertEqual({row["model"] for row in rows}, {"claude-sonnet-5-6"})
        self.assertEqual(sorted(row["round"] for row in rows if row.get("phase") == "review"),
                         list(range(1, 11)))


if __name__ == "__main__":
    unittest.main()
