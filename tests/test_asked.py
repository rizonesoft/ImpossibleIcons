"""tools/asked.py with made-up answers of GitHub: one name, row, table, file or answer is wrong at a time."""
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import asked  # noqa: E402
from common import drift, issue  # noqa: E402

TABLE = '''static int other[] = {1};
static const char *accepted_icons[] = {
    "folder_open", /* "no_name" */
    // "nor_this",
    "mail",
    NULL
};
'''
PAGE = 'https://github.com/rizonesoft/'
PROGRAMS = [{'kind': 'program', 'name': n, 'repository': PAGE + n} for n in ('Calculator', 'Heliograph')]
ROWS = [{'kind': 'copy', 'owner': 'ImpossibleIcons', 'consumer': 'Calculator', 'from': f'icons/{f}'} for f in ('color/64/calculator.png', 'apps/music.24.svg')]
ROWS += [{'kind': 'copy', 'owner': 'ImpossibleIcons', 'consumer': 'ImpossibleBrand', 'from': 'icons/color'}, {'kind': 'pin', 'owner': 'ImpossibleSDK', 'consumer': 'Heliograph'}]
OWN = {'elsewhere': {'heliograph': {'owner': 'rizonesoft/Heliograph', 'files': {'large': 'icon.svg', '24': 'icon-24.svg', '16': 'icon-16.svg'}, 'why': 'its own'}}, 'unused': [{'why': 'the set is whole', 'icons': ['camera', 'home']}]}
NAMES = ['calculator', 'camera', 'folder_open', 'home', 'mail', 'music', 'settings', 'start']


class World:
    """GitHub with three repositories, and this repository in a folder."""

    def __init__(self, root):
        self.root = root
        self.files = {asked.SYSTEM: {asked.TABLE: TABLE, asked.PICTURES + '16/.gitkeep': '', asked.PICTURES + 'SOURCES.sha256': '',
                                     asked.PICTURES + '16/settings.png': 'x', asked.PICTURES + '48/mail.png': 'x', asked.PICTURES + '256/mail.png': 'x'},
                      asked.SDK: {asked.LIST: json.dumps({'members': [{'kind': 'family'}, *PROGRAMS], 'rows': ROWS})},
                      'rizonesoft/Heliograph': {'icon.svg': 'x', 'icon-24.svg': 'x', 'icon-16.svg': 'x'}}
        self.links, self.silent, self.other = set(), set(), {}
        (root / 'design').mkdir()
        self.write(asked.CATALOGUE, {'icons': dict.fromkeys(NAMES, {})})
        self.write(asked.CONSUMERS, {'consumers': [{'kind': 'os', 'name': 'OS', 'remote': 'x/OS'}, *({'kind': 'program', 'name': n, 'remote': f'x/{n}'} for n in ('Calculator', 'Heliograph', 'Start'))]})
        self.write(asked.OWN, OWN)
        for name in NAMES:
            folder = root / 'icons' / ('apps' if name in ('calculator', 'music') else 'src')
            folder.mkdir(parents=True, exist_ok=True)
            for small in ('', '.24', '.16'):
                (folder / f'{name}{small}.svg').write_text('x')

    def write(self, path, value):
        (self.root / path).write_text(value if isinstance(value, str) else json.dumps(value))

    def change(self, path, *change):
        old, new = change
        text = (self.root / path).read_text()
        assert old in text
        self.write(path, text.replace(old, new))

    def swap(self, owner, path, old, new):
        assert old in self.files[owner][path]
        self.files[owner][path] = self.files[owner][path].replace(old, new)

    def tree(self, owner):
        if owner in self.silent:
            raise drift.Unreachable(f'{owner}: no answer')
        return f'{len(owner):040x}', {p: (drift.blob(t.encode()), None if p in self.links else False) for p, t in self.files[owner].items()}

    def get(self, address, **_):
        owner, commit, path = address.removeprefix('https://raw.githubusercontent.com/').replace('/', '|', 1).split('/', 2)
        owner = owner.replace('|', '/')
        assert commit == f'{len(owner):040x}'     # never main: that may have moved since
        text = self.other.get(path, self.files[owner].get(path))
        return None if text is None else text.encode()


