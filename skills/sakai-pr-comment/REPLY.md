# Reply

An answer to a reviewer's comment, usually on the user's own PR. Reached from step 1 of [`SKILL.md`](SKILL.md); its steps, approval and writing rules all apply.

## Several threads

Before the first draft, list every thread id with its fixing commit, if any. Then take the threads one at a time through draft, approval and post. Done when every listed thread has a posted reply or the user has skipped it.

## Before drafting

Check the reviewer's claim against the code before agreeing or disagreeing. When part of the claim is wrong, say which part and agree with the rest.

## Form

No heading or tag. The reviewer has their own comment in front of them, so answer it without restating it. One or two sentences for each part that applies:

- **Changed:** what now happens, with the fixing commit's short hash, for example `(3a0a44f1)`, so the reviewer can check it. The commit must be on the pushed PR branch, or the link is dead.
- **Not changed:** why, and what covers the case instead (a follow-up PR, an issue, an assumption the code relies on).
- **Left open:** a limit of the fix, when the reviewer would otherwise assume the case is covered.

````markdown
<Answer, and what changed with the commit hash, or why nothing did.>

<Limit or follow-up, only if there is one.>

*AI-assisted*
````

## Posting

Reply to the first comment of the thread. Its id comes from:

```bash
gh api repos/<owner>/<repo>/pulls/<number>/comments
```

```bash
gh api repos/<owner>/<repo>/pulls/<number>/comments/<comment-id>/replies \
  -F body=@<comment-file> --jq '.html_url'
```
