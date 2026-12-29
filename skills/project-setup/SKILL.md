---
name: project-setup
description: "Set up P3 for a new or existing project in one pass. Use /project-setup for model choices, goals, verification, orchestration, main health, progress and a handover another model can use."
disable-model-invocation: true
---

# Project setup

Run `/project-setup` in the project. No arguments required. An optional sentence can name the user journey to start with. Leave the project ready for another model to pick up from its records alone.

Do the local setup and a rehearsal. For a question or an audit-only request, report findings without writing. Read each linked skill before using it. Follow the project's instructions and the user's grants throughout. On a repeat visit, reconcile the existing records, keep their IDs and fill only the gaps. Never treat a missing integration as a reason to stop unrelated work.

## Understand the project

1. Read the instructions, existing decisions, recent changes, build and test commands, workflows and open work. Confirm the checkout, default branch, environments and active owners. Keep unrelated edits intact. Separate observed behavior, decisions and assumptions.
2. Use [setup-p3](../setup-p3/SKILL.md) for role assignments and reasoning budget. Reuse valid project or global choices. If a choice is missing, propose a mapping from available models and follow its confirmation steps before writing. If discovery is unavailable, leave the mapping alone and continue. Handle verification in the steps below so the user gets asked once.
3. Identify who uses the product and what they should be able to finish. Trace one representative journey from entry point to stored or visible result with [CodeGraph or source search](../project-verification/SKILL.md#trace-the-change). Use [how](../how/SKILL.md) for unclear flows, [architect](../architect/SKILL.md) for boundaries and [interrogate](../interrogate/SKILL.md) for contested designs when needed. If the project is empty, start from the user's brief. Ask for the first outcome if none is known. Never invent a baseline.
4. Prototype technical choices an experiment can settle. Compare on the same criteria and recommend an option from [observed results](../empirical-research/SKILL.md). Group unresolved product decisions and preferences for the user. Continue work that does not depend on them.

## Connect goals to checks

- Use [design principles](../design-principles/SKILL.md) and [project goals](../project-goals/SKILL.md) to record scope, decisions, measures, targets and guardrails. Keep proposals distinct from accepted choices. Link the records once from the project's agent instructions.
- Use [project verification](../project-verification/SKILL.md) to map each promise to code, a repeatable check, the required environment, evidence and an owner. Turn the gaps into a prioritized plan with dependencies. Include the final connected walkthrough.
- Choose [checks](../project-verification/references/checks.md) by risk. Cover unit, integration, contract and end-to-end behavior, properties, Tear event order and replay, TLA+ or TLA-ts invariants, deliberate breaks and test pruning where relevant. Check reliability, performance, CI and required reviews including DeepSec where used. Record browser, iOS, Android and physical-device results separately.
- Reuse working harnesses. Where needed, [create](../create-verification-skill/SKILL.md) or [maintain](../maintain-verification-skill/SKILL.md) the app checks and [create](../create-formal-verification-skill/SKILL.md) or [maintain](../maintain-formal-verification-skill/SKILL.md) formal checks. Use [statechart](../statechart/SKILL.md) to explain a model when useful. Record an unavailable check as open.

## Set up ownership and recovery

1. Use [project orchestrator](../project-orchestrator/SKILL.md) to establish the charter, board, decision trail and handover. Identify the coordinator, one writer per job, an independent checker, a main-health owner and one progress publisher. Include capacity, shared resources, review and escalation rules. Prepare self-contained briefs. For authorized T3 work, use the [thread and worktree rules](../p3-mode/references/orchestration.md). Reuse active owners.
2. Use [main health](../main-health/SKILL.md) to inventory CI, sign-off, release, deployment, webhooks and missed-event recovery. Assign [PR watches](../babysit-pr/SKILL.md) to their owners. Define duplicate handling, retry limits, stale work and the exact recovery evidence. Keep one repair active at a time. A later green run that skipped a failed job leaves it open.
3. Use [project progress](../project-progress/SKILL.md) to build a local preview from the project's records. Show changes, blockers, decisions and next actions. The renderer counts accepted jobs and verified promises and shows the final walkthrough. Report merges separately from the delivery history. If evidence is insufficient, name the gap and preserve the last good page. For authorized publication, keep one Claude Artifact and confirm the saved version and audience.

Setup alone leaves live threads, webhooks, schedules, automatic repairs, pushes, merges, publication and deployment unchanged. Apply only actions the user authorized and the runtime permits. Distinguish proposed settings, saved configuration and behavior seen in a real run.

## Prove the handover

Use a disposable copy for the rehearsal. Keep synthetic results out of the project's evidence.

- Run one suitable check. Demonstrate a regression it catches where safe. Simulate a merged job with missing proof. Check that the job stays open, the board names the next owner and the page agrees.
- Rehearse a failure and repeat its delivery using the [event guide](../main-health/references/events.md). The offline planner only selects events. Separately withhold the alert and reconcile the same failed run against the board. Both paths should lead to one incident with a named owner. Verify live delivery separately.
- Leave one starting point linking the decisions, setup commands, verification record, work owners, health procedures, progress and next actions. Keep private operational details outside the checkout. When available and authorized, have a fresh model use only those records to find the next job, check and stop condition. Otherwise mark that handoff unverified.

**Reply:** link the starting point and progress page if available. State what is ready, what was rehearsed, what still needs activation or evidence and which decisions need the user. Recommend the next action and its owner.
