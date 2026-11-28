# 3DS Homebrew SDK

**Unity3DS 0.7.0**, maintained by Open Southeners. This package connects Unity
Editor content/settings to project-owned native 3DS homebrew code and Azahar
testing. SDK and example code are MIT licensed.

The included example builds a small static prefab mesh. Your own game needs
an export adapter and native gameplay/runtime code. The package does not run
arbitrary Unity C#, shaders, physics or animation on 3DS and does not add an
official Unity Player platform or Unity Hub module.

## Prerequisites

The tested Editor is **6000.6.9f1**. Native builds use Python **3.12+**, an Apple
silicon Mac with macOS **26+**, [Apple Container](https://github.com/apple/container#requirements)
and `docker.io/devkitpro/devkitarm:20260610`.

```sh
container system start
container image pull docker.io/devkitpro/devkitarm:20260610
```

For Build And Run, install Xcode command-line tools (`swiftc`) and Azahar at
`/Applications/Azahar.app`. A different location can be supplied through
`AZAHAR_APP` before launching Unity. Compiler/emulator binaries are installed
separately. Other Editors and host platforms remain unverified or unsupported;
see [support status](https://github.com/open-southeners/unity3ds/blob/main/docs/STATUS.md).

## Install and try

Install from Package Manager using **+ > Install package from Git URL**:

```text
https://github.com/open-southeners/unity3ds.git?path=/Packages/com.opensoutheners.unity-3ds#v0.7.0
```

Local alternatives are this folder's `package.json` (**Install package from
disk**) or a `.tgz` produced by the repository's `make package` (**Install
package from tarball**). A repository ZIP is not that tarball.

1. In Package Manager, select **3DS Homebrew SDK**, expand **Samples** and import
   **Native Prefab Sample**.
2. Choose **Tools > 3DS > Sample > Create Prefab and Profile**.
3. Select `Assets/3DS Sample/New3DS Debug.asset`.
4. Choose **Validate** in its Inspector and read the Console result.
5. Close other Azahar instances, stop Unity Play Mode and choose
   **Build And Run / 3DS Play**.

Expect a rotating orange mesh and a version/source console in Azahar. The sample
is silent. Open its referenced prefab/material to edit transform/color and its
settings asset to edit rotation. Save, then build again; export runs automatically.
The [sample guide](Samples~/Native%20Prefab/README.md) explains its supported data.

## Editor controls and output

| Entry | Purpose |
| --- | --- |
| **Tools > 3DS > Build Profiles** | Select a profile, set the local Python path, inspect status/logs and control an owned emulator |
| **Tools > 3DS > Create Debug and Release Profiles** | Create blank SDK profiles; assign your own settings/adapter before building |
| **Assets > Create > 3DS** | Create SDK profiles and imported sample settings assets |
| **Window > 3DS > Emulator Preview** | Optional capture diagnostic; input still goes to Azahar |

Use **Build .3dsx** for a native build or **Build And Run / 3DS Play** to build
and launch Azahar. Unity's regular Play button and host-platform Build button
retain their normal behavior, including when SDK settings appear in a Unity
Build Profile. This version supports `New3DS`, `3dsx` and Debug/Release only.

Jobs/logs/emulator data are under the consumer's `Library/Unity3DS/jobs/<run>`.
Retained ROM/ELF/map, manifests and request/provenance copies are under
`Builds/3DS/<run>`. Keep installed package sources read-only. SDK sessions have
fresh emulator data/configuration; they do not inherit ordinary Azahar settings.
Stop/reload/Editor exit requests session cleanup; cancellation during compilation
takes effect after the build completes.

Known limits include incomplete Vulkan bottom-console rendering, no physical
hardware acceptance, and no embedded emulator. Software-renderer checks are
diagnostic evidence, not hardware performance results.

## Custom integrations and upgrades

Implement the [project adapter contract](Documentation~/project-adapters.md) in
your own project; keep game assets, settings and native code there. The public
SDK has no legacy external-backend routing. Older prototype integrations need
their own migration; 0.7.0 changed package and code identities. Remove an older
prototype package before installing this identity and reimport its sample rather
than installing both copies together. Keep your authored project data backed up.

See [troubleshooting](https://github.com/open-southeners/unity3ds/blob/main/docs/TROUBLESHOOTING.md)
and [the repository guide](https://github.com/open-southeners/unity3ds).
[License](LICENSE.md) and [dependency notices](THIRD_PARTY_NOTICES.md) distinguish
first-party MIT code from separately installed tools.
