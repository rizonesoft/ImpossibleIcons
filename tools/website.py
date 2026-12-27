#!/usr/bin/env python3
"""icons.impossibleos.co, built whole from icons/, catalogue.json, docs/ and site/: python3 tools/website.py --out build/site"""
import json
import re
import struct
import sys
from functools import lru_cache
from html import escape

import contract
import contrast
import folders
import palette
from common.shell import Refused, archive, digest, main, slug
import packs
from pack_inputs import SIZES

ICO = (16, 20, 24, 32, 40, 48, 64, 128, 256)     # what an ICO holds; SIZES are those of the PNG files and of the slider
DRAWN = ("", ".24", ".20", ".16")     # the drawings of an icon
START, PROOF = 64, ("folder_pictures", "mail", "settings")


@lru_cache(maxsize=None)
def bitmap(size, data):
    """The picture as an icon holds it: 32 bits a pixel from the bottom up, and a mask of what is clear."""
    red, green, blue, alpha = packs.pixels(data)
    drawn, mask = bytearray(4 * size * size), b""
    drawn[::4], drawn[1::4], drawn[2::4], drawn[3::4] = blue, green, red, alpha
    rows, clear, wide = range(size - 1, -1, -1), alpha.translate(b"1" + b"0" * 255), (size + 31) // 32 * 32
    for y in rows:
        mask += int(clear[y * size:(y + 1) * size].ljust(wide, b"0"), 2).to_bytes(wide // 8, "big")
    return struct.pack("<IiiHHIIiiII", 40, size, 2 * size, 1, 32, 0, 0, 0, 0, 0, 0) + b"".join(drawn[4 * y * size:4 * (y + 1) * size] for y in rows) + mask


def ico(pictures):
    """An ICO of the PNG files. Only the one of 256 pixels stays a PNG: programs on the .NET Framework draw noise from a smaller one."""
    pictures = [(size, data if size > 255 else bitmap(size, data)) for size, data in pictures]
    head, body, at = struct.pack("<HHH", 0, 1, len(pictures)), b"", 6 + 16 * len(pictures)
    for size, data in pictures:
        head += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), at + len(body))
        body += data
    return head + body


def rows(root):
    listed = json.loads((root / "catalogue.json").read_bytes())
    drawn = {p.stem for p in (root / "icons/color/256").glob("*.png")}
    if drawn ^ listed["icons"].keys():
        raise Refused(f"catalogue.json and icons/color/ differ: {', '.join(sorted(drawn ^ listed['icons'].keys())[:5])}")
    for name in [*listed["icons"], *(c for c, _ in listed["categories"])]:
        slug(name)
    known = {name for name, _ in listed["categories"]}
    for name, row in listed["icons"].items():
        if row["category"] not in known:
            raise Refused(f"catalogue.json: {name} has the unknown category {row['category']}")
    return listed


def coloured(drawing, name, lookup, tokens):
    """The drawing with its colours in place of the names of the palette, which no browser knows."""
    done = palette.transform(drawing, lookup, token_theme="light", tokens=tokens, allow_literals=True)
    if b"palette:" in done:
        raise Refused(f"{name}: a name of the palette is left in it")
    return done


def address(name, pixels, ground=""):
    """The file that shows an icon in this many pixels: the PNG with just those, else the drawing for that size. ground is
    black or white for high contrast."""
    exact = pixels if pixels in (contrast.SIZES if ground else SIZES) else None
    if ground:
        return f"/contrast/{ground}/{exact}/{name}.png" if exact else f"/contrast/{ground}/svg/{name}{'.16' if pixels <= 20 else ''}.svg"
    return f"/png/{exact}/{name}.png" if exact else f"/svg/{name}{next((f'.{s}' for s in (16, 20, 24) if pixels <= s), '')}.svg"


def fits(size, ground=""):
    """For an icon shown at this size: which file on which screen, as rules of CSS, the first that holds. The pages are sent with
    them, and site/icons.js asks the browser with the very same ones, so both choose alike on every screen. * stands for the name.
    A PNG is for one ratio alone, without a tolerance: 24.02 pixels are 25 at some places of a page, and the PNG for 24 would be
    stretched there. A browser keeps the ratio as a number of 32 bits, and nine digits name each of those."""
    at = lambda pixels: f"{struct.unpack('f', struct.pack('f', pixels / size))[0]:.9g}dppx"
    exact = [(f"(resolution:{at(s)})", address("*", s, ground)) for s in (contrast.SIZES if ground else SIZES)]
    small = [(f"(max-resolution:{at(most)})", address("*", most - .5, ground)) for most in ((20,) if ground else (16, 20, 24))]
    return [*exact, *small, ("all", address("*", 1000, ground))]


