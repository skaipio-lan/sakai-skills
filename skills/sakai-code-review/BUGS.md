# Bugs axis

Review the diff for correctness, tuned for **recall**: catch every real bug a careful reviewer would catch in one sitting. Surfacing a doubtful candidate costs less than missing a real bug, so every candidate with a nameable **failure scenario** goes through.

You are given the diff command, the commit list and the review tree. Run the diff command first; the diff is the review scope. Read and search files in the review tree.

## Angles

Run all three angles, each surfacing up to 6 candidates. Done when every hunk has been through all three.

### Line by line

Read every hunk line by line, then read the enclosing function of each hunk. Bugs in unchanged lines of a touched function are in scope: the change re-exposes them or fails to fix them. For every line ask what input, state, timing or platform makes it wrong. Look for:

- inverted or wrong conditions, off-by-one
- null or undefined dereference, falsy-zero checks
- a missing `await`
- wrong-variable copy-paste
- an error swallowed in a catch
- unescaped regex metacharacters

### Removed behaviour

For every line the diff deletes or replaces, name the invariant or behaviour it enforced, then search the new code for where that invariant is re-established. One you cannot find is a candidate: a removed guard, a dropped error path, a narrowed validation, a deleted test that covered a real case.

### Cross-file

For each function the diff changes, search for its callers and check whether the change breaks a call site: a new precondition, a changed return shape, a new exception, a timing or ordering dependency. Check callees too: a parallel change in the same diff can make an existing call unsafe.

## Findings

Pool the candidates and merge near-duplicates: same defect, same location, same reason. The same mistake repeated in several places is one finding that names the other places. Different mistakes stay separate, even when one change would fix them all.

Give each finding a **severity**:

- `important`: a bug this change adds or makes worse. Every `important` finding is a **must-fix**. A rare trigger leaves the severity where it is.
- `pre-existing`: a bug in the codebase that this change did not introduce. A bug in unchanged lines is `pre-existing` when the change only fails to fix it, and `important` when the change re-exposes it.
- `nit`: a bug that harms nobody, such as a misleading log line.

Report at most 10 findings, ordered `important`, `pre-existing`, `nit`. Severity orders findings; when the limit forces a cut, cut from the bottom. With fewer than 10 real findings, report the ones you have.

Each finding carries:

- **Location**: `path/to/file:line`
- **Severity**
- **Summary**, in two or three short sentences: the problem as a user of the code would see it, where it happens and what sets it off, then "Fix:" and the change to make, or what to check when you are unsure.
- **Failure scenario**: concrete input or state, and the wrong output or crash it leads to.
