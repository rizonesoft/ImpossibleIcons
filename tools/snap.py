#!/usr/bin/env python3
"""Make the drawing for 20 pixels of an icon: its drawing for 24, with every straight edge moved to a whole pixel of 20.

  python3 tools/snap.py                            what is wrong with the drawings for 20, exit code 1 when something is
  python3 tools/snap.py --write [name ...]         make what is missing or no longer what its source gives
  python3 tools/snap.py --from 16 --why TEXT name  take the drawing for 16 as the source, or 24 again (needs no reason)
  python3 tools/snap.py --hand --why TEXT name     <name>.20.svg is drawn by hand, after the 24 as it is now
  python3 tools/snap.py --sheet out.png [name ...] 24, from 24, from 16 and what is stored, on light and on dark

design/twenty.json says for each icon where its 20 comes from, with the digest of that source and of the drawing. A file
that is neither what the record says nor what the tool makes was changed by a person, and is never written over: record
it with --hand, or give it up with --from. Each file is replaced whole, the record last, so a run that was cut off is
run again. How an edge finds its place is in docs/drawing.md.
"""
import argparse
import hashlib
import itertools
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree

import check_icons
import palette

ROOT = Path(__file__).resolve().parents[1]
RECORD = "design/twenty.json"
SIZE, CANVAS = 20, 48
WAYS = {"24": {"from", "source", "drawing"}, "16": {"from", "source", "drawing", "why"}, "hand": {"from", "source", "drawing", "why"}}
SVG = check_icons.SVG
NUMBER = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
NEAR = 0.02     # of a pixel: so close to a line of the grid is on it
FAR = 1.6     # pixels: no edge moves further than this from its place
SMALLER = 2.5     # a part that loses costs more than one that gains, so a small one grows and a large one gives
WIDTH, HEIGHT = 1000, 40     # how many beginnings are kept on the way, and how many ends are compared


class NoGrid(ValueError):
    """The parts of the drawing do not fit in so few pixels."""


# ---- the shapes, as absolute M, L, C, Q and Z ---------------------------------------------------------------------
def arc(a, rx, ry, turn, large, sweep, b):
    """An arc of an ellipse as cubic curves (SVG 1.1, appendix F.6)."""
    if a == b:
        return []
    if not rx or not ry:
        return [("L", b)]
    phi = math.radians(turn)
    cos, sin = math.cos(phi), math.sin(phi)
    dx, dy = (a[0] - b[0]) / 2, (a[1] - b[1]) / 2
    x, y = cos * dx + sin * dy, cos * dy - sin * dx
    grow = math.sqrt(max(1, (x / rx) ** 2 + (y / ry) ** 2))
    rx, ry = rx * grow, ry * grow
    far = (rx * y) ** 2 + (ry * x) ** 2
    k = math.sqrt(max(0, (rx * ry) ** 2 - far) / far) * (-1 if large == sweep else 1)
    cx, cy = k * rx * y / ry, -k * ry * x / rx
    start = math.atan2((y - cy) / ry, (x - cx) / rx)
    turn = math.atan2((-y - cy) / ry, (-x - cx) / rx) - start
    if sweep and turn < 0:
        turn += 2 * math.pi
    elif not sweep and turn > 0:
        turn -= 2 * math.pi

    def at(u, v):
        return (cos * (rx * u + cx) - sin * (ry * v + cy) + (a[0] + b[0]) / 2,
                sin * (rx * u + cx) + cos * (ry * v + cy) + (a[1] + b[1]) / 2)
    parts = max(1, math.ceil(abs(turn) / (math.pi / 2) - 1e-6))
    step = turn / parts
    pull = 4 / 3 * math.tan(step / 4)
    out = []
    for i in range(parts):
        s, t = start + i * step, start + (i + 1) * step
        out.append(("C", at(math.cos(s) - pull * math.sin(s), math.sin(s) + pull * math.cos(s)),
                    at(math.cos(t) + pull * math.sin(t), math.sin(t) - pull * math.cos(t)),
                    b if i == parts - 1 else at(math.cos(t), math.sin(t))))
    return out


