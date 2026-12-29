---
name: audit-project-setup
description: "Check a project's setup against primary evidence. Use /audit-project-setup to find missing commands, stale proof, duplicate owners, untested integrations and gaps before handover."
disable-model-invocation: true
---

# Audit project setup

Work read-only. Derive scope from the user's request, project rules, supported targets and accepted goals before reading the setup report. Use the actual project and revision. Never run setup, repair missing configuration or trigger live work during an audit.

For independent acceptance, use a checker who did none of the setup when available and authorized. Give them only the request, starting record and access to primary evidence. Have them state the next owner, command, expected result and stopping condition from those records. If the builder checks their own work, label it a self-check. Keep independent acceptance open.

## Check the evidence

For every requested capability, show **present**, **connected** and **exercised** separately. Present means the file, tool or owner exists. Connected means the intended caller actually selects it. Exercised needs the observed result on the required build and environment. Distinguish local rehearsal from live delivery. A manual fallback only satisfies a manual requirement.

| Inspect | Challenge the claim |
|---|---|
| Installation, models and goals | Resolve the actual skill paths and links from the target harness. Check the selected role settings, accepted decisions, baseline, targets and guardrails. Can another model find the next check from one entry point? |
| [Verification](../setup-verification/SKILL.md) | Compare a known caller with source. Check discovery and CI selection for a covered file. Inspect property replays, Tear pins and fresh runs, completed model searches, mutation outcomes, applicable DeepSec and actual gate results on the relevant revision. |
| [Test proof](../verify-tests/SKILL.md) and [pruning](../prune-tests/SKILL.md) | Inspect a failing assertion and its passing counterpart. Check that the intended test ran and a removed case has a demonstrated survivor. |
| [Devices](../setup-mobile-verification/SKILL.md) | Account for every supported app, OS and required device type. Match the build, backend, visible outcome and persisted result. |
| [Owners](../setup-orchestration/SKILL.md) | Reconcile open jobs, worktrees, holds, PRs and owners. Trace a merged but unverified job to its next check. Confirm the writer cannot accept it. |
| [Main health](../setup-main-health/SKILL.md) | Compare source filters and receiver bindings, grants, recent delivery and reconciliation evidence. Look for an ignored, repeated or missed event and a failed job a later pass skipped. |
| [Progress](../project-progress/SKILL.md) | Reconcile job IDs in the source snapshot and the corresponding titles on the page. Recompute distinct job and promise counts from independent verdicts. Compare the final walkthrough separately. Match publication to the saved page, audience and last successful refresh if requested. |

Use original receipts. If permitted, repeat a safe probe in a disposable copy. Do not start devices, send deliveries or modify real records just to obtain proof. Treat missing access, unsupported platforms, incomplete runs and expired evidence as open. Exclude a row only with a reason supported by project scope.

## Catch omissions

Compare stable IDs from independently derived inventories. For example, take expected event IDs from the source catalog and observed IDs from a walkthrough on the required build. Include the app in each ID. Compare page entries separately. Check freshness and review raw delivery counts before reducing repeat traffic to unique IDs.

Set `skill` to the installed directory of this skill. Give [inventory.py](scripts/inventory.py) two UTF-8 files of safe IDs, one per line. Use no headings, blanks or duplicates. For example, run

```sh
uv run --no-project python "$skill/scripts/inventory.py" expected.txt observed.txt
```

The offline helper uses Python 3.9+ and prints JSON. Exit 0 means the same nonempty set. Exit 1 lists missing and unexpected IDs, even when counts agree. Exit 2 means invalid input. An empty observed file means every expected ID is missing. Agreement proves membership only. Inspect the behavior and evidence for each item.

## Report

Lead with the first gap that prevents the user from relying on the setup. Give each row's scope, three findings, evidence with revision and environment, missing proof, next check and owner. Mark simulations and stale results explicitly. Keep failed, unverified and out-of-scope rows distinct. Claim readiness only for the scope the evidence covers.
