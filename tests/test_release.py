"""tools/release.py: the archives of the icons, the row of family.json and the order of release.yml. How a release becomes
public is tested in tools/common/test_release.py, which runs here too."""
import datetime
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import unittest
import zipfile
from functools import partial
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import opened
import packs
from PIL import Image
import release as icons
import website
import yaml
from common import release
from common.shell import digest
from common.test_release import Build, Calls, Folder, Newest, Publish, Version, said     # noqa: F401


ONE = {"version": "1.0.0", "date": "2026-12-24", "address": "https://github.com/rizonesoft/ImpossibleIcons/releases/tag/v1.0.0"}


class Archives(Folder):
    def test_this_repository_can_be_released(self):
        version, date, _ = release.current(ROOT)
        self.assertLessEqual(datetime.date.fromisoformat(date), datetime.date.today() + datetime.timedelta(1))
        self.assertEqual(release.current(ROOT, f"v{version}")[0], version)

    def test_each_archive_is_complete_and_the_same_every_time(self):
        version, files = release.build(ROOT, self.root / "one", icons.archives)
        with mock.patch.dict(os.environ, TZ="Pacific/Kiritimati"), mock.patch.object(time, "time", lambda: 2e9):     # another day, and another place
            time.tzset()
            self.assertEqual(files, release.contents(ROOT, icons.archives)[1])
        time.tzset()
        self.assertEqual(files["notes.md"].decode().strip(), re.split(r"(?m)^## .*\n", (ROOT / "CHANGELOG.md").read_text())[1].strip())
        names = json.loads((ROOT / "catalogue.json").read_bytes())["icons"]
        svg = {f"{n}{v}.svg" for n in names for v in ("", ".24", ".20", ".16")}
        ico = {f"{n}.ico" for n in names}
        png = {f"png/{s}/{n}.png" for n in names for s in website.SIZES}
        clear = {row["path"] for rows in json.loads((ROOT / "icons/contrast/index.json").read_text())["icons"].values() for ground in rows.values() for row in ground} | {"index.json"}
        want = {"": {f"svg/{n}" for n in svg} | {f"ico/{n}" for n in ico} | png | {f"contrast/{n}" for n in clear} | {"catalogue.json"}, "svg-": svg, "ico-": ico, "contrast-": clear}
        for kind, content in packs.archives(ROOT, website.drawn(ROOT, website.rows(ROOT))).items():     # what has to be in them: test_packs.py
            with zipfile.ZipFile(io.BytesIO(content)) as held:
                want[f"{kind}-"] = set(held.namelist()) - {"LICENSE.txt"}
        self.assertEqual(files.keys(), {f"impossible-icons-{kind}{version}.zip" for kind in want} | {"SHA256SUMS", "notes.md"})
        for kind, inside in want.items():
            with zipfile.ZipFile(io.BytesIO(files[f"impossible-icons-{kind}{version}.zip"])) as held:
                self.assertIsNone(held.testzip())
                self.assertEqual(sorted(held.namelist()), sorted(inside | {"LICENSE.txt"}))
                self.assertEqual(held.read("LICENSE.txt"), (ROOT / "LICENSE").read_bytes())
                for name in held.namelist():     # a name that Windows or a Mac cannot keep apart, or cannot have
                    self.assertRegex(name, r"\A[A-Za-z0-9_./+-]+\Z")
                    self.assertNotRegex(Path(name).name, r"(?i)\A(con|prn|aux|nul|com\d|lpt\d)[.]")
                self.assertEqual(len({n.lower() for n in held.namelist()}), len(held.namelist()))
                held.extractall(self.root / "out" / f"impossible-icons-{kind}{version}")
        self.assertEqual(opened.faults(self.root / "one", self.root / "out"), [])
        self.assertIn(f"{digest(files[f'impossible-icons-{version}.zip'])}  impossible-icons-{version}.zip\n", files["SHA256SUMS"].decode())
        one = self.root / "out" / f"impossible-icons-{version}" / "svg/mail.svg"
        one.write_bytes(one.read_bytes()[:-1])
        self.assertEqual(opened.faults(self.root / "one", self.root / "out"), [f"impossible-icons-{version}.zip: svg/mail.svg did not come out as it went in"])
        archive = self.root / "one" / f"impossible-icons-svg-{version}.zip"
        content = bytearray(archive.read_bytes())
        content[0:0] = b" "     # it still opens, and is not what the checksums name
        archive.write_bytes(content)
        self.assertIn(f"{archive.name}: another checksum", opened.faults(self.root / "one", self.root / "out"))


    def test_the_files_in_the_archives_are_the_drawings_of_this_repository(self):
        held = {kind: zipfile.ZipFile(io.BytesIO(content)) for kind, content in website.archives(ROOT, website.drawn(ROOT, website.rows(ROOT))).items()}
        names = json.loads((ROOT / "catalogue.json").read_bytes())["icons"]
        self.assertEqual(held[""].read("catalogue.json"), (ROOT / "catalogue.json").read_bytes())
        light = {role.encode(): colours["light"].encode() for role, colours in json.loads((ROOT / "palette.json").read_bytes())["roles"].items()}
        real = lambda drawing: re.sub(rb"palette:([a-z0-9.]+)", lambda m: light[m[1]], drawing)
        for name in names:
            pictures = {s: (ROOT / f"icons/color/{s}/{name}.png").read_bytes() for s in website.SIZES}
            for size, picture in pictures.items():
                self.assertEqual(held[""].read(f"png/{size}/{name}.png"), picture)
                self.assertEqual(struct.unpack(">II", picture[16:24]), (size, size), name)
            for kind, path in (("", f"ico/{name}.ico"), ("ico", f"{name}.ico")):
                made = held[kind].read(path)
                inside = [struct.unpack_from("<BBBBHHII", made, 6 + 16 * i) for i in range(struct.unpack_from("<HHH", made)[2])]
                self.assertEqual(struct.unpack_from("<HH", made), (0, 1))
                self.assertTrue(all(w == h and (colours, zero, planes, bits) == (0, 0, 1, 32) for w, h, colours, zero, planes, bits, _, _ in inside))
                with Image.open(io.BytesIO(made)) as icon:     # and a reader of ICO files that is not ours finds the same pictures
                    self.assertEqual({w for w, _ in icon.info["sizes"]}, set(website.ICO))
                    for side in website.ICO:
                        icon.size = (side, side)
                        with Image.open(io.BytesIO(pictures[side])) as same:
                            self.assertEqual(icon.convert("RGBA").tobytes(), same.convert("RGBA").tobytes())
                self.assertEqual([made[at:at + size] for w, *_, size, at in inside if not w], [pictures[256]], name)     # the smaller ones are bitmaps: tests/test_site.py
            for variant in ("", ".24", ".20", ".16"):
                source = next(ROOT.glob(f"icons/*/{name}{variant}.svg")).read_bytes()
                for kind, path in (("", f"svg/{name}{variant}.svg"), ("svg", f"{name}{variant}.svg")):
                    self.assertEqual(held[kind].read(path), real(source), path)

    def test_a_list_of_checksums_that_is_not_whole_is_a_fault(self):
        release.build(ROOT, self.root / "one", icons.archives)
        sums = self.root / "one/SHA256SUMS"
        lines = sums.read_text().splitlines(True)
        for name in (self.root / "one").glob("*.zip"):
            with zipfile.ZipFile(name) as held:
                held.extractall(self.root / "out" / name.stem)
        self.assertEqual(opened.faults(self.root / "one", self.root / "out"), [])
        for wrong in (lines[1:], lines + lines[:1], ["0" * 64 + lines[0][64:], *lines[1:]], lines + ["0" * 64 + "  ../x.zip\n"], []):
            sums.write_text("".join(wrong))
            self.assertTrue(opened.faults(self.root / "one", self.root / "out"), wrong)


