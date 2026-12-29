# Check receipts offline

Use the installed `audit-project-setup` directory as `skill`. Compare independent, private extracts with [inventory.py](../scripts/inventory.py). Use UTF-8, tabs between fields, one row per line and no header. Use safe IDs only. The output includes mismatched IDs. Keep payloads, endpoints and personal data out. If a field cannot be established from the original evidence, report the gap. Never fill it from the expected row.

## Events

Derive every required app and event pair from the source catalog. Use the approved build for each app, the required origin and one isolated walkthrough. A shared event needs one row per required app. Identify the actual server from deployment evidence. A local server can use the same stage name. Match the walk by a unique run ID or a verified, isolated time window.

| File | Columns in order |
|---|---|
| Expected | app, event, build, source, run |
| Observed | the same five fields from the arrival records, then the raw count for that exact group |

```sh
uv run --no-project python "$skill/scripts/inventory.py" --events catalog.tsv arrivals.tsv
```

For example, the expected row `phone → saved → b7 → hosted → walk2` needs a positive count for all five fields together. Use tabs in place of arrows. Zero or absent stays missing. A positive count on another build is unexpected.

By default, repeats appear in `repeated` and can still return 0. When the contract requires exactly one arrival per group, add `--one-arrival` to `--events`. A repeat then returns 1. Inspect raw counts and check the stored effect separately. Even one arrival cannot establish event order or rule out a duplicate write.

## Alerts

Take one route and a bounded time window. Derive qualifying occurrences from the trusted workflow or status history, including failed attempts later retried. Use a signal ID scoped to repository, branch and workflow or context. Identify each occurrence by run and attempt or revision and status occurrence. Keep distinct attempts separate.

| File | Columns in order |
|---|---|
| Expected | signal, occurrence, intended owner |
| Observed | signal, occurrence, actual recipient, stage |

```sh
uv run --no-project python "$skill/scripts/inventory.py" --alerts eligible.tsv receipts.tsv
```

Include one `delivered` row per accepted transport delivery. Add `handled` only for a correlated owner decision in the incident record. Count each distinct decision once, even if logged twice. A queued wake or HTTP 202 alone cannot supply it. Use `reconciled` for an incident recovered through the backstop. Never count a later observation of the same decision as another action.

- Multiple deliveries can lead to one decision. A missing stage, wrong recipient or duplicate action leaves the route open. A reconciled incident remains visible as a gap in direct handling.
- With no qualifying occurrence, two empty files return exit 1 and zero expected. Report **unexercised** for that window. Check an unexpected receipt separately.
- Confirm ignored inputs took no action. Check recovery of the original failed jobs and matrix legs separately. Keep [simulated selection](../../main-health/references/events.md#rehearse-offline), direct handling and recovery evidence distinct.

Both modes return 0 for a match, 1 for a gap and 2 for invalid input. Keep the two extracts and their provenance separate. Neither command contacts a service or changes a record.
