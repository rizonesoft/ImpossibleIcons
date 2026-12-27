"""The icons for a whole computer: a theme for Linux, .icns files for a Mac and a pack for Windows.

    python3 tools/packs.py --check                    0 when the names, the large pictures and each pack hold together
    python3 tools/packs.py --large                    make the pictures with 512 pixels again (needs rsvg-convert)
    python3 tools/packs.py --out <folder>             write the three archives
    python3 tools/packs.py --look <file> <picture>    every size that an .icns, an .ico or a program of Windows holds, on light and dark

The website and the release take the archives from archives(); nothing of them stands in the repository. design/names.json has
the names under which programs of Linux ask for an icon, by the freedesktop icon naming specification and as GNOME and KDE
use them beside it: {context: {icon: [names]}}.
"""
import argparse
import json
import re
import struct
import subprocess
import sys
import zlib
from hashlib import sha256
from pathlib import Path

from common.shell import ROOT, Refused, archive, save

NAMES, LARGE = "design/names.json", "install/mac"
CONTEXTS = {"places": "Places", "devices": "Devices", "mimetypes": "MimeTypes", "apps": "Applications"}
# Folder of the theme, the drawing in it, and the sizes that it is for: 22 pixels get the drawing for 24, and all above it the main one.
DRAWN = (("16", ".16", 16, 8, 16), ("20", ".20", 20, 17, 20), ("24", ".24", 24, 21, 24), ("scalable", "", 48, 25, 1024))
THEMES = {"ImpossibleIcons": ("Impossible Icons", "Adwaita,breeze,hicolor"), "ImpossibleIcons-Dark": ("Impossible Icons Dark", "Adwaita,breeze-dark,hicolor")}
MANY = 20_000     # pictures in one file that is looked at: a large library of Windows has 4,000
# What an .icns of macOS 14 holds: 16 and 32 as pixels, the others as PNG. The second of a pair is the one for sharp screens.
ICNS = (("ic04", 16), ("ic11", 32), ("ic05", 32), ("ic12", 64), ("ic07", 128), ("ic13", 256), ("ic08", 256), ("ic14", 512), ("ic09", 512))


def names(root):
    """{context: {icon: [names]}}, or Refused with what is wrong."""
    def once(pairs):
        if len(dict(pairs)) != len(pairs):
            raise Refused(f"{NAMES}: {', '.join(sorted({k for k, _ in pairs if [n for n, _ in pairs].count(k) > 1}))} stands twice")
        return dict(pairs)
    said, icons, seen = json.loads((root / NAMES).read_text(), object_pairs_hook=once), json.loads((root / "catalogue.json").read_bytes())["icons"], {}
    if set(said) != set(CONTEXTS):
        raise Refused(f"{NAMES}: the contexts are {', '.join(CONTEXTS)}")
    for context, rows in said.items():
        for icon, given in rows.items():
            if icon not in icons:
                raise Refused(f"{NAMES}: {icon} is no icon of catalogue.json")
            if not isinstance(given, list):
                raise Refused(f"{NAMES}: the names of {icon} are no list")
            if not given:
                raise Refused(f"{NAMES}: {icon} has no name")
            for name in given:
                if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9+._-]*", name):
                    raise Refused(f"{NAMES}: {name!r} is no name of an icon")
                if name in seen:
                    raise Refused(f"{NAMES}: {name} belongs to {seen[name]} and to {icon}")
                seen[name] = icon
    return said


def linux(root, files):
    """{path: bytes} of the two themes. A second name is a second copy: not every program that opens a ZIP makes links."""
    made, said = {}, names(root)
    for theme, (title, others) in THEMES.items():
        rows = [(f"{folder}/{context}", variant, context, sizes) for folder, variant, *sizes in DRAWN for context in CONTEXTS]
        index = ["[Icon Theme]", f"Name={title}", "Comment=Icons of the Impossible family, drawn for each size", f"Inherits={others}", "Example=folder", "Directories=" + ",".join(path for path, *_ in rows)]
        for path, variant, context, (size, least, most) in rows:
            index += ["", f"[{path}]", f"Context={CONTEXTS[context]}", f"Size={size}", "Type=Scalable", f"MinSize={least}", f"MaxSize={most}"]
            for icon, given in said[context].items():
                made |= {f"{theme}/{path}/{name}.svg": files[f"svg/{icon}{variant}.svg"] for name in given}
        made[f"{theme}/index.theme"] = ("\n".join(index) + "\n").encode()
    return made