@pytest.fixture
def world(tmp_path, monkeypatch):
    made = World(tmp_path)
    monkeypatch.setattr(asked, 'ROOT', tmp_path)
    monkeypatch.setattr(drift, 'tree', made.tree)
    monkeypatch.setattr(drift, 'get', made.get)
    return made


def look(capsys, *words):
    code = asked.main(list(words))
    return code, capsys.readouterr().out.splitlines()


def test_everything_is_answered(world, capsys):
    code, said = look(capsys)
    assert (code, said[0]) == (0, '7 icons are asked for, all are answered; 2 of the 8 here stay for a reason')
    assert said[1].startswith(f'read: {asked.SYSTEM} 000000000') and 'rizonesoft/Heliograph' in said[1]
    assert look(capsys, '--unused')[1][:3] == ['the set is whole', '  camera', '  home']


LIST = f'{asked.SDK} {asked.LIST}'


@pytest.mark.parametrize('name, places', [     # each source alone, and one name that three of them say
    ('folder_open', [f'{asked.SYSTEM} {asked.TABLE}']), ('settings', [f'{asked.SYSTEM} {asked.PICTURES}16/settings.png']), ('music', [f'{LIST}, Calculator']),
    ('start', ['consumers.json, Start']), ('mail', [f'{asked.SYSTEM} {asked.PICTURES}{{48,256}}/mail.png', f'{asked.SYSTEM} {asked.TABLE}']),
    ('calculator', ['consumers.json, Calculator', f'{LIST}, Calculator'])])
def test_a_missing_icon_is_named_with_each_place(world, capsys, name, places):
    icons = {n: {} for n in NAMES if n != name}
    world.write(asked.CATALOGUE, {'icons': icons})
    code, said = look(capsys)
    assert (code, said[:-1]) == (1, [f"{name}: is not here, asked for by {'; '.join(places)}. Draw it, or name its owner in design/asked.json"])


@pytest.mark.parametrize('small', ['', '.24', '.16'])
def test_a_name_without_its_drawing_is_no_answer(world, capsys, small):
    (world.root / f'icons/apps/music{small}.svg').unlink()
    code, said = look(capsys)
    assert code == 1 and said[0].startswith(f'music: is in catalogue.json without icons/apps/music{small}.svg, asked for by')


def rows(world, change):
    said = json.loads(world.files[asked.SDK][asked.LIST])
    change(said)
    world.files[asked.SDK][asked.LIST] = json.dumps(said)


