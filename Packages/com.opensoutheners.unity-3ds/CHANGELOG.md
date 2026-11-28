# Changelog

Version entries describe SDK/package changes. The current published Git tag is
**v0.7.0**; documentation on `main` can be newer than that immutable tag.

## Unreleased

- Clarify user prerequisites, Git installation, sample authoring/build steps,
  session/output behavior and current support boundaries.
- Add troubleshooting and expand contributor/release and adapter API guidance.
- Correct the adapter field/provenance description; no runtime behavior change.

## 0.7.0

- Set the package identity to `com.opensoutheners.unity-3ds`, with Open Southeners
  publisher/MIT attribution and the **3DS Homebrew SDK** display name.
- Use company-neutral **Tools > 3DS**, **Assets > Create > 3DS** and
  **Window > 3DS > Emulator Preview** entries.
- Use generic `Unity3DS` code/assembly, CLI, environment and local staging names.

For older prototype integrations, remove the previous SDK package before
installing this identity; update custom adapter bindings and reimport the sample.
There is no automatic migration from every earlier preview interface. Preserve
your authored project data and avoid installing duplicate prototype SDK copies.

## 0.6.0

- Establish the standalone MIT-licensed SDK repository with generic sources only.
- Remove legacy external-backend routing, connection menus and migration fields.
- Add generic host settings and an optional Unity Pipeline command assembly.
- Provide deterministic UPM packaging, host CI and an isolated validation harness.
- Include a project-owned static-prefab example and native renderer/build recipe,
  Debug/Release `.3dsx` output and matching ELF/map/provenance retention.
- Launch Azahar's native window with isolated test data and optional capture.

See the repository's [support status](https://github.com/open-southeners/unity3ds/blob/main/docs/STATUS.md)
for verification levels and known limitations. A version entry does not by
itself establish hardware acceptance or compatibility with another game.
