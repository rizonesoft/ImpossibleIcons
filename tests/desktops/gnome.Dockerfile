FROM fedora:43
RUN dnf -y -q --setopt=install_weak_deps=False install gsettings-desktop-schemas glib2 dconf gjs gtk3 gtk4 dbus-daemon adwaita-icon-theme adwaita-icon-theme-legacy librsvg2 findutils && dnf clean all
