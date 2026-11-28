#!/usr/bin/env python3
"""SDK policy checks: reject unsupported profiles, fail closed and preserve provenance."""
import importlib.util
import json
from pathlib import Path
import tempfile
import signal
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('sdk', ROOT / 'Packages/com.opensoutheners.unity-3ds/Tools~/sdk.py')
sdk = importlib.util.module_from_spec(spec)
exec(compile(Path(spec.origin).read_bytes(), spec.origin, 'exec'), sdk.__dict__)


class Profiles(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='SDK profile spaces ')
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.path = self.directory / 'profile.json'
        self.entry = self.directory / 'Assets/Editor/adapter.py'
        self.entry.parent.mkdir(parents=True)
        self.entry.write_text('''from pathlib import Path
import json
ADAPTER_API_VERSION = 1
ADAPTER_ID = "test.project"
def validate(project, profile, sdk_root, env): return []
def booted(user_data, state, profile): return True
def build(project, profile, directory, log, sdk_root, env, run):
    run(["project-export", project, profile["adapterConfiguration"]], log, env)
    rom = directory / "binary/test.3dsx"
    rom.parent.mkdir(parents=True, exist_ok=True)
    rom.write_bytes(b"test ROM")
    (rom.parent / "binary-manifest.json").write_text(json.dumps(dict(sourceId="test-source")))
    return rom
''')
        self.profile = dict(schemaVersion=2, adapterId='test.project', configuration='Debug',
                            hardware='New3DS', format='3dsx', adapterEntryPoint='Assets/Editor/adapter.py',
                            adapterConfiguration='{"editableValue":17}')

    def read(self):
        self.path.write_text(json.dumps(self.profile))
        return sdk.profile_at(self.path, self.directory)

    def test_unknown_adapter_format_hardware_and_configuration_are_rejected(self):
        validated = self.read()
        self.assertEqual(64, len(validated.pop('adapterSourceHash')))
        self.assertEqual(self.profile, validated)
        for key, value in [('schemaVersion', 1), ('adapterId', ''), ('format', 'cia'),
                           ('hardware', 'Old3DS'), ('configuration', '-O2;touch bad'), ('adapterEntryPoint', '../outside.py'), ('captureWindow', 'false'), ('adapterConfiguration', '[]')]:
            original = self.profile.get(key)
            self.profile[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.read()
            self.profile[key] = original
            if original is None:
                self.profile.pop(key)

    def test_build_delegates_to_project_adapter_with_frozen_options(self):
        with patch.object(sdk, 'run') as run:
            rom = sdk.build(self.directory, self.read(), self.directory, None)
        commands = [c.args[0] for c in run.call_args_list]
        self.assertEqual([['project-export', self.directory, '{"editableValue":17}']], commands)
        self.assertEqual((self.directory / 'binary/test.3dsx').resolve(), rom)

    def test_adapter_changes_invalidate_frozen_request(self):
        profile = self.read()
        self.entry.write_text(self.entry.read_text() + '\n# changed\n')
        with self.assertRaisesRegex(ValueError, 'changed'):
            sdk.load_game_adapter(self.directory, profile)

    def test_external_backend_routing_is_rejected(self):
        self.profile['nativeBackend'] = str(self.directory)
        with self.assertRaisesRegex(ValueError, 'External backend routing'):
            self.read()

    def test_adapter_id_and_api_are_checked(self):
        profile = self.read()
        profile['adapterId'] = 'other.project'
        with self.assertRaisesRegex(ValueError, 'API version or ID'):
            sdk.load_game_adapter(self.directory, profile)

    def test_adapter_validation_does_not_write_bytecode_into_assets(self):
        before = sorted(str(p.relative_to(self.directory)) for p in self.directory.rglob('*'))
        sdk.load_game_adapter(self.directory, self.read())
        after = sorted(str(p.relative_to(self.directory)) for p in self.directory.rglob('*'))
        # read() writes only the explicit request file, outside Assets.
        self.assertEqual([p for p in before if p.startswith('Assets')], [p for p in after if p.startswith('Assets')])
        self.assertFalse((self.entry.parent / '__pycache__').exists())

    def test_adapter_supports_normal_module_introspection_without_bytecode(self):
        self.entry.write_text(self.entry.read_text() + '\nfrom dataclasses import dataclass\n@dataclass\nclass Options:\n    value: int = 17\n')
        adapter = sdk.load_game_adapter(self.directory, self.read())
        self.assertEqual(17, adapter.Options().value)
        self.assertFalse((self.entry.parent / '__pycache__').exists())

    def test_validation_failure_does_not_build_or_launch(self):
        self.read()
        status = self.directory / 'status.json'
        status.write_text(json.dumps(dict(state='queued')))
        with patch.object(sdk, 'validate', return_value=dict(ready=False)), patch.object(sdk, 'build') as build, patch.object(sdk, 'emulator') as emulator:
            sdk.worker(self.directory, self.path, status, 'build-run')
        record = json.loads(status.read_text())
        self.assertEqual('failed', record['state'])
        build.assert_not_called()
        emulator.assert_not_called()

    def test_running_emulator_is_never_reused_or_killed(self):
        with patch.object(sdk.subprocess, 'run') as run:
            run.return_value.returncode = 0
            with self.assertRaisesRegex(RuntimeError, 'already running'):
                sdk.emulator(Path('/test.3dsx'), self.directory, None, {}, None)
        self.assertEqual(1, run.call_count)
        self.assertEqual(['pgrep', '-x', 'azahar'], run.call_args.args[0])

    def test_reload_cancellation_prevents_a_late_emulator_launch(self):
        self.read()
        status = self.directory / 'status.json'
        status.write_text(json.dumps(dict(state='queued')))
        (self.directory / 'control.json').write_text(json.dumps(dict(action='stop')))
        (self.directory / 'binary-manifest.json').write_text(json.dumps(dict(sourceId='test')))
        with patch.object(sdk, 'validate', return_value=dict(ready=True)), patch.object(sdk, 'build', return_value=self.directory / 'test.3dsx'), patch.object(sdk.host, 'publish', side_effect=lambda rom, *_: rom), patch.object(sdk, 'emulator') as emulator:
            sdk.worker(self.directory, self.path, status, 'build-run')
        self.assertEqual('cancelled', json.loads(status.read_text())['state'])
        emulator.assert_not_called()

    def session(self, capture=False, close=False):
        """Exercise the real loop with fake OS commands; no GUI or permission needed."""
        app = self.directory / 'Azahar.app'
        binary = app / 'Contents/MacOS/azahar'
        binary.parent.mkdir(parents=True)
        binary.touch()
        rom = self.directory / 'unique ROM.3dsx'
        status, record = self.directory / 'status.json', {}
        terminated = False
        pgrep_calls = 0
        def command(args, **kwargs):
            nonlocal pgrep_calls
            if args[0] == 'pgrep':
                pgrep_calls += 1
                return SimpleNamespace(returncode=1 if pgrep_calls == 1 else 0, stdout='123\n')
            if args[0] == 'ps':
                return SimpleNamespace(returncode=0, stdout=str(binary) + ' -w ' + str(rom) + '\n')
            if args[0] == 'open':
                data = self.directory / 'emulator/data/azahar-emu'
                (data / 'log').mkdir()
                (data / 'log/azahar_log.txt').write_text('core.cpp:Load')
                telemetry = data / 'sdmc/3ds/unity3ds-prefab-sample'
                telemetry.mkdir(parents=True)
                (telemetry / 'us1-test.csv').write_text('native telemetry\n')
            if args[0] == 'screencapture':
                Path(args[-1]).write_bytes(b'fake PNG')
            return SimpleNamespace(returncode=0, stdout='')
        def kill(pid, sig):
            nonlocal terminated
            self.assertEqual(123, pid)
            if terminated:
                raise ProcessLookupError()
            if sig == signal.SIGTERM:
                terminated = True
        def sleep(seconds):
            nonlocal terminated
            if seconds == .5:
                if close:
                    terminated = True
                else:
                    sdk.host.write_json(self.directory / 'control.json', dict(action='stop'))
        with patch.dict(sdk.os.environ, AZAHAR_APP=str(app)), patch.object(sdk, 'run'), patch.object(sdk.subprocess, 'run', side_effect=command) as calls, patch.object(sdk.subprocess, 'check_output', return_value='44') as window, patch.object(sdk.os, 'kill', side_effect=kill), patch.object(sdk.time, 'sleep', side_effect=sleep):
            sdk.emulator(rom, self.directory, status, record, None, capture=capture)
        return record, [call.args[0] for call in calls.call_args_list], window

    def test_native_window_default_never_enumerates_or_captures_windows(self):
        record, commands, window = self.session()
        self.assertFalse(record['captureEnabled'])
        self.assertEqual('', record['framePath'])
        self.assertNotIn('screencapture', [c[0] for c in commands])
        self.assertNotIn('-g', next(c for c in commands if c[0] == 'open'))
        window.assert_not_called()
        self.assertFalse((self.directory / 'frame.png').exists())

    def test_capture_requires_explicit_opt_in(self):
        record, commands, window = self.session(capture=True)
        self.assertTrue(record['captureEnabled'])
        self.assertEqual(1, record['capturedFrames'])
        self.assertIn('screencapture', [c[0] for c in commands])
        window.assert_called_once()

    def test_normal_emulator_exit_after_boot_is_a_clean_session_end(self):
        self.session(close=True)
        events = [json.loads(line)['event'] for line in (self.directory / 'session-events.jsonl').read_text().splitlines()]
        self.assertIn('boot-confirmed', events)
        self.assertIn('closed', events)


if __name__ == '__main__':
    unittest.main()