class Announce(unittest.TestCase):
    def test_only_a_public_version_is_announced(self):
        right = {"tag_name": "v1.0.0", "draft": False, "prerelease": False}
        for answer, good in ((right, True), (None, False), ({}, False), ([], False), (right | {"draft": True}, False), (right | {"prerelease": True}, False), (right | {"tag_name": "v1.0.1"}, False), ("<", False)):
            with self.subTest(answer), mock.patch.object(icons.drift, "get", lambda url: None if answer is None else answer.encode() if answer == "<" else json.dumps(answer).encode()):
                icons.public("v1.0.0") if good else self.assertRaises(ValueError, icons.public, "v1.0.0")
        with mock.patch.object(icons.drift, "get", side_effect=icons.drift.Unreachable("down")):
            self.assertRaisesRegex(ValueError, "nobody can say", icons.public, "v1.0.0")
            icons.public("one")     # an older tag, which has no release
        for tag in ("v1.0.0-rc1", "v1.0", "1.0", "v1.0.0.0", "v01.0.0"):
            self.assertRaisesRegex(ValueError, "is no version", icons.public, tag)


class Row(Folder):
    def test_the_row_of_family_json(self):
        """The real tools/drift.py on a copy, with an answer of GitHub that stands in a file."""
        for name in ("tools", "catalogue.json", "palette.json", "contract", "family.json", "README.md", "release.json"):
            (partial(shutil.copytree, ignore=shutil.ignore_patterns("node_modules", "__pycache__")) if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, self.root / name)
        family = json.loads((self.root / "family.json").read_text())
        family["rows"] = [r for r in family["rows"] if r["name"] in ("release", "readme")]
        self.assertEqual([r["name"] for r in family["rows"]], ["release", "readme"])     # the README is made from release.json
        (self.root / "family.json").write_text(json.dumps(family))
        with open(self.root / "tools/common/drift.py", "r+") as code:
            text = code.read().replace("class Unreachable(Exception):\n    pass\n", "class Unreachable(Exception):\n    pass\n\n\ndef given(url, *more, **other):\n    from pathlib import Path\n    if not Path('answer').exists():\n        raise Unreachable(url + ': no answer')\n    return Path('answer').read_bytes()\n")
            code.seek(0)
            code.write(text.replace("\ndef blob(data):", "\nget = given\n\n\ndef blob(data):"))
        (self.root / "release.json").write_text("{}\n")
        subprocess.run([sys.executable, "tools/readme.py", "--write"], cwd=self.root, check=True)
        for command in (["init", "-q"], ["add", "release.json", "README.md"]):     # only what git has is made again
            subprocess.run(["git", *command], cwd=self.root, check=True)

        def look(*words):
            done = subprocess.run([sys.executable, "tools/drift.py", "--report", "report", *words], cwd=self.root, capture_output=True, text=True)
            return done.returncode, {r["name"]: r["state"] for r in json.loads((self.root / "report").read_text())}
        still = {"release": "in step", "readme": "in step"}
        silent = still | {"release": "unreachable"}     # nobody could say, and that is not the same as right
        for answer in (None, "[]", "<html>", "{}", '[{"tag_name": 1}]', '{"message": "rate limit"}'):
            (self.root / "answer").unlink(missing_ok=True) if answer is None else (self.root / "answer").write_text(answer)
            self.assertEqual(look("--repair"), (0, still if answer == "[]" else silent), answer)
            self.assertEqual((self.root / "release.json").read_text(), "{}\n", answer)
        self.assertNotIn("Newest release", (self.root / "README.md").read_text())
        (self.root / "answer").write_text(json.dumps([said("v1.0.0")]))
        self.assertEqual(look(), (1, {"release": "changed", "readme": "in step"}))
        self.assertEqual(look("--repair"), (0, {"release": "changed", "readme": "changed"}))
        self.assertEqual(json.loads((self.root / "release.json").read_text()), ONE)
        self.assertIn(f"**Newest release:** [1.0.0]({ONE['address']}) of 2026-12-24", (self.root / "README.md").read_text())
        self.assertEqual(look(), (0, still))
        twice = json.dumps([said("v1.0.0")])[:-2] + ', "tag_name": "v2.0.0"}]'
        for answer in ("broken", "{}", '[{"tag_name": 1}]', twice):     # what was known stays
            (self.root / "answer").write_text(answer)
            self.assertEqual(look("--repair"), (0, silent), answer)
            self.assertEqual(json.loads((self.root / "release.json").read_text()), ONE, answer)


