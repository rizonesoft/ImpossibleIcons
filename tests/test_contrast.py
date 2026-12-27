"""tools/contrast.py: the set for high contrast is whole, and each rule it measures refuses a drawing that breaks it."""
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import contrast  # noqa: E402
import reconcile  # noqa: E402

HERE, KEY, INK = ROOT / contrast.HERE, 'folder_closed', 'fill="ink"'
FEW = (KEY, 'folder_music', 'settings')


@pytest.fixture
def few(tmp_path):
    """A repository with three icons and their files."""
    listed = json.loads((ROOT / 'catalogue.json').read_text())
    (tmp_path / 'catalogue.json').write_text(json.dumps({'icons': {key: listed['icons'][key] for key in FEW}}))
    (tmp_path / contrast.HERE / 'drawings').mkdir(parents=True)
    for key in FEW:
        for variant in contrast.GRID:
            shutil.copy(HERE / f'drawings/{key}{variant}.svg', tmp_path / contrast.HERE / 'drawings')
    contrast.make(tmp_path)
    assert not list(contrast.problems(tmp_path))
    return tmp_path


def said(root, *words):
    """The one fault that names all of these."""
    found = list(contrast.problems(root))
    assert any(all(word in line for word in words) for line in found), found


def redraw(root, change, variant='.16'):
    path = root / contrast.HERE / f'drawings/{KEY}{variant}.svg'
    path.write_text(change(path.read_text()))


def rectangle(*box, word='ink'):
    x, y, right, low = box
    return f'<path d="M{x} {y}L{right} {y}L{right} {low}L{x} {low}Z" fill="{word}" fill-rule="evenodd"/>\n'


def only(*shapes):
    return lambda _: contrast.HEAD + ''.join(shapes) + contrast.TAIL


def test_the_index_alone_leads_to_every_file_of_every_key():
    listed = json.loads((HERE / 'index.json').read_text())
    icons = json.loads((ROOT / 'catalogue.json').read_text())['icons']
    assert set(listed['icons']) == {key for key, row in icons.items() if row['category'] != 'programs'}
    assert len(listed['icons']) >= 127
    for key, grounds in listed['icons'].items():
        assert set(grounds) == {'black', 'white'}, key
        for rows in grounds.values():
            assert sorted((row['path'].rpartition('.')[2], row['size']) for row in rows) == [('png', 16), ('png', 24), ('png', 32), ('png', 48), ('svg', 16), ('svg', 24)]
            for row in rows:
                data = (HERE / row['path']).read_bytes()
                assert hashlib.sha256(data).hexdigest() == row['sha256'], row['path']
                assert row['path'].endswith('.svg') or Image.open(io.BytesIO(data)).size == (row['size'],) * 2


def test_a_drawing_that_is_gone_or_grey_or_not_flat_is_named(few):
    redraw(few, lambda text: text.replace(INK, 'fill="ink" opacity=".5"'))
    said(few, KEY, 'not flat shapes')
    redraw(few, lambda text: text.replace(' opacity=".5"', '').replace('fill="ink"', 'fill="#808080"'))
    said(few, KEY, 'not flat shapes')
    (few / contrast.HERE / f'drawings/{KEY}.16.svg').unlink()
    said(few, KEY, 'no drawing on the grid of 16')
    with pytest.raises(ValueError, match=KEY):
        contrast.make(few)


