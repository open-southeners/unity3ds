"""Imported sample project policy. Never edits the installed SDK/package."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys

ADAPTER_API_VERSION = 1
ADAPTER_ID = 'com.scenebits.sample.prefab'


def options(profile):
    value = json.loads(profile['adapterConfiguration'])
    vertices = value.get('vertices')
    speed = value.get('degreesPerSecond')
    if value.get('schemaVersion') != 1 or not isinstance(vertices, list) or not 18 <= len(vertices) <= 256 * 18 or len(vertices) % 18:
        raise ValueError('Sample requires schema 1 and 1–256 triangle-list XYZRGB triangles.')
    if type(speed) not in (float, int) or not math.isfinite(speed) or not 0 <= speed <= 90:
        raise ValueError('Sample rotation speed must be finite and between 0 and 90.')
    for offset, number in enumerate(vertices):
        if type(number) not in (float, int) or not math.isfinite(number):
            raise ValueError('Non-finite/non-numeric sample vertex.')
        if offset % 6 < 3 and abs(number) > 2 or offset % 6 >= 3 and not 0 <= number <= 1:
            raise ValueError('Sample XYZ must be within ±2, RGB within 0–1.')
    return value


def validate(project, profile, sdk_root, env):
    options(profile)
    tools = Path(env['SCENEBITS_3DS_TOOLS'])
    if not (tools / 'build-native.py').is_file():
        raise ValueError('Installed SDK is missing Tools~/build-native.py.')
    native = Path(__file__).parent / 'Native'
    for name in ('Makefile', 'main.cpp', 'vshader.v.pica'):
        if not (native / name).is_file():
            raise ValueError('Reimport the Native Prefab sample; missing ' + name)
    return [dict(label='Prefab snapshot', level='ok', detail='1–256 opaque unlit triangles; native sample, no gameplay scripts or audio.')]


def build(project, profile, directory, log, sdk_root, env, run):
    value = options(profile)
    native = Path(__file__).parent / 'Native'
    inputs = {name: (native / name).read_bytes() for name in ('Makefile', 'main.cpp', 'vshader.v.pica')}
    source = hashlib.sha256()
    source.update(profile['adapterConfiguration'].encode())
    source.update(profile['adapterSourceHash'].encode())
    source.update(env['SCENEBITS_3DS_IMAGE'].encode())
    source.update(profile['configuration'].encode())
    for name, data in sorted(inputs.items()):
        source.update(name.encode())
        source.update(data)
    source_id = source.hexdigest()
    work = directory / 'native'
    work.mkdir()
    for name, data in inputs.items():
        (work / name).write_bytes(data)
    (work / 'romfs').mkdir()
    (work / 'romfs/source-id.txt').write_text(source_id + '\n')
    vertices = value['vertices']
    rows = ['{' + ','.join(format(float(n), '.9g') + ('f' if '.' in format(float(n), '.9g') or 'e' in format(float(n), '.9g') else '.0f') for n in vertices[i:i+6]) + '}'
            for i in range(0, len(vertices), 6)]
    header = '#pragma once\nstruct Vertex { float x,y,z,r,g,b; };\n'
    header += 'static const Vertex authored[] = {\n' + ',\n'.join(rows) + '\n};\n'
    header += 'static constexpr float rotationSpeed = ' + str(float(value['degreesPerSecond'])) + 'f;\n'
    (work / 'content.h').write_text(header)
    (directory / 'export.json').write_text(json.dumps(dict(sourceId=source_id, triangleCount=len(vertices)//18, snapshot=value), indent=2) + '\n')
    run([sys.executable, Path(env['SCENEBITS_3DS_TOOLS']) / 'build-native.py', '--directory', work,
         '--configuration', profile['configuration'], '--image', env['SCENEBITS_3DS_IMAGE']], log, env)
    binary = directory / 'binary'
    binary.mkdir()
    for suffix in ('.3dsx', '.elf', '.map', '.smdh'):
        shutil.copy2(work / ('sample' + suffix), binary)
    shutil.copy2(directory / 'export.json', binary)
    manifest = dict(sourceId=source_id, adapterId=ADAPTER_ID, sdkImage=env['SCENEBITS_3DS_IMAGE'],
                    configuration=profile['configuration'], triangleCount=len(vertices)//18,
                    nativeSources={name: hashlib.sha256(data).hexdigest() for name, data in inputs.items()})
    (binary / 'binary-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return binary / 'sample.3dsx'


def booted(user_data, state, profile):
    path = user_data / 'sdmc/3ds/scenebits-prefab-sample/session.csv'
    return path.is_file() and state['sourceId'] in path.read_text() and '\n' in path.read_text()
