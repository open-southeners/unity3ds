# Current support

Version 0.7.0 is the standalone source/package boundary. It contains generic
Editor settings, project-adapter discovery, native orchestration, isolated
Azahar sessions and one unlit static-prefab example. Legacy external backend
routing and compatibility menus are absent. Consumers own their native runtime
and any custom conversion; the SDK does not execute arbitrary Unity gameplay.

Initial verified host/Editor target: macOS with Unity 6000.6.9f1 and the pinned
`docker.io/devkitpro/devkitarm:20260610` image. Host tests can run on Linux CI;
that does not establish Linux native builds or Editor support. Windows and
other Unity versions remain unverified.

The example is silent. Build And Run uses Azahar's native display/input window;
window capture is an optional diagnostic, not an embedded emulator. Genuine
Unity Platform Browser registration is not implemented.

Known rendering issue: Vulkan can show incomplete bottom-console text despite
valid runtime telemetry; software rendering displays the same sample completely.
The cause remains unconfirmed. Original-model compatibility and all hardware
performance remain unverified. New-model speedup calls retain original-model
fallbacks, but that is source evidence only.

Validation on 2026-11-28: 17 host checks passed; the 0.7.0 UPM tarball installed
and imported its sample in a fresh Unity 6000.6.9f1 project. Prefab/settings edits,
Undo/Redo and persistence passed with active scene/target preserved. Clean Debug
and Release ARM builds used the pinned SDK image above. The owned Azahar session
booted with matching SD telemetry and exercised pause/resume/stop. Both ROMs
survived separate 45-second emulator smokes without a reported guest fault;
window screenshots were inspected. Physical hardware was not tested.

Host-only GitHub CI passed on Ubuntu with Python 3.12, including all 17 policy/
packaging checks and UPM archive generation. This does not establish Unity, ARM
or hardware support on Linux. See the repository Actions runs. The optional Unity
Pipeline command assembly is prepared; this clean project did not install that
optional dependency. Package Manager/profile build controls were the tested path.
Raw logs/builds remain local and ignored; reproduce with the isolated harness
rather than committing machine-specific output into this source repository.
