#!/bin/sh
# The pack for Linux in a real desktop, run inside its container: icons.sh <gnome|plasma> <folder with the archive opened>.
# It asks the desktop's own loader for names, and wants the file of our theme and nothing else.
set -eu
desk=$1 pack=$2
export HOME=/tmp/person XDG_RUNTIME_DIR=/tmp/run; mkdir -p -m 700 $HOME $XDG_RUNTIME_DIR; unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_STATE_HOME
if [ -z "${DBUS_SESSION_BUS_ADDRESS:-}" ]; then exec dbus-run-session -- sh "$0" "$@"; fi     # after HOME: what the bus starts writes there too
bad() { echo "NOT: $*"; exit 1; }
names='folder user-home user-trash-full folder-download drive-harddisk computer printer text-plain application-pdf image-png x-office-spreadsheet package-x-generic utilities-terminal system-file-manager org.gnome.Settings'
case $desk in
  gnome)
    export XDG_CURRENT_DESKTOP=GNOME GSK_RENDERER=cairo
    now() { gsettings get org.gnome.desktop.interface icon-theme | tr -d "'"; }
    before() { dconf write /org/gnome/desktop/interface/icon-theme "'AdwaitaLegacy'"; }
    dark() { gsettings set org.gnome.desktop.interface color-scheme prefer-dark; }
    cat > /tmp/find.js <<'J'
imports.gi.versions.Gtk = '3.0';
const Gtk = imports.gi.Gtk, theme = new Gtk.IconTheme();
theme.set_custom_theme(ARGV[0]);
for (const name of ARGV.slice(1)) for (const size of [16, 20, 24, 48, 256]) { const found = theme.lookup_icon(name, size, 0); print(`${name} ${size} ${found ? found.get_filename() : 'nothing'}`); }
J
    find_all() { gjs /tmp/find.js "$(now)" $names 2> /dev/null; } ;;
  plasma)
    export XDG_CURRENT_DESKTOP=KDE QT_QPA_PLATFORM=offscreen
    now() { kreadconfig6 --file kdeglobals --group Icons --key Theme; }
    before() { kwriteconfig6 --file kdeglobals --group Icons --key Theme breeze; }
    dark() { kwriteconfig6 --file kdeglobals --group General --key ColorScheme BreezeDark; }
    find_all() { for name in $names; do echo "$name 48 $(kiconfinder6 "$name" 2> /dev/null)"; done; } ;;
esac
ours() { find_all > /tmp/found; [ -s /tmp/found ] || bad 'the loader said nothing'; if grep -v "$HOME/.local/share/icons/$1/" /tmp/found; then bad "these do not come from $1"; fi; }

first=$(now)
sh "$pack/install.sh"; [ "$(now)" = ImpossibleIcons ] || bad "$(now) is chosen"; ours ImpossibleIcons
sh "$pack/install.sh"; ours ImpossibleIcons     # twice
if [ "$desk" = gnome ]; then grep -q 'folder 16 .*/16/places/folder.svg' /tmp/found && grep -q 'folder 20 .*/20/' /tmp/found && grep -q 'folder 48 .*/scalable/' /tmp/found || bad 'a size does not get its own drawing'; fi
sh "$pack/install.sh" --remove; [ "$(now)" = "$first" ] || bad "$(now) is there after, and $first before"
[ -z "$(find $HOME/.local -name '*mpossible*')" ] || bad 'something is left'
before; first=$(now); dark
sh "$pack/install.sh"; [ "$(now)" = ImpossibleIcons-Dark ] || bad "$(now) is chosen in the dark"; ours ImpossibleIcons-Dark
sh "$pack/install.sh" --remove; [ "$(now)" = "$first" ] || bad "$(now) is there after, and $first before"
sh "$pack/install.sh"; case $desk in gnome) gsettings set org.gnome.desktop.interface icon-theme HighContrast ;; plasma) kwriteconfig6 --file kdeglobals --group Icons --key Theme oxygen ;; esac
other=$(now); sh "$pack/install.sh" --remove; [ "$(now)" = "$other" ] || bad 'a theme that was chosen since then is gone'
mkdir -p $HOME/.local/share/icons/ImpossibleIcons; echo mine > $HOME/.local/share/icons/ImpossibleIcons/index.theme
if sh "$pack/install.sh"; then bad 'it wrote over a theme of somebody else'; fi
[ "$(cat $HOME/.local/share/icons/ImpossibleIcons/index.theme)" = mine ] || bad 'a theme of somebody else is gone'
echo "$desk: $(wc -l < /tmp/found) answers of its loader, all right"
