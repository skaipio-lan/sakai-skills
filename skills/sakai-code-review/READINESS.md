# Readiness axis

Review what merging the diff does to the people downstream of it: the attacker probing it, the consumer still on the old shape, the system under load, the operator on call, the reader of the docs. Every finding names its **consequence**: who is affected, and what happens to them.

You are given the diff command, the commit list and the review tree. Run the diff command first; the diff is the review scope. Read and search files in the review tree.

## Angles

Run all five angles. Done when each angle has its findings, or one line saying what you checked and found clear.

### Security

Trace each input the diff newly reads (a request field, file, environment variable, CLI argument, network response) to every place it is used. Look for:

- untrusted input reaching a query, shell command, file path, template or deserializer unvalidated
- a secret, token or key in the diff, or written to a log
- an authentication or authorization check removed, narrowed, or absent from a new entry point
- a new dependency or downloaded artifact that is unpinned or unverified

### Compatibility

For each interface the diff changes (a public function, API route, CLI flag, config key, environment variable, file format, database schema, message shape), search the review tree for its consumers and name what still sends or expects the old shape. Look for:

- a consumer the change breaks, or an outside consumer left without a deprecation path
- a schema or data change with no migration, or a migration that fails on existing data or cannot be rolled back
- a default that changes under existing users

### Performance

For each loop, query and I/O call the diff adds, name what its cost scales with. Look for work that grows with input on a path that runs often:

- a query or request inside a loop
- a read, fetch or collection with no bound
- a blocking call on a request path

### Operability

Read each failure path the diff adds or changes as the operator on call would meet it. Look for:

- a failure the operator cannot see: caught without a log or metric, or reported without saying what failed
- a new config key or environment variable with no default, validation or documentation
- a new external call with no timeout

### Documentation

For each user-visible behaviour the diff changes (a command, flag, config key, API, setup step), search the review tree for the README, docs, changelog and help text that describe it. Text that still describes the old behaviour is a finding.

## Findings

Give each finding a **severity**:

- `must-fix`: the consequence lands on real users or data at merge or deploy. A reachable exploit, a broken existing consumer, data lost or left unmigrated.
- `follow-up`: a real consequence that can be handled after merging without harm in between.

Report at most 10 findings, `must-fix` first; when the limit forces a cut, cut from the bottom.

Each finding carries:

- **Location**: `path/to/file:line`
- **Angle** and **severity**
- **Summary**, in two or three short sentences: what the diff does and where, then "Fix:" and the change to make, or what to check when you are unsure.
- **Consequence**: who is affected, and what happens to them.
