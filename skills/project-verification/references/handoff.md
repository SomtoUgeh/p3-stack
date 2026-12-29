# Hand off a project

Give the next model the checkout, the project instructions, and this brief. Replace the first sentence with the user's goal.

> A field worker can save a note offline and sync it once after reconnecting.
> Read the accepted principles and goals. Describe the finished journey and the gaps before planning jobs.
> Trace the affected paths in this checkout. Use the existing checks. For each gap, give the next owner a reproducible check and a pass condition.
> Keep an independent record of accepted work, verified promises, and the final walkthrough. Show what changed and what still needs me.

## Example verification record

Use the project's own IDs and evidence paths. Keep one record for each fact. Reference existing goals, test commands, and measured results instead of maintaining copies.

| ID | Promise and check | Work | Verdict | Next check and owner |
|---|---|---|---|---|
| P1 | Goal G1. Save offline, close the app, and reopen the same note. | J1 | Verified on build 12 by the device reviewer. Run 41 has the recording and local readback. | Recheck when storage changes. |
| P2 | Goal G1. Drop the reply after sync. Retry and find exactly one note on both sides. | J1, J2 | Open. The service test passed. The installed client has not run. | Mobile reviewer to repeat the lost reply on the release build. |

| ID | Job | Owner | State and evidence |
|---|---|---|---|
| J1 | Save a durable local ID | Client team | Accepted by the device reviewer in run 41 |
| J2 | Reuse that ID on retry | Sync team | Merged. Awaiting the device check. |

**Final walkthrough.** Open. A fresh reviewer creates a note offline, restarts, reconnects, and opens it on another device. Verify the text and the single stored copy in one run.

## Keep proof reusable

For each result, record the check ID, input or fixture, command or steps, expected and actual outcome, revision or build, environment, time, reviewer, and a durable evidence reference. Include any exclusions and the next action. Give partial work a specific missing check. Put private logs and recordings in the project's approved evidence store.

Keep the command beside its test or verification skill. List covered files and the revision checked. On a change, look for new callers and moved paths. Where the project uses coverage hashes, regenerate them with the passing check. Never edit a hash to silence a failure.

After a context reset, read the record and inspect the named evidence. Compare the current checkout and deployed build with the proof. Resume at the first unverified step whose prerequisites hold. Keep the same progress page and record its last confirmed update privately.
