"""The page that makes a folder: its colours, symbols and letters are whole, and the check of each refuses what breaks it."""
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import folders
import palette
import signs
import website




def test_each_colour_keeps_the_light_of_the_yellow_folder():
    tones = folders.tones(ROOT)
    assert len(tones) == 12 and next(iter(tones)) == "yellow"
    roles = palette.read(ROOT / "palette.json")["roles"]
    assert tones["yellow"] == {name: roles[name]["light"] for name in tones["yellow"]}     # so a yellow folder is the icon of the set
    order = sorted(folders.BODY, key=lambda n: folders.oklch(tones["yellow"][n])[0])
    for key, own in tones.items():
        lights = [round(folders.oklch(own[n])[0], 2) for n in order]
        assert key == "yellow" or lights == sorted(lights), key
        for sign in folders.DRAWN if key == "yellow" else folders.SIGN:
            assert min(folders.contrast(own[sign], own[g]) for g in ("manila.front.top", "manila.front.bottom")) >= 3, (key, sign)


def test_a_colour_with_a_sign_that_does_not_stand_out_is_refused(tmp_path):
    (tmp_path / "design").mkdir()
    shutil.copy(ROOT / "palette.json", tmp_path)
    listed = json.loads((ROOT / "design/folder-colours.json").read_text())
    listed["colours"]["blue"]["lighter"] = -.5
    (tmp_path / "design/folder-colours.json").write_text(json.dumps(listed))
    with pytest.raises(ValueError, match="blue"):
        folders.tones(tmp_path)


def test_the_symbols_and_the_letters_are_whole(tmp_path, monkeypatch):
    assert signs.faults() == []
    held = json.loads(signs.SIGNS.read_text())
    first = re.search(r"const FIRST = '([^']+)'", (ROOT / "site/make.js").read_text())[1].split()
    assert len(first) == len(set(first)) and [n for n in first if n not in held["signs"]] == []
    name, row = next(iter(held["signs"].items()))
    for bad in ('<script>alert(1)</script>', '<path d="M0 0h1" onload="alert(1)"/>', '<image href="https://example.org/a.png"/>', '<path d="M0 0h1"'):
        held["signs"][name] = [row[0], bad, row[2]]
        (tmp_path / "signs.json").write_text(json.dumps(held))
        monkeypatch.setattr(signs, "SIGNS", tmp_path / "signs.json")
        assert signs.faults(), bad


def test_code_for_react_names_attributes_as_javascript_does():
    drawing = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><!-- a note: fill-opacity="1" --><path stroke-width="2" d="M1-2 3-4" fill="url(#a-b)"/></svg>'
    react = website.component("a_b", drawing, "react")
    assert "export default function AB(props)" in react and '{...props}>' in react and 'strokeWidth="2" d="M1-2 3-4" fill="url(#a-b)"' in react and "<!--" not in react
    assert 'stroke-width="2"' in website.component("a_b", drawing, "vue")