def pixels(png):
    """The four channels of a PNG as the renderer writes it: 8 bits, RGBA, not interlaced."""
    at, data, head = 8, b"", None
    while at < len(png):
        size, kind = struct.unpack(">I4s", png[at:at + 8])
        head, data = png[at + 8:at + 8 + size] if kind == b"IHDR" else head, data + png[at + 8:at + 8 + size] * (kind == b"IDAT")
        at += 12 + size
    wide, high, *form = struct.unpack(">IIBBBBB", head)
    if form != [8, 6, 0, 0, 0]:
        raise Refused(f"a PNG of another form: {form}")
    raw, line, out = zlib.decompress(data), bytearray(wide * 4), bytearray()
    for y in range(high):
        way, now = raw[y * (wide * 4 + 1)], bytearray(raw[y * (wide * 4 + 1) + 1:(y + 1) * (wide * 4 + 1)])
        if way == 2:
            now = bytearray(a + b & 255 for a, b in zip(now, line))
        elif way:     # each of these needs the pixel to the left as it is already
            now = bytearray(4) + now
            for x, up in enumerate(line, 4):
                left = now[x - 4]
                if way == 1:
                    now[x] = now[x] + left & 255
                elif way == 3:
                    now[x] = now[x] + (left + up) // 2 & 255
                else:
                    corner = line[x - 8] if x > 7 else 0
                    a, b, c = abs(up - corner), abs(left - corner), abs(left + up - 2 * corner)
                    now[x] = now[x] + (left if a <= b and a <= c else up if b <= c else corner) & 255
            now = now[4:]
        line = now
        out += now
    return [bytes(out[c::4]) for c in range(4)]


def packed(channel):
    """The run lengths of an .icns: three to 130 equal bytes in two, one to 128 others after their number."""
    out, plain, at = bytearray(), bytearray(), 0

    def rest():
        if plain:
            out.extend((len(plain) - 1, *plain))
            plain.clear()
    while at < len(channel):
        many = 1
        while many < 130 and channel[at + many:at + many + 1] == channel[at:at + 1]:
            many += 1
        if many > 2:
            rest()
            out.extend((many + 125, channel[at]))
        else:
            many = 1
            plain.append(channel[at])
            if len(plain) == 128:
                rest()
        at += many
    rest()
    return bytes(out)


