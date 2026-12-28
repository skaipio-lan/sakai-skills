---
name: sakai-issue-audit
description: Audit open GitHub issues against the repo, by default the issues that the current changes touch. Reports obsolete, outdated and overlapping issues, fixes mechanical drift alone and curates the rest with the user.
disable-model-invocation: true
---

# Issue audit

Audit open issues against the repo as it is in the working tree. Each issue gets a **verdict**. Each issue that isn't current gets a **route**: **mechanical**, an edit that the agent makes alone, or **curate**, a decision that the user makes with the agent. Issues that cover the same work are reported as an **overlap**.

[`CHECK.md`](CHECK.md) is the checker's brief. It defines the verdicts, the routes, overlap and the entry that each issue comes back as. Read it before step 1.

The tracker changes only in steps 4 and 5, each on the user's go-ahead. Run tracker commands the way the repo's agent docs describe its issue tracker.

## Steps

1. **Pin the scope.** Done when every issue in scope sits in exactly one batch.
   - When the user names a scope, list its issues: issue numbers, a label, a milestone, a search, or every open issue.
   - With nothing named, the scope is the open issues that the **change set** touches: see [Change set](#change-set).
   - Batch the issues by **family**: a parent with its sub-issues, then the remaining issues by the feature that their titles share. Keep a batch to about eight issues, and split a larger family only between sub-issues.
2. **Check.** Done when every issue in scope has an entry, and you have opened the evidence of every obsolete verdict, every mechanical edit and every overlap yourself.
   - Where the platform offers sub-agents, dispatch one per batch in parallel. Give each the path of `CHECK.md`, its issue numbers and, for a change set, the diff command. Give it nothing of your own expectations.
   - Otherwise check the batches in order, writing a batch's entries before opening the next.
   - An entry is a candidate until you have opened its evidence. Send an entry whose evidence doesn't hold to curate, with what you found.
   - Gather the entries' overlaps into groups, so that each group of issues that share work appears once.
3. **Report**, following [Report](#report).
4. **Apply the mechanical edits.** Ask once for the go-ahead on the whole mechanical list; the user may strike issues from it. Done when every approved issue is edited and confirmed, or reported as skipped with the reason.
   - Fetch the body again just before editing. Apply the listed replacements and nothing else, then write the body back from a file.
   - Confirm by fetching the body once more: its diff against the body before shows only the listed replacements.
   - Skip an issue whose body changed since the check, or in which a replacement's old text is missing or appears more than once. It moves to curate.
5. **Curate.** Walk the curate list and the overlaps with the user one at a time, obsolete first and parents before their children. Done when the user has decided or deferred every one.
   - Offer the issues that are obsolete because built as one list to close together. The user may pull any out to look at alone.
   - An issue that an unmerged change set builds closes with that change: offer to add it to the pull request's closing references, and leave it open.
   - For each other issue, show the evidence, ask the entry's question and recommend an answer: close, rewrite, split or leave.
   - For each overlap, recommend one answer: **merge** when the shared work is most of either issue, move the shared part into one issue, or keep both and link them.
   - Close with a comment that gives the reason and the evidence.
   - For a rewrite, draft the changed sections, show them, and write them on approval. Carry the issue's mechanical edits in the same write.
   - For a merge, name the issue that survives, draft its merged body, show it, and write it on approval. Then close the other with a comment that points to the survivor.
   - A decision on a parent may settle its children: say which, and confirm them together.
   - End with the counts: closed, rewritten, merged, edited, deferred.

Edits land in an issue's title and body. Its comments stay as the record.

## Change set

The change set is the work in progress: the diff of the working tree against its merge-base with the remote default branch, plus untracked files. It covers the branch's commits and the uncommitted changes. When the user names a pull request or a commit range, the change set is that diff.

With an empty change set, ask the user for a scope.

An issue is touched when it names a **handle** of the change set. Collect the handles:

- Each issue number in the commit messages, the branch name and the pull request.
- Each changed path, and the old path of each move.
- Each symbol, command, config key and domain term that the change renames or removes, by its old name.
- Each feature whose behaviour the change alters, by the names that an issue would use for it.

Fetch the title and body of every open issue once, into a file, and search the file for every handle. An issue is in scope on a hit, or when its title names an altered feature. Done when every handle has been searched.

## Report

- First line: the scope and the number of issues checked. For an unmerged change set, add that the verdicts hold once it merges.
- `## Obsolete`: issues to close, grouped as built, superseded or premise gone. Each as `#n Title`, why in one or two sentences, and the evidence.
- `## Curate`: outdated issues with substantive drift, each with what drifted and the question for the user.
- `## Mechanical`: outdated issues that the agent can update alone, each with its edits as `old` → `new`.
- `## Overlap`: each group of issues that share work, with the work they share and the recommended answer. An issue listed here keeps its place in its verdict's section.
- `## Current`: the issue numbers only.
- Last line: the count per section.
