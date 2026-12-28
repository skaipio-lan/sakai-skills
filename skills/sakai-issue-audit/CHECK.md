# Checking a batch of issues

Check each issue in your batch against the repo and the tracker as they are today, and return one entry per issue. This is read-only work: the tracker and the repo stay as they are.

The working tree is the repo as it is today, uncommitted changes included. When you are given a change set, it is unmerged work in that tree: say so in the summary of each verdict that rests on it.

Read the repo's agent docs first for how to query its issue tracker and where its domain docs live.

## Premises and proposal

An issue holds two kinds of statement:

- A **premise** says what is true today: the current behaviour, and each file, symbol, command, term, doc, decision or issue that the text relies on.
- The **proposal** says what to build: the behaviour, the acceptance criteria, the scope, and the files, names and terms that it would introduce.

Drift lives in the premises. A path that doesn't exist is drift when the issue relies on it, and nothing when the issue proposes it.

## What to check

Read the body and every comment. Done when you have looked up every premise, and answered the three questions about the proposal:

- **Is it built?** Look at the pull requests that reference the issue, the state of its sub-issues, the changelog, the feature docs, and the code that would hold the behaviour.
- **Is it still wanted as written?** Look for a later issue, decision record or doc that covers or contradicts it, and at its parent: a child follows a parent that closed or changed direction.
- **Does another open issue share its work?** List the titles of every open issue once per batch, and read each issue whose title names the same feature. See [Overlap](#overlap).
- **Each premise**: every path, symbol, command, domain term, link, issue number and decision number that the text relies on, and every statement of how the app behaves today. Look each one up; a glossary or a rename in the git log tells you where a missing name went.
- **Comments**: a decision in a comment that the body doesn't reflect is drift.

Evidence is a mismatch that a reader can open: a merged pull request, a commit, a `path:line`, an issue or decision number. An issue's age and silence are not mismatches.

## Verdicts

- **current**: every premise holds, and the proposal is unbuilt and still wanted.
- **obsolete**: the proposal no longer stands. It is built in full, superseded, or rests on a premise that is gone.
- **outdated**: the proposal stands, and the text has drifted. List each drift as mechanical or substantive.

## Routes

A drift is **mechanical** when fixing it changes wording, a path or a reference and leaves the proposal as it was. The test: an implementer would build the same thing from the body before the edit and after it.

- Mechanical: a file that moved, a symbol or domain term that was renamed, a link to a doc that moved, "once #12 lands" where #12 has landed.
- **Substantive**, which is everything else: part of the proposal is already built, the module that a plan extends was redesigned so that its steps no longer fit, a later decision contradicts an acceptance criterion, a rename that came with a change of meaning.

An issue routes **mechanical** only when every one of its drifts is mechanical. An obsolete issue, or one with any substantive drift, routes **curate**. When unsure, route curate.

## Overlap

Two open issues **overlap** when building one would do part of the other's proposal. The other issue may sit outside your batch.

- An overlap leaves the verdict alone: a current issue can overlap another.
- An issue whose whole proposal another issue covers is obsolete, as superseded, and the covering issue is its evidence.
- A parent and its sub-issues share work by design, which is no overlap. Two sub-issues of one parent can overlap.

## Entry

Return one entry per issue in the batch, in this shape, and nothing else:

```
#<n> <title>
verdict: current | obsolete (built | superseded | premise gone) | outdated
route: mechanical | curate            (leave out when current)
summary: one or two sentences on what no longer matches
evidence: the one strongest item per claim
edits: `old text` → `new text`, one per line
overlaps: #<m>: the work that both cover, and whether it is most of either issue
question: the decision that the user has to make   (curate only)
```

- `edits` lists every mechanical drift, also on a curate issue. Quote the old text exactly from the issue, long enough to appear once in it. Confirm that the new text resolves: the path exists, the name is found by a search, the link opens.
- On a child whose parent is obsolete, say so in its summary.
