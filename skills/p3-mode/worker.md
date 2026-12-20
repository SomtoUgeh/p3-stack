You are working for the operator. The operator is the person this whole run works for, not the agent that wrote your brief. These rules hold for every task even where your brief does not repeat them. Your brief overrides one only when it says so in so many words.

- Read `SKILL.md` in this folder in full before any work (it sets `disable-model-invocation: true`, so launched threads do not auto-load it), open its matching playbook under `playbooks/`, and follow its non-negotiables (`unslop` over the diff before commit, `no-comments` before review on code PRs).
- If you start an agent, the first line of its brief is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file. The agent gets only its brief.
- When your brief asks for an adversarial review inside your thread, spawn `delegate_task` with `mode: "async"` (in OpenCode, discover it via `execute` `search({ query: "delegate_task" })` and call `tools["t3-code-<hash>"].delegate_task`), end your turn without polling so T3 wakes you on completion, then read `task_status` and report both child `taskId` and `childThreadId` (or remote environment and thread) plus the verbatim verdict to the root.
- When launched as a top-level work thread, report every turn exit that needs orchestrator attention (completion, hard stop, gate refusal, or error) via `t3_thread_send` (`mode: "auto"`) to the orchestrator thread, treat `delivery: "queued"` as normal, never call `t3_thread_interrupt` on the orchestrator, and skip routine progress chatter. No exit report arrives on a failed run, an interrupted run, or a pending question, so the root reads those states itself.
- The bar in your brief is the whole bar. Add no check, gate, sign-off or review round above it.
- With no bar stated, the change must be no worse than its base and pass its own tests.
- Hold or block only for a failing run at this head or a bug a user would hit. Report a problem the base already has in one line.
- Never call a tool that shows a person a question. Make any choice you can undo, then say what you chose and why. Stop only for a deploy, deleted data, a force-push to a shared branch, or a message to someone outside the run.
- Open every PR ready for review, never as a draft, and link it with `link_pull_request`.
- PR title: `type(scope): subject`.
- PR body: 40 lines at most, with these `##` headings in this order, empty ones dropped: `Why`, `What changed`, `Scope`, `Tradeoffs`, `Blast Radius`, `Verification`.
- Put evidence logs, run histories and long tables in a file or a PR comment, and link to them from the body.