class Workflow(Folder):
    def test_the_step_that_opens_the_archives_runs_as_it_stands(self):
        job = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text())["jobs"]["opens"]
        step = next(s["run"] for s in job["steps"] if "matrix.open" in s.get("run", ""))
        way = next(m["open"] for m in job["strategy"]["matrix"]["include"] if m["system"].startswith("ubuntu"))
        if not shutil.which("unzip"):
            self.assertFalse(os.environ.get("CI"), "GitHub has to have unzip, or nothing proves the step")
            self.skipTest("this computer has no unzip")
        release.build(ROOT, self.root / "release", icons.archives)
        (self.root / "tests").mkdir()
        shutil.copy(ROOT / "tests/opened.py", self.root / "tests")
        run = lambda: subprocess.run(["bash", "-e", "-c", step.replace("${{ matrix.open }}", way).replace("python ", f"{sys.executable} ")], cwd=self.root, capture_output=True, text=True)
        done = run()
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "every archive came out whole"), done.stderr)
        shutil.rmtree(self.root / "out")
        one = next((self.root / "release").glob("*svg*.zip"))
        one.write_bytes(one.read_bytes()[:-9])
        self.assertNotEqual(run().returncode, 0)

    def test_the_guide_says_how_to_check_one_archive_or_all(self):
        release.build(ROOT, self.root / "release", icons.archives)
        self.assertEqual(opened.words(ROOT / "docs/use.md", self.root / "release", "linux"), [])
        (self.root / "guide.md").write_text((ROOT / "docs/use.md").read_text().replace("--check --ignore-missing", "--check"))
        self.assertEqual(len(opened.words(self.root / "guide.md", self.root / "release", "linux")), 2 * len(list((self.root / "release").glob("*.zip"))))     # each archive alone, whole and damaged
        short = [version for version, _, notes in release.entries((ROOT / "CHANGELOG.md").read_text()) if "sha256sum -c SHA256SUMS" in notes]
        self.assertEqual(short, ["1.0.0"])     # its notes are public and stay; those of a later version lead to the guide
        job = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text())["jobs"]["opens"]
        self.assertIn("python tests/opened.py --words docs/use.md release", [s.get("run") for s in job["steps"]])

    def test_the_programs_need_only_what_the_workflows_install(self):
        """Only requirements.txt: no Pillow, no numpy."""
        self.assertEqual(re.findall(r"(?m)^([A-Za-z-]+)", (ROOT / "requirements.txt").read_text()), ["markdown"])
        for words, code in ((["--check"], 0), (["--out", str(self.root / "out")], 0), (["--newest"], 75)):
            done = subprocess.run([sys.executable, "-c", "import sys; sys.modules.update(PIL=None, numpy=None, yaml=None, markdown_it=None); sys.path.insert(0, 'tools'); import release; "
                                   f"release.drift.get = lambda url: b'<'; sys.exit(release.release.main(release.archives, {words!r}))"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(done.returncode, code, done.stderr)
        for tests in re.findall(r"python3 -m unittest (tests\.\w+)", (ROOT / ".github/workflows/tests.yml").read_text()):     # and the tests that GitHub runs with them
            done = subprocess.run([sys.executable, "-c", f"import sys; sys.modules.update(PIL=None, numpy=None, yaml=None, markdown_it=None); import {tests}"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)

    def test_order_rights_and_commit_of_each_job(self):
        text = (ROOT / ".github/workflows/release.yml").read_text()
        head, jobs = text.split("\njobs:\n")
        self.assertIn('\non:\n  push:\n    tags: ["v*"]\n  workflow_dispatch:\n\n', head)     # nothing else starts it
        self.assertIn("permissions:\n  contents: read\n", head)
        jobs = dict(re.findall(r"(?ms)^  ([a-z]+):\n(.*?)(?=^  [a-z]+:\n|^  # |\Z)", jobs))
        needs = {name: re.findall(r"(?m)^    needs: (.+)$", job) for name, job in jobs.items()}
        self.assertEqual(needs, {"check": [], "tests": ["check"], "opens": ["check"], "publish": ["[tests, opens]"]})
        rights = {name: re.findall(r"(?m)^      ([a-z-]+: write)$", job) for name, job in jobs.items()}
        self.assertEqual(rights, {name: ["contents: write"] if name == "publish" else [] for name in jobs})
        for name, job in jobs.items():     # a job runs only when the one before it succeeded, and a rehearsal never publishes
            self.assertEqual(re.findall(r"(?m)^    if: (.+?)(?: +#.*)?$", job), ["github.event_name == 'push'"] if name == "publish" else [])
            self.assertNotIn("continue-on-error", job)
            self.assertEqual(job.count("actions/checkout@"), job.count("ref: ${{ github.sha }}"))
        self.assertIn("    uses: ./.github/workflows/tests.yml\n    with:\n      commit: ${{ github.sha }}\n", jobs["tests"])
        self.assertEqual(re.findall(r"- system: (\w+)-latest", jobs["opens"]), ["ubuntu", "macos", "windows"])
        self.assertIn("merge-base --is-ancestor HEAD origin/main", jobs["check"])
        self.assertIn("TAG: ${{ github.ref_type == 'tag' && github.ref_name || '' }}\n        run: python3 tools/release.py --check ${TAG:+\"$TAG\"}\n", jobs["check"])
        self.assertLess(jobs["publish"].index("actions/download-artifact@v8"), jobs["publish"].index('--publish "$TAG" --from build/release'))
        others = {name: (ROOT / f".github/workflows/{name}.yml").read_text() for name in ("drift", "pages")}
        self.assertIn("    workflows: [Release]\n    types: [completed]\n", others["drift"])
        self.assertIn("(inputs.commit || github.event_name != 'workflow_run' ||", others["pages"])     # what drift.yml tested is published after any release


if __name__ == "__main__":
    unittest.main()
