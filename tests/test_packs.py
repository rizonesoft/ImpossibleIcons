"""tools/packs.py: the packs for a whole computer. What a desktop, Windows and a Mac make of them is asked by packs.yml."""
import configparser
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import packs     # noqa: E402
import website     # noqa: E402
from common.shell import Refused     # noqa: E402


def program(groups, at=0x1000):
    """A program of Windows with nothing but icons in it: groups is [[(pixels, frame)]]."""
    frames = [frame for group in groups for _, frame in group]
    lists, number = [], 0
    for group in groups:
        rows = b""
        for size, frame in group:
            number += 1
            rows += struct.pack("<BBBBHHIH", size & 255, size & 255, 0, 0, 1, 32, len(frame), number)
        lists.append(struct.pack("<HHH", 0, 1, len(group)) + rows)
    leaves = [(3, n, data) for n, data in enumerate(frames, 1)] + [(14, n, data) for n, data in enumerate(lists, 1)]
    table = lambda rows: struct.pack("<IIHHHH", 0, 0, 0, 0, 0, len(rows)) + b"".join(struct.pack("<II", n, to) for n, to in rows)
    kinds = {kind: [n for k, n, _ in leaves if k == kind] for kind in (3, 14)}
    first = 16 + 8 * 2
    names = {3: first, 14: first + 16 + 8 * len(kinds[3])}
    tongue = names[14] + 16 + 8 * len(kinds[14])
    entry = tongue + 24 * len(leaves)
    data = entry + 16 * len(leaves)
    tree = table([(kind, 0x80000000 | names[kind]) for kind in (3, 14)])
    for kind in (3, 14):
        tree += table([(n, 0x80000000 | tongue + 24 * i) for i, (k, n, _) in enumerate(leaves) if k == kind])
    tree += b"".join(table([(1033, entry + 16 * i)]) for i in range(len(leaves)))
    rest = b""
    for _, _, content in leaves:
        tree += struct.pack("<IIII", at + data + len(rest), len(content), 0, 0)
        rest += content
    tree += rest
    head = b"MZ" + bytes(58) + struct.pack("<I", 64) + b"PE\0\0" + struct.pack("<HHIIIHH", 0x8664, 1, 0, 0, 0, 240, 2)
    optional = struct.pack("<H", 0x20B) + bytes(110) + bytes(16) + struct.pack("<II", at, len(tree)) + bytes(240 - 112 - 24)
    section = b".rsrc\0\0\0" + struct.pack("<IIII", len(tree), at, len(tree), 512) + bytes(16)
    return (head + optional + section).ljust(512, b"\0") + tree


