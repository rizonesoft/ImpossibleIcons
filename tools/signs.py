#!/usr/bin/env python3
"""The signs that a folder on /make/ can carry, as data for the browser.

    python3 tools/signs.py --iodine <checkout of Iodine>      writes site/signs.json and site/letters.json again
    python3 tools/signs.py --check                            looks whether both are whole

site/signs.json holds every symbol of Iodine at the commit it names: its meaning and its drawings for 16 and 20, filled where Iodine has
that. site/letters.json holds the outlines of the letters of the font of the site kit, so a made folder needs no font."""
import json
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIGNS, LETTERS, FONT = ROOT / "site/signs.json", ROOT / "site/letters.json", ROOT / "tools/common/site/fonts/plus-jakarta-sans.woff2"
# What a drawing may be made of: it is put into a page and into the files that people take.
PIECE = re.compile(r'<(?:/(?:g|mask|defs)|(?:g|mask|defs|path|rect|circle|ellipse)(?: (?:d|fill|stroke|stroke-width|stroke-linecap|stroke-linejoin|stroke-dasharray|stroke-miterlimit|fill-rule|clip-rule|opacity|fill-opacity|stroke-opacity|transform|id|mask|maskUnits|x|y|width|height|rx|ry|r|cx|cy)="[-\w .,#()]*")*/?)>')


def fault(name, drawing):
    rest = PIECE.sub("", drawing)
    links = set(re.findall(r"url\(#([\w-]+)\)", drawing)) ^ set(re.findall(r' id="([\w-]+)"', drawing))
    other = re.findall(r"url\((?!#[\w-]+\))", drawing)
    return f"{name}: holds {rest[:40]!r}" if rest.strip() else f"{name}: a mask without its place, or a place without its mask" if links or other else "" if "<path" in drawing or "<rect" in drawing or "<circle" in drawing else f"{name}: is empty"


def signs(iodine):
    folder, made = iodine / "symbols", {}
    commit = subprocess.run(["git", "-C", iodine, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    if subprocess.run(["git", "-C", iodine, "status", "--short", "symbols"], capture_output=True, text=True, check=True).stdout:
        raise ValueError(f"{folder} has changes that no commit holds")
    for row in json.loads((folder / "index.json").read_text()):
        drawings = []
        for size in ("", ".20"):
            path = next(p for style in ("filled", "regular") for part in ("", "more/") if (p := folder / f"{part}{style}/{row['name']}{size}.svg").exists())
            drawings.append(re.sub(r"\s*data-layer=\"[^\"]*\"", "", re.sub(r"^<svg[^>]*>|</svg>$", "", path.read_text().strip())).replace(' fill="currentColor"', "").replace(' stroke="none"', ""))
            for mask in re.findall(r'<mask id="([^"]+)".*?</mask>', drawings[-1]):     # some masks are drawn and never used
                if f"url(#{mask})" not in drawings[-1]:
                    drawings[-1] = re.sub(rf'<mask id="{mask}".*?</mask>', "", drawings[-1])
            drawings[-1] = drawings[-1].replace("<defs></defs>", "")
        made[row["name"]] = [row["meaning"], *drawings]
    return {"from": f"https://github.com/rizonesoft/Iodine/tree/{commit}", "signs": made}


def letters():
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    font = TTFont(FONT)
    glyphs, made = font.getGlyphSet(location={"wght": 800}) if "fvar" in font else font.getGlyphSet(), {}
    for code, name in sorted(font.getBestCmap().items()):
        pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.0f}")
        glyphs[name].draw(pen)
        if pen.getCommands() and chr(code).isprintable():
            box = BoundsPen(glyphs)
            glyphs[name].draw(box)
            made[chr(code)] = [round(glyphs[name].width), round(box.bounds[1]), round(box.bounds[3]), pen.getCommands()]     # how wide, its foot and its top
    return {"font": sha256(FONT.read_bytes()).hexdigest(), "em": font["head"].unitsPerEm, "capital": font["OS/2"].sCapHeight, "letters": made}


def faults():
    held, text = json.loads(SIGNS.read_text()), json.loads(LETTERS.read_text())
    found = [f for name, (_, *drawings) in held["signs"].items() for d in drawings if (f := fault(name, d))]
    found += [f"{name}: a name is letters and numbers" for name in held["signs"] if not re.fullmatch(r"[A-Za-z0-9]+", name)]
    if len({n.lower() for n in held["signs"]}) != len(held["signs"]):
        found.append("two symbols have the same name in small letters, and the address uses those")
    if text["font"] != sha256(FONT.read_bytes()).hexdigest():
        found.append("site/letters.json is of another font than tools/common/site/fonts/: run python3 tools/signs.py --iodine <checkout of Iodine>")
    found += [f"the letter {c!r}: is no outline" for c, (*_, d) in text["letters"].items() if not re.fullmatch(r"[MLHVQCTSZ\d ,.-]+", d)]
    return found


def write(path, value):
    new = path.with_name(path.name + ".new")
    new.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n")
    new.replace(path)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--iodine":
        write(SIGNS, signs(Path(sys.argv[2])))
        write(LETTERS, letters())
    elif sys.argv[1:] != ["--check"]:
        sys.exit(__doc__)
    wrong = faults()
    print("\n".join(wrong[:20]) or f"{len(json.loads(SIGNS.read_text())['signs'])} symbols and {len(json.loads(LETTERS.read_text())['letters'])} letters, each whole")
    sys.exit(bool(wrong))
