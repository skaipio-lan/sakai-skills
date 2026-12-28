---
name: sakai-pr-review
description: Three-axis review of a diff (bugs, standards, spec). Use when the user asks to review a pull request, a branch, or the changes since a commit.
---

# Pull request review

Review the diff between a **fixed point** and the **head** along three axes, each with its own brief:

- **Bugs**: is the code wrong? [`BUGS.md`](BUGS.md)
- **Standards**: does the code conform to this repo's documented standards? [`STANDARDS.md`](STANDARDS.md)
- **Spec**: does the code implement what the originating issue asked for? [`SPEC.md`](SPEC.md)

The axes stay separate from first read to final report. A change can pass one and fail another, and a merged ranking lets one axis mask the others.

The report is the deliverable. The code changes only through step 5, after the user opts in. Posting a finding to the pull request belongs to the `sakai-pr-comment` skill.

## Steps

1. **Pin the range.** Done when both refs resolve (`git rev-parse`), the diff is non-empty, and you hold the diff command, the commit list and the ownership.
   - The fixed point is whatever the user named: a commit, branch, tag or `HEAD~5`. With nothing named, use the remote default branch and say so in the report.
   - The head is `HEAD`. When the user named a pull request, fetch its base and head refs and use those as fixed point and head.
   - Diff command: `git diff <fixed-point>...<head>` (three-dot, so the comparison is against the merge-base). Commit list: `git log <fixed-point>..<head> --oneline`.
   - When the head is `HEAD` and the working tree has uncommitted changes, add `git diff HEAD` to the scope.
   - **Ownership**: the changes are the user's own when the commit authors (`git log <fixed-point>..<head> --format='%ae'`), or the pull request's author, match `git config user.email`; otherwise they are someone else's. The user's word overrides it.
2. **Find the spec.** Done when you hold the spec's contents or path, or the user has said there is none. Look in this order:
   1. Issue references in the commit messages or the pull request body (`#123`, `Fixes #45`), fetched the way the repo's agent docs describe its issue tracker.
   2. A path the user passed.
   3. A file under `docs/`, `specs/` or `.scratch/` matching the branch name or feature.
   4. Ask the user where the spec is.
3. **Run the axes**, each working from its own brief alone. Done when every axis has a report, or a stated reason for its skip.
   - Where the platform offers sub-agents, dispatch one per axis in parallel. Give each its brief file, the diff command and the commit list; give the Spec sub-agent the spec as well.
   - Otherwise run them in order: Bugs, Standards, Spec. Open each brief as you start its axis, and write that axis's report before opening the next brief.
   - With no spec, skip the Spec axis and report "no spec available".
4. **Report**, following [Report](#report).
5. **Offer fix sets**, on the user's own changes. On someone else's changes the review ends at the report. Ask the user whether to group the findings into fix sets and apply them one set at a time. Done when the user declines, or every set is applied or skipped.
   - A **fix set** is one commit's worth of change: findings whose fixes touch the same concern and land together. Every finding sits in exactly one set, or is listed as left out with its reason (such as a Spec finding that needs a product decision).
   - Order the sets so each builds only on sets before it, and present the full list before touching code.
   - Work one set at a time: propose it, apply it on the user's go-ahead, show the result, then move to the next. Confirm a Bugs candidate is real before fixing it.

## Report

- First line: the diff command, the number of commits reviewed, and the ownership (the user's own or someone else's).
- Then `## Bugs`, `## Standards` and `## Spec`, each holding its axis's report verbatim or lightly cleaned, in the order the axis ranked it.
- Say under `## Bugs` that its findings are candidates: surfaced for recall, with nothing run to confirm them.
- Last line: the number of findings per axis and the worst finding within each axis.
