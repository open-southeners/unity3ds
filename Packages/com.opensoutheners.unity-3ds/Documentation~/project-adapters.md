# Project adapter API

This guide is for developers integrating their own native game/runtime. SDK
**0.7.0** uses **C# discovery + Python adapter API 1 + request schema 2**.
These interfaces are experimental; pin the SDK version and review changes before
upgrading. Start with the [complete prefab example](../Samples~/Native%20Prefab/README.md).

## Ownership and build flow

Your Unity project owns game assets, tuning, adapters, native gameplay/runtime
sources and any extra tool dependencies. The shared SDK owns profile UI, common
validation/orchestration, native build helpers, artifact retention and emulator
lifecycle. Implementing this contract does not make Unity gameplay C# or shaders
executable on 3DS.

1. A `ThreeDSSettings` profile references your `ScriptableObject` in `gameSettings`.
2. The SDK discovers an adapter for that settings type and calls `CreateRequest`.
3. The SDK freezes the configuration and fingerprints the Python entry file.
4. A background worker validates, invokes your build recipe and retains artifacts.
5. Build And Run launches the resulting ROM with fresh emulator data and checks
   your runtime's boot evidence.

## Unity Editor contract

Implement `Unity3DS.IThreeDSGameAdapter` in an Editor assembly referencing
`Unity3DS.Editor`. Keep a settings class in an independent assembly if it should
remain editable when the SDK is absent; put SDK integration in an optional
assembly with the appropriate package version define/constraint.

| Member | Contract |
| --- | --- |
| `Type SettingsType` | The exact concrete type of your settings asset |
| `string Id` | A stable adapter ID; unrelated to native save/progression IDs |
| `string Description` | Supported content and limitations shown in the profile Inspector |
| `GameAdapterRequest CreateRequest(ScriptableObject settings)` | Validate authored settings and return `entryPoint` plus `configurationJson` |

`entryPoint` is a project-relative authored `.py` under `Assets/.../Editor/` or
`Native/`. It must resolve inside the consumer Unity project. For example,
`Assets/Editor/ThreeDS/adapter.py` is valid. `configurationJson` is a **JSON string
encoding an object**, normally made from a plain serializable snapshot with
`JsonUtility.ToJson`. The snapshot should contain the current export data/tuning,
not references to mutable live game state.

Discovery uses Unity `TypeCache`. Adapters need a public parameterless
constructor and exactly one adapter must match the asset's concrete type; a
base-type match is insufficient. Keep constructors free of work and side effects.
Validate before expensive work and report the offending asset/property clearly.

The profile embeds the settings asset's normal Inspector. Use serialized
properties and normal Undo/dirty/save handling. Setup commands should preserve
existing tuned assets and references. A blank SDK profile does not choose a
game or adapter automatically.

## Python contract

The module declares these constants and functions:

```python
ADAPTER_API_VERSION = 1
ADAPTER_ID = "example.native"  # Must equal the C# adapter's Id.

def validate(project, profile, sdk_root, env):
    # Return a list of checks. Raise ValueError for invalid configuration.
    return [{"label": "Example inputs", "level": "ok", "detail": "..."}]

def build(project, profile, directory, log, sdk_root, env, run):
    # Export and compile into directory; return an existing .3dsx within it.
    # Supply your native implementation here; see the complete sample recipe.
    raise NotImplementedError("Implement the project-specific native build")

def booted(user_data, state, profile):
    # Return True only for native evidence belonging to this source/build.
    return False
```

The snippet defines the interface, not a working exporter/runtime.

| Argument | Meaning |
| --- | --- |
| `project` | Consumer Unity project root (`pathlib.Path`) |
| `profile` | Frozen request dictionary; decode `adapterConfiguration` with `json.loads` |
| `directory` | Unique job output/staging directory (`Path`) |
| `sdk_root` | Installed UPM package root (`Path`), never an external game checkout |
| `env` | Host environment with SDK tool/image variables |
| `log` | Open job log stream |
| `run(args, log, env)` | Logged subprocess execution using an argument list; raises on nonzero exit |
| `user_data` | Owned `emulator/data/azahar-emu` directory (`Path`) |
| `state` | Session record, including the built `sourceId` |

Checks returned by `validate` use `label`, `level` (`ok`, `warning` or `error`)
and `detail`. An error blocks the build. Keep validation short and read-only;
declare any project-specific executables/assets here. Common validation locates
the container executable but does not prove the service/image is ready.

