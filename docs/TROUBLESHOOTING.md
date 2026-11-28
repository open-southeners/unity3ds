# Troubleshooting

This guide covers the 0.7.0 SDK on its tested macOS/Unity configuration. Start
with the [setup requirements and example](../README.md#requirements), then inspect
the Unity Console and the failed job's files before changing your project.

## Find the relevant evidence

**Tools > 3DS > Build Profiles** shows the current job, error, source ID, ROM
path and a bounded log tail. Under the consumer project:

| File or directory | What it tells you |
| --- | --- |
| `Library/Unity3DS/jobs/<run>/validation.json` | SDK and adapter validation checks |
| `Library/Unity3DS/jobs/<run>/job.log` | Export/compiler/session commands and errors |
| `Library/Unity3DS/jobs/<run>/status.json` | Job state, exit code and output paths |
| `Library/Unity3DS/jobs/<run>/session-events.jsonl` | Emulator lifecycle actions, when an emulator was launched |
| `Library/Unity3DS/jobs/<run>/emulator/` | That run's isolated configuration, emulated SD card and emulator logs |
| `Builds/3DS/<run>/binary-manifest.json` | Source ID and hashes of retained native artifacts |

The Build Profiles window uses Editor session state; old jobs may not be shown
after an Editor restart. Their files remain available. Preserve the matching
ELF/map if reporting a native crash.

## Installation and profile problems

| Symptom | Check or action |
| --- | --- |
| **Tools > 3DS** is missing | Confirm Package Manager resolved **3DS Homebrew SDK**; inspect script errors in the Console and let compilation finish. Install the package's subdirectory/Git URL, not a repository ZIP. |
| Git URL cannot resolve | Check that Git is available to Unity and copy the full URL, including `?path=/Packages/com.opensoutheners.unity-3ds#v0.7.0`. |
| Sample setup menu is missing | Import **Native Prefab Sample** from the package's Samples section and wait for compilation. Installing the SDK alone does not import sample scripts. |
| “Assign a project-owned game settings asset” | A blank SDK profile has no adapter settings. Use the sample's setup menu or assign your own settings type with a matching adapter. |
| “Expected one 3DS adapter” | Exactly one adapter must match the settings asset's concrete type. Check optional assembly references/defines and duplicate adapter implementations. |
| Build buttons are disabled | Stop Unity Play Mode and check whether another SDK job is busy. |
| Python is missing or the wrong interpreter starts | Set the full Python 3.12+ executable path in **Tools > 3DS > Build Profiles**. Unity launched from Finder may have a different PATH from your terminal. |

## Export and native-build problems

| Symptom | Check or action |
| --- | --- |
| Validation passes but Container fails | Common validation locates executables; it does not prove the service/image is ready. Run `container system status`, start the service and pull the pinned image as described in the README. |
| Container service is unavailable | Run `container system start` and retry. Follow [Apple's platform requirements](https://github.com/apple/container#requirements); this runner uses ARM64 containers on an Apple silicon Mac. |
| “Another 3DS build owns this project/backend” | Wait for the existing job. The lock belongs to its process/file descriptor; deleting a lock file is not a safe cancellation method. |
| “Game adapter changed” | Start a fresh build after editing the adapter. A queued request pins its Python entry file and rejects changed source. |
| Unsupported mesh/material/script | Follow the [sample's content limits](../Packages/com.opensoutheners.unity-3ds/Samples~/Native%20Prefab/README.md#supported-content). These are sample limits, not general 3DS hardware limits. |
| Prefab changes do not appear | Save the prefab/material/settings, build again and compare the new source ID. The example exports its referenced prefab, not the active Unity scene or unsaved scene instances. |
| Missing ROM, ELF/map or invalid artifact hashes | Read `job.log` and `status.json`. Fix the adapter/native build; do not use an incomplete or `.pending` bundle as a successful build. |
| Cancel does not stop the compiler immediately | **Cancel run after build** allows compilation to finish and prevents a later emulator launch. It is not an immediate compiler-process kill. |

## Emulator and display problems

| Symptom | Check or action |
| --- | --- |
| Azahar is already running | Close that instance before Build And Run. The SDK refuses to reuse or terminate an emulator it did not start. |
| Azahar is not found | Install `/Applications/Azahar.app` or set `AZAHAR_APP` before launching Unity. |
| Session helper cannot compile | Check that `swiftc` is available from Xcode command-line tools. |
| “3DS Play” does not enter Unity Play Mode | Expected: it builds native code and opens Azahar. Unity's ordinary Play button runs the host project. |
| Keys/touch do not work in Unity's preview | Focus Azahar's native window and configure its input there. The preview does not forward input; each SDK run has a fresh emulator configuration. |
| Preview image is absent | Diagnostic capture is off by default. Enable it before a new run and grant macOS Screen Recording access if requested. Native-window testing does not need that capture permission. |
| Example has no sound | Expected: the example is silent. It does not establish native audio support. |
| Vulkan shows missing console text or incomplete output | This is a known unresolved issue. Software-renderer diagnostics showed the same example correctly, but 0.7.0 has no SDK renderer selector. Global Azahar preferences are not copied into SDK sessions. Record the renderer, OS and exact binary/source ID when reporting it. |
| No boot confirmation | Inspect the owned emulator's log and the adapter's SD telemetry check. Loading a ROM, producing a screenshot and proving correct rendering are different checks. |

## Report a bug

Open a [GitHub issue](https://github.com/open-southeners/unity3ds/issues) with:

- SDK version/commit, Unity version, macOS version and Mac architecture.
- Whether the imported example or your custom adapter reproduces the problem.
- Exact steps, relevant Console/job output and `binary-manifest.json` source ID.
- Renderer and an emulator-window screenshot for visual faults; exact ELF/map
  availability for crashes.

Remove credentials, personal paths, user data and proprietary game content from
shared evidence. A minimal generic example is the most useful reproduction.
