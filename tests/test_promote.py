"""Exercise promotion at the command boundary and through the staged pack guard."""

import json

import part_new
import pytest
from gitfixtures import REPO
from test_hooks import make_repo
from test_polish import GUIDE, polish, prepare
from test_polish import draft as sample_draft
from test_validate import ENGINE, command, square
from test_validate import repo as source_repo

draft = sample_draft
repo = source_repo

STATUS = 'icons/status.json'
PACK = 'pack/manifest.json'
TARGETS = (STATUS, GUIDE, PACK)


def promote(root, key='sample', error=None):
    return command(root, ENGINE, 'promote', key, error=error)


def snapshot(root):
    return [(root / path).read_bytes() if (root / path).exists() else None for path in TARGETS]


@pytest.mark.parametrize('point', ['pending', 'recognition', 'distance'])
def test_refuse(draft, point):
    if point == 'distance':
        (draft / 'icons/src/sample.16.svg').write_bytes(square('palette:logo.blue.dark'))
    prepare(
        draft,
        fail='recognition' if point == 'recognition' else None,
        mechanical='distance' if point == 'distance' else None,
    )
    if point != 'pending':
        polish(draft)
    before = snapshot(draft)
    out = promote(draft, error=point)
    if point == 'pending':
        assert 'light' in out
    assert snapshot(draft) == before


def test_supersede(draft):
    prepare(draft, fail=None)
    polish(draft)
    path = draft / 'icons/polish/sample.json'
    old = json.loads(path.read_bytes())['rounds']
    status = draft / STATUS
    records = json.loads(status.read_bytes())
    records['other']['requested_by'].append('tools')
    status.write_text(json.dumps(records))
    promote(draft, error='stale')
    prepare(draft, fail=None)
    polish(draft)
    first, second = json.loads(path.read_bytes())['rounds']
    assert [first] == old and second['attempt'] == 2 and second['round'] == 1
    polish(draft, 'already passed')


def test_generated_draft(tmp_path):
    root = make_repo(tmp_path, REPO)
    status = root / STATUS
    records = json.loads(status.read_bytes())
    records['folder_closed']['status'] = 'draft'
    status.write_text(json.dumps(records))
    command(root, ENGINE, 'validate', 'folder_closed')


def add_row(root, key, file):
    guide = root / GUIDE
    row = f'| {key} | `{file}.svg` | T1 | 2026-12-14 |\n'
    guide.write_text(guide.read_text().replace(part_new.HEADER, part_new.HEADER + row))


def unpack(root, key, file):
    status = root / STATUS
    records = json.loads(status.read_bytes())
    records[key].update(status='draft', requested_by=['T1'])
    status.write_text(json.dumps(records))
    add_row(root, key, file)
    command(root, 'tools/pack.py', 'build')


def test_passed_floor_and_live_edit(draft):
    from test_sheet import floor

    floor(draft, 'unpacked')
    add_row(draft, 'unpacked', 'unpacked')
    prepare(draft, fail=None, key='unpacked')
    assert 'pass' in polish(draft, key='unpacked')
    promote(draft, 'unpacked', 'native drawings')
    prepare(draft, fail=None)
    polish(draft)
    (draft / 'icons/src/sample.svg').write_bytes(square().replace(b'36', b'33'))
    before = snapshot(draft)
    promote(draft, error='stale')
    assert snapshot(draft) == before


def test_lost_definition(tmp_path):
    root = make_repo(tmp_path, REPO)
    status = root / STATUS
    records = json.loads(status.read_bytes())
    records['folder_closed']['status'] = 'draft'
    status.write_text(json.dumps(records))
    (root / 'icons/defs/folder_closed.json').unlink()
    before = (root / 'icons/fingerprints.json').read_bytes()
    command(root, ENGINE, 'build', error='missing draft definition')
    assert (root / 'icons/fingerprints.json').read_bytes() == before


def test_pending_point(draft):
    import polish as recorder

    prepare(draft, fail=None)
    polish(draft)
    path = draft / 'icons/polish/sample.json'
    rounds = json.loads(path.read_bytes())['rounds']
    rounds[-1]['judged']['recognition']['status'] = 'pending'
    path.write_bytes(recorder.encode('sample', rounds))
    before = snapshot(draft)
    promote(draft, error='recognition')
    assert snapshot(draft) == before