def picture(name, size, more="", ground=""):
    """An icon at one size, with the file that fits() names for each kind of screen: the PNG with just its pixels, else the
    drawing. One srcset with all of them would leave the choice to the browser, and Chromium takes a larger one that it already
    has and scales it down."""
    *others, (_, last) = [(media, file.replace("*", name)) for media, file in fits(size, ground)]
    sources = "".join(f'<source media="{media}" srcset="{file}">' for media, file in others)
    return f'<picture>{sources}<img src="{last}" width="{size}" height="{size}" alt=""{more}></picture>'


def clear(name, title, files, size):
    """The icon for high contrast on its two grounds, and its files."""
    def one(ground):
        path = f"contrast/{ground}"
        get = lambda file, text, ending: f'<a class="btn" href="/{path}/{file}" download="{name}-{ground}{ending}">{text}<span class="sr"> on {ground}</span><small>{size(f"{path}/{file}")}</small></a>'
        copy = lambda variant, text: f'<button class="btn" type="button" data-copy="/{path}/svg/{name}{variant}.svg" data-is="{digest(files[f"{path}/svg/{name}{variant}.svg"])}">{text}<span class="sr"> on {ground}</span></button>'
        return (f'<div class="true" data-ground="{ground}">' + "".join(f"<figure>{picture(name, s, ground=ground)}<figcaption>{s}</figcaption></figure>" for s in contrast.SIZES) + "</div>"
                f'<div class="get" role="group" aria-label="{title} for a {ground} ground">' + get(f"svg/{name}.svg", "SVG", ".svg") + get(f"svg/{name}.16.svg", "SVG for 16", "-16.svg")
                + "".join(get(f"{s}/{name}.png", f"PNG {s}", f"-{s}.png") for s in contrast.SIZES) + copy("", "Copy the SVG") + copy(".16", "Copy for 16") + "</div>")
    whole = f"download/contrast/{name}.zip"
    take = lambda: f'<div class="get"><a class="btn" href="/{whole}" download="{name}-contrast.zip">All of these files<span class="sr"> for high contrast</span><small>{size(whole)}</small></a></div>'
    return f'<section class="clear"><h2>High contrast</h2>{take()}{one("black")}{one("white")}</section>' if f"contrast/black/svg/{name}.svg" in files else ""


def component(name, drawing, kind):
    """The drawing as a component: JSX names an attribute as JavaScript does, Vue takes it as it stands. Both hand on what their user gives them."""
    text, called = re.sub(r"<!--.*?-->", "", drawing.decode(), flags=re.S).strip(), "".join(part.capitalize() for part in name.split("_"))
    head, rest = text.split(">", 1)
    if kind == "vue":
        return f"<template>\n{head}>{rest}\n</template>\n"
    parts = re.split(r'("[^"]*")', f"{head} {{...props}}>{rest}")
    parts[::2] = [re.sub(r"(?<=\s)([a-z]+)((?:-[a-z]+)+)(?==)", lambda m: m[1] + "".join(p.capitalize() for p in m[2][1:].split("-")), part) for part in parts[::2]]
    return f"export default function {called}(props) {{\n  return (\n{''.join(parts)}\n  );\n}}\n"


CODE = {"react": ("jsx", "Copy for React"), "vue": ("vue", "Copy for Vue")}


