# Sakai skills

This local Git checkout is the source for personal skills. Edit the files under
`skills/` and keep this repository local.

| Skill | Purpose |
| --- | --- |
| [sakai-code-review](skills/sakai-code-review/SKILL.md) | Review bugs, standards, scope, tests and readiness, then give a merge verdict. |
| [sakai-delegate](skills/sakai-delegate/SKILL.md) | Select workers for authorised assignments and record outcomes. |
| [sakai-issue-audit](skills/sakai-issue-audit/SKILL.md) | Audit open issues on explicit request. |
| [sakai-pr-comment](skills/sakai-pr-comment/SKILL.md) | Draft findings and replies, then post approved comments. |
| [sakai-pr-review](skills/sakai-pr-review/SKILL.md) | Review a diff for bugs, standards and compliance with the spec. |

The two PR review installations were identical. The three-axis PR review and
five-axis code review have distinct briefs. Downloaded skills (including
`retro` from `mattpocock/skills`), Paseo's bundled skills, built-ins, synced
skills and project-specific skills stay with their existing owners.

## Install locally

Run from the checkout with Python 3.11 or newer.

```sh
./install.py
./install.py --check
```

The installer links each skill into `~/.agents/skills` for Codex and
`~/.claude/skills` for Claude. It also links into `~/.claude-personal/skills`
when that profile exists. Codex already reads the shared directory, so leave
`~/.codex/skills` alone. Repeating the install leaves correct links unchanged.
The check only reports missing links and conflicts.

If a path conflicts, compare its contents with the checkout first. Preserve
any local edits and move old registrations outside the skill directories.
When moving this checkout or retiring a skill, remove only links you have
verified point to the old location. Run the installer again and start a fresh
session to refresh cached skill lists.

Each former `my-` command now uses `sakai-` with the same suffix. Update
project instructions, scripts and saved prompts that use the old commands
or paths. For example, use `$sakai-delegate` in Codex or `/sakai-delegate` in
Claude. There are no aliases for the old commands.

## Local data

Run the installer before using the recorder. On a machine with existing
history, `~/.local/state/sakai-delegate` links to `~/.local/state/my-delegate`.
Keep the original data directory and its lock in place. If both paths contain
separate histories, the installer stops. Back up and reconcile them privately.
On a fresh machine, the recorder creates the new directory on first use.

[profiles.yaml](skills/sakai-delegate/profiles.yaml) controls model and effort
preferences. Inspect `git diff` before staging changes so local preferences
stay separate from intentional catalogue changes. Keep logs, account data,
credentials and backups outside the checkout.

## Add or change a skill

Create `skills/sakai-<name>/SKILL.md` with a matching YAML `name` and a
`description` that explains when to use it. Keep supporting files beside the
entry point, use relative links and update cross-references. Run the installer
for new skills. Existing links pick up file edits directly.

Run both suites with a Python interpreter that includes PyYAML. On this host
the system interpreter provides it. The tests use temporary homes.

```sh
/usr/bin/python3 -B -m unittest test_install
/usr/bin/python3 -B -m unittest discover -s skills/sakai-delegate
./install.py --check
```

Issue audit keeps Claude's `disable-model-invocation` setting and Codex's
`allow_implicit_invocation: false` policy. Codex's standalone frontmatter
validator flags the Claude field. The installation tests check both settings.
