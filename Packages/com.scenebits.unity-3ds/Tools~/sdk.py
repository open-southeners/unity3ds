#!/usr/bin/env python3
"""Project-adapter native builds and isolated macOS Azahar sessions."""
import argparse
import hashlib
import datetime
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
spec = importlib.util.spec_from_file_location('scenebits_3ds_host', TOOLS / 'host.py')
host = importlib.util.module_from_spec(spec)
exec(compile((TOOLS / 'host.py').read_bytes(), str(TOOLS / 'host.py'), 'exec'), host.__dict__)

def staging(project):
    path = (project / 'Library/Scenebits3DS').resolve()
    path.relative_to(project.resolve())
    return path

def adapter_environment(profile):
    env = host.environment()
    env['SCENEBITS_3DS_TOOLS'] = str(TOOLS)
    env['SCENEBITS_3DS_IMAGE'] = host.IMAGE
    return env


def profile_at(path, project):
    p = json.loads(Path(path).read_text())
    if p.get('schemaVersion') != 2:
        raise ValueError('SDK request schema 2 required. Connect a project-owned game adapter; migrate older profile settings with the game integration.')
    if not isinstance(p.get('adapterId'), str) or not p['adapterId'].strip():
        raise ValueError('A project adapter ID is required.')
    if p.get('configuration') not in ('Debug', 'Release'):
        raise ValueError('Choose Debug or Release.')
    if p.get('hardware') != 'New3DS' or p.get('format') != '3dsx':
        raise ValueError('This prototype builds New3DS-first .3dsx files only.')
    if 'nativeBackend' in p:
        raise ValueError('External backend routing is unsupported; keep native sources and tools in the project adapter.')
    if not isinstance(p.get('captureWindow', False), bool):
        raise ValueError('captureWindow must be a boolean.')
    if not isinstance(p.get('adapterConfiguration'), str):
        raise ValueError('Adapter configuration must be a JSON string.')
    options = json.loads(p['adapterConfiguration'])
    if not isinstance(options, dict):
        raise ValueError('Adapter configuration must be a JSON object.')
    project = Path(project).resolve()
    authored = p.get('adapterEntryPoint')
    if not isinstance(authored, str) or Path(authored).is_absolute():
        raise ValueError('Adapter entry point must be a project-relative path.')
    entry = (project / authored).resolve()
    try:
        relative = entry.relative_to(project)
    except ValueError:
        raise ValueError('Adapter entry point must be authored inside the Unity project.') from None
    if entry.suffix != '.py' or not entry.is_file() or not relative.parts or not (relative.parts[0] == 'Native' or (relative.parts[0] == 'Assets' and 'Editor' in relative.parts)):
        raise ValueError('Adapter must be a project-owned .py file under Assets/.../Editor or Native/.')
    digest = hashlib.sha256(entry.read_bytes()).hexdigest()
    if p.get('adapterSourceHash') and p['adapterSourceHash'] != digest:
        raise ValueError('Game adapter changed after request creation; start a fresh build.')
    p['adapterSourceHash'] = digest
    return p


def load_game_adapter(project, profile):
    entry = (project / profile['adapterEntryPoint']).resolve()
    source = entry.read_bytes()
    if hashlib.sha256(source).hexdigest() != profile['adapterSourceHash']:
        raise ValueError('Game adapter changed; start a fresh build.')
    spec = importlib.util.spec_from_file_location('project_adapter_' + profile['adapterSourceHash'][:16], entry)
    module = importlib.util.module_from_spec(spec)
    # Execute the exact fingerprinted source, without writing __pycache__ into
    # authored Unity Assets (or trusting stale timestamp-based bytecode).
    previous = sys.modules.get(spec.name)
    sys.modules[spec.name] = module  # Standard module introspection, e.g. dataclasses.
    try:
        exec(compile(source, str(entry), 'exec'), module.__dict__)
    except Exception:
        if previous is None:
            sys.modules.pop(spec.name, None)
        else:
            sys.modules[spec.name] = previous
        raise
    if getattr(module, 'ADAPTER_API_VERSION', None) != 1 or getattr(module, 'ADAPTER_ID', None) != profile['adapterId']:
        raise ValueError('Game adapter API version or ID does not match the request.')
    if not all(callable(getattr(module, name, None)) for name in ('validate', 'build', 'booted')):
        raise ValueError('Game adapter must implement validate, build and booted.')
    return module


