#!/usr/bin/env python3
"""Read or append private, structured retrospective findings."""

import argparse
from collections import deque
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tomllib
from uuid import uuid4


def directory(variable, fallback):
    base = Path(os.environ.get(variable, ""))
    return (base if base.is_absolute() else Path.home() / fallback) / "sakai-retro"


CONFIG = directory("XDG_CONFIG_HOME", ".config") / "config.toml"
HISTORY = directory("XDG_STATE_HOME", ".local/state") / "history.jsonl"


def enabled(override):
    if override is not None:
        return override
    try:
        config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return False
    except tomllib.TOMLDecodeError:
        raise ValueError("invalid config.toml") from None
    if type(config.get("save")) is not bool:
        raise ValueError("expected save = true or save = false in config.toml")
    return config["save"]


def fingerprint(key):
    return hashlib.sha256(key.encode()).hexdigest()


def validate(findings):
    """Accept only short cause keys, ratings, dispositions and issue references."""
    if not isinstance(findings, list):
        raise ValueError("expected a JSON array")
    levels = ("low", "medium", "high")
    for item in findings:
        if not isinstance(item, dict) or set(item) - {
            "key", "impact", "recurrence", "disposition", "issue"
        }:
            raise ValueError("unexpected finding fields")
        key = item.get("key")
        if not isinstance(key, str) or len(key) > 64 or not re.fullmatch(r"[a-z]+(-[a-z]+)*", key):
            raise ValueError("expected a short lowercase cause key")
        if item.get("impact") not in levels or item.get("recurrence") not in (*levels, "unknown"):
            raise ValueError("invalid impact or recurrence")
        disposition = item.get("disposition")
        if disposition not in ("new", "amend", "covered", "resolved", "private"):
            raise ValueError("invalid disposition")
        if "issue" in item or disposition in ("amend", "covered"):
            issue = item.get("issue")
            if not isinstance(issue, str) or not re.fullmatch(
                r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9_.-]{1,100}#[1-9][0-9]*", issue
            ):
                raise ValueError("expected an issue reference like owner/repo#42")


def open_history(write):
    if write:
        if any((parent / ".git").exists() for parent in HISTORY.resolve().parents):
            raise ValueError("choose a state directory outside Git checkouts")
        HISTORY.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory_info = HISTORY.parent.lstat()
    if not stat.S_ISDIR(directory_info.st_mode) or directory_info.st_mode & 0o077:
        raise ValueError("expected a private sakai-retro state directory (0700)")
    flags = os.O_RDWR | os.O_CREAT | os.O_APPEND if write else os.O_RDONLY
    fd = os.open(HISTORY, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    file = os.fdopen(fd, "a+b" if write else "rb")
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or info.st_nlink != 1:
            raise ValueError("expected a private history file (0600)")
        fcntl.flock(fd, fcntl.LOCK_EX if write else fcntl.LOCK_SH)
        return file
    except BaseException:
        file.close()
        raise


def recent(project):
    try:
        file = open_history(False)
    except FileNotFoundError:
        return
    matches = deque(maxlen=20)
    with file:
        for line in file:
            item = json.loads(line)
            if not isinstance(item, dict) or item.get("version") != 1:
                raise ValueError("unsupported history format")
            if item.get("project") == project:
                validate(item.get("findings"))
                matches.append(item)
    for item in reversed(matches):
        print(json.dumps(item))


def record(project, target):
    findings = json.load(sys.stdin)
    validate(findings)
    item = {
        "version": 1,
        "id": uuid4().hex,
        "time": datetime.now(timezone.utc).isoformat(),
        "project": project,
        "target": fingerprint(target) if target else None,
        "findings": findings,
    }
    data = (json.dumps(item, separators=(",", ":")) + "\n").encode()
    with open_history(True) as file:
        size = file.seek(0, os.SEEK_END)
        if size and os.pread(file.fileno(), 1, size - 1) != b"\n":
            raise ValueError("history ends with an incomplete record")
        if os.write(file.fileno(), data) != len(data):
            os.ftruncate(file.fileno(), size)
            raise OSError("incomplete write")
    print(item["id"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("command", choices=["status", "recent", "record"])
    parser.add_argument("--save", action=argparse.BooleanOptionalAction)
    parser.add_argument("--project", help="stable project key, e.g. owner/repo")
    parser.add_argument("--target", help="optional PR or thread key")
    args = parser.parse_args()
    if args.command == "status":
        print("save" if enabled(args.save) else "no-save")
    elif not args.project:
        parser.error("--project is required for recent and record")
    elif args.command == "recent":
        recent(fingerprint(args.project))
    elif enabled(args.save):
        record(fingerprint(args.project), args.target)
    else:
        print("no-save")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"history: {error}")
