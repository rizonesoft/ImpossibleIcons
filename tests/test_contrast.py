"""tools/contrast.py: the set for high contrast is whole, and each rule it measures refuses a drawing that breaks it."""
import hashlib
import io
import json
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
])
def test_each_rule_of_the_pixels_names_the_icon_the_size_and_the_rule(few, shapes, words):
    redraw(few, only(*shapes))
    contrast.make(few)
    said(few, KEY, *words)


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
