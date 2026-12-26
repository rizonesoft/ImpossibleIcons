"""The drawings for 20 pixels: the rule that makes them, the record that says where each comes from, and what is shipped."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import check_icons  # noqa: E402
import consistency  # noqa: E402
import contract  # noqa: E402
import gallery  # noqa: E402
import pack_inputs  # noqa: E402
import palette  # noqa: E402
import snap  # noqa: E402

PIXEL = 48 / 20


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">{body}</svg>'


def box(x, y, w, h, fill='#1B74E2'):
    """A rectangle in pixels of 24."""
    return f'<path d="M{2 * x} {2 * y}h{2 * w}v{2 * h}h{-2 * w}Z" fill="{fill}"/>'


def edges(text):
    """[(left, top, right, bottom)] of the paths of a made drawing, in pixels of 20."""
    found = []
    for d in re.findall(r' d="([^"]*)"', text):
        points = [(float(x), float(y)) for x, y in re.findall(r'(-?[\d.]+) (-?[\d.]+)', d)]
        xs, ys = zip(*points)
        found.append(tuple(v / PIXEL for v in (min(xs), min(ys), max(xs), max(ys))))
    return found


def made(*parts, size=24):
    return edges(snap.snap(svg(''.join(parts)), 'demo', size))


def whole(rows):
    return all(abs(v - round(v)) < 0.01 for row in rows for v in row)


# ---- the rule ------------------------------------------------------------------------------------------------------
def test_every_straight_edge_is_on_a_whole_pixel_and_every_margin_stays():
    rows = made(box(1, 3, 22, 18), box(4, 7, 11, 2), box(4, 11, 8, 2))
    assert whole(rows)
    assert all(left >= 1 and top >= 1 and right <= 19 and bottom <= 19 for left, top, right, bottom in rows)


def test_a_thin_line_and_a_thin_gap_are_never_lost():
    rows = made(*(box(3, 4 + 2 * i, 18, 1) for i in range(5)))
    assert whole(rows)
    for (_, _, _, bottom), (_, top, _, _) in zip(rows, rows[1:]):
        assert top - bottom >= 0.99
    assert all(bottom - top >= 0.99 for _, top, _, bottom in rows)


def test_equal_parts_stay_equal_with_equal_gaps():
    rows = made(*(box(2 + 7 * i, 5, 6, 14) for i in range(3)))
    assert len({round(right - left, 2) for left, _, right, _ in rows}) == 1
    assert len({round(b[0] - a[2], 2) for a, b in zip(rows, rows[1:])}) == 1


def test_a_shared_middle_stays_shared_and_a_drawing_in_the_middle_stays_there():
    plate, stem, foot = made(box(3, 3, 18, 12), box(11, 15, 2, 3), box(7, 18, 10, 2))
    middles = {round((left + right) / 2, 2) for left, _, right, _ in (plate, stem, foot)}
    assert middles == {10.0}


def test_a_stroke_covers_whole_pixels():
    text = snap.snap(svg('<path d="M4 13H40" fill="none" stroke="#1B74E2" stroke-width="2"/>'), 'demo', 24)
    line = check_icons.ElementTree.fromstring(text).find('.//{*}path')
    middle = float(re.match(r'M[\d.]+ ([\d.]+)', line.get('d'))[1]) / PIXEL
    wide = float(line.get('stroke-width')) / PIXEL
    assert round(wide, 2) == 1 and abs((middle - wide / 2) - round(middle - wide / 2)) < 0.01


def stroke(d, cap='', size=24):
    return snap.judged(svg(f'<path d="{d}" fill="none" stroke="#1B74E2" stroke-width="2"{cap}/>'), 'demo', size)


@pytest.mark.parametrize('d', ['M4 13H40', 'M40 13H4', 'M13 4V40', 'M4 13H18M30 13H40', 'M4 13H19V32', 'M13 40V21H32'])
def test_a_line_that_ends_flat_starts_and_stops_on_a_whole_pixel(d):
    """judged() refuses a drawing with an end between two pixels, so the ends are looked at by the checks and here."""
    text = stroke(d)
    points = [(float(x) / PIXEL, float(y) / PIXEL) for x, y in re.findall(r'(-?[\d.]+) (-?[\d.]+)', re.search(r' d="([^"]*)"', text)[1])]
    for (x, y), (u, v) in ((points[0], points[1]), (points[-1], points[-2])):
        end = x if abs(y - v) < 0.01 else y
        assert abs(end - round(end)) < 0.01


def test_a_round_end_may_lie_between_two_pixels():
    assert stroke('M5 13H39', ' stroke-linecap="round"')


def test_a_made_drawing_that_the_checks_refuse_is_never_written(tree, monkeypatch):
    (tree / 'icons/src/one.24.svg').write_text(svg(box(3, 3, 18, 18)))
    before = state(tree)
    monkeypatch.setattr(snap, 'snap', lambda *args: svg('<path d="M5 5H31V31H5Z" fill="#1B74E2"/>'))
    with pytest.raises(ValueError, match='one: its drawing for 20 is not right: edge'):
        snap.write(tree)
    assert state(tree) == before
    monkeypatch.undo()
    (tree / 'icons/src/one.20.svg').write_text(svg('<path d="M4 4H33V33H4Z" fill="#1B74E2"/>'))
    with pytest.raises(ValueError, match='one: its drawing for 20 is not right: edge'):
        snap.choose(tree, 'one', 'hand', 'Mine.')


def test_what_cannot_stay_equal_or_centred_is_refused_and_never_bent():
    """No place within 1.6 pixels keeps all of it in these three, so a person draws them."""
    for name in ('compare', 'device_manager', 'ssh'):
        with pytest.raises(snap.NoGrid, match='equal and centred'):
            snap.snap(snap.drawings(ROOT)[name].with_suffix('.24.svg').read_text(encoding='utf-8'), name, 24)


@pytest.mark.parametrize('name,axis', [('diskmap', 0), ('fonts', 1)])
def test_a_drawing_that_filled_the_middle_of_24_has_equal_margins_in_20(name, axis):
    for size in (24, 20):
        root = check_icons.ElementTree.fromstring(snap.drawings(ROOT)[name].with_suffix(f'.{size}.svg').read_text(encoding='utf-8'))
        first = next(e for e in root.iter() if e.tag.endswith('}path') and e.get('fill') != 'none')
        spans = [snap.bounds(snap.outline(e)) for e in root.iter() if e.tag.endswith(('}path', '}rect'))]
        low, high = min(s[axis][0] for s in spans), max(s[axis][1] for s in spans)
        assert first is not None and low == pytest.approx(48 - high, abs=0.02)


def test_a_drawing_for_16_grows_to_20():
    unit = 3
    rows = edges(snap.snap(svg(f'<path d="M{unit} {unit}h{14 * unit}v{14 * unit}h{-14 * unit}Z"/>'), 'demo', 16))
    assert rows == [pytest.approx((1, 1, 19, 19), abs=0.02)]


def test_parts_that_do_not_fit_are_refused_by_name():
    with pytest.raises(snap.NoGrid, match='demo'):
        made(*(box(1, 1 + 2 * i, 22, 1) for i in range(11)))


def test_the_same_source_gives_the_same_drawing_each_time():
    text = (ROOT / 'icons/apps/calculator.24.svg').read_text(encoding='utf-8')
    assert snap.snap(text, 'calculator', 24) == snap.snap(text, 'calculator', 24)


# ---- the record ----------------------------------------------------------------------------------------------------
@pytest.fixture
def tree(tmp_path):
    folder = tmp_path / 'icons/src'
    folder.mkdir(parents=True)
    (tmp_path / 'icons/apps').mkdir()
    (tmp_path / 'design').mkdir()
    for name in ('one', 'two'):
        (folder / f'{name}.svg').write_text(svg(box(2, 3, 20, 18)))
        (folder / f'{name}.24.svg').write_text(svg(box(2, 3, 20, 18) + box(5, 6, 9, 2, '#FFFFFF')))
        (folder / f'{name}.16.svg').write_text(svg('<path d="M3 6h42v36h-42Z" fill="#1B74E2"/>'))
    snap.write(tmp_path)
    return tmp_path


def state(tree):
    return {p.relative_to(tree).as_posix(): p.read_bytes() for p in sorted(tree.rglob('*')) if p.is_file()}


def test_what_was_made_is_right_and_a_second_run_changes_nothing(tree):
    before = state(tree)
    assert snap.problems(tree, deep=True) == []
    assert snap.write(tree) == [] and state(tree) == before


def test_a_look_changes_no_file(tree):
    (tree / 'icons/src/one.24.svg').write_text(svg(box(3, 3, 18, 18)))
    before = state(tree)
    assert snap.problems(tree, deep=True) and state(tree) == before


def test_a_changed_24_makes_its_20_old_until_it_is_made_again(tree):
    source = tree / 'icons/src/one.24.svg'
    source.write_text(svg(box(3, 3, 18, 18)))
    problem, = snap.problems(tree)
    assert 'one.20.svg: one.24.svg changed after it' in problem and '--write one' in problem
    assert snap.write(tree, ['one']) == ['one'] and snap.problems(tree, deep=True) == []


def test_a_changed_16_counts_only_for_the_20_that_comes_from_it(tree):
    snap.choose(tree, 'one', '16', 'The 24 gets too wide.')
    for name in ('one', 'two'):
        (tree / f'icons/src/{name}.16.svg').write_text(svg('<path d="M3 9h42v30h-42Z" fill="#1B74E2"/>'))
    problem, = snap.problems(tree)
    assert 'one.20.svg: one.16.svg changed after it' in problem


def test_a_drawing_by_hand_is_never_written_over(tree):
    drawing = tree / 'icons/src/one.20.svg'
    mine = svg('<path d="M4.8 4.8H31.2V31.2H4.8Z" fill="#1B74E2"/>').encode()
    drawing.write_bytes(mine)
    problem, = snap.problems(tree)
    assert 'one.20.svg: changed by hand' in problem
    with pytest.raises(ValueError, match='changed by hand'):
        snap.write(tree)
    snap.choose(tree, 'one', 'hand', 'The rule gives an odd foot.')
    assert snap.problems(tree, deep=True) == [] and snap.write(tree) == [] and drawing.read_bytes() == mine
    # Its 24 changes: a person looks again, and the tool says so and leaves the drawing alone.
    (tree / 'icons/src/one.24.svg').write_text(svg(box(3, 3, 18, 18)))
    problem, = snap.problems(tree)
    assert 'draw it again and record it with --hand' in problem
    with pytest.raises(ValueError, match='drawn by hand'):
        snap.write(tree, ['one'])
    assert drawing.read_bytes() == mine


def test_another_source_needs_a_reason_and_24_needs_none(tree):
    before = state(tree)
    for way in ('16', 'hand'):
        with pytest.raises(ValueError, match='--why'):
            snap.choose(tree, 'one', way, '  ')
    assert state(tree) == before
    snap.choose(tree, 'one', '16', 'A reason.')
    assert json.loads((tree / snap.RECORD).read_text())['one']['why'] == 'A reason.'
    snap.choose(tree, 'one', '24', None)
    assert state(tree) == before


def test_a_made_drawing_that_the_rule_does_not_give_is_found_even_with_its_digest(tree):
    drawing, record = tree / 'icons/src/one.20.svg', json.loads((tree / snap.RECORD).read_text())
    drawing.write_text(svg(box(3, 3, 12, 12)))
    record['one']['drawing'] = hashlib.sha256(drawing.read_bytes()).hexdigest()
    (tree / snap.RECORD).write_text(json.dumps(record))
    assert snap.problems(tree) == []
    problem, = snap.problems(tree, deep=True)
    assert 'is not what one.24.svg gives now' in problem


@pytest.mark.parametrize('spoil,said', [
    (lambda r: r['one'].update({'from': '48'}), 'one: from is not 24, 16 or hand'),
    (lambda r: r['one'].update({'from': ['24']}), 'one: from is not 24, 16 or hand'),
    (lambda r: r.update(one='24'), 'one: from is not 24, 16 or hand'),
    (lambda r: r['one'].update(why='x'), 'one: from 24 has'),
    (lambda r: r['one'].update({'from': 'hand', 'why': ' '}), 'one: why says nothing'),
    (lambda r: r['one'].update(source='abc'), 'one: source and drawing are SHA-256'),
    (lambda r: r.update(three=r['one']), 'three: there is no such icon'),
    (lambda r: r.pop('one'), 'one.20.svg: design/twenty.json does not say where it comes from'),
])
def test_a_record_that_cannot_be_right_is_named(tree, spoil, said):
    record = json.loads((tree / snap.RECORD).read_text())
    spoil(record)
    (tree / snap.RECORD).write_text(json.dumps(record))
    problem, = snap.problems(tree)
    assert said in problem


@pytest.mark.parametrize('text,said', [('[]', 'no list of icons'), ('{', 'twenty.json'), ('{"one": {}, "one": {}}', 'duplicate key one')])
def test_a_record_that_cannot_be_read_changes_nothing(tree, text, said):
    (tree / snap.RECORD).write_text(text)
    before = state(tree)
    problem, = snap.problems(tree)
    assert said in problem
    with pytest.raises(ValueError, match=said):
        snap.write(tree)
    assert state(tree) == before


def test_an_icon_that_is_not_there_stops_the_run_before_it_writes(tree):
    record = json.loads((tree / snap.RECORD).read_text())
    (tree / snap.RECORD).write_text(json.dumps(record | {'three': record['one']}))
    (tree / 'icons/src/one.24.svg').write_text(svg(box(3, 3, 18, 18)))
    before = state(tree)
    for run in (lambda: snap.write(tree), lambda: snap.choose(tree, 'one', '16', 'A reason.')):
        with pytest.raises(ValueError, match='three: there is no such icon'):
            run()
    assert state(tree) == before


def test_one_drawing_that_does_not_fit_holds_back_all(tree):
    (tree / 'icons/src/one.24.svg').write_text(svg(box(3, 3, 18, 18)))
    (tree / 'icons/src/two.24.svg').write_text(svg(''.join(box(1, 1 + 2 * i, 22, 1) for i in range(11))))
    before = state(tree)
    with pytest.raises(ValueError, match='two'):
        snap.write(tree)
    assert state(tree) == before


# ---- a run that is cut off -----------------------------------------------------------------------------------------
@pytest.mark.parametrize('good', [0, 1, 2])
def test_a_refused_write_leaves_whole_files_and_the_next_run_ends_it(tree, monkeypatch, good):
    for name in ('one', 'two'):
        (tree / f'icons/src/{name}.24.svg').write_text(svg(box(3, 3, 18, 18)))
    before, real, calls = state(tree), os.replace, []

    def replace(*args, **named):
        calls.append(args)
        if len(calls) > good:
            raise OSError(28, 'No space left on device')
        return real(*args, **named)
    with monkeypatch.context() as patch:
        patch.setattr(palette.os, 'replace', replace)
        with pytest.raises(OSError):
            snap.write(tree)
    now = state(tree)
    assert now.keys() == before.keys() and sum(now[p] != before[p] for p in now) == good     # nothing half written, and no rest
    assert snap.problems(tree)
    snap.write(tree)
    assert snap.problems(tree, deep=True) == []


@pytest.mark.parametrize('step', ['fsync', 'replace'])
def test_a_run_that_is_killed_while_it_writes_leaves_nothing_behind_after_the_next(tree, step):
    names = state(tree).keys()
    (tree / 'icons/src/one.24.svg').write_text(svg(box(3, 3, 18, 18)))
    text = f'''import os, signal, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import snap
os.{step} = lambda *args: os.kill(os.getpid(), signal.SIGKILL)
snap.write(Path(sys.argv[2]))'''
    assert subprocess.run([sys.executable, '-c', text, str(ROOT / 'tools'), str(tree)], timeout=60).returncode == -9
    assert len(state(tree)) == len(names) + 1
    snap.write(tree)
    assert state(tree).keys() == names and snap.problems(tree, deep=True) == []


def test_a_killed_run_is_run_again(tree):
    for name in ('one', 'two'):
        (tree / f'icons/src/{name}.24.svg').write_text(svg(box(3, 3, 18, 18)))
    text = '''import os, signal, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import palette, snap
real = palette.save
def save(*args):
    real(*args)
    os.kill(os.getpid(), signal.SIGKILL)
palette.save = save
snap.write(Path(sys.argv[2]))'''
    assert subprocess.run([sys.executable, '-c', text, str(ROOT / 'tools'), str(tree)], timeout=60).returncode == -9
    assert snap.problems(tree)
    snap.write(tree)
    assert snap.problems(tree, deep=True) == []


# ---- what is shipped -----------------------------------------------------------------------------------------------
def test_each_stored_drawing_is_what_its_record_says():
    assert snap.problems(ROOT, deep=True) == []
    assert snap.load(ROOT).keys() == snap.drawings(ROOT).keys()


def test_the_commands_answer_with_their_exit_code(tree):
    run = lambda *args: subprocess.run([sys.executable, str(ROOT / 'tools/snap.py'), *args], capture_output=True, text=True, timeout=120)
    assert run().returncode == 0
    for args in (('--from', '16', 'calculator'), ('--hand', 'calculator'), ('--write', 'no_such_icon')):
        done = run(*args)
        assert done.returncode and done.stderr.strip() and 'Traceback' not in done.stderr


def scaled(root, names, sizes=pack_inputs.SIZES):
    """The PNG files that are not a fresh render of the drawing that belongs to their size, whatever the list of digests says."""
    lookup, mains = palette.theme_lookup(), snap.drawings(ROOT)

    def wrong(job):
        name, size = job
        source = mains[name].with_suffix(f'.{size}.svg' if size <= 24 else '.svg')
        drawing = palette.transform(source.read_bytes(), lookup, tokens=contract.load(ROOT)[0]['tokens'], token_theme='light', allow_literals=True).decode()
        with Image.open(root / f'{size}/{name}.png') as shipped:
            return shipped.convert('RGBA').tobytes() != b''.join(check_icons.render(drawing, size))
    jobs = [(name, size) for name in names for size in sizes]
    with ThreadPoolExecutor(2) as pool:
        return [f'{size}/{name}.png' for (name, size), bad in zip(jobs, pool.map(wrong, jobs)) if bad]


def test_every_picture_is_a_fresh_render_of_the_drawing_for_its_size():
    assert scaled(ROOT / 'icons/color', snap.drawings(ROOT)) == []


def test_a_picture_that_was_scaled_down_is_seen(tmp_path):
    new = (20, 40, 60, 80)
    for size in new:
        (tmp_path / str(size)).mkdir()
        with Image.open(ROOT / 'icons/color/256/mail.png') as large:
            large.resize((size, size), Image.Resampling.LANCZOS).save(tmp_path / f'{size}/mail.png')
    assert scaled(tmp_path, ['mail'], new) == [f'{size}/mail.png' for size in new]


def copied(folder):
    """The files of this repository that the check of the pack reads, as they are now."""
    names = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    for name in names:
        if (ROOT / name).is_file() and not name.startswith(('docs/images/', 'docs/reviews/', 'site/', 'todo/')):
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, folder / name)
    return folder


def test_the_check_of_the_pack_sees_an_old_drawing_and_a_picture_that_was_scaled(tmp_path):
    """tools/check.py is what the commit hook and GitHub run."""
    copy = copied(tmp_path / 'tree')
    record = json.loads((copy / snap.RECORD).read_text())
    record['calculator']['source'] = '0' * 64
    (copy / snap.RECORD).write_text(json.dumps(record))
    with Image.open(copy / 'icons/color/256/mail.png') as large:
        large.resize((40, 40), Image.Resampling.LANCZOS).save(copy / 'icons/color/40/mail.png')
    done = subprocess.run([sys.executable, '-B', 'tools/check.py'], cwd=copy, capture_output=True, text=True, timeout=600)
    assert done.returncode == 1 and '40/mail.png' in done.stderr
    assert 'calculator.20.svg: calculator.24.svg changed after it' in done.stderr


def test_a_20_that_is_another_shape_or_out_of_place_is_named():
    read = consistency.source('app_calculator')
    moved = lambda name: read(name).replace('viewBox="0 0 48 48" width="48" height="48">', 'viewBox="-4.8 0 48 48" width="48" height="48">') if '.20.' in name else read(name)
    assert consistency.family('app_calculator', read)['centre', 20]['across'] == 0
    assert consistency.family('app_calculator', moved)['centre', 20]['across'] == 2


def test_an_approval_ends_when_the_20_changes():
    inputs = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / 'icons/apps').glob('calculator*.svg')}
    spec, _ = contract.load(ROOT)
    judged, _ = gallery.approved_review('app_calculator', {'inputs': inputs, 'rejections': []}, spec, None)
    assert judged
    judged, said = gallery.approved_review('app_calculator', {'inputs': inputs | {'icons/apps/calculator.20.svg': '0' * 64}, 'rejections': []}, spec, None)
    assert not judged and 'has changed' in said
