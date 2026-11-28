# Working on Unity3DS

This repository owns a generic Unity Editor/native 3DS homebrew SDK and a small
unlit prefab example. Consumer projects own their gameplay, assets, tuning,
adapters and native implementation. Keep proprietary content, personal checkout
paths, firmware/keys, saves, generated ROMs and external repository history out
of this repository and UPM package.

Read `README.md`, `docs/STATUS.md` and the relevant adapter/sample guide before
changing behavior. Use an available 3DS homebrew skill for native work and a
relevant Unity skill for Editor work; contributors should not need a maintainer's
private skill paths to understand or build the repository. Verify APIs against
the installed SDK/Editor sources before relying on remembered signatures.

Use a topic branch. Preserve consumer scenes, authored assets, active build
target and user data. Treat installed package sources as read-only during builds;
write generated data to consumer Library/Builds paths. Test in an isolated
consumer project; do not attach the SDK to a real game as an unannounced test.

Follow `docs/RELEASING.md` for checks and packaging. Host tests, Unity compilation,
ARM builds, emulator boot/inspected rendering and physical hardware are distinct
evidence levels. Native/toolchain changes need a clean build and inspected
45-second smoke with exact ELF/map/provenance. Emulator FPS is not hardware
performance. New models are the primary target; original-model fallbacks do not
establish physical compatibility. Documentation-only work needs link/command
verification and applicable packaging checks, not invented new runtime evidence.

Keep guides current and put user-facing setup/troubleshooting in the appropriate
guide. Keep root/package MIT license and dependency notices consistent. Do not
rewrite legal license text as explanatory prose. Commit verified authorized
changes with a clean, scoped working tree.

Do not push, create a hosted repository, publish a package, upload a release or
spend money without explicit user authorization. When an agent is sandboxed away
from Container or GUI access, request the required tool permission; do not hand
compilation back to the user as a substitute for verification.
