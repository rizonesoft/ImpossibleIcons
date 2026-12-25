#!/usr/bin/env python3
"""The whole test suite, two files at a time, the longest first: python3 tests/run.py [how many at a time] [file ...]
Each works in a copy of this folder of its own, because the tools lock the folder they work in."""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from queue import SimpleQueue

ROOT = Path(__file__).resolve().parents[1]


def run(root, files, many):
    """{file: (seconds, what pytest ended with, what it said)}. No process outlives this call."""
    going, free = set(), SimpleQueue()
    with tempfile.TemporaryDirectory(prefix="tests-") as place:
        def one(file):
            folder = free.get()
            begun = time.monotonic()
            child = subprocess.Popen([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--basetemp={folder.parent / 'temp'}", file], cwd=folder,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=True)
            going.add(child)
            try:
                said = child.communicate()[0]
            finally:
                going.discard(child)
                free.put(folder)
            return time.monotonic() - begun, child.returncode, said

        for n in range(many):
            folder = Path(place) / str(n) / root.name
            shutil.copytree(root, folder, symlinks=True, ignore=lambda path, names: {"node_modules", "__pycache__"} | ({"build"} if Path(path) == root else set()))
            free.put(folder)
        done = {}
        with ThreadPoolExecutor(many) as pool:
            asked = {pool.submit(one, file): file for file in files}
            try:
                for answer in as_completed(asked):
                    seconds, code, said = done[asked[answer]] = answer.result()
                    print(f"{asked[answer]}: {(said.strip().splitlines() or ['said nothing'])[-1].strip('= ')}", flush=True)
                    if code:
                        print(said, flush=True)
            except BaseException:
                pool.shutdown(wait=False, cancel_futures=True)
                for child in list(going):
                    os.killpg(child.pid, signal.SIGKILL)
                raise
        return done


def main(words):
    many = int(words.pop(0)) if words and words[0].isdigit() else 2
    times = json.loads((ROOT / "tests/test-times.json").read_text())
    files = words or [str(p.relative_to(ROOT)) for p in (ROOT / "tests").rglob("test_*.py")]
    begun = time.monotonic()
    done = run(ROOT, sorted(files, key=lambda f: (-times.get(f, 60), f)), many)
    wrong = sorted(f for f, (_, code, _) in done.items() if code)
    passed = sum(int(n) for _, _, said in done.values() for n in re.findall(r"(\d+) passed", said.strip().splitlines()[-1] if said.strip() else ""))
    print(f"{passed} passed in {len(done)} files, {time.monotonic() - begun:.0f} seconds" + "".join(f"\nFAILED {f}" for f in wrong))
    return bool(wrong)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    sys.exit(main(sys.argv[1:]))
