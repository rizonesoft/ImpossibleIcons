FROM fedora:43
RUN dnf -y -q --setopt=install_weak_deps=False install kf6-kconfig kf6-kiconthemes breeze-icon-theme oxygen-icon-theme dbus-daemon findutils && dnf clean all
