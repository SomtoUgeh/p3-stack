---
name: project-orchestrator
description: "Set up or take over a project with several work owners. Use /project-orchestrator for the coordinating thread, project charter, work board, handoffs, independent acceptance, and missed updates."
disable-model-invocation: true
---

# Project orchestrator

Keep one place that can answer three questions. Who owns the next change? What evidence would close it? What needs the user?

For a question, inspect and report. For setup, prepare the records and rehearse one job. Leave live agents, hooks, schedules and release settings alone unless the user requested those operations and the runtime permits them. A plan grants no authority.

## Set up a project

1. Read the repo rules, accepted [goals](../project-goals/SKILL.md), [verification record](../project-verification/SKILL.md), and current work. Match the checkout, default branch, environments, active owners, open PRs, and real release checks. Resolve conflicting instructions before relying on them.
2. Use the existing tracker. Where records are missing, fill the [starter records](references/records.md) in a private project folder outside the product checkout. Leave one pointer for the next model. Keep project instructions under version control where that is the convention.
3. Assign one coordinator, a writer for each job, an independent checker, and a [main health](../main-health/SKILL.md) owner. Give the [progress page](../project-progress/SKILL.md) one publisher if requested. Roles can be manual. A writer cannot accept their own work. Name the person who decides scope, spending, production access, and exceptions.
4. Inventory existing triggers before proposing any. Prepare the [event plan](../main-health/references/events.md) for this project. Record the owner of each trigger, how to verify it and when to stop. If hooks are unavailable, check the same evidence at each handoff.
5. Rehearse a job from an actual goal in a disposable copy. Simulate a merge with one missing check. The board must still name that check and its owner. If a second model is available and authorized, have it recover the next action from the records alone. Record which parts were simulated.

## Coordinate the work

- Start from the earliest unfinished user journey. Pick ready jobs with disjoint writes. Reserve shared migrations, release slots and devices. Count reviewers and pending work against the project's capacity, cost and machine limits. Leave blocked jobs visible and continue independent ones.
- Follow the [P3 ownership rules](../p3-mode/references/orchestration.md) within the host's permissions. Keep the coordinator out of product edits. Each authorized work owner has one checkout and owns its own reviews, PR and cleanup. Use the [owner brief](references/records.md#owner-brief) even for a handoff without T3.
- On a report, inspect the actual diff, review, checks and withheld approvals for the reported revision. Check again if the head changes. Have the owner follow the repository's merge policy. A failure on the default branch goes to the health owner. Record which dependent work must wait.
- After merge, check the integrated revision and the required environment. Record what shipped. Attach every loose end to a job before reporting it. Only the checker writes the [acceptance verdict](../project-verification/SKILL.md#record-the-verdict). On a return, reopen the same job with the failing evidence. Refresh progress from those records.

## Reconcile or hand over

On a wake, compare the board with open and merged PRs, checks, the deployed revision, active writers, pending requests and queued messages. Use `t3_thread_list` first and `t3_thread_read` for changed, overdue, missing or blocked owners. Inspect child results and actual side effects before retrying. An idle thread can be waiting on a review. Confirm the old writer has stopped before replacing it.

Run the [missed-event check](../main-health/references/events.md#missed-events) once. Record each change once. Surface only a new decision, a blocker, a missed result or a material change in progress.

On a hold, stop new dispatches and relay the hold to active owners. Check pending merges and authorized automatic actions. Report anything still able to write. At a handoff, save the next three actions and use [session pickup](../p3-mode/playbooks/session-pickup.md#taking-over-an-orchestrator). Transfer only the coordinator's duties. The health owner keeps its alerts and the publisher keeps the same page.

**Reply:** what the user can do now, the next missing proof and owner, any decision that needs them, and where a new model can resume. Distinguish proposed, configured and observed behavior.
