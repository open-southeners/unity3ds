# Scenebits 3DS SDK — experimental 0.6.0

Generic Unity Editor/native homebrew tooling, MIT licensed. No game assets,
external game backend, compiler or emulator binaries are included.

Install the local `.tgz` with **Window > Package Manager > + > Install package
from tarball**, or install this folder's `package.json` from disk. Import
**Native Prefab Sample** in Package Manager, then choose **Tools > Scenebits >
3DS > Sample > Create Prefab and Profile**. Select the new profile under
`Assets/3DS Sample` and use Validate, Build .3dsx or Build And Run.

Prerequisites: Unity **6000.6.9f1**, macOS, Python **3.12+**, Apple Container and
the pinned `docker.io/devkitpro/devkitarm:20260610` image. For emulator sessions,
install Xcode command-line tools and `/Applications/Azahar.app`, or configure
`AZAHAR_APP` in Unity's launch environment. These dependencies retain their own
licenses; see `THIRD_PARTY_NOTICES.md`.

The imported example reads ordinary prefab mesh transforms and opaque material/
vertex colors. It supports 1–256 static triangles and an editable rotation speed.
Consumers implement project-owned adapters/native runtime for other behavior.
This package does not execute arbitrary Unity C#, shaders, animation or physics
on 3DS. It is not a Unity Player or official Nintendo platform module.

Jobs, logs and isolated emulator data live in the consumer's
`Library/Scenebits3DS`; native artifacts/ELF/map/manifests are retained in
`Builds/3DS`. Package files are read-only during builds. Build And Run uses
Azahar's own window/input/audio; diagnostic capture is opt-in. Unity Play Mode
and ordinary host-platform builds retain their normal behavior.

Version 0.6.0 removes legacy backend routing, old connection menus and migration
fields. `HostSettings` contains only generic local SDK preferences; adapter
`sdk_root` always refers to this installed package. See
`Documentation~/project-adapters.md` and the sample README for extension details.

Known limits: sample has no audio; Vulkan can display incomplete bottom-console
text, while the software renderer displays the same sample completely. Root
cause, hardware acceptance, other hosts/Editors and embedded emulation remain
open. No hardware performance claim is made.
