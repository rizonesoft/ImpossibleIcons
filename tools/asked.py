#!/usr/bin/env python3
"""What Impossible OS and the programs of the family ask for, held against the icons that are here.

  python3 tools/asked.py            what is wrong: exit code 1, and 75 when GitHub does not answer and nothing else is wrong
  python3 tools/asked.py --unused   the same, and first each icon that nobody asks for, with the reason why it stays

Wrong is: an icon that is asked for and is not here with its three drawings, a program that says nothing of its icon, a
table or list that cannot be read, and an entry of design/asked.json that is no longer so.

The names come from GitHub, each repository at the one commit that its main has now, and each file is the one that this
commit names: the colour icons that Impossible OS packs and has, the copies that family.json of Impossible SDK lists, and
the programs of consumers.json, which take the file of their own name. design/asked.json says which icon another
repository owns, where its files are looked for, and why an icon stays that nobody asks for. Nothing is written.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import drift
from os_probe import NotMet, parse_consumers

ROOT = Path(__file__).resolve().parents[1]
SYSTEM, SDK, OURS = "rizonesoft/impossible-os", "rizonesoft/ImpossibleSDK", "ImpossibleIcons"
TABLE, PICTURES, LIST = "tools/irespack.c", "resources/icons/color/", "site/family.json"
CATALOGUE, CONSUMERS, OWN = "catalogue.json", "consumers.json", "design/asked.json"
NAME = "[a-z0-9]+(?:_[a-z0-9]+)*"
SIZES = {"large", "24", "16"}     # the three drawings that every icon has, wherever it is owned
TAKEN = re.compile(rf"icons/(?:color/\d+/({NAME})\.png|(?:apps|src)/({NAME})(?:\.\d+)?\.svg)")


def tell(words):
    """How far it is, for a person who waits. tools/drift.py keeps what a check prints, so it hears nothing of this."""
    if sys.stderr.isatty():
        print(words, file=sys.stderr, flush=True)


class Look:
    """One look at everything: who asks for a name, what is wrong, what did not answer, and which commits were read."""

    def __init__(self):
        self.asks, self.faults, self.silent, self.read = defaultdict(set), [], [], {}

    def at(self, part, *more):
        """One part of the look. When nobody answers there, what the others say still holds."""
        try:
            part(self, *more)
        except drift.Unreachable as error:
            if str(error) not in self.silent:
                self.silent.append(str(error))

    def ask(self, repositories):
        """All at once, and each one once: a silent one takes long to give up, and the others do not wait for it."""
        def one(owner):
            tell(f"asking {owner}")
            try:
                seen = drift.tree(owner)
            except drift.Unreachable as error:
                seen = error
            tell(f"{owner}: {'no answer' if isinstance(seen, Exception) else 'read'}")
            return owner, seen
        with ThreadPoolExecutor(8) as pool:
            self.read.update(pool.map(one, dict.fromkeys(repositories)))

    def tree(self, owner):
        if isinstance(self.read[owner], drift.Unreachable):
            raise self.read[owner]
        return self.read[owner][1]

    def file(self, owner, path):
        """The text of a file as the commit has it, or None when it has no such file."""
        digest, run = self.tree(owner).get(path, (None, None))
        if run is None:     # not there, or a link
            return None
        data = drift.get(f"https://raw.githubusercontent.com/{owner}/{self.read[owner][0]}/{path}")
        if data is None or drift.blob(data) != digest:
            raise drift.Unreachable(f"{owner}: {path} did not come as its commit has it")
        return data.decode("utf-8", "replace")


def packed(look):
    """The table of the program that packs the icons of Impossible OS."""
    place = f"{SYSTEM} {TABLE}"
    source = re.sub(r"/\*.*?\*/|//[^\n]*", "", look.file(SYSTEM, TABLE) or "", flags=re.S)
    tables = re.findall(r"\baccepted_icons\s*\[\s*\]\s*=\s*\{(.*?)\}\s*;", source, re.S)
    words = [word.strip() for word in tables[0].split(",")] if len(tables) == 1 else []
    if words and not words[-1]:     # C lets a comma stand at the end
        words.pop()
    if words[-1:] == ["NULL"]:
        words.pop()
    else:
        words = [word for word in words if word]
        look.faults.append(f"{place}: accepted_icons[] does not stand there as a list that ends with NULL, so nobody knows what the system packs")
    if not words:
        look.faults.append(f"{place}: accepted_icons[] names no icon")
    for word in words:
        if re.fullmatch(f'"{NAME}"', word):
            look.asks[word[1:-1]].add(place)
        else:
            look.faults.append(f"{place}: accepted_icons[] holds {word!a}, which is no name")


def pictures(look):
    """The pictures that Impossible OS has, also those that no table names yet."""
    found = [path for path in look.tree(SYSTEM) if path.startswith(PICTURES) and re.fullmatch(r"\d+/(?!\.gitkeep$).*", path.removeprefix(PICTURES))]
    if not found:
        look.faults.append(f"{SYSTEM} {PICTURES}: no picture is there")
    sizes = defaultdict(list)
    for path in found:
        name = re.fullmatch(rf"(\d+)/({NAME})\.png", path.removeprefix(PICTURES))
        if name:
            sizes[name[2]].append(name[1])
        else:
            look.faults.append(f"{SYSTEM} {path!a}: is no picture of an icon")
    for name, all_of in sizes.items():
        look.asks[name].add(f"{SYSTEM} {PICTURES}" + (f"{{{','.join(sorted(all_of, key=int))}}}" if len(all_of) > 1 else all_of[0]) + f"/{name}.png")


def family(look, elsewhere):
    """The copies that the list of the family names, and the programs in it without one."""
    place, programs, served = f"{SDK} {LIST}", {}, set()
    try:
        said = drift.strict(look.file(SDK, LIST) or "")
        members, rows = list(said["members"]), list(said["rows"])
    except (ValueError, KeyError, TypeError, RecursionError):
        look.faults.append(f"{place}: is no list of members and rows, so nobody knows what the programs show")
        return
    for member in members:
        try:
            if member["kind"] == "program":
                programs[re.fullmatch(r"https://github\.com/rizonesoft/([\w.-]+)", member["repository"])[1]] = member["name"].lower()
        except (KeyError, TypeError, AttributeError):
            look.faults.append(f"{place}: the member {member!a:.150} cannot be read")
    if not programs:
        look.faults.append(f"{place}: no program is in it")
    for row in rows:
        try:
            if row["kind"] != "copy" or row["owner"] != OURS:
                continue
            consumer, path = row["consumer"], row["from"]
            name = TAKEN.fullmatch(path)
            asks = f"{place}, {consumer}" if isinstance(consumer, str) and re.fullmatch(r"[\w.-]+", consumer) else None
        except (KeyError, TypeError):
            look.faults.append(f"{place}: the row {row!a:.150} cannot be read")
            continue
        if not asks:
            look.faults.append(f"{place}: the row {row!a:.150} names no program")
        elif name:
            look.asks[name[1] or name[2]].add(asks)
            served.add(consumer)
            if (name[1] or name[2]) in elsewhere:     # an owner elsewhere answers for its program, never for a copy from here
                look.faults.append(f"{OWN}: gives {name[1] or name[2]} to {elsewhere[name[1] or name[2]]['owner']}, and {asks} takes {path} from here")
        elif consumer in programs:
            look.faults.append(f"{place}: the row of {consumer!a} takes {path!a}, which is no icon")
    for consumer, name in sorted(programs.items()):
        if consumer not in served and name not in elsewhere:
            look.faults.append(f"{place}: {consumer} has no row for its icon. Add one there, or name the owner of its icon in {OWN}")


def owned(look, name, own):
    """An icon that another repository owns has to stand there."""
    there = look.tree(own["owner"])
    look.faults += [f"{name}: {own['owner']} owns it, and has no {path}" for path in own["files"].values() if there.get(path, (None, None))[1] is None]


def load(path, right):
    """A list of this repository: what is wrong with it is said with its name, and never read as an empty one."""
    try:
        said = drift.strict((ROOT / path).read_bytes())
        if right(said):
            return said
        why = "it has not the form it should have"
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, NotMet) as error:
        why = f"{type(error).__name__}: {error}"
    raise SystemExit(f"{path}: cannot be read ({why})")


def words(*values):
    return all(isinstance(value, str) and value.strip() for value in values)


def lists():
    here = load(CATALOGUE, lambda said: said["icons"] and words(*said["icons"]) and all(isinstance(row, dict) for row in said["icons"].values()))["icons"]
    said = load(CONSUMERS, lambda said: any(entry["kind"] == "program" for entry in parse_consumers(json.dumps(said))))
    programs = [entry["name"] for entry in said["consumers"] if entry["kind"] == "program"]
    known = load(OWN, lambda said: all(words(name, own["owner"], own["why"], *own["files"].values()) and set(own["files"]) == SIZES and len(set(own["files"].values())) == len(SIZES) for name, own in said["elsewhere"].items())
                 and all(words(group["why"], *group["icons"]) and group["icons"] for group in said["unused"]))
    return here, programs, known["elsewhere"], known["unused"]


def whole(name):
    """What an icon lacks here of its three drawings."""
    ways = [[f"icons/{folder}/{name}{small}.svg" for small in ("", ".24", ".16")] for folder in ("apps", "src")]
    lacks = [[path for path in way if not (ROOT / path).is_file()] for way in ways]
    return min(lacks, key=len)


def main(given=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--unused", action="store_true")
    show = parser.parse_args(given).unused
    here, programs, elsewhere, groups = lists()
    look = Look()
    for name in programs:
        look.asks[name.lower()].add(f"{CONSUMERS}, {name}")
    look.ask([SYSTEM, SDK, *(own["owner"] for own in elsewhere.values())])
    look.at(packed)
    look.at(pictures)
    look.at(family, elsewhere)
    everybody = not look.silent     # who asks is known: an owner that is silent asks for nothing
    for name, own in sorted(elsewhere.items()):
        look.at(owned, name, own)
    faults, stays = look.faults, Counter(name for group in groups for name in group["icons"])
    for name, places in sorted(look.asks.items()):
        if name in elsewhere:
            continue
        lacks, by = whole(name), f"asked for by {'; '.join(sorted(places))}"
        if name not in here:
            faults.append(f"{name}: is not here, {by}. Draw it, or name its owner in {OWN}")
        elif lacks:
            faults.append(f"{name}: is in {CATALOGUE} without {', '.join(lacks)}, {by}")
        if name in stays:
            faults.append(f"{OWN}: says why {name} stays, and it is {by}. Take it out there")
    faults += [f"{OWN}: gives {name} to {own['owner']}, and it is in {CATALOGUE} too" for name, own in elsewhere.items() if name in here]
    faults += [f"{OWN}: names {name}, which is not in {CATALOGUE}" for name in stays if name not in here]
    faults += [f"{OWN}: names {name} {count} times" for name, count in stays.items() if count > 1]
    unused = [name for name in here if name not in look.asks]
    if everybody:     # with a part unread, an icon may look unused that is not
        faults += [f"{name}: nobody asks for it. Say in {OWN} why it stays, or take it out" for name in unused if name not in stays]
        faults += [f"{OWN}: gives {name} to {own['owner']}, and nobody asks for it" for name, own in elsewhere.items() if name not in look.asks]
        for group in groups if show else ():
            print(f"{group['why']}\n" + "".join(f"  {name}\n" for name in group["icons"] if name in unused), end="")
    print("\n".join([*faults, *(f"not looked at: {why}" for why in look.silent)]) or f"{len(look.asks)} icons are asked for, all are answered; {len(unused)} of the {len(here)} here stay for a reason")
    print("read: " + ", ".join(f"{owner} {commit[:9]}" for owner, (commit, _) in ((owner, seen) for owner, seen in look.read.items() if isinstance(seen, tuple))))
    return 1 if faults else os.EX_TEMPFAIL if look.silent else 0


if __name__ == "__main__":
    sys.exit(main())
