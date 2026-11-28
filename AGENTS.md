# Working on Unity3DS

This repository contains a generic Unity Editor/native homebrew SDK and a small
unlit prefab example. Keep application-specific adapters, gameplay and assets in
consumer projects. Never add proprietary content, local project paths, firmware,
keys, player saves, generated ROMs or external repository history.

Use the available 3DS homebrew skill for native work and a relevant Unity skill
for Editor work. Verify APIs against installed SDK/Editor sources. Preserve
consumer scenes, assets, active build target and user data. Package sources are
read-only during builds; generate under consumer Library/Builds directories.

Run `make test` and `make package`. For native/toolchain changes, use the isolated
Unity harness and inspect a 45-second emulator smoke screenshot. Retain exact
ELF/map/provenance. Report host, Unity, ARM, emulator and hardware evidence
separately; emulator FPS is not hardware performance. New models are the primary
target, with safe original-model API fallbacks; physical compatibility is untested.

Keep support boundaries in `docs/STATUS.md` and adapter contracts current. Commit
verified authorized changes. Do not push, create a hosted repository, publish a
package, upload a release or spend money without explicit user authorization.