class Packs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = website.drawn(ROOT, website.rows(ROOT))
        cls.zips = {kind: zipfile.ZipFile(io.BytesIO(data)) for kind, data in packs.archives(ROOT, cls.files).items()}
        cls.icons = json.loads((ROOT / "catalogue.json").read_bytes())["icons"]

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name)

    def test_the_repository_holds_together(self):
        self.assertEqual(packs.check(ROOT), [])

    def test_a_table_of_names_that_is_wrong_is_refused_by_name(self):
        (self.top / "design").mkdir()
        shutil.copy(ROOT / "catalogue.json", self.top)
        right = json.loads((ROOT / packs.NAMES).read_text())
        for change, said in ((lambda t: t["places"].update(no_icon=["x"]), "no_icon is no icon"), (lambda t: t["places"].update(mail=["folder"]), "folder belongs to folder_closed and to mail"),
                             (lambda t: t["places"].update(mail=[]), "mail has no name"), (lambda t: t["places"].update(mail="ab"), "the names of mail are no list"), (lambda t: t["places"].update(mail=["../x"]), "is no name of an icon"), (lambda t: t.pop("apps"), "the contexts are")):
            table = json.loads(json.dumps(right))
            change(table)
            (self.top / packs.NAMES).write_text(json.dumps(table))
            with self.subTest(said), self.assertRaisesRegex(Refused, said):
                packs.names(self.top)
        (self.top / packs.NAMES).write_text('{"places": {}, "places": {}}')
        self.assertRaisesRegex(Refused, "places stands twice", packs.names, self.top)

    def test_a_picture_that_is_old_missing_or_too_many_is_found(self):
        made = {p[4:-4]: c for p, c in self.files.items() if re.fullmatch(r"svg/[a-z0-9_]+[.]svg", p)}
        for name in ("catalogue.json", packs.NAMES):
            (self.top / name).parent.mkdir(exist_ok=True)
            shutil.copy(ROOT / name, self.top / name)
        shutil.copytree(ROOT / "install/mac", self.top / "install/mac")
        with mock.patch.object(packs, "drawings", lambda root: made):
            self.assertEqual(packs.check(self.top), [])
            with mock.patch.dict(made, mail=b"<svg/>"):     # drawn again, and its picture is the old one
                self.assertIn("a picture is not made from the drawing", packs.check(self.top)[0])
            mail = self.top / "install/mac/512/mail.png"
            mail.write_bytes((ROOT / "install/mac/512/music.png").read_bytes())
            self.assertIn("a picture is not made from the drawing", packs.check(self.top)[0])
            mail.rename(mail.with_name("nobody.png"))
            self.assertEqual([line.split(":")[0].split("/")[-1] for line in packs.check(self.top)], ["mail.png", "nobody.png"])

    def test_the_theme_has_every_file_that_it_names_and_no_other(self):
        held, names = self.zips["linux"], packs.names(ROOT)
        drawn = {"16": ".16", "20": ".20", "24": ".24", "scalable": ""}
        for theme in packs.THEMES:
            index = configparser.ConfigParser(interpolation=None)
            index.optionxform = str
            index.read_string(held.read(f"{theme}/index.theme").decode())
            folders = index["Icon Theme"]["Directories"].split(",")
            self.assertEqual(sorted(folders + ["Icon Theme"]), sorted(index.sections()))
            self.assertEqual(sorted(folders), sorted(f"{size}/{context}" for size in drawn for context in ("places", "devices", "mimetypes", "apps")))
            self.assertTrue(index["Icon Theme"]["Inherits"].endswith("hicolor"))
            want = {f"{theme}/index.theme"}
            for folder in folders:
                size, context = folder.split("/")
                self.assertEqual(index[folder]["Context"], {"places": "Places", "devices": "Devices", "mimetypes": "MimeTypes", "apps": "Applications"}[context])
                for icon, given in names[context].items():
                    for name in given:
                        want.add(f"{theme}/{folder}/{name}.svg")
                        self.assertEqual(held.read(f"{theme}/{folder}/{name}.svg"), self.files[f"svg/{icon}{drawn[size]}.svg"])
            self.assertEqual({n for n in held.namelist() if n.startswith(theme + "/")}, want)
            # each number of pixels has one folder of a context, so no loader has to choose
            for context in packs.CONTEXTS:
                for pixels in range(8, 513):
                    want_it = "16" if pixels <= 16 else "20" if pixels <= 20 else "24" if pixels <= 24 else "scalable"
                    self.assertEqual([f for f in folders if f.endswith(f"/{context}") and int(index[f]["MinSize"]) <= pixels <= int(index[f]["MaxSize"])], [f"{want_it}/{context}"], pixels)
        self.assertEqual({n.split("/")[0] for n in held.namelist()}, {*packs.THEMES, "install.sh", "README.txt", "LICENSE.txt"})

    def test_the_names_that_every_desktop_asks_for_lead_to_the_right_kind(self):
        at = {name: (context, icon) for context, rows in packs.names(ROOT).items() for icon, given in rows.items() for name in given}
        for name, icon in {"folder": "folder_closed", "user-home": "user_folder", "user-trash": "recycle_bin_empty", "user-trash-full": "recycle_bin_full", "user-desktop": "folder_desktop", "network-server": "network_computer",
                           "computer": "computer", "drive-harddisk": "drive_fixed", "drive-optical": "drive_optical", "printer": "device_printer", "input-keyboard": "device_keyboard", "battery": "device_battery",
                           "text-x-generic": "text_file", "text-html": "file_web", "image-x-generic": "file_image", "audio-x-generic": "file_audio", "video-x-generic": "file_video", "font-x-generic": "file_font",
                           "package-x-generic": "file_archive", "x-office-document": "file_document", "x-office-spreadsheet": "file_spreadsheet", "x-office-presentation": "file_presentation", "application-x-executable": "exe_default",
                           "utilities-terminal": "terminal", "accessories-calculator": "calculator", "web-browser": "browser", "system-file-manager": "file_explorer", "preferences-system": "settings"}.items():
            self.assertEqual(at[name][1], icon, name)
        for context, start in (("places", ("folder_", "user_", "network", "recycle_", "cloud_")), ("devices", ("device_", "drive_", "computer")), ("mimetypes", ("file_", "text_file", "exe_", "dll_"))):
            self.assertEqual([i for c, i in at.values() if c == context and not i.startswith(start)], [])

    def test_each_icns_holds_each_size_as_it_was_drawn(self):
        held = self.zips["mac"]
        self.assertEqual(sorted(held.namelist()), sorted([f"{n}.icns" for n in self.icons] + ["install.sh", "README.txt", "LICENSE.txt"]))
        want = {16: (16, 1), 32: (32, 1), 64: (32, 2), 128: (128, 1), 256: (256, 1), 512: (512, 1)}     # pixels: the size and the density of the reader that is not ours
        for name in sorted(self.icons)[::7] + ["mail"]:
            data = held.read(f"{name}.icns")
            self.assertEqual([kind for kind, _ in packs.frames(data)], [kind for kind, _ in packs.ICNS])
            source = {s: (ROOT / (f"install/mac/512/{name}.png" if s == 512 else f"icons/color/{s}/{name}.png")).read_bytes() for s in want}
            for (kind, frame), (_, size) in zip(packs.frames(data), packs.ICNS):
                with Image.open(io.BytesIO(source[size])) as same:
                    seen, same = packs.picture(frame), same.convert("RGBA")
                    self.assertEqual(seen.size, (size, size))
                    if kind in ("ic04", "ic05"):     # on the way through the alpha a faint pixel loses steps of its colour that nobody sees on a ground
                        self.assertEqual(seen.getchannel("A").tobytes(), same.getchannel("A").tobytes(), (name, kind))
                        for ground in ("black", "white"):
                            on = [Image.alpha_composite(Image.new("RGBA", seen.size, ground), one).convert("RGB") for one in (seen, same)]
                            self.assertLessEqual(max(high for _, high in ImageChops.difference(*on).getextrema()), 1, (name, kind, ground))
                    else:
                        self.assertEqual(seen.tobytes(), same.tobytes(), (name, kind))
            with Image.open(io.BytesIO(data)) as icon:     # Pillow reads the parts that are PNG
                self.assertLessEqual({(32, 32, 2), (128, 128, 1), (128, 128, 2), (256, 256, 1), (256, 256, 2), (512, 512, 1)}, set(icon.info["sizes"]))
        # iconutil of macOS shows 201, 255, 255 for a stored 104, 207, 249 with an alpha of 132: it divides, so the file holds the product
        dot = io.BytesIO()
        Image.new("RGBA", (16, 16), (104, 207, 249, 132)).save(dot, "PNG")
        whole = packs.icns({size: dot.getvalue() for size in want})
        self.assertEqual(whole[16:36], b"ARGB" + b"".join(bytes([255, v, 251, v]) for v in (132, 54, 107, 129)))
        self.assertEqual(packs.packed(b"aaab" + bytes(200) + b"xy"), bytes([128]) + b"a" + bytes([0]) + b"b" + bytes([255, 0, 195, 0, 1]) + b"xy")

    def test_the_pack_for_windows_has_each_icon_and_what_starts_it(self):
        held = self.zips["windows"]
        self.assertEqual(set(held.namelist()), {f"ico/{n}.ico" for n in self.icons} | {"windows.ps1", "Install.cmd", "Remove.cmd", "README.txt", "LICENSE.txt"})
        script = held.read("windows.ps1")
        self.assertTrue(script.isascii(), "Windows PowerShell reads a script without a mark in the letters of the country")
        self.assertEqual(script.count(b"\n"), script.count(b"\r\n"))
        asked = set(re.findall(r"'((?:drive|folder|recycle_bin)_\w+|computer|network|user_folder|control_panel)'", script.decode()))
        self.assertLessEqual(asked, set(self.icons))
        self.assertEqual(len(asked), 18)

    def test_the_guide_and_the_texts_say_the_same_steps(self):
        guide = re.split(r"(?m)^## ", (ROOT / "docs/use.md").read_text())
        whole = next(part for part in guide if part.startswith("How do I use the icons on my whole computer?"))
        for kind, steps in {"linux": ["sh install.sh", "sh install.sh --remove"], "mac": ["sh install.sh", "sh install.sh --remove", "Command-A", "Command-C", "Command-I", "Command-V", "press Delete"], "windows": ["Install.cmd", "Remove.cmd"]}.items():
            said = self.zips[kind].read("README.txt").decode()
            self.assertIn(f"/download/impossible-icons-{kind}.zip", whole)
            for step in steps:
                self.assertIn(step, said)
                self.assertIn(step, whole)
        self.assertIn(f"{sum(len(g) for rows in packs.names(ROOT).values() for g in rows.values())} names in all", whole)

    def look(self, name, data):
        (self.top / name).write_bytes(data)
        return subprocess.run([sys.executable, ROOT / "tools/packs.py", "--look", self.top / name, self.top / "seen.png"], capture_output=True, text=True)

    def test_a_look_shows_each_frame_at_its_true_size_on_both_grounds(self):
        png = {s: (ROOT / f"icons/color/{s}/mail.png").read_bytes() for s in (16, 32, 48, 256)}
        other = (ROOT / "icons/color/32/music.png").read_bytes()
        flat = lambda colour: struct.pack("<IiiHHIIiiII", 40, 16, 32, 1, 32, 0, 0, 0, 0, 0, 0) + bytes(colour) * 256 + bytes(64)     # a DIB, as programs have them
        done = {"mail.ico": (self.files["ico/mail.ico"], [16, 20, 24, 32, 40, 48, 64, 128, 256], 1), "mail.icns": (self.zips["mac"].read("mail.icns"), [s for _, s in packs.ICNS], 1),
                "two.exe": (program([[(16, png[16]), (32, png[32]), (256, png[256])], [(32, other), (16, flat((0, 0, 255, 255)))]]), [16, 32, 256, 32, 16], 2)}
        for name, (data, sizes, rows) in done.items():
            with self.subTest(name):
                said = self.look(name, data)
                self.assertEqual((said.returncode, [int(line.split()[-1]) for line in said.stdout.splitlines()]), (0, sizes), said.stderr)
                with Image.open(self.top / "seen.png") as seen:
                    seen = seen.convert("RGB")
                    grounds = [seen.getpixel((1, 1)), seen.getpixel((1, seen.height - 1))]
                    self.assertEqual(grounds, [(0xF3,) * 3, (0x20,) * 3])
                    first = max(sizes) + 2 * 16 + 12 if rows == 1 else 256 + 44
                    for half, ground in enumerate(grounds):
                        at, bottom = 16, half * seen.height // 2 + first - 16
                        for size in sizes[:3] if rows == 2 else sizes:
                            with Image.open(ROOT / ("install/mac/512/mail.png" if size == 512 else f"icons/color/{size}/mail.png")) as drawn:
                                want = Image.new("RGB", drawn.size, ground)
                                want.paste(drawn, (0, 0), drawn.convert("RGBA"))
                            self.assertEqual(seen.crop((at, bottom - size, at + size, bottom)).tobytes(), want.tobytes(), (name, size, half))
                            at += size + 16
                    if rows == 2:
                        self.assertEqual(seen.getpixel((16 + 32 + 16 + 8, 300 + 76 - 16 - 8)), (255, 0, 0))     # the DIB, in the row of its own group

    def test_a_file_that_is_damaged_or_no_icon_costs_nothing(self):
        (self.top / "seen.png").write_bytes(b"what was there")
        ico, icns, exe = self.files["ico/mail.ico"], self.zips["mac"].read("mail.icns"), program([[(16, (ROOT / "icons/color/16/mail.png").read_bytes())]])
        big = io.BytesIO()
        Image.new("RGBA", (3000, 8)).save(big, "PNG")
        wrong = {"empty": b"", "text": b"hello", "short.ico": ico[:300], "far.ico": ico[:18] + b"\xff\xff\xff\x7f" + ico[22:], "short.icns": icns[:-9], "zero.icns": icns[:12] + bytes(4) + icns[16:], "none.icns": icns[:8],
                 "short.exe": exe[:-40], "head.exe": exe[:70], "loop.exe": exe[:512 + 20] + struct.pack("<I", 0x80000000) + exe[512 + 24:], "big.icns": b"icns" + bytes(4) + b"ic07" + struct.pack(">I", 8 + len(big.getvalue())) + big.getvalue(),
                 "rle.icns": b"icns" + bytes(4) + b"ic04" + struct.pack(">I", 15) + b"ARGB\xff\x00\x01"}
        for name, data in wrong.items():
            with self.subTest(name):
                said = self.look(name, data)
                self.assertEqual((said.returncode, said.stdout, (self.top / "seen.png").read_bytes()), (1, "", b"what was there"))
                self.assertRegex(said.stderr, r"\Apacks: [^\n]+\n\Z")

    def test_a_small_file_with_many_entries_costs_little(self):
        # Many entries can lead to one picture: they are counted before one is decoded, and none is a copy.
        dot = io.BytesIO()
        Image.new("RGBA", (256, 256)).save(dot, "PNG")
        def ico(count):
            return struct.pack("<HHH", 0, 1, count) + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(dot.getvalue()), 6 + 16 * count) * count + dot.getvalue()
        self.assertEqual(len({f.obj is not None and bytes(f) for _, f in packs.frames(ico(64))}), 1)
        for name, data, said in (("many.ico", ico(65535), "more than 20000 pictures"), ("large.ico", ico(900), "too many pictures"), ("bomb.icns", b"icns" + bytes(4) + b"ic04" + struct.pack(">I", 12 + 80_000) + b"ARGB" + b"\xff\0" * 40_000, "more than 1024 pixels")):
            with self.subTest(name):
                seen = self.look(name, data)
                self.assertEqual((seen.returncode, (self.top / "seen.png").exists()), (1, False))
                self.assertIn(said, seen.stderr)


if __name__ == "__main__":
    unittest.main()