def validate(project, profile):
    checks = []
    def check(label, ok, detail):
        checks.append(dict(label=label, level='ok' if ok else 'error', detail=detail))
    env = adapter_environment(profile)
    import shutil
    check('Host', sys.platform == 'darwin', 'macOS prototype; other hosts are pending.')
    check('Unity project', (project / 'ProjectSettings/ProjectVersion.txt').is_file(), str(project))
    for name in ('container',):
        found = shutil.which(name, path=env['PATH'])
        check(name, bool(found), found or 'Executable missing from developer PATH.')
    adapter = load_game_adapter(project, profile)
    checks.extend(adapter.validate(project, profile, ROOT, env))
    return dict(ready=all(c['level'] != 'error' for c in checks), checks=checks,
                sourceMode='project-adapter', adapterId=profile['adapterId'], sdkImage=host.IMAGE)


def run(command, log, env):
    log.write('Command: ' + json.dumps([str(x) for x in command]) + '\n')
    log.flush()
    subprocess.run([str(x) for x in command], cwd=TOOLS, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)


def build(project, profile, directory, log):
    env = adapter_environment(profile)
    adapter = load_game_adapter(project, profile)
    rom = Path(adapter.build(project, profile, directory, log, ROOT, env, run)).resolve()
    rom.relative_to(directory.resolve())
    if rom.suffix != '.3dsx' or not rom.is_file():
        raise ValueError('Game adapter must produce a .3dsx inside this build directory.')
    return rom