def commands(d):
    """The commands of a path. Every point is absolute, and an arc has become curves."""
    words = iter(re.findall(r"[A-Za-z]|" + NUMBER, d))
    word = next(words, None)
    now = start = (0.0, 0.0)
    out, last, letter = [], (None, None), None
    while word is not None:
        if word.isalpha():
            letter, word = word, None
        kind = letter.upper()
        if kind == "Z":
            out.append(("Z",))
            now, last, word = start, (None, None), next(words, None)
            continue
        need = {"M": 2, "L": 2, "T": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "A": 7}[kind]
        v = [float(word)] if word is not None else []
        v += [float(next(words)) for _ in range(need - len(v))]
        ox, oy = now if letter.islower() else (0, 0)
        if kind == "A":
            end = v[5] + ox, v[6] + oy
            out += arc(now, abs(v[0]), abs(v[1]), v[2], bool(v[3]), bool(v[4]), end)
            now, last = end, (None, None)
        elif kind in "HV":
            now = (v[0] + ox, now[1]) if kind == "H" else (now[0], v[0] + oy)
            out.append(("L", now))
            last = None, None
        else:
            points = [(v[i] + ox, v[i + 1] + oy) for i in range(0, need, 2)]
            if kind in "ST":     # its first handle mirrors the last one of a curve of the same kind
                family = "C" if kind == "S" else "Q"
                handle = last[1] if last[0] == family else now
                points.insert(0, (2 * now[0] - handle[0], 2 * now[1] - handle[1]))
                kind = family
            out.append((kind, *points))
            last = (kind, points[-2]) if kind in "CQ" else (None, None)
            now = points[-1]
            if kind == "M":
                start, letter = now, "l" if letter == "m" else "L"
        word = next(words, None)
    return out


def outline(e):
    """The commands of a path, a rectangle, a circle or an ellipse."""
    kind = e.tag.removeprefix(SVG)
    if kind == "path":
        return commands(e.get("d"))

    def value(name):
        return float(e.get(name, 0))
    if kind in ("circle", "ellipse"):
        rx, ry = (value("r"),) * 2 if kind == "circle" else (value("rx"), value("ry"))
        left, right = (value("cx") - rx, value("cy")), (value("cx") + rx, value("cy"))
        return [("M", left), *arc(left, rx, ry, 0, False, True, right), *arc(right, rx, ry, 0, False, True, left), ("Z",)]
    if kind == "rect":
        x, y, w, h = map(value, ("x", "y", "width", "height"))
        rx = min(float(e.get("rx", e.get("ry", 0))), w / 2)
        ry = min(float(e.get("ry", e.get("rx", 0))), h / 2)
        turn = f"A{rx} {ry} 0 0 1 "
        return commands(f"M{x + rx} {y}H{x + w - rx}{turn}{x + w} {y + ry}V{y + h - ry}{turn}{x + w - rx} {y + h}"
                        f"H{x + rx}{turn}{x} {y + h - ry}V{y + ry}{turn}{x + rx} {y}Z")
    raise ValueError(f"<{kind}> is no shape that can be moved to another grid")


def points(shape):
    """The points it runs through, those of a curve close together."""
    found, now, start = [], None, None
    for kind, *p in shape:
        if kind == "Z":
            now = start
            continue
        if kind == "Q":     # the same curve with two handles
            a, b = p
            p = [tuple(s[i] + 2 / 3 * (a[i] - s[i]) for i in (0, 1)) for s in (now, b)] + [b]
        found += check_icons.bezier(now, *p, steps=24) if kind in "CQ" else p
        now = p[-1]
        if kind == "M":
            start = now
    return found


