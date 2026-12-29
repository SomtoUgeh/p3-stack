# Starter records

Map these fields to the tracker the project already uses. For a new one, use the short records below. Keep live task IDs and links private. Never store credentials, webhook URLs, raw event bodies or private logs here.

## Charter

```md
# <project> working agreement

The user can <journey>. Success means <measure and target>. See <goal and verification records>.
The checkout is <repo and default branch>. <environment> proves <behavior>.
<coordinator> owns the board. <checker> alone records acceptance.
<health owner> handles default-branch failures. <publisher or none> updates <private page or local file>.
Writers use <review, check and merge rules>. They may <explicit grants>. Stop for <specific decisions>.
Capacity is <writers, reviewers, cost, shared resources and locks>. Recheck after <stale interval>.
<owner> checks <signal> on <event or cadence>. Confirm with <receipt>. Stop on <condition>.
Resume from <private folder or tracker>. Last reconciled <UTC and revision>.
```

Record grants separately for reruns, edits, pushes, merges, publication and deployment. Use “observe only” when a grant is missing. A project's repair exception never travels to another repository.

## Board

Keep stable IDs from the verification record. Separate the delivery state from the independent verdict. This example is fictional.

| Job | Promise | Owner | Depends on | Delivery | Verdict | Evidence | Next action |
|---|---|---|---|---|---|---|---|
| J7 | P2 cancel a booking | Booking team | J6 | merged | open | build 42, refund passed | Checker to retry on a device with no network |

Keep a second short list of decisions only the user can make. Give each a stable ID, the action, its consequence and when it matters. Assign routine checks to their owners. Keep dependency and resource holds separate from user decisions.

## Trail and delivery history

Append a row on a verdict, handoff, changed decision, incident or merge. Key it by job, event and revision or run attempt. Correct mistakes with a new row. Reconstruct the board from original evidence when the two disagree.

```text
UTC | job | owner and work link | revision or run | event | evidence | next owner and action
```

Record what changed for the user, the PR, merged revision and observed environment in the delivery history. Derive progress from independent verdicts. A newer deployment can invalidate proof that applied only to an earlier build.

## Owner brief

Resolve the installed P3 paths before dispatch. Include the project's own review instructions. Replace every bracketed value.

```text
Read <absolute path to p3-mode>/worker.md before anything else.
Follow <project rules and review policy>. For code, read <absolute path to p3-mode>/references/p3-agent.md.
Deliver <job ID and observable outcome> for <promise IDs> from <base> in <owned paths and checkout>.
Preserve <constraints and concurrent changes>. Coordinate <shared resource> with <owner>.
Prove <checks, revision, environment and acceptance criteria>. Leave <human checks> open.
Your authority ends at <boundary>. Stop on <hold, conflict or cost limit>.
Record <work link and evidence location>. Report to <coordinator> on completion, refusal, failure or a gate.
Return the job ID, PR, head, review source, checks, merged revision if any, receipts, missing proof and next owner.
```

## Handover

```md
# Resume <project> as of <UTC>

Read <charter>, <board>, <accepted goals>, <plan>, <trail since last checkpoint> and <independent verdicts>.
Current default branch <revision>. Environment <revision and proof>. Discrepancies <open job IDs>.
Active writers and locks <IDs and last observed effects>. Pending decisions <IDs>.
Active triggers <task IDs, owners, last confirmed results and stop conditions>. Outstanding failures <keys>.
Next eligible job <ID and owner>. From <directory>, run <command>. Expect <result and evidence>.
Stop for <hold or approval>. Resume when <who confirms what>. Pending decisions <source links>.
Next two actions in order <owner, action, evidence>.
```

Link this start point once from the project's agent instructions using a portable path or authorized tracker lookup. Resolve it from the incoming owner's environment. Mark old snapshots as superseded and point back here. Reconcile late messages, current holds and actual revisions with the incoming owner. Keep one coordinator writing. Preserve the old trail.
