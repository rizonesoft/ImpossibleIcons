"""Exercise the pack and its release on a small tree."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from gitfixtures import PACK_TIMEOUT, git, run_tree

ROOT = Path(__file__).resolve().parents[1]


def run(root, *args, ok=True, **kwargs):
    code, out, err = run_tree(args, cwd=root, text=False, timeout=PACK_TIMEOUT, **kwargs)
    assert (code == 0) == ok, (args, out, err)
    return out if ok else err


def read(path):
    return json.loads(path.read_bytes())


def pack_inputs(root):
    from tools.pack_inputs import SIZES as sizes
    root.mkdir()
    shutil.copytree(ROOT / 'tools', root / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT / 'contract', root / 'contract')
    (root / 'pack').mkdir()
    (root / 'icons/apps').mkdir(parents=True)
    for f in ROOT.glob('icons/apps/notepad*.svg'):
        shutil.copy(f, root / 'icons/apps')
    (root / 'icons/status.json').write_text('{"app_notepad":{"status":"hand-authored","category":"app","requested_by":[]}}')
    for size in sizes:
        folder = root / f'icons/color/{size}'
        folder.mkdir(parents=True)
        shutil.copy(ROOT / f'icons/color/{size}/notepad.png', folder)
    hashes = (ROOT / 'icons/color/SOURCES.sha256').read_text().splitlines(keepends=True)
    (root / 'icons/color/SOURCES.sha256').write_text(''.join(line for line in hashes if '/notepad.' in line))
    for f in ('CREDITS.md', 'palette.json', 'LICENSE'):
        shutil.copy(ROOT / f, root / f)
    (root / 'design').mkdir()
    approved = ['icons/apps/notepad.svg', 'icons/apps/notepad.16.svg', 'icons/apps/notepad.24.svg']
    (root / 'design/apps.json').write_text(json.dumps({'files': approved}))
    (root / 'design/system-icons.json').write_text('{"files": []}')
    return root


@pytest.fixture
def small(tmp_path):
    root = pack_inputs(tmp_path / 'icons-tree')
    run(root, sys.executable, 'tools/pack.py', 'build')
    return root


@pytest.mark.parametrize('missing', ['LICENSE', 'CREDITS.md', 'design/apps.json', 'icons/apps/notepad.16.svg'])
def test_missing(small, missing):
    (small / missing).rename(small / 'removed')
    if missing in ('LICENSE', 'CREDITS.md'):
        import release
        git(small, 'init', '-b', 'main')
        git(small, 'add', '.')
        git(small, 'commit', '-m', 'incomplete')
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(release, 'ROOT', small)
            with pytest.raises(subprocess.CalledProcessError):
                release.verify_archive('HEAD')
    else:
        run(small, sys.executable, 'tools/pack.py', 'check', ok=False)


def test_release(small, tmp_path, monkeypatch):
    remote = tmp_path / 'origin'
    git(tmp_path, 'init', '--bare', '-b', 'main', str(remote))
    git(small, 'init', '-b', 'main')
    git(small, 'remote', 'add', 'origin', str(remote))
    git(small, 'commit', '--allow-empty', '-m', 'before pack')
    git(small, 'tag', 'invalid')
    git(small, 'add', '.')
    git(small, 'commit', '-m', 'pack')
    pin = git(small, 'rev-parse', 'HEAD').strip()
    git(small, 'tag', '-a', 'one', '-m', 'first release')
    git(small, 'tag', 'conflict')
    original = (small / 'pack/manifest.json').read_bytes()
    damaged = json.loads(original)
    del damaged['contract']
    (small / 'pack/manifest.json').write_text(json.dumps(damaged, sort_keys=True, indent=2) + '\n')
    git(small, 'commit', '-am', 'missing pin')
    git(small, 'tag', 'missing-pin')
    (small / 'pack/manifest.json').write_bytes(original)
    variant = small / 'icons/apps/notepad.16.svg'
    data = variant.read_bytes()
    variant.unlink()
    git(small, 'commit', '-am', 'missing drawing')
    git(small, 'tag', 'missing-drawing')
    variant.write_bytes(data)
    git(small, 'add', '.')
    git(small, 'commit', '-m', 'next')
    git(small, 'tag', 'two')
    git(small, 'push', 'origin', 'main', '--tags')
    git(small, 'tag', '-f', 'conflict')
    git(small, 'tag', 'absent')
    git(small, 'commit', '--allow-empty', '-m', 'local')
    git(small, 'tag', 'outside')
    git(small, 'push', 'origin', 'outside')
    fake = tmp_path / 'helio'
    fake.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
log = Path('delivered')
if os.getenv('FAIL') == 'before':
    sys.exit(1)
events = json.loads(log.read_text()) if log.exists() else {}
events.setdefault(sys.argv[sys.argv.index('--key')+1], [sys.argv[1:6], sys.stdin.read()])
log.write_text(json.dumps(events))
sys.exit(int(os.getenv('FAIL') == 'after'))
""")
    fake.chmod(0o755)
    monkeypatch.setenv('PATH', str(tmp_path) + os.pathsep + os.environ['PATH'])
    log = small / 'delivered'

    run(small, sys.executable, 'tools/release.py', 'one', 'Fork', ok=False)
    assert not log.exists()
    # Isolate the production origin policy while exercising the same Git and delivery code.
    entry = ("import sys; sys.path.insert(0, 'tools'); import release; "
             "import re; release.ORIGIN = re.compile(re.escape(" + repr(str(remote)) + ")); "
             "import os; release.drift.get = lambda url: os.environ.get('SHOWN', '').encode() or None; "
             "release.announce(*sys.argv[1:])")

    def release(tag, ok=False, fail=''):
        run(small, sys.executable, '-c', entry, tag, 'Icon set', ok=ok, env={**os.environ, 'FAIL': fail})

    for tag in ('absent', 'outside', 'conflict', 'invalid'):
        release(tag)
    release('missing-pin')
    release('missing-drawing')
    assert not log.exists()
    release('one', fail='before')
    assert not log.exists()
    release('one', fail='after')
    assert list(read(log).values()) == [[['--as', 'impossible/icons', 'tell', 'impossible/main',
                                         'Icons release one: Icon set'], f'one {pin}\nIcon set\n']]
    release('one', True)
    release('two', True)
    assert len(read(log)) == 2
    long_tag = 'v' * 80
    git(small, 'tag', long_tag, pin)
    git(small, 'push', 'origin', long_tag)
    run(small, sys.executable, '-c', entry, long_tag, 'é' * 100, ok=True)
    events = read(log)
    assert len(events) == 3
    assert all(len(k.encode()) <= 100 and len(v[0][-1].encode()) <= 120 for k, v in events.items())
    assert 'é' * 100 in list(events.values())[-1][1]

    # A version is announced when it is public, once, and not a moment before.
    git(small, 'tag', 'v1.0.0', pin)
    git(small, 'push', 'origin', 'v1.0.0')
    right = {'tag_name': 'v1.0.0', 'draft': False, 'prerelease': False}
    for shown in ('', '{}', json.dumps(right | {'draft': True}), json.dumps(right | {'prerelease': True}), json.dumps(right | {'tag_name': 'v1.0.1'})):
        monkeypatch.setenv('SHOWN', shown)
        release('v1.0.0')
        assert read(log) == events, shown
    monkeypatch.setenv('SHOWN', json.dumps(right))
    release('v1.0.0', fail='after')     # sent, and the answer was lost
    release('v1.0.0', True)
    more = [v for k, v in read(log).items() if k not in events]
    assert more == [[['--as', 'impossible/icons', 'tell', 'impossible/main', 'Icons release v1.0.0: Icon set'], f'v1.0.0 {pin}\nIcon set\n']]
