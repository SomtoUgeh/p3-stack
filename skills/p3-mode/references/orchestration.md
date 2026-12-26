# Orchestration

How to launch threads, brief delegates, and choose their models. `SKILL.md` holds who owns what. Paths here start from the **p3-mode** skill's folder.

## Standalone top-level threads

Launch each one via `t3_thread_launch` with `workspaceStrategy` (`worktree` for writers, one writer per worktree, `notifyOnCompletion: true`, placed in the project topic group). `notifyOnCompletion: true` requires a `message` on launch. It covers run 1 plus the delegate and background follow-up runs it starts, not later `t3_thread_send` turns. It ends after 24 hours with no notice. It lives in memory and is dropped on caller archive or server restart. Multi-turn owners push concise exit reports back via `t3_thread_send` (`mode: "auto"`), roots keep turns short with zero lingering background tasks or shells, and T3-managed Antigravity roots never use Antigravity's native `schedule(...)` timer (an active native timer holds the T3 run open and queues all inbound deliveries).

## Delegates inside a work thread

Spawn each bounded sub-task with `delegate_task` (`mode: "async"`, end the turn without polling so T3 wakes the thread on completion, drain with `task_status`, stop with `task_cancel`), file pointers not inlined context, and a named role per worker. Sending `t3_thread_send` to a finished `app_owned` `delegate_task` child thread mints a new durable `taskId` with `completionWake: "always"`. Independent cross-model adversarial reviews run inside the work thread via `delegate_task` (`isolation: "shared"` on that thread's worktree, zero parent history, different vendor or model) and return both child `taskId` and `childThreadId` plus the verbatim verdict so the root can verify it directly with `t3_thread_read` before clearing merge. In OpenCode, discover `delegate_task` via `execute` `search({ query: "delegate_task" })` and call `tools["t3-code-<hash>"].delegate_task(...)`. If a runtime omits `delegate_task`, the root launches a separate top-level review thread via `t3_thread_launch` with `workspaceStrategy: { type: "existing_worktree", worktreePath }`.

## Defaults for every `delegate_task` call

A delegate you spawn directly inside a playbook step gets the brief in `references/p3-agent.md`. The thread that receives `/p3-mode` runs the playbook itself. Routed workflow skills (`interrogate`, `swarm`) set their own roles. Respect them.

`setup-p3` writes `p3-models.md`, whose per-role lines, resolved against `orchestrator_capabilities`, override the defaults below and the role models in the routed skills (`arena`, `swarm`, `interrogate`). Never hardcode a slug. A role with no line keeps its default. A line of `inherit-parent` or `auto` runs the role on the parent model, so omit the model. Each code playbook reads its own line (`feature, refactoring`, `bug-fix`, `perf-issue`, or `hillclimb`), prose and judgment read `judgment and prose`, and trivial mechanical edits read `swarm workers`. If `p3-models.md` has no `# defaults: 3` line, an older setup wrote it. Keep honoring its lines, and tell the user once per session to rerun `/setup-p3`.

- Code, prose, and judgment: the most capable model detected, at xhigh.
- Trivial mechanical edits: the fastest strong model detected, at high.
- Diverse review and design panels: one runner per model family, up to three, spread across providers first, each at high.

A second opinion is the same prompt on another vendor's model.

## The strongest model is an exception

A model stronger than the role's own runs outside a panel only when the user named it for this task or two xhigh runs of the same brief on the role's model failed its check. Say which. Difficulty alone never qualifies.

## Match the model to the job

Start from the role's line or default, keep its provider and model, and set the effort the job needs. The `setup-p3` budget sets each role's starting effort. Panel seats keep their listed effort. Raise any other role one step, up to xhigh, for the hardest or subtlest work, lower it one step for judgment, and two or more steps for routine work. No role runs above xhigh. A model with a fast option always runs with it. Verification always runs on the `swarm workers` role. Set only that model's effort and fast options, named as `orchestrator_capabilities` names them (effort is `effort`, `reasoningEffort`, `reasoning_effort`, `variant`, `thought_level`, or `reasoning` by provider; fast is `fastMode` or `serviceTier: "priority"`), in `delegate_task`'s `target.options`. Read the allowed values from `orchestrator_capabilities`, never from memory, and use the nearest one when the level is missing. If `delegate_task` rejects a target, never pass it again. Fall back to the role's line as written, then the calling skill's fallback, then the closest valid model of the same family, then omit the model. Say so.

## Fresh delegates by default

Give a fix round, a follow-up, a retry, or the next queue item to a fresh `delegate_task` with the original brief, every later directive, and the prior agent's report and branch. Message an existing worker only when the work needs state that lives in it and is costly to move: its checkout, its uncommitted changes, or a process it still runs.
