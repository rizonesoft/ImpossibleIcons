#!/usr/bin/env python3
"""The tones of a folder in each colour of design/folder-colours.json, for the page that makes one: python3 tools/folders.py --check

A folder is lit from above: its front, its back and its edges are tones of one colour, and the yellow of the palette says how far they
lie apart. Another colour turns the hue of each and moves all of them by the same step, so the light stays. A sign is a deep tone."""
import json
import math
import sys
from pathlib import Path

import palette

ROOT = Path(__file__).resolve().parent.parent
BODY = ("manila.highlight", "manila.paper", "manila.reflected", "manila.front.top", "manila.front.bottom", "accent.amber", "manila.back.top", "manila.back.bottom", "manila.edge", "manila.open", "manila.tab")
SIGN = {"folder.glyph.top": .43, "folder.glyph.bottom": .31, "blue.600": .39, "blue.700": .36, "folder.screenshots": .36}     # how light each tone of a sign is
DRAWN = ("blue.700", "folder.glyph.bottom")     # the tones, above and below, of a sign that the page draws
STANDS_OUT = 3


def oklch(colour):
    r, g, b = (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    l, m, s = (math.cbrt(v) for v in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    a, b = 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s
    return .2104542553 * l + .793617785 * m - .0040720468 * s, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def colour(light, strength, hue):
    """The colour as #RRGGBB; one that no screen shows gets weaker until it does, and keeps its light and its hue."""
    while True:
        a, b = strength * math.cos(math.radians(hue)), strength * math.sin(math.radians(hue))
        l, m, s = (v ** 3 for v in (light + .3963377774 * a + .2158037573 * b, light - .1055613458 * a - .0638541728 * b, light - .0894841775 * a - 1.291485548 * b))
        rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s)
        if strength <= 0 or all(-.0005 <= v <= 1.0005 for v in rgb):
            return "#" + "".join(f"{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02X}" for v in (min(1, max(0, v)) for v in rgb))
        strength -= .002


def contrast(one, other):
    def light(c):
        r, g, b = (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
        return .2126 * r + .7152 * g + .0722 * b
    a, b = sorted((light(one), light(other)))
    return (b + .05) / (a + .05)


def tones(root):
    """{colour: {name of the palette: #RRGGBB}} for every name that a colour of the folder changes."""
    roles, listed, made = palette.read(root / "palette.json")["roles"], json.loads((root / "design/folder-colours.json").read_bytes())["colours"], {}
    yellow = {name: roles[name]["light"] for name in (*BODY, *SIGN)}
    order = sorted(BODY, key=lambda n: oklch(yellow[n])[0])
    for key, row in listed.items():
        own = {}
        if "hue" in row:
            for name in BODY:
                light, strength, _ = oklch(yellow[name])
                own[name] = colour(min(.985, light + row["lighter"] * min(1, (1 - light) / .1)), strength * row["strength"], row["hue"])
            for name, light in SIGN.items():
                while min(contrast(colour(light, .17 * row["strength"], row["hue"]), own[ground]) for ground in ("manila.front.top", "manila.front.bottom")) < STANDS_OUT + .1 and light > .1:
                    light -= .01     # deeper until it stands out
                own[name] = colour(light, .17 * row["strength"], row["hue"])
        now = made[key] = yellow | own
        if [n for n in order if n in BODY] != sorted(BODY, key=lambda n: (round(oklch(now[n])[0], 2), order.index(n))) and "hue" in row:
            lights = [round(oklch(now[n])[0], 2) for n in order]
            if lights != sorted(lights):
                raise ValueError(f"{key}: its tones are not in the order of the yellow folder: {dict(zip(order, lights))}")
        for sign in SIGN if "hue" in row else DRAWN:     # the faces of the yellow folder are the icons of the set
            for ground in ("manila.front.top", "manila.front.bottom"):
                if contrast(now[sign], now[ground]) < STANDS_OUT:
                    raise ValueError(f"{key}: {sign} on {ground} is {contrast(now[sign], now[ground]):.2f} to 1, and {STANDS_OUT} is the least")
    return made


if __name__ == "__main__":
    try:
        print(f"{len(tones(ROOT))} colours, each with the light of the yellow folder and a sign that stands out")
    except ValueError as e:
        sys.exit(str(e))
