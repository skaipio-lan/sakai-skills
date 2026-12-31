# Sakai skills

Eight skills for Codex and Claude covering brainstorming, code review, pull requests,
issue triage, delegation, editing and retrospectives.

| Skill | Purpose |
| --- | --- |
| [sakai-brainstorming](skills/sakai-brainstorming/SKILL.md) | Clarify goals, compare approaches and agree on a design before building. |
| [sakai-code-review](skills/sakai-code-review/SKILL.md) | Review bugs, standards, scope, tests and readiness, then give a merge verdict. |
| [sakai-delegate](skills/sakai-delegate/SKILL.md) | Select workers for authorised assignments and record outcomes. |
| [sakai-humanize](skills/sakai-humanize/SKILL.md) | Edit AI-sounding prose while preserving the writer's voice and meaning. |
| [sakai-issue-audit](skills/sakai-issue-audit/SKILL.md) | Audit open issues on explicit request. |
| [sakai-pr-comment](skills/sakai-pr-comment/SKILL.md) | Draft findings and replies, then post approved comments. |
| [sakai-pr-review](skills/sakai-pr-review/SKILL.md) | Review a diff for bugs, standards and compliance with the spec. |
| [sakai-retro](skills/sakai-retro/SKILL.md) | Identify improvements to the agent's environment and draft follow-up issues. |

## Install locally

Use Git and Python 3.11 or newer on a Unix-like system with symlink support.

```sh
git clone https://github.com/skaipio-lan/sakai-skills.git
cd sakai-skills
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

The former `my-humanizer` command is now `sakai-humanize`. Other former
`my-` commands now use `sakai-` with the same suffix. Update
project instructions, scripts and saved prompts that use the old commands
or paths. For example, use `$sakai-delegate` in Codex or `/sakai-delegate` in
Claude. There are no aliases for the old commands.

## Run a retrospective

Invoke `$sakai-retro` in Codex or `/sakai-retro` in Claude. Default to the
current session or supply a PR number, PR URL or thread ID. For example,
`/sakai-retro #42 --no-save` reviews PR 42 without saving a record.

The [private report](skills/sakai-retro/references/report-template.md) shows
which skills agents loaded and how they used them. It ranks improvements by
impact and recurrence, then drafts issues and amendments for your review.
It can use T3 Code, GitHub and `sakai-delegate` history when available.
Filing and fixes are separate requests.

Saving is off by default. Use `--save` once or set `save = true` in
`~/.config/sakai-retro/config.toml` for future runs. Explicit flags win.
The [history helper](skills/sakai-retro/references/persistence.md) stores
structured findings in `~/.local/state/sakai-retro/history.jsonl`.
Absolute `XDG_CONFIG_HOME` and `XDG_STATE_HOME` override those base directories.

Adapted from [Matt Pocock's retro](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro)
under the [MIT license](skills/sakai-retro/LICENSE).

## Customise delegation profiles

The installer creates symlinks, so editing the installed
[profiles.yaml](skills/sakai-delegate/profiles.yaml) changes the checkout.
Create a personal copy outside Git with the following command.

```sh
sh ~/.agents/skills/sakai-delegate/profiles.sh --init
```

Edit the file at the printed path. It defaults to
`~/.config/sakai-delegate/profiles.yaml` and honours an absolute
`XDG_CONFIG_HOME`. Repeating `--init` preserves an existing copy. If you
copied the skill to another location, use the script in that directory.

Change the provider, model, effort or instructions for any role. Keep the
existing role names for the history recorder and preserve the two-space
indentation and unquoted role headings used by the lookup script.
Check the result by listing the roles and reading one in full.

```sh
sh ~/.agents/skills/sakai-delegate/profiles.sh
sh ~/.agents/skills/sakai-delegate/profiles.sh "Code Reuse Reviewer"
```

The personal file replaces the entire catalogue across projects. Changes
take effect on the next lookup. After updating the skill, compare your copy
with the bundled file to pick up new roles or instructions. Move the personal
file aside to resume using the bundled defaults.

## Third-party skills

`sakai-brainstorming` adapts [Jesse Vincent’s Superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming)
under the [MIT license](skills/sakai-brainstorming/LICENSE). It explores the
project first and searches the web only with your permission.
The [visual companion](skills/sakai-brainstorming/visual-companion.md) uses
inline HTML in T3 Code. With explicit consent, a supervised local Node.js
server can open an interactive browser tab with live reload and temporary
click feedback. An [offline preview](skills/sakai-brainstorming/offline-preview.md)
works without a server. Confirm choices in chat.
The skill hands approved designs to the separately
installed [writing-plans](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-plans)
skill (`superpowers:writing-plans`).

If both brainstorming skills are installed, add this preference to
`AGENTS.md` or `CLAUDE.md` to make the Sakai version the default.

> Use `sakai-brainstorming` for brainstorming unless I explicitly request `superpowers:brainstorming`.

Two bundled `sakai-delegate` profiles reference separately installed skills.
The installer only links the Sakai skills. Make the following skills available
to the worker using the profile or customise the profile to use your own tools.

| Profile | Skill | Source | Use |
| --- | --- | --- | --- |
| PR Summary Writer | `pr` | [mattpocock/skills](https://github.com/mattpocock/skills) | Required by the default instructions for drafting PR bodies. |
| Product Designer | `grill-me` | [mattpocock/skills](https://github.com/mattpocock/skills) | Optional planning aid. The installed `grill-me` forwards to `grilling` from the same collection. |
| Product Designer | `brainstorming` | [obra/superpowers](https://github.com/obra/superpowers) | Optional help exploring designs. |

## Local data

Run the installer before using the delegation recorder. On a machine with existing
history, `~/.local/state/sakai-delegate` links to `~/.local/state/my-delegate`.
Keep the original data directory and its lock in place. If both paths contain
separate histories, the installer stops. Back up and reconcile them privately.
On a fresh machine, the recorder creates the new directory on first use.

Keep logs, account data, credentials and backups outside the checkout.

## Add or change a skill

Create `skills/sakai-<name>/SKILL.md` with a matching YAML `name` and a
`description` that explains when to use it. Keep supporting files beside the
entry point, use relative links and update cross-references. Run the installer
for new skills. Existing links pick up file edits directly.

Use a Python interpreter with PyYAML. The companion tests also need Node.js,
Bash and Unix `ps`. They use a temporary loopback listener and a stand-in
for the desktop browser.

```sh
python3 -B -m unittest test_install test_companion
python3 -B -m unittest discover -s skills/sakai-delegate
./install.py --check
```

Issue audit and retro require explicit invocation. Keep Claude's
`disable-model-invocation: true` and Codex's `allow_implicit_invocation: false`.
Codex's standalone frontmatter validator flags the Claude field.
