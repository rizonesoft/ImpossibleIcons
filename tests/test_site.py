import io
import json
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import release
import website
from common import shell
from common.test_common import Drift, Pages     # noqa: F401  the tests of the site kit


class Site(Pages):
    build = staticmethod(website.build)

    def test_every_drawing_to_take_has_real_colours(self):
        drawings = {p: c for p, c in self.files.items() if p.endswith(".svg")}
        self.assertGreater(len(drawings), 300)
        self.assertEqual([p for p, c in drawings.items() if b"palette:" in c], [])
        for path in ("download/impossible-icons.zip", "download/impossible-icons-svg.zip"):
            with zipfile.ZipFile(io.BytesIO(self.files[path])) as held:
                self.assertEqual([n for n in held.namelist() if n.endswith(".svg") and b"palette:" in held.read(n)], [])


    def test_the_downloads_and_the_newest_version(self):
        page = self.files["index.html"].decode()
        taken = re.findall(r'<a href="/(download/[^"]+)" download>', page)
        self.assertEqual(taken, [f"download/impossible-icons{kind}.zip" for kind in ("", "-svg", "-ico")])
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


del Pages     # it runs as Site, with the pages of this repository

if __name__ == "__main__":
    unittest.main()
