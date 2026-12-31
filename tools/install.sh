#!/bin/sh
# Builds EXON and installs it for the current user. Needs no root and touches nothing outside your
# home folder. Run it again to update: an EXON that is open keeps running until you restart it.
#
#   tools/install.sh               build, then install into ~/.local
#   tools/install.sh --no-build    install what is already in build/
#   tools/install.sh --remove      take EXON out again; your settings, keywords and cases stay
set -eu
cd "$(dirname "$0")/.."

prefix=${PREFIX:-$HOME/.local}
data=${XDG_DATA_HOME:-$HOME/.local/share}
config=${XDG_CONFIG_HOME:-$HOME/.config}
bin=$prefix/bin
case "$bin" in *[\"\\%\&\|]*) echo "install.sh: can't install into $bin: unusual characters in the path" >&2; exit 2 ;; esac

case "${1:-}" in
    "")
        mkdir -p build
        # The packages of Blood that EXON uses, as package.lock names them. Quick once they are there.
        blood pkg fetch
        blood build exon.cli.main -o build/exon
        blood build exon.window.main -o build/exon-window
        ;;
    --no-build) ;;
    --remove)
        if command -v systemctl >/dev/null; then systemctl --user disable --quiet exon.service 2>/dev/null || true; fi
        rm -f "$bin/exon" "$bin/exon-window" "$data/icons/hicolor/scalable/apps/exon.svg" "$data/applications/exon.desktop" "$config/systemd/user/exon.service"
        if command -v systemctl >/dev/null; then systemctl --user daemon-reload || true; fi
        echo "Removed EXON. Your own files are still in $config/exon and $data/exon; delete those folders if you don't want them."
        exit 0
        ;;
    *) echo "usage: tools/install.sh [--no-build | --remove]" >&2; exit 2 ;;
esac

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

put 755 build/exon "$bin/exon"
put 755 build/exon-window "$bin/exon-window"
put 644 packaging/exon.svg "$data/icons/hicolor/scalable/apps/exon.svg"
fill packaging/exon.desktop.in "$data/applications/exon.desktop"
fill packaging/exon.service.in "$config/systemd/user/exon.service"

# Keyword launchers name the program they start, which may have moved.
"$bin/exon" key sync
if command -v systemctl >/dev/null; then systemctl --user daemon-reload || true; fi
if command -v update-desktop-database >/dev/null; then update-desktop-database -q "$data/applications" || true; fi

echo "Installed EXON in $bin. Open it from your apps, or run: exon autostart on"