def tips(shape, more):
    """{(axis, point): edge} where an open line ends flat, upright or level, `more` further than its last point."""
    found, now, run = {}, None, []
    for kind, *p in [*shape, ("M", None)]:
        if kind in "MZ":
            if kind == "M" and run:     # the first step and the last, each seen from its end
                for (step, end, toward) in (run[0], (run[-1][0], *run[-1][:0:-1])):
                    for a in (0, 1):
                        if step == "L" and abs(end[1 - a] - toward[1 - a]) < 1e-6 < abs(end[a] - toward[a]):
                            found[a, end] = end[a] + math.copysign(more, end[a] - toward[a])
            run = []
        elif p[-1] != now:
            run.append((kind, now, p[-1]))
        now = p[-1] if p else now
    return found


def bounds(shape, reach=0, flat=()):
    """The least and the greatest x, and y, of what is painted: a line reaches half its width to each side, but where it
    ends flat it ends there."""
    flat, box = dict(flat), []
    for a in (0, 1):
        at = [v for p in points(shape) for v in ([flat[a, p]] if (a, p) in flat else [p[a] - reach, p[a] + reach])]
        box.append((min(at), max(at)))
    return box


def straight(shape):
    """Where its upright lines stand (x) and where its level lines lie (y)."""
    found, now, start = (set(), set()), None, None
    for kind, *p in [*shape, ("Z",)]:
        end = p[-1] if p else start
        if kind in "LZ" and now and end != now:
            for a in (0, 1):
                if abs(now[a] - end[a]) < 1e-6:
                    found[a].add(round(now[a], 4))
        if kind == "M":
            start = end
        now = end
    return found


# ---- the new places of the lines ----------------------------------------------------------------------------------
def relations(spans, size):
    """What has to stay equal: parts of one width, the gaps between them, and parts that share a middle."""
    spans = sorted(spans)
    same = defaultdict(list)
    for a, b in spans:
        same[b - a].append((a, b))
    equal = list(same.values())
    for row in same.values():
        gaps = defaultdict(list)
        for (_, a), (b, _) in itertools.pairwise(row):
            if b > a:
                gaps[b - a].append((a, b))
        equal += gaps.values()
    middle = [(s, t) for s, t in itertools.combinations(sorted({(0, size), *spans}), 2) if sum(s) == sum(t)]
    return [row for row in equal if len(row) > 1], middle


def places(marks, spans, fixed, size, target):
    """The best ways to put the marked lines of a grid of `size` on whole lines of a grid of `target`."""
    marks = sorted({0, size, *marks})
    scale = target / size
    steps = list(itertools.pairwise(marks))
    beam = [((0,), 0.0)]
    for a, b in steps:
        width = (b - a) * scale
        options = [fixed[a, b]] if (a, b) in fixed else range(1, math.ceil(width) + 2)     # a line, a gap and a margin stay
        beam = [((*at, at[-1] + n), cost + SMALLER ** (n < width) * (n - width) ** 2 / max(width, 1) + .35 * (at[-1] + n - b * scale) ** 2)
                for at, cost in beam for n in options
                if at[-1] + n <= target and abs(at[-1] + n - b * scale) <= FAR]
        beam = sorted(beam, key=lambda way: (way[1], way[0]))[:WIDTH]
    equal, middle = relations(spans, size)
    ways = []
    for ends, cost in beam:
        if ends[-1] != target:
            continue
        at = dict(zip(marks, ends, strict=True))
        widths = [[at[b] - at[a] for a, b in row] for row in equal]
        if all(len(set(now)) == 1 for now in widths) and all(at[s[0]] + at[s[1]] == at[t[0]] + at[t[1]] for s, t in middle):
            ways.append((cost, ends, at))
    return [(cost, at) for cost, _, at in sorted(ways, key=lambda way: way[:2])[:HEIGHT]]


