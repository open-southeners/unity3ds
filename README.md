# Unity3DS — 3DS Homebrew SDK for Unity

Build native Nintendo 3DS homebrew from project-owned content and settings in
the Unity Editor. Maintained by **Open Southeners**, with MIT-licensed SDK and
example code. The current published version is **0.7.0**.

**Start with the included prefab example.** It exports a small Unity mesh and
builds a native `.3dsx` that runs in Azahar. Porting your own game requires an
Editor export adapter and a native runtime for its gameplay. Installing this
package does not make an existing Unity game build or run unchanged on 3DS.

## What you get

- Editable 3DS profile/settings assets and automatic export during SDK builds.
- Project-adapter discovery, validation and asynchronous native builds.
- Debug/Release `.3dsx` files with matching ELF/map files and build provenance.
- **Build And Run** into Azahar's native window with separate test data.
- One small static-prefab example; no commercial game assets or dependencies.

Unity3DS is an Editor package with a separate native runtime path. It does not
install through Unity Hub, register an official 3DS Player platform or execute
arbitrary MonoBehaviours, Unity shaders, physics or animation on the console.
[Current support and evidence](docs/STATUS.md) describes the exact boundaries.

## Requirements

| Requirement | Needed for |
| --- | --- |
| Unity **6000.6.9f1** | The tested Editor version; other patches/versions are unverified |
| Apple silicon Mac with macOS **26+** | The current Apple Container build path; see [Apple's requirements](https://github.com/apple/container#requirements) |
| Python **3.12+** | SDK host scripts |
| [Apple Container](https://github.com/apple/container#initial-install) | The native compiler environment |
| `docker.io/devkitpro/devkitarm:20260610` | The pinned SDK container image |
| Git | Installing the UPM package from its Git URL |
| Xcode command-line tools, including `swiftc` | Emulator-session helper; install with `xcode-select --install` |
| [Azahar](https://github.com/azahar-emu/azahar) | Build And Run; expected at `/Applications/Azahar.app` |

After installing Apple Container, prepare the native toolchain:

```sh
container system start
container image pull docker.io/devkitpro/devkitarm:20260610
container system status
```

The image download needs network access. The compiler runs inside the container;
you do not need a separate host devkitARM installation. If Azahar is elsewhere,
set `AZAHAR_APP` in the environment used to launch Unity. Windows/Linux Editor
builds are not supported by this version; Linux host CI is a separate check.

## Install in Unity

1. Open a Unity project and choose **Window > Package Manager**.
2. Choose **+ > Install package from Git URL** and paste:

   ```text
   https://github.com/open-southeners/unity3ds.git?path=/Packages/com.opensoutheners.unity-3ds#v0.7.0
   ```

3. Wait for package resolution and script compilation. The package appears as
   **3DS Homebrew SDK**, published by **Open Southeners**.

No repository clone is needed for this installation method. Use the full URL,
including `?path=` and the version tag; see [Unity's Git package instructions](https://docs.unity3d.com/6000.0/Documentation/Manual/upm-ui-giturl.html).

For a local source checkout, **Install package from disk** points to
`Packages/com.opensoutheners.unity-3ds/package.json`. To create a local UPM
tarball, follow [packaging instructions](docs/RELEASING.md). GitHub's **Download
ZIP** source snapshot is not a UPM tarball.

## Build your first example

1. Select **3DS Homebrew SDK** in Package Manager, expand **Samples** and import
   **Native Prefab Sample**.
2. Choose **Tools > 3DS > Sample > Create Prefab and Profile**.
3. Select `Assets/3DS Sample/New3DS Debug.asset`. Its Inspector contains the
   linked prefab settings and the SDK build buttons.
4. Choose **Validate** and read the Unity Console result. If Python is missing,
   set **Python executable** in **Tools > 3DS > Build Profiles**.
5. Close any already-running Azahar instance, stop Unity Play Mode and choose
   **Build And Run / 3DS Play**.
6. Play in Azahar's window. The example shows a rotating orange mesh and a
   bottom-screen version/source console. The example has no audio.

Open `Assets/3DS Sample/Sample.prefab` to edit its transform or
`Sample Color.mat` to change its color. Adjust rotation through
`Prefab Settings.asset`, save your edits and build again. No manual export or
cross-repository asset copying is needed. See the [example guide](Packages/com.opensoutheners.unity-3ds/Samples~/Native%20Prefab/README.md)
for mesh limits, controls and expected output.

## How builds and testing work

```mermaid
flowchart LR
    A[Unity prefab and settings] --> B[Project export adapter]
    B --> C[Native data and runtime]
    C --> D[devkitARM in Apple Container]
    D --> E[3dsx and matching symbols]
    E --> F[Azahar native window]
```

Use the SDK's Inspector buttons for 3DS builds. Unity's ordinary **Play** button
runs the host project; its ordinary platform **Build** button still builds that
platform. The SDK's Build Profiles settings component does not change this.

| Consumer-project location | Contents |
| --- | --- |
| `Assets/3DS Sample/` | Authored example prefab, material and settings/profile assets |
| `Library/Unity3DS/jobs/<run>/` | Disposable staging, frozen request, validation, status, logs and isolated emulator data |
| `Builds/3DS/<run>/` | Retained ROM, ELF/map, binary manifest and provenance |

Azahar handles video, keyboard/controller input, touch and audio when the native
runtime supports them. **Window > 3DS > Emulator Preview** is an opt-in window
capture diagnostic, not an embedded emulator or Unity's Game tab. Each SDK run
uses fresh emulator data/configuration rather than your normal Azahar profile.

**Known issue:** Vulkan can display incomplete bottom-screen console text.
Software-renderer diagnostics displayed the same example correctly; the cause
is unresolved. Emulator boot/FPS is not hardware visual/performance acceptance.
No physical-console acceptance has been completed for this SDK example.

## Next steps and help

| You want to… | Read |
| --- | --- |
| Modify or understand the example | [Native Prefab Sample](Packages/com.opensoutheners.unity-3ds/Samples~/Native%20Prefab/README.md) |
| Integrate your own native game | [Project adapter API](Packages/com.opensoutheners.unity-3ds/Documentation~/project-adapters.md) |
| Fix installation/build/emulator problems | [Troubleshooting](docs/TROUBLESHOOTING.md) |
| Check tested versions and limitations | [Support status](docs/STATUS.md) |
| Develop, validate or package the SDK | [Contributor and release workflow](docs/RELEASING.md) |

Report reproducible problems through [GitHub Issues](https://github.com/open-southeners/unity3ds/issues).
Include the SDK/Unity version, build manifest and relevant logs; exclude private
game content and user data. The SDK/example code is [MIT licensed](LICENSE).
Installed compiler, emulator and Unity dependencies retain their own terms;
see [dependency notices](THIRD_PARTY_NOTICES.md).
