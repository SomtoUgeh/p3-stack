---
name: project-goals
description: "Define how to measure success for the whole project and each subsystem, with today's number, a target, and what must not get worse, then re-measure on later runs. Use for /project-goals."
disable-model-invocation: true
---

# Project goals

Keep the goals in `docs/GOALS.md`, or in the file the project already uses for them. A goal says what success is and how anyone can read it.

## Write them

Start with the whole project. Describe who uses it and the journey they can complete when it works. Give each goal a stable ID. For each subsystem whose failure would stop the journey, say which project goal it serves.

```markdown
## <ID> <project or subsystem>: <the outcome, in the user's terms>

- Status: proposed <date>
- Measure: <one number or one pass/fail check>
- Read it: <the command, query, or page that shows it>
- Now: <value, date> or not measured
- Target: <value> or not set
- Must not get worse: <what a bad fix would sacrifice>
- Serves: <project goal, for a subsystem>
- Source: <file and line, or the operator's words and date>
```

- Measure the outcome, not the work. Merged PRs and test counts are work.
- Drop a measure when no value of it would change a decision.
- Search every document for the newest reading before you write `Now`. An older one often stays behind in a roadmap or plan.
- Run the reading before you write `Now`, against real data when you have read access. If all you have is a sample, name it in `Now`. If you couldn't run it, write `not measured` and what is missing. Never estimate it.
- Write a target only from a source. If you suggest one, mark it `(proposed)`.

Status follows **Get them accepted** in the [`design-principles`](../design-principles/SKILL.md) skill. A yes to the goal is not a yes to a measure or target you chose, so ask for those too.

If the agent instruction file doesn't point at the goals file, add one line that does and says only accepted entries bind.

For project setup, link agreed outcomes to checks in [project verification](../project-verification/SKILL.md). Accepting a target leaves its result open until someone verifies it.

## Measure again

When the file exists, rerun every `Read it`, update `Now`, and compare. Vet a performance number with the **benchmark-checklist** skill. Report a reading that no longer works as broken, not as unchanged. Never move a target to fit the number.

When a reading or target changes, flag affected proof for review. If the project has a [progress page](../project-progress/SKILL.md), include the new reading, its date, and any limits on the sample.

**Reply:** each goal with its number now, its target, and which way it moved, then what is not measured and what would fix that, then the entries that wait for a yes.