def mover(at, size, target):
    """A coordinate of the old drawing to one of the new: whole lines go to their places, the rest keeps its share."""
    lines = sorted(at)

    def move(value):
        v = value * size / CANVAS
        if v <= 0 or v >= size:
            v = v if v <= 0 else target + v - size
        else:
            a, b = next((a, b) for a, b in itertools.pairwise(lines) if v <= b + 1e-9)
            v = at[a] + (v - a) / (b - a) * (at[b] - at[a])
        return v * CANVAS / target
    return move


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".") if abs(value) >= 5e-4 else "0"


def snap(text, name, size, target=SIZE):
    """The text of the small drawing for `size` pixels, moved to the grid of `target`."""
    root = ElementTree.fromstring(text)
    unit, new = CANVAS / size, CANVAS / target
    shapes, marks, spans, fixed = [], (set(), set()), (set(), set()), ({}, {})

    def visit(e, off, line):
        kind = e.tag.removeprefix(SVG)
        if kind in ("defs", "title", "desc"):
            return
        *_, dx, dy = check_icons.parse_transform(e.attrib.pop("transform", None), True)
        off = off[0] + dx, off[1] + dy
        line = {**line, **{k: e.get(k) for k in ("stroke", "stroke-width", "stroke-linecap") if e.get(k)}}
        if kind in ("svg", "g"):
            for child in e:
                visit(child, off, line)
            return
        shape = [(k, *((x + off[0], y + off[1]) for x, y in p)) for k, *p in outline(e)]
        width = float(line.get("stroke-width", 1)) if line.get("stroke", "none") != "none" else 0
        cap = line.get("stroke-linecap", "butt")
        flat = tips(shape, width / 2 if cap == "square" else 0) if width and cap != "round" else {}
        box, painted = bounds(shape), bounds(shape, width / 2, flat)
        shapes.append((e, shape, width, box))
        for a, found in enumerate(straight(shape)):
            edges = [(v - width / 2, v + width / 2) for v in sorted(found)] if width else [(v,) for v in sorted(found)]
            edges += [(v,) for v in (*painted[a], *(v for (axis, _), v in flat.items() if axis == a))]
            lines = []
            for edge in edges:
                at = [v / unit for v in edge]
                if any(abs(v - round(v)) >= NEAR for v in at):
                    continue
                at = [round(v) for v in at]
                lines += at
                if len(at) == 2:     # a stroke keeps a whole number of pixels
                    fixed[a][at[0], at[1]] = thick(at[1] - at[0])
            marks[a].update(lines)
            if lines and min(lines) < max(lines):
                spans[a].add((min(lines), max(lines)))

    def thick(pixels):
        return max(1, round(pixels * target / size)) if pixels > 1 else 1
    visit(root, (0, 0), {})
    ways = []
    for a in (0, 1):     # a stroke that another line cuts keeps no width of its own
        free = {s: n for s, n in fixed[a].items() if not any(s[0] < m < s[1] for m in marks[a])}
        ways.append(places(marks[a], spans[a], free, size, target))
        if not ways[a]:
            raise NoGrid(f"{name}: the {len(marks[a])} {'level' if a else 'upright'} lines of its drawing for {size} "
                         f"do not fit in {target} pixels with one between them and with all equal and centred that was")
    squares = [box for _, _, _, box in shapes
               if abs((box[0][1] - box[0][0]) - (box[1][1] - box[1][0])) < .05 and box[0][1] - box[0][0] > 2]
    best = None
    for (one, across), (two, down) in itertools.product(*ways):
        x, y = mover(across, size, target), mover(down, size, target)
        cost = one + two + sum((((x(b[0][1]) - x(b[0][0])) - (y(b[1][1]) - y(b[1][0]))) / new) ** 2 for b in squares)
        if best is None or cost < best[0]:
            best = cost, x, y
    _, x, y = best
    for e, shape, width, _ in shapes:
        kept = {k: v for k, v in e.attrib.items() if k not in ("d", "x", "y", "width", "height", "rx", "ry", "r", "cx", "cy")}
        e.tag = SVG + "path"
        e.attrib.clear()
        e.set("d", "".join(k + " ".join(f"{number(x(a))} {number(y(b))}" for a, b in p) for k, *p in shape))
        e.attrib.update(kept)
        if width:
            pixels = width / unit
            whole = abs(pixels - round(pixels)) < NEAR
            e.set("stroke-width", number(thick(round(pixels)) * new if whole else max(width, 1.6)))
    for paint in root.iter():
        if paint.get("gradientUnits") == "userSpaceOnUse":
            if paint.get("gradientTransform"):
                raise ValueError(f"{name}: a gradient with a transform cannot be moved to another grid")
            for key, move in (("x1", x), ("x2", x), ("cx", x), ("fx", x), ("y1", y), ("y2", y), ("cy", y), ("fy", y)):
                if paint.get(key):
                    paint.set(key, number(move(float(paint.get(key)))))
    ElementTree.register_namespace("", SVG.strip("{}"))
    return ElementTree.tostring(root, encoding="unicode").replace(f"{name}-{size}-", f"{name}-{target}-") + "\n"