@pytest.mark.parametrize('change, words', [
    (lambda w: w.swap(asked.SYSTEM, asked.TABLE, 'accepted_icons', 'icons'), 'accepted_icons[] does not stand there'),
    (lambda w: w.swap(asked.SYSTEM, asked.TABLE, 'NULL', '"lost"'), 'accepted_icons[] does not stand there'),
    (lambda w: w.swap(asked.SYSTEM, asked.TABLE, 'NULL', '"lost"'), f'lost: is not here, asked for by {asked.SYSTEM} {asked.TABLE}'),
    (lambda w: w.swap(asked.SYSTEM, asked.TABLE, '    NULL', ', NULL'), "accepted_icons[] holds '', which is no name"),
    (lambda w: w.swap(asked.SYSTEM, asked.TABLE, TABLE[TABLE.index('    "folder'):TABLE.index('    NULL')], ''), 'accepted_icons[] names no icon'),
    (lambda w: w.swap(asked.SYSTEM, asked.TABLE, '"mail"', 'MAIL'), "accepted_icons[] holds 'MAIL', which is no name"),
    (lambda w: w.links.add(asked.TABLE), 'accepted_icons[] does not stand there'),
    (lambda w: w.files[asked.SYSTEM].pop(asked.TABLE), 'accepted_icons[] does not stand there'),
    (lambda w: [w.files[asked.SYSTEM].pop(asked.PICTURES + p) for p in ('16/settings.png', '48/mail.png', '256/mail.png')], 'no picture is there'),
    (lambda w: w.files[asked.SYSTEM].update({asked.PICTURES + '16/a b.png': ''}), "16/a b.png': is no picture of an icon"),
    (lambda w: w.files[asked.SDK].update({asked.LIST: '{"members": '}), 'is no list of members and rows'),
    (lambda w: w.swap(asked.SDK, asked.LIST, '{"members":', '{"members": [], "members":'), 'is no list of members and rows'),
    *((lambda w, consumer=consumer: rows(w, lambda s: s['rows'].insert(0, ROWS[0] | {'consumer': consumer})), 'names no program') for consumer in ([], '', ' ', 'a b')),
    (lambda w: rows(w, lambda s: s['rows'].append(ROWS[0] | {'from': 'icons/color/64/heliograph.png'})), 'gives heliograph to rizonesoft/Heliograph, and ' + asked.SDK),
    (lambda w: rows(w, lambda s: s.update(members=[])), 'no program is in it'),
    (lambda w: rows(w, lambda s: s['members'].append({'kind': 'program'})), "the member {'kind': 'program'} cannot be read"),
    (lambda w: rows(w, lambda s: s['rows'].insert(0, {'kind': 'copy', 'owner': 'ImpossibleIcons'})), "the row {'kind': 'copy', 'owner': 'ImpossibleIcons'} cannot be read"),
    (lambda w: rows(w, lambda s: s['rows'][0].update({'from': 'icons/logo.png'})), "the row of 'Calculator' takes 'icons/logo.png', which is no icon"),
    (lambda w: rows(w, lambda s: s['members'].append({'kind': 'program', 'name': 'Start', 'repository': PAGE + 'Start'})), 'Start has no row for its icon'),
    (lambda w: rows(w, lambda s: s['rows'].append(ROWS[0] | {'consumer': 'Heliograph', 'from': 'icons/apps/heliograph.svg'})), 'Heliograph takes icons/apps/heliograph.svg from here'),
    (lambda w: w.files['rizonesoft/Heliograph'].pop('icon-16.svg'), 'heliograph: rizonesoft/Heliograph owns it, and has no icon-16.svg'),
    (lambda w: w.links.add('icon.svg'), 'heliograph: rizonesoft/Heliograph owns it, and has no icon.svg'),
    (lambda w: w.change(asked.CATALOGUE, '"home"', '"heliograph"'), 'gives heliograph to rizonesoft/Heliograph, and it is in catalogue.json too'),
    (lambda w: w.change(asked.OWN, '"heliograph"', '"nobody"'), 'gives nobody to rizonesoft/Heliograph, and nobody asks for it'),
    (lambda w: w.change(asked.OWN, '"home"', '"camera"'), 'names camera 2 times'),
    (lambda w: w.change(asked.OWN, ', "home"', ''), 'home: nobody asks for it. Say in design/asked.json why it stays, or take it out'),
    (lambda w: w.change(asked.OWN, '"home"', '"home", "gone"'), 'names gone, which is not in catalogue.json'),
    (lambda w: w.change(asked.CONSUMERS, '"Start"', '"Home"'), 'says why home stays, and it is asked for by consumers.json, Home'),
])
def test_what_is_wrong_is_named_and_the_rest_is_still_read(world, capsys, change, words):
    world.change(asked.CATALOGUE, '"music"', '"music_new"')     # another fault, which has to be named all the same
    change(world)
    code, said = look(capsys)
    assert code == 1 and any(words in line for line in said), said
    if 'members and rows' not in words:     # that list alone asks for it
        assert any(line.startswith('music: is not here') for line in said), said


@pytest.mark.parametrize('path', [asked.TABLE, asked.LIST])
@pytest.mark.parametrize('answer', ['', 'x', None])
def test_another_file_than_the_one_of_the_commit_is_no_answer(world, capsys, path, answer):
    world.other[path] = answer
    code, said = look(capsys)
    assert code == os.EX_TEMPFAIL and any(line.startswith('not looked at: ') and path in line for line in said)
    assert not any('nobody asks' in line for line in said)     # what looks unused may be asked for there


def test_an_owner_that_is_silent_hides_no_icon_that_nobody_asks_for(world, capsys):
    world.silent.add('rizonesoft/Heliograph')
    world.change(asked.OWN, ', "home"', '')
    code, said = look(capsys)
    assert code == 1 and said[0].startswith('home: nobody asks for it') and len(said) == 3


def test_an_owner_that_is_silent_hides_no_other_owner(world, capsys):
    own = OWN['elsewhere']['heliograph']
    world.write(asked.OWN, OWN | {'elsewhere': {'heliograph': own, 'start': own | {'owner': 'rizonesoft/Start'}}})
    world.write(asked.CATALOGUE, {'icons': {n: {} for n in NAMES if n != 'start'}})
    world.silent.add('rizonesoft/Heliograph')
    world.files['rizonesoft/Start'] = {'icon.svg': 'x', 'icon-24.svg': 'x'}
    code, said = look(capsys)
    assert (code, said[:-1]) == (1, ['start: rizonesoft/Start owns it, and has no icon-16.svg', 'not looked at: rizonesoft/Heliograph: no answer'])


