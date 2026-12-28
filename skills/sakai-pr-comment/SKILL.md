---
name: sakai-pr-comment
description: Draft and post pull request comments on the user's behalf. Use for a finding on someone else's PR, turning a review's findings into comments, a reply to a reviewer's comment, or walking through several review threads.
---

# Pull request comment

A comment is a **delta**: only what a reader who already knows the codebase and the change may have missed. Every sentence carries a fact, a question or a request. The user would rather ask you to expand a comment than trim one.

The comment is the deliverable. Leave the code as it is unless the user asks for a fix.

## Steps

Handle one comment at a time, start to finish.

1. **Classify** the comment and load its form:
   - **Finding**, a point you are raising on a PR: read [`FINDING.md`](FINDING.md) before going further. Invoked with no comment named after a `sakai-pr-review` report in this conversation, the report's findings are a batch: follow `FINDING.md`'s [From a review](FINDING.md#from-a-review).
   - **Reply**, an answer to something a reviewer said: read [`REPLY.md`](REPLY.md) before going further.
2. **Verify.** Done when every claim the draft will make is *verified*: it traces to something you read or ran in this session, at the right head (see [Verified](#verified)).
3. **Draft** from the form, following [Writing](#writing).
4. **Show** the draft and wait. While the [destination](#destination) is unsettled, ask for it in the same message. Done when the user has given a clear yes to that exact text and the destination is settled. A requested change means a revised draft and a new wait.
5. **Post** the approved text unchanged to the destination and give the user the returned URL. Done when the URL is in your message, or the failure is reported as a failure.

## Destination

Where a comment lands: **directly** on the PR, visible at once, or in the user's **pending review**, a draft that reaches the PR when they submit it.

The destination is settled once per PR per session. The user settles it by naming it, in the request or in any earlier message; otherwise ask with the first draft: "Post directly, or add to your pending review?" Later comments on the same PR reuse the answer. A different PR is unsettled again.

- **Directly**: post with the inline commands in `FINDING.md` and `REPLY.md`.
- **Pending review**: read [`PENDING-REVIEW.md`](PENDING-REVIEW.md) before posting. It reuses the user's pending review on the PR and creates one when none exists.

A comment with no diff line or review thread to attach to always goes directly; when the destination is the pending review, say so with the draft.

## Approval

Post, edit or delete a PR comment, review or reply only after the user has approved the exact text in the current conversation. Approval covers one comment and one version of its text: the next comment, and an edit to a posted one, each need their own. A comment bound for the pending review needs the same approval, and submitting that review is a separate action the user takes or asks for.

## Verified

- A finding is verified against the PR head, a reply against the pushed branch head. Fetch first; the local checkout may be behind.
- Re-grep counts and file lists each time. Earlier results in the conversation are stale.
- For claims about builds, versions or releases, read `.github/workflows/` and the relevant publish scripts.
- Check pre-existing behavior against the base branch, and say in the comment when something predates the PR.
- A claim that could not be verified is written as "I haven't checked", especially for systems outside the repository. "Security issue" and "regression" are claims, and need the same proof.

## Writing

- Name things in full, such as `@example/moonpost` or `queueLunarDelivery`, wherever "it", "the README" or "the plugin" could point at two things.
- Start from the point. The reader has the diff, the thread and the history in front of them.
- Keep sentences short and direct; split a long, elaborate sentence into several.
- Write multistep content, such as a proposed fix or a data flow across files, as a numbered list for ordered steps or bullets for parallel facts, not as one prose paragraph. A single point stays a short sentence or two.
- No emojis.
- Link every file and line reference to the exact lines at the head commit the claim was verified against: `[moonpost.rs:42](https://github.com/<owner>/<repo>/blob/<full-head-sha>/<path>#L42)`, with `#L42-L50` for a range. The full SHA keeps the link pointing at the right code after later pushes. Several lines in one file can share the file name: `lunar_routes.py [33](...), [49](...)`.
- `@` mention a person or team only when the user asked for it.
- End with the **signature**, on its own line after a blank line:

  ```markdown
  *AI-assisted*
  ```

## Posting

Write the approved text to a file in the scratchpad and pass the file to `gh`. Write each `gh` call out in full: zsh does not word-split a variable holding several arguments.

The inline commands for posting directly are in `FINDING.md` and `REPLY.md`; the pending-review ones are in `PENDING-REVIEW.md`. The two below apply to either type.

A comment with no diff line or review thread to attach to goes on the PR conversation:

```bash
gh pr comment <number> --body-file <comment-file>
```

Edit a posted inline comment or reply:

```bash
gh api -X PATCH repos/<owner>/<repo>/pulls/comments/<comment-id> \
  -F body=@<comment-file> --jq '.html_url'
```