@pytest.mark.parametrize(('shapes', 'words'), [
    ((rectangle(6, 6, 12, 12),), ('16 px on black', '7:1 on the ground')),
    (tuple(rectangle(x, 3, x + 1.5, 45) for x in (4,)) + (rectangle(10.5, 3, 25.5, 45, word='accent'),), ('16 px on black', 'soft')),
    ((rectangle(6, 6, 24, 42), rectangle(24, 6, 42, 42, word='accent')), ('16 px on white', 'ink stands beside the accent')),
    ((rectangle(6, 6, 23.5, 42), rectangle(23.5, 6, 42, 42, word='accent')), ('16 px on white', 'ink stands beside the accent')),
    ((rectangle(6, 6, 23.5, 42), rectangle(23.5, 6, 42, 42, word='accent')), ('32 px on black', 'ink stands beside the accent')),
    ((rectangle(6, 6, 22.5, 42), rectangle(23.94, 6, 42, 42, word='accent')), ('16 px on black', 'ink stands beside the accent')),     # two hundredths of a pixel are accent
    ((rectangle(6, 6, 22.5, 42), rectangle(23.94, 6, 42, 42, word='accent')), ('16 px on white', 'ink stands beside the accent')),
])
def test_each_rule_of_the_pixels_names_the_icon_the_size_and_the_rule(few, shapes, words):
    redraw(few, only(*shapes))
    contrast.make(few)
    said(few, KEY, *words)


@pytest.mark.parametrize('row', [None, {}, {'category': None}, {'category': ['files']}, {'category': 'setings'}])
def test_an_icon_without_a_known_kind_is_named_and_keeps_its_files(few, row):
    listed = json.loads((few / 'catalogue.json').read_text())
    listed['icons'][KEY] = row
    (few / 'catalogue.json').write_text(json.dumps(listed))
    said(few, 'catalogue.json', KEY, 'unknown category')
    with pytest.raises(ValueError, match=KEY):
        contrast.make(few)
    assert (few / contrast.HERE / f'black/16/{KEY}.png').exists()


def test_two_icons_that_look_alike_are_named(few):
    for variant in contrast.GRID:
        shutil.copy(few / contrast.HERE / f'drawings/settings{variant}.svg', few / contrast.HERE / f'drawings/{KEY}{variant}.svg')
    contrast.make(few)
    said(few, KEY, 'settings', '0 pixels differ')


def test_a_file_that_is_gone_old_or_strange_is_named_and_made_again(few):
    gone, old, strange = (few / contrast.HERE / path for path in (f'black/16/{KEY}.png', f'white/48/{KEY}.png', 'white/48/other.png'))
    gone.unlink()
    shutil.copy(few / contrast.HERE / 'white/48/settings.png', old)
    strange.write_bytes(b'')
    for path in (gone, old, strange):
        said(few, path.relative_to(few / contrast.HERE).as_posix())
    contrast.make(few)
    assert strange.exists()     # nobody but its owner takes it away
    said(few, 'white/48/other.png')
    strange.unlink()
    assert not list(contrast.problems(few))


def test_the_files_of_a_key_that_is_gone_go_with_it_and_a_changed_one_stays(few):
    listed = json.loads((few / 'catalogue.json').read_text())
    del listed['icons'][KEY]
    (few / 'catalogue.json').write_text(json.dumps(listed))
    changed, made = few / contrast.HERE / f'white/16/{KEY}.png', few / contrast.HERE / f'black/16/{KEY}.png'
    changed.write_bytes(b'somebody painted here')
    contrast.make(few)
    assert (changed.exists(), made.exists()) == (True, False)
    said(few, f'white/16/{KEY}.png')


def test_a_converter_that_takes_too_long_is_named_with_the_icon(few, monkeypatch, capsys):
    import render

    def slow(executable, *_):
        raise subprocess.TimeoutExpired(['rsvg-convert'], 30)
    (few / contrast.HERE / f'black/16/{KEY}.png').unlink()
    monkeypatch.setattr(render, 'convert', slow)
    assert contrast.main([], few) == 1
    assert f'contrast: {KEY}: 16 px on black' in capsys.readouterr().err


def test_another_value_of_the_theme_is_seen_and_a_weak_one_refused(few, monkeypatch):
    monkeypatch.setitem(contrast.GROUNDS, 'white', contrast.GROUNDS['white'] | {'accent': '#600060'})
    said(few, 'other colours')
    said(few, 'folder_music', 'white/16')
    monkeypatch.setitem(contrast.GROUNDS, 'white', contrast.GROUNDS['white'] | {'accent': '#0078D4'})
    said(few, 'white', 'accent', 'less than 7:1')
    with pytest.raises(ValueError, match='less than 7:1'):
        contrast.make(few)


