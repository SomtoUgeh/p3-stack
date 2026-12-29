---
name: setup-main-health
description: "Prepare and validate monitoring for the default branch. Use /setup-main-health for webhooks, missed deliveries, sign-off, release checks and a bounded auto-repair policy."
disable-model-invocation: true
---

# Set up main health

Use [main health](../main-health/SKILL.md) for triage and closing incidents. Start in **observe only**. A question calls for a read-only inventory. Setup produces a private configuration and proves the routing offline. Connect only the live integrations the user authorized and the runtime supports.

## Match the project

1. Read the trusted branch rules, actual workflow files, path filters, job matrix, status contexts, release path and deployment gates. Compare these with existing subscriptions, scheduled checks, disabled routes, owners and recent runs. Include infrequent and manual checks. Name the missing signals.
2. For each signal, record the source and filter, recipient, duplicate key, evidence, escalation, allowed retry and stop condition. Use one persistent health owner. Keep PR watches with PR owners, missed-event reconciliation with the coordinator, and page refresh with the publisher.
3. For GitHub, adapt the [profile](../main-health/assets/profile.json) and [synthetic events](../main-health/assets/events.json) to the repository, branch and optional contexts. Map each filename to its actual triggers. Run the [offline planner](../main-health/scripts/plan.py) per the [event guide](../main-health/references/events.md#rehearse-offline). Test a disallowed trigger on a monitored path. Keep other providers, check runs and unsupported triggers on their own verified mapping or a manual checklist.

## Define the limits of repair

Map each class to the project's explicit grants for retry, edit, open PR, push, merge and deploy. Leave absent grants closed. A webhook, an example from another project or a successful rehearsal grants nothing.

- Confirm a suspected infrastructure failure before the one permitted retry. Check earlier attempts. Escalate a repeat. Distinguish stale test selectors from a test that failed to detect a real regression. Use [verify-tests](../verify-tests/SKILL.md) to prove the difference.
- Allow at most one active repair. Reconcile open work and recheck the failing revision, attempt, holds and current head before acting. An authorized repair follows the normal [failure procedure](../main-health/SKILL.md#handle-a-failure), review, sign-off and merge gates. Escalate work outside the allowlist. Keep deployment decisions separate.
- Record every failed job and matrix leg. Require them to run and pass on a relevant attempt or descendant. A skipped job stays open. For release success, fetch the current branch and check whether anything merged and whether that revision lacks sign-off. Never synthesize a status.

## Exercise each route

| Exercise | Required result |
|---|---|
| Matching failure, duplicate delivery, then a different delivery of the same failure | One owner and incident. A fresh attempt is evaluated separately. |
| Transport accepted, handler never ran | Direct handling stays unverified. The backstop finds the missing decision once. |
| Other repository, branch, workflow or status context | No action |
| Missing alert or restart | Reconcile from the forge and recover the same incident without a second repair |
| Green rerun missing a failed leg, then a full pass | Remain open until the missing leg passes and required sign-offs are confirmed |
| Paused owner or expired event | Preserve the hold, inspect actual state and escalate stale work |

The planner tests filters and delivery IDs only. Rehearse the rest separately against the incident record. For an authorized installation follow [configuration and rollback](../main-health/references/events.md#hand-off-a-proposed-configuration). Reuse matching bindings. Compare both saved ends. [Match eligible occurrences to receipts](../audit-project-setup/references/receipts.md#alerts) for each route. Without a qualifying event, report the window as unexercised. Keep private endpoints and event contents out of the report.

Return each route's proposed, saved, rehearsed and observed state, last successful [reconciliation](../main-health/references/events.md#missed-events), manual fallback and owner. Never break the default branch to test monitoring.
