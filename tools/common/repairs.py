"""May this repair go to main? git diff --cached --raw -z --no-renames | python3 tools/common/repairs.py

A repair is made by programs that came from another repository, so the job of drift.yml that may write asks here, with the
family.json and the program of the commit it started from: every path has to belong to a row that a machine repairs, and be
a plain file.
"""
import json
import sys
from pathlib import Path, PurePosixPath


def refused(raw, rows):
    files, folders = set(), []
    for row in rows:
        if row["kind"] == "copy":
            files |= set(row.get("files", {}))
            folders += [PurePosixPath(f) for f in row.get("folders", {})]
        elif row["kind"] == "made" and "make" in row:
            files |= set(row["here"])
        elif row["kind"] == "family":
            files.add("family.json")
    parts = raw.split("\0")[:-1]
    found = [] if parts and not len(parts) % 2 else ["the repair cannot be read"]
    for about, path in zip(parts[::2], parts[1::2]):
        mode = about.split()[1]
        if path not in files and not any(f in PurePosixPath(path).parents for f in folders):
            found.append(f"{path} belongs to no row that is repaired")
        elif mode not in ("100644", "100755", "000000"):     # 000000: deleted
            found.append(f"{path} is no plain file ({mode})")
    return found


if __name__ == "__main__":
    found = refused(sys.stdin.read(), json.loads((Path(__file__).resolve().parents[2] / "family.json").read_bytes())["rows"])
    print("\n".join(found) or "every path belongs to a row", file=sys.stderr if found else sys.stdout)
    sys.exit(bool(found))
