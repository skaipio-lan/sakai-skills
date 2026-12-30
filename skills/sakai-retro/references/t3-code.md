# T3 Code

Use the host tools available in this environment.

1. For the current thread, get `currentThreadId` from `t3_thread_list`. Read the target with `t3_thread_read`. Start with messages. Request `view: "activity"` for disputed steps, skill invocations, `SKILL.md` reads, tool results and delegation links. Follow `earlierPosition` as `beforePosition` only as far as needed.
2. Follow explicit child links and verified parent relationships. Match PRs through `list_thread_pull_requests`. A shared project or similar title alone is insufficient.
3. Check execution evidence before attributing results. Reading a child's final result can mark it delivered. Avoid consuming pending handoffs or polling live work. Use the thread's returned `link` when citing it privately.

Even complete activity logs can omit skill lists and instructions injected by the host or hooks. Mark availability or loading unknown unless evidence from that session establishes it.

For GitHub, use `pull_request_read` with the target repository and number. Include resolved review threads when tracing fixes. Use `list_issues` and `read_issue` in the destination project. Keep T3 links out of issue drafts.
