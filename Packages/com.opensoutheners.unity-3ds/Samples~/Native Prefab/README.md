# Native Prefab Sample

This example demonstrates the complete **Unity prefab → native `.3dsx` →
Azahar** path using SDK 0.7.0. It draws a rotating unlit mesh with a native
bottom-screen console. The example is silent and implements no game saves.

## Set up and run

First install the SDK/toolchain using the [repository setup guide](https://github.com/open-southeners/unity3ds#requirements).
The tested combination is Unity **6000.6.9f1**, Python **3.12+**, macOS on Apple
silicon, Apple Container and `docker.io/devkitpro/devkitarm:20260610`.
Build And Run also needs `swiftc` and an installed Azahar application.

1. Import **Native Prefab Sample** from the SDK's Samples section in Package
   Manager. Wait for script compilation.
2. Choose **Tools > 3DS > Sample > Create Prefab and Profile**.
3. Select `Assets/3DS Sample/New3DS Debug.asset` and choose **Validate**.
4. Read the Unity Console result. Set the Python path in **Tools > 3DS > Build
   Profiles** if needed.
5. Close other Azahar instances, stop Unity Play Mode and choose **Build And
   Run / 3DS Play** in the profile Inspector.

The native window should show an orange rotating mesh on a blue background,
with the sample version, shortened source ID and triangle count below. It is
an unlit example, so its faces do not have Unity scene lighting or shadows.
Vulkan may display incomplete console text; that known issue remains unresolved.

Setup creates these authored assets:

| Asset under `Assets/3DS Sample/` | Purpose |
| --- | --- |
| `Sample.prefab` | The mesh hierarchy/transform exported by this adapter |
| `Sample Color.mat` | The generated unlit material and editable color |
| `Prefab Settings.asset` | Prefab reference and native rotation speed |
| `New3DS Debug.asset` | SDK profile referencing those settings |

Running setup again creates missing assets and preserves existing settings and
profile connections. The separate **Create Debug and Release Profiles** command
creates blank SDK profiles; it does not connect this example automatically.

## Edit through the normal Unity workflow

Open `Sample.prefab` in Prefab Mode and change its transform, or edit
`Sample Color.mat`. Change **Degrees Per Second** in `Prefab Settings.asset`
(also shown inside the linked profile Inspector). Save and build again.

The adapter reads the **referenced prefab asset**, not the active scene,
unsaved scene instances or the output of Unity Play Mode. Build captures its
transformed mesh positions, colors and rotation setting automatically. For a
Release build, duplicate the profile, name it accordingly and set its
**Configuration** to `Release`.

## Supported content

These are the example adapter's limits, not general limits of 3DS hardware:

| Input | Accepted by this example |
| --- | --- |
| Geometry | Readable static `MeshFilter` meshes; one triangle submesh per mesh; 1–256 triangles total |
| Transforms | Baked from the prefab hierarchy; every resulting XYZ coordinate must be finite and within ±2 units |
| Renderer | Enabled `MeshRenderer` on an active mesh object |
| Color | Opaque vertex RGB multiplied by material `_Color`, or the material color alone; RGB within 0–1 |
| Material | Assigned, opaque and without a texture; generated `Sample Color.mat` is the tested choice |
| Rotation | Finite speed from 0 to 90 degrees/second |

The native camera is fixed and orthographic; a larger/taller mesh can clip even
inside the input bounds. Materials become unlit native colors, not equivalent
Unity shaders. Textures, skinned meshes, MonoBehaviours, animation, scene cameras,
physics and audio are not exported as working systems by this example.

## Controls and output

Use Azahar's configured mappings for these **3DS buttons**:

| Button | Native example behavior |
| --- | --- |
| A | Toggle automatic rotation |
| Left / Right | Rotate manually |
| START | Exit the native example |

Unity's SDK Pause/Resume buttons suspend/resume the emulator process. **Stop**
ends the SDK-owned session, including if the native example has exited but
Azahar's window remains. Unity's preview does not forward keyboard/touch input.

Jobs/logs and isolated SD/configuration are under
`Library/Unity3DS/jobs/<run>/`. Retained `sample.3dsx`, `sample.elf`, `sample.map`,
manifest and export/provenance data are under `Builds/3DS/<run>/`. Runtime
telemetry is written inside that job's emulated SD card at
`3ds/unity3ds-prefab-sample/session.csv`. A successful boot/log is separate
from visual correctness and physical-console performance.

## Adapt the example

The imported [Editor adapter](Editor/NativePrefabAdapter.cs),
[Python build recipe](Editor/adapter.py) and [native runtime](Editor/Native)
show the extension points. Imported files belong to your project; installed
package sources should remain read-only. Keep your custom adapter in a separate
project-owned folder before reimporting/upgrading the sample.

Read the [adapter contract](https://github.com/open-southeners/unity3ds/blob/main/Packages/com.opensoutheners.unity-3ds/Documentation~/project-adapters.md)
to build a different native runtime, and [troubleshooting](https://github.com/open-southeners/unity3ds/blob/main/docs/TROUBLESHOOTING.md)
for setup or display faults. This example demonstrates the pipeline; it is not
a port of the Unity Player or a complete gameplay framework.
