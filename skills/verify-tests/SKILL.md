---
name: verify-tests
description: "Prove a named test catches a real regression. Use /verify-tests for pre-fix evidence, controlled breaks, property failures, assertion checks and mutation survivors."
disable-model-invocation: true
---

# Verify tests

Name the behavior, a plausible regression and the exact test and assertion expected to detect it. Prefer the smallest real boundary that sees the effect. Identify what a passing test would still miss. For a question, inspect existing evidence without changing the checkout.

## Run the experiment

1. Read the owning code, test, fixtures, runner and selection rules. Check [siblings](../project-verification/SKILL.md#trace-the-change). Use the project's pre-fix or deliberate-break runner first. Use a disposable copy, isolated storage and safe inputs. Never inject a fault into a live service or someone's checkout.
2. Hold the test, oracle, inputs, seed, schedule, dependencies and environment fixed. Record their identities. For a bug fix, run the new test against the faulty revision and the fixed revision. Verify the test was actually present on both. For a deliberate break, start with a passing control, change one production behavior, inspect the diff and prove the edited code ran. A locator matching zero or multiple sites is drift.
3. Require the expected failing assertion with the predicted actual and expected values. Check the original runner result, selected test IDs, counts, exit status and any unhandled errors. A failed import, crash, serialization error, timeout, skipped case, unrelated failure or incomplete search is **inconclusive**. A completed exercise of the fault that passes is a **miss**.
4. Restore the deliberate change in the disposable copy. Confirm the same test passes on the intact code and the scratch diff is clean of faults. Preserve the failing input, compact trace and replay command. Keep a cleanup failure open. Never edit production or weaken the assertion to manufacture a verdict.

Use the [property, Tear and model recipes](../project-verification/references/checks.md) where applicable. For [mutation reports](https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/), distinguish an assertion that killed the mutant from a timeout, invalid mutant, survivor or missing coverage. Prove equivalence before dismissing a survivor. If another test caught it, the named test still needs proof.

## Compare focused reports

For focused Vitest-style JUnit XML, use [compare.py](scripts/compare.py) as a second check. Each report must contain one suite and case, with test, failure and error counts and no skipped cases or extra outcomes. The broken run must have one `AssertionError`. Set `skill` to this skill's installed directory. Supply the class, case and full expected failure message decided from the behavior. For example, with two fresh reports from a retry test, run

```sh
uv run --no-project python "$skill/scripts/compare.py" broken.xml fixed.xml \
  --class-name note.test.js --case "retry saves once" \
  --message "duplicate note: expected 2 to be 1 // Object.is equality"
```

The helper reads local UTF-8 XML with Python 3.9+ and writes only a verdict to the terminal. Exit 0 means the failure and passing reports match the prediction. Exit 1 means missing or conflicting evidence. Exit 2 means invalid input. For other reporters, check their native structured results directly. A report pair alone cannot establish which code ran.

**Return** one verdict per claim with the test ID, faulty and intact revisions or diffs, command, proof of execution, assertion, replay and limits. Say **caught** only when the full experiment holds. Route a miss to the test owner and an inconclusive run to the owner of the blocker.
