# Licensing and dependency boundaries

First-party SDK and generic example code are licensed under **MIT**, copyright
Open Southeners. See `LICENSE` at the repository root, or `LICENSE.md` inside
the installed UPM package. Separate dependencies retain their own licenses;
the SDK's MIT license does not relicense those products or their linked code.

| Dependency | How it is used | Upstream information |
| --- | --- | --- |
| Unity Editor | Installed separately for authoring and Editor integration | [Unity legal information](https://unity.com/legal) |
| Apple Container | Installed separately to run the native SDK image | [Source and license](https://github.com/apple/container) |
| devkitPro/devkitARM, libctru and citro3d | External compiler image, build tools and linked native runtime libraries | [devkitPro](https://devkitpro.org/), [libctru](https://github.com/devkitPro/libctru), [citro3d](https://github.com/devkitPro/citro3d) |
| Azahar | Installed separately and launched as an external application | [Source and license](https://github.com/azahar-emu/azahar) |

This source repository and its UPM archive do not vendor a Unity engine,
compiler image/toolchain, emulator binary, firmware, keys or commercial game
artwork. The compiler image and applications must be installed independently.

The example creates a cube with Unity's built-in primitive API at setup time.
Its color material, export/build recipe and native renderer are example code;
no external model or texture is included. Native builds use the installed SDK's
default icon and console resources and link its libraries. Those generated ROMs
and dependencies are outside the first-party UPM/source distribution; consult
the notices/licenses supplied with the toolchain when distributing them.

Imported example files become part of the consumer Unity project. Their MIT
notice still applies when copied or adapted. Keep dependency attribution with
any separately distributed material/code that requires it.
