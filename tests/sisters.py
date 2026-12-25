"""The site kit of the commit here in the four repositories that copy it, and what is said of it.

    python3 tests/sisters.py --work <folder>     copies tools/common into a clone of each and runs its whole tests.test_site
    python3 tests/sisters.py --asked <id> ...    notes the requests to copy it (helio ask), after reading each back
    python3 tests/sisters.py --check             0 when the record is of the kit as it is committed here, and all four passed
    python3 tests/sisters.py --offered           the same, and each of the four was asked to copy exactly this kit

The record, docs/reviews/site-kit.json, is written by this program alone. It holds the tree of the kit in git, so it is
refused by itself when one byte of the kit has changed.
"""

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs/reviews/site-kit.json"
SISTERS = ("Cursors", "Screensavers", "Sounds", "Wallpapers")
KIT = "tools/common"
OWNER = "https://github.com/rizonesoft/Impossible"


def git(where, *words):
    return subprocess.run(["git", "-C", where, *words], capture_output=True, text=True, check=True).stdout.strip()


def said(output):
    """How many tests ran, or None when they did not all pass."""
    ran = re.search(r"^Ran (\d+) tests? in ", output, re.M)
    return int(ran[1]) if ran and re.search(r"^OK\b", output, re.M) else None


def proved(name, work, owner):
    """The whole module of one sister, at its main, with this kit in place of its own."""
    clone = work / name
    if not clone.exists():
        subprocess.run(["git", "clone", "-q", f"{owner}{name}", clone], check=True)
    git(clone, "fetch", "-q", "origin")
    git(clone, "checkout", "-q", "--force", "--detach", "origin/HEAD")
    git(clone, "rm", "-rq", "--cached", KIT)
    git(clone, "clean", "-fdq", "--", KIT)
    kit = subprocess.run(["git", "-C", ROOT, "archive", "HEAD", KIT], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", clone], input=kit, check=True)
    git(clone, "add", KIT)     # what a sister ignores it could not copy either
    same = git(clone, "write-tree", f"--prefix={KIT}/") == git(ROOT, "rev-parse", f"HEAD:{KIT}")
    done = subprocess.run([sys.executable, "-m", "unittest", "tests.test_site"], cwd=clone, capture_output=True, text=True)
    (work / f"{name}.txt").write_text(done.stdout + done.stderr)
    passed = said(done.stderr) if same and not done.returncode else None
    return {"commit": git(clone, "rev-parse", "HEAD"), "passed": passed, "asked": None}


def faults(record, offered):
    kit = git(ROOT, "rev-parse", f"HEAD:{KIT}")
    if record.get("kit") != kit:
        return [f"the record is of another kit than the one committed here ({kit[:12]}): run tests/sisters.py --work <folder>"]
    found = []
    for name in SISTERS:
        row = record.get("sisters", {}).get(name) or {}
        if not row.get("passed"):
            found.append(f"{name}: its whole tests.test_site has not passed with this kit")
        if offered and not row.get("asked"):
            found.append(f"{name}: nobody asked it to copy this kit")
    return found


def asked(record, number, show):
    """The sister that a request is for, read back: it has to name the commit that the record is of."""
    text = show(number)
    to = re.search(r"impossible/icons to impossible/(\w+)\s+request ", text)
    name = to and to[1].capitalize()
    if name not in SISTERS or record["commit"][:7] not in text:
        raise SystemExit(f"sisters: {number} is no request to copy {record['commit'][:7]}")
    return name


def main(words=None, owner=OWNER, show=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    way = parser.add_mutually_exclusive_group(required=True)
    way.add_argument("--work", type=Path)
    way.add_argument("--asked", nargs="+")
    way.add_argument("--check", action="store_true")
    way.add_argument("--offered", action="store_true")
    given = parser.parse_args(words)
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    if given.work:
        if git(ROOT, "status", "--porcelain", "--", KIT):
            raise SystemExit("sisters: the kit has changes that are not committed")
        given.work.mkdir(parents=True, exist_ok=True)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            rows = dict(zip(SISTERS, pool.map(lambda name: proved(name, given.work.resolve(), owner), SISTERS)))
        record = {"kit": git(ROOT, "rev-parse", f"HEAD:{KIT}"), "commit": git(ROOT, "log", "-1", "--format=%H", "--", KIT), "sisters": rows}
    for number in given.asked or ():
        show = show or (lambda n: subprocess.run(["helio", "--as", "impossible/icons", "show", n], capture_output=True, text=True).stdout)
        record["sisters"][asked(record, number, show)]["asked"] = number
    if given.work or given.asked:
        part = RECORD.with_suffix(".part")
        part.write_text(json.dumps(record, indent=2) + "\n")
        os.replace(part, RECORD)
    for name, row in record.get("sisters", {}).items():
        print(f"{name} {row['commit'][:7]}: {row['passed'] or 'NOT'} passed, asked {row['asked']}")
    found = faults(record, bool(given.asked or given.offered))
    for fault in found:
        print("sisters:", fault, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
