### Session pickup

**You own the resume point. Read the prior trail, don't redo it.**

1. Locate the prior trail. The thread (`t3_thread_read`, `t3_thread_search`), a delegated task (`task_status` for its latest report), or a pushed branch. Read the last messages first, then scan back for the decision points. Parse a long thread in a delegated task and keep the reduced timeline in the main thread (the **principle-guard-the-context-window** skill). Pick each delegate's effort for the job, per [`references/orchestration.md`](../references/orchestration.md).
2. Reconstruct operational state. The branch and worktree, what already landed (`git log`, `git diff` against the base), the open todos, the decisions made. The prior trail is authoritative input. Resist the bias to re-derive it. On GitHub or GitLab, run `/catch-up`'s read-only `scripts/triage-branch` (`gh` or `glab`, honoring `GITLAB_HOST`) for live PR/MR state, base overlap, touched migrations and `covered.txt` records, and the suggested disposition.
3. Diff done vs pending. Compare what shipped against what was planned, name the resume point, do not re-run the prior repro or redo completed work. A "let me verify from scratch" pass means you're treating the trail as untrustworthy when it's authoritative.
4. Route the remaining work to the matching playbook and pick the verdict: continue the execution, ship a finished recommendation, ratify or override a prior conclusion, postmortem a failed run, or settle a stale or merged branch with `/catch-up` (DROP, MODERNIZE, or REWORK). The pickup playbook ends here. The routed playbook owns the rest.
5. Verify the inherited claims against the original goal on the real artifact (the **principle-prove-it-works** skill). A passing prior self-report is not the proof.

**Reply:** where the prior agent stopped, what you inherited vs redid (ideally nothing redone), the resume point, and the outcome.

### Taking over an orchestrator

When you replace an orchestrator thread, read the [project records](../../project-orchestrator/references/records.md#handover). Keep one active coordinator. Follow these steps, then route the remaining work with step 4 above.

1. Start only on the operator's yes. Read the handover note, then compare it with the live threads (`t3_thread_list`, plus `t3_thread_read` on each worker ID in the trail), pending requests (`t3_pending_request`), and schedules (`list_scheduled_tasks`). Live state wins.
2. Send the new thread ID once to each unsettled worker that reports to the old thread. Use `t3_thread_send` with `mode: "auto"` and a `clientRequestId` built from the old, new, and worker thread IDs. Tell the worker that nothing else changes.
3. Transfer only the coordinator's authorized duties. For an approved schedule move, call `schedule_task` from the new thread with the existing `scheduledTaskId` and `bindToCurrentThread: true`. Verify the binding and unchanged settings with `list_scheduled_tasks`. Leave health webhooks and publication with their respective owners.
4. Read every message on the old thread after the note was written, and every page of its queue. Pass the old thread's `threadId` on each `t3_queue` call (`list`, `read`, `cancel`), because the default is your own queue. Record each result once. Cancel only the queue items that you handled.
5. Wait for the old thread to go idle, then repeat step 4.
6. Settle the old thread with `t3_thread_organize`. Do not archive it, because archiving drops completion notices.