# ---- the record, and the files -------------------------------------------------------------------------------------
def digest(data):
    return hashlib.sha256(data).hexdigest()


def drawings(root):
    """Where the main drawing of each icon is, by its name."""
    found = {}
    for folder in check_icons.FOLDERS:
        for path in sorted((root / folder).glob("*.svg")):
            if "." not in path.stem:
                if path.stem in found:
                    raise ValueError(f"{path.stem} is in {' and '.join(check_icons.FOLDERS)}")
                found[path.stem] = path
    return found


def load(root):
    """The record, or a ValueError with every line of it that cannot be right."""
    path = root / RECORD
    try:
        record = json.loads(path.read_bytes(), object_pairs_hook=palette.unique)
    except FileNotFoundError:
        return {}
    except ValueError as error:
        raise ValueError(f"{RECORD}: {error}") from error
    if not isinstance(record, dict):
        raise ValueError(f"{RECORD}: is no list of icons by name")
    wrong = []
    for name, entry in record.items():
        way = entry.get("from") if isinstance(entry, dict) else None
        if not isinstance(way, str) or way not in WAYS:
            wrong.append(f"{RECORD}: {name}: from is not 24, 16 or hand")
        elif entry.keys() != WAYS[way]:
            wrong.append(f"{RECORD}: {name}: from {way} has {', '.join(sorted(WAYS[way]))} and nothing else")
        elif not all(isinstance(entry[k], str) and re.fullmatch("[0-9a-f]{64}", entry[k]) for k in ("source", "drawing")):
            wrong.append(f"{RECORD}: {name}: source and drawing are SHA-256 digests")
        elif "why" in entry and not (isinstance(entry["why"], str) and entry["why"].strip()):
            wrong.append(f"{RECORD}: {name}: why says nothing")
    if wrong:
        raise ValueError("\n".join(wrong))
    return record


def judged(text, name, size, target=SIZE):
    """The drawing that the rule makes, read back by the checks that every drawing has to pass."""
    made = snap(text, name, size, target)
    return passed(made, name, target)


def passed(text, name, target=SIZE):
    if wrong := check_icons.check_drawing(text, f"{name}.{target}.svg", f"{name}-{target}", target, [], geometry_only=True)[0]:
        raise ValueError(f"{name}: its drawing for {target} is not right: " + "; ".join(wrong))
    return text


def files(main, way):
    """The drawing that a 20 comes from, or was drawn after, and the 20."""
    return main.with_suffix(".16.svg" if way == "16" else ".24.svg"), main.with_suffix(f".{SIZE}.svg")


