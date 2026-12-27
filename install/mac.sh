#!/bin/sh
trap 'echo "This script did not arrive whole. Nothing was changed." >&2; exit 1' EXIT     # main takes this back
# Gives the folders of your home their icons from Impossible Icons. No administrator is needed.
#   sh install.sh            Desktop, Documents, Downloads, Movies, Music, Pictures and Public
#   sh install.sh --remove   those folders look as they did before
set -u
here=$(cd "$(dirname "$0")" && pwd -P)
state="${HOME:?}/Library/Application Support/Impossible Icons"
list="$state/folders"
own=$(printf 'Icon\r')     # the file in which Finder keeps the icon of a folder

fail() { printf '%s\n' "$*" >&2; exit 1; }
# Finder's own way: an icon for a folder, or none.
finder() {
  [ "$(osascript -l JavaScript -e 'ObjC.import("AppKit"); function run([folder, icon]) { const image = icon ? $.NSImage.alloc.initWithContentsOfFile(icon) : $(); return $.NSWorkspace.sharedWorkspace.setIconForFileOptions(image, folder, 0) ? "yes" : "no"; }' "$1" "$2" 2> /dev/null)" = yes ]
}
mark() { shasum -a 256 "$1/$own/..namedfork/rsrc" 2> /dev/null | cut -d ' ' -f 1; }
# The list has a line for each folder that gets its icon here: the mark of that icon, and the folder.
noted() { [ -f "$list" ] && awk -F '\t' -v folder="$1" '$2 == folder { print $1; exit }' "$list"; }
note() {
  { [ ! -f "$list" ] || awk -F '\t' -v folder="$1" '$2 != folder' "$list"; [ -z "$2" ] || printf '%s\t%s\n' "$2" "$1"; } > "$list.new" && mv "$list.new" "$list"
}
# Somebody's own icon: there is one, and it is not the one that was given here.
theirs() { [ -e "$1/$own" ] && [ "$(noted "$1")" != "$(mark "$1")" ]; }
# macOS asks the person whether the Terminal may use a folder. An icon that is there and cannot be read is nobody's yet.
readable() { ls "$1" > /dev/null 2>&1 && { [ ! -e "$1/$own" ] || [ -n "$(mark "$1")" ]; }; }
# The mark that an icon will have: Finder gives it to a folder of our own first. So the list is right before a folder is changed.
trial() { rm -rf "$state/trial"; mkdir "$state/trial" && finder "$state/trial" "$1" && mark "$state/trial"; rm -rf "$state/trial"; }

install() {
  for name in desktop documents downloads videos music pictures shared; do [ -f "$here/folder_$name.icns" ] || fail "folder_$name.icns is missing. Extract the whole download first. Nothing was changed."; done
  mkdir -p "$state" || fail 'Nothing was changed.'
  done=0 left=0 kept=0
  while read -r name icon; do
    folder="$HOME/$name"
    [ -d "$folder" ] && [ ! -L "$folder" ] || continue
    if ! readable "$folder"; then left=$((left + 1)); echo "$name: macOS did not allow it" >&2; continue; fi
    if theirs "$folder"; then echo "$name: has an icon of its own, which stays"; kept=$((kept + 1)); continue; fi
    given=$(trial "$here/folder_$icon.icns"); [ -n "$given" ] || fail 'Finder does not give a folder an icon here.'
    note "$folder" "$given" || fail "The list of folders could not be written, so $name and those after it stay as they are."
    if finder "$folder" "$here/folder_$icon.icns" && [ -e "$folder/$own" ]; then note "$folder" "$(mark "$folder")"; done=$((done + 1)); echo "$name: has its icon"
    else [ -e "$folder/$own" ] || note "$folder" ''; left=$((left + 1)); echo "$name: macOS did not allow it" >&2; fi
  done <<L
Desktop desktop
Documents documents
Downloads downloads
Movies videos
Music music
Pictures pictures
Public shared
L
  echo "$done folders have their icons, $kept keep one of their own, $left were not allowed. To go back: sh install.sh --remove"
  [ "$left" = 0 ] || fail 'Allow the Terminal to use your folders in System Settings, Privacy & Security, Files and Folders, and start this again.'
}

remove() {
  left=0
  if [ -f "$list" ]; then
    cp "$list" "$list.old" || fail 'Nothing was changed.'
    while IFS='	' read -r _ folder; do
      if [ -d "$folder" ] && ! readable "$folder"; then echo "$folder: macOS did not allow it" >&2; left=1; continue; fi
      if [ -d "$folder" ] && [ -e "$folder/$own" ] && ! theirs "$folder"; then finder "$folder" '' && [ ! -e "$folder/$own" ] || { echo "$folder: macOS did not allow it" >&2; left=1; continue; }; fi
      note "$folder" ''
    done < "$list.old"
    rm -f "$list.old"
  fi
  [ "$left" = 0 ] || fail 'The folders named above still have their icons. Allow the Terminal to use them in System Settings, Privacy & Security, Files and Folders, and start this again.'
  rm -f "$list" "$list.new"; rmdir "$state" 2> /dev/null
  echo 'Your folders look as they did before.'
}

main() {
  trap - EXIT
  case "${1:-}" in '') install ;; --remove) remove ;; *) fail 'sh install.sh [--remove]' ;; esac
}
main "$@"
