# Support status

This page describes **SDK 0.7.0**. It is an experimental Editor/native build
integration with one generic prefab example. The native runtime and game-specific
conversion belong to the consumer project. There is no external game backend
dependency or automatic conversion of an arbitrary Unity game.

## Compatibility and boundaries

| Area | Current state |
| --- | --- |
| Unity Editor | Verified on **6000.6.9f1**; other patches/versions unverified |
| Native build host | Apple silicon macOS through Apple Container; see [upstream requirements](https://github.com/apple/container#requirements) |
| Compiler SDK | Pinned `docker.io/devkitpro/devkitarm:20260610` |
| Target selection | `New3DS` (New 3DS/New 2DS family first); no physical hardware acceptance |
| Original 3DS/2DS | Sample speedup calls have API fallbacks; physical compatibility/performance unverified |
| Formats/configurations | `.3dsx`, Debug and Release; `.cia`/`.3ds` packaging not implemented |
| Windows/Linux Editor or native builds | Unsupported by the current host runner |
| Linux host CI | Python policy/packaging checks pass; not Unity or ARM-build evidence |
| Export example | Readable static prefab triangle meshes and opaque unlit colors; [specific limits](../Packages/com.opensoutheners.unity-3ds/Samples~/Native%20Prefab/README.md#supported-content) |
| Gameplay/runtime | Project-owned native code; arbitrary Unity C#/physics/animation/shaders unsupported |
| Editor build integration | SDK profile Inspector/buttons; ordinary Unity host Build/Play remain unchanged |
| Emulation | External Azahar window with fresh per-run test data; optional capture diagnostic |
| Embedded emulator/Game-tab integration | Not implemented |
| Audio | Example is silent; native audio behavior not validated by it |

The provider can expose SDK settings in Unity's Build Profiles UI. It does not
register a genuine 3DS Player platform. Use the SDK's own build controls; the
ordinary Unity Build button still targets the profile's host platform.

## Verified evidence

Unity/ARM/emulator validation was performed on **2026-11-28**:

- Clean UPM archive installation and public Sample API import in a fresh
  Unity 6000.6.9f1 project.
- Registered company-neutral menus and Open Southeners package metadata.
- Prefab transform/color and rotation edits reaching native builds; settings
  Undo/Redo and save/reimport; repeat setup preserving existing values/references.
- Active scene roots/dirty state and StandaloneOSX target preserved by that test.
- Clean native Debug/Release builds with matching ELF/map and source provenance.
- Native boot telemetry plus owned-session Pause/Resume/Stop and isolated data.
- Separate 45-second Debug/Release emulator smoke runs without a reported guest
  fault, with screenshots inspected.

Hosted [GitHub Actions](https://github.com/open-southeners/unity3ds/actions/workflows/ci.yml)
also passed all **17** host policy/packaging checks on Ubuntu/Python 3.12 and
generated the UPM archive. CI does not launch Unity, compile ARM code or test
hardware. The optional Unity Pipeline command assembly was not validated against
that optional dependency in the fresh project.

Local raw Unity/ARM logs, ROMs and emulator/user data are not committed. Reproduce
the isolated run using the [contributor workflow](RELEASING.md#validate-a-change).
This documentation update does not constitute a new native or hardware test.

## Open issues and acceptance gaps

**Vulkan rendering:** the example can show incomplete bottom-console text even
with advancing, correctly identified telemetry. Software-renderer diagnostics
displayed the earlier example ROM completely; the 0.7.0 Vulkan fault persists. Native-code, emulator and host-graphics
causes remain unseparated. The SDK currently has no renderer selector and does
not inherit global Azahar graphics preferences.

**Hardware:** no physical-console visual, input/audio, compatibility, loading,
memory or performance acceptance has been completed for this SDK example.
Emulator boot/FPS cannot replace those measurements. The included example has
no gameplay saves, so it does not establish a custom game's save compatibility.

**Portability and reuse:** additional Editors/hosts, broader export components,
general material/runtime support and package-upgrade migrations need further
work. API 1 is experimental. A working example is evidence for that example,
not proof that a second game will port without native implementation work.

Use [troubleshooting](TROUBLESHOOTING.md) and [GitHub Issues](https://github.com/open-southeners/unity3ds/issues)
for reproductions. Keep new acceptance claims tied to their actual test level.