def test_the_repositories_are_asked_side_by_side(world, capsys, monkeypatch):
    all_here = threading.Barrier(len(world.files), timeout=20)     # breaks when they come one after the other
    monkeypatch.setattr(drift, 'tree', lambda owner: all_here.wait() is None or world.tree(owner))
    assert look(capsys)[0] == 0


def test_a_person_who_waits_is_told_and_drift_is_not(world, capsys, monkeypatch):
    world.silent.add(asked.SDK)
    asked.main([])
    assert capsys.readouterr().err == ''
    monkeypatch.setattr(sys.stderr, 'isatty', lambda: True, raising=False)
    asked.main([])
    said = capsys.readouterr().err.splitlines()
    assert said[0].startswith('asking ') and f'{asked.SDK}: no answer' in said and f'{asked.SYSTEM}: read' in said and len(said) == 2 * len(world.files)


def test_a_silent_source_is_asked_once(world, monkeypatch):
    asks = []
    monkeypatch.setattr(drift, 'tree', lambda owner: asks.append(owner) or world.tree(owner))
    world.silent.add(asked.SYSTEM)
    asked.main([])
    assert sorted(asks) == sorted(world.files)


@pytest.mark.parametrize('owner', [asked.SYSTEM, asked.SDK, 'rizonesoft/Heliograph'])
def test_a_fault_is_a_fault_when_another_source_is_silent(world, capsys, owner):
    world.silent.add(owner)
    assert look(capsys)[0] == os.EX_TEMPFAIL
    world.change(asked.CATALOGUE, '"start"', '"start_new"')     # consumers.json asks for it
    code, said = look(capsys)
    assert code == 1 and said[0].startswith('start: is not here') and said[-2] == f'not looked at: {owner}: no answer'


@pytest.mark.parametrize('path', [asked.CATALOGUE, asked.CONSUMERS, asked.OWN])
@pytest.mark.parametrize('text', [None, '', '{', '[]', '{"icons": {}, "consumers": [], "elsewhere": {"x": {}}, "unused": [{"why": " ", "icons": ["home"]}]}', '{"icons": {"home": {}}, "icons": {"mail": {}}}'])
def test_a_list_of_ours_that_cannot_be_read_is_named(world, path, text):
    (world.root / path).unlink() if text is None else world.write(path, text)
    with pytest.raises(SystemExit, match=f'^{path}: cannot be read'):
        asked.main([])


@pytest.mark.parametrize('icons', [['mail'], {'mail': 1}, {'mail': {}, ' ': {}}, {}])
def test_a_catalogue_of_another_form_is_refused(world, icons):
    world.write(asked.CATALOGUE, {'icons': icons})
    with pytest.raises(SystemExit, match='^catalogue.json: cannot be read'):
        asked.main([])


@pytest.mark.parametrize('old, new', [('the set is whole', ' '), ('"home"', '""'), ('["camera", "home"]', '[]'), (', "16": "icon-16.svg"', ''), ('"icon-16.svg"', '"icon.svg"'), ('"24"', '"48"'), ('"its own"', '""')])
def test_an_empty_reason_name_or_list_is_refused(world, old, new):
    world.change(asked.OWN, old, new)
    with pytest.raises(SystemExit, match='design/asked.json: cannot be read'):
        asked.main([])


@pytest.mark.parametrize('old, new', [('"program", "name": "Start"', '"programm", "name": "Start"'), (', "remote": "x/Start"', ''), ('"Start"', '"a/b"')])
def test_a_consumer_that_the_other_reader_refuses_is_refused_here(world, old, new):
    world.change(asked.CONSUMERS, old, new)
    with pytest.raises(SystemExit, match='^consumers.json: cannot be read .*consumers.json is invalid'):
        asked.main([])


def test_heliograph_owns_three_drawings():
    own = json.loads((ROOT / asked.OWN).read_text())['elsewhere']['heliograph']
    assert (own['owner'], sorted(own['files'].values())) == ('rizonesoft/Heliograph', ['brand/icon/icon-16.svg', 'brand/icon/icon-24.svg', 'brand/icon/icon.svg'])