Use absolute paths in subprocess argument lists: the helper's working directory
is the installed SDK tools folder, not the consumer project. Do not concatenate
shell commands or write generated files to authored Assets/package directories.

## Frozen request fields

| Field | Value |
| --- | --- |
| `schemaVersion` | `2` |
| `adapterId`, `adapterEntryPoint` | ID and authored Python entry path |
| `adapterConfiguration` | JSON object encoded as a string |
| `adapterSourceHash` | SHA-256 of the entry file, added when freezing the request |
| `hardware` | `New3DS` |
| `format` | `3dsx` |
| `configuration` | `Debug` or `Release` |
| `captureWindow` | Boolean; false unless diagnostic capture was selected |

There is no shared meshoptimizer preference or external-backend routing API.
An entry file changed after freezing is rejected. The fingerprint covers that
file only; your adapter must snapshot/record additional source, data and tool
dependencies needed for reproducibility.

Project Editor/Python code is trusted code, not sandboxed by this SDK. The SDK
loads the pinned entry text without creating bytecode there; custom imports and
build steps must also respect authored-asset/package read-only boundaries.

## Native tool helper and artifacts

`env["UNITY3DS_TOOLS"]` locates installed helpers;
`env["UNITY3DS_IMAGE"]` is `docker.io/devkitpro/devkitarm:20260610`.
Stage your native sources and Makefile inside the job, then invoke:

```text
python3 <UNITY3DS_TOOLS>/build-native.py --directory <staging> --configuration Debug --image docker.io/devkitpro/devkitarm:20260610
```

Use `sys.executable` and separate argument-list entries in Python. The runner
mounts only that staging directory at `/work`, uses ARM64 Apple Container and
passes `CONFIGURATION=Debug` or `Release` to make. It does not generate a native
runtime or Makefile for your game. The [sample recipe](../Samples~/Native%20Prefab/Editor/adapter.py)
and [Makefile](../Samples~/Native%20Prefab/Editor/Native/Makefile) show a complete implementation.

Return a `.3dsx` inside the job, with same-stem `.elf` and `.map` files alongside
it. That binary directory must also contain `binary-manifest.json` with a
nonempty `sourceId`. Record SDK image, adapter/source provenance and any hashes
your build declares. Declared `artifacts` entries have this shape:

```json
{"sample.3dsx": {"bytes": 1234, "sha256": "<actual SHA-256>"}}
```

The broker checks declared native artifact hashes and required symbols, then
atomically retains the binary directory under `Builds/3DS/<run>`. It records
actual native-file hashes and copies `profile.json`, `validation.json` and
`sdk-provenance.json` beside them. SDK provenance records package version, image
and SDK tool/Editor file hashes; it is not a full fingerprint of every package
file or game dependency. Those metadata copies are not themselves in
the native-artifact checksum set. Job logs/status remain in
`Library/Unity3DS/jobs/<run>`.

## Boot evidence, controls and automation

The emulator must report its native load marker **and** your `booted` function
must succeed before the session is called running. Match evidence to
`state["sourceId"]`; the sample checks an SD telemetry CSV. A stale file or load
marker alone does not establish rendering, audio, gameplay or device performance.

Azahar owns video/input/touch/audio. SDK controls affect only its owned process.
Script reload/Editor exit requests stop; an active build may finish but should
not launch an emulator after cancellation. Existing Azahar processes are refused.

From Editor C# methods, use `SDK.Invoke("validate", profile)`,
`SDK.Start(profile, false)` (build), `SDK.Start(profile, true)` (build/run),
`SDK.Status()` and `SDK.Stop()`. `SDK.Control` supports `focus`, `pause`, `resume`
and `stop` for an owned session. Do not start SDK builds during Unity Play Mode.

An optional assembly provides `unity3ds_open`, `unity3ds_validate`,
`unity3ds_build`, `unity3ds_status` and `unity3ds_stop` when compatible
`com.unity.pipeline` tooling is installed. It is not needed for Inspector builds;
this optional path was not part of the clean-project validation. Inspect your
installed tooling's command help for parameter syntax.

The Python broker has `validate`, `start` and `control` actions; see
`python3 Tools~/sdk.py --help` from the installed package root for flags. A JSON request is not a Unity `.asset` profile.
Control requires the consumer `--project`, job `--status` and `--control` action.
The `worker` action/lock descriptor is internal orchestration, not a user entry point.
