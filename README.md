# p3-stack

p3-stack is [pstack](https://github.com/cursor/plugins/tree/main/pstack) rebuilt for T3 Code. Same engineering discipline, native T3 orchestration.

pstack is poteto's answer to AI slop code. It turns an agent into an engineering team: one mode skill that routes to playbooks, principles that ground every decision, and verification strict enough that you can parallelize with confidence. p3-stack keeps that system and rewires the mechanics to T3 Code's primitives:

- **Delegation.** `delegate_task` child agents replace Cursor's Task tool, with per-role providers and models resolved from `orchestrator_capabilities`. Cross-model panels are native.
- **Worktrees.** `t3_thread_launch` binds a worker to its own worktree and branch. One writer per worktree, enforced by the app instead of by advice.
- **Watching.** `watch_pull_request` wakes the thread when checks finish, someone comments, or the branch conflicts. No polling loops. Outside T3 Code, `/babysit-pr`'s `scripts/pr-wait` watches GitHub PRs and GitLab MRs with the same event protocol.
- **Scheduling.** `schedule_task` runs audits and overnight cadences even when no turn is active. No `/loop`.
- **Memory.** `t3_thread_read` and `t3_thread_search` replace mining Cursor transcript files.
- **Proof.** `preview_*` browser tools and `device_*` simulators replace external control skills. Screenshots and recordings land in the thread.

## Install

Use a checkout or unpacked copy of this fork. Run the installer from its root.

```bash
./install.sh
```

`install.sh` links every `skills/*` directory into `~/.agents/skills/`, where T3 Code reads skills. Use `./install.sh --project /path/to/repo` to install into a project's `.agents/skills/` instead.

## Get started

1. Run [`/project-setup`](skills/project-setup/SKILL.md) in a new or existing project. It checks model choices, connects goals to proof, prepares owners and recovery, and builds a progress preview and handover. No arguments required. For model configuration alone, use [`/setup-p3`](skills/setup-p3/SKILL.md).
2. Use `/p3-mode` whenever you want rigorous work. It reads the request, picks a playbook, and runs the other skills as the steps need them.
3. Stuck or unsure which skill fits? Ask `/p3-help`.

## Run one part of setup

`/project-setup` routes to these skills as needed. Run one directly to revisit that part of a project.

| Command | What it checks or sets up |
|---|---|
| [`/setup-verification`](skills/setup-verification/SKILL.md) | CodeGraph, properties, Tear event order, TLA+, TLA-ts, mutation tests and CI |
| [`/verify-tests`](skills/verify-tests/SKILL.md) | Whether a specific assertion catches the intended regression |
| [`/prune-tests`](skills/prune-tests/SKILL.md) | Which tests overlap and what protection survives removal. Setup only audits. |
| [`/setup-mobile-verification`](skills/setup-mobile-verification/SKILL.md) | Reproducible iOS and Android checks with separate device evidence |
| [`/setup-orchestration`](skills/setup-orchestration/SKILL.md) | Coordinating, writing, validating and handing over work across sessions |
| [`/setup-main-health`](skills/setup-main-health/SKILL.md) | Branch alerts, missed events, recovery and repair permissions |
| [`/audit-project-setup`](skills/audit-project-setup/SKILL.md) | Read-only checks of handover, false completion, verification coverage, device proof and [event and alert receipts](skills/audit-project-setup/references/receipts.md) |

## Hand a project to another model

Give the model the checkout and run `/project-setup`. You can [name the first journey](skills/p3-help/references/recipes.md#start-a-project) or let it use the project's records. A repeat run preserves the existing decisions, IDs and owners.

1. [Design principles](skills/design-principles/SKILL.md) and [project goals](skills/project-goals/SKILL.md) record the decisions, outcomes, and targets the user accepted. Use [empirical research](skills/empirical-research/SKILL.md) for unsettled choices.
2. [Project verification](skills/project-verification/SKILL.md) maps the journey to checks. Use CodeGraph on a current index or search the checkout directly. Choose the [checks](skills/project-verification/references/checks.md) that fit the failure, including property tests, Tear replays, TLA+, mobile checks, and existing release reviews.
3. [Project progress](skills/project-progress/SKILL.md) turns checked results into a local page or an update to one authorized Claude Artifact. It tracks accepted work, verified promises, and the final walkthrough separately.
4. [Project orchestrator](skills/project-orchestrator/SKILL.md) gives several owners a shared board, review boundaries and a handover. [Main health](skills/main-health/SKILL.md) gives default-branch failures one owner who can check for missed alerts without opening duplicate repairs.

Try the offline example with Python 3.9 or later. It uses only the standard library and makes no network requests.

```sh
skill=skills/project-progress
uv run python "$skill/scripts/render.py" "$skill/assets/example.json" progress.html
```

## Run a project across sessions

Try `/project-orchestrator Prepare this project for another model. Map one goal to its owner and checker. Draft the board, rehearse a failed build with /main-health and show what needs me. Leave live settings alone.`

The [starter records](skills/project-orchestrator/references/records.md) and [event guide](skills/main-health/references/events.md) work without an active scheduler. Try the GitHub example offline.

```sh
skill=skills/main-health
uv run python "$skill/scripts/plan.py" "$skill/assets/profile.json" --events "$skill/assets/events.json"
```

Installation grants no authority to open PRs, merge, publish, schedule work or deploy. Confirm each live integration separately against the project's own settings.

## The mode

`p3-mode` routes every task. Its playbooks: investigation, bug fix, perf issue, hillclimb, runtime forensics, trace forensics, feature, refactoring, prototype, visual parity, authoring a skill, eval, babysit, shipping, autonomous run, autopilot-full, autopilot-stack, session pickup, pause safely, multi-phase plan, worktree cleanup, opening a PR.

## Skills

The [seven setup commands](#run-one-part-of-setup) are included alongside the following skills.

architect, arena, automate-me, babysit-pr, benchmark-checklist, blast-radius, bro, catch-up, correct, create-formal-verification-skill, create-verification-skill, design-principles, empirical-research, figure-it-out, how, in-your-own-words, interrogate, ketchup, ketchup-video, main-health, maintain-formal-verification-skill, maintain-verification-skill, make-bot-ui, no-comments, no-prose, p3-help, project-goals, project-orchestrator, project-progress, project-setup, project-verification, recall, reflect, reframe, setup-p3, sharpen, show-me-your-work, statechart, swarm, tdd, teach, technical-writing, typescript-best-practices, unslop, why.

GitHub (`gh`) and GitLab (`glab`, including self-hosted hosts via `GITLAB_HOST` and nested subgroups) are first-class in `catch-up`, `babysit-pr`, and the Babysit and Autopilot-full playbooks. `catch-up`'s `scripts/triage-branch` and `babysit-pr`'s `scripts/pr-wait` are Python 3 stdlib-only, read-only or event-streaming, and run directly from the skill folder when on disk or through `dir=$(skill-fetch <skill>)`.

`statechart` vendors pstack's TLA+ and Lean 4 statechart scripts (without their test corpus). It needs Node 22.18+. For TLA+, the first run uses `mise` to install TLC and Java, or `TLA2TOOLS` and `JAVA` set to an existing `tla2tools.jar` and Java 11+. For Lean 4, it needs Lean `v4.34.1` from `LEAN_SYSROOT`, `PATH`, or `mise`.

## Principles

The twenty-four principle skills are indexed inside `p3-mode` and referenced by the other skills by name.

## Credit

p3-stack adapts [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://x.com/poteto). The skills, principles, and language are hers; the T3 Code rewiring is this repo's. MIT, see [LICENSE](LICENSE).

## Upstreams

- pstack: synced through `cursor/plugins` commit `aa9d1df` (2026-12-04). Port newer `pstack/` changes from there.
- `design-principles`, `project-goals`, and `empirical-research` are written here, not ported. The idea is from [a post by poteto](https://x.com/poteto/status/2137630422595231887). If pstack publishes its own, compare them before you port.
- `project-setup`, its seven setup commands, `project-verification`, `project-progress`, `project-orchestrator` and `main-health` are written here. Their examples use fictional data.
- p3-stack: this repo forks `uzairansaruzi/p3-stack`, kept as the `upstream` remote. Merge its new commits into `main` by PR.