def test_what_is_asked_after_a_silent_source_is_still_read(world, capsys):
    world.silent.add(asked.SYSTEM)
    world.change(asked.CATALOGUE, '"music"', '"music_new"')     # only the list of the family asks for it
    code, said = look(capsys)
    assert code == 1 and said[0].startswith('music: is not here') and sum('not looked at' in line for line in said) == 1


def test_the_row_of_family_json(tmp_path):
    """The real tools/drift.py with the real lists here, and answers of GitHub that are made of them."""
    row, = [r for r in json.loads((ROOT / 'family.json').read_text())['rows'] if r['name'] == 'asked for']
    shutil.copytree(ROOT / 'tools', tmp_path / 'tools', ignore=shutil.ignore_patterns('node_modules', '__pycache__'))
    shutil.copytree(ROOT / 'icons', tmp_path / 'icons', ignore=shutil.ignore_patterns('color', 'approved'))
    (tmp_path / 'design').mkdir()
    for name in (asked.CATALOGUE, asked.CONSUMERS, asked.OWN):
        shutil.copy(ROOT / name, tmp_path / name)
    (tmp_path / 'family.json').write_text(json.dumps(json.loads((ROOT / 'family.json').read_text()) | {'rows': [row]}))
    known, programs = json.loads((ROOT / asked.OWN).read_text()), [e['name'].lower() for e in json.loads((ROOT / asked.CONSUMERS).read_text())['consumers'] if e['kind'] == 'program']
    stays = {n for g in known['unused'] for n in g['icons']}
    packs = [n for n in json.loads((ROOT / asked.CATALOGUE).read_text())['icons'] if n not in stays and n not in programs]
    files = {asked.SYSTEM: {asked.TABLE: 'char *accepted_icons[] = {%s, NULL};' % ', '.join(f'"{n}"' for n in packs), asked.PICTURES + '16/mail.png': ''},
             asked.SDK: {asked.LIST: json.dumps({'members': PROGRAMS, 'rows': ROWS[:1]})}, **{own['owner']: dict.fromkeys(own['files'].values(), '') for own in known['elsewhere'].values()}}
    code = (tmp_path / 'tools/common/drift.py').read_text()
    given = '''
def tree(owner):
    if not Path("answers").exists():
        raise Unreachable(owner + ": no answer")
    return "0" * 40, {p: (blob(t.encode()), False) for p, t in json.loads(Path("answers").read_text())[owner].items()}


def get(url, **_):
    _, _, _, one, two, _, path = url.split("/", 6)
    return json.loads(Path("answers").read_text())[one + "/" + two][path].encode()


def known('''
    assert code.count('\ndef known(') == 1
    (tmp_path / 'tools/common/drift.py').write_text(code.replace('\ndef known(', given))

    def state():
        done = subprocess.run([sys.executable, 'tools/drift.py', '--repair', '--report', 'report'], cwd=tmp_path, capture_output=True, text=True)
        said, = json.loads((tmp_path / 'report').read_text())
        return done.returncode, said['state'], ' '.join(said['faults'])
    assert state()[1] == 'unreachable'
    (tmp_path / 'answers').write_text(json.dumps(files))
    assert state() == (0, 'in step', '')
    (tmp_path / asked.CATALOGUE).write_text((ROOT / asked.CATALOGUE).read_text().replace('"calculator": {', '"calculator_new": {', 1))
    code, now, faults = state()
    assert (code, now) == (1, 'changed') and 'calculator: is not here, asked for by consumers.json, Calculator' in faults
    catalogue = json.loads((ROOT / asked.CATALOGUE).read_text())
    gone = ['calculator', 'minesweeper', 'sudoku', 'folder_open', 'start']
    (tmp_path / asked.CATALOGUE).write_text(json.dumps(catalogue | {'icons': {n: v for n, v in catalogue['icons'].items() if n not in gone}}))
    state()
    text = issue.text_of(issue.settle(json.loads((tmp_path / 'report').read_text()))[0])     # as the issue names them
    assert [n for n in gone if f'\n  - {n}: is not here, asked for by ' not in text] == []
    (tmp_path / 'answers').unlink()     # and now nobody answers
    assert state()[1] == 'changed'
