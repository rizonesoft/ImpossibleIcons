import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import website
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


del Pages     # it runs as Site, with the pages of this repository

if __name__ == "__main__":
    unittest.main()