def article(name, row, near, files):
    title, png = escape(row["title"]), lambda s: picture(name, s)
    zoom = lambda s, note: f'<figure><img src="/png/{s}/{name}.png" width="{s}" height="{s}" alt="{title}, the pixels at {s}"><figcaption><b>{s} px</b><br>{note}</figcaption></figure>'
    html = f'<img src="{name}.svg" width="48" height="48" alt="{row["title"]}">'
    size = lambda path: f"{len(files[path]) / 1024:.1f} KB"
    get = lambda path, text: f'<a class="btn" href="/{path}" download>{text}<small>{size(path)}</small></a>'
    return (f'<article class="icon"><header><h1>{title}</h1><p>{escape(", ".join(row["words"]))}</p></header>'
            f'<section><h2>By day and by night</h2><div class="big"><div data-ground="light">{png(256)}</div><div data-ground="dark">{png(256)}</div></div></section>'
            f'<section><h2>Close up</h2><div class="near">{zoom(16, "A drawing of its own")}{zoom(20, "A drawing of its own")}{zoom(24, "A drawing of its own")}{zoom(48, "The main drawing")}</div></section>'
            '<section><h2>At its true size</h2><div class="true">' + "".join(f"<figure>{png(s)}<figcaption>{s}</figcaption></figure>" for s in SIZES if s < 128) + "</div></section>"
            f'<section><h2>In use</h2><div class="use"><div class="bar">{png(16)}{title}<i aria-hidden="true">&#8211;&#9633;&#10005;</i></div>'
            f'<div class="bar dark">{png(16)}{title}<i aria-hidden="true">&#8211;&#9633;&#10005;</i></div>'
            f'<div class="bar" aria-hidden="true">{picture("start", 24)}{picture("file_explorer", 24)}<span class="on">{png(24)}</span>{picture("settings", 24)}</div></div></section>'
            '<section><h2>Download</h2><div class="get">' + get(f"ico/{name}.ico", "ICO") + get(f"svg/{name}.svg", "SVG") + "".join(get(f"svg/{name}{d}.svg", f"SVG for {d[1:]}") for d in DRAWN[1:])
            + "".join(get(f"png/{s}/{name}.png", f"PNG {s}") for s in SIZES) + f'<button class="btn" type="button" data-copy="/svg/{name}.svg" data-is="{digest(files[f"svg/{name}.svg"])}">Copy the SVG</button>'
            + "".join(f'<button class="btn" type="button" data-copy="/code/{name}.{ending}" data-is="{digest(files[f"code/{name}.{ending}"])}">{text}</button>' for ending, text in CODE.values())
            + (f'<a class="btn" href="/make/?colour=blue&amp;face={name.removeprefix("folder_")}">Another colour</a>' if name in faces(files) else "") + "</div></section>"
            f'{clear(name, title, files, size)}'
            f'<section><h2>In a page</h2><div class="snip"><pre tabindex="0"><code>{escape(html)}</code></pre><button class="ib" type="button" aria-label="Copy the code" data-copy="{escape(html)}">{COPY[0]}</button></div></section>'
            '<section class="more"><h2>More like it</h2>' + "".join(f'<a href="/icons/{n}/">{picture(n, 32, " loading=lazy")}{escape(r["title"])}</a>' for n, r in near) + "</section></article>")


COPY = [""]


def drawn(root, listed):
    """{path: bytes} of every file of an icon that people take: its drawings, its pictures and one ICO."""
    lookup, tokens = palette.theme_lookup("light", palette.read(root / "palette.json")["roles"]), contract.load(root)[0]["tokens"]
    files = {}
    for name in listed["icons"]:
        folder = root / ("icons/apps" if (root / f"icons/apps/{name}.svg").exists() else "icons/src")
        pictures = []
        for variant in DRAWN:
            files[f"svg/{name}{variant}.svg"] = coloured((folder / f"{name}{variant}.svg").read_bytes(), f"{name}{variant}.svg", lookup, tokens)
        for size in SIZES:
            files[f"png/{size}/{name}.png"] = made = (root / f"icons/color/{size}/{name}.png").read_bytes()
            pictures.append((size, made))
        files[f"ico/{name}.ico"] = ico([p for p in pictures if p[0] in ICO])
    for key in contrast.wanted(root):
        for _, path, _, _ in contrast.places(key):
            files[f"contrast/{path}"] = (root / contrast.HERE / path).read_bytes()
    files["contrast/index.json"] = (root / contrast.HERE / "index.json").read_bytes()
    return files


def archives(root, files):
    """{kind: ZIP}: "" holds everything, "svg" the drawings, "ico" the ICO files, "contrast" the set for high contrast, and
    "windows", "mac" and "linux" the packs for a whole computer. The website and a release take the same."""
    licence = {"LICENSE.txt": (root / "LICENSE").read_bytes()}
    some = lambda kind: {p.removeprefix(f"{kind}/"): c for p, c in files.items() if p.startswith(f"{kind}/")}
    return {"": archive(files | licence | {"catalogue.json": (root / "catalogue.json").read_bytes()}), "svg": archive(some("svg") | licence), "ico": archive(some("ico") | licence), "contrast": archive(some("contrast") | licence)} | packs.archives(root, files)


def faces(files):
    """The folders of the set that /make/ gives another colour: every one that is closed."""
    return [p.removeprefix("svg/").removesuffix(".svg") for p in files if re.fullmatch(r"svg/folder_(?!open)[a-z_]+\.svg", p)]