def emulator(rom, directory, status, record, log, capture=False, boot_check=None):
    """Own only the PID started here; never touch an existing Azahar or its user data."""
    if subprocess.run(['pgrep', '-x', 'azahar'], stdout=subprocess.DEVNULL).returncode == 0:
        raise RuntimeError('Azahar is already running. Close it before starting an SDK session.')
    app = Path(os.environ.get('AZAHAR_APP', '/Applications/Azahar.app'))
    if not (app / 'Contents/MacOS/azahar').is_file():
        raise ValueError('Azahar.app not found; set AZAHAR_APP.')
    # Existing XDG directories disable the macOS default-data fallback in FileUtil::SetUserPath.
    data, config, cache = (directory / 'emulator' / p for p in ('data', 'config', 'cache'))
    for path in (data / 'azahar-emu', config / 'azahar-emu', cache / 'azahar-emu'):
        path.mkdir(parents=True)
    ini = config / 'azahar-emu/qt-config.ini'
    ini.write_text('[UI]\nfirstStart=false\nfirstStart\\default=false\nconfirmClose=false\nconfirmClose\\default=false\n'
                   '[System]\nis_new_3ds=true\nis_new_3ds\\default=false\n')
    helper = directory / 'window-helper'
    run(['swiftc', TOOLS / 'azahar-window.swift', '-o', helper], log, host.environment())
    command = ['open', '-n', '-a', str(app), '--stdout', str(directory / 'azahar-stdout.log'),
               '--stderr', str(directory / 'azahar-stdout.log')]
    for key, value in [('XDG_DATA_HOME', data), ('XDG_CONFIG_HOME', config), ('XDG_CACHE_HOME', cache)]:
        command += ['--env', key + '=' + str(value)]
    command += ['--args', '-w', str(rom)]
    subprocess.run(command, check=True)
    pid = None
    def event(action, **extra):
        with (directory / 'session-events.jsonl').open('a') as stream:
            stream.write(json.dumps(dict(event=action, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), **extra)) + '\n')
    try:
        for _ in range(40):
            found = subprocess.run(['pgrep', '-x', 'azahar'], capture_output=True, text=True)
            if found.returncode == 0:
                expected = str(app / 'Contents/MacOS/azahar') + ' -w ' + str(rom)
                for candidate in found.stdout.split():
                    command = subprocess.run(['ps', '-p', candidate, '-o', 'command='], capture_output=True, text=True)
                    if command.stdout.strip() == expected:
                        pid = int(candidate)
                        break
                if pid is not None:
                    break
            time.sleep(.25)
        if pid is None:
            raise RuntimeError('Azahar did not launch.')
        event('started', pid=pid)
        record.update(state='starting-emulator', emulatorPid=pid, rom=str(rom),
                      captureEnabled=capture, framePath=str(directory / 'frame.png') if capture else '', sessionPath=str(directory),
                      emulatorData=str(data / 'azahar-emu'))
        host.write_json(status, record)
        frame, pending = directory / 'frame.png', directory / 'frame.pending.png'
        control = directory / 'control.json'
        last_control = ''
        paused = False
        window = ''
        started = time.monotonic()
        boot_confirmed = False
        while True:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                if not boot_confirmed:
                    raise RuntimeError('Azahar closed before the native viewer booted.') from None
                event('closed')
                break
            if control.exists():
                content = control.read_text()
                if content != last_control:
                    last_control = content
                    action = json.loads(content)['action']
                    if action == 'stop':
                        event('stop')
                        break
                    if action in ('pause', 'resume'):
                        paused = action == 'pause'
                        os.kill(pid, signal.SIGSTOP if paused else signal.SIGCONT)
                        event(action)
                        record['state'] = 'paused' if paused else ('emulating' if boot_confirmed else 'starting-emulator')
                        host.write_json(status, record)
                    if action == 'focus':
                        subprocess.run([str(helper), str(pid), 'focus'], check=True)
                        event('focus')
            # Require a log from this isolated data directory before presenting a live session.
            native_log = data / 'azahar-emu/log/azahar_log.txt'
            text = ''
            if native_log.exists():
                with native_log.open('rb') as stream:
                    stream.seek(max(0, native_log.stat().st_size - 2000000))
                    text = stream.read().decode(errors='replace')
            booted = 'core.cpp:Load' in text and (boot_check(data / 'azahar-emu', record) if boot_check else True)
            if not boot_confirmed and booted:
                boot_confirmed = True
                record['state'] = 'paused' if paused else 'emulating'
                event('boot-confirmed', adapterEvidence=boot_check is not None)
                host.write_json(status, record)
            if not boot_confirmed and not paused and time.monotonic() - started > 45:
                raise RuntimeError('No ROM load in the isolated emulator log. Inspect the session window/logs.')
            if capture and not window:
                window = subprocess.check_output([str(helper), str(pid), 'window'], text=True).strip()
            if capture and window and not paused:
                captured = subprocess.run(['screencapture', '-x', '-o', '-l', window, str(pending)], capture_output=True)
                if captured.returncode == 0 and pending.is_file():
                    pending.replace(frame)
                    if not record.get('capturedFrames'):
                        event('first-frame', window=window)
                    record['capturedFrames'] = record.get('capturedFrames', 0) + 1
                else:
                    record['captureWarning'] = 'Window capture unavailable; check macOS Screen Recording permission.'
                    host.write_json(status, record)
            time.sleep(.5)
    finally:
        if pid:
            try:
                os.kill(pid, signal.SIGCONT)
                os.kill(pid, signal.SIGTERM)
                for _ in range(20):
                    time.sleep(.25)
                    try:
                        os.kill(pid, 0)
                    except ProcessLookupError:
                        break
                else:
                    os.kill(pid, signal.SIGKILL)
                    event('forced-exit', pid=pid)
                event('terminated', pid=pid)
            except ProcessLookupError:
                pass


