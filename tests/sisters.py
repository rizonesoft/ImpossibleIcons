"""The site kit of the commit here in the four repositories that copy it, and what is said of it.

    python3 tests/sisters.py --run               copies tools/common into a new clone of each and runs its whole tests.test_site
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
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs/reviews/site-kit.json"
SISTERS = {"Cursors": "ImpossibleCursors", "Screensavers": "Screensavers", "Sounds": "ImpossibleSounds", "Wallpapers": "ImpossibleWallpapers"}
KIT = "tools/common"
ASK = re.compile(r"\| (\S+)  \S+Z  impossible/icons to impossible/(\w+)  request (?:open|taken by \S+|done by \S+): Site kit: copy tools/common of Icons ([0-9a-f]{7,40})(?: \(newer than [0-9a-f]+\))?")
IMPORT = re.compile(r"^( *from common\.test_common import )([\w, ]*\w)", re.M)
OWNER = "https://github.com/rizonesoft"


def git(where, *words):
    return subprocess.run(["git", "-C", where, *words], capture_output=True, text=True, check=True).stdout.strip()


def said(output):
    """How many tests passed, or None when one did not or was skipped."""
    ran = re.search(r"^Ran (\d+) tests? in ", output, re.M)
    return int(ran[1]) if ran and re.search(r"^OK$", output, re.M) else None


def joined(clone):
    """The test classes of the kit that tests/test_site.py of a sister does not import yet. They are added to its line in this clone,
    as the sister does when it copies the kit: it cannot name a class that its own kit does not have."""
    file, kit = clone / "tests/test_site.py", clone / KIT / "test_common.py"
    text = file.read_text()
    line = IMPORT.search(text)
    if not line or not kit.exists():
        return []
    there = {name.strip() for name in line[2].split(",")}
    new = sorted(set(re.findall(r"^class (\w+)\(unittest\.TestCase\):", kit.read_text(), re.M)) - there)
    if new:
        file.write_text(text[:line.start()] + line[1] + ", ".join(sorted(there | set(new))) + text[line.end():])
    return new


def proved(name, work, owner):
    """The whole module of one sister, at its main, with this kit in place of its own. The clone is made here and is nobody's work."""
    clone = work / name
    subprocess.run(["git", "clone", "-q", "--depth", "1", f"{owner}/{SISTERS[name]}", clone], check=True)
    git(clone, "rm", "-rq", KIT)
    kit = subprocess.run(["git", "-C", ROOT, "archive", "HEAD", KIT], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", clone], input=kit, check=True)
    git(clone, "add", KIT)     # what a sister ignores it could not copy either
    same = git(clone, "write-tree", f"--prefix={KIT}/") == git(ROOT, "rev-parse", f"HEAD:{KIT}")
    added = joined(clone)
    done = subprocess.run([sys.executable, "-m", "unittest", "tests.test_site"], cwd=clone, capture_output=True, text=True)
    told = ROOT / "build/sisters" / f"{name}.txt"
    told.parent.mkdir(parents=True, exist_ok=True)
    told.write_text(done.stdout + done.stderr)
    passed = said(done.stderr) if same and not done.returncode else None
    return {"commit": git(clone, "rev-parse", "HEAD"), "passed": passed, "imports": added, "asked": None}


def faults(record, offered):
    kit = git(ROOT, "rev-parse", f"HEAD:{KIT}")
    if record.get("kit") != kit:
        return [f"the record is of another kit than the one committed here ({kit[:12]}): run tests/sisters.py --run"]
    found = []
    for name in SISTERS:
        row = record.get("sisters", {}).get(name) or {}
        if not row.get("passed"):
            found.append(f"{name}: its whole tests.test_site has not passed with this kit, whole and without a skipped test")
        if offered and not row.get("asked"):
            found.append(f"{name}: nobody asked it to copy this kit")
    return found


def asked(record, number, show):
    """The sister that a request is for, read back. Its subject, and nothing else, says which commit is to be copied."""
    lines = [line for line in show(number).splitlines() if line.startswith("|")]     # the first is its header; what follows it, it may quote
    ask = ASK.fullmatch(lines[0]) if lines else None
    name = ask and ask[2].capitalize()
    if name not in SISTERS or ask[1] != number or not record["commit"].startswith(ask[3]):
        raise SystemExit(f"sisters: {number} is no request with the subject 'Site kit: copy tools/common of Icons {record['commit'][:7]}'")
    return name


def main(words=None, owner=OWNER, show=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    way = parser.add_mutually_exclusive_group(required=True)
    way.add_argument("--run", action="store_true")
    way.add_argument("--asked", nargs="+")
    way.add_argument("--check", action="store_true")
    way.add_argument("--offered", action="store_true")
    given = parser.parse_args(words)
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    if given.run:
        if git(ROOT, "status", "--porcelain", "--", KIT):
            raise SystemExit("sisters: the kit has changes that are not committed")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work, concurrent.futures.ThreadPoolExecutor(2) as pool:
            rows = dict(zip(SISTERS, pool.map(lambda name: proved(name, Path(work), owner), SISTERS)))
        record = {"kit": git(ROOT, "rev-parse", f"HEAD:{KIT}"), "commit": git(ROOT, "log", "-1", "--format=%H", "--", KIT), "sisters": rows}
    for number in given.asked or ():
        show = show or (lambda n: subprocess.run(["helio", "--as", "impossible/icons", "show", n], capture_output=True, text=True).stdout)
        record["sisters"][asked(record, number, show)]["asked"] = number
    if given.run or given.asked:
        part = RECORD.with_suffix(".part")
        part.write_text(json.dumps(record, indent=2) + "\n")
        os.replace(part, RECORD)
    for name, row in record.get("sisters", {}).items():
        print(f"{name} {row['commit'][:7]}: {row['passed'] or 'NOT'} passed, asked {row['asked']}" + (f", and its tests/test_site.py has to import {', '.join(row['imports'])}" if row.get("imports") else ""))
    found = faults(record, bool(given.asked or given.offered))
    for fault in found:
        print("sisters:", fault, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
