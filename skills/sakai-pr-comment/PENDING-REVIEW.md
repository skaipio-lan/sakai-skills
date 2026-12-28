# Pending review

The posting branch for a comment whose **destination** is the user's pending review. Reached from [Destination](SKILL.md#destination); it replaces the inline commands in `FINDING.md` and `REPLY.md`, whose anchoring rules still apply.

A pending review is a draft only its author can see. Comments added to it reach the PR when the user submits the review.

## Find or create the review

GitHub allows one pending review per user per PR, and returns only the caller's own. Look for it:

```bash
gh api graphql -f query='query($owner:String!,$repo:String!,$number:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$number){id reviews(states:PENDING,first:1){nodes{id}}}}}' \
  -f owner=<owner> -f repo=<repo> -F number=<number> \
  --jq '.data.repository.pullRequest | {pullRequestId: .id, reviewId: .reviews.nodes[0].id}'
```

When `reviewId` is null, create the review. Leaving out `event` is what keeps it pending:

```bash
gh api graphql -f query='mutation($pr:ID!){addPullRequestReview(input:{pullRequestId:$pr}){pullRequestReview{id}}}' \
  -f pr=<pull-request-id> --jq '.data.addPullRequestReview.pullRequestReview.id'
```

Done when you hold a review id. Tell the user whether the review already existed or you created it.

## Add a finding

```bash
gh api graphql -f query='mutation($review:ID!,$path:String!,$line:Int!,$side:DiffSide!,$body:String!){addPullRequestReviewThread(input:{pullRequestReviewId:$review,path:$path,line:$line,side:$side,body:$body}){thread{id}}}' \
  -f review=<review-id> -f path=<file> -F line=<line> -f side=RIGHT \
  -F body=@<comment-file> --jq '.data.addPullRequestReviewThread.thread.id'
```

## Add a reply

The reply needs the thread's node id, found by matching the first comment's `databaseId` to the comment id from `REPLY.md`:

```bash
gh api graphql -f query='query($owner:String!,$repo:String!,$number:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$number){reviewThreads(first:100){nodes{id comments(first:1){nodes{databaseId}}}}}}}' \
  -f owner=<owner> -f repo=<repo> -F number=<number> \
  --jq '.data.repository.pullRequest.reviewThreads.nodes[] | {threadId: .id, commentId: .comments.nodes[0].databaseId}'
```

```bash
gh api graphql -f query='mutation($review:ID!,$thread:ID!,$body:String!){addPullRequestReviewThreadReply(input:{pullRequestReviewId:$review,pullRequestReviewThreadId:$thread,body:$body}){comment{id}}}' \
  -f review=<review-id> -f thread=<thread-id> \
  -F body=@<comment-file> --jq '.data.addPullRequestReviewThreadReply.comment.id'
```

## After adding

A pending comment has no link others can open. In place of the URL, tell the user the comment is in their pending review on PR `<number>` and stays invisible to others until they submit it.

Submitting the review is the user's action. Submit it for them only when they ask, with the verdict (comment, approve or request changes) they named.
