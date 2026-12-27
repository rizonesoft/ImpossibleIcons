"""The icons for high contrast: one flat drawing in two words for a colour, and from it a version for black and one for white.

    python3 tools/contrast.py            make icons/contrast/black/, icons/contrast/white/ and index.json from the drawings
    python3 tools/contrast.py --check    is every icon of the set there, made from its drawing, and clear in its pixels?

icons/contrast/drawings/<key>.svg stands on the grid of 24 pixels and <key>.16.svg beside it on the grid of 16. docs/icons.md has the rules.
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import contract
import palette

ROOT = Path(__file__).resolve().parents[1]
HERE = 'icons/contrast'
CATEGORIES = ('system', 'tools', 'settings', 'access', 'files', 'folders', 'devices')  # a program keeps the icon it is known by
GRID = {'': 24, '.16': 16}
SIZES = {16: '.16', 24: '', 32: '.16', 48: ''}  # the drawing that each picture comes from, and 32 and 48 are exact doubles
GROUNDS = {
    'black': {'ground': palette.BRAND_CONTRAST['window_bg'], 'ink': palette.BRAND_CONTRAST['text_primary'], 'accent': palette.BRAND_CONTRAST['accent']},
    'white': {'ground': '#FFFFFF', 'ink': '#000000', 'accent': '#0000C0'},
}
RATIO, COVERED, SOFT = 7, 10, 3  # contrast, the percentage of the picture that has it, and one in so many drawn pixels may be soft
SHARED = .01     # of one pixel may be ink and accent both: more than rounding makes, which is .003 in the finished icons
HEAD, TAIL = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">\n', '</svg>\n'
SHAPE = re.compile(r'<path d="M[MLZ0-9 .]+Z" fill="(ink|accent)" fill-rule="evenodd"/>\n')


def read(root, name):
    import reconcile     # the website is built without what it needs
    return reconcile.read(root, name)


def wanted(root):
    path = root / 'catalogue.json'
    if path.is_symlink() or not path.is_file():
        raise ValueError('contrast: catalogue.json is missing, which says what kind each icon is')
    listed = json.loads(path.read_bytes())['icons']
    kinds = {key: row.get('category') if isinstance(row, dict) else None for key, row in listed.items()}
    for key, kind in kinds.items():     # an icon that is passed over here would lose its files
        if kind not in (*CATEGORIES, 'programs'):
            raise ValueError(f'contrast: catalogue.json: {key} has the unknown category {kind}')
    return sorted(key for key, kind in kinds.items() if kind != 'programs')


def luminance(colour):
    parts = [c / 255 / 12.92 if c <= 10 else ((c / 255 + .055) / 1.055) ** 2.4 for c in colour]
    return .2126 * parts[0] + .7152 * parts[1] + .0722 * parts[2]


def ratio(first, second):
    dark, light = sorted((luminance(first), luminance(second)))
    return (light + .05) / (dark + .05)


def rgb(value):
    return tuple(bytes.fromhex(value.removeprefix('#')))


def theme():
    """The values of both grounds. One that is not clear on its ground is refused before anything is drawn with it."""
    for ground, values in GROUNDS.items():
        for word in ('ink', 'accent'):
            if ratio(rgb(values[word]), rgb(values['ground'])) < RATIO:
                raise ValueError(f'contrast: {ground}: {word} {values[word]} has less than {RATIO}:1 on {values["ground"]}')
    return GROUNDS


def drawing(root, key, variant):
    """A flat drawing: whole shapes in one of the two words, with no opacity, no gradient and no line."""
    name = f'{HERE}/drawings/{key}{variant}.svg'
    data = read(root, name)
    if data is None:
        raise ValueError(f'contrast: {key}: no drawing on the grid of {GRID[variant]}: {name}')
    text = data.decode()
    if not text.startswith(HEAD) or not text.endswith(TAIL) or not re.fullmatch(f'(?:{SHAPE.pattern}){{1,2}}', text[len(HEAD):-len(TAIL)]):
        raise ValueError(f'contrast: {key}: {name} is not flat shapes in ink and accent')
    return text


def coloured(text, ground):
    return re.sub(r'fill="(ink|accent)"', lambda m: f'fill="{GROUNDS[ground][m[1]]}"', text)


def places(key):
    """(ground, path below icons/contrast/, drawing, size) of every file that one key gets; an SVG has the size it is drawn for."""
    for ground in GROUNDS:
        for variant, grid in GRID.items():
            yield ground, f'{ground}/svg/{key}{variant}.svg', variant, grid
        for size, variant in SIZES.items():
            yield ground, f'{ground}/{size}/{key}.png', variant, size


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pixels(data, size, ground):
    from PIL import Image     # the website and the hook for texts run without it
    with Image.open(io.BytesIO(data)) as image:
        if image.format != 'PNG' or image.size != (size, size):
            raise ValueError(f'is not a PNG of {size} px')
        drawn = image.convert('RGBA')
    return Image.alpha_composite(Image.new('RGBA', drawn.size, GROUNDS[ground]['ground']), drawn).convert('RGB')


def shares(pixel, values):
    """How much of a pixel is ink and how much is accent, from 0 to 1: its colour is mixed of the two and the ground."""
    ink, accent, seen = ([c - g for c, g in zip(colour, values['ground'])] for colour in (values['ink'], values['accent'], pixel))

    def cross(one, two, a, b):
        return one[a] * two[b] - one[b] * two[a]
    pair = max(((0, 1), (0, 2), (1, 2)), key=lambda ab: abs(cross(ink, accent, *ab)))     # the two of red, green and blue that tell them apart best
    whole = cross(ink, accent, *pair)
    return cross(seen, accent, *pair) / whole, cross(ink, seen, *pair) / whole


def unclear(image, ground):
    """What is wrong with the pixels of one picture on its ground."""
    size, values = image.width, {word: rgb(value) for word, value in GROUNDS[ground].items()}
    seen = list(image.get_flattened_data() if hasattr(image, 'get_flattened_data') else image.getdata())
    drawn = [p for p in seen if p != values['ground']]
    clear = sum(ratio(p, values['ground']) >= RATIO for p in drawn)
    if clear * 100 < COVERED * size * size:
        yield f'{clear} of {size * size} pixels have {RATIO}:1 on the ground, where the limit is {COVERED} percent'
    soft = sum(p not in (values['ink'], values['accent']) for p in drawn)
    if soft * SOFT > len(drawn):
        yield f'{soft} of {len(drawn)} drawn pixels are soft, where the limit is one in {SOFT}'
    ink, accent = zip(*(shares(p, values) for p in seen))
    for at in range(len(seen)):     # both in one pixel leave no ground between them, and so do two halves side by side
        beside = ([at + 1] if (at + 1) % size else []) + ([at + size] if at + size < len(seen) else [])
        if min(ink[at], accent[at]) > SHARED or any(max(min(ink[at], accent[on]), min(accent[at], ink[on])) > .5 for on in beside):
            yield f'ink stands beside the accent at {at % size}, {at // size}'
            return


def row(path, size, svg, data):
    return {'path': path, 'size': size, 'from': digest(svg), 'sha256': digest(data)}


def make(root=ROOT):
    """Write what is missing or old. The index is written last, so a run that was stopped is seen and finished by the next."""
    import reconcile
    import render
    theme()
    beside = root / 'build/contrast'     # where a file is written before it takes its place: what a killed run leaves is no file of the set
    beside.mkdir(parents=True, exist_ok=True)
    renderer, old, keys = shutil.which('rsvg-convert'), index(root).get('icons', {}), wanted(root)

    def one(key):
        texts, rows = {variant: drawing(root, key, variant) for variant in GRID}, {ground: [] for ground in GROUNDS}
        for ground, path, variant, size in places(key):
            svg, before = coloured(texts[variant], ground).encode(), read(root, f'{HERE}/{path}')
            if path.endswith('.svg'):
                data = svg
            elif before is not None and row(path, size, svg, before) in old.get(key, {}).get(ground, []):
                data = before
            else:
                try:
                    data = render.convert(renderer, svg, size)
                except (ValueError, OSError, subprocess.TimeoutExpired) as error:
                    raise ValueError(f'contrast: {key}: {size} px on {ground}: {error}') from error
            if data != before:
                reconcile.publish(root / HERE / path, data, before, staging=beside)
            rows[ground].append(row(path, size, svg, data))
        return key, rows
    with render.render_lock(root):
        with ThreadPoolExecutor(4) as pool:
            made = dict(pool.map(one, keys))
        # Only what this tool made goes away with its key. Any other file is somebody's own, and --check names it.
        ours = {row['path']: row['sha256'] for rows in old.values() for ground in rows.values() for row in ground}
        for path in strays(root, keys):
            if path in ours and digest(read(root, f'{HERE}/{path}')) == ours[path]:
                (root / HERE / path).unlink()
        lines = ',\n'.join(f'  {json.dumps(key)}: {json.dumps(rows)}' for key, rows in made.items())
        text = f'{{\n "grounds": {json.dumps(GROUNDS)},\n "icons": {{\n{lines}\n }}\n}}\n'.encode()
        before = read(root, f'{HERE}/index.json')
        if text != before:
            reconcile.publish(root / HERE / 'index.json', text, before, staging=beside)
    return keys


def index(root):
    return json.loads(read(root, f'{HERE}/index.json') or b'{}')


def strays(root, keys):
    """Files in black/ and white/ that belong to no icon of the set."""
    known = {path for key in keys for _, path, _, _ in places(key)}
    found = (path.relative_to(root / HERE).as_posix() for ground in GROUNDS for path in (root / HERE / ground).rglob('*') if not path.is_dir())
    return sorted(set(found) - known)


def problems(root=ROOT):
    """Every fault of the set, each with its icon, its size and the rule."""
    import score
    try:
        theme()
        keys, listed = wanted(root), index(root)
    except (ValueError, KeyError) as error:
        yield str(error)
        return
    if listed.get('grounds') != GROUNDS:
        yield f'contrast: {HERE}/index.json was made with other colours: run python3 tools/contrast.py'
    rows, small = listed.get('icons', {}), {ground: {} for ground in GROUNDS}
    drawings = {f'{key}{variant}.svg' for key in keys for variant in GRID}
    for path in sorted((root / HERE / 'drawings').glob('*')):
        if path.name not in drawings:
            yield f'contrast: {path.name} belongs to no icon of {", ".join(CATEGORIES)}'
    for path in strays(root, keys) + sorted(set(rows) - set(keys)):
        yield f'contrast: {path} belongs to no icon of the set'
    for key in keys:
        try:
            texts = {variant: drawing(root, key, variant) for variant in GRID}
        except ValueError as error:
            yield str(error)
            continue
        for ground, path, variant, size in places(key):
            svg, data = coloured(texts[variant], ground).encode(), read(root, f'{HERE}/{path}')
            is_svg = path.endswith('.svg')
            if data is None or row(path, size, svg, data) not in rows.get(key, {}).get(ground, []) or is_svg and data != svg:
                yield f'contrast: {key}: {path} is not what its drawing makes: run python3 tools/contrast.py'
                continue
            if is_svg:
                continue
            try:
                image = pixels(data, size, ground)
            except (ValueError, OSError) as error:
                yield f'contrast: {key}: {path} {error}'
                continue
            yield from (f'contrast: {key}: {size} px on {ground}: {fault}' for fault in unclear(image, ground))
            if size == 16:
                small[ground][key] = image.tobytes()
    for ground, pictures in small.items():
        names = sorted(pictures)
        for at, first in enumerate(names):
            for second in names[at + 1:]:
                apart = score.different(pictures[first], pictures[second])
                if apart < score.MIN_DISTANCE:
                    yield f'contrast: {first}: 16 px on {ground}: {apart} pixels differ from {second}, where the limit is {score.MIN_DISTANCE}'


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.check:
            found = list(problems(root))
            print('\n'.join(found) if found else f'contrast: {len(wanted(root))} icons, each clear on black and on white')
            return bool(found)
        print(f'contrast: {len(make(root))} icons made for black and for white')
        return 0
    except (ValueError, OSError, contract.ContractError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
