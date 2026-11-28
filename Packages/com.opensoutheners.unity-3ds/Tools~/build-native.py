#!/usr/bin/env python3
"""Build a staged native Makefile through the pinned Apple Container SDK."""
import argparse
import os
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--image', default='docker.io/devkitpro/devkitarm:20260610')
    parser.add_argument('--configuration', choices=('Debug', 'Release'), required=True)
    args = parser.parse_args()
    directory = args.directory.resolve(strict=True)
    if not (directory / 'Makefile').is_file() or ':' in str(directory):
        parser.error('Stage a native Makefile in a directory without colons.')
    subprocess.run(['container', 'system', 'status'], check=True)
    # Only generated staging is mounted, never the authored project or package.
    subprocess.run(['container', 'run', '--rm', '--arch', 'arm64', '--cpus', '4', '--memory', '4G',
                    '--volume', str(directory) + ':/work', '--workdir', '/work',
                    '--entrypoint', '/bin/sh', args.image, '-c', 'exec "$@"', '3ds-sdk',
                    'make', '-j2', 'CONFIGURATION=' + args.configuration], check=True,
                   env=dict(os.environ, MAKEFLAGS='', MFLAGS=''))


if __name__ == '__main__':
    main()
