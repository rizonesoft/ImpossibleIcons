#!/bin/sh
# The pack for Linux in a real desktop, run inside its container: icons.sh <gnome|plasma> <folder with the archive opened>.
# It asks the desktop's own loader for names, and wants the file of our theme and nothing else.
set -eu
desk=$1 pack=$2
[ "$(id -u)" != 0 ] || { echo "Run this as a person, with docker run --user nobody: root may look at everything."; exit 1; }
export HOME=/tmp/person XDG_RUNTIME_DIR=/tmp/run; mkdir -p -m 700 $HOME $XDG_RUNTIME_DIR; unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_STATE_HOME
if [ -z "${DBUS_SESSION_BUS_ADDRESS:-}" ]; then exec dbus-run-session -- sh "$0" "$@"; fi     # after HOME: what the bus starts writes there too
bad() { echo "NOT: $*"; exit 1; }
names='folder user-home user-trash-full folder-download drive-harddisk computer printer text-plain application-pdf image-png x-office-spreadsheet package-x-generic utilities-terminal system-file-manager org.gnome.Settings'
case $desk in
  gnome)
    export XDG_CURRENT_DESKTOP=GNOME GSK_RENDERER=cairo
    now() { gsettings get org.gnome.desktop.interface icon-theme | tr -d "'"; }
    put() { gsettings set org.gnome.desktop.interface icon-theme "$1"; }
    none() { gsettings reset org.gnome.desktop.interface icon-theme; }
    before() { dconf write /org/gnome/desktop/interface/icon-theme "'AdwaitaLegacy'"; }
    dark() { gsettings set org.gnome.desktop.interface color-scheme prefer-dark; }
    cat > /tmp/find.js <<'J'
imports.gi.versions.Gtk = '3.0';
const Gtk = imports.gi.Gtk, theme = new Gtk.IconTheme();
theme.set_custom_theme(ARGV[0]);
for (const name of ARGV.slice(1)) for (const size of [16, 20, 24, 48, 256]) { const found = theme.lookup_icon(name, size, 0); print(`${name} ${size} ${found ? found.get_filename() : 'nothing'}`); }
J
    # GTK 4 is what the programs of GNOME use now, and GTK 3 many others. gtk4-icon-browser asks in the same way.
    cat > /tmp/find4.js <<'J'
imports.gi.versions.Gtk = '4.0';
const Gtk = imports.gi.Gtk, theme = new Gtk.IconTheme({theme_name: ARGV[0]});
for (const name of ARGV.slice(1)) for (const size of [16, 20, 24, 48, 256]) { const file = theme.lookup_icon(name, null, size, 1, Gtk.TextDirection.LTR, 0).get_file(); print(`${name} ${size} ${file ? file.get_path() : 'nothing'}`); }
J
    find_all() { gjs /tmp/find.js "$(now)" $names 2> /dev/null; gjs /tmp/find4.js "$(now)" $names 2> /dev/null; } ;;
  plasma)
    export XDG_CURRENT_DESKTOP=KDE QT_QPA_PLATFORM=offscreen
    now() { kreadconfig6 --file kdeglobals --group Icons --key Theme; }
    put() { kwriteconfig6 --file kdeglobals --group Icons --key Theme "$1"; }
    none() { kwriteconfig6 --file kdeglobals --group Icons --key Theme --delete; }
    before() { kwriteconfig6 --file kdeglobals --group Icons --key Theme breeze; }
    dark() { kwriteconfig6 --file kdeglobals --group General --key ColorScheme BreezeDark; }
    find_all() { for name in $names; do echo "$name 48 $(kiconfinder6 "$name" 2> /dev/null)"; done; } ;;
esac
ours() { find_all > /tmp/found; [ -s /tmp/found ] || bad 'the loader said nothing'; if grep -v "$HOME/.local/share/icons/$1/" /tmp/found; then bad "these do not come from $1"; fi; }

