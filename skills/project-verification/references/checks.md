# Choose a check by the failure

Start with the cheapest check that can fail for the right reason. Record what it leaves out.

## Properties and regressions

State the rule in the user's terms. Generate valid states, boundary values, and sequences of operations. Compute the expected result independently of the function under test. For a bug, show the same property failing before the fix and passing after it. Save the seed, shrunk input, and replay command. Keep the minimal example alongside generated cases.

## Event order with Tear

Use the project's installed Tear version and existing runner. Check `tear test --help` and `tear skill` for the installed syntax. Choose actions around real scheduling points. For example, save a note, lose its reply, retry, and deliver the first reply late. Check both the visible note and the stored count.

With [`@anomaly/tear`](https://github.com/anomalyco/tear), adapt these commands to the suite. Record the run budget and scheduling options. On the faulty code, confirm the predicted failure. Use the reported replay token. Shrink only an unshrunk token and confirm the minimal replay fails for the same reason.

```sh
tear test "$suite" --schedule random --runs "$runs"
tear test "$suite" --test "$case" --replay "$token"
tear test "$suite" --test "$case" --shrink "$token"
tear test "$suite" --test "$case" --replay "$minimal"
```

For a fixed regression, first replay the same minimal token on the intact code. Verify it exercises the same actions and now passes. With version 0.4.0, give the passing pin a stable ID. A `bug` pin expects a failing replay. Keep that kind for deliberately broken variants.

```sh
tear test "$suite" --test "$case" --replay "$minimal"
tear pin "$suite" --test "$case" --replay "$minimal" --kind property --id "$pin_id"
tear export --pins
```

Generate tests only when updating pins. In CI, check the existing exports with `tear export --pins --check` **and run the generated tests** with the configured runner. For Vitest exports using `@anomaly/tear/dst`, load `tearVitestPlugin` from `@anomaly/tear/vitest` in the Vitest configuration used for those files. A missing worker is a harness failure. Verify the generated test itself catches the defect in a disposable copy.

Run fresh schedules separately. A sample covers the orders tried. A stopped or inconclusive run earns no pass. Without Tear, force the same order with the project's scheduler or controlled callbacks.

## TLA+ and deliberate breaks

Write the invariant and any progress requirement. Map every action to a real operation. Split actions at actual interleavings. Bound actors, retries, and stored values explicitly. Check that the interesting actions are reachable. Record the model, configuration, assumptions, explored states, and whether the search finished.

Replay a failing trace against the implementation. For a fix, hold the property and bounds constant across the failing and passing runs. In a disposable copy, break the modeled rule and separately change the corresponding behavior in real code. The intended invariant and regression test must each catch their break. A crash, a missed edit, or an unfinished search proves neither. Remove the deliberate changes. Keep counterexamples and scope limits.

## Test pruning

Follow the project's protected-test rules. For each candidate, state what user-visible change would make the test fail. Replace assertions on private implementation details or mock return values with an observable result.

Name the failure and surviving test before removing a duplicate. In a disposable copy restore the bug or change the behavior. Both tests must fail for the same reason. If one covers another client, order, refusal, or persistence boundary, keep it. Preserve pins, minimal counterexamples, model checks, and contract coverage. Rerun the affected suite after pruning.

## Clients and services

Follow the real action through the request, write, queued work, and next read. Check the visible result and durable effect. Try a refusal and a retry where relevant. A declared event or sender only proves wiring. [Match arrivals](../../audit-project-setup/references/receipts.md#events) by app, event, build, actual source and isolated run. Prove a wrong build or local sender with the same stage label cannot fill a hosted gap. Check that the query output feeds the checker without silently dropping these fields.

For mobile, give iOS and Android separate results. Record the app build, OS, device profile, and whether each run used a simulator, emulator, or physical phone. Test a fresh launch, interruption, offline restart, reconnect, and navigation back where relevant. Preserve existing signed-in sessions.

In T3, use `device_list`, `device_open`, then the returned bound `agent-device` command. Open the app before inspecting or driving it. Use `device_screenshot` to inspect captures. Outside T3 use the project's approved device runner. Record unavailable targets. Leave hardware-specific checks open until run on the required hardware.

For a timing goal, use the required release build, device class, data volume, and agreed sampling method. Name the start and end events. A development preview cannot satisfy a release budget.

## Independent checks

Read each required CI and release verdict for the exact revision and scope. Where the project uses DeepSec, record its result separately, including any required post-merge check and human review. Keep missing, superseded, or failed sign-off visible. Follow the existing release policy. A progress page cannot authorize a release.
