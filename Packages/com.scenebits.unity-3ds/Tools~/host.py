"""Shared macOS host helpers. No game or external checkout dependencies."""
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil

IMAGE = 'docker.io/devkitpro/devkitarm:20260610'


def environment():
    env = os.environ.copy()
    paths = env.get('PATH', '').split(os.pathsep)
    paths += [
              '/opt/homebrew/bin', '/usr/local/bin', '/usr/bin', '/bin', '/usr/sbin', '/sbin']
    env['PATH'] = os.pathsep.join(dict.fromkeys(p for p in paths if p))
    return env


def write_json(path, value):
    path = Path(path)
    temporary = path.with_suffix('.pending.json')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


@contextlib.contextmanager
def lock_at(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / 'backend.lock').open('a') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('Another 3DS build owns this project/backend. Wait for its result.') from None
        try:
            yield handle
        finally:
            if not handle.closed:
                fcntl.flock(handle, fcntl.LOCK_UN)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def publish(rom, project, job):
    """Retain a verified artifact set atomically, outside disposable Library/."""
    manifest = json.loads((rom.parent / 'binary-manifest.json').read_text())
    if not isinstance(manifest.get('sourceId'), str) or not manifest['sourceId']:
        raise ValueError('Binary manifest requires a sourceId.')
    for suffix in ('.elf', '.map'):
        if not rom.with_suffix(suffix).is_file():
            raise ValueError('Retain the exact ' + suffix + ' beside the ROM.')
    destination = project / 'Builds/3DS' / job.name
    destination.resolve().relative_to(project.resolve())
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = destination.with_name(destination.name + '.pending')
    if destination.exists() or staging.exists():
        raise ValueError('Artifact destination already exists: ' + str(destination))
    # Symlinks could silently copy external authored files into a distribution.
    if any(p.is_symlink() for p in rom.parent.rglob('*')):
        raise ValueError('Native artifact directory must not contain symlinks.')
    shutil.copytree(rom.parent, staging)
    artifacts = {str(p.relative_to(staging)): dict(bytes=p.stat().st_size, sha256=digest(p)) for p in staging.rglob('*')
                 if p.is_file() and p.name != 'binary-manifest.json'}
    for name, expected in manifest.get('artifacts', {}).items():
        if name not in artifacts or expected != artifacts[name]:
            shutil.rmtree(staging)
            raise ValueError('Artifact differs from the adapter manifest: ' + name)
    manifest['artifacts'] = artifacts
    write_json(staging / 'binary-manifest.json', manifest)
    # Keep the exact frozen request and validation with the distributable artifacts.
    for name in ('profile.json', 'validation.json', 'sdk-provenance.json'):
        if (job / name).is_file():
            shutil.copy2(job / name, staging / name)
    staging.rename(destination)
    return destination / rom.name
