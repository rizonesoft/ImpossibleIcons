"""Build or verify the pinned Icons pack."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import pack_inputs
from icon_quality import hashes
from PIL import Image

import contract

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_bytes())


def name(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9_-]+', value):
        raise ValueError(f'invalid asset name {value!r}')
    return value


STATUSES = ('draft', 'generated', 'hand-authored')


def drawing(root, path):
    return {'source': path.relative_to(root).as_posix(), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def icon_key(path):
    prefix = 'app_' if path.parent.name == 'apps' else ''
    return prefix + name(path.name.split('.')[0])


def inventory(root, sizes, errors=None, *, status=None):
    fingerprints = hashes(root)

    def report(message):
        if errors is None:
            raise ValueError(message)
        errors.append(message)

    def verify(file, digest):
        base = root / ('icons/color' if file.suffix == '.png' else 'icons')
        if fingerprints.pop(file.relative_to(base).as_posix(), None) != digest:
            report(f'fingerprint: missing or stale {file.relative_to(root)}')

    metadata = read(root / 'icons/status.json') if status is None else status.copy()
    if not isinstance(metadata, dict):
        raise TypeError('icons/status.json must map icon names to status records')
    for catalog in ('apps', 'system-icons'):
        approved = read(root / f'design/{catalog}.json')['files']
        for source in approved:
            if not (root / source).is_file():
                raise ValueError(f'missing approved icon {icon_key(Path(source))} at {source}')
    seen = set()
    for folder in ('src', 'apps'):
        sources = set((root / 'icons' / folder).glob('*'))
        for source in sources:
            if not source.is_file() or source.suffix != '.svg':
                raise ValueError(f'unexpected icon source: {source}')
        for path in sorted(sources):
            if '.' in path.stem:
                continue
            key = icon_key(path)
            if path.stem in seen:
                raise ValueError(f'{path}: duplicate PNG name')
            seen.add(path.stem)
            meta = metadata.pop(key, None)
            if not isinstance(meta, dict) or meta.get('status') not in STATUSES:
                raise ValueError(f'{key}: missing or invalid icon status')
            pack_inputs.category(key, meta)
            requests = meta.get('requested_by')
            if not isinstance(requests, list) or not all(isinstance(r, str) and r.strip() for r in requests):
                raise ValueError(f'{key}: invalid requested_by')
            main = drawing(root, path)
            verify(path, main['sha256'])
            sources.remove(path)
            variants = {}
            for size in ('16', '24'):
                variant = path.with_suffix(f'.{size}.svg')
                variants[size] = drawing(root, variant)
                verify(variant, variants[size]['sha256'])
                sources.remove(variant)
            twenty = path.with_suffix('.20.svg')
            if twenty in sources:  # checked like the others, and not named: the contract asks for no 20 pixels
                verify(twenty, drawing(root, twenty)['sha256'])
                sources.remove(twenty)
            for size in pack_inputs.SIZES:  # all that are shipped; the manifest names those of the contract
                png = root / 'icons/color' / str(size) / (path.stem + '.png')
                verify(png, hashlib.sha256(png.read_bytes()).hexdigest())
                with Image.open(png) as image:
                    if image.format != 'PNG' or image.size != (size, size):
                        raise ValueError(f'{png}: expected {size}px PNG')
                    image.load()
            yield dict(kind='icon', name=key, status=meta['status'], requested_by=requests,
                       sizes=sizes, variants=variants, **main)
        for orphan in sorted(sources):
            report(f'orphan icon drawing: {orphan.relative_to(root)}')
    if metadata or not seen:
        raise ValueError(f'icons/status.json: unmatched icons {sorted(metadata)}')

    for orphan in sorted(fingerprints):
        report(f'orphan fingerprint: {orphan}')


def outputs(root, *, errors=None, snapshot=None, status=None):
    # Match git archive release verification before following any input path.
    for folder in pack_inputs.DIRECTORIES:
        for path in (root / folder, *(root / folder).rglob('*')):
            if path.is_symlink():
                raise ValueError(f'{path}: linked pack path')
    for file in pack_inputs.FILES:
        if (root / file).is_symlink():
            raise ValueError(f'{file}: linked pack path')
    try:
        spec, pin = snapshot if snapshot is not None else contract.load(root)
    except contract.ContractError as error:
        raise ValueError(str(error)) from error
    assets = sorted(inventory(root, spec['sizes'], errors, status=status),
                    key=lambda a: (a['kind'], a['name'], a['source']))
    manifest = {'schema': 1, 'contract': pin['commit'], 'assets': assets}
    return {root / 'pack/manifest.json': (json.dumps(manifest, sort_keys=True, indent=2) + '\n').encode()}


def publish(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.close()
            temp.chmod(0o644)
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    if path.read_bytes() != data:
        raise OSError(f'{path}: write verification failed')


def pack(root, build=False, *, snapshot=None):
    if build:
        from render import render_lock
        with render_lock(root):
            return _pack(root, build, snapshot)
    return _pack(root, build, snapshot)


def _pack(root, build, snapshot):
    errors = []
    try:
        files = outputs(root, errors=None if build else errors, snapshot=snapshot)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        if errors:
            raise ValueError('\n'.join([*errors, str(exc)])) from exc
        raise
    for path in files:
        if path.resolve() != path:
            raise ValueError(f'{path}: linked output path')
    for path, data in files.items():
        if not path.exists() or path.read_bytes() != data:
            if not build:
                errors.append(f'{path.relative_to(root)}: missing or stale, run python3 tools/pack.py build')
            else:
                publish(path, data)
    if errors:
        raise ValueError('\n'.join(errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['build', 'check'])
    args = parser.parse_args()
    try:
        pack(ROOT, args.command == 'build')
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'pack: {error}\n')
    print('OS pack verified')
