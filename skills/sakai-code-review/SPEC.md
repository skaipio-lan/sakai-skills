# Spec axis

Review whether the diff faithfully implements its spec.

You are given the diff command, the commit list, the review tree, and the spec's contents or path with its source. Run the diff command first; the diff is the review scope. Read the whole spec before judging any hunk.

The spec is a **vision**: it says what the software must do, without listing every input, environment or condition the software will meet. Where the spec is silent, the requirement is what a reasonable person using the software would expect, and a finding there is graded by its effect on that person.

When the source is stated intent, each claim the author makes about the change is a requirement.

## Report

Done when every requirement in the spec is accounted for: implemented, or listed below. Under 500 words, in five groups, quoting the spec line for each finding and giving `path/to/file:line` where the diff has one:

- **Missing or partial**: requirements that the diff lacks or only partly delivers.
- **Wrong**: requirements that look implemented but where the implementation looks incorrect.
- **Scope creep**: behaviour in the diff that the spec did not ask for. Say whether the commit messages give a reason for it.
- **Spec defects**: places where the spec contradicts itself, cannot be built as written, or works against its own goal.
- **Set aside**: every behaviour you considered and left out as outside the spec, one line each with the reason. Write "none" when you set nothing aside.

Every Missing or partial finding and every Wrong finding is a **must-fix**. The other three groups go to the user to rule on.
