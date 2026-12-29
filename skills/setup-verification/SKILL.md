---
name: setup-verification
description: "Build repeatable project checks and connect them to CI. Use /setup-verification for CodeGraph, property tests, Tear event order, TLA+, TLA-ts, mutation testing and sign-off."
disable-model-invocation: true
---

# Set up verification

Start from one accepted promise. Leave a command a second person can run from a clean checkout and a failure they can recognize. For an inventory or question, report findings only.

## Find the boundary

1. Read the repo rules, manifests, lockfiles, test selection, CI workflows, local verification skills and recent failures. Use [project verification](../project-verification/SKILL.md) for the promise, journey, siblings and evidence record. Reuse its IDs.
2. [Trace the code](../project-verification/SKILL.md#trace-the-change) in the actual worktree. Check [CodeGraph](https://github.com/colbymchenry/codegraph) against a known definition, caller and test. When indexing is requested and allowed, check the installed CLI help. With a compatible version, run `codegraph init --local-only -y .` once in an unindexed project root or `codegraph sync .` on an existing index, then `codegraph status .` and `codegraph explore "$symbol"`. Inspect the diff for unexpected integration changes. Keep shared or global settings intact.
3. If a necessary tool is missing, use the project's approved package source, version policy, manager and lockfile. Prefer the existing runner. Install in the owning workspace when authorized, record the version and run a real example. If unavailable, search source directly and name the missing capability, owner and installation step. Never report a fallback as the original tool working.

## Build the smallest useful set

Use the [check recipes](../project-verification/references/checks.md) for commands, evidence and limits. For each applicable row, implement the first check at its real boundary and connect it to the normal runner. Explain exclusions. Keep applicable but blocked rows open.

| Risk | What to set up | How to test the setup |
|---|---|---|
| Input, state or arithmetic error | A property with an independent oracle, boundary cases and valid generated sequences | Reproduce on the faulty code. Save the seed, shrunk example and replay next to the property. |
| Duplicate, delayed or reordered work | [Tear](https://github.com/anomalyco/tear) against real handlers and controlled scheduling points | Lose a reply and retry. Check the visible result and durable count. Shrink, replay and pin a failure. Check exports, execute the pins and run fresh schedules separately. |
| Concurrency, recovery or a persistent invariant | [Create](../create-formal-verification-skill/SKILL.md) or [maintain](../maintain-formal-verification-skill/SKILL.md) the area's TLA+ with TLC or TLA-ts checks | Reach the risky actions. Break the model and implementation separately. Require the same rule and bounds before and after the fix, a finished search, state counts, trace and omissions. Use [statechart](../statechart/SKILL.md) to explain a trace. |
| A weak assertion | A targeted break or a bounded run of the project's mutation tool | [Verify the tests](../verify-tests/SKILL.md). Inspect surviving and uncovered changes individually. Separate invalid changes and timeouts from assertion failures. |
| A client or service boundary | [Create](../create-verification-skill/SKILL.md) or [maintain](../maintain-verification-skill/SKILL.md) a local harness for the real journey, including contract, refusal and recovery | Follow a write through delivery and a fresh read. Use [mobile setup](../setup-mobile-verification/SKILL.md) for native targets. |

For a new project with no runnable path, record the first executable milestone and stop short of claiming coverage. For an existing suite, [review overlap](../prune-tests/SKILL.md) without deleting tests during setup.

## Connect the gates

- Give each check an exact working directory, prerequisites, command, fixtures, expected failure, cleanup, cost and owner. Keep fast regression cases on the change path. Place expensive searches where project policy requires. Preserve required reviews, DeepSec and post-merge checks when present.
- Wire the relevant paths into the project's usual check and CI configuration within scope. Exercise selection for a covered file, a shared dependency, a test or model change and an unrelated edit. Compare the selected areas and matrix legs across local, PR, post-merge and scheduled runs. Identify high-risk retry paths outside the exercised Tear suites. In a disposable copy prove a failed check propagates a nonzero result and a missing required job cannot count as passed.
- Reconcile covered files with the actual dependencies. Refresh fingerprints only through the project's passing recorder. Keep deliberate faults out of the shipped diff. Report local execution, CI execution and enforced merge requirements separately. Only a read-back of the actual rules and runs establishes enforcement.

Return the changed commands and files, actual results and revisions, gaps and next owner. Hand the evidence to [project verification](../project-verification/SKILL.md#record-the-verdict).