def test_damaged_journal(draft):
    import icon_engine
    import render

    (draft / PACK).parent.mkdir()
    (draft / PACK).write_bytes(b'published')
    original = snapshot(draft)
    pending = draft / 'build/promotion.json'
    pending.parent.mkdir(exist_ok=True)
    marker = {
        'key': 'sample',
        'before': {k: 'damaged' for k in TARGETS},
        'after': {k: render.digest(data) for k, data in zip(TARGETS, original, strict=True)},
        'checksum': '0' * 64,
    }
    pending.write_bytes(icon_engine.encode(marker))
    promote(draft, error='damaged promotion')
    assert snapshot(draft) == original and pending.read_bytes() == icon_engine.encode(marker)


def test_writer_lock(tmp_path):
    import fcntl
    import os

    root = make_repo(tmp_path, REPO)
    fd = os.open(root, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        command(root, 'tools/pack.py', 'build', error='another render')
    finally:
        os.close(fd)
    assert (root / PACK).read_bytes() == (REPO / PACK).read_bytes()


def test_catalogue_section():
    from pathlib import Path

    import promote

    for heading, key, relative in [
        ('The set', 'folder_closed', 'src/folder_closed.svg'),
        ('App icons', 'app_nibble', 'apps/nibble.svg'),
    ]:
        source = Path(relative)
        guide = (REPO / GUIDE).read_text().replace('## ' + heading, '## Archive')
        guide = guide.replace(
            part_new.HEADER, part_new.HEADER + f'| {key} | {source.name} | T1 | 2026-12-14 |\n'
        )
        with pytest.raises(ValueError, match=heading):
            promote.catalogue(guide.encode(), key, source, {'round': 1, 'attempt': 1})


def test_definition_guidance(tmp_path):
    root = make_repo(tmp_path, REPO)
    status = root / STATUS
    records = json.loads(status.read_bytes())
    records['folder_closed']['status'] = 'hand-authored'
    status.write_text(json.dumps(records))
    command(root, ENGINE, 'validate', 'folder_closed', error='generated or draft')


def test_pack_race(tmp_path):
    root = make_repo(tmp_path, REPO)
    key = 'folder_closed'
    unpack(root, key, key)
    prepare(root, key=key, fail=None)
    polish(root, key=key)
    before = snapshot(root)
    race = root / 'tools/race.py'
    race.write_text("""import icon_engine, promote
from pathlib import Path
original = icon_engine.publish
def change(path, before, after):
    original(path, before, after)
    if path == promote.STATUS:
        credits = Path('CREDITS.md')
        credits.write_bytes(credits.read_bytes() + b'editor save')
icon_engine.publish = change
try:
    promote.run('folder_closed')
except ValueError as error:
    raise SystemExit(str(error))
""")
    command(root, 'tools/race.py', error='pack inputs changed')
    assert snapshot(root) == before
    assert (root / 'CREDITS.md').read_bytes().endswith(b'editor save')


def test_concurrent_floor_handoff(tmp_path):
    from test_sheet import floor

    root = make_repo(tmp_path, REPO)
    key = 'folder_closed'
    unpack(root, key, key)
    floor(root, 'other_tile')
    add_row(root, 'other_tile', 'other_tile')
    pair = {p.name: p.read_bytes() for p in (root / 'icons/drafts').iterdir()}
    prepare(root, key=key, fail=None)
    polish(root, key=key)
    before = snapshot(root)
    script = root / 'tools/handoff.py'
    script.write_text("""import promote
original = promote.check_table
def move(root):
    original(root)
    for path in (root / 'icons/drafts').glob('other_tile.*'):
        path.rename(root / path.name)
promote.check_table = move
try:
    promote.run('folder_closed')
except ValueError as error:
    raise SystemExit(str(error))
""")
    command(root, 'tools/handoff.py', error='pack inputs changed')
    assert snapshot(root) == before
    assert not list((root / 'icons/drafts').iterdir())
    assert pair == {name: (root / name).read_bytes() for name in pair}
