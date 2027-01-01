#!/bin/sh
# Sets EXON up on Fedora or Ubuntu, from nothing to an icon among your apps:
#
#   ./setup.sh          shows what it needs, and asks before it uses sudo
#   ./setup.sh --yes    doesn't ask
#
# With sudo it installs packages from your system, and one graphics library in /usr/local. Everything
# else goes into your home folder. It is safe to run again: what is there already is left alone.
set -eu
cd "$(dirname "$0")"

yes=no
case "${1:-}" in
    "") ;;
    --yes) yes=yes ;;
    *) echo "usage: ./setup.sh [--yes]" >&2; exit 2 ;;
esac
say() { printf '\n\033[1m%s\033[0m\n' "$1"; }
stop() { printf '\nsetup.sh: %s\n' "$1" >&2; exit 1; }
agree() { # agree QUESTION
    [ "$yes" = yes ] && return 0
    printf '%s [Y/n] ' "$1"
    read -r answer || answer=n
    case "$answer" in ""|y|Y|yes) return 0 ;; *) return 1 ;; esac
}
as_root() { if [ "$(id -u)" = 0 ]; then "$@"; else sudo "$@"; fi; }
have() { command -v "$1" >/dev/null 2>&1; }

[ "$(uname -sm)" = "Linux x86_64" ] || stop "EXON runs on 64-bit Linux on Intel and AMD processors. This is $(uname -sm)."
grep -q avx2 /proc/cpuinfo || stop "this processor is too old: EXON needs AVX2, which most have had since 2015."

# Pinned, with their checksums: a changed download is refused.
blood_version=0.0.25
blood_sum=0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84
wgpu_version=v29.0.1.1
wgpu_sum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a
kept=${XDG_CACHE_HOME:-$HOME/.cache}/exon/toolchain
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

fetch() { # fetch URL FILE SHA256
    curl -fL --retry 5 --retry-delay 3 --progress-bar -o "$2" "$1" || stop "could not download $1"
    echo "$3  $2" | sha256sum -c --quiet - || stop "$1 is not the file that was expected. Nothing was installed from it."
}

say "1 of 4  Packages from your system"
. /etc/os-release
missing="" refresh=""
case " $ID ${ID_LIKE:-} " in
    *" fedora "*)
        for p in clang lld wayland-devel libxcb-devel libxkbcommon-devel freetype-devel harfbuzz-devel fontconfig-devel \
                 vulkan-loader mesa-vulkan-drivers git curl unzip tar gzip bind-utils nmap tcpdump whois file libnotify xdg-utils; do
            rpm -q --whatprovides "$p" >/dev/null 2>&1 || missing="$missing $p"
        done
        install="dnf install -y"
        ;;
    *" ubuntu "*|*" debian "*)
        # The newest compiler that can be installed; the usual `clang` is too old on Ubuntu 24.04.
        find_clang() {
            for v in 22 21 20 19; do
                if have "clang-$v" || LC_ALL=C apt-cache policy "clang-$v" | grep -q 'Candidate: [0-9]'; then echo $v; return; fi
            done
        }
        clang=$(find_clang)
        if [ -z "$clang" ]; then
            as_root apt-get update -q
            clang=$(find_clang)
        fi
        [ -n "$clang" ] || stop "this system offers no Clang 19 or newer. Ubuntu 24.04 is the oldest that does."
        for p in "clang-$clang" "lld-$clang" libwayland-dev libxcb1-dev libxcb-randr0-dev libxkbcommon-dev libfreetype-dev \
                 libharfbuzz-dev libfontconfig-dev libvulkan1 mesa-vulkan-drivers git curl unzip tar gzip ca-certificates \
                 bind9-dnsutils nmap tcpdump whois file libnotify-bin xdg-utils; do
            dpkg-query -W -f '${Status}' "$p" 2>/dev/null | grep -q "ok installed" || missing="$missing $p"
        done
        # An old list names versions that can't be downloaded any more.
        refresh="apt-get update -q"
        install="apt-get install -y --no-install-recommends -o Acquire::Retries=5"
        BLOOD_CC=clang-$clang
        export BLOOD_CC
        ;;
    *) stop "I know the packages of Fedora and Ubuntu, not of ${PRETTY_NAME:-this system}. The README lists what EXON needs." ;;
esac
if [ -n "$missing" ]; then
    echo "Needed:$missing"
    agree "Install them with sudo?" || stop "nothing was changed."
    # shellcheck disable=SC2086  # lists of words on purpose
    { [ -z "$refresh" ] || as_root $refresh; as_root $install $missing; }
else
    echo "All there."
fi

say "2 of 4  Graphics library (wgpu-native $wgpu_version)"
lib=/usr/local/lib/libwgpu_native
if [ -e /usr/local/include/webgpu/wgpu.h ] && { [ -e $lib.a ] || [ -e $lib.so ]; }; then
    echo "Already there."
else
    # Blood only builds against headers in system folders, so this can't go into your home folder.
    fetch "https://github.com/gfx-rs/wgpu-native/releases/download/$wgpu_version/wgpu-linux-x86_64-release.zip" "$work/wgpu.zip" $wgpu_sum
    unzip -q "$work/wgpu.zip" -d "$work/wgpu"
    agree "Copy it into /usr/local with sudo?" || stop "EXON can't be built without it."
    as_root install -D -m 644 -t /usr/local/include/webgpu "$work/wgpu/include/webgpu/webgpu.h" "$work/wgpu/include/webgpu/wgpu.h"
    # The static one, so that EXON holds it and runs on computers that don't have it.
    as_root install -D -m 644 -t /usr/local/lib "$work/wgpu/lib/libwgpu_native.a"
fi

say "3 of 4  Blood $blood_version, the language EXON is written in"
if have blood; then
    echo "Using your own: $(command -v blood)"
else
    if [ ! -x "$kept/blood" ]; then
        fetch "https://github.com/anomalyco/blood/releases/download/v$blood_version/blood-$blood_version-linux-x86_64.tar.gz" "$work/blood.tar.gz" $blood_sum
        mkdir "$work/blood"
        tar -xzf "$work/blood.tar.gz" -C "$work/blood"
        mkdir -p "$(dirname "$kept")"
        # Moved into place whole, so a setup that was cut short leaves nothing half done.
        mv "$work/blood" "$kept"
    fi
    PATH=$kept:$PATH
    export PATH
    echo "Kept in $kept"
fi

say "4 of 4  Building EXON. This takes a few minutes."
tools/install.sh
