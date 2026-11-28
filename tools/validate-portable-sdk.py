#!/usr/bin/env python3
"""Reproduce local UPM import + independent prefab/ARM/emulator verification.

Creates a NEW isolated project only. Requires Unity 6000.6.9f1 and the installed
macOS toolchain. Does not publish, copy player data or open the real game.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--editor', type=Path, default=Path('/Applications/Unity/Hub/Editor/6000.6.9f1/Unity.app/Contents/MacOS/Unity'))
    args = parser.parse_args()
    project = args.project.resolve()
    if project.exists():
        parser.error('Use a new isolated directory; existing projects are never overwritten.')
    spec = importlib.util.spec_from_file_location('pack', ROOT / 'tools/package-unity-sdk.py')
    pack = importlib.util.module_from_spec(spec)
    exec(compile(Path(spec.origin).read_bytes(), spec.origin, 'exec'), pack.__dict__)
    report = pack.package(pack.PACKAGE, ROOT / 'build/upm')
    for folder in ('Assets/Editor', 'Packages', 'ProjectSettings'):
        (project / folder).mkdir(parents=True, exist_ok=True)
    archive = ROOT / 'build/upm' / report['archive']
    shutil.copy2(archive, project / 'Packages' / archive.name)
    (project / 'Packages/manifest.json').write_text(json.dumps(dict(dependencies={report['name']: 'file:' + archive.name})))
    (project / 'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 6000.6.9f1\nm_EditorVersionWithRevision: 6000.6.9f1 (8c45277fb9c5)\n')
    (project / 'package-artifact.json').write_text(json.dumps(report, indent=2) + '\n')
    for stage in ('ImportValidation', 'PortableValidation'):
        shutil.copy2(ROOT / 'tests/unity-sdk' / (stage + '.cs'), project / 'Assets/Editor')
        subprocess.run([str(args.editor), '-batchmode', '-nographics', '-projectPath', str(project),
                        '-executeMethod', stage + '.Run', '-logFile', str(project / (stage + '.log'))], check=True)
    result = json.loads((project / 'portable-validation.json').read_text())
    if not result['passed']:
        raise RuntimeError(result['error'])
    print(json.dumps(dict(project=str(project), validation=str(project / 'portable-validation.json'),
                          baselineRom=result['baselineRom'], editedRom=result['editedRom']), indent=2))


if __name__ == '__main__':
    main()
