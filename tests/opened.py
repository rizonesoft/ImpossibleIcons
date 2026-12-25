"""release.yml: were the archives of a release opened whole? python tests/opened.py <folder of the archives> <folder of
what a system made of them, one folder for each archive>"""
import hashlib
import sys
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


if __name__ == "__main__":
    wrong = faults(Path(sys.argv[1]), Path(sys.argv[2]))
    print("\n".join(wrong[:20]) or "every archive came out whole")
    sys.exit(bool(wrong))
