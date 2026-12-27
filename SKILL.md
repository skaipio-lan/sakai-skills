---
name: my-delegate
description: Use when the human requests delegation, a project delegation skill hands off work, or an authorised subagent needs a suitable model and thinking level under subscription limits.
---

# Delegate one task

Use this skill for authorised delegation. Select one attached worker by default. Keep the parent conversation and manually launched agents unchanged. A request to choose a model alone warrants a recommendation only. Never delegate merely to collect evaluation data.

## Establish the assignment

Read applicable project instructions, especially “Delegation” in the root `AGENTS.md`. Classify by the main deliverable. Obey mandatory restrictions, explicit pins, exclusions and thinking limits. If they conflict, explain the conflict before launching. Apply caller preferences first, then project defaults, then the profile preferences. Use Low through High unless the caller specifies otherwise. Keep fixed choices even under quota pressure. Explain any unavailable required setting and ask which constraint to relax.

For a full reuse review, launch two independent assignments in parallel. Prefer Sol as Library Reviewer for web research and Opus as Code Reuse Reviewer for local code. Give both the same requirements and combine their evidence before recommending a solution. Respect research limits and report any missing coverage. If the caller already split the work or requested only one part, launch only the assigned role.

## Choose a role

Use the [profile catalogue](profiles.yaml) beside this file. Set the shell variable `skill` to the absolute directory containing this copy of `SKILL.md`. Run the following from the target checkout to see the roles and their routing notes without loading every prompt.

```sh
grep -E '^  [^ ]|^    when:' "$skill/profiles.yaml"
```

Read the selected entry in full. For example, this command reads the Implementer profile through the end of its instructions, including paragraph breaks.

```sh
awk '/^  [^ ]/ { show = ($0 == "  Implementer:") } show' "$skill/profiles.yaml"
```

Use the role’s `instructions` within the assignment’s authority and project rules. The provider, model and effort are preferences. Keep the role when substituting a verified, eligible model. If the catalogue is unavailable, report the gap and use the project’s standalone selection rules without calling this skill again.

Assess remaining decisions, intrinsic complexity and impact of mistakes. Low suits prescribed changes with obvious checks. Medium suits ordinary decisions. High suits ambiguity, interacting invariants and difficult verification. A precise plan for a risky migration still warrants High. A ready specification grants no permission to implement or publish.

For debugging, pass the exact permission boundary. For diagnosis only, require evidence and a remedy without file edits. When a fix is authorised, diagnose, fix and check regressions in the same context. Resume that worker for later permission if available. If cause and remedy are already known, select an implementer directly.

For delegated reviews use one fresh context by default. When a project calls for a Specification Reviewer after implementation, include the project’s review criteria in the handoff. Ask the reviewer to check the implementation against the agreed requirements for missing, incorrect or unrequested behaviour. Ignore the implementing model and provider. Supply requirements, relevant changes and checks. Ask for independently verified evidence, severity, actionable recommendations and gaps. Leave files unchanged unless edits were requested.

## Check availability and limits

Prefer T3 when `orchestrator_capabilities` and `delegate_task` are available. Query the destination before launching. Use `search` for models missing from the shortlist. Check provider constraints, `canRunChildTask`, cross-provider support when needed, the model ID and its advertised option IDs and values. Match the intended account. A Paseo provider alias alone cannot establish the T3 instance or billing source.

Use fresh usage data when the host exposes it. T3’s capability list alone gives no quota reading. For Paseo, resolve the candidate’s `usageReportIds` against current usage. Apply the tightest relevant window per account, including native workers sharing that account. Only apply the Fable window to Fable. Ignore stale, unavailable, missing or already reset readings. Treat unknown usage as unknown. Exclude an exhausted choice until reset. Never switch on paid overflow.

For the five-hour session and seven-day weekly windows, conserve when the remaining percentage is below 85% of the percentage of time remaining. Halfway through a week, 42% means conserve. For a compatible Paseo report, use `python3 "$skill/quota.py" MODEL_ID` with a single JSON report on stdin containing only `status`, `stale` and `windows` (id, remainingPct, resetsAt). Do not save raw reports.

