# Standards axis

Review the diff against this repo's documented standards, plus the **smell baseline** below.

You are given the diff command and the commit list. Run the diff command first; the diff is the review scope.

## Sources

List every file that documents how code in this repo should be written. Done when the list holds each of these that exists:

- `CODING_STANDARDS.md` and `CONTRIBUTING.md`.
- Agent instruction files (`AGENTS.md`, `CLAUDE.md` and their `.local` variants, editor rule files) at the repo root or in a directory that is an ancestor of a changed file. A directory's file governs only the files at or below it.
- Any other doc those files point to for coding rules, such as an ADR folder or a style guide.

## Documented standards

Report every place the diff breaks a documented standard. A breach is reportable when you can quote the exact rule and the exact line that breaks it; cite the source file with the quote. Leave what tooling already enforces (linter, formatter, type checker) to the tooling.

## Smell baseline

A fixed set of Fowler code smells (_Refactoring_, ch. 3) that applies even when the repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented standard always wins; where it endorses something the baseline would flag, drop the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), reported as a judgement call.

Each smell reads what it is, then how to fix it. Match each against the diff:

- **Mysterious Name**: a function, variable or type whose name hides what it does or holds. Rename it; if no honest name comes, the design is murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. Extract the shared shape and call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. Move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together. Bundle them into one type and pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept. Give the concept its own small type.
- **Repeated Switches**: the same `switch` or `if`-cascade on the same type recurs across the change. Replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. Gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. Split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters or hooks added for needs the spec does not have. Delete it and inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller depends on. Hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly delegates onward. Cut it and call the real target directly.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. Drop the inheritance and use composition.

## Report

Under 400 words, per file or hunk where relevant, in two groups:

- **Hard violations**: documented-standard breaches. Each carries `path/to/file:line`, the quoted rule with its source file, and the quoted line.
- **Judgement calls**: baseline smells, and documented standards whose application is arguable. Each carries `path/to/file:line`, the smell's name, the quoted hunk and the fix.
