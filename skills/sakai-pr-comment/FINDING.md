# Finding

A point raised on someone else's PR, inline on the diff wherever a line fits. Reached from step 1 of [`SKILL.md`](SKILL.md); its steps, approval and writing rules all apply.

## From a review

A batch drawn from a `sakai-pr-review` report in this conversation. The PR is the one the review pinned; ask for it when the review covered a branch with no PR.

Before the first draft, list every finding in the report with its axis. Then take them one at a time through verify, draft, approval and post; verifying applies [Worth posting](#worth-posting), so a finding can drop there with its reason. Done when every listed finding is posted, dropped with its reason, or skipped by the user.

## Worth posting

A finding is posted only when all three hold:

- **New.** Read the PR's existing comments and reviews first. A point someone has already raised or asked about is theirs.
- **Reproduced**, for a suspected defect. Test it. One that does not reproduce is dropped or becomes a **Question**.
- **Consequential.** Cosmetic-in-practice points are dropped: cleanup that only matters on throwaway CI runners, a doc comment that is accurate for its only caller.

## Tags

- **Blocker**: a deploy or runtime break, a feature that silently does nothing, or a wrong value that sends data to the wrong place or makes it unusable.
- **Suggestion**: an improvement that is not a defect.
- **Nit**: a readability or consistency point the author can ignore with no effect on behavior, such as out-of-order placeholders or stale wording in names, comments and messages.
- **Question**: a decision or intent only the author can answer.

## Theme

After the tag, name the finding's theme, so the author can sort findings at a glance: `**Blocker** · Security`. Pick the closest of:

- **Security**: access control, secrets, injection, data exposure.
- **Correctness**: wrong behavior or wrong values.
- **Data integrity**: stored data lost, corrupted or out of step with another copy. Wrong behavior or values computed from correct data are Correctness.
- **Compatibility**: deploy order, migrations, API or format changes that break consumers.
- **Operability**: logging, startup, recovery, what on-call sees.
- **Performance**
- **Tests**: coverage that would not go red if the change broke.
- **Docs**
- **Readability**: naming, duplication, structure.

## Timing

The tag says what kind of point it is; the timing says when it needs handling. A Blocker is always before merge. For any other tag, pick one and write it into the tag line:

- **Before merge**, the default, left unwritten: cheap to fix here, or costlier once merged.
- **Follow-up**: belongs to this change but can land in a later PR without harm in between. Tag line: `**Suggestion** · Data integrity (follow-up)`.
- **Issue**: wider than this PR, predates it, or needs a decision beyond the author. Tag line: `**Suggestion** · Readability (worth an issue)`.

The timing is a recommendation to the author. Open the issue or follow-up PR yourself only when the user asks.

## Forms

Scale the form to the finding. Blocker takes the full form. Nit always takes the short form, and so does a minor Suggestion. Within a form, keep only the parts that tell the author something new.

Full form:

````markdown
**<Tag>** · <Theme> <(timing, unless before merge)>

<Problem: one or two sentences. Name the file, function or setting, and say what goes wrong and for whom.>

<Evidence: what you checked and what it showed. Verified facts only: a reproduced behavior, a quoted config value, a documented API. The reader needs the result, not how the test was run.>

<Impact: one line on the risk of leaving it as is.>

<Suggestion (optional): see below.>

*AI-assisted*
````

Short form, two or three sentences:

````markdown
**<Suggestion | Nit | Question>** · <Theme> <(timing, unless before merge)>

<What is repeated, stale or inconsistent, naming the files. Whether it predates the PR, if relevant. One concrete option.>

*AI-assisted*
````

In the short form, figures, CI-versus-local explanations and the proposed fix appear only when the author needs them to act.

## Suggesting a fix

- Make it concrete: name the file or function to add and show the resulting call. For a structural change, a short snippet of the end result beats prose.
- Open with "One option, untested:" and drop "untested" only when you ran it.
- Describe a refactor as moving exactly what it moves.

## Posting

Anchor the comment on an exact line inside the PR diff; a new file can be anchored anywhere. For a finding in a file outside the diff, anchor on the nearest related hunk and name the file in the text.

Take the head SHA from the PR, since the local checkout may be behind:

```bash
gh pr view <number> --json headRefOid --jq '.headRefOid'
```

```bash
gh api repos/<owner>/<repo>/pulls/<number>/comments \
  -f commit_id=<head-sha> -f path=<file> -F line=<line> -f side=RIGHT \
  -F body=@<comment-file> --jq '.html_url'
```
