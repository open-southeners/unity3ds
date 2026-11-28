# Contributing, validation and releases

This guide is for SDK contributors/maintainers. Installing the published package
in a game project only needs the [user setup guide](../README.md#install-in-unity).
All commands below run from a clone of
[open-southeners/unity3ds](https://github.com/open-southeners/unity3ds).

## Validate a change

```sh
git clone https://github.com/open-southeners/unity3ds.git
cd unity3ds
```

Use a topic branch and keep SDK/example code independent of any consumer game.
Host checks need Python **3.12+**; `make` is a convenience wrapper:

```sh
make test
make package
```

Equivalent commands without make:

```sh
python3 tests/unity-sdk-profiles.py
python3 tests/unity-sdk-package.py
python3 tools/package-unity-sdk.py
```

The **17** current host tests exercise profile/adapter policies, lifecycle
boundaries, relocated/repeatable packaging and retained-artifact contracts.
They use doubles where native OS/emulator behavior would be required. Hosted
CI runs these checks and packaging on Ubuntu/Python 3.12; it does not run Unity,
ARM compilation or hardware tests.

For Editor/native changes, use the installed macOS toolchain from the README
and a **new, unused** consumer-project directory:

```sh
python3 tools/validate-portable-sdk.py --project /tmp/unity3ds-validation-new
```

The default Editor path is
`/Applications/Unity/Hub/Editor/6000.6.9f1/Unity.app/Contents/MacOS/Unity`.
Supply `--editor "/path/to/Unity"` if that installation is elsewhere. The
harness fixes the test project version to 6000.6.9f1; changing the executable
path is not proof of support for another Editor.

The harness packages locally, installs the tarball, imports the sample, builds
Debug, edits the prefab/settings, builds Release and exercises the owned Azahar
session. It checks Undo/Redo, persistence and scene/target preservation. It
refuses an existing project directory and needs Azahar closed before the run.
It writes `ImportValidation.log`, `PortableValidation.log`,
`portable-validation.json` and build/job output inside that temporary project.

The harness is not a screenshot/performance acceptance test. Native changes
also need a 45-second emulator smoke with inspected output and exact ELF/map
retention. State physical-console results separately; do not substitute emulator
FPS. For documentation-only changes, check links/commands and package integrity;
do not claim new ARM, Unity or hardware evidence.

## Build a UPM archive

`make package` writes:

```text
build/upm/com.opensoutheners.unity-3ds-<version>.tgz
build/upm/com.opensoutheners.unity-3ds-<version>.manifest.json
```

The manifest contains the archive SHA-256 and per-file source hashes. Packaging
is deterministic for unchanged source. It includes the package directory,
including documentation/sample/license files, but excludes repository-only
tests/CI and generated output. The packer rejects symlinks and known entries such as `__pycache__`, `.pyc`,
`.DS_Store` and `.git`. It otherwise walks the package folder, independently of
Git ignore rules: review its contents rather than assuming it can identify
private game data for you.

Inspect the archive and install it in a fresh Unity project before a release.
Installed package contents should remain read-only during consumer builds.
Keep stable `.meta` GUIDs and keep root/package license and dependency notices
consistent. A GitHub **source ZIP/tar.gz** is not the UPM `.tgz` generated here.

## Publish a version

Publication requires explicit maintainer/user authorization. Local build/test
commands never create a GitHub repository, push commits or upload releases.

1. Update the package version, changelog, versioned install URL and any matching
   validation fixtures/example version strings. Run the checks appropriate to
   the change and record the actual evidence in [support status](STATUS.md).
2. Review all tracked files and the generated archive for SDK/example-only
   scope; exclude proprietary content, user data, firmware/keys and binaries
   that are outside the first-party source/package distribution.
3. Commit verified changes, push the authorized branch and verify hosted CI.
4. Create/push a version tag matching the package version, such as `v0.7.0`.
   Treat published version tags as immutable; make a new version for subsequent
   runtime/package releases. Documentation may continue on `main`.
5. If a GitHub Release is separately authorized, attach the generated UPM archive
   and manifest. Uploading a ROM/toolchain/emulator is a different distribution
   decision with its own dependency boundaries.

The source repository is public and the `v0.7.0` Git dependency is available.
There is no automatic release-upload workflow or stored credential in this
repository. See [dependency notices](../THIRD_PARTY_NOTICES.md) for the distinction
between SDK/example MIT code and separately installed or linked tools/libraries.
