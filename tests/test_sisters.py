"""tests/sisters.py: what is said of the kit in the other repositories is true of the kit as it is, or it is refused."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sisters

GOOD = "import unittest\nfrom pathlib import Path\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual(Path('tools/common/a.py').read_text(), 'new')\n    def test_b(self): self.assertFalse(Path('tools/common/gone.py').exists())\n"


class Sisters(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name)
        for name in sisters.SISTERS.values():
            self.commit(self.top / name, {"tools/common/a.py": "old", "tools/common/gone.py": "old", ".gitignore": "*.pyc\n", "tests/__init__.py": "", "tests/test_site.py": GOOD})
        self.root = self.top / "Icons"
        self.commit(self.root, {"tools/common/a.py": "new", "docs/reviews/x": ""})
        for name, value in (("ROOT", self.root), ("RECORD", self.root / "docs/reviews/site-kit.json")):
            patch = mock.patch.object(sisters, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def commit(self, where, files):
        for path, text in files.items():
            (where / path).parent.mkdir(parents=True, exist_ok=True)
            (where / path).write_text(text)
        for words in (["init", "-qb", "main"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t.invalid", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", where, *words], check=True, capture_output=True)

    def run_it(self, *words):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = sisters.main([str(w) for w in words], str(self.top), self.show)
        return code, out.getvalue()

    def show(self, number):
        name = {"1": "cursors", "2": "screensavers", "3": "sounds", "4": "wallpapers"}.get(number, "brand")
        commit = json.loads(sisters.RECORD.read_text())["commit"][:7]
        return f"=== BEGIN\n| {number}  2026-12-25T05:30:56Z  impossible/icons to impossible/{name}  request open: Site kit: copy tools/common of Icons {commit} (newer than 2f8b515)\n| \n| Please copy it.\n=== END"

    def test_the_record_is_whole_or_refused(self):
        self.assertEqual(self.run_it("--check")[0], 1)     # there is none
        code, said = self.run_it("--run")
        self.assertEqual(code, 0, said)
        self.assertEqual({r["passed"] for r in json.loads(sisters.RECORD.read_text())["sisters"].values()}, {2})
        self.assertEqual(self.run_it("--check")[0], 0)
        code, said = self.run_it("--offered")
        self.assertEqual((code, said.count("nobody asked")), (1, 4))     # run in all four, and not yet offered
        self.assertRaises(SystemExit, self.run_it, "--asked", "5")     # to somebody else
        self.assertEqual(self.run_it("--asked", "1", "2", "3")[0], 1)     # three of four
        self.assertEqual(self.run_it("--asked", "4")[0], 0)
        self.assertEqual(self.run_it("--offered")[0], 0)
        self.commit(self.root, {"tools/common/a.py": "newer"})     # one change of the kit, and every word of it is old
        code, said = self.run_it("--check")
        self.assertEqual(code, 1)
        self.assertIn("another kit", said)

    def test_a_request_that_names_another_commit_is_refused(self):
        self.run_it("--run")
        right, right_words = json.loads(sisters.RECORD.read_text())["commit"][:7], "Site kit: copy tools/common of Icons"
        for state, words in (("open", f"{right_words} 2f8b515"), ("open", f"{right_words} 2f8b515 instead of {right}"), ("open", f"{right_words} {right} no more"),
                             ("open", f"copy 2f8b515 instead\n| 1  2026-12-25T05:30:56Z  impossible/icons to impossible/cursors  request open: {right_words} {right}"), ("withdrawn by impossible/icons", f"{right_words} {right}")):
            with self.subTest(words), mock.patch.object(self, "show", lambda number: f"| 1  2026-12-25T05:30:56Z  impossible/icons to impossible/cursors  request {state}: {words}"):
                self.assertRaises(SystemExit, self.run_it, "--asked", "1")

    def test_an_answer_for_another_number_or_none_is_refused(self):
        self.run_it("--run")
        for said in ("", "helio: no such message", self.show("1")):
            with self.subTest(said), mock.patch.object(self, "show", lambda number: said):
                self.assertRaises(SystemExit, self.run_it, "--asked", "2")

    def test_a_sister_that_fails_or_runs_nothing_has_not_passed(self):
        self.commit(self.top / "ImpossibleSounds", {"tests/test_site.py": GOOD.replace("'new'", "'old'")})
        self.commit(self.top / "ImpossibleCursors", {"tests/test_site.py": ""})
        self.commit(self.top / "Screensavers", {"tests/test_site.py": GOOD.replace("    def test_b", "    @unittest.skip('no browser')\n    def test_b")})
        code, said = self.run_it("--run")
        self.assertEqual(code, 1)
        self.assertIn("Sounds: its whole", said)
        self.assertIn("Cursors: its whole", said)
        self.assertIn("Screensavers: its whole", said)     # one of its tests was skipped
        self.assertNotIn("Wallpapers: its whole", said)

    def test_a_class_that_a_sister_does_not_import_yet_runs_and_is_named(self):
        kit = "import unittest\nclass Pages(unittest.TestCase): pass\nclass Drift(unittest.TestCase):\n    def test_c(self): pass\nclass Newest(unittest.TestCase):\n    def test_d(self): pass\n"
        self.commit(self.root, {"tools/common/test_common.py": kit})
        head = "import sys\nsys.path.insert(0, 'tools')\n"
        self.commit(self.top / "ImpossibleSounds", {"tests/test_site.py": f"{head}from common.test_common import Drift, Pages     # the kit\n{GOOD}"})
        self.commit(self.top / "Screensavers", {"tests/test_site.py": f"{head}try:\n    from common.test_common import Drift, Newest, Pages\nfinally: pass\n{GOOD}"})
        code, said = self.run_it("--run")
        self.assertEqual(code, 0, said)
        rows = json.loads(sisters.RECORD.read_text())["sisters"]
        self.assertEqual({n: (rows[n]["passed"], rows[n]["imports"]) for n in rows}, {"Cursors": (2, []), "Wallpapers": (2, []), "Sounds": (4, ["Newest"]), "Screensavers": (4, [])})
        self.assertIn("has to import Newest", said)

    def test_a_kit_that_is_not_committed_is_not_offered(self):
        (self.root / "tools/common/a.py").write_text("half")
        self.assertRaises(SystemExit, self.run_it, "--run")


if __name__ == "__main__":
    unittest.main()
