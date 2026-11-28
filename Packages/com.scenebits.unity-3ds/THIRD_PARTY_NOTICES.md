# Dependency boundaries

The SDK and generic example source in this repository are licensed under MIT.
No compiler, emulator, Unity engine, firmware, keys or game artwork is vendored.

- Unity Editor is installed separately under its own terms:
  <https://unity.com/legal>.
- Apple Container is installed separately:
  <https://github.com/apple/container>.
- Native builds use the external pinned devkitPro SDK image, devkitARM, libctru
  and citro3d. Their licenses and notices are maintained upstream:
  <https://devkitpro.org/>, <https://github.com/devkitPro/libctru>,
  <https://github.com/devkitPro/citro3d>.
- Azahar is installed separately; it is neither linked into Unity nor included
  in the package: <https://github.com/azahar-emu/azahar>.

The example's cube mesh is obtained through Unity's built-in primitive API at
setup time. Its color material and native renderer are example code; no external
model or texture is included. Native builds use the installed SDK's default
application icon. Generated ROMs and their linked dependencies are not part of
the UPM/source distribution; their redistribution requires their own notices.

The MIT grant covers this repository's first-party code; it does not relicense
any separately installed product or generated binary's dependencies.
