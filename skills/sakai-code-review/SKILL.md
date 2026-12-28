---
name: sakai-code-review
description: Five-axis review of a diff (bugs, standards, spec, tests, readiness) ending in a merge verdict. Use when the user asks to review a pull request, a branch, their own changes, or the changes since a commit.
---

# Code review

Review the diff between a **fixed point** and the **head** along five axes, each with its own brief:

- **Bugs**: is the code wrong? [`BUGS.md`](BUGS.md)
- **Standards**: does the code conform to this repo's documented standards and local conventions? [`STANDARDS.md`](STANDARDS.md)
- **Spec**: does the code implement what was asked for? [`SPEC.md`](SPEC.md)
- **Tests**: would the tests go red if the change broke? [`TESTS.md`](TESTS.md)
- **Readiness**: what does merging the change do to the people downstream of it? [`READINESS.md`](READINESS.md)

The axes stay separate from first read to final report. A change can pass one and fail another, and a merged ranking lets one axis mask the others. What crosses the axes is the **must-fix**: a finding to fix before merging, which each brief defines for its own axis. The must-fixes alone decide the [verdict](#verdict).

The report is the deliverable. The review is **read-only**: it inspects with `git diff`, `git show` and `git log`, and leaves the checkout's working tree, index and `HEAD` as they are. The code changes only through step 6, after the user opts in. Posting a finding to the pull request belongs to the `sakai-pr-comment` skill.

## Steps

1. **Pin the range.** Done when both refs resolve (`git rev-parse`), the diff is non-empty, and you hold the diff command, the commit list, the ownership and the review tree.
   - The fixed point is whatever the user named: a commit, branch, tag or `HEAD~5`. With nothing named, use the remote default branch and say so in the report.
   - The head is `HEAD`. When the user named a pull request, fetch its base and head refs and use those as fixed point and head.
   - Diff command: `git diff <fixed-point>...<head>` (three-dot, so the comparison is against the merge-base). Commit list: `git log <fixed-point>..<head> --oneline`.
   - When the head is `HEAD` and the working tree has uncommitted changes, add `git diff HEAD` to the scope.
   - **Ownership**: the changes are the user's own when the commit authors (`git log <fixed-point>..<head> --format='%ae'`), or the pull request's author, match `git config user.email`; otherwise they are someone else's. The user's word overrides it.
   - **Review tree**: the directory where the head's files are read and searched. It is the checkout when the head is `HEAD`. For any other head, add one in the scratchpad: `git worktree add --detach <scratchpad>/review-<short-sha> <head>`.
2. **Find the spec.** Done when you hold the spec's contents or path together with its source, or the user has said there is none. Look in this order:
   1. A path the user passed.
   2. Issue references in the commit messages or the pull request body (`#123`, `Fixes #45`), fetched the way the repo's agent docs describe its issue tracker.
   3. A file under `docs/`, `specs/` or `.scratch/` matching the branch name or feature.
   4. On the user's own changes, what the user asked for earlier in this conversation, written out as a list of requirements.
   5. The **stated intent**: the pull request's title and body, or without a pull request the commit messages.
   6. Ask the user where the spec is.
3. **Run the axes**, each working from its own brief alone. Done when every axis has a report, or a stated reason for its skip.
   - Where the platform offers sub-agents, dispatch one per axis in parallel. Hand each exactly this: its brief file, the diff command, the commit list, the review tree, the read-only rule, and the pull request number when there is one. The Spec sub-agent gets the spec and its source as well. The hand-off is the sub-agent's whole context, so it judges the work product with the session's account of the change left behind. Each sub-agent works its whole axis itself, in passes when the diff is large.
   - Otherwise run them in order: Bugs, Standards, Spec, Tests, Readiness. Open each brief as you start its axis, and write that axis's report before opening the next brief.
   - With no spec, skip the Spec axis and report "no spec available".
4. **Confirm the must-fixes.** Open each must-fix's location in the review tree and test its claim against the code. Done when every must-fix carries one mark:
   - `confirmed`: you read the code, or ran it, and the claim holds.
   - `refuted`: the claim fails. The finding stays under its axis with the evidence that refutes it.
   - `unconfirmed`: settling it needs something you could not read or run. Say what.
5. **Report**, following [Report](#report).
6. **Offer fix sets**, on the user's own changes. On someone else's changes the review ends at the report. Ask the user whether to group the findings into fix sets and apply them one set at a time. Done when the user declines, or every set is applied or skipped.
   - A **fix set** is one commit's worth of change: findings whose fixes touch the same concern and land together. Every finding sits in exactly one set, or is listed as left out with its reason (such as a Spec finding that needs a product decision, or a `refuted` must-fix).
   - Order the sets so each builds only on sets before it, with the sets holding must-fixes first, and present the full list before touching code.
   - Work one set at a time: propose it, apply it on the user's go-ahead, show the result, then move to the next. A finding that reached this step without a `confirmed` mark is confirmed before it is fixed.
   - Fix sets land in the checkout. When the head is checked out somewhere else, say so and let the user switch first.
7. **Remove the review tree** when step 1 added one: `git worktree remove <path>`.

## Report

- First line: the diff command, the number of commits reviewed, the ownership (the user's own or someone else's), and the spec's source.
- Then the [verdict](#verdict), with one or two sentences naming the must-fixes that decide it.
- Then `## Bugs`, `## Standards`, `## Spec`, `## Tests` and `## Readiness`, each holding its axis's report verbatim or lightly cleaned, in the order the axis ranked it, with every must-fix tagged with its mark from step 4.
- Say under `## Bugs` that its findings without a mark are candidates: surfaced for recall, with nothing run to confirm them.
- Last line: the number of findings and of must-fixes per axis.

## Verdict

The must-fixes marked `confirmed` or `unconfirmed` decide it:

- **Ready**: there are none.
- **Ready with fixes**: each one has a fix that stays inside the diff's own scope.
- **Not ready**: at least one needs a redesign, a product decision, or work the diff has yet to start.

A verdict resting on an `unconfirmed` must-fix names it as unconfirmed.