first=$(now)
mkdir -p $HOME/.local/share/icons/.ImpossibleIcons.new     # a folder of somebody else, whatever its name is
sh "$pack/install.sh"; [ "$(now)" = ImpossibleIcons ] || bad "$(now) is chosen"; ours ImpossibleIcons
sh "$pack/install.sh"; ours ImpossibleIcons     # twice
if [ "$desk" = gnome ]; then
  [ "$(wc -l < /tmp/found)" = 150 ] || bad "$(wc -l < /tmp/found) answers of GTK 3 and GTK 4, and not 75 of each"
  for want in 16:16 20:20 24:24 48:scalable 256:scalable; do [ "$(grep -c "^folder ${want%:*} .*/${want#*:}/places/folder.svg" /tmp/found)" = 2 ] || bad "${want%:*} pixels do not get their own drawing"; done
fi
sh "$pack/install.sh" --remove; [ "$(now)" = "$first" ] || bad "$(now) is there after, and $first before"
[ -d $HOME/.local/share/icons/.ImpossibleIcons.new ] || bad 'a folder of somebody else is gone'; rmdir $HOME/.local/share/icons/.ImpossibleIcons.new
[ -z "$(find $HOME/.local -name '*mpossible*')" ] || bad 'something is left'
before; first=$(now); dark
sh "$pack/install.sh"; [ "$(now)" = ImpossibleIcons-Dark ] || bad "$(now) is chosen in the dark"; ours ImpossibleIcons-Dark
sh "$pack/install.sh" --remove; [ "$(now)" = "$first" ] || bad "$(now) is there after, and $first before"
sh "$pack/install.sh"; case $desk in gnome) put HighContrast ;; plasma) put oxygen ;; esac
other=$(now); sh "$pack/install.sh" --remove; [ "$(now)" = "$other" ] || bad 'a theme that was chosen since then is gone'
# a desktop that does not answer: nothing changes, in both ways
mkdir -p /tmp/broken; for tool in dconf kreadconfig6; do printf '#!/bin/sh\nexit 1\n' > /tmp/broken/$tool; chmod +x /tmp/broken/$tool; done
if PATH=/tmp/broken:$PATH sh "$pack/install.sh"; then bad 'a desktop that does not answer counts as one without a choice'; fi
[ -z "$(find $HOME/.local -name '*mpossible*')" ] || bad 'an installation that was refused leaves something'
sh "$pack/install.sh"; if PATH=/tmp/broken:$PATH sh "$pack/install.sh" --remove; then bad 'icons are removed from a desktop that does not answer'; fi; ours ImpossibleIcons-Dark
mkdir -p /tmp/unread; printf '#!/bin/sh\nexit 1\n' > /tmp/unread/cat; chmod +x /tmp/unread/cat
if PATH=/tmp/unread:$PATH sh "$pack/install.sh" --remove; then bad 'a note that cannot be read counts as no choice'; fi; ours ImpossibleIcons-Dark
state=$HOME/.local/state/impossible-icons; chmod 000 "$state"
if sh "$pack/install.sh" --remove; then bad 'a note that cannot be looked at counts as no choice'; fi; chmod 700 "$state"
# the same from another desktop, and for a theme that cannot be looked at
chmod 000 "$state"; if XDG_CURRENT_DESKTOP=Other sh "$pack/install.sh" --remove; then bad 'a note of the other desktop that cannot be looked at counts as none'; fi; chmod 700 "$state"
chmod 000 $HOME/.local/share/icons/ImpossibleIcons; if sh "$pack/install.sh" --remove; then bad 'a theme that cannot be looked at counts as removed'; fi; chmod 755 $HOME/.local/share/icons/ImpossibleIcons
ours ImpossibleIcons-Dark
printf '#!/bin/sh\necho "ls: cannot access: Permission denied" >&2; exit 2\n' > /tmp/unread/ls; chmod +x /tmp/unread/ls; rm /tmp/unread/cat
if PATH=/tmp/unread:$PATH sh "$pack/install.sh" --remove; then bad 'a note that cannot be looked at counts as no choice'; fi; ours ImpossibleIcons-Dark
# Each tool fails once, at its first call, its second and so on, on the way there and on the way back. After it the desktop shows what it
# had, or the icons and the note are whole; and the next removal brings back exactly what was there.
case $desk in gnome) asks='dconf gsettings' ;; plasma) asks='kreadconfig6 kwriteconfig6' ;; esac
sh "$pack/install.sh" --remove > /dev/null; mkdir -p /tmp/flaky; runs=0; chose=$other
for kind in chosen none; do     # a theme that was chosen, and none: then the desktop has one of its own, and the note is empty
  if [ $kind = chosen ]; then put "$chose"; other=$chose note=$chose; else none; other=$(now) note=; fi
