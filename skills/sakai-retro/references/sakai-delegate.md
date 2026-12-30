# Delegated work

Use existing records only. Never invoke delegation or change its history.

- Match the work ID, exact repository and PR, or coordinator thread in `~/.local/state/sakai-delegate/work/<id>.json`. Read only matching runs from `<project>.jsonl` in the parent directory using the record's `project` and the run's `work` ID. For older ungrouped runs require a verified task link.
- Preserve the original complexity estimate. Distinguish requested models from verified execution. Keep retries with their task. Separate failed launches from interrupted work and completed attempts.
- Compare each review with the revision examined. Count a defect once, credit all who found it and trace the fix. Separate false alarms, deferred suggestions, missed defects and new regressions.
- Before blaming a model, check the brief, context, tools, quota and verification. One incident cannot justify a profile change. Leave model comparisons to a separate analysis.

Report only what informs an environmental improvement. Never infer time, usage or cost from missing data or shared quotas.
