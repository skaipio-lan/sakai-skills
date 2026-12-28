# Tests axis

Review whether the tests would catch this change breaking. The measure is the **red test**: a test that fails when the behaviour it covers is broken.

You are given the diff command, the commit list, the review tree, and the pull request number when there is one. Run the diff command first; the diff is the review scope. Read and search files in the review tree.

## Behaviours

List every behaviour the diff adds, changes or removes, read from its non-test hunks: a new branch, a changed return value, a new error path, a fixed bug. Done when every non-test hunk maps to a listed behaviour or is marked behaviour-neutral (a rename, formatting, a comment).

For each behaviour, search the tests in the review tree, inside the diff and outside it, for its red test, and name it by `path/to/test:line`. Then sort what you found:

- **Gap**: a behaviour with no red test. A bug fix without a test that reproduces the bug is a gap.
- **Hollow**: a test in the diff that stays green with its behaviour broken. It asserts on its own mock, asserts nothing, or repeats the implementation as its expected value.
- **Unreached edge**: a behaviour whose red test covers the main path only. Name the empty, boundary or error input left without one.

When the repo holds no tests for code comparable to the diff, say so and report every gap as a judgement call.

## Run state

Find out whether the tests pass at the head:

- With a pull request number: `gh pr checks <number>`.
- Without one, when the review tree is the checkout you were started in: the repo's documented test command, scoped to the tests covering the listed behaviours where the runner allows it.

Report the command and its result. In any other case report "not run" with the reason.

## Report

Under 400 words: the run state first, then **Failing**, **Gaps**, **Hollow** and **Unreached edges**. Each finding carries `path/to/file:line` and the behaviour it concerns.

These are **must-fixes**: a failing test, a hollow test, and a gap on a behaviour the change exists for (the feature its commits name, the bug they fix). Every other gap and every unreached edge is a judgement call.