for way in '' --remove; do for tool in $asks ls grep cat cp mv mkdir mktemp rm realpath dirname; do
  printf '#!/bin/sh\nn=$(($(cat /tmp/count) + 1)); echo $n > /tmp/count; [ $n != "$(cat /tmp/fails)" ] || exit 2\nexec %s "$@"\n' "$(command -v $tool)" | sed "s#\$(cat #\$($(command -v cat) #g" > /tmp/flaky/$tool; chmod +x /tmp/flaky/$tool; fails=0
  while :; do
    fails=$((fails + 1)); [ -z "$way" ] || sh "$pack/install.sh" > /dev/null; echo 0 > /tmp/count; echo $fails > /tmp/fails
    PATH=/tmp/flaky:$PATH sh "$pack/install.sh" $way > /tmp/said 2>&1 || true
    runs=$((runs + 1)); case $(now) in
      "$other") ;;
      ImpossibleIcons*) [ -f "$state/$desk" ] && [ "$(cat "$state/$desk")" = "$note" ] || bad "$tool failed at call $fails of '$way', and the note is gone"
        ours "$(now)" ;;
      *) bad "$tool failed at call $fails of '$way', and $(now) is chosen" ;;
    esac
    sh "$pack/install.sh" --remove > /dev/null || bad "$tool failed at call $fails of '$way', and the next removal does not end"
    [ "$(now)" = "$other" ] || bad "$tool failed at call $fails of '$way', and $(now) is there after the next removal"
    [ -z "$(find $HOME/.local/share/icons -name 'ImpossibleIcons*')" ] || bad "$tool failed at call $fails of '$way', and the icons stay after the next removal"
    [ "$(cat /tmp/count)" -ge $fails ] || break
  done; rm /tmp/flaky/$tool
done; done; done; echo "$runs runs with one call that fails"
other=$chose; put "$other"
sh "$pack/install.sh" > /dev/null
# two runs at the same moment: the second one says so and changes nothing
exec 8< $HOME; flock 8; for way in '' --remove; do if sh "$pack/install.sh" $way 8<&-; then bad 'two runs at the same moment'; fi; done; exec 8<&-; ours "$(now)"
# removed from the other desktop of the same person: this one gets back what it had, too
mkdir -p /tmp/other; printf '#!/bin/sh\n' > /tmp/other/kreadconfig6; chmod +x /tmp/other/kreadconfig6
if [ "$desk" = gnome ]; then PATH=/tmp/other:$PATH XDG_CURRENT_DESKTOP=KDE sh "$pack/install.sh" --remove; else XDG_CURRENT_DESKTOP=Other sh "$pack/install.sh" --remove; fi
[ "$(now)" = "$other" ] || bad "$(now) is there after a removal from another desktop, and $other before"
mkdir -p $HOME/.local/share/icons/ImpossibleIcons; echo mine > $HOME/.local/share/icons/ImpossibleIcons/index.theme
if sh "$pack/install.sh"; then bad 'it wrote over a theme of somebody else'; fi
[ "$(cat $HOME/.local/share/icons/ImpossibleIcons/index.theme)" = mine ] || bad 'a theme of somebody else is gone'
echo "$desk: $(wc -l < /tmp/found) answers of its loader, all right"