def icns(pictures):
    """An .icns from {pixels: PNG}."""
    parts = b""
    for kind, size in ICNS:
        data = pictures[size]
        if kind in ("ic04", "ic05"):
            *colours, clear = pixels(data)     # macOS takes these colours as multiplied with their alpha; as they are in a PNG, each soft edge would shine white
            data = b"ARGB" + b"".join(packed(channel) for channel in (clear, *(bytes((c * a + 127) // 255 for c, a in zip(colour, clear)) for colour in colours)))
        parts += kind.encode() + struct.pack(">I", 8 + len(data)) + data
    return b"icns" + struct.pack(">I", 8 + len(parts)) + parts


def mac(root, files):
    sizes = sorted({size for _, size in ICNS})
    return {f"{icon}.icns": icns({size: (root / LARGE / f"512/{icon}.png").read_bytes() if size == 512 else files[f"png/{size}/{icon}.png"] for size in sizes}) for icon in json.loads((root / "catalogue.json").read_bytes())["icons"]}


def windows(root, files):
    return {p: c for p, c in files.items() if p.startswith("ico/")} | {name: (root / "install" / name).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n") for name in ("windows.ps1", "Install.cmd", "Remove.cmd")}


def archives(root, files):
    """{kind: ZIP} for a whole computer. files: what drawn() of tools/website.py gives."""
    own = {"LICENSE.txt": (root / "LICENSE").read_bytes()}
    text = lambda name: {"README.txt": (root / f"install/{name}.txt").read_bytes()}
    return {"linux": archive(linux(root, files) | {"install.sh": (root / "install/linux.sh").read_bytes()} | own | text("linux"), runs=["install.sh"]),
            "mac": archive(mac(root, files) | {"install.sh": (root / "install/mac.sh").read_bytes()} | own | text("mac"), runs=["install.sh"]), "windows": archive(windows(root, files) | own | text("windows"))}


# --- the pictures with 512 pixels ---

def drawings(root):
    import website
    return {p[4:-4]: c for p, c in website.drawn(root, website.rows(root)).items() if re.fullmatch(r"svg/[a-z0-9_]+[.]svg", p)}


def listed(root, made, pictures):
    return "".join(f"{sha256(made[n]).hexdigest()}  {sha256(pictures[n]).hexdigest()}  {n}\n" for n in sorted(made))


def large(root):
    made, folder = drawings(root), root / LARGE / "512"
    pictures = {n: subprocess.run(["rsvg-convert", "-w", "512", "-h", "512"], input=svg, capture_output=True, check=True).stdout for n, svg in made.items()}
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in pictures.items():
        save(folder / f"{name}.png", data)
    for old in folder.glob("*.png"):
        if old.stem not in made:
            old.unlink()
    save(root / LARGE / "SOURCES.sha256", listed(root, made, pictures))


def check(root):
    """What does not hold together, a line for each."""
    try:
        names(root)
    except (Refused, ValueError, OSError) as error:
        return [str(error)]
    made, folder = drawings(root), root / LARGE / "512"
    pictures = {p.stem: p.read_bytes() for p in folder.glob("*.png")}
    if set(pictures) != set(made):
        return [f"{LARGE}/512/{n}.png: {'no icon has this name' if n in pictures else 'is missing'}: run tools/packs.py --large" for n in sorted(set(pictures) ^ set(made))]
    if (root / LARGE / "SOURCES.sha256").read_text() != listed(root, made, pictures):
        return [f"{LARGE}: a picture is not made from the drawing that is here: run tools/packs.py --large"]
    return []


# --- a look into a file ---

def frames(data):
    """[(where, PNG or DIB)] of an .icns, an .ico or a program of Windows. The file is read and never started, each length in it is checked before it is used, and no part is copied: many entries can lead to one."""
    data = memoryview(data)

    def few(count):
        if count > MANY:
            raise Refused(f"there are more than {MANY} pictures")
        return count
    def cut(start, size, what):
        if start < 0 or size < 0 or start + size > len(data):
            raise Refused(f"{what} leads out of the file")
        return data[start:start + size]

    def take(form, start, what):
        return struct.unpack(form, cut(start, struct.calcsize(form), what))
    if data[:4] == b"icns":
        found, at = [], 8
        while at < len(data):
            kind, size = take(">4sI", at, "a part")
            if size < 8:
                raise Refused("a part has no length")
            part = cut(at + 8, size - 8, "a part")
            if part[:8] == b"\x89PNG\r\n\x1a\n" or part[:4] == b"ARGB":
                found.append((kind.decode("latin-1"), part))
                few(len(found))
            at += size
        return found
    if data[:4] == b"\0\0\1\0":
        return [("", cut(start, size, "a picture")) for *_, size, start in (take("<BBBBHHII", 6 + 16 * n, "the list") for n in range(few(take("<H", 4, "the list")[0])))]
    if data[:2] != b"MZ":
        raise Refused("this is no .icns, no .ico and no program of Windows")
    pe, = take("<I", 60, "the head")
    if cut(pe, 4, "the head") != b"PE\0\0":
        raise Refused("this program is not one of Windows")
    sections, optional = take("<H", pe + 6, "the head")[0], take("<H", pe + 20, "the head")[0]
    wide = take("<H", pe + 24, "the head")[0] == 0x20B
    home, _ = take("<II", pe + 24 + (112 if wide else 96) + 16, "the head")
    rows = [take("<IIII", pe + 24 + optional + 40 * n + 8, "a section") for n in range(sections)]

    def place(address):
        for virtual, start, size, raw in rows:
            if start <= address < start + max(virtual, size):
                return address - start + raw
        raise Refused("an address leads into no section")
    if not home:
        return []
    base = place(home)

    def under(at):
        named, plain = take("<HH", base + at + 12, "the resources")
        return [take("<II", base + at + 16 + 8 * n, "the resources") for n in range(named + plain)]

    def leaf(at, depth=0):
        while at & 0x80000000:
            here = base + (at & 0x7FFFFFFF)
            if depth > 3 or not any(take("<HH", here + 12, "the resources")):
                raise Refused("the resources lead nowhere")
            at, depth = take("<II", here + 16, "the resources")[1], depth + 1
        start, size = take("<II", base + at, "the resources")
        return cut(place(start), size, "a resource")
    kinds = {number: at & 0x7FFFFFFF for number, at in under(0) if at & 0x80000000}
    single, found = dict(under(kinds[3])) if 3 in kinds else {}, []
    for number, (_, at) in enumerate(under(kinds[14]) if 14 in kinds else [], 1):
        group = leaf(at)
        for n in range(struct.unpack("<H", group[4:6])[0] if len(group) > 5 else 0):
            row = group[6 + 14 * n:20 + 14 * n]
            if len(row) < 14 or (which := struct.unpack("<H", row[12:])[0]) not in single:
                raise Refused("a group names a picture that is not there")
            found.append((f"icon {number}", leaf(single[which])))
            few(len(found))
    return found


def picture(data):
    """One frame as an image of Pillow, at most 1024 pixels wide."""
    import io
    from PIL import Image
    data = bytes(data)
    if data[:4] == b"ARGB":
        channels, out, at = [], bytearray(), 4
        while at < len(data):
            much = data[at]
            out += data[at + 1:at + 2] * (much - 125) if much > 127 else data[at + 1:at + 2 + much]
            at += 2 if much > 127 else 2 + much
            if len(out) > 4 << 20:
                raise Refused("a picture has more than 1024 pixels on a side")
        side = round((len(out) / 4) ** .5)
        if not side or side > 1024 or side * side * 4 != len(out):
            raise Refused("a picture has another number of pixels than a square")
        clear, *colours = (out[n * side * side:(n + 1) * side * side] for n in range(4))
        channels = [Image.frombytes("L", (side, side), bytes(channel)) for channel in (clear, *(bytes(min(255, (c * 255 + a // 2) // a) if a else 0 for c, a in zip(colour, clear)) for colour in colours))]
        return Image.merge("RGBA", [*channels[1:], channels[0]])
    if data[:4] != b"\x89PNG":     # a DIB has no head of its own in an icon: an .ico of one picture gives it one
        if len(data) < 40 or not 0 < (side := struct.unpack("<i", data[4:8])[0]) <= 1024:
            raise Refused("a picture has no size")
        data = struct.pack("<HHHBBBBHHII", 0, 1, 1, side & 255, side & 255, 0, 0, 1, struct.unpack("<H", data[14:16])[0], len(data), 22) + data
    try:
        with Image.open(io.BytesIO(data)) as image:
            if max(image.size) > 1024:
                raise Refused(f"a picture has {image.size[0]} by {image.size[1]} pixels")
            return image.convert("RGBA")
    except Refused:
        raise
    except Exception as error:     # Pillow has many of them for a file that is damaged
        raise Refused(f"a picture cannot be read: {error}") from None


def look(path, out):
    """Writes the picture and gives what it shows: [(where, pixels)]."""
    import io
    from PIL import Image, ImageDraw
    if path.stat().st_size > 256 << 20:
        raise Refused("this file has more than 256 MB")
    shown, groups, much, gap = [], {}, 0, 16
    for where, data in frames(path.read_bytes()):
        image = picture(data)
        much += image.width * image.height
        if much > 50_000_000:
            raise Refused("there are too many pictures for one")
        shown.append((where, image))
        groups.setdefault(where if where.startswith("icon ") else "", []).append(image)
    if not shown:
        raise Refused("there is no icon in this file")
    rows = list(groups.values())
    wide, highs = max(gap + sum(image.width + gap for image in row) for row in rows), [max(image.height for image in row) + 2 * gap + 12 for row in rows]
    if wide * sum(highs) * 2 > 200_000_000:
        raise Refused("there are too many pictures for one")
    sheet, top = Image.new("RGB", (wide, 2 * sum(highs))), 0
    for ground, ink in (("#F3F3F3", "#1F1F1F"), ("#202020", "#F3F3F3")):
        for row, high in zip(rows, highs):     # an icon of a program is a row, the largest and the smallest on one line
            sheet.paste(Image.new("RGB", (wide, high), ground), (0, top))
            at, text, top = gap, ImageDraw.Draw(sheet), top + high
            for image in row:
                sheet.paste(image, (at, top - gap - image.height), image)
                text.text((at, top - gap + 2), str(image.width), fill=ink)
                at += image.width + gap
    data = io.BytesIO()
    sheet.save(data, "PNG")
    save(out, data.getvalue())
    return [(where, image.width) for where, image in shown]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    one = parser.add_mutually_exclusive_group(required=True)
    one.add_argument("--check", action="store_true")
    one.add_argument("--large", action="store_true")
    one.add_argument("--out", type=Path)
    one.add_argument("--look", type=Path, nargs=2, metavar=("FILE", "PICTURE"))
    given = parser.parse_args()
    try:
        if given.large:
            large(ROOT)
        if given.large or given.check:
            faults = check(ROOT)
            print("\n".join(faults) or f"packs: {sum(len(v) for rows in names(ROOT).values() for v in rows.values())} names for Linux, and each picture with 512 pixels is made from its drawing")
            return bool(faults)
        if given.look:
            for where, size in look(*given.look):
                print(f"{where} {size}".strip())
            return 0
        import website
        given.out.mkdir(parents=True, exist_ok=True)
        for kind, data in archives(ROOT, website.drawn(ROOT, website.rows(ROOT))).items():
            save(given.out / f"impossible-icons-{kind}.zip", data)
            print(f"impossible-icons-{kind}.zip {len(data) / 1e6:.1f} MB")
    except (Refused, OSError) as error:
        print(f"packs: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
