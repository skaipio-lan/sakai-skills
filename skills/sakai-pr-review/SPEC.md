# Spec axis

Review whether the diff faithfully implements its originating spec.

You are given the diff command, the commit list, and the spec's contents or path. Run the diff command first; the diff is the review scope. Read the whole spec before judging any hunk.

## Report

Done when every requirement in the spec is accounted for: implemented, or listed below. Under 400 words, in three groups, quoting the spec line for each finding and giving `path/to/file:line` where the diff has one:

- **Missing or partial**: requirements the spec asked for that the diff lacks or only partly delivers.
- **Scope creep**: behaviour in the diff that the spec did not ask for.
- **Wrong**: requirements that look implemented but where the implementation looks incorrect.
