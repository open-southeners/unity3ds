# Unity3DS

Maintained by **Open Southeners**. Editor menus are company-neutral:
**Tools > 3DS**, **Window > 3DS > Emulator Preview** and **Assets > Create > 3DS**.

Experimental Unity Editor tooling for native Nintendo 3DS homebrew. MIT-licensed
SDK and one small prefab example, with no game content or external game backend.
This is an independent source repository and UPM package.

The SDK connects project-owned export/runtime adapters to Unity profile Inspectors,
native `.3dsx` builds and isolated Azahar sessions. It does not port the Unity
Player or run arbitrary MonoBehaviours, Unity shaders or physics on 3DS.

## Install and try

Tested development host: macOS; Editor: **6000.6.9f1**. Install Python **3.12+**,
Apple Container and the pinned `docker.io/devkitpro/devkitarm:20260610` image.
For Build And Run, install Xcode command-line tools and Azahar at
`/Applications/Azahar.app` (or set `AZAHAR_APP` before starting Unity).

```sh
make test
make package
```

In Unity, use **Window > Package Manager > + > Install package from tarball**
and select `build/upm/com.opensoutheners.unity-3ds-0.7.0.tgz`. Alternatively install
`Packages/com.opensoutheners.unity-3ds/package.json` from disk for local development.
After this repository is published, Unity supports a Git URL with the package
subdirectory; replace OWNER and use a real published tag:

```text
https://github.com/OWNER/Unity3DS.git?path=/Packages/com.opensoutheners.unity-3ds#v0.7.0
```

That URL is an installation template, not an existing release. See Unity's
[Git dependency syntax](https://docs.unity.com/en-us/engine/6000.0/manual/packages-list/upm-git).

Import **Native Prefab Sample** from the package's Samples section. Choose
**Tools > 3DS > Sample > Create Prefab and Profile**, select its new
profile and use Validate, Build or Build And Run. Open the referenced prefab to
edit its transform/material; rotation is exposed in the linked settings asset.
The example supports small static unlit opaque meshes, not general gameplay.

Build jobs/logs and isolated emulator data go to `Library/Unity3DS` in the
consumer project. Native artifacts, exact ELF/map, frozen requests and provenance
go to `Builds/3DS`. Installed package sources stay read-only. Unity Play Mode and
ordinary platform builds retain their normal behavior; use the SDK's profile
buttons for native builds. This does not register an official 3DS Unity module.

## Repository layout

```text
Packages/com.opensoutheners.unity-3ds/  # UPM Editor SDK, host tools, generic example
tools/                          # deterministic packaging and local validation
tests/                          # host policies and isolated Unity harness
docs/                           # support boundaries and release process
.github/workflows/              # host-only CI, no automatic publication
```

The package contains only first-party SDK/example sources and notices. Compiler
and emulator binaries, firmware/keys, generated builds, user data and game assets
are excluded from source control and packaging. See [third-party boundaries](THIRD_PARTY_NOTICES.md).

## Development

```sh
python3 tools/validate-portable-sdk.py --project /tmp/unity3ds-fresh-validation
```

Use a new directory. The command installs the local archive into a fresh project,
imports the sample, edits prefab/settings, builds Debug/Release and exercises an
owned emulator session. It needs the local macOS tools above. Host CI runs only
the Python tests and packaging; it does not claim Unity, ARM or hardware coverage.

Read [adapter API](Packages/com.opensoutheners.unity-3ds/Documentation~/project-adapters.md),
[current status](docs/STATUS.md) and [release instructions](docs/RELEASING.md).
SDK/example code is [MIT licensed](LICENSE). Separate dependencies retain their
own licenses. No public repository, tag or release is created by these commands.
