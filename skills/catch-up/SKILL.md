---
name: catch-up
description: Triage an old branch or PR/MR as DROP, MODERNIZE, or REWORK, then settle or continue it.
---

# Catch up

Get the user back into flow on an old branch, PR, or MR with minimal cognitive load, or clear it out when the work is no longer needed. For a read-only recap of what changed in this thread since the user's last message and what waits on them, use `/ketchup` instead. Catch-up triages branch and PR/MR state and acts on it.

A catch-up request authorizes acting on this thread's own branch and PR/MR: merging, closing, or deleting a merged branch, cleaning up task-started resources, and settling on Drop. Never merge or close a teammate's PR/MR.

Works on GitHub (`gh`) and GitLab (`glab`, honoring `GITLAB_HOST` for self-hosted hosts and nested subgroups). In T3 Code also use `list_thread_pull_requests` for the thread's stack, `t3_thread_organize` to settle, and `watch_pull_request` / `unwatch_pull_request` for watching.

## 1. Triage first

Run the read-only triage script before touching git or the forge. Directly from this skill's folder (`scripts/triage-branch`) when it is on disk; through Executor run `dir=$(skill-fetch catch-up) && "$dir/scripts/triage-branch"`.

It reports forge, host, repo, branch, base, ahead/behind counts, dirty and unpushed state, worktrees, open processes, the PR/MR state (draft, conflicts, checks or pipeline, unresolved threads), base overlap files, touched migrations, touched `covered.txt` verification records, and `suggested_disposition`. Pass `--fetch` to refresh the base first, and `--base <ref>`, `--forge`, or `--host` when auto-detection needs help. For a stack, run it per worktree and read `list_thread_pull_requests`.

## 2. Decide: DROP, MODERNIZE, or REWORK

Fetch latest `origin` and verify against the live forge and current default branch:

- Was our PR/MR already merged or closed?
- Does the problem still exist on the default branch (not fixed, removed, or obsoleted by newer architecture)?
- Is a core teammate already further along (merged fix or further-along open PR/MR)?
- Is it still significant enough to deserve the user's attention?

Choose **DROP** only when the evidence is clear. Choose **CONTINUE** when the work is still needed or dropping is a borderline call. Choose **REWORK** when the goal still holds but the implementation no longer fits the current base.

Present a 15-second verdict, **DROP / MODERNIZE / REWORK**, with one line of evidence and the recommended next step. Map the triage disposition: `DROP_MERGED` and `DROP_CLOSED` to DROP; `CLEAN_CONTINUE` to MODERNIZE/continue; `MODERNIZE` and `CONCEPTUAL_DRIFT` to MODERNIZE (or REWORK when the base changed APIs, invariants, or moved or deleted paths this branch depends on); `DIRTY_OR_UNPUSHED` needs a decision on the local edits or commits first.

**Automated or scheduled sweeps (non-interactive):** auto-DROP only PRs/MRs that are already merged with clean matching worktrees (`dirty_tracked == 0`, `dirty_untracked == 0`, `unpushed_commits == 0`). For any unmerged stale branch, output the 15-second `DROP / MODERNIZE / REWORK` recommendation and stop. Never close PRs/MRs or delete worktrees unasked.

## 3A. DROP: close, clean up, settle

1. **Close:** Close this thread's open PR/MR(s) and obsolete issues we opened, with a one-line reason, only when the user asked or the sweep rule allows it. If closing in favor of a teammate's open PR/MR, leave the shared bug or feature issue open for their work to close.
2. **Notify:** Never post unasked PR/MR comments. When the user authorized a handoff comment, check it for secrets and credentials first, write plain direct text with no emoji (`../unslop/SKILL.md`), comment on the teammate's PR/MR that ours was closed in favor of theirs, link ours, and ask them to tell the user directly if theirs won't merge.
3. **Clean up:** Stop task-started processes and resources (dev servers, watchers, tunnels, preview processes, temp databases and branches) strictly by recorded handle (task ID, PID after checking its command line, DB or branch name), never by port, process name, or pattern. Start from `open_processes` in the triage report. Leave shared data, unhandled items, and user-owned dirty worktree files untouched and note them. In T3 Code, call `unwatch_pull_request` if watching.
4. **Settle:** If every close and cleanup succeeded, call `t3_thread_organize` with `settle` as your last tool call when in T3 Code, then post a brief receipt. On any failure, report the blocker and leave the thread unsettled.

## 3B. CONTINUE: modernize and explain

1. **Modernize:** Check base-branch changes since divergence for conceptual conflicts (changed APIs, invariants, or deleted or moved paths), using `overlap_files`, `touched_migrations`, `touched_covered_txt`, and the base diff. A clean rebase does not prove the implementation still fits.
   - If the goal still holds but the implementation no longer fits, stop before pushing and name the smallest credible rewrite in the summary.
   - Otherwise merge or rebase onto the freshly fetched base locally (use a disposable worktree if the active one has uncommitted user edits), verify intent with `git range-diff`, run focused checks for the touched area, and re-record any touched `covered.txt` verification records.
   - **Never push or force-push unreviewed code** when the repo or charter requires independent review or forbids force-push. Merge or rebase locally and stop before push for a delta review. Otherwise push rewritten history with `--force-with-lease` pinned to the pre-rebase head SHA.
   - With no PR/MR yet, rebase a clean local branch onto the latest base and leave dirty edits untouched.
2. **Explain in 15 seconds** (no commit logs or diff play-by-play), leaving the thread unsettled:
   - **What this is:** one sentence on the problem and why it still matters.
   - **Where it's at:** PR/MR link, what's built, rebase or rework status, and live CI and review state.
   - **What's left:** 1 to 3 bullets on actual blockers or remaining work.
   - **Next step:** one concrete action or single decision, recommendation first.
