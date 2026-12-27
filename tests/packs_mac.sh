#!/bin/sh
# The pack for a Mac, read by the Mac itself: packs_mac.sh <folder with the archive opened>. Each .icns is taken apart by iconutil, and
# install.sh gives the folders of a home of its own their icons and takes them back.
set -eu
pack=$1 work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
for file in "$pack"/*.icns; do
  name=$(basename "$file" .icns)
  iconutil -c iconset -o "$work/$name.iconset" "$file"
  python3 - "$work/$name.iconset" "$name" <<'P'
import sys
from pathlib import Path
from PIL import Image, ImageChops
folder, name = Path(sys.argv[1]), sys.argv[2]
want = {"icon_16x16.png": 16, "icon_16x16@2x.png": 32, "icon_32x32.png": 32, "icon_32x32@2x.png": 64, "icon_128x128.png": 128, "icon_128x128@2x.png": 256, "icon_256x256.png": 256, "icon_256x256@2x.png": 512, "icon_512x512.png": 512}
there = {p.name for p in folder.iterdir()}
assert there == set(want), f"{name}: {sorted(there ^ set(want))}"
for file, size in want.items():
    ground = Image.new("RGBA", (size, size), "#808080")
    made, drawn = (Image.alpha_composite(ground, Image.open(p).convert("RGBA")).convert("RGB") for p in (folder / file, Path(f"install/mac/512/{name}.png" if size == 512 else f"icons/color/{size}/{name}.png")))
    far = max(high for _, high in ImageChops.difference(made, drawn).getextrema())
    assert made.size == (size, size) and far <= 8, f"{name}: {file} is {far} of 255 away from the drawing"
P
done
export HOME="$work/home"; mark=$(printf 'Icon\r') list="$HOME/Library/Application Support/Impossible Icons/folders"
mkdir -p "$HOME/Desktop" "$HOME/Documents" "$HOME/Music" "$HOME/Own" "$HOME/Library"
no() { echo "NOT: $*"; exit 1; }
has() { for f in "$@"; do [ -e "$HOME/$f/$mark" ] || no "$f has no icon"; done; }
bare() { for f in "$@"; do [ ! -e "$HOME/$f/$mark" ] || no "the icon of $f stays"; done; }
look() { shasum -a 256 "$HOME/$1/$mark/..namedfork/rsrc"; }
hand() { osascript -l JavaScript -e 'ObjC.import("AppKit"); function run([icon, folder]) { return $.NSWorkspace.sharedWorkspace.setIconForFileOptions($.NSImage.alloc.initWithContentsOfFile(icon), folder, 0) ? "yes" : "no"; }' "$pack/$1.icns" "$HOME/$2" > /dev/null; }
hand drive_usb Documents; theirs=$(look Documents)     # somebody chose this one before
sh "$pack/install.sh"; has Desktop Music; bare Own
[ "$(look Documents)" = "$theirs" ] || no 'the icon that was there is another one'
cp "$list" "$work/first"; sh "$pack/install.sh" > /dev/null; has Desktop Music; [ "$(cut -f 2 "$list" | sort)" = "$(cut -f 2 "$work/first" | sort)" ] || no 'a second run notes other folders'
[ "$(look Documents)" = "$theirs" ] || no 'the second run changes the icon that was there'
hand drive_usb Music; later=$(look Music)     # and this one after the installation
sh "$pack/install.sh" --remove; bare Desktop; [ "$(look Documents)" = "$theirs" ] || no 'the way back takes the icon that was there'; [ "$(look Music)" = "$later" ] || no 'the way back takes an icon that was chosen later'
[ ! -e "$list" ] || no 'the list stays'
sh "$pack/install.sh" --remove > /dev/null     # and once more without anything to take back
printf 'new\t%s\n' "$HOME/Desktop" > "$work/cut"; mkdir -p "${list%/*}"; mv "$work/cut" "$list"; hand folder_desktop Desktop     # a run that was cut off before its note
sh "$pack/install.sh" --remove > /dev/null; bare Desktop
echo "the pack for a Mac: $(ls "$pack"/*.icns | wc -l | tr -d ' ') files, and the way there and back, all right"