def problems(root, deep=False):
    """What is wrong with the stored drawings for 20. Deep makes each one again; else the digests of the record say it."""
    try:
        record, mains = load(root), drawings(root)
    except (OSError, ValueError) as error:
        return str(error).splitlines()
    found = strangers(record, mains)
    for name, main in mains.items():
        entry = record.get(name)
        source, target = files(main, entry["from"] if entry else "24")
        where = target.relative_to(root)
        if not target.is_file():
            found.append(f"{where}: missing, make it with python3 tools/snap.py --write {name}")
        elif not entry:
            found.append(f"{where}: {RECORD} does not say where it comes from")
        elif not source.is_file():
            found.append(f"{source.relative_to(root)}: missing")
        elif digest(source.read_bytes()) != entry["source"]:
            found.append(f"{where}: {source.name} changed after it, " + (
                "so draw it again and record it with --hand" if entry["from"] == "hand" else f"so run python3 tools/snap.py --write {name}"))
        elif digest(target.read_bytes()) != entry["drawing"]:
            found.append(f"{where}: changed by hand, record it with --hand or give it up with --from")
        elif deep and entry["from"] != "hand":
            try:
                if snap(source.read_text(encoding="utf-8"), name, int(entry["from"])).encode() != target.read_bytes():
                    found.append(f"{where}: is not what {source.name} gives now, so run python3 tools/snap.py --write {name}")
            except ValueError as error:
                found.append(str(error))
    return found


def strangers(record, mains):
    return [f"{RECORD}: {name}: there is no such icon" for name in sorted(record.keys() - mains.keys())]


def begin(root):
    """The record and the drawings to write by, and nothing that a run which was killed left beside them."""
    record, mains = load(root), drawings(root)
    if wrong := strangers(record, mains):
        raise ValueError("\n".join(wrong))
    for folder in {(root / RECORD).parent, *(main.parent for main in mains.values())}:
        palette.sweep(folder)
    return record, mains


def known(mains, names):
    if strange := sorted(set(names) - mains.keys()):
        raise ValueError(f"no such icon: {', '.join(strange)}")
    return list(dict.fromkeys(names)) or list(mains)


def store(root, record):
    text = json.dumps(dict(sorted(record.items())), indent=1, ensure_ascii=False) + "\n"
    if not (root / RECORD).is_file() or (root / RECORD).read_text(encoding="utf-8") != text:
        palette.save(root / RECORD, text.encode())


def write(root, names=()):
    """Make each drawing that is missing or old. Everything is made and judged before the first file changes."""
    record, mains = begin(root)
    ready, refused = {}, []
    for name in known(mains, names):
        entry = record.get(name, {"from": "24"})
        source, target = files(mains[name], entry["from"])
        old = target.read_bytes() if target.is_file() else None
        if entry["from"] == "hand":
            if old is None or digest(old) != entry["drawing"] or digest(source.read_bytes()) != entry["source"]:
                refused.append(f"{name}: is drawn by hand, and that drawing or its 24 changed: record it again with --hand")
            continue
        data = source.read_bytes()
        try:
            new = judged(data.decode(), name, int(entry["from"])).encode()
        except ValueError as error:
            refused.append(str(error))
            continue
        if old not in (None, new) and digest(old) != entry.get("drawing"):
            refused.append(f"{name}: {target.name} was changed by hand: record it with --hand or give it up with --from")
            continue
        ready[name] = target, old, new, {**entry, "source": digest(data), "drawing": digest(new)}
    if refused:
        raise ValueError("\n".join(refused))
    for target, old, new, _ in ready.values():
        if old != new:
            palette.save(target, new)
    store(root, record | {name: entry for name, (*_, entry) in ready.items()})
    return [name for name, (_, old, new, _) in ready.items() if old != new]


