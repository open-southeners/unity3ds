# Project-owned game adapters (experimental API 1)

SDK 0.6.0 profiles reference a project-owned `ScriptableObject` through
`ThreeDSSettings.gameSettings`. Keep the settings class independent of the SDK
when it should remain editable without an installed SDK. Put SDK integration
in an optional Editor assembly with a package version define/constraint.

Implement `IThreeDSGameAdapter` in that integration assembly:

- `SettingsType`: exact type of the game settings asset. One adapter must match.
- `Id`: stable adapter identifier, independent of native save IDs.
- `Description`: supported content/limitations shown in the profile Inspector.
- `CreateRequest(settings)`: validate the authored settings and return a
  `GameAdapterRequest` containing a project-relative Python `entryPoint` and
  `configurationJson`, an immutable JSON object snapshot.

The SDK discovers implementations with Unity TypeCache. Game settings are
displayed using their normal Inspector inside the profile Inspector, including
standard serialized editing/Undo. Existing connections must not be overwritten
by project setup. The standalone SDK has no external-backend compatibility or application-specific migration fields.

## Python adapter

The entry point must be an authored `.py` under `Assets/.../Editor/` or `Native/`
inside the Unity project. Project code is trusted, like Editor C# scripts; this
is not a sandbox. The broker fingerprints the entry source when freezing the
request and rejects changes before loading. It executes the fingerprinted source
without generating a bytecode cache in authored Assets.

The module declares `ADAPTER_API_VERSION = 1` and `ADAPTER_ID` matching `Id`, and
implements:

```python
def validate(project, profile, sdk_root, env):
    # Return [{"label": ..., "level": "ok"/"warning"/"error", "detail": ...}].
    # Raise ValueError for invalid configuration. No authored-asset writes.
    ...

def build(project, profile, directory, log, sdk_root, env, run):
    # Use run(argument_list, log, env), never shell interpolation.
    # Export/compile fresh inputs and return a .3dsx inside this job directory.
    ...

def booted(user_data, state, profile):
    # Confirm game-specific runtime evidence under the isolated emulator data.
    # Return bool; e.g. require telemetry tied to state["sourceId"].
    ...
```

`profile` uses wire schema 2 with `adapterId`, `adapterEntryPoint`,
`adapterConfiguration` (JSON string), `adapterSourceHash`, `hardware`, `format`,
`configuration`, optional local `meshoptimizer`, and `captureWindow`.
The adapter interprets its own configuration schema and validation limits.

The current backend accepts New3DS-first Debug/Release `.3dsx` builds only.
Keep `binary-manifest.json` beside the returned ROM, including `sourceId`, SDK
image and exact artifact hashes; retain its ELF and map. The broker uses this
manifest's source identity for session status. Generate only within the job's
output directory, preserving authored project/package contents and user data.

SDK 0.6.0 sets `SCENEBITS_3DS_TOOLS` to the installed package's `Tools~` folder
and `SCENEBITS_3DS_IMAGE` to the pinned SDK image in the adapter environment.
Use `build-native.py --directory <generated-staging> --configuration Debug|Release`
for a staged Makefile. It mounts only staging into Apple Container; no SDK
repository, host compiler, Bun or Unity CLI is required by shared orchestration.
Adapters declare any extra tools in their own `validate` function.

The broker stages jobs in `Library/Scenebits3DS/jobs/<run>` and atomically retains
the binary directory under `Builds/3DS/<run>`, including ROM, same-stem ELF/map,
frozen request, validation and package-source provenance. It verifies any
adapter-declared artifact hashes and records actual hashes for the full bundle.
Use a new job for each build; do not write to package contents or authored Assets.
CLI control requests now require `--project` as well as `--status`.

The emulator requires its native load marker plus the adapter's `booted` result
before declaring the session running. Display, input/touch and audio remain in
the native emulator window unless diagnostic capture was explicitly enabled.

## Standalone package boundary

The broker, native runner and small example ship in the UPM archive. Import
**Native Prefab Sample** through Package Manager for project-owned settings,
conversion and a tiny native renderer. No external game checkout or compatibility
bridge is supported. Keep custom native sources under the consumer project and
use `SCENEBITS_3DS_TOOLS` for shared SDK helpers; `sdk_root` is always the installed
package root. Requests containing external backend routing fail validation.

The compiler image and installed Azahar are explicit external tools, not bundled
binaries. macOS and Unity 6000.6.9f1 are the supported initial host/Editor. Other
hosts/versions, general shader/component conversion and arbitrary C# execution
remain unverified or unsupported. See the package README for sample boundaries.
