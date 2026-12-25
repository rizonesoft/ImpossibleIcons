"""Two icons from their first drawing to the shipped pack, with every stop on the way. It takes long, so it has a file of its own."""

import json

import part_new
from gitfixtures import REPO
from test_hooks import make_repo
from test_polish import GUIDE, polish, prepare
from test_promote import PACK, STATUS, add_row, promote, snapshot, unpack
from test_validate import CHECK, ENGINE, command


def test_promotion(tmp_path, monkeypatch):
    from hashlib import sha256

    from draft import check_requests
    from test_draft import request
    from test_sheet import floor

    root = make_repo(tmp_path, REPO)
    key = 'app_nibble'
    status = root / STATUS
    records = json.loads(status.read_bytes())
    original = records.pop(key)
    status.write_text(json.dumps(records))
    folder = root / 'icons/apps'
    drawings = {path: path.read_bytes() for path in folder.glob('nibble*.svg')}
    for path in drawings:
        path.unlink()
    floor(root, key)
    metadata = root / f'icons/drafts/{key}.json'
    record = json.loads(metadata.read_bytes())
    record['category'] = original['category']
    metadata.write_text(json.dumps(record))
    add_row(root, key, key)
    prepare(root, key=key, fail='recognition')
    polish(root, key=key)
    promote(root, key, 'native drawings')
    for path, data in drawings.items():
        path.write_bytes(data)
    requesters = []
    for consumer, ref in [('editor', 'T1'), ('shell', 'T2')]:
        project = tmp_path / consumer
        project.mkdir()
        issue = {
            'name': key,
            'kind': 'icon',
            'what': 'Hex editor',
            'metaphor': 'tile',
            'draft_sha256': sha256(metadata.with_suffix('.svg').read_bytes()).hexdigest(),
            'draft_path': f'brand-drafts/{key}.svg',
            'needed_by': ref,
        }
        (project / 'brand.json').write_text(json.dumps({'requests': [issue]}))
        saved = request(project, key)
        (project / 'brand-drafts').mkdir()
        (project / saved['draft_path']).write_bytes(metadata.with_suffix('.svg').read_bytes())
        with monkeypatch.context() as patch:
            patch.chdir(project)
            check_requests([saved], 'brand.json')
        requesters.append(f'{project.name} {saved["needed_by"]}')
    metadata.unlink()
    metadata.with_suffix('.svg').unlink()
    records[key] = {'status': 'draft', 'category': record['category'], 'requested_by': requesters}
    status.write_text(json.dumps(records))
    guide = root / GUIDE
    guide.write_text(guide.read_text().replace('app_nibble.svg', 'nibble.svg'))
    unpack(root, 'folder_closed', 'folder_closed')
    command(root, ENGINE, 'build')

    def artwork():
        return {
            p: sha256(p.read_bytes()).digest()
            for p in (root / 'icons').rglob('*')
            if p.suffix in ('.svg', '.png')
        }

    assets = artwork()
    generated = 'folder_closed'
    prepare(root, fail=None, key=generated)
    polish(root, key=generated)
    prepare(root, 2, fail=None, key=key)
    polish(root, key=key)
    valid = guide.read_text()
    row = next(line for line in valid.splitlines() if '| Nibble |' in line)
    for replacement in ('', row + '\n' + row):
        guide.write_text(valid.replace(row + '\n', replacement + '\n'))
        before = snapshot(root)
        promote(root, key, 'expected one catalogue entry')
        assert snapshot(root) == before
    guide.write_text(valid)
    interrupt = root / 'tools/interrupt.py'
    interrupt.write_text("""import icon_engine, promote
original = icon_engine.publish
def stop(path, before, after):
    original(path, before, after)
    if path == promote.PACK:
        raise SystemExit('simulated interruption')
icon_engine.publish = stop
promote.run('app_nibble')
""")
    before = snapshot(root)
    command(root, 'tools/interrupt.py', error='simulated interruption')
    assert (root / 'build/promotion.json').is_file()
    partial = snapshot(root)
    assert partial[0] == before[0] and partial[1] != before[1] and partial[2] != before[2]
    guide.write_bytes(partial[1] + b'editor save')
    promote(root, key, 'conflict')
    assert guide.read_bytes() == partial[1] + b'editor save'
    guide.write_bytes(partial[1])
    promote(root, key)
    assert not (root / 'build/promotion.json').exists()
    assert row + '\n| + | app_nibble | Score 13/13 in 2 round' in guide.read_text()
    before = snapshot(root)
    promote(root, generated, 'stale')
    assert snapshot(root) == before
    prepare(root, fail=None, key=generated)
    polish(root, key=generated)
    promote(root, generated)
    assert '| + | folder_closed | Score 13/13 in 1 round, attempt 2 |' in guide.read_text()
    manifest = json.loads((root / PACK).read_bytes())
    for name, category, mode in [(key, 'app', 'hand-authored'), (generated, 'folder', 'generated')]:
        (entry,) = [a for a in manifest['assets'] if a['kind'] == 'icon' and a['name'] == name]
        expected = ['editor T1', 'shell T2'] if name == key else ['T1']
        assert entry['status'] == mode and entry['requested_by'] == expected
        assert json.loads(status.read_bytes())[name] == {
            'category': category,
            'requested_by': expected,
            'status': mode,
        }
        assert (name, False) not in part_new.draft_rows(guide.read_bytes())[2]
    # A stop between the promotion and the rebuild: the check refuses the tree, and the builds alone repair it.
    history = {p: p.read_bytes() for p in (root / 'icons/polish').glob('*.json')}
    command(root, CHECK, error='stale icon gallery')
    command(root, ENGINE, 'build')
    command(root, 'tools/pack.py', 'build')
    command(root, 'tools/gallery.py')
    command(root, CHECK)
    assert artwork() == assets
    assert history and {p: p.read_bytes() for p in (root / 'icons/polish').glob('*.json')} == history
