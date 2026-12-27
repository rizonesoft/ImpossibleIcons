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
hand() { [ -z "$1" ] || [ -f "$pack/$1.icns" ] || no "there is no $1.icns"; osascript -l JavaScript -e 'ObjC.import("AppKit"); function run([icon, folder]) { return $.NSWorkspace.sharedWorkspace.setIconForFileOptions(icon ? $.NSImage.alloc.initWithContentsOfFile(icon) : $(), folder, 0) ? "yes" : "no"; }' "${1:+$pack/$1.icns}" "$HOME/$2" > /dev/null; }
hand drive_removable Documents; theirs=$(look Documents)     # somebody chose this one before
sh "$pack/install.sh"; has Desktop Music; bare Own
[ "$(look Documents)" = "$theirs" ] || no 'the icon that was there is another one'
cp "$list" "$work/first"; sh "$pack/install.sh" > /dev/null; has Desktop Music; [ "$(cut -f 2 "$list" | sort)" = "$(cut -f 2 "$work/first" | sort)" ] || no 'a second run notes other folders'
[ "$(look Documents)" = "$theirs" ] || no 'the second run changes the icon that was there'
hand drive_removable Music; later=$(look Music)     # and this one after the installation
sh "$pack/install.sh" --remove; bare Desktop; [ "$(look Documents)" = "$theirs" ] || no 'the way back takes the icon that was there'; [ "$(look Music)" = "$later" ] || no 'the way back takes an icon that was chosen later'
[ ! -e "$list" ] || no 'the list stays'
sh "$pack/install.sh" --remove > /dev/null     # and once more without anything to take back
# a run that was cut off after its note: the icon that it gave goes, and one that somebody chose stays
hand folder_desktop Own; mark_of=$(look Own | cut -d ' ' -f 1); hand '' Own; bare Own
cut_off() { mkdir -p "${list%/*}"; printf '%s\t%s\n' "$mark_of" "$HOME/Desktop" > "$list"; }
cut_off; hand folder_desktop Desktop; sh "$pack/install.sh" --remove > /dev/null; bare Desktop
cut_off; hand drive_removable Desktop; later=$(look Desktop); sh "$pack/install.sh" --remove > /dev/null; [ "$(look Desktop)" = "$later" ] || no 'an icon that was chosen after a run that was cut off is gone'; hand '' Desktop
# two runs at the same moment: the second one says so and changes nothing
lockf -k -t 0 "${TMPDIR:-/tmp}/impossible-icons-$(id -u).lock" sleep 5 & sleep 1; for way in '' --remove; do if sh "$pack/install.sh" $way > /dev/null 2>&1; then no 'two runs at the same moment'; fi; done; wait; bare Desktop
# a folder that macOS keeps from the Terminal: its line stays until it may be read again
sh "$pack/install.sh" > /dev/null; has Desktop; chmod 000 "$HOME/Desktop"
if sh "$pack/install.sh" --remove > /dev/null 2>&1; then no 'a folder that cannot be read is passed over'; fi
if sh "$pack/install.sh" > /dev/null 2>&1; then no 'an installation says nothing of a folder that cannot be read'; fi
grep -q "$HOME/Desktop" "$list" || no 'the line of a folder that cannot be read is gone'
chmod 755 "$HOME/Desktop"; chmod 000 "$HOME/Desktop/$mark"     # and an icon that cannot be read is not taken for somebody's own
if sh "$pack/install.sh" --remove > /dev/null 2>&1; then no 'an icon that cannot be read is passed over'; fi
grep -q "$HOME/Desktop" "$list" || no 'the line of an icon that cannot be read is gone'
chmod 644 "$HOME/Desktop/$mark"
# each tool fails once, at its first call, its second and so on, both ways: an icon that is there has its line, and the next removal ends it
hand '' Music; mkdir "$work/flaky"     # Music still had the icon that somebody chose
for tool in shasum ls awk cat cp mv mkdir osascript; do
  printf '#!/bin/sh\nn=$(($(/bin/cat "%s/count") + 1)); echo $n > "%s/count"; [ $n != "$(/bin/cat "%s/bad")" ] || exit 1\nexec %s "$@"\n' "$work" "$work" "$work" "$(command -v $tool)" > "$work/flaky/$tool"; chmod +x "$work/flaky/$tool"
  for way in '' --remove; do bad=0; while :; do
    bad=$((bad + 1)); [ -z "$way" ] || { sh "$pack/install.sh" > /dev/null; has Desktop Music; }; echo 0 > "$work/count"; echo $bad > "$work/bad"
    PATH="$work/flaky:$PATH" sh "$pack/install.sh" $way > /dev/null 2>&1 || true
    for f in Desktop Music; do [ ! -e "$HOME/$f/$mark" ] || grep -q "$HOME/$f\$" "$list" || no "the line of $f is gone when call $bad of $tool fails in '$way'"; done
    sh "$pack/install.sh" --remove > /dev/null || no "the next removal does not end after call $bad of $tool failed in '$way'"; bare Desktop Music
    [ "$(cat "$work/count")" -ge $bad ] || break
  done; done
  rm "$work/flaky/$tool"
done
sh "$pack/install.sh" > /dev/null; chmod 000 "${list%/*}"     # and a list that cannot be looked at is not one that is not there
if sh "$pack/install.sh" --remove > /dev/null 2>&1; then no 'a list that cannot be looked at counts as none'; fi
chmod 755 "${list%/*}"; has Desktop; sh "$pack/install.sh" --remove > /dev/null; bare Desktop; [ ! -e "${list%/*}" ] || no 'something is left'
echo "the pack for a Mac: $(ls "$pack"/*.icns | wc -l | tr -d ' ') files, and the way there and back, all right"
