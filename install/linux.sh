#!/bin/sh
trap 'echo "This script did not arrive whole. Nothing was changed." >&2; exit 1' EXIT     # main takes this back
# Installs the icons of Impossible Icons for you alone and chooses them in GNOME or KDE Plasma. No administrator is needed.
#   sh install.sh            the light or the dark theme, as your desktop is now
#   sh install.sh --remove   the icons that you had come back
set -u
here=$(dirname "$(realpath "$0")")
icons=${XDG_DATA_HOME:-${HOME:?}/.local/share}/icons
state=${XDG_STATE_HOME:-${HOME:?}/.local/state}/impossible-icons
themes='ImpossibleIcons ImpossibleIcons-Dark'
key='org.gnome.desktop.interface icon-theme'

fail() { printf '%s\n' "$*" >&2; exit 1; }
kde() { for n in 6 5; do if command -v "k$1config$n" > /dev/null; then echo "k$1config$n"; return; fi; done; return 1; }
desktop() {
  case ":${XDG_CURRENT_DESKTOP:-}:" in
    *:KDE:*) echo plasma ;;
    *) if command -v gsettings > /dev/null && gsettings get $key > /dev/null 2>&1; then echo gnome; else echo other; fi ;;
  esac
}
# The theme that was chosen, or nothing when none was: then the desktop shows its own.
chosen() {
  case $1 in
    gnome)
      if command -v dconf > /dev/null; then name=$(dconf read /org/gnome/desktop/interface/icon-theme); else name=$(gsettings get $key); fi || return 1
      name=${name#\'}; printf '%s\n' "${name%\'}" ;;
    plasma) "$(kde read)" --file kdeglobals --group Icons --key Theme ;;
  esac
}
choose() {
  case $1 in
    gnome) if [ -n "$2" ]; then gsettings set $key "$2"; else gsettings reset $key; fi ;;
    plasma)
      if [ -n "$2" ]; then "$(kde write)" --file kdeglobals --group Icons --key Theme "$2"; else "$(kde write)" --file kdeglobals --group Icons --key Theme --delete; fi || return 1
      dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:0 2> /dev/null || true ;;     # programs that run read it now
  esac && said=$(chosen "$1") && [ "$said" = "$2" ]
}
dark() {
  case $1 in
    gnome) gsettings get org.gnome.desktop.interface color-scheme 2> /dev/null | grep -q dark ;;
    plasma) "$(kde read)" --file kdeglobals --group General --key ColorScheme | grep -qi dark ;;
    *) false ;;
  esac
}
ours() { case " $themes " in *" $1 "*) [ -n "$1" ] ;; *) false ;; esac; }
# Whether a file is there. Only the system's own "No such file" is a no: what cannot be looked at ends this before anything changes.
there() {
  said=$(LC_ALL=C ls -d "$1" 2>&1) && return 0
  case $said in *'No such file or directory'*) return 1 ;; *) fail "$1 cannot be looked at. Nothing was $2." ;; esac
}
# A folder of this name that is not from here is somebody's own.
made_here() {
  there "$icons/$1/index.theme" "$2" || return 1
  grep -qx 'Comment=Icons of the Impossible family, drawn for each size' "$icons/$1/index.theme" 2> /dev/null; case $? in 0) ;; 1) return 1 ;; *) fail "$icons/$1 cannot be read. Nothing was $2." ;; esac
}

install() {
  desk=$(desktop); theme=ImpossibleIcons; if dark "$desk"; then theme=ImpossibleIcons-Dark; fi
  for name in $themes; do
    [ -f "$here/$name/index.theme" ] || fail "$here/$name is missing. Extract the whole download first. Nothing was changed."
    if there "$icons/$name" changed && ! made_here "$name" changed; then fail "$icons/$name is not from Impossible Icons. Move it away and start again. Nothing was changed."; fi
  done
  mkdir -p "$icons" "$state" || fail 'Nothing was changed.'
  # All of it is written beside its place first, so a full disk changes nothing.
  new=$(mktemp -d "$icons/.impossible-icons.XXXXXX") || fail 'Nothing was changed.'
  trap 'rm -rf "$new"; rmdir "$state" 2> /dev/null' EXIT; trap 'exit 1' HUP INT TERM
  for name in $themes; do cp -R "$here/$name" "$new/$name" || fail 'The icons could not be written. Nothing was changed.'; done
  if [ "$desk" != other ]; then     # what was there is kept before the first change, and a second installation keeps the first answer
    was=$(chosen "$desk") || fail 'The desktop does not say which icons it has. Nothing was changed.'
    if ! ours "$was"; then printf '%s\n' "$was" > "$state/$desk.new" && mv "$state/$desk.new" "$state/$desk" || fail 'The icons that you have could not be noted. Nothing was changed.'; fi
  fi
  for name in $themes; do rm -rf "${icons:?}/$name"; mv -T "$new/$name" "$icons/$name" || fail "$icons/$name could not be put in place. Start this again."; done
  if [ "$desk" = other ]; then echo "The icons are in $icons. Choose \"Impossible Icons\" in the settings of your desktop."; return; fi
  choose "$desk" "$theme" || fail "The icons are in $icons, but the desktop did not take them. Choose \"Impossible Icons\" in its settings."
  echo "The light and the dark icons are in $icons, and your desktop shows $theme now. To go back: sh install.sh --remove"
}

remove() {
  now=$(desktop); gone=
  for name in $themes; do if made_here "$name" removed; then gone="$gone $name"; fi; done     # looked at before the first change
  for desk in gnome plasma; do     # each desktop of this person that has the icons, and not only the one that runs
    [ "$desk" = "$now" ] || there "$state/$desk" removed || continue
    was=$(chosen "$desk") || fail "$desk does not say which icons it has. Nothing was removed."
    ours "$was" || continue     # another theme that was chosen since then stays
    old=; if there "$state/$desk" removed; then old=$(cat "$state/$desk") || fail "$state/$desk should say which icons you had, and it cannot be read. Nothing was removed."; fi
    choose "$desk" "$old" || fail "$desk did not take the icons that you had. Nothing was removed."
  done
  for name in $gone; do rm -rf "${icons:?}/$name" || fail "$icons/$name could not be removed."; done
  rm -f "$state/gnome" "$state/plasma" "$state/gnome.new" "$state/plasma.new"; rmdir "$state" 2> /dev/null
  echo 'The icons are removed, and your desktop shows those that you had.'
}

main() {
  trap - EXIT
  # One run at a time: a second one would note what the first is changing. The lock is gone when this ends, however it ends.
  exec 9< "$HOME" && flock -n 9 || fail 'Another installation or removal runs now. Nothing was changed.'
  case "${1:-}" in '') install ;; --remove) remove ;; *) fail 'sh install.sh [--remove]' ;; esac
}
main "$@"
