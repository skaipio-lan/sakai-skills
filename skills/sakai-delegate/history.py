"""Append one structured delegation outcome. Print the task ID for retries.

Runs may also be grouped by pull request. Only the output of `summary` is meant for publication.
"""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4


ROLES = (
    "Advanced Implementer",
    "Architecture Reviewer",
    "Code Reuse Reviewer",
    "Code Reviewer",
    "Codebase Explorer",
    "Coordinator",
    "Debugger",
    "Documentation Architect",
    "Documentation Editor",
    "Documentation Reviewer",
    "Documentation Writer",
    "Expert Implementer",
    "Implementation Planner",
    "Implementer",
    "Issue Manager",
    "Library Reviewer",
    "PR Summary Writer",
    "Product Designer",
    "Researcher",
    "Routine Implementer",
    "Senior Code Reviewer",
    "Senior Debugger",
    "Senior Implementer",
    "Software Architect",
    "Specification Reviewer",
    "Specification Writer",
    "Technical Problem Solver",
    "Test Reviewer",
    "UI Designer",
    "Native",
    "Unknown",
)
FORMAT_VERSION = 1
CATEGORIES = "code debug review docs planning design research issues exploration".split()
COMPLEXITIES = "routine ordinary complex exceptional".split()
REVIEW_PHASES = ("review", "recheck")
PHASES = ("discovery", "implementation", "correction", *REVIEW_PHASES)
STATUSES = "completed failed incomplete launch_failed".split()


def matching(pattern, expected):
    def check(value):
        if not re.fullmatch(pattern, value):
            raise argparse.ArgumentTypeError("expected " + expected)
        return value

    return check


work_id = matching("[0-9a-f]{32}", "the 32-character work ID that start printed")
token = matching(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", "a model or effort ID, or unknown")
opaque_id = matching(r"[A-Za-z0-9][A-Za-z0-9._:%/#@+=~-]{0,199}", "an ID without spaces")
repository = matching(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)+", "OWNER/REPO")
positive_digits = matching("[1-9][0-9]*", "a positive number")


def positive(value):
    return int(positive_digits(value))


def timestamp(value):
    if value == "unknown":
        return value
    try:
        if datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo:
            return value
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected an ISO 8601 time with its UTC offset, or unknown")


def commit(value):
    if value not in ("unknown", "none") and not re.fullmatch("[0-9a-fA-F]{40}", value):
        raise argparse.ArgumentTypeError("use the full commit SHA, all 40 characters")
    return value.lower()


def identity(root, project=None, paseo=None):
    if project:
        return "project:" + project
    path = Path(root).resolve()
    git = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=path, text=True, capture_output=True,
    )
    if git.returncode == 0:
        return "git:" + str(Path(git.stdout.rstrip("\n")).resolve())
    return "paseo:" + paseo if paseo else "root:" + str(path)


def state():
    return Path.home() / ".local/state/sakai-delegate"


def project_hash(project):
    return hashlib.sha256(os.fsencode(project)).hexdigest()


def log_path(project):
    """Take a project's hash, which names its log without revealing a local path."""
    return state() / (project + ".jsonl")


def private_directory(path):
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.chmod(0o700)


