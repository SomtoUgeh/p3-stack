# Prompts worth copying

Swap in the real paths, skills, and done checks. Informal wording works.

## Start a project

> /project-setup

Run it as written, or give it the first journey to check. For example, `/project-setup A field worker can save a note offline and sync it once after reconnecting.`

- `/audit-project-setup What still needs to be connected or exercised? Leave the project unchanged.`
- `/setup-verification Check the retry path, including a late reply. Wire the fastest regression into CI.`
- `/verify-tests Show that our retry test catches a duplicate write.`
- `/prune-tests Audit the retry tests. Identify distinct risks and keep all files unchanged.`
- `/setup-mobile-verification Check the same retry after restarting on iOS and Android.`
- `/project-verification verify <promise>. Follow each caller, check the deployed build, and give me the smallest missing proof.`
- `/project-progress what changed since the last update, and what needs me?`
- `/project-progress update our existing private Claude Artifact at <link> from the checked results. Keep the same link and access.`

## Coordinate a project

- `/setup-orchestration Prepare ownership and rehearse a handover. Reuse existing threads.`
- `/setup-main-health Map our actual default-branch failures and exercise duplicate and missed alerts offline.`

> /project-orchestrator Prepare this project for several owners. Use the existing goals and verification records. Draft the charter, board and handover. Walk one job through merge with a missing device check. Use /main-health to rehearse our alerts offline. Show what still needs setup. Leave live settings alone.

- `/main-health Read our workflow files and current monitors. Which failures can slip through? Show the owner, duplicate rule and recovery check for each.`
- `/main-health The branch is green again. Did that run actually execute every job that failed? Check before closing the incident.`
- `/project-orchestrator Reconcile the handover against open PRs, running owners and deployed revisions. Tell me the next three actions and which need me.`

## Understand

- `/p3-mode read <thread>. restate the underlying issue in your own words, in plain english.`
- `/in-your-own-words <long or messy ask>`
- `/sharpen <the prompt you're about to send>`
- `/reframe <what you're building, in your own words>`
- `/p3-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `use /how to understand <subsystem>. then use /why to find out why it broke recently.`
- `/recall my work on <topic> from last week, then read <issue>.`
- `/teach me why you implemented it this way and not <other way>. what did you trade off?`
- `/p3-mode take over this branch. read the decision log, find what's done, and continue. don't redo finished work.`

## Build

- Bug: `/p3-mode <symptom>. repro first, then fix and verify.`
- Bug in an app: `/p3-mode repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.`
- Bug with a cheap test: `/p3-mode repro <bug> first. if there's a cheap test path, /tdd it. then fix and rerun.`
- Feature: `/p3-mode add <behavior>. <current output> stays byte-identical. verify both.`
- Refactor: `/p3-mode move <code> into one module, zero behavior change. record the current output first and prove it's unchanged after.`
- Perf: `/p3-mode <operation> takes <time> on <fixture>. trace it, fix the measured cause, show me before and after.`

## Design and plan

- `/design-principles draft them from our docs and past decisions. i'll accept or drop each one.`
- `/project-goals for the whole project and <subsystem>. measure where we are today.`
- `/empirical-research should we <idea>?`
- `/p3-mode prototype a few options for <feature>. take screenshots or videos for me to compare.`
- `/p3-mode we need <feature>. /architect it first, and answer open questions with prototypes. let me review before proceeding.`
- `/p3-mode write a tutorial for how i would use <new package> first. then /teach me why it beats the current one.`
- `ask /arena for a second opinion on this thread and our approach.`
- `/p3-mode turn this design into a plan. small verifiable PRs, each with its own verification steps.`
- `/p3-mode plan the migration of <library> to <target>. small verifiable PRs. the result must match the original exactly, bugs included.`

## Review and ship

- `/interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` Read the Dropped list too.
- `/no-prose <dir or repo>` audits agent-facing markdown, encodes enforceable rules in code and lints, and prunes the rest by blinded ablation.
- `/create-formal-verification-skill prove <property> holds in <module>, even when <steps> interleave or retry.` After merges or refactors in that code: `/maintain-formal-verification-skill`.
- `/swarm check every package under <dir> against its check script. one worker per package. one report.`
- `/p3-mode open the pr. small ordered commits, evidence in the description.`
- `/p3-mode babysit this pr. get it green.` For status only: `/p3-mode check on pr <number>. anything outstanding?` Works on GitHub (`gh`) and GitLab (`glab`).
- `/babysit-pr https://github.com/<owner>/<repo>/pull/<n>` or `/babysit-pr https://gitlab.example.com/<group>/<project>/-/merge_requests/<iid>` watches a PR or MR from outside T3 Code with `scripts/pr-wait`. Exit 0 is ready or merged, 1 needs action, 2 bad input.
- `/p3-mode land the stack.`

## Away and back

- `/p3-mode im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't ask me before committing. run until done. if you're truly stuck after a few hours, stop and write up why.`
- `/show-me-your-work catch me up on what you did last night.` Read its Attention section first.
- `/ketchup` catches you up on this chat since your last message and lists every call that waits on you.
- `/catch-up` triages this thread's old branch or PR/MR on GitHub (`gh`) or GitLab (`glab`) and recommends DROP, MODERNIZE, or REWORK in 15 seconds, then settles or continues it. Automated sweeps auto-drop only merged PRs/MRs with clean worktrees.
- `/p3-mode full autopilot on this queue. each item is independent.`
- `/p3-mode autopilot these changes, but don't merge. i'll land them.`
- `/reflect capture what we learned so the next run doesn't repeat it.` Approve only edits that change a future decision.
- `/bro` restates the last reply in plain words.
