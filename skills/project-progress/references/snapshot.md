# Export a progress snapshot

Use [the example](../assets/example.json) to try the renderer. Replace the sample with a fresh export from the project's records. The export is disposable. Keep evidence and decisions in the records the project already uses.

| Field | Meaning |
|---|---|
| `project`, `purpose` | Stable product name and one sentence on what users should be able to do |
| `as_of` | Time of the source reading, in ISO 8601 with a time zone |
| `promises` | One row per agreed pass condition. Give each a stable `id`, `goal`, `title`, and `state`. Keep the agreed `target` visible even before the first measurement. |
| `jobs` | Work items with `id`, `title`, `state`, and `promises` listing every promise ID they serve. Use an empty list when no jobs exist. |
| `walk` | The connected journey with `title` and `state`. Early individual checks stay in the verification record. |

Use `planned`, `active`, `merged`, `returned`, `blocked`, or `accepted` for a job. Use `open`, `needs-you`, `blocked`, `stale`, or `verified` for a promise or the walk.

- For a measured target give `now` with sample limits and `measured_at` with a time zone. Older readings without a date display “Date unknown”. A measurement after the verdict needs review. When unmeasured, omit both fields and keep the promise open with an owner and next step. Never enter an invented zero.
- For `accepted` and `verified`, give `proof`, a reference to the independent verdict, and `checked_at`, the time of that verdict with a time zone. Inspect the reference before export. A changed target needs a new verdict or a `stale` result. The renderer checks structure and dates. It cannot verify the claim.
- For every other state, give `owner` and `next`. Use a role and an action the reader understands. Use `needs-you` only when the reader can unblock the check.
- Give each job and promise a unique ID. Keep old IDs on a rename. Pass the last confirmed snapshot as `--previous`. Missing IDs, a different project, or a backwards timestamp stop the update. For an agreed removal, record the scope change and explain it before starting a new baseline.

Only export text safe for the page's audience. Job and promise IDs appear beside their titles. Use stable public labels if internal IDs are private. The page omits `proof` references. Keep credentials, raw logs, customer data, and internal links out of the export. For a recurring update, put the export command, source locations, and last confirmed snapshot path in the private handoff.
