---
name: setup-orchestration
description: "Establish project owners, isolated work, independent validation and recovery across sessions. Use /setup-orchestration for a new project or to reconcile existing threads and handovers."
disable-model-invocation: true
---

# Set up orchestration

Leave a coordinator who can resume without the original chat. Use [project orchestrator](../project-orchestrator/SKILL.md) for the charter, board, decision trail and ongoing work. For a question, report findings only. A normal setup prepares the records, briefs and rehearsal. Start live owners only when explicitly requested and allowed.

## Resolve ownership

1. Confirm the project, checkout, trusted branch, accepted goals, [verification record](../project-verification/SKILL.md), review rules, role choices and user grants. Reconcile the board with active writers, worktrees, PRs, deployments, pending requests and holds. In T3, use `t3_thread_list` and read relevant threads with `t3_thread_read`. Check the actual effects of unfinished work before resuming.
2. Fill the missing [starter records](../project-orchestrator/references/records.md) in the existing private tracker. Keep a stable job ID, dependencies, owner, write scope, proof, limits, next action and stop condition. Reserve shared devices, migrations and release slots. Account for review capacity as well as writers.
3. Give every duty a named owner, a way to receive work and a fallback on missed contact. A proposed name is unconfirmed until the owner can recover the task. Reuse an active owner. Record manual duties where the runtime lacks persistent threads.

| Duty | Receives | Returns |
|---|---|---|
| Coordinator | Goals, owner reports, holds and missed updates | Ready jobs, dependencies, decisions and handover. Keeps out of product edits. |
| Implementation owner | One bounded job in one writable checkout | Revision, independent review, checks, integration and cleanup evidence |
| Independent validator | Promises, original sources and intended build | Acceptance, return or missing proof per job, promise and final walkthrough. Never accepts their own work. |
| Health owner | Confirmed branch incidents and missed signals | One incident record, action allowed by policy, recovery proof or escalation |
| Publisher if needed | Changes to checked records | [One progress page](../project-progress/SKILL.md), last confirmed revision and next refresh |

## Bind and rehearse

- Prepare a [self-contained brief](../project-orchestrator/references/records.md#owner-brief) per owner. Follow [thread and model rules](../p3-mode/references/orchestration.md). In T3 use `t3_thread_launch` for explicitly requested independent owners in the project group with `notifyOnCompletion: true` and the right `workspaceStrategy`. Give each writer a separate worktree from the approved base. Keep bounded reviews inside the owning work thread. Keep PR watches with the PR owner.
- On an authorized launch, save the resulting binding privately. Read back the project, owner, branch and checkout before dispatching more work. After a lost response check for an existing launch before retrying. Never replace a paused writer or dispatch overlapping work. Hand branch monitoring to [health setup](../setup-main-health/SKILL.md) once.
- Rehearse one job in a disposable copy. Simulate a merge with a missing acceptance check, duplicate its report, then withhold an update. Reconcile from primary evidence. Expect one open job with the next check and owner. Supply the missing result and verify only the validator can accept it. Keep the final journey separate.
- Transfer the coordinator's duties on paper. Check the incoming owner finds the same next job, outstanding decisions and stop conditions. Preserve health and publication bindings. A hold must stop new assignments and identify any work still able to write.

Return one [handover](../project-orchestrator/references/records.md#handover) with active, proposed, manual and blocked duties, last confirmed effects and the next actions. Keep the rehearsal out of real delivery history.