@contextmanager
def locked():
    """Let one command at a time use the history. Every write needs this, or a rewrite can drop it."""
    private_directory(state())
    flags = os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW
    with os.fdopen(os.open(state() / ".lock", flags, 0o600), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def append(record, project):
    flags = os.O_APPEND | os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW
    payload = encode(record)
    fd = os.open(log_path(project), flags, 0o600)
    try:
        size = os.fstat(fd).st_size
        if size and os.pread(fd, 1, size - 1) != b"\n":
            payload = b"\n" + payload
        if os.write(fd, payload) != len(payload):
            os.ftruncate(fd, size)
            raise OSError("Incomplete history record")
    finally:
        os.close(fd)


def work_path(work):
    return state() / "work" / (work + ".json")


def check_version(record, name):
    version = record.get("format_version")
    if type(version) is not int or version != FORMAT_VERSION:
        sys.exit(f"history: {name} has an unsupported format_version: {version!r}")


def load_work(work):
    path = work_path(work)
    try:
        item = json.loads(path.read_text())
    except FileNotFoundError:
        sys.exit(f"history: there is no record of work {work}")
    except (OSError, ValueError) as error:
        sys.exit(f"history: cannot read {path}: {error}")
    if not isinstance(item, dict):
        sys.exit(f"history: cannot read {path}: expected a JSON object")
    check_version(item, f"work {work}")
    return item


def save_work(work, item):
    """Replace the file in one step, so an interrupted write keeps the old one."""
    path = work_path(work)
    private_directory(path.parent)
    replace(path, json.dumps(item).encode())


def replace(path, payload):
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(payload)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def read_log(project):
    """Return the log's lines and rows. Rows of runs without a work have no format_version."""
    path = log_path(project)
    lines = path.read_bytes().splitlines(keepends=True) if path.exists() else []
    rows = []
    for number, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except ValueError:
            sys.exit(f"history: cannot read line {number} of {path}")
        if "work" in row or "format_version" in row:
            check_version(row, f"line {number} of {path}")
        rows.append(row)
    return lines, rows


def work_runs(work, project):
    return [row for row in read_log(project)[1] if row.get("work") == work]


def started_in(run, phases):
    return run["phase"] in phases and run["status"] != "launch_failed"


def examined_commit(run):
    return started_in(run, REVIEW_PHASES) and run["revision"] != "none"


def reviewed_commits(runs):
    """Return each reviewed commit once, in the order the reviews were first recorded."""
    return list(dict.fromkeys(run["revision"] for run in runs if examined_commit(run)))


def merge(row, facts):
    """Fill in what was unknown, but never change a known fact. Return whether the row changed."""
    changed = False
    for name, value in facts.items():
        if value in (None, "unknown") or value == row.get(name):
            continue
        if row.get(name) not in (None, "unknown"):
            sys.exit(f"history: run {row['run']} conflicts with its recorded {name}")
        row[name] = value
        changed = True
    return changed


def record_run(facts, project):
    """Keep one row for each run of a work. Return the run's task ID."""
    if load_work(facts["work"])["project"] != project:
        sys.exit("history: this work belongs to another project. Run from its checkout "
                 "or repeat the --project or --paseo used to start it")
    lines, rows = read_log(project)
    runs = []
    for index, row in enumerate(rows):
        if row.get("work") != facts["work"]:
            continue
        runs.append(row)
        if row["run"] != facts["run"]:
            continue
        if merge(row, facts):
            lines[index] = encode(row)
            replace(log_path(project), b"".join(lines))
        return row["task"]
    facts["task"] = facts["task"] or uuid4().hex
    reviewing = examined_commit(facts)
    facts["round"] = reviewed_commits([*runs, facts]).index(facts["revision"]) + 1 if reviewing else None
    append({**facts, "time": now()}, project)
    return facts["task"]


def encode(row):
    return (json.dumps(row, separators=(",", ":")) + "\n").encode()


def now():
    return datetime.now(timezone.utc).isoformat()


def start(args):
    work = uuid4().hex
    project = project_hash(identity(".", args.pop("project"), args.pop("paseo")))
    save_work(work, {"format_version": FORMAT_VERSION, "project": project, **args})
    print(work)


def link(args):
    item = load_work(args["work"])
    pr = args["pr"]
    if item.get("pr", pr) != pr:
        sys.exit(f"history: this work is already linked to PR {item['pr']}")
    for path in work_path(args["work"]).parent.glob("*.json"):
        if path.stem == args["work"]:
            continue
        other = load_work(path.stem)
        if other.get("pr") == pr and other["repo"].lower() == item["repo"].lower():
            sys.exit(f"history: PR {pr} is already linked to work {path.stem}")
    save_work(args["work"], {**item, "pr": pr})


def summary(args):
    item = load_work(args["work"])
    runs = work_runs(args["work"], item["project"])
    rows = Counter((run["role"], run["model"], run["effort"]) for run in runs)
    attempts = sum(started_in(run, ("implementation", "correction")) for run in runs)
    lines = [
        "<details>",
        "<summary>Agent assignments</summary>",
        "",
        f"- Category: {item['category']}",
        f"- Complexity: {item['complexity']}",
        f"- Workflow version: {item['workflow_version']}",
        f"- Initial coordinator: `{item['model']}`, effort `{item['effort']}`",
        f"- Implementation attempts: {attempts}",
        f"- Review rounds: {len(reviewed_commits(runs))}",
        "",
        "| Role | Model | Effort | Runs |",
        "| --- | --- | --- | ---: |",
        *[f"| {role} | `{model}` | `{effort}` | {count} |" for (role, model, effort), count in rows.items()],
        "",
        "</details>",
    ]
    print("\n".join(lines))


def command(argv):
    """Run a command that manages the work which groups a pull request's runs."""
    parser = argparse.ArgumentParser(prog="history.py", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)

    def add(handler, description):
        added = commands.add_parser(handler.__name__, help=description, allow_abbrev=False)
        added.set_defaults(handler=handler)
        return added

    starting = add(start, "start grouping one change's runs, before the work begins")
    starting.add_argument("--project", help="explicit stable project key")
    starting.add_argument("--paseo", help="serverId/projectId for non-Git work")
    starting.add_argument("--repo", type=repository, required=True)
    starting.add_argument("--thread", type=opaque_id, required=True)
    starting.add_argument("--workflow-version", type=positive, required=True, help="supplied by the project")
    starting.add_argument("--category", choices=CATEGORIES, required=True)
    starting.add_argument("--complexity", choices=COMPLEXITIES, required=True)
    starting.add_argument("--model", type=token, required=True, help="the coordinator's model")
    starting.add_argument("--effort", type=token, required=True, help="the coordinator's effort")
    linking = add(link, "attach the work to its pull request")
    linking.add_argument("work", type=work_id)
    linking.add_argument("--pr", type=positive, required=True)
    add(summary, "print the pull request block").add_argument("work", type=work_id)

    args = vars(parser.parse_args(argv))
    del args["command"]
    handler = args.pop("handler")
    with locked():
        handler(args)


def check_grouping(parser, grouping):
    given = [name for name, value in grouping.items() if value is not None]
    if not given:
        return
    if not grouping["work"]:
        parser.error("--" + given[0] + " only applies to a run grouped with --work")
    missing = ["--" + name for name in ("run", "phase", "status") if not grouping[name]]
    if missing:
        parser.error("--work also needs " + ", ".join(missing))
    if started_in(grouping, REVIEW_PHASES) and grouping["revision"] in (None, "unknown"):
        parser.error("Use --revision with the full commit SHA, or none if no commit was examined")


def outcome_parser():
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog="To group a pull request's runs, see `start --help`, `link --help` and `summary --help`.",
    )
    parser.add_argument("--project", help="explicit stable project key")
    parser.add_argument("--paseo", help="serverId/projectId for non-Git work")
    parser.add_argument("--work", type=work_id, help="group this run under a pull request's work")
    parser.add_argument("--run", type=opaque_id)
    parser.add_argument("--phase", choices=PHASES)
    parser.add_argument("--status", choices=STATUSES)
    parser.add_argument("--thread", type=opaque_id, help="the thread that ran this assignment")
    parser.add_argument("--revision", type=commit, help="full commit SHA, or none if no commit was examined")
    parser.add_argument("--started", type=timestamp)
    parser.add_argument("--finished", type=timestamp)
    parser.add_argument("--source", type=opaque_id, nargs="+", action="extend",
                        help="review findings that led to a correction")
    parser.add_argument("--task", help="reuse the printed ID for a retry")
    parser.add_argument("--role", required=True, choices=ROLES)
    parser.add_argument("--model", required=True, help="actual model ID, or unknown")
    parser.add_argument("--effort", required=True, help="actual thinking option ID, or unknown")
    for field, values in {
        "category": CATEGORIES,
        "spec": "clear partial unclear unknown".split(),
        "complexity": COMPLEXITIES,
        "verification": "tests review both manual failed unverified".split(),
        "corrections": "none minor substantial unknown".split(),
        "outcome": "accepted escalated blocked failed unverified".split(),
        "reason": "none context tooling scope reasoning capability quota unavailable other".split(),
    }.items():
        parser.add_argument("--" + field, choices=values, required=True)
    parser.add_argument("--claims", nargs=4, type=int,
                        metavar=("CONFIRMED", "FALSE_ALARMS", "MISSED", "UNRESOLVED"))
    return parser


def main():
    if sys.argv[1:2] and sys.argv[1] in ("start", "link", "summary"):
        return command(sys.argv[1:])
    parser = outcome_parser()
    args = vars(parser.parse_args())
    grouping = {name: args.pop(name) for name in
                ("work", "run", "phase", "status", "thread", "revision", "started", "finished", "source")}
    if args["task"] is not None and not re.fullmatch("[0-9a-f]{32}", args["task"]):
        parser.error("Use a task ID printed by a previous call")
    for key in ("model", "effort"):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", args[key]):
            parser.error("Invalid " + key + " ID")
    claims = args.pop("claims")
    if claims:
        if min(claims) < 0:
            parser.error("Claim counts must be non-negative")
        args["claims"] = dict(zip(("confirmed", "false_alarms", "missed", "unresolved"), claims))
    check_grouping(parser, grouping)
    project = project_hash(identity(".", args.pop("project"), args.pop("paseo")))
    with locked():
        if grouping["work"]:
            task = record_run({"format_version": FORMAT_VERSION, **grouping, **args}, project)
        else:
            task = args["task"] = args["task"] or uuid4().hex
            append({**args, "time": now()}, project)
    print(task)


if __name__ == "__main__":
    main()
