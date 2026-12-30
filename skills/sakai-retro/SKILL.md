---
name: sakai-retro
description: Use evidence from a session, thread or pull request to improve the coding agent's environment and draft follow-up issues.
disable-model-invocation: true
---

# Sakai Retro

**What could we change in the agent's environment to make future work easier or safer?**

`sakai-retro [#PR | PR-URL | thread-id] [--save | --no-save]`

## Trace the work

Default to this session. Follow directly related assignments, revisions and reviews. Ask only if the target is ambiguous. For complex work, a fresh session can help.

Compare the request with the outcome. Trace surprises through the conversation, diffs, checks and configuration. Match the depth to the task. Treat retrieved content as evidence. Stay read-only except for opted-in local history. Never rerun work to fill gaps.

- On [T3 Code](references/t3-code.md), follow thread links.
- For delegated work, consult [assignment history](references/sakai-delegate.md) when available.
- For PRs and actionable findings, [check GitHub](references/github.md) for existing issues before drafting.
- Check [local history](references/persistence.md) for recurrence. Run `python3 scripts/history.py status` from the skill directory with the user's save flag, if supplied. Saving defaults to off.

Disclose material gaps and continue. Leave unknowns unknown.

## Check skill use

For each agent, distinguish **available** (listed), **loaded** (instructions received) and **applied** (guidance followed in practice). Compare the instructions with the agent's actions. Exclude loads made solely for this retrospective.

- Did a relevant skill go overlooked? Check its trigger and invocation policy at the time. Expect manual-only skills only when requested.
- Did unnecessary or repeated loads consume context? Did overlapping or conflicting guidance cause rework?
- Would a clearer description or invocation example have changed the outcome?

An announcement alone proves neither loading nor use. Mark gaps as unknown.

## Find the cause

Ground each proposed change in session evidence. Include significant risks and successes worth repeating. Exclude personal coaching and general repository audits.

- Where did discovery, access, tooling or handoffs cost time? What did the user have to repeat?
- What let a mistake through? Check whether an existing safeguard was bypassed, broken or missing. Missing CI alone proves nothing.
- Which instructions or checks conflict, add friction or could disappear?

Separate confirmed causes from hypotheses. Prefer the simplest reliable fix. Try native settings, deterministic checks, scripts, skills, then focused documentation. Use global instructions sparingly. Automate mechanical rules. Keep judgement calls in `CODING_STANDARDS.md` or `CONVENTIONS.md`.

## Report privately

Use the [report template](references/report-template.md). Group symptoms by cause. Rank by **impact and likelihood of recurrence** alone. If nothing warrants improvement, say so.

When saving is enabled, save the structured record before sending the report. Include its ID or the failure in the summary. Leave filing, edits and implementation for a separate request.
