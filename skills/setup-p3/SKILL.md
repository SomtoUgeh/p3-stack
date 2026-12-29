---
name: setup-p3
description: Configure which models p3-stack uses per role and at what reasoning budget. Detects your available models and writes p3-models.md, which overrides the skill defaults. Use for /setup-p3, "configure p3 models", "p3 budget", or changing p3-stack's model choices.
disable-model-invocation: true
---

# Setup p3

Write `p3-models.md`, a file that sets p3-stack's model per role. Default location is the current project root. Offer `~/.agents/p3-models.md` as the global option, and ask which one. A project file wins over the global one.

## Steps

### 1. Detect available models

Call `orchestrator_capabilities`. It lists the providers and models you can pass to `delegate_task` in this session, custom models included, with each one's provider instance ID and any reasoning options. That is the only source. If it returns nothing, stop and tell the user. Never write a provider or model it did not return. `inherit-parent` is always valid even though it is not a detected model.

### 2. Load current state

The roles are the labels shown in step 5. If `p3-models.md` already exists at the chosen location, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from the defaults in step 3(b). A line whose role is not in step 5, such as `hardest tasks`, `architect runners`, `reflect tooling`, or `why investigators`, is from a retired role. Drop it.

A file without the `# defaults: 3` line comes from an older setup. That setup wrote a line for every role, so some of its values are old defaults, not choices. Before step 3, replace these values:

- An `arena cross-judge pool` list with the old default's shape, one entry per model family up to three with two of them from one provider, takes the step 3(b) list. Two entries from one provider are one vendor, so the second could judge only where the first also could.
- A `# budget: unlimited` line becomes `large`, because no role runs above `xhigh`.
- An effort above `xhigh` in any entry becomes `xhigh`.
- If the file has no `# defaults: 2` line either, a code role (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`) whose value equals the file's `swarm workers` value takes its step 3(b) default. A panel role (`arena runners`, `arena cross-judge pool`, `interrogate reviewers`) whose list has that setup's default shape, one entry per provider, up to two, takes its step 3(b) list. That is exactly two entries from two providers, or exactly one entry that names a model when `orchestrator_capabilities` detects only that entry's provider.

Every other value is the user's choice and stays, including every `inherit-parent` or `auto` value. Add the `fast` token to every real entry whose model has a fast option, since every such entry now runs with it. Tell the user which values you replaced or changed.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Ask plainly in the thread. Offer these three options with these exact labels, and name the current budget when the file records one. With no file, say that `large` matches the skill defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Build the working table. On a fresh run, give the code roles (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`) and `judgment and prose` the most capable model detected, at `xhigh`. Give `swarm workers` the fastest strong model detected, at `high`. Fill `arena runners` and `interrogate reviewers` with one entry per model family detected, up to three, spread across providers first, each at `high`. Fill `arena cross-judge pool` with one entry per vendor detected, up to three, each at `high`, because Arena tries only a vendor other than the parent's, and a second entry from one vendor could judge only where the first could. Give every entry whose model has a fast option that option. Families and vendors are the ones Phase A and Phase C of the **arena** skill define. On a re-run, keep any role the user changed.

Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Most defaults are at `xhigh`, and each budget label names where those land. When the catalog exposes reasoning options for a model, set each real entry's effort option (under whatever name the catalog gives it for that model), panel entries included, to the role's target. If the model does not expose the target, use the highest option at or below it, else mark the role as needing a choice. The budget moves effort only, so an entry keeps its fast option under every budget. A model with no fast option never gets one. `inherit-parent` does not change. When the catalog exposes no reasoning options, map roles only and drop effort tokens; the budget label is still recorded.

**(c) Show the roles and confirm.** Show every role with its model, marking any entry not in the detected set as needing a choice. Also list each line step 2 dropped. Ask whether to accept as-is or change specific roles, offering the detected models at `xhigh` or below plus `inherit-parent` (the role runs on the parent thread's model, so omit the model in `delegate_task`) as the options. For panel roles (arena runners, interrogate reviewers) the value is a list, and one `delegate_task` runs per entry, `inherit-parent` entries included, so the list length sets the count. `arena cross-judge pool` is also a list, but Arena runs one judge. It tries only values from a vendor other than the parent's, in list order, so order it by preference. A vendor is a provider, so every model from one provider is one vendor. An `inherit-parent` value never judges. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

### 4. Validate

Every real entry written must be in the `orchestrator_capabilities` result, under the provider instance it came from, at `xhigh` or below. `inherit-parent` always passes. If a chosen entry is not available, stop and ask again.

### 5. Write the file

Write `p3-models.md` with the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels p3-mode uses. Write each entry as `<providerInstanceId>/<model>`, followed in parentheses by its effort option when step 3(b) set one, then `fast` when the entry uses its fast option. So an entry ends with `(high, fast)`, `(high)`, `(fast)`, or nothing. Overwrite the whole file so re-runs stay idempotent. Shape:

```
# p3 model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` as a value: the role runs on the parent thread's model (omit the delegate_task model). Entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: <providerInstanceId>/<model> (<effort>, fast)
bug-fix: <providerInstanceId>/<model> (<effort>, fast)
perf-issue: <providerInstanceId>/<model> (<effort>, fast)
hillclimb: <providerInstanceId>/<model> (<effort>, fast)
judgment and prose: <providerInstanceId>/<model> (<effort>, fast)
arena runners: <entry>, <entry>, <entry>
arena cross-judge pool: <entry>, <entry>, <entry>
swarm workers: <providerInstanceId>/<model> (<effort>, fast)
interrogate reviewers: <entry>, <entry>, <entry>
```

### 6. Confirm

Tell the user the file was written, where, and that it applies to new sessions. Re-running this skill updates it.

For a project setup, check whether CodeGraph covers this checkout. Report the [lookup method](../project-verification/SKILL.md#trace-the-change) and any stale index. Leave indexing to the user unless requested. Point to [project verification](../project-verification/SKILL.md) for a handoff and [project progress](../project-progress/SKILL.md) for a product page.

For ongoing work across sessions, use [project orchestrator](../project-orchestrator/SKILL.md) to prepare the charter and ownership records. Inventory existing monitors with [main health](../main-health/SKILL.md) and rehearse the event plan offline. Model selection alone leaves these settings unchanged.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, invoke `/create-verification-skill`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /create-formal-verification-skill." On yes, invoke `/create-formal-verification-skill`. On no, move on without pushing.