def choose(root, name, way, why):
    """Record where the drawing of one icon comes from, and make it when it is not drawn by hand."""
    record, mains = begin(root)
    known(mains, [name])
    if way != "24" and not (why and why.strip()):
        raise ValueError(f"{name}: say with --why what is wrong with the drawing that its 24 gives")
    source, target = files(mains[name], way)
    data = source.read_bytes()
    if way == "hand":
        new = passed(target.read_bytes().decode(), name).encode()
    else:
        new = judged(data.decode(), name, int(way)).encode()
        if not target.is_file() or target.read_bytes() != new:
            palette.save(target, new)
    entry = {"from": way, "source": digest(data), "drawing": digest(new)}
    store(root, record | {name: entry | ({"why": why.strip()} if way != "24" else {})})


def sheet(root, names, out):
    """The ways to a 20 side by side, each at its own size and five times as large, on light and on dark."""
    from PIL import Image, ImageDraw

    import contract
    tokens = contract.load(root)[0]["tokens"]
    mains = drawings(root)
    names = known(mains, names)
    ways, zoom, wide, high = ("24 px", "from 24", "from 16", "stored"), 5, 152, 140
    page = Image.new("RGB", (2 * len(ways) * wide, len(names) * high), "#F3F3F3")
    page.paste("#202020", (len(ways) * wide, 0, page.width, page.height))
    pen = ImageDraw.Draw(page)
    for row, name in enumerate(names):
        for side, theme in enumerate(("light", "dark")):
            lookup = palette.theme_lookup(theme, palette.read(root / "palette.json")["roles"])
            for column, way in enumerate(ways):
                x, y = (side * len(ways) + column) * wide, row * high
                ink = "#202020" if theme == "light" else "#F3F3F3"
                pen.text((x + 2, y + 1), f"{name}  {way}" if column == 0 else way, fill=ink)
                size = 24 if column == 0 else SIZE
                source = mains[name].with_suffix(f".{(24, 24, 16, SIZE)[column]}.svg")
                try:
                    text = source.read_text(encoding="utf-8")
                    text = snap(text, name, int(way[-2:])) if column in (1, 2) else text
                    text = palette.transform(text.encode(), lookup, tokens=tokens, token_theme=theme, allow_literals=True).decode()
                    image = Image.frombytes("RGBA", (size, size), b"".join(check_icons.render(text, size)))
                except (OSError, ValueError) as error:
                    pen.text((x + 2, y + 16), "no grid" if isinstance(error, NoGrid) else "missing", fill=ink)
                    continue
                page.paste(image, (x + 2, y + 60), image)
                large = image.resize((size * zoom, size * zoom), Image.Resampling.NEAREST)
                page.paste(large, (x + 28, y + 16), large)
    page.save(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    does = parser.add_mutually_exclusive_group()
    does.add_argument("--write", action="store_true")
    does.add_argument("--from", dest="way", choices=("16", "24"))
    does.add_argument("--hand", action="store_const", dest="way", const="hand")
    does.add_argument("--sheet", type=Path)
    parser.add_argument("--why")
    parser.add_argument("names", nargs="*")
    args = parser.parse_args(argv)
    if args.way and len(args.names) != 1:
        parser.error("--from and --hand take one icon")
    if args.why and args.way not in ("16", "hand"):
        parser.error("--why belongs to --from 16 and to --hand")
    if args.names and not (args.way or args.write or args.sheet):
        parser.error("a check is of all icons")
    import render     # here, so that --help needs no renderer
    try:
        if args.sheet:
            sheet(ROOT, args.names, args.sheet)
            return 0
        if args.way or args.write:
            with render.render_lock(ROOT):
                if args.way:
                    choose(ROOT, args.names[0], args.way, args.why)
                    print(f"{args.names[0]}: from {args.way}")
                else:
                    print(f"{len(made := write(ROOT, args.names))} drawings for {SIZE} pixels made", *made, sep="\n")
            return 0
        found = problems(ROOT, deep=True)
    except (OSError, ValueError) as error:
        found = str(error).splitlines()
    print(*found, sep="\n", file=sys.stderr)
    if not found:
        print(f"{len(drawings(ROOT))} drawings for {SIZE} pixels are what {RECORD} says")
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())
