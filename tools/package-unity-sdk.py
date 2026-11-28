#!/usr/bin/env python3
"""Create a deterministic local UPM archive; never publish or contact a registry."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'Packages/com.opensoutheners.unity-3ds'


def package(source, output):
    metadata = json.loads((source / 'package.json').read_text())
    output.mkdir(parents=True, exist_ok=True)
    archive = output / (metadata['name'] + '-' + metadata['version'] + '.tgz')
    manifest = {}
    with archive.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as compressed, tarfile.open(fileobj=compressed, mode='w|', format=tarfile.USTAR_FORMAT) as tar:
        for path in sorted(source.rglob('*')):
            relative = path.relative_to(source)
            if path.is_symlink():
                raise ValueError('Package must not contain symlinks: ' + str(relative))
            if any(p in ('__pycache__', '.DS_Store', '.git') for p in relative.parts) or path.suffix == '.pyc':
                raise ValueError('Remove generated/private files before packaging: ' + str(relative))
            if not path.is_file():
                continue
            data = path.read_bytes()
            info = tarfile.TarInfo('package/' + relative.as_posix())
            info.size, info.mode, info.mtime = len(data), 0o644, 0
            tar.addfile(info, io.BytesIO(data))
            manifest[relative.as_posix()] = hashlib.sha256(data).hexdigest()
    report = dict(name=metadata['name'], version=metadata['version'], archive=archive.name,
                  sha256=hashlib.sha256(archive.read_bytes()).hexdigest(), files=manifest)
    archive.with_suffix('.manifest.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=PACKAGE)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/upm')
    args = parser.parse_args()
    print(json.dumps(package(args.source.resolve(), args.output.resolve())))