def test_a_run_that_is_killed_while_it_writes_leaves_nothing_in_the_way(few):
    """The process dies with half a file written, at the first picture and at the index. A file of somebody else stays."""
    kill = '''
import os, signal, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import contrast
real, calls = Path.write_bytes, []
def half(path, data):
    calls.append(path)
    if len(calls) == int(sys.argv[3]):
        real(path, data[:len(data) // 2])
        os.kill(os.getpid(), signal.SIGKILL)
    return real(path, data)
Path.write_bytes = half
contrast.make(Path(sys.argv[2]))
'''
    own = few / contrast.HERE / 'black/16/mine.txt'
    own.write_text('mine')
    old = {path: path.read_bytes() for path in (few / contrast.HERE).rglob('*') if path.is_file()}
    for turn, at in enumerate((1, 7)):     # a new drawing for the small sizes makes three files on each ground, and the index is the seventh and last
        redraw(few, only(rectangle(6, 6, 42, 12), rectangle(6, 18, 42, 42 - 3 * turn, word='accent')))
        done = subprocess.run([sys.executable, '-c', kill, str(ROOT / 'tools'), str(few), str(at)], capture_output=True, text=True, timeout=120)
        assert done.returncode == -9, done.stderr
        new = {path for path in (few / contrast.HERE).rglob('*') if path.is_file()}
        assert new == set(old), new ^ set(old)
        contrast.make(few)
        assert list(contrast.problems(few)) == ['contrast: black/16/mine.txt belongs to no icon of the set'] and own.read_text() == 'mine'


def test_the_guide_names_the_file_that_the_website_shows():
    """The table of docs/use.md, for each number of pixels up to 256, and the rule of docs/icons.md for the drawings."""
    import website
    guide = (ROOT / 'docs/use.md').read_text().split('## Which file do I take for high contrast?')[1].split('\n## ')[0]
    rows = dict(re.findall(r'^\| ([^|]+) \| `(contrast/[^`]+)`', guide, re.M))
    assert list(rows) == ['16, 24, 32 or 48 pixels', '20 pixels and less', 'any other size']
    for pixels in range(8, 257):
        row = rows['16, 24, 32 or 48 pixels'].replace('/16/', f'/{pixels}/') if pixels in (16, 24, 32, 48) else rows['20 pixels and less'] if pixels <= 20 else rows['any other size']
        assert '/' + row == website.address('settings', pixels, 'black'), pixels
        assert (HERE / row.removeprefix('contrast/')).is_file(), row
    listed = json.loads((HERE / 'index.json').read_text())['icons']
    assert f'{len(listed)} icons have a version of their own' in guide
    drawings = {(size, variant) for _, path, variant, size in contrast.places('settings') if path.endswith('.png')}
    assert drawings == {(16, '.16'), (32, '.16'), (24, ''), (48, '')}
    assert 'The one for 16 serves every size up to 20 pixels, and 32, which is its double. The one for 24 serves every other size.' in (ROOT / 'docs/icons.md').read_text()


def test_a_run_that_stops_halfway_is_named_and_finished_by_the_next(few, monkeypatch):
    redraw(few, only(rectangle(6, 6, 42, 12), rectangle(6, 18, 42, 42, word='accent')))
    real, calls = reconcile.publish, []

    def stops(*arguments, **more):
        calls.append(arguments)
        if len(calls) == 3:
            raise OSError('disk full')
        return real(*arguments, **more)
    monkeypatch.setattr(reconcile, 'publish', stops)
    with pytest.raises(OSError):
        contrast.make(few)
    monkeypatch.setattr(reconcile, 'publish', real)
    said(few, KEY, 'is not what its drawing makes')
    contrast.make(few)
    assert not list(contrast.problems(few))
