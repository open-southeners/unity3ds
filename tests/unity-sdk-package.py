#!/usr/bin/env python3
"""Portable package and retained-artifact contracts; no ARM/GUI claims."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'Packages/com.opensoutheners.unity-3ds'


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module


class Package(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='Independent SDK spaces ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.host = load(PACKAGE / 'Tools~/host.py')

    def test_archive_is_reproducible_and_broker_runs_after_relocation(self):
        packer = load(ROOT / 'tools/package-unity-sdk.py')
        first = packer.package(PACKAGE, self.root / 'first')
        second = packer.package(PACKAGE, self.root / 'second')
        self.assertEqual(first['sha256'], second['sha256'])
        with tarfile.open(self.root / 'first' / first['archive']) as tar:
            tar.extractall(self.root / 'relocated', filter='data')
        installed = self.root / 'relocated/package'
        self.assertEqual('MIT', json.loads((installed / 'package.json').read_text())['license'])
        self.assertEqual((ROOT / 'LICENSE').read_bytes(), (installed / 'LICENSE.md').read_bytes())
        before = {p: self.host.digest(p) for p in installed.rglob('*') if p.is_file()}
        result = subprocess.run([sys.executable, str(installed / 'Tools~/sdk.py'), '--help'], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(before, {p: self.host.digest(p) for p in installed.rglob('*') if p.is_file()})
        sample = installed / 'Samples~/Native Prefab/Editor/adapter.py'
        self.assertTrue(sample.is_file())
        self.assertFalse((installed / '.git').exists())
        self.assertFalse((installed / 'tests').exists())
        self.assertFalse((installed / 'build').exists())

    def artifacts(self):
        job = self.root / 'Library/Unity3DS/jobs/run-id'
        binary = job / 'binary'
        binary.mkdir(parents=True)
        for suffix in ('.elf', '.map', '.3dsx'):
            (binary / ('sample' + suffix)).write_text('exact artifact ' + suffix)
        (binary / 'binary-manifest.json').write_text(json.dumps(dict(sourceId='source-id')))
        (job / 'profile.json').write_text('{"adapterConfiguration":"frozen"}')
        return job, binary / 'sample.3dsx'

    def test_published_bundle_survives_disposable_staging_removal(self):
        job, rom = self.artifacts()
        result = self.host.publish(rom, self.root, job)
        expected = rom.read_bytes()
        shutil.rmtree(job)
        self.assertEqual(expected, result.read_bytes())
        manifest = json.loads((result.parent / 'binary-manifest.json').read_text())
        self.assertEqual(self.host.digest(result), manifest['artifacts']['sample.3dsx']['sha256'])
        self.assertTrue(result.with_suffix('.elf').is_file())
        self.assertTrue(result.with_suffix('.map').is_file())
        self.assertTrue((result.parent / 'profile.json').is_file())

    def test_missing_symbols_and_incorrect_manifest_are_rejected(self):
        job, rom = self.artifacts()
        rom.with_suffix('.map').unlink()
        with self.assertRaisesRegex(ValueError, 'exact .map'):
            self.host.publish(rom, self.root, job)
        rom.with_suffix('.map').touch()
        (rom.parent / 'binary-manifest.json').write_text(json.dumps(dict(sourceId='source', artifacts={'sample.3dsx': {'bytes': 1, 'sha256': 'wrong'}})))
        with self.assertRaisesRegex(ValueError, 'differs'):
            self.host.publish(rom, self.root, job)
        self.assertFalse((self.root / 'Builds/3DS/run-id').exists())

    def test_sample_rejects_invalid_geometry_before_native_compile(self):
        adapter = load(PACKAGE / 'Samples~/Native Prefab/Editor/adapter.py')
        value = dict(schemaVersion=1, degreesPerSecond=25, vertices=[0., 0., 0., 1., .5, .2] * 3)
        profile = dict(adapterConfiguration=json.dumps(value))
        self.assertEqual(value, adapter.options(profile))
        for corrupt in ([float('nan')] * 18, [3.] * 18, [0.] * 17, [0.] * (257*18), [True] * 18):
            profile['adapterConfiguration'] = json.dumps(dict(value, vertices=corrupt))
            with self.assertRaises(ValueError):
                adapter.options(profile)


if __name__ == '__main__':
    unittest.main()
