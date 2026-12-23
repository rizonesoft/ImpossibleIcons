"""Check the seed paths without needing a second checkout or a network fetch."""
import hashlib
import json

import pytest
from gitfixtures import REPO, git

MAP = REPO / 'reconcile/paths.json'
SEED = '65e6c2a240ab1fba56f1127a845160642bf43e9a'
OS = '75c468c3263d59f4aa281f42bfdabf2098dbd529'
# git ls-tree -r --name-only <OS seed> -- resources/{icons/src,icons/color}
# followed by LC_ALL=C sort | sha256sum
OS_PATHS = '85c892b607f9e6b43e15aab424786abff3ef6f251f984d25bf112723f6c07ae6'


# Same inventory with each counterpart here prepended, sorted here TAB OS LF.
PAIRS = '911a31c360eee47bebc8048f6c278dde54ac5fee4bf03906b95a6aa5350b51dc'


def inventory(paths):
    names = git(REPO, '--no-replace-objects', 'ls-tree', '-r', '--name-only', SEED, '--', 'icons').splitlines()
    assert len(names) == 271
    mapped = [paths.to_os(name) for name in names]
    assert all(mapped)
    assert [paths.to_brand(name) for name in mapped] == names
    pairs = ''.join(f'{a}\t{b}\n' for a, b in sorted(zip(names, mapped)))
    assert hashlib.sha256(pairs.encode()).hexdigest() == PAIRS
    assert hashlib.sha256(''.join(f'{name}\n' for name in sorted(mapped)).encode()).hexdigest() == OS_PATHS


def test_seed():
    from reconcile_paths import PathMap
    paths = PathMap.load(MAP)
    assert paths.seed == OS
    inventory(paths)
    assert paths.to_brand('resources/icons/src/another.svg') == 'icons/src/another.svg'
    assert paths.to_brand('resources/icons/FluentSystemIcons-Light.css') is None
    assert paths.to_os('CREDITS.md') is None
    for name in ('icons/src', 'icons'):
        with pytest.raises(ValueError, match='collision'):
            paths.to_os(name)


def test_each_pair_is_needed():
    from reconcile_paths import PathMap
    current = json.loads(MAP.read_text())
    for name in current['trees']:
        data = dict(current, trees={k: v for k, v in current['trees'].items() if k != name})
        with pytest.raises((ValueError, AssertionError)):
            inventory(PathMap(data))


@pytest.mark.parametrize('source,target', [
    ('icons/new', 'resources/new'), ('icons/src/new', 'resources/icons/new'),
    ('icons/new', 'resources/icons/src/file'), ('identity/new', 'resources/icons/new'),
    ('../new', 'resources/icons/new'), ('icons/new', '/resources/icons/new'),
    ('icons/new', 'resources/icons/../new'), ('icons/new', 'resources/icons//new'),
    ('CREDITS.md', 'resources/icons/credits'),
])
def test_invalid_pairs(source, target):
    from reconcile_paths import PathMap
    data = json.loads(MAP.read_text())
    data['trees'][source] = target
    with pytest.raises(ValueError):
        PathMap(data)


def test_document():
    from reconcile_paths import PathMap
    paths = PathMap.load(MAP)
    doc = paths.document
    assert (doc['os'], doc['brand']) == ('docs/design/icons.md', 'docs/icons.md')
    assert paths.to_os(doc['brand']) is None
    text = (REPO / 'docs/icons.md').read_text()
    assert doc['manual_headings'] == ['Adding or changing an icon']
    assert doc['headings'] + doc['manual_headings'] == [line[3:] for line in text.splitlines() if line.startswith('## ')]
    sample = '## How are icons rendered?\n\nRenderer.\n\n- **The icon engine.** Generate.\n\n## Other\n'
    adjacent = sample.replace("Renderer.\n\n", "- **Rendering.** Renderer.\n")
    assert paths.engine(adjacent) == paths.engine(sample)
    assert paths.engine(sample) == paths.engine(sample.replace('Renderer', 'Renderer change'))
    assert paths.engine(sample) != paths.engine(sample.replace('Generate', 'Validate'))
    for invalid in (sample * 2, sample.replace('icon engine', 'other')):
        with pytest.raises(ValueError, match='engine'):
            paths.engine(invalid)


def test_mixed_document_ownership():
    from reconcile_paths import PathMap
    paths = PathMap.load(MAP)
    sample = ('## How are icons rendered?\n\n- **The icon engine.** Generate.\n\n'
              '  The drawing must pass.\n\n* Renderer cache by scale.\n')
    assert paths.engine(sample) != paths.engine(sample.replace('must pass', 'may skip'))
    assert paths.engine(sample) == paths.engine(sample.replace('by scale', 'by theme'))