def maker(site, icons, order):
    """/make/: the page that makes a folder. Its drawings keep the names of the palette that a colour of the folder changes."""
    root, tones = site.root, folders.tones(site.root)
    roles = palette.read(root / "palette.json")["roles"]
    names, held = next(iter(tones.values())).keys(), {}
    for name in order:
        if name not in faces(site.files):
            continue
        drawings = {}
        for variant in DRAWN:
            text = (root / f"icons/src/{name}{variant}.svg").read_text()
            drawings[variant] = re.sub(r"palette:([\w.]+)", lambda m: m[0] if m[1] in names else roles[m[1]]["light"], text)
        held[name.removeprefix("folder_")] = {"title": re.sub(r"\s*\bfolder\b\s*", "", icons[name]["title"], flags=re.I) or "None", "drawings": drawings}
    colours = json.loads((root / "design/folder-colours.json").read_bytes())["colours"]
    for name in ("signs.json", "letters.json", "make.js"):
        site.add(name, (root / "site" / name).read_bytes())
    data = {"colours": {key: {"title": row["title"], "tones": tones[key]} for key, row in colours.items()}, "faces": held, "ico": ICO, "signs": site.stamp("signs.json"), "letters": site.stamp("letters.json")}
    pick = lambda group, value, title, more: f'<label class="pick"><input type="radio" name="{group}" value="{value}"><img {more} width="48" height="48" alt="">{escape(title)}</label>'
    values = dict(search=site.icons["search"], made=json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
                  colours="".join(pick("colour", key, row["title"], f'data-colour="{key}"') for key, row in colours.items()),
                  faces=pick("face", "", "None", 'data-face="closed"') + "".join(pick("face", key, row["title"], f'data-face="{key}"') for key, row in held.items() if key != "closed"),
                  true="".join(f'<figure><canvas data-px="{s}" style="width:{s}px;height:{s}px" aria-hidden="true"></canvas><figcaption>{s}</figcaption></figure>' for s in (16, 20, 24, 32, 48, 64)),
                  files="".join(f'<button class="btn" type="button" data-take="svg{d.replace(".", " ")}">SVG for {d[1:]}</button>' for d in DRAWN[1:]) + "".join(f'<button class="btn" type="button" data-take="png {s}">PNG {s}</button>' for s in SIZES))
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], (root / "site/make.html").read_text())
    site.page("make/", f"Make a folder of your own, {site.name}", f"Make a folder icon in {len(colours)} colours with a symbol, letters or your own picture on it, and take it as ICO, SVG and PNG. Free, and made in your browser.",
              text, head=f'<link rel="stylesheet" href="{site.stamp("icons.css")}">\n<script src="{site.stamp("make.js")}" defer></script>\n', here="/make/")


