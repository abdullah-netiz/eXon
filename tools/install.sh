#!/bin/sh
# Installs EXON for the current user. Needs no root and touches nothing outside your home folder.
# Run it again to update: an EXON that is open keeps running until you restart it.
#
#   install.sh               install EXON into ~/.local; from the source code, build it first
#   install.sh --no-build    install what is already in build/
#   install.sh --remove      take EXON out again; your settings, keywords and cases stay
set -eu
stop() { echo "install.sh: $1" >&2; exit 1; }
cd "$(dirname "$0")"
# In the download, the programs are beside this script. In the source code they are in build/.
if [ -e exon-window ]; then programs=.; else cd ..; programs=build; fi

prefix=${PREFIX:-$HOME/.local}
data=${XDG_DATA_HOME:-$HOME/.local/share}
config=${XDG_CONFIG_HOME:-$HOME/.config}
bin=$prefix/bin
case "$bin" in *[\"\\%\&\|]*) echo "install.sh: can't install into $bin: unusual characters in the path" >&2; exit 2 ;; esac

case "${1:-}" in
    "")
        if [ $programs = build ]; then
            mkdir -p build
            # The packages of Blood that EXON uses, as package.lock names them. Quick once they are there.
            blood pkg fetch
            blood build exon.cli.main -o build/exon
            blood build exon.window.main -o build/exon-window
        fi
        ;;
    --no-build) ;;
    --remove)
        if command -v systemctl >/dev/null; then systemctl --user disable --quiet exon.service 2>/dev/null || true; fi
        rm -f "$bin/exon" "$bin/exon-window" "$data/icons/hicolor/scalable/apps/exon.svg" "$data/applications/exon.desktop" "$config/systemd/user/exon.service"
        if command -v systemctl >/dev/null; then systemctl --user daemon-reload || true; fi
        echo "Removed EXON. Your own files are still in $config/exon and $data/exon; delete those folders if you don't want them."
        exit 0
        ;;
    *) echo "usage: install.sh [--no-build | --remove]" >&2; exit 2 ;;
esac

# Before anything is changed: can this computer run it at all?
[ "$(uname -sm)" = "Linux x86_64" ] || stop "EXON runs on 64-bit Linux on Intel and AMD processors. This is $(uname -sm)."
grep -q avx2 /proc/cpuinfo || stop "this processor is too old: EXON needs AVX2, which most have had since 2015."
problem=$($programs/exon --version 2>&1) || stop "EXON doesn't run on this system. It needs Ubuntu 24.04, Fedora 40, Debian 13, or another one as new as those.
$problem"

# Written beside the final name and renamed, so a running program's file is never changed.
put() { # put MODE SOURCE TARGET
    mkdir -p "$(dirname "$3")"
    install -m "$1" "$2" "$3.new"
    mv -f "$3.new" "$3"
}
fill() { # fill SOURCE TARGET
    filled=$(mktemp)
    sed "s|@BIN@|$bin|g" "$1" > "$filled"
    put 644 "$filled" "$2"
    rm -f "$filled"
}

put 755 $programs/exon "$bin/exon"
put 755 $programs/exon-window "$bin/exon-window"
put 644 packaging/exon.svg "$data/icons/hicolor/scalable/apps/exon.svg"
fill packaging/exon.desktop.in "$data/applications/exon.desktop"
fill packaging/exon.service.in "$config/systemd/user/exon.service"

# Keyword launchers name the program they start, which may have moved.
"$bin/exon" key sync
if command -v systemctl >/dev/null; then systemctl --user daemon-reload || true; fi
if command -v update-desktop-database >/dev/null; then update-desktop-database -q "$data/applications" || true; fi

echo "Installed $("$bin/exon" --version) in $bin."

# What EXON uses from the system. A desktop has nearly all of it already.
libraries=$(ldd "$bin/exon-window" | sed -n 's/^[[:space:]]*\([^ ]*\) => not found.*/\1/p' | sort -u | tr '\n' ' ')
PATH=$PATH:/usr/sbin:/sbin ldconfig -p 2>/dev/null | grep -q 'libvulkan\.so\.1' || libraries="${libraries}libvulkan.so.1 "
tools=""
for t in dig nmap tcpdump whois file notify-send xdg-open; do command -v $t >/dev/null || tools="$tools $t"; done
ID="" ID_LIKE=""
if [ -r /etc/os-release ]; then . /etc/os-release; fi
case " $ID $ID_LIKE " in
    *" fedora "*)
        need="sudo dnf install libwayland-client libxkbcommon libxcb harfbuzz fontconfig freetype vulkan-loader mesa-vulkan-drivers"
        want="sudo dnf install bind-utils nmap tcpdump whois file libnotify xdg-utils"
        ;;
    *" ubuntu "*|*" debian "*)
        need="sudo apt update && sudo apt install libwayland-client0 libxkbcommon0 libxcb1 libxcb-randr0 libharfbuzz0b libfontconfig1 libfreetype6 libvulkan1 mesa-vulkan-drivers"
        want="sudo apt update && sudo apt install bind9-dnsutils nmap tcpdump whois file libnotify-bin xdg-utils"
        ;;
    *) need="" want="" ;;
esac
if [ -n "$libraries" ]; then
    printf '\nEXON can'\''t open yet, because this system lacks: %s\n' "$libraries"
    if [ -n "$need" ]; then printf 'This installs them:\n\n    %s\n' "$need"; fi
fi
if [ -n "$tools" ]; then
    printf '\nResearch commands, links and desktop notifications also use:%s\n' "$tools"
    if [ -n "$want" ]; then printf 'This installs them:\n\n    %s\n' "$want"; fi
fi
case ":$PATH:" in
    *":$bin:"*) ;;
    *) printf '\nLog out and in once, so that the command "exon" is found outside EXON too.\n' ;;
esac
printf '\nOpen EXON from your apps. To have it open by itself at login: %s/exon autostart on\n' "$bin"
