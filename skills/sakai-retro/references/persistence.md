# Private history

From the skill directory, run `python3 scripts/history.py` with the commands below. Pass the user's explicit `--save` or `--no-save` to both `status` and `record`. Otherwise the helper reads `save = true` or `save = false` from `~/.config/sakai-retro/config.toml`. Default off.

- `status` prints `save` or `no-save`. It writes nothing.
- `recent --project OWNER/REPO` returns the last 20 saved retrospectives for this project, newest first. Compare cause keys and recheck relevant issues. Repeated reports about one target are one event.
- Only when enabled, call `record --project OWNER/REPO` once with a JSON array on stdin. Add `--target pr:42` or `--target thread:ID` when known. Prefer the PR for a multi-session task. Use a stable project key when no repository exists.

```json
[
  {"key":"missing-review-context","impact":"high","recurrence":"medium","disposition":"amend","issue":"example/project#42"}
]
```

Use a generic cause key of up to 64 lowercase letters and hyphens. Reuse matching keys. Rate impact and recurrence `low`, `medium` or `high`. Recurrence may be `unknown`.

Use `new`, `amend`, `covered` or `resolved` for issue dispositions. Include an issue reference for `amend` and `covered`. Use `private` for local-only actions. Send `[]` for no findings.

Never pass report text, source, paths, personal data or secrets. The helper hashes project and target keys. Cause keys and issue references remain readable. It appends a versioned record with a unique ID and UTC time to `~/.local/state/sakai-retro/history.jsonl`. Absolute `XDG_CONFIG_HOME` and `XDG_STATE_HOME` override the respective base directories. Keep both outside repositories.

If history is unavailable, finish the report and disclose the gap. Never retry by changing the user's settings.
