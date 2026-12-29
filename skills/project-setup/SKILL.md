---
name: project-setup
description: "Set up P3 for a new or existing project in one pass. Use /project-setup for model choices, goals, verification, orchestration, main health, progress and a handover another model can use."
disable-model-invocation: true
---

# Project setup

Run `/project-setup` in the project. No arguments required. An optional sentence can name the user journey to start with. Leave the project ready for another model to pick up from its records alone.

Do the local setup and a rehearsal. For an audit alone, use [`/audit-project-setup`](../audit-project-setup/SKILL.md) without writing. For a question, report findings. Read each applicable skill before using it. Reuse earlier results across steps and keep existing IDs and owners. Follow the project's instructions and the user's grants. Continue independent work when a step is blocked.

## Understand the project

1. Read the instructions, existing decisions, recent changes, build and test commands, workflows and open work. Confirm the checkout, default branch, environments and active owners. Keep unrelated edits intact. Separate observed behavior, decisions and assumptions.
2. Use [setup-p3](../setup-p3/SKILL.md) for role assignments and reasoning budget. Reuse valid project or global choices. If a choice is missing, propose a mapping from available models and follow its confirmation steps before writing. If discovery is unavailable, leave the mapping alone and continue. Handle verification in the steps below so the user gets asked once.
3. Identify who uses the product and what they should be able to finish. Trace one representative journey from entry point to stored or visible result with [CodeGraph or source search](../project-verification/SKILL.md#trace-the-change). Use [how](../how/SKILL.md) for unclear flows, [architect](../architect/SKILL.md) for boundaries and [interrogate](../interrogate/SKILL.md) for contested designs when needed. If the project is empty, start from the user's brief. Ask for the first outcome if none is known. Never invent a baseline.
4. Prototype technical choices an experiment can settle. Compare on the same criteria and recommend an option from [observed results](../empirical-research/SKILL.md). Group unresolved product decisions and preferences for the user. Continue work that does not depend on them.

## Connect goals to checks

- Use [design principles](../design-principles/SKILL.md) and [project goals](../project-goals/SKILL.md) to record scope, decisions, measures, targets and guardrails. Keep proposals distinct from accepted choices. Link the records once from the project's agent instructions.
- Use [project verification](../project-verification/SKILL.md) to map each promise to code, a repeatable check, the required environment, evidence and an owner. Turn the gaps into a prioritized plan with dependencies. Include the final connected walkthrough.
- Use [`/setup-verification`](../setup-verification/SKILL.md) to connect applicable checks to the real runner and CI. Include CodeGraph, properties, Tear event order, TLA+ or TLA-ts, mutation tests, performance and required reviews such as DeepSec where relevant.
- Use [`/verify-tests`](../verify-tests/SKILL.md) on a representative regression. Use [`/prune-tests`](../prune-tests/SKILL.md) in audit mode to identify overlap. Setup alone never removes tests.
- For native targets, use [`/setup-mobile-verification`](../setup-mobile-verification/SKILL.md). Record browser, iOS, Android and physical-device results separately. Explain exclusions. Keep unavailable checks open.

## Set up ownership and recovery

1. Use [`/setup-orchestration`](../setup-orchestration/SKILL.md) to establish the charter, board, decision trail, owner briefs and handover. Separate implementation from independent acceptance.
2. Use [`/setup-main-health`](../setup-main-health/SKILL.md) to prepare and test the branch monitoring and repair rules. Reuse the health owner and any existing bindings.
3. Use [project progress](../project-progress/SKILL.md) to build a local preview from the project's records. Show changes, blockers, decisions and next actions. The renderer counts accepted jobs and verified promises and shows the final walkthrough. Report merges separately from the delivery history. If evidence is insufficient, name the gap and preserve the last good page. For authorized publication, keep one Claude Artifact and confirm the saved version and audience.

Setup alone leaves live threads, webhooks, schedules, automatic repairs, pushes, merges, publication and deployment unchanged. Apply only actions the user authorized and the runtime permits. Distinguish proposed settings, saved configuration and behavior seen in a real run.

## Prove the handover

Use one disposable rehearsal across these skills. Keep simulated results out of real evidence. [Challenge the project's progress counter](../project-progress/SKILL.md#challenge-the-counter) with a blocked promise and pending walk. Check that a merged job with missing proof stays open. Rehearse a delivery accepted without an owner action and prove the backstop finds it once.

Link one starting point from the project's agent instructions. Include decisions, commands, verification, ownership, recovery, progress and next actions. Keep private operational details outside the checkout. Finish with [`/audit-project-setup`](../audit-project-setup/SKILL.md) against the original request, including the [fresh handover](../audit-project-setup/SKILL.md#try-a-fresh-handover).

**Reply:** link the starting point and progress page if available. State what is ready, what was rehearsed, what still needs activation or evidence and which decisions need the user. Recommend the next action and its owner.
