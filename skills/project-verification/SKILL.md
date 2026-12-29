---
name: project-verification
description: "Turn product goals into a verification plan, check a change or hand remaining proof to another model. Use /project-verification to map a user journey to code, checks and independent verdicts."
disable-model-invocation: true
---

# Project verification

Start with what a person must be able to do. Work back to the smallest checks that could show where it fails.

For a question, report findings. For setup, use the project's existing verification record or create `docs/VERIFICATION.md`. For one change, follow just the affected promises. Keep the project's own checks and release rules.

## Define finished

1. Read the project instructions, accepted decisions and goals, and local `verify-*` skills. If the user wants setup and the records are missing, use [design principles](../design-principles/SKILL.md) and [project goals](../project-goals/SKILL.md) to draft them. Keep proposed targets separate. Use [empirical research](../empirical-research/SKILL.md) for a disputed choice.
2. Describe one connected journey through the finished product. Name the actors, starting state, actions, visible results, and persistent effects. Include recovery when it matters.
3. Give each observable promise a stable ID. Link it to the goal that owns the target. Record what works now. Derive jobs from the gaps. A job can serve several promises and a promise can need several jobs. Assign an owner to every gap, including follow-ups found during review.

## Trace the change

Use CodeGraph first when the checkout has a current index. Check `codegraph status` in that checkout when available. Ask `codegraph_explore` for a symbol or file, then name both ends of a flow. For another indexed worktree, pass its absolute path as `projectPath`. Never substitute the main checkout for a worker's edits.

- Find definitions, callers, other writers of the same state, and tests. Follow both ends of HTTP routes and queue messages. Search migrations, configuration, generated contracts, and TLA+ separately.
- For a missing, stale, or ambiguous result, use `rg` and read the actual source. An empty graph result cannot rule out a dependency. Skip indexing unless requested.
- For a fix, list sibling paths with evidence for each disposition. Mark each fixed, unaffected, intentionally different, or still open. Use [blast radius](../blast-radius/SKILL.md) to test the assumption the change depends on.

## Choose proof

Use the [check recipes](references/checks.md) for the risks present. Reuse working commands and record their exact inputs and expected results. For a request to provision checks, hand this map to [verification setup](../setup-verification/SKILL.md) once. For a specific test, [prove it catches the fault](../verify-tests/SKILL.md) before [pruning overlap](../prune-tests/SKILL.md).

| What could go wrong | What to exercise |
|---|---|
| An edge case changes the result | A property over generated inputs and a saved regression |
| A retry, delayed reply, or restart changes the outcome | Tear schedules and deterministic replays |
| Several actors can break an invariant | A bounded TLA+ model, a deliberate break, and a replay against real code |
| A client shows success but the write failed | A user journey and a read of the resulting state |
| A build, device, or load changes behavior | The required iOS, Android, web, service, or hardware environment |
| A release depends on independent checks | The project's CI and review results, including DeepSec where configured |

Use [create](../create-verification-skill/SKILL.md) or [maintain](../maintain-verification-skill/SKILL.md) for a project-local app skill. For a model, use [create formal verification](../create-formal-verification-skill/SKILL.md) or [maintain formal verification](../maintain-formal-verification-skill/SKILL.md). Add a new tool only when the project needs it and the work allows it.

## Record the verdict

Keep three decisions separate. The builder supplies evidence. An independent checker inspects it and records the verdict. If no independent check ran, say who still needs to check it.

1. **Job accepted.** Check the change on the required revision and environment. A merge alone leaves the job awaiting proof.
2. **Promise verified.** As soon as the necessary pieces work together, run the acceptance check. Verify the actual outcome against the agreed target and guardrails. Job counts cannot decide this.
3. **Walkthrough verified.** Someone who built none of the change runs the whole journey in order on the intended build. Record the steps and results. Individual early checks can unblock work. They cannot complete the final run.

Return a failure to its owner. Keep missing, skipped, inconclusive, and wrong-environment results open. Mark affected evidence stale when covered behavior, the target, or the required environment changes. Keep the old result and its scope. Only a passing rerun updates a coverage record.

## Hand off

Use [the record example](references/handoff.md) for a new project or a fresh model. Point the agent instructions at the record once. Give the next reader the goal, the exact check to run, the last verdict and evidence, and the next gap with its owner. When the project tracks progress, pass changed verdicts to [project progress](../project-progress/SKILL.md).
