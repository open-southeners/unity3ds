# Native Prefab Sample

Import this sample from Package Manager, then choose **Tools > Scenebits > 3DS >
Sample > Create Prefab and Profile**. Select the new profile under
`Assets/3DS Sample`. Use its Validate / Build / Build And Run buttons.

Open `Sample.prefab` normally to edit its transforms or the color material.
The profile references project-owned `Prefab Settings.asset`; rotation speed
is editable in its Inspector. Build freezes current prefab mesh positions and
colors, stages a native build and retains ROM/ELF/map/provenance under
`Builds/3DS/<run>`. Jobs/logs/emulator data are under `Library/Scenebits3DS`.
Generated files never go into this sample folder or the installed package.
Running setup again preserves existing assets and connections.

Prerequisites: macOS, Python 3, Apple Container running with the pinned
`docker.io/devkitpro/devkitarm:20260610` image available; Xcode command-line tools
and `/Applications/Azahar.app` for Build And Run. No Bun, meshoptimizer, Unity CLI,
external game/backend checkout, firmware or keys are needed.
Container image availability/license remains a separate toolchain dependency;
the UPM package does not redistribute the compiler or emulator.

Supported: readable static triangle MeshFilters in prefab assets, a single
submesh, opaque RGB vertex colors multiplied by material `_Color`, at most 256
triangles and positions within ±2 units. Materials are converted to unlit native
colors; shader parity is not promised. No textures, animation, custom scripts,
physics or audio. The sample runtime supports A to pause rotation, Left/Right
to rotate and START to exit. It is an extension example, not a Unity Player.
