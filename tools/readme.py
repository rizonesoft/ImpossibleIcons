#!/usr/bin/env python3
"""See tools/common/readme.py. Here: how many icons there are, all of them by category, and the newest release."""
import json
import sys

from common.readme import main
from common.shell import ROOT
from pack_inputs import SIZES


def own():
    now = json.loads((ROOT / "release.json").read_bytes())     # {} before the first release
    listed, home = json.loads((ROOT / "catalogue.json").read_bytes()), "https://icons.impossibleos.co/"
    icons = listed["icons"]
    names = lambda c: sorted((n for n, r in icons.items() if r["category"] == c), key=lambda n: icons[n]["title"].lower())
    picture = lambda n: f'<a href="{home}icons/{n}/"><img src="icons/color/32/{n}.png" width="32" height="32" alt="{icons[n]["title"]}" title="{icons[n]["title"]}"></a>'
    rows = "\n\n".join(f"**[{t}]({home}?in={c})**, {len(names(c))} icons<br>{' '.join(map(picture, names(c)))}" for c, t in listed["categories"])
    return {"badges": [["Icons", len(icons), home], ["Drawings", len(icons) * 4, "docs/sizes.md"], ["Sizes", "16 to 256 px", home]],
            "counts": f"**{len(icons)} icons, {len(icons) * 4} drawings.** Each comes as four SVG files, {len(SIZES)} PNG files from 16 to 256 pixels and one ICO.",
            "icons": rows,
            "release": f"**Newest release:** [{now['version']}]({now['address']}) of {now['date']}, with an archive of everything, one of the drawings, one of the ICO files, and checksums. [What changed](CHANGELOG.md)" if now else ""}


if __name__ == "__main__":
    sys.exit(main(own()))