def build(site):
    root, listed = site.root, rows(site.root)
    icons, COPY[0] = listed["icons"], site.icons["copy"]
    now = json.loads((root / "release.json").read_bytes())     # {} before the first release
    licence, files = (root / "LICENSE").read_bytes(), drawn(root, listed)
    order = [n for c, _ in listed["categories"] for n in sorted((n for n, r in icons.items() if r["category"] == c), key=lambda n: icons[n]["title"].lower())]
    packed = {f"download/impossible-icons{kind and '-' + kind}.zip": content for kind, content in archives(root, files).items()}
    for key in contrast.wanted(root):     # every file of one icon in one step
        packed[f"download/contrast/{key}.zip"] = archive({path: files[f"contrast/{path}"] for _, path, _, _ in contrast.places(key)} | {"LICENSE.txt": licence})
    for path, content in (files | packed).items():
        site.add(path, content)
    site.add("catalogue.json", (root / "catalogue.json").read_bytes())
    site.add("LICENSE.txt", licence)
    for name in ("icons.css", "icons.js", "copy.js", "silk-light.jpg", "silk-dark.jpg"):
        site.add(name, (root / "site" / name).read_bytes())
    for name in icons:
        for kind, (ending, _) in CODE.items():
            site.add(f"code/{name}.{ending}", component(name, files[f"svg/{name}.svg"], kind))
    maker(site, icons, order)
    head = f'<link rel="stylesheet" href="{site.stamp("icons.css")}">\n'
    copying = f'<script src="{site.stamp("copy.js")}" defer></script>\n'

    counted = {c: sum(r["category"] == c for r in icons.values()) for c, _ in listed["categories"]}
    chip = lambda c, text, n: f'<button type="button" data-in="{c}" aria-pressed="{"false" if c else "true"}">{escape(text)}<small>{n}</small></button>'
    clearer = set(contrast.wanted(root))
    cells = "".join(f'<a href="/icons/{n}/" data-name="{n}" data-is="{digest(files[f"svg/{n}.svg"])}" data-category="{icons[n]["category"]}"{" data-contrast" if n in clearer else ""} data-title="{escape(icons[n]["title"].lower().replace(",", "").replace("-", " "))}" data-words="{escape(" ".join(icons[n]["words"] + [n.replace("_", " ")]))}">'
                    f'{picture(n, START, " loading=lazy" if i > 40 else "")}<span>{escape(icons[n]["title"])}</span></a>' for i, n in enumerate(order))
    proof = "".join(picture(n, s) for n in PROOF for s in (96, 48, 32, 24, 16))
    values = dict(count=len(icons), proof=proof, copy=COPY[0], search=site.icons["search"], last=len(SIZES) - 1, start=SIZES.index(START), start_px=START, cells=cells, sizes=len(SIZES),
                  chips=chip("", "All", len(icons)) + "".join(chip(c, t, counted[c]) for c, t in listed["categories"]),
                  zip=f'{len(site.files["download/impossible-icons.zip"]) / 1e6:.0f}', svg=f'{len(site.files["download/impossible-icons-svg.zip"]) / 1e6:.1f}', ico=f'{len(site.files["download/impossible-icons-ico.zip"]) / 1e6:.1f}',
                  clear=len(clearer), contrast=f'{len(site.files["download/impossible-icons-contrast.zip"]) / 1e6:.1f}',
                  **{f"{kind}_mb": f'{len(site.files[f"download/impossible-icons-{kind}.zip"]) / 1e6:.1f}' for kind in ("windows", "mac", "linux")},
                  release=f'<p id="release">To name a version that never changes, take <a href="{escape(now["address"])}">version {escape(now["version"])}</a> of <time>{escape(now["date"])}</time>, with <a href="/docs/use/#is-what-i-downloaded-whole">checksums</a>, or one of <a href="{escape(now["address"].rpartition("/tag/")[0])}">all releases</a>.</p>' if now else "")
    rules = {"colour": {s: fits(s) for s in SIZES}, "contrast": {s: fits(s, "GROUND") for s in SIZES}}
    text = (root / "site/index.html").read_text().replace('id="grid"', f'id="grid" data-sizes="{json.dumps(SIZES)}" data-fits="{escape(json.dumps(rules, separators=(",", ":")))}"')
    for name, value in values.items():
        text = text.replace("{{" + name + "}}", str(value))
    if "{{" in text:
        raise Refused("site/index.html asks for something that is not made")
    site.page("", "Impossible Icons: colour icons drawn for every size", f"{len(icons)} free colour icons for programs, files, folders, settings and devices, as SVG, PNG and ICO. Search them, see them at every size and download them.",
              text + f'<script src="{site.stamp("icons.js")}"></script>\n', head=head + copying, here="/")
    titles = dict(listed["categories"])
    for i, name in enumerate(order):
        row = icons[name]
        same = [n for n in order if icons[n]["category"] == row["category"] and n != name]
        at = next((j for j, n in enumerate(same) if order.index(n) > i), 0)
        near = [(n, icons[n]) for n in (same[at:] + same[:at])[:8]]
        site.page(f"icons/{name}/", f"{row['title']} icon, {site.name}", f"The {row['title']} icon in SVG, PNG from 16 to 256 pixels and ICO, free to use. For {', '.join(row['words'][:4])}.",
                  f'<main id="main" tabindex="-1" class="wrap page"><p class="trail"><a href="/">All icons</a> / <a href="/?in={row["category"]}">{escape(titles[row["category"]])}</a></p>{article(name, row, near, site.files)}</main>', head=head + copying, here="/icons/")
    lists = "".join(f'<h2>{escape(t)}</h2><ul class="all">' + "".join(f'<li><a href="/icons/{n}/">{picture(n, 32, " loading=lazy")}{escape(icons[n]["title"])}</a></li>' for n in order if icons[n]["category"] == c) + "</ul>" for c, t in listed["categories"])
    site.page("icons/", f"All icons by name, {site.name}", f"The list of all {len(icons)} colour icons of Impossible Icons, by category.",
              f'<main id="main" tabindex="-1" class="wrap plain"><h1>All icons by name</h1><p class="lead">{len(icons)} icons in {len(listed["categories"])} categories.</p><div style="margin-top:34px">{lists}</div></main>', head=head, here="/icons/")


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
