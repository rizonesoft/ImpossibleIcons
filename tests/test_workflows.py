"""The steps of the workflows that guard main and the website, run as they stand in .github/workflows/."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
flow = lambda name: yaml.safe_load((ROOT / f".github/workflows/{name}.yml").read_text())


def step(job, key, value):
    return next(s for s in job["steps"] if s.get(key) == value)["run"]


class Propose(unittest.TestCase):
    """The only job that may write to main takes a repair of the rows that the starting commit knows, and nothing else."""
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root, self.temp = Path(place.name) / "work", Path(place.name) / "temp"
        self.env = os.environ | {"RUNNER_TEMP": str(self.temp), "GITHUB_OUTPUT": str(self.temp / "out"), "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
        for name in [n for n in self.env if n.startswith("GIT_") and not n.startswith("GIT_CONFIG")]:
            del self.env[name]
        (self.root / "tools/common").mkdir(parents=True)
        (self.temp / "drift").mkdir(parents=True)
        (self.root / "tools/common/repairs.py").write_bytes((ROOT / "tools/common/repairs.py").read_bytes())
        (self.root / "family.json").write_text(json.dumps({"rows": [{"kind": "copy", "files": {"a.txt": "a"}}, {"kind": "family"}]}))
        (self.root / "a.txt").write_text("old\n")
        self.git("init", "-qb", "main", ".")
        self.git("init", "-q", "--bare", str(self.temp / "origin"))
        self.git("remote", "add", "origin", str(self.temp / "origin"))
        self.git("add", ".")
        self.git("-c", "user.name=x", "-c", "user.email=x@example.org", "commit", "-qm", "start")

    def git(self, *words):
        return subprocess.run(["git", *words], cwd=self.root, env=self.env, capture_output=True, text=True, check=True).stdout

    def propose(self, change):
        change(self.root)
        self.git("add", "-A")
        (self.temp / "drift/repair.patch").write_text(self.git("diff", "--cached", "--binary"))
        self.git("reset", "-q", "--hard")
        done = subprocess.run(["bash", "-e", "-c", step(flow("drift")["jobs"]["propose"], "id", "commit")], cwd=self.root, env=self.env, capture_output=True, text=True)
        return done.returncode, self.git("log", "--format=%s").splitlines(), subprocess.run(["git", "--git-dir", str(self.temp / "origin"), "show", "drift-repair:a.txt"], env=self.env, capture_output=True, text=True).stdout

    def test_a_right_repair_is_proposed(self):
        code, log, there = self.propose(lambda r: (r / "a.txt").write_text("new\n"))
        self.assertEqual((code, len(log), there), (0, 2, "new\n"))

    def test_the_links_of_the_family_are_proposed(self):
        code, log, _ = self.propose(lambda r: (r / "family.json").write_text(json.dumps(json.loads((r / "family.json").read_text()) | {"links": [{"name": "A"}]})))
        self.assertEqual((code, len(log)), (0, 2))

    def test_a_repair_that_leaves_its_rows_is_refused(self):
        def widened(r):     # it brings its own permission, and its own judge
            (r / "family.json").write_text(json.dumps({"rows": [{"kind": "copy", "folders": {"tools": "t"}}]}))
            (r / "tools/common/repairs.py").write_text("")
            (r / "tools/x.py").write_text("x")

        def mixed(r):
            (r / "a.txt").write_text("new\n")
            (r / "b.txt").write_text("b")

        def linked(r):
            (r / "a.txt").unlink()
            (r / "a.txt").symlink_to("/etc/hosts")

        def rows_alone(r):
            (r / "family.json").write_text(json.dumps({"rows": [{"kind": "copy", "folders": {"tools": "t"}}, {"kind": "family"}], "links": []}))
        for change in (widened, mixed, linked, rows_alone, lambda r: (r / "family.json").unlink(), lambda r: (r / "family.json").write_text("[]")):
            code, log, there = self.propose(change)
            self.assertEqual((bool(code), len(log), there), (True, 1, ""), change.__name__)


class Publish(unittest.TestCase):
    def which(self, runs, tested="", newest="c" * 40):
        """The first job of pages.yml, with a made-up git and gh. runs: {commit: its runs as gh lists them}."""
        with tempfile.TemporaryDirectory() as place:
            tools = {"git": f'echo "{newest}\trefs/heads/main"', "gh": 'while [ $# -gt 0 ]; do case "$1" in --commit) commit=$2;; --jq) asked=$2;; --status) exit 9;; --workflow) flow=$2;; esac; shift; done; [ "$flow" = tests.yml ] || exit 9\n'
                     + "case $commit in " + " ".join(f"{c}) runs='{json.dumps(r)}';;" for c, r in runs.items()) + """ *) runs='[]';; esac\njq -r "$asked" <<< "$runs" """}
            for name, text in tools.items():
                (Path(place) / name).write_text("#!/bin/bash\n" + text + "\n")
                (Path(place) / name).chmod(0o755)
            out = Path(place) / "out"
            out.write_text("")
            done = subprocess.run(["bash", "-e", "-c", step(flow("pages")["jobs"]["which"], "id", "which")], capture_output=True, text=True,
                                  env=os.environ | {"PATH": f"{place}:{os.environ['PATH']}", "COMMIT": "c" * 40, "TESTED": tested, "GITHUB_REPOSITORY": "x/y", "GITHUB_OUTPUT": str(out)})
            return done.returncode, out.read_text(), done.stdout

    def test_by_hand_only_a_commit_whose_tests_passed(self):
        run = lambda conclusion, hour: {"conclusion": conclusion, "updatedAt": f"2026-12-25T{hour:02}:00:00Z"}
        for right in ([run("success", 1)], [run("success", 3), run("failure", 1)], [run("failure", 1), run("success", 3)]):
            self.assertEqual(self.which({"c" * 40: right})[:2], (0, f"commit={'c' * 40}\n"))
        for runs in ({}, {"c" * 40: []}, {"d" * 40: [run("success", 1)]}, *({"c" * 40: r} for r in ([run("failure", 1)], [run("", 1)], [run("success", 1), run("failure", 3)], [run("failure", 3), run("success", 1)], [run("", 3), run("success", 1)]))):
            code, out, said = self.which(runs)
            self.assertEqual((code, out), (1, ""))
            self.assertIn("have not passed", said)
        self.assertEqual(self.which({}, "c" * 40)[:2], (0, f"commit={'c' * 40}\n"))     # started by its tests
        self.assertEqual(self.which({}, "c" * 40, "d" * 40)[:2], (0, ""))     # superseded

    def test_what_was_read_back_reaches_the_issue(self):
        pages, drift = flow("pages"), flow("drift")
        proven = pages["jobs"]["proven"]
        self.assertEqual(proven["steps"][-1]["id"], "back")
        lines = [line.strip() for line in proven["steps"][-1]["run"].strip().splitlines()]
        self.assertIn("--live-only --wait", lines[-2])     # bash -e: the word is written only when this passed
        self.assertEqual(lines[-1], 'echo proven=yes >> "$GITHUB_OUTPUT"')
        self.assertEqual(proven["outputs"], {"proven": "${{ steps.back.outputs.proven }}"})
        self.assertEqual(pages[True]["workflow_call"]["outputs"]["proven"]["value"], "${{ jobs.proven.outputs.proven }}")     # YAML reads on: as true
        self.assertEqual(drift["jobs"]["site"]["uses"], "./.github/workflows/pages.yml")
        last = drift["jobs"]["issue"]
        self.assertIn("site", last["needs"])
        self.assertEqual(last["steps"][-1]["env"]["NEEDS"], "${{ toJSON(needs) }}")
        self.assertEqual((last["permissions"]["actions"], drift["jobs"]["site"]["permissions"]["actions"]), ("read", "read"))


if __name__ == "__main__":
    unittest.main()
