---
name: sakai-delegate
description: Use when the human requests delegation, a project delegation skill hands off work, or an authorised subagent needs a suitable model and thinking level under subscription limits.
---

# Delegate one task

Use this skill for authorised delegation. Select one attached worker by default. Keep the parent conversation and manually launched agents unchanged. A request to choose a model alone warrants a recommendation only. Never delegate merely to collect evaluation data.

## Establish the assignment

When the project or human requests an assignment summary, [group runs by pull request](#group-runs-by-pull-request) before the first assignment. Reuse the same work ID throughout the change.

Read applicable project instructions, especially “Delegation” in the root `AGENTS.md`. Classify by the main deliverable. Obey mandatory restrictions, explicit pins, exclusions and thinking limits. If they conflict, explain the conflict before launching. Apply caller preferences first, then project defaults, then the profile preferences. Use Low through High unless the caller specifies otherwise. Keep fixed choices even under quota pressure. Explain any unavailable required setting and ask which constraint to relax.

For a full reuse review, launch two independent assignments in parallel. Use the Library Reviewer profile for web research and the Code Reuse Reviewer profile for local code. Take each model and effort preference from the profile catalogue. Give both the same requirements and combine their evidence before recommending a solution. Respect research limits and report any missing coverage. If the caller already split the work or requested only one part, launch only the assigned role.

## Choose a role

Set `skill` to the absolute directory containing this copy of `SKILL.md`. Use [profiles.sh](profiles.sh) for both lookups. It reads the user's complete catalogue at `${XDG_CONFIG_HOME:-$HOME/.config}/sakai-delegate/profiles.yaml` when present and otherwise uses the [bundled defaults](profiles.yaml). Only run `sh "$skill/profiles.sh" --init` when the user asks to create a personal copy.

List roles and routing notes from the target checkout without loading every prompt.

```sh
sh "$skill/profiles.sh"
```

Read the selected entry in full. For example, this command reads the Implementer profile through the end of its instructions, including paragraph breaks.

```sh
sh "$skill/profiles.sh" "Implementer"
```

Use the role’s `instructions` within the assignment’s authority and project rules. The provider, model and effort are preferences. Keep the role when substituting a verified, eligible model. If the catalogue or requested role is unavailable, report the gap and use the project’s standalone selection rules without calling this skill again.

If the selected profile requires a third-party skill, check that the worker has access to it and flag any gap. Treat suggestions as optional.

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
- Inherit permissions by default.

Keep the returned task ID. Use a completed result immediately. For a pending question, answer only from existing instructions or ask the human. Surface pending approvals to the human. A wait timeout leaves the child running. While work continues, let T3 notify you and then retrieve the result with `task_status`.

### Other hosts

- **Paseo.** When T3 delegation is unavailable and Paseo is the selected host, check current models, options and account limits. Use `create_agent` with the verified `provider/model`, assignment in `initialPrompt`, and the selected instructions in `settings.systemPrompt`. Set `settings.thinkingOptionId` from `effort` when supported and authorised.
- **Native.** When neither route fits, use an eligible native worker with the same handoff. Explain any unverified preferences. Stop if a mandatory constraint cannot be met.

### Verify the outcome

Before retrying or switching routes after an uncertain launch, check for an existing worker. Resume that worker where possible.

Inspect the result, evidence and relevant changes yourself. Correct missing context or tooling before considering more effort for reasoning errors or a stronger model for a demonstrated capability gap. Carry evidence forward and avoid duplicate attempts.

## Record each attempt

From the target project root, run the local recorder after checking each attempt, including failures. Record the selected profile name across hosts. Use `Native` for an unprofiled native worker or `Unknown` for an unlisted role. Supply actual model and effort IDs without provider prefixes, or `unknown` when unavailable. For T3, read the provider’s `executedModel` from the result. The `model` field identifies the request. Record `unknown` when execution evidence is missing.

For a pull request summary, add the [grouping options](#group-runs-by-pull-request) to each outcome. Otherwise, record an ordinary change accepted after passing tests as follows.

```sh
python3 "$skill/history.py" --role Implementer \
  --model claude-sonnet-5-6 --effort medium --category code --spec clear \
  --complexity ordinary --verification tests --corrections none \
  --outcome accepted --reason none
```

See `--help` for the allowed values. Reuse the printed ID with `--task ID` for retries. Use `--project KEY` for an explicit project key, otherwise Git worktrees share the common Git directory identity. For non-Git work pass `--paseo SERVER_ID/PROJECT_ID` when available. The final fallback is the canonical project root.

For a sample of routine documentation reviews, independently check findings and some claims the reviewer passed over. Add `--claims CONFIRMED FALSE_ALARMS MISSED UNRESOLVED` for checked factual claims only. Omit counts for unchecked reviews. Separate editorial preferences from factual errors.

Keep only structured outcomes, and the grouping facts below, in `~/.local/state/sakai-delegate/`. Exclude prompts, source, paths, transcripts and account data. Mark unverified results honestly. Disclose recording failures without repeating the work. Discuss outcomes by actual model and effort with the human. Never infer per-task cost from shared limits or change policy automatically.

## Group runs by pull request

Grouping is optional. Use it when the project or the human asks for a summary of the agents that worked on a pull request. Without it, record attempts as above. The history stays on this machine and is shared by the repository’s worktrees.

**Before work starts**, create a work ID from the target checkout. Estimate the category and complexity once and keep the estimate. Use the project’s workflow version, or start at 1 if it has none. `--model` and `--effort` describe the initial coordinator, and `--thread` is the coordinator’s thread.

```sh
work=$(python3 "$skill/history.py" start --repo OWNER/REPO --thread "$thread" \
  --workflow-version 1 --category code --complexity complex \
  --model gpt-6.3-astra --effort high)
```

Keep the work ID in private chat so you can resume. Use the same repository name across handoffs. Check the PR number before linking because the recorder refuses to move a link. For an existing pull request, run `python3 "$skill/history.py" link "$work" --pr "$number"` before recording any run. If the pull request is already linked, use the original work ID reported by `link`.

**After checking each run**, add the grouping options to the usual command. The result is the only record of that run, so never also record the run without `--work`. First verify that `HEAD` is the commit a reviewer examined.

```sh
task=$(python3 "$skill/history.py" --role "Code Reviewer" \
  --model claude-sonnet-5-6 --effort medium --category review --spec clear \
  --complexity ordinary --verification review --corrections none \
  --outcome accepted --reason none \
  --work "$work" --run "$run" --phase review --status completed \
  --revision "$(git rev-parse HEAD)" --thread "$run_thread" \
  --started "$started" --finished "$finished")
```

- **Runs.** `--run` names one pass, such as a delegation ID. Add `:2` if the host reuses the ID for another pass. Repeating a run counts it once. A repeat may fill in an omitted or `unknown` fact but cannot change a known one, including `unverified`.
- **Retries.** Use a new run ID and pass the earlier `--task "$task"`.
- **Phases.** Use `discovery`, `implementation`, `correction`, `review` or `recheck`. Count each worker assignment once, even if it covers several review types. Record your own implementation or correction passes with the role `Coordinator`. On a correction, name the review findings behind it, for example `--source "review-a#2" "review-b#1"`.
- **Reviews.** For `review` and `recheck`, give `--revision` the full SHA of the commit examined. Reviews of one commit share a round. If a reviewer stopped before examining a commit or reviewed only uncommitted changes, use `--revision none`. The run counts without adding a round.
- **Status.** Use `completed`, `failed`, `incomplete` or `launch_failed`. A `launch_failed` run never started, so it counts as a run but not as an implementation attempt or review round. Record what you could not assess with `--spec unknown`, `--corrections unknown` and `--verification unverified`.
- **Optional facts.** Omit `--thread`, `--started` or `--finished` when you cannot verify them. Times need a UTC offset.

`--category` and `--complexity` on a run describe that assignment. The summary shows the estimates given to `start`.

**When publishing**, generate the summary for the draft, then link a new pull request as soon as it has a number. Regenerate the summary whenever the counts change.

```sh
python3 "$skill/history.py" summary "$work"
python3 "$skill/history.py" link "$work" --pr "$number"
```

Only the output of `summary` is meant for publication. Check it first. The history files, IDs, times and findings stay private. If recording fails or the history is incomplete, report the gap privately. Use verified facts from chat if the project allows a manual summary. Omit totals you cannot verify.
