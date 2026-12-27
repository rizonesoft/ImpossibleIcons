import io
import json
import re
import shutil
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))


import packs
import release
import website
from common import shell
from common.test_common import Archive, Container, Drift, Newest, Pages     # noqa: F401  the tests of the site kit


class Site(Pages):
    build = staticmethod(website.build)

    def test_every_drawing_to_take_has_real_colours(self):
        drawings = {p: c for p, c in self.files.items() if p.endswith(".svg")}
        self.assertGreater(len(drawings), 300)
        self.assertEqual([p for p, c in drawings.items() if b"palette:" in c], [])
        for path in ("download/impossible-icons.zip", "download/impossible-icons-svg.zip"):
            with zipfile.ZipFile(io.BytesIO(self.files[path])) as held:
                self.assertEqual([n for n in held.namelist() if n.endswith(".svg") and b"palette:" in held.read(n)], [])


    def test_a_png_is_for_a_screen_with_just_its_pixels(self):
        kept = lambda ratio: struct.unpack("f", struct.pack("f", ratio))[0]     # as a browser keeps it

        def file(size, ratio, ground=""):
            for media, name in website.fits(size, ground):
                asked = re.fullmatch(r"\((max-)?resolution:([\d.]+)dppx\)", media)
                if not asked or (kept(ratio) <= kept(float(asked[2])) if asked[1] else kept(ratio) == kept(float(asked[2]))):
                    return name
        for size, ratio, ground, wanted in ((24, 1, "", "/png/24/*.png"), (24, 1.00103, "", "/svg/*.svg"), (24, .99897, "", "/svg/*.24.svg"), (60, 1.0667, "", "/svg/*.svg"), (24, 1.00103, "black", "/contrast/black/svg/*.svg"),
                                            (20, 1.2000000476837158, "", "/png/24/*.png"), (16, 1.25, "", "/png/20/*.png"), (60, 1.0666667222976685, "", "/png/64/*.png"), (16, 1.25, "white", "/contrast/white/svg/*.16.svg")):
            self.assertEqual(file(size, ratio, ground), wanted, (size, ratio, ground))
        beside = lambda ratio, step: struct.unpack("f", struct.pack("I", struct.unpack("I", struct.pack("f", ratio))[0] + step))[0]
        for ground, sizes in (("", website.SIZES), ("black", website.contrast.SIZES), ("white", website.contrast.SIZES)):     # each PNG at its own ratio, and at the nearest numbers on both sides never
            for size in website.SIZES:
                for pixels in sizes:
                    self.assertRegex(file(size, pixels / size, ground), rf"/{pixels}/\*\.png$")
                    for near in (beside(pixels / size, 1), beside(pixels / size, -1), pixels / size * 1.00003):
                        self.assertTrue(file(size, near, ground).endswith(".svg"), (size, pixels, near, ground))

    def test_the_downloads_and_the_newest_version(self):
        page = self.files["index.html"].decode()
        taken = re.findall(r'<a href="/(download/[^"]+)" download>', page)
        self.assertEqual(taken, [f"download/impossible-icons{kind}.zip" for kind in ("-windows", "-mac", "-linux", "", "-svg", "-ico", "-contrast")])
        self.assertLessEqual({*taken, "catalogue.json"}, self.files.keys())
        for name, content in release.archives(shell.ROOT, "1.2.3").items():     # each address has its own archive, the one of a release
            self.assertEqual(self.files["download/" + name.replace("-1.2.3", "")], content, name)
        self.assertIn('<a href="/catalogue.json">', page)
        self.assertEqual(self.files["catalogue.json"], (shell.ROOT / "catalogue.json").read_bytes())
        now = json.loads((shell.ROOT / "release.json").read_bytes())
        self.assertEqual(page.count('id="release"'), bool(now))     # before the first release the page says nothing of one
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "copy"
            shutil.copytree(shell.ROOT, root, ignore=shutil.ignore_patterns(".*", "build", "node_modules", "__pycache__"))
            for named in ({}, {"version": "1.2.3", "date": "2026-12-25", "address": "https://github.com/a/b/releases/tag/v1.2.3"}):
                (root / "release.json").write_text(json.dumps(named))
                site = shell.Site(root, "0" * 40)
                website.build(site)
                said = site.finish()["index.html"].decode()
                self.assertEqual(re.findall(r'<p id="release">.*?<a href="([^"]+)">version ([^<]+)</a> of <time>([^<]+)</time>', said), [(named["address"], named["version"], named["date"])] if named else [])
                self.assertEqual('<a href="https://github.com/a/b/releases">all releases</a>' in said, bool(named))

    def test_an_ico_is_the_png_files_in_the_form_that_every_program_reads(self):
        for path in [p for p in self.files if p.startswith("ico/")]:
            data, name = self.files[path], path[4:-4]
            sizes = [struct.unpack_from("<BBBBHHII", data, 6 + 16 * n) for n in range(struct.unpack_from("<H", data, 4)[0])]
            self.assertEqual([one[0] or 256 for one in sizes], list(website.ICO), name)
            for wide, *_, size, at in sizes:
                part, s, drawn = data[at:at + size], wide or 256, self.files[f"png/{wide or 256}/{name}.png"]
                if s == 256:
                    self.assertEqual(part, drawn)
                    continue
                self.assertEqual((struct.unpack_from("<IiiHH", part), len(part)), ((40, s, 2 * s, 1, 32), 40 + 4 * s * s + (s + 31) // 32 * 4 * s), (name, s))
                r, g, b, a = packs.pixels(drawn)
                up = lambda channel: b"".join(bytes(channel[y * s:y * s + s]) for y in range(s - 1, -1, -1))     # a bitmap begins with its lowest row
                self.assertEqual([part[40 + n:40 + 4 * s * s:4] for n in range(4)], [up(b), up(g), up(r), up(a)], (name, s))
                rows, clear = part[40 + 4 * s * s:], (s + 31) // 32 * 4
                mask = "".join(f"{int.from_bytes(rows[y * clear:y * clear + clear]):0{8 * clear}b}"[:s] for y in range(s))
                self.assertEqual(mask, "".join("0" if n else "1" for n in up(a)), (name, s))

    def test_an_archive_holds_every_file_of_every_icon(self):
        """What the catalogue names and the page of an icon offers, byte for byte, and nothing else."""
        one = lambda n: [f"svg/{n}.svg", f"svg/{n}.24.svg", f"svg/{n}.20.svg", f"svg/{n}.16.svg", f"ico/{n}.ico"] + [f"png/{s}/{n}.png" for s in (16, 20, 24, 32, 40, 48, 60, 64, 72, 80, 96, 128, 256)]
        names = json.loads(self.files["catalogue.json"])["icons"]
        clear = {n: [f"contrast/{g}/{p}" for g in ("black", "white") for p in (f"svg/{n}.svg", f"svg/{n}.16.svg", *(f"{s}/{n}.png" for s in (16, 24, 32, 48)))]
                 for n, row in names.items() if row["category"] != "programs"}
        set_ = {path: path for paths in (*clear.values(), ["contrast/index.json"]) for path in paths}
        whole = {path: path for name in names for path in one(name)} | set_ | {"LICENSE.txt": "LICENSE.txt", "catalogue.json": "catalogue.json"}
        drawn = {path.removeprefix("svg/"): path for path in whole if path.startswith("svg/")} | {"LICENSE.txt": "LICENSE.txt"}
        windows = {path.removeprefix("ico/"): path for path in whole if path.startswith("ico/")} | {"LICENSE.txt": "LICENSE.txt"}
        for path, wanted in {"download/impossible-icons.zip": whole, "download/impossible-icons-svg.zip": drawn, "download/impossible-icons-ico.zip": windows,
                             "download/impossible-icons-contrast.zip": {path.removeprefix("contrast/"): path for path in set_} | {"LICENSE.txt": "LICENSE.txt"}}.items():
            with zipfile.ZipFile(io.BytesIO(self.files[path])) as held:
                self.assertEqual(sorted(held.namelist()), sorted(wanted))
                self.assertEqual([n for n in held.namelist() if held.read(n) != self.files[wanted[n]]], [])
        for name, paths in clear.items():     # and all of one icon for high contrast, in one step
            with zipfile.ZipFile(io.BytesIO(self.files[f"download/contrast/{name}.zip"])) as held:
                self.assertEqual({n: held.read(n) for n in held.namelist()}, {p.removeprefix("contrast/"): self.files[p] for p in paths} | {"LICENSE.txt": self.files["LICENSE.txt"]})
        self.assertEqual(sorted(p for p in self.files if p.startswith("download/contrast/")), sorted(f"download/contrast/{n}.zip" for n in clear))
        for name in names:
            page = self.files[f"icons/{name}/index.html"].decode()
            self.assertEqual(f'href="/download/contrast/{name}.zip" download="{name}-contrast.zip"' in page, name in clear, name)
            self.assertEqual([p for p in one(name) if f'href="/{p}" download' not in page], [], name)
            self.assertEqual([p for p in clear.get(name, []) if f'href="/{p}" download="{name}-' not in page], [], name)
            self.assertEqual('<section class="clear">' in page, name in clear, name)     # a program keeps its colour icon
            self.assertIn(f'data-copy="/svg/{name}.svg" data-is="{shell.digest(self.files[f"svg/{name}.svg"])}"', page)


del Pages     # it runs as Site, with the pages of this repository

if __name__ == "__main__":
    unittest.main()
