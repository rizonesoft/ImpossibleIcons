"""The complete schema 1 pack, read independently from the staged archive."""
import hashlib
import io
import json
import sys
import tarfile

import pytest
from gitfixtures import git
from PIL import Image
from test_os_pack import ROOT, read, run
from test_os_pack import small as pack_fixture

from tools.pack_inputs import SIZES

small = pack_fixture

MANIFEST = 'pack/manifest.json'


def archive(root, dest):
    tree = git(root, 'write-tree').strip()
    data = run(root, 'git', 'archive', tree, MANIFEST, 'icons', 'contract', 'design/apps.json', 'design/system-icons.json')
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter='data')
    return read(dest / MANIFEST)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_inventory(tmp_path):
    m = archive(ROOT, tmp_path)
    assert m['contract'] == read(tmp_path / 'contract/source.json')['commit']
    assert (tmp_path / MANIFEST).read_bytes() == (json.dumps(m, indent=2, sort_keys=True) + '\n').encode()
    assets = m['assets']
    assert assets == sorted(assets, key=lambda a: (a['kind'], a['name'], a['source']))
    assert {a['kind'] for a in assets} == {'icon'}
    assert len({a['source'] for a in assets}) == len(assets)
    status = read(tmp_path / 'icons/status.json')
    remaining = {p for d in ('apps', 'src') for p in (tmp_path / 'icons' / d).glob('*.svg')}
    for catalog, count in [('apps', 40), ('system-icons', 88)]:
        approved = {tmp_path / path for path in read(tmp_path / f'design/{catalog}.json')['files']}
        assert len(approved) >= 3 * count
        assert approved <= remaining
    contract_sizes = read(tmp_path / 'contract/os.json')['sizes']
    for a in assets:
        path = tmp_path / a['source']
        assert isinstance(a['requested_by'], list)
        remaining.remove(path)
        assert a['name'] == ('app_' if path.parent.name == 'apps' else '') + path.stem
        meta = status.pop(a['name'])
        assert a['status'] == meta['status']
        assert a['requested_by'] == meta['requested_by']
        assert digest(path) == a['sha256']
        assert set(a['variants']) == {'16', '24'}
        for key, drawing in a['variants'].items():
            variant = path.with_suffix(f'.{key}.svg')
            remaining.remove(variant)
            assert tmp_path / drawing['source'] == variant
            assert digest(variant) == drawing['sha256']
        assert a['sizes'] == contract_sizes
        remaining.remove(path.with_suffix('.20.svg'))     # shipped beside what the contract asks for, and not named
        for size in SIZES:
            with Image.open(tmp_path / f'icons/color/{size}/{path.stem}.png') as png:
                assert png.format == 'PNG' and png.size == (size, size)
                png.load()
    assert not remaining and not status
    assert any(a['name'] == 'app_notepad' and a['source'] == 'icons/apps/notepad.svg' for a in assets)


def command(root, action, ok=True):
    return run(root, sys.executable, 'tools/pack.py', action, ok=ok)


def test_metadata(small):
    path = small / 'icons/status.json'
    before = (small / MANIFEST).read_bytes()
    command(small, 'build')
    assert before == (small / MANIFEST).read_bytes()
    for key, value in [('status', 'draft'), ('requested_by', ['impossible/main', 'impossible/apps'])]:
        data = read(path)
        data['app_notepad'][key] = value
        path.write_text(json.dumps(data))
        command(small, 'check', False)
        command(small, 'build')
        assert next(a[key] for a in read(small / MANIFEST)['assets'] if a['kind'] == 'icon') == value


@pytest.mark.parametrize('key,value', [('missing', None), ('orphan', None), ('status', 'finished'), ('category', 'folder'), ('category', 'typo'), ('category', None),
                                       ('requested_by', 'one'), ('requested_by', [''])])
def test_status_refusal(small, key, value):
    file = small / 'icons/status.json'
    data = read(file)
    if key == 'missing':
        data.clear()
    elif key == 'orphan':
        data['orphan'] = data['app_notepad']
    else:
        data['app_notepad'][key] = value
    file.write_text(json.dumps(data))
    assert (b'orphan' if key == 'orphan' else b'app_notepad') in command(small, 'build', False)


@pytest.mark.parametrize('source', ['icons/apps/notepad.svg', 'icons/apps/notepad.16.svg',
                                    'icons/apps/notepad.20.svg', 'icons/apps/notepad.24.svg'])
def test_source(small, source):
    path = small / source
    path.write_bytes(path.read_bytes() + b' ')
    command(small, 'check', False)
    path.unlink()
    command(small, 'check', False)


def test_pin(small):
    file = small / 'contract/source.json'
    data = read(file)
    data['commit'] = 'a' * 40
    file.write_text(json.dumps(data))
    command(small, 'check', False)
    command(small, 'build')
    assert read(small / MANIFEST)['contract'] == data['commit']
    data['pulled'] = '2026-10-01T00:00:00Z'
    file.write_text(json.dumps(data))
    command(small, 'check')
    before = (small / MANIFEST).read_bytes()
    os_file = small / 'contract/os.json'
    os_file.write_bytes(os_file.read_bytes() + b' ')
    for _ in range(2):
        command(small, 'build', False)
        assert (small / MANIFEST).read_bytes() == before
        os_file.unlink(missing_ok=True)


@pytest.mark.parametrize('entry', ['unexpected.txt', 'subfolder'])
def test_stray_source(small, entry):
    path = small / 'icons/apps' / entry
    if path.suffix:
        path.touch()
    else:
        path.mkdir()
    assert entry.encode() in command(small, 'check', False)


def test_invalid_commit(small):
    file = small / 'contract/source.json'
    data = read(file)
    data['commit'] = 'main'
    file.write_text(json.dumps(data))
    assert b'commit' in command(small, 'build', False)


@pytest.mark.parametrize('problem', ['truncated', 'missing', 'link', 'wrong_pixels', 'stale_source'])
def test_refuse_bad_rebuild(small, problem):
    before = (small / MANIFEST).read_bytes()
    if problem == 'truncated':
        path = small / 'icons/color/256/notepad.png'
        path.write_bytes(path.read_bytes()[:64])
    elif problem == 'missing':
        path = small / 'icons/apps/notepad.svg'
        path.unlink()
    elif problem == 'link':
        path = small / 'icons/apps/notepad.16.svg'
        path.unlink()
        path.symlink_to('notepad.svg')
    elif problem == 'wrong_pixels':
        path = small / 'icons/color/16/notepad.png'
        path.write_bytes((ROOT / 'icons/color/16/calculator.png').read_bytes())
    else:
        path = small / 'icons/apps/notepad.24.svg'
        path.write_bytes(path.read_bytes() + b' ')
    assert path.name.encode() in command(small, 'build', False)
    assert before == (small / MANIFEST).read_bytes()