For well-defined, easily checked work under pressure, prefer a capable alternative with healthy limits. Try Astra for settled coding tasks or Sonnet for routine editorial work. Keep difficult work with a suitable preferred specialist. Unknown readings alone never justify switching. If no eligible route remains, report the constraint and any known reset time. Do not retry an exhausted account through another tool.

## Launch one worker

State the choice and reason in one line. Include the original request, assignment, role instructions, authorisation limits, project rules, checkout path, branch, revision and acceptance checks. Keep secrets and account details out of the handoff. Include only the selected role. Check the actual launch settings before reporting them.

### T3

Check the parent thread’s checkout path, branch and revision against the assignment. Shared isolation uses the parent checkout, including local edits. If the assignment needs another existing checkout, start from that checkout or use another eligible route. Use `isolation: "worktree"` only for an authorised separate checkout from the parent commit. Uncommitted edits stay behind.

Call `delegate_task` with the complete handoff in `task`. The child receives no parent history.

- Set `target.providerInstanceId` and `target.model` from the destination catalogue. For `target.options`, use the advertised effort option ID as the key and a supported value.
- Put the profile name in `title`. Omit `role` or use a supported T3 category.
- Inherit permissions by default. Never translate `paseo_mode` into extra access.

Keep the returned task ID. Use a completed result immediately. For a pending question, answer only from existing instructions or ask the human. Surface pending approvals to the human. A wait timeout leaves the child running. While work continues, let T3 notify you and then retrieve the result with `task_status`.

### Other hosts

- **Paseo.** When T3 delegation is unavailable and Paseo is the selected host, check current models, options and account limits. Use `create_agent` with the verified `provider/model`, assignment in `initialPrompt`, and the selected instructions in `settings.systemPrompt`. Apply supported and authorised `settings.modeId` and `settings.thinkingOptionId` from `paseo_mode` and `effort`.
- **Native.** When neither route fits, use an eligible native worker with the same handoff. Explain any unverified preferences. Stop if a mandatory constraint cannot be met.

### Verify the outcome

Before retrying or switching routes after an uncertain launch, check for an existing worker. Resume that worker where possible.

Inspect the result, evidence and relevant changes yourself. Correct missing context or tooling before considering more effort for reasoning errors or a stronger model for a demonstrated capability gap. Carry evidence forward and avoid duplicate attempts.

## Record each attempt

From the target project root, run the local recorder after checking each attempt, including failures. Record the selected profile name across hosts. Use `Native` for an unprofiled native worker or `Unknown` for an unlisted role. Supply actual model and effort IDs without provider prefixes, or `unknown` when unavailable. For T3, read the provider’s `executedModel` from the result. The `model` field identifies the request. Record `unknown` when execution evidence is missing.

For example, record an ordinary change accepted after passing tests as follows.

```sh
python3 "$skill/history.py" --role Implementer \
  --model claude-sonnet-5-6 --effort medium --category code --spec clear \
  --complexity ordinary --verification tests --corrections none \
  --outcome accepted --reason none
```

See `--help` for the allowed values. Reuse the printed ID with `--task ID` for retries. Use `--project KEY` for an explicit project key, otherwise Git worktrees share the common Git directory identity. For non-Git work pass `--paseo SERVER_ID/PROJECT_ID` when available. The final fallback is the canonical project root.

For a sample of routine documentation reviews, independently check findings and some claims the reviewer passed over. Add `--claims CONFIRMED FALSE_ALARMS MISSED UNRESOLVED` for checked factual claims only. Omit counts for unchecked reviews. Separate editorial preferences from factual errors.

Keep only structured outcomes in `~/.local/state/my-delegate/`. Exclude prompts, source, paths, transcripts and account data. Mark unverified results honestly. Disclose recording failures without repeating the work. Discuss outcomes by actual model and effort with the human. Never infer per-task cost from shared limits or change policy automatically.
