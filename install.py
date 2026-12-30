#!/usr/bin/env python3
"""Link this checkout into the local skill directories without replacing files."""

import argparse
from pathlib import Path


def install(home, check):
    sources = sorted(Path(__file__).resolve().parent.glob("skills/sakai-*/SKILL.md"))
    if not sources:
        raise SystemExit("No skills found in this checkout.")

    # Codex already scans .agents. A second link under .codex would duplicate it.
    roots = [home / ".agents/skills", home / ".claude/skills"]
    if (home / ".claude-personal").is_dir():
        roots.append(home / ".claude-personal/skills")

    links = {}
    conflicts = []
    state = home / ".local/state"
    previous = state / "my-delegate"
    current = state / "sakai-delegate"
    for path in (previous, current):
        if (path.exists() or path.is_symlink()) and not path.is_dir():
            conflicts.append(path)
    if previous.is_dir() and previous.resolve() != current.resolve():
        # Keep the original directory, including its lock and private permissions.
        links[current] = previous

    for entry in sources:
        source = entry.parent
        name = source.name
        old_names = [name.replace("sakai-", "my-", 1)]
        if name == "sakai-humanize":
            old_names.append("my-humanizer")
        for root in [*roots, home / ".codex/skills"]:
            for old_name in old_names:
                old = root / old_name
                if old.exists() or old.is_symlink():
                    conflicts.append(old)
        duplicate = home / ".codex/skills" / name
        if duplicate.exists() or duplicate.is_symlink():
            conflicts.append(duplicate)
        for root in roots:
            links[root / name] = source

    missing = {}
    for link, source in links.items():
        if link.is_symlink() and link.resolve() == source.resolve():
            continue
        if link.exists() or link.is_symlink():
            conflicts.append(link)
        else:
            missing[link] = source

    if conflicts:
        raise SystemExit("Resolve existing paths before installing\n" + "\n".join(map(str, conflicts)))
    if check and missing:
        raise SystemExit("Missing links\n" + "\n".join(map(str, missing)))
    for link, source in missing.items():
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(source, target_is_directory=True)
    print(f"{len(sources)} skills in {len(roots)} locations, {len(missing)} new links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify links without writing anything")
    install(Path.home(), parser.parse_args().check)
