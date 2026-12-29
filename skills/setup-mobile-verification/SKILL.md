---
name: setup-mobile-verification
description: "Set up reproducible app checks for iOS and Android. Use /setup-mobile-verification for builds, simulator and emulator runs, physical-device requirements, interruptions and proof."
disable-model-invocation: true
---

# Set up mobile verification

Read the project instructions, supported apps and platforms, existing device scripts, build profiles, test accounts and required hardware. For an inventory, inspect without booting, installing or driving a device. For a project with no mobile target, record why and stop here.

## Make the run repeatable

1. Follow one [accepted journey](../project-verification/SKILL.md). Give each requested app and platform its own row. Identify build type, source revision, app identifier, backend and version, OS, device class, prerequisites, owner and required proof. Keep simulator, emulator and physical-device results separate.
2. Resolve a host and an available target for each row. Use the project's pinned toolchain and build, install and test commands. Check prerequisites, signing needs, fixture isolation, network reachability from the device and any development server or port mapping. Record the exact working directories and commands. Keep credentials in the approved store.
3. Reuse or [maintain](../maintain-verification-skill/SKILL.md) a project harness. [Create one](../create-verification-skill/SKILL.md) when needed. Make setup and cleanup repeatable with a disposable account, unique fixture and a reserved device. Preserve existing installs, signed-in sessions and other owners' data. Never reset shared devices. If the only available target is in use, mark that row blocked and continue the others.
4. Build and install within scope. Record build, distribution, install and exercised behavior separately. After launch read the app identity, build, runtime, active update and backend. Match those to the intended release. A tester invitation, store receipt, previous build or browser run cannot establish native behavior.

## Exercise the app

In T3, use `device_list` to find the host and device, then `device_open` with both IDs. Use its bound `agent-device` command for every launch, relaunch, link and input. Run `open <app>` before snapshots or input and use `device_screenshot` to inspect captures. Follow the active host's device rules. If a target is unavailable, state the gap. Outside T3 use the project's approved runner.

- Start from a known fixture. Confirm the expected initial screen, perform one real action, check the visible result and verify the durable effect through a fresh read. Capture a refusal or cancellation.
- Where relevant, interrupt pending work, restart offline, reconnect, retry and navigate back. Check for duplicate writes, lost state and stale screens. Control timing at a supported boundary. Record unsupported steps as gaps.
- Reproduce failures with the same build and starting state. Attach redacted evidence and the smallest replay. Clean up only the test's own data and reservations. Confirm the next run can start from the same state.

Return the per-platform results, commands, build and device details, observed UI and stored effects, evidence and next owner. Keep release performance, hardware features and signed builds open until run under their required conditions. Hand each row to [independent verification](../project-verification/SKILL.md#record-the-verdict).
