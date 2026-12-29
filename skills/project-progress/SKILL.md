---
name: project-progress
description: "Show what a product can do, what changed, and what still needs proof. Use /project-progress for a project status report, a local progress page, or updates to one Claude Artifact across sessions."
disable-model-invocation: true
---

# Project progress

Write for the person using the product. Lead with what changed for them and what they can unblock. Use everyday words. A request for status gets a read-only answer. Build a page when asked for one or when updating a configured project page.

## Read the evidence

1. Follow the project instructions to the [accepted goals](../project-goals/SKILL.md), current plan, [verification record](../project-verification/SKILL.md#record-the-verdict), and last confirmed update. Check that the sources refer to the same project and scope.
2. Read the independent verdicts and their proof. Check the build, environment, date, and limits. Leave missing proof open. If a change invalidated a result, show it as stale. Only the checker can accept or return work. A publisher cannot promote a result.
3. Count distinct jobs accepted, promises verified, and the final walkthrough separately. Derive totals from the owning records. Match every agreed measure to a target, reading, date and sample limits. Keep missing readings visible as unmeasured with a next check and owner. If sources disagree, keep the last good page until reconciled.
4. Compare stable IDs with the previous snapshot. Call out new blockers, decisions, and reopened work even when totals stayed flat. Name the next action and who owns it.

## Challenge the counter

On setup, audit or a change to the export, test the project's actual source-to-page path. Isolate the pure counting step or use disposable copies with all publication and external effects disabled. If isolation is impossible, inspect the logic and mark execution unverified.

1. Recompute distinct IDs, titles and verdicts from the independent ledger. Count only explicit, evidenced success states. A shared job counts once. Merged work and early steps cannot finish a promise or the final walkthrough.
2. Change one open promise to blocked, blank and unfamiliar in turn. Change the walk to pending. Remove proof from a claimed success. No case may add a success. Reject ambiguous records and preserve the last good page.
3. Substitute a duplicate ID for a different one without changing the total. Require a mismatch. Reopen one result while closing another. Require both changes to appear. Restore the original input and match the original counts.

## Build a page

Use the project's generator if it already has one. Otherwise export a snapshot using [the input guide](references/snapshot.md) and [example](assets/example.json). Generate it from the records on each refresh. Keep the snapshot private. Set `skill` to this skill's directory.

```sh
uv run python "$skill/scripts/render.py" current.json progress.html --previous published.json
```

Omit `--previous` for the first page. The renderer uses only the Python standard library. It writes one offline HTML file. If validation fails, fix the source or export before publishing. Check the text, totals, mobile layout, and linked jobs. In T3, use `html_preview` and `html_render` to show the page in the thread.

## Keep one Claude Artifact

- Publish only within the user's authorization. Use a connected Claude Artifacts tool if available. On first creation keep the page private and save the returned ID, URL, visibility, and version in the project's private handoff. If access is missing, deliver the local page and say it is unpublished.
- On refresh, read that same Artifact first. Check identity, version, and visibility. Keep one writer. If another writer changed it, reconcile before updating. Preserve the link and audience. Never create a replacement because a read or update failed.
- Read back the saved page. Confirm the snapshot time, counts, changed items, and visibility. Only then keep this snapshot as the next comparison baseline and record when publication succeeded. Report a failed refresh with the last confirmed publication time.
- For a project with ongoing updates enabled, refresh on acceptance, return, a changed reading, a new blocker, a decision, or a reopened promise. Combine changes that arrive together. Skip unchanged content. Use an authorized hourly refresh to catch missed changes. Check for an existing updater first. A one-time request creates no schedule. Stop at the agreed end condition.

**Reply:** what changed, what needs the user, and the next missing check. Link the confirmed Artifact or the local file. Distinguish the evidence time from the publication time.
