# Packaging and release

`make test` runs dependency-free host checks. `make package` creates a deterministic
UPM archive and SHA-256/per-file manifest under `build/upm/`. It neither contacts
a registry nor publishes anything. Packaging explicitly includes package files
only, not repository tests, CI, build output, logs or Git history.

Before a release, update package version and changelog, run host checks, install
the archive in a fresh Unity project and validate the imported sample. Native
changes need a clean ARM build, inspected emulator smoke and retained ELF/map.
Document hardware evidence separately. Never claim other Editors/hosts work from
the host-only CI result.

The root and package MIT license/notices must agree. Keep source/example content
generic, avoid machine-specific paths and include no linked tools, firmware or
generated ROMs in the UPM archive. Preserve stable `.meta` GUIDs when updating.

After separately authorized GitHub publication, use a version tag matching the
package version (for example `v0.6.0`) for Git dependencies. A GitHub source archive
is not the UPM tarball: attach the generated package tarball and manifest as
separate release artifacts if that publication is authorized. The repository
has no automatic release workflow, credentials, remote or assumed GitHub owner.
