"""release.yml: were the archives of a release opened whole? python tests/opened.py <folder of the archives> <folder of
what a system made of them, one folder for each archive>. With --words <docs/use.md> <folder of the archives>: do the
words of the guide for this system tell a whole archive from a damaged one, also when only one was taken?"""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


def faults(release, out):
    """What is wrong, each as a line; the checksums are looked at first."""
    said = [line.split("  ") for line in (release / "SHA256SUMS").read_text().splitlines()]
    zips = sorted(p.name for p in release.glob("*.zip"))
    found = [] if zips and sorted(name for _, name in said) == zips else [f"SHA256SUMS names {[name for _, name in said]}, and there are {zips}"]
    found += [f"{name}: another checksum" for known, name in said if (release / name).is_file() and hashlib.sha256((release / name).read_bytes()).hexdigest() != known]
    for name in zips:
        there = out / name.removesuffix(".zip")
        with zipfile.ZipFile(release / name) as held:
            want = {n: held.read(n) for n in held.namelist()}
        got = {p.relative_to(there).as_posix(): p.read_bytes() for p in there.rglob("*") if p.is_file()}
        found += [f"{name}: {n} did not come out as it went in" for n in sorted(want.keys() | got.keys()) if want.get(n) != got.get(n)]
    return found


SHELLS = {"win32": ("On Windows", ["powershell", "-NoProfile", "-Command"]), "darwin": ("On a Mac", ["zsh", "-c"]), "linux": ("On Linux", ["bash", "-c"])}


def words(guide, release, system=sys.platform):
    title, shell = SHELLS[system]
    command = re.search(rf"^{title}\b.*:\n\n```\w+\n(.+)\n```$", guide.read_text(encoding="utf-8"), re.M)[1]
    found, names = [], sorted(p.name for p in release.glob("*.zip"))
    for taken in [[name] for name in names] + [names]:
        with tempfile.TemporaryDirectory() as folder:
            for name in [*taken, "SHA256SUMS"]:
                shutil.copy(release / name, folder)
            for good in (True, False):
                if not good:
                    with (Path(folder) / taken[0]).open("ab") as damaged:
                        damaged.write(b"x")
                done = subprocess.run([*shell, command], cwd=folder, capture_output=True, text=True)
                want = [f"{name}: {'OK' if good or name != taken[0] else 'FAILED'}" for name in taken]
                if sorted(done.stdout.split("\n")[:-1]) != sorted(want):
                    found.append(f"{title}, {want}: {done.stdout!r} {done.stderr!r}")
            shutil.copy(release / taken[0], folder)     # whole again
            (Path(folder) / taken[0]).rename(Path(folder) / f"{taken[0][:-4]} (1).zip")     # as a browser names a second download
            done = subprocess.run([*shell, command], cwd=folder, capture_output=True, text=True)
            if f"{taken[0]}: OK" in done.stdout or " (1).zip: OK" in done.stdout:
                found.append(f"{title}, renamed {taken[0]}: {done.stdout!r}")
    return found if names else ["there is no archive"]


if __name__ == "__main__":
    if sys.argv[1] == "--words":
        wrong, right = words(Path(sys.argv[2]), Path(sys.argv[3])), "the words of the guide tell whole from damaged"
    else:
        wrong, right = faults(Path(sys.argv[1]), Path(sys.argv[2])), "every archive came out whole"
    print("\n".join(wrong[:20]) or right)
    sys.exit(bool(wrong))
