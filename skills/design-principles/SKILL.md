---
name: design-principles
description: "Write and keep the durable principles this project decides by, each with its cost, status, and source, so agents can settle choices the way the operator would. Use for /design-principles."
disable-model-invocation: true
---

# Design principles

Keep the project's principles in `docs/PRINCIPLES.md`, or in the file the project already uses for them. A principle settles a choice between two reasonable options. The `principle-*` skills cover engineering anywhere. Don't copy them in.

## Find them

Read the agent instruction files, design docs, decision records, reverts, review comments, and what the operator said in this thread. Look for choices that went one way for a reason that will apply again.

- Code shows a habit, not a decision. Look for the reason before you write a rule from it.
- One decision about one case is not a general rule. Write the general rule as its own proposed entry.
- Drop a candidate when no sensible project would choose the opposite.
- When a type, lint, or test can enforce the rule, use the **correct** skill instead.

## Write them

Put the principles in priority order. When two conflict, the higher one wins. Ten is a lot.

```markdown
## <the rule, as one sentence>

- Status: proposed <date>
- Choose: <what to pick when it conflicts with something else worth having>
- Cost: <what the project gives up>
- Source: <file and line, commit, PR, or the operator's words and date>
```

## Get them accepted

Every entry starts as `proposed`. It becomes `accepted <date>` only when the operator says yes to that entry, or when its source is a recorded operator decision that already states the general rule. Silence, a go-ahead for other work, and text an agent wrote are not a yes. Neither is a rule with no name on it. When the operator gave only the rule, say in Source that you wrote the rest.

Show the operator the proposed entries, the ones that affect current work first, each with your recommendation. Keep working on whatever doesn't depend on the answer.

## Use them

- An accepted principle binds. When the work has to break one, ask whether this is an exception or the principle changed.
- A proposed principle is a guess. Say so when you lean on one, and never reject work because of it.
- When the cited source doesn't support an entry, tell the operator and treat the entry as proposed.
- Delete a principle the operator drops. Git keeps the history.

If the agent instruction file doesn't point at the principles file, add one line that does and says only accepted entries bind.

**Reply:** what you added, changed, or removed, the entries that wait for a yes with your recommendation for each, and any place where the sources disagree.
