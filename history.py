"""Append one structured delegation outcome. Print the task ID for retries."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone
from uuid import uuid4


ROLES = (
    "Advanced Implementer",
    "Architecture Reviewer",
    "Code Reuse Reviewer",
    "Code Reviewer",
    "Codebase Explorer",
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


def append(record, project):
    directory = Path.home() / ".local/state/my-delegate"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    filename = hashlib.sha256(os.fsencode(project)).hexdigest() + ".jsonl"
    flags = os.O_APPEND | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW
    payload = (json.dumps(record, separators=(",", ":")) + "\n").encode()
    fd = os.open(directory / filename, flags, 0o600)
    try:
        if os.write(fd, payload) != len(payload):
            raise OSError("Incomplete history record")
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", help="explicit stable project key")
    parser.add_argument("--paseo", help="serverId/projectId for non-Git work")
    parser.add_argument("--task", default=uuid4().hex)
    parser.add_argument("--role", required=True, choices=ROLES)
    parser.add_argument("--model", required=True, help="actual model ID, or unknown")
    parser.add_argument("--effort", required=True, help="actual thinking option ID, or unknown")
    for field, values in {
        "category": "code debug review docs planning design research issues exploration",
        "spec": "clear partial unclear unknown",
        "complexity": "routine ordinary complex exceptional",
        "verification": "tests review both manual failed unverified",
        "corrections": "none minor substantial unknown",
        "outcome": "accepted escalated blocked failed unverified",
        "reason": "none context tooling scope reasoning capability quota unavailable other",
    }.items():
        parser.add_argument("--" + field, choices=values.split(), required=True)
    parser.add_argument("--claims", nargs=4, type=int,
                        metavar=("CONFIRMED", "FALSE_ALARMS", "MISSED", "UNRESOLVED"))
    args = vars(parser.parse_args())
    if not re.fullmatch("[0-9a-f]{32}", args["task"]):
        parser.error("Use a task ID printed by a previous call")
    for key in ("model", "effort"):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", args[key]):
            parser.error("Invalid " + key + " ID")
    claims = args.pop("claims")
    if claims:
        if min(claims) < 0:
            parser.error("Claim counts must be non-negative")
        args["claims"] = dict(zip(("confirmed", "false_alarms", "missed", "unresolved"), claims))
    key = identity(".", args.pop("project"), args.pop("paseo"))
    args["time"] = datetime.now(timezone.utc).isoformat()
    append(args, key)
    print(args["task"])


if __name__ == "__main__":
    main()
