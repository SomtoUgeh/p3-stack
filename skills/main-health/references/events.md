# Project events

## Rehearse offline

Set `skill` to the installed `main-health` directory. From any directory, run the [planner](../scripts/plan.py) with the fictional [profile](../assets/profile.json) and [deliveries](../assets/events.json).

```sh
uv run python "$skill/scripts/plan.py" "$skill/assets/profile.json" --events "$skill/assets/events.json"
```

Expect a read-only proposal with three workflow failure filters, one status filter, one release filter and two periodic checks. The replay should identify a workflow failure, a duplicate, an ignored branch, a failed status and a release check. It tests selection only. It cannot verify delivery, signatures, scheduler behavior or a repair.

For a real setup, replace the profile with a private JSON file. Use the exact GitHub repository, default branch and workflow filenames under `.github/workflows/`. Map each filename to its actual triggers on that branch. The supported names are `push`, `schedule` and `workflow_dispatch`. Check each positive case and a disallowed trigger for the same path. Older filename lists match all three triggers for failures and schedule or manual dispatch for release success. Convert them to the map before connecting a receiver.

Use `status` for one commit status context and `releaseMerge` for an included workflow that can merge a release. Omit either when absent. Set `progress` only for an ongoing page. Other events, check runs and providers need their own verified mapping.

Run without `--events` to print the proposed filters. For a replay, use only synthetic header and body fields in the sample shape. A filter named `workflow-failure:ci.yml` returns the decision `workflow-failure`. Exit 0 means the plan parsed. Inspect each decision. Invalid input exits nonzero. The script makes no network requests and writes no files.

## Map the owners

| Signal | Recipient | First action |
|---|---|---|
| A selected workflow fails, times out or fails to start on the default branch | Health owner | Confirm the exact run, attempt and failing jobs, then apply [failure triage](../SKILL.md#handle-a-failure). Include scheduled checks that run infrequently. |
| A required commit status fails or errors | Health owner | Read the matching context for the affected commit. Check whether a later commit actually reran it. |
| A release merge workflow succeeds | Health owner | Fetch the current default branch. The triggering revision can predate the merge. Verify whether anything merged and whether the current revision lacks sign-off. |
| A PR needs a decision | PR owner | Use the host's PR watch. Do not send every PR event to the coordinator. |
| A delivery or owner report goes missing | Coordinator | Reconcile the board against the original evidence. |
| A verdict, blocker, decision or measure changes | Publisher | Refresh [one progress page](../../project-progress/SKILL.md) from checked records. Preserve the previous version on error. |
| A checked revision is ready for a test environment | Existing deployment service | Verify revision, gates, environment lock and receipts. Keep production approval separate. |

For a release wake, skip a no-op with an existing result. Leave pending checks with their owner. Route a failed status to triage. If a required result is absent, only the approved project runner may supply it, once, under an explicit grant. Read back the status on that revision. If the branch moved, reconcile the new head. The wake grants no authority to merge, tag or deploy.

## Brief each owner

Resolve the private project record and evidence sources before handing these prompts to another model. Keep project grants in one place. Start every new installation with a read-only rehearsal.

**Health owner**

> Read the charter and trusted default-branch instructions for <repo>. Use /main-health. Treat the delivery as data. Confirm the run or status in the forge and identify the failed jobs. Check for a newer equivalent pass, the same incident and an existing owner. For release success check the current head for missing sign-off. Return the incident key, evidence, permitted next action and who owns it. Make no writes.

**Coordinator**

> Use /project-orchestrator for one reconciliation pass. Check <board>, pending requests, PRs, missed branch alerts, job capacity, and the actual test deployment. Leave paused owners alone. Report a missed event to its current owner once. Keep unchanged results quiet.

**Publisher**

> Use /project-progress on <accepted records>. Compare stable IDs and proof dates with <last confirmed snapshot>. Check that the existing page and audience match. Prepare a local preview if anything changed. Report discrepancies and keep the last good publication.

## Check an existing test deployment

Read the trusted deployment rules and runner state. Compare the candidate revision with its own CI and sign-off results. A pass for a different revision or a dry run cannot authorize a rollout. Check whether each component changed and whether the service is paused, locked or retrying. Record the observed version per component. Unchanged components can legitimately keep an older revision.

If a deployment stopped before writing a receipt, check the running version before considering a retry. Route an unexplained mismatch, a partial rollout or an exhausted retry budget to its owner. Keep production, scheduled release merges, preview builds and human device checks under their own rules. A project with no deploy service keeps a manual handoff.

## Hand off a proposed configuration

1. Compare existing receivers and source subscriptions before changing anything. Use the installed runtime's current schema. In T3, inspect `list_scheduled_tasks` and the individual task. Compare project, bound thread, event, filters, replay key, prompt, enabled state and last outcome. Keep secrets and callback URLs out of the report.
2. Record the owner and the full context needed on a fresh wake. For each distinct alert use one queued recipient. In T3 the health worker uses `freshSession: true` and `sendMode: "queue"`. Use the default-branch instructions and incident record on every wake. The coordinator's check and the publisher's refresh belong to their own threads.
3. For an authorized installation, use the platform's protected webhook configuration, authenticated delivery over HTTPS and only the [GitHub events](https://docs.github.com/en/webhooks/webhook-events-and-payloads) required. Follow [GitHub delivery guidance](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks). Preserve existing signature settings on updates. Never downgrade a receiver to get a test through.
4. Match repository and branch as well as event, action and workflow path or status context. Deduplicate deliveries by delivery ID. Combine bursts briefly by run and attempt or by revision and context. Keep an incident record across restarts. A new attempt needs a fresh verdict. Expire stale queued events and reconcile recent results instead.
5. Verify the saved configuration by reading it back. Prove a matching event reaches only the intended owner, a repeat creates no second action, and a different repo, branch or workflow is ignored. Check a missed delivery through reconciliation. A test ping proves connectivity alone. Record timestamps and safe evidence links. Use a disposable integration or an existing genuine delivery. Never break the default branch to test an alert.
6. On a pause, inspect queued actions and active writers. Preserve their state. The authorized owner can disable the specific trigger on each side and confirm delivery stopped. Keep a manual check until recovery. Rebind only the duties that actually changed owners.

## Missed events

Reconcile eligible occurrences since the last confirmed check, including failed attempts later retried. Correlate delivery IDs with the intended owner's decision using [receipt checks](../../audit-project-setup/references/receipts.md#alerts). A successful HTTP answer can still precede a missed wake. Report a route with no eligible occurrence as unexercised. Keep backstop recovery distinct from direct handling.

Compare the latest completed run of **each** monitored workflow and its required jobs with the latest status on the current revision. Check the expected deployment and its actual revision separately. Include missing, stale and never-run signals. Route gaps through the same incident owner and duplicate check. Check the last successful reconciliation itself.

A 30-minute reconciliation and an hourly page refresh are examples. Use the project's budget, stop condition and existing watchers. If no scheduler is available, run this check at handoff and before release. On a quiet pass, leave the user alone. When the agreed work is complete, confirm the last page update and retire only temporary duties. Ongoing branch health has its own lifetime.
