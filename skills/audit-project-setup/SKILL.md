---
name: audit-project-setup
description: "Check a project's setup against primary evidence. Use /audit-project-setup to find missing commands, stale proof, duplicate owners, untested integrations and gaps before handover."
disable-model-invocation: true
---

# Audit project setup

Work read-only. Derive scope from the user's request, project rules, supported targets and accepted goals before reading the setup report. Use the actual project and revision. Never run setup, repair missing configuration or trigger live work during an audit.

## Try a fresh handover

When available and authorized, give a checker who did none of the setup only the request and checkout, with normal access to primary evidence. Withhold chat history, answers and private paths. Start at the project's agent instructions. Follow the published pointer to the charter, board, goals, plan, independent verdicts and recovery rules. A filename without a way to resolve it is a gap.

Have the checker name the next eligible job, owner, working directory, exact command, expected result and stop conditions, including active holds. Compare with the actual branch, deployed build, open work and latest decisions. Flag stale or contradictory records even when all links resolve. Report the first missing step. Label a builder's own rehearsal a self-check and leave independent acceptance open.

## Check the evidence

For every requested capability, show **present**, **connected** and **exercised** separately. Present means the file, tool or owner exists. Connected means the intended caller actually selects it. Exercised needs the observed result on the required build and environment. Distinguish local rehearsal from live delivery. A manual fallback only satisfies a manual requirement.

| Inspect | Challenge the claim |
|---|---|
| Installation, models and goals | Resolve skill links, local overrides and role settings in the target harness. Match each accepted goal to its baseline, target, guardrails and latest dated reading. Count unmeasured goals separately and name the next measurement and owner. |
| [Verification](../setup-verification/SKILL.md) | Compare a known CodeGraph caller with source. Trace a covered edit through local checks, PR sign-off, default-branch CI and scheduled jobs separately. Match documentation to actual selection. Inspect property replays, Tear pins and fresh schedules, completed model searches, mutations, DeepSec and gate results by area and revision. |
| [Test proof](../verify-tests/SKILL.md) and [pruning](../prune-tests/SKILL.md) | Inspect a failing assertion and its passing counterpart. Check that the intended test ran and a removed case has a demonstrated survivor. |
| [Devices](../setup-mobile-verification/SKILL.md) | Check each app, OS and required device class. Distinguish built, distributed, installed and exercised. Match runtime, backend, visible outcome and fresh read. Leave hardware and release performance open without the required device or profile. |
| Event delivery | Compare [scoped arrivals](references/receipts.md#events) with the source catalog. Try the same name on another client, build, source and walk. Each wrong scope must leave the required event missing. |
| [Owners](../setup-orchestration/SKILL.md) | Reconcile open jobs, worktrees, holds, PRs and owners. Trace a merged but unverified job to its next check. Confirm the writer cannot accept it. |
| [Main health](../setup-main-health/SKILL.md) | Compare subscriptions, filters, recipients and grants. [Trace each eligible signal](references/receipts.md#alerts) through transport, handler and recovery. Separate no qualifying failure, missed wake and reconciled incident. A skipped failed leg stays open. |
| [Progress](../project-progress/SKILL.md) | Reconcile distinct job and promise IDs, titles and outcomes with independent verdicts. Check the final walk separately. Run the [false completion checks](../project-progress/SKILL.md#challenge-the-counter) on the actual exporter. Compare evidence time, saved version, audience and last confirmed refresh. |

Use original receipts. If permitted, repeat a safe probe in a disposable copy. Do not start devices, send deliveries or modify real records just to obtain proof. Treat missing access, unsupported platforms, incomplete runs and expired evidence as open. Exclude a row only with a reason supported by project scope.

## Catch omissions

Compare stable IDs from independently derived inventories. Check plan against verdicts and verdicts against the displayed page. Equal totals can hide a substitution. For events and alerts use the [receipt checks](references/receipts.md) below the level of aggregate counts.

Set `skill` to the installed directory of this skill. Give [inventory.py](scripts/inventory.py) two UTF-8 files of safe IDs, one per line. Use no headings, blanks or duplicates. For example, run

```sh
uv run --no-project python "$skill/scripts/inventory.py" expected.txt observed.txt
```

The offline helper uses Python 3.9+ and prints JSON. Exit 0 means the same nonempty set. Exit 1 reports a gap. Exit 2 means invalid input. An empty observed file means every expected ID is missing. Agreement proves membership only. Inspect the behavior and evidence for each item.

## Report

Lead with the first gap that prevents the user from relying on the setup. Give each row's scope, three findings, evidence with revision and environment, missing proof, next check and owner. Mark simulations and stale results explicitly. Keep failed, unverified and out-of-scope rows distinct. Claim readiness only for the scope the evidence covers.
