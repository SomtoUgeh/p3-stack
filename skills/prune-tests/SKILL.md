---
name: prune-tests
description: "Find redundant tests and safely reduce a suite while keeping independent protection. Use /prune-tests to audit overlap, consolidate cases or remove proven duplicates."
disable-model-invocation: true
---

# Prune tests

Start with the project's own instructions, protected tests and local skill of the same name if present. Follow local constraints. Use the shared `test-audit` skill when available, including its campaign procedure for a subsystem. The procedure below also works with P3 alone.

For setup, a question or an audit, return candidates only. Remove tests only when the user requested pruning. Optimize for failures caught and maintenance cost. Never set a deletion quota.

## Account for each behavior

1. Choose one owner or journey. Inventory its test files, discovered cases, shared fixtures, contracts, CI selection and baseline results. Group by observable promise, layer and failure. Trace other clients, writers, jobs and consumers before judging overlap.
2. For each candidate, identify the production entry, inputs, asserted outcome, plausible defect, surviving test ID and any distinct risk. Look for mock echoes, copied implementation logic, snapshots of incidental details and duplicate setup. A similar title or line coverage percentage proves little.
3. Keep independent checks for different callers, platforms, permissions, refusal paths, serialization, persistence, lifecycle and event order. Preserve historical counterexamples, Tear pins, model checks, generated contracts and required gates. Rewrite a weak check at the owning boundary if no stronger one covers the promise.
4. Classify each candidate as **keep**, **rewrite**, **combine**, **remove** or **unresolved**. Give a reason and evidence. For a wide sweep, account for every file and mark untouched areas explicitly. Separate product defects from test cleanup.

## Prove the cut

- Use [verify-tests](../verify-tests/SKILL.md) on the candidate and proposed survivor independently in a disposable copy. For each risk being transferred, both must catch the same fault for the intended reason. Reproduce the smallest input and any important order. A candidate that catches a second failure still has a job.
- For example, two checks of one retry result may combine. A check that reopens storage after restart guards a different failure. Keep it even if both see the same count in memory.
- For an authorized edit, add or strengthen the survivor first. Carry over boundary cases and fixtures. Remove only the proven overlap. Review references before touching a shared helper or a production seam. Preserve required paths, test discovery, selectors and recorder rules.
- With the candidate absent, show the survivor still catches the break, restore intact code and run the affected owner, sibling and required checks. Compare discovered cases and CI selection against the inventory. Restore any lost protection. Keep blocked decisions open.

Return the before and after inventory, the failure each retained case protects, evidence for removals and any unresolved risk. Never count fewer tests alone as a gain.