def worker(project, profile_path, status, operation):
    directory = status.parent
    record = json.loads(status.read_text())
    with (directory / 'job.log').open('a', buffering=1) as log:
        try:
            profile = profile_at(profile_path, project)
            report = validate(project, profile)
            host.write_json(directory / 'validation.json', report)
            if not report['ready']:
                raise ValueError('Profile validation failed; see validation.json.')
            record.update(state='building')
            host.write_json(status, record)
            rom = build(project, profile, directory, log)
            rom = host.publish(rom, project, directory)
            record.update(rom=str(rom), sourceId=json.loads((rom.parent / 'binary-manifest.json').read_text())['sourceId'])
            host.write_json(status, record)
            control = directory / 'control.json'
            cancelled = control.exists() and json.loads(control.read_text()).get('action') == 'stop'
            if operation == 'build-run' and not cancelled:
                adapter = load_game_adapter(project, profile)
                emulator(rom, directory, status, record, log, capture=profile.get('captureWindow', False),
                         boot_check=lambda user, state: adapter.booted(user, state, profile))
            record.update(state='cancelled' if cancelled else 'succeeded', exitCode=0)
        except Exception as error:
            record.update(state='failed', exitCode=1, error=str(error))
            log.write(str(error) + '\n')
        record['finishedUtc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        host.write_json(status, record)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['validate', 'start', 'worker', 'control'])
    parser.add_argument('--project', type=Path)
    parser.add_argument('--profile', type=Path)
    parser.add_argument('--operation', choices=['build', 'build-run'], default='build')
    parser.add_argument('--status', type=Path)
    parser.add_argument('--lock-fd', type=int)
    parser.add_argument('--control', choices=['stop', 'pause', 'resume', 'focus'])
    args = parser.parse_args()
    if args.action == 'control':
        directory = args.status.resolve().parent
        directory.relative_to(staging(args.project.resolve()) / 'jobs')
        if args.control is None:
            parser.error('--control required')
        host.write_json(directory / 'control.json', dict(action=args.control, nonce=uuid.uuid4().hex))
        result = dict(requested=args.control)
    elif args.action == 'worker':
        with os.fdopen(args.lock_fd, 'a'):
            worker(args.project.resolve(), args.profile, args.status, args.operation)
        return
    else:
        project = args.project.resolve()
        profile = profile_at(args.profile, project)
        result = validate(project, profile)
        if args.action == 'start':
            if not result['ready']:
                raise ValueError(json.dumps(result))
            with host.lock_at(staging(project)) as lock:
                directory = staging(project) / 'jobs' / (datetime.datetime.now().strftime('%Y%m%d-%H%M%S-') + uuid.uuid4().hex[:8])
                directory.mkdir(parents=True)
                frozen = directory / 'profile.json'
                host.write_json(frozen, profile)
                status = directory / 'status.json'
                result = dict(state='queued', operation=args.operation, exitCode=-1, sourceMode='project-adapter', adapterId=profile['adapterId'],
                              logPath=str(directory / 'job.log'), statusPath=str(status), sessionPath=str(directory))
                host.write_json(status, result)
                host.write_json(staging(project) / 'latest.json', result)
                files = [ROOT / 'package.json', *sorted(TOOLS.glob('*')), *sorted((ROOT / 'Editor').rglob('*'))]
                host.write_json(directory / 'sdk-provenance.json', dict(packageVersion=json.loads((ROOT / 'package.json').read_text())['version'],
                    sdkImage=host.IMAGE, files={str(p.relative_to(ROOT)): host.digest(p) for p in files if p.is_file()}))
                with (directory / 'supervisor.log').open('a') as output:
                    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), 'worker', '--project', str(project),
                                      '--profile', str(frozen), '--status', str(status), '--operation', args.operation,
                                      '--lock-fd', str(lock.fileno())], stdout=output, stderr=subprocess.STDOUT,
                                     start_new_session=True, pass_fds=(lock.fileno(),), env=host.environment())
                lock.close()
    print(json.dumps(result))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        print(json.dumps(dict(error=str(error))))
        sys.exit(1)
