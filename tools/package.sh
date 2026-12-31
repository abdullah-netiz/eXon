#!/bin/sh
# Packs what is in build/ for people who don't want to build EXON themselves. Writes into build/download:
#
#   exon-linux-x86_64.tar.gz    the programs, the installer and every licence that goes with them
#   SHA256SUMS                  its checksum
#   notes.md                    what CHANGELOG.md says about this version
#
# Programs run on systems as old as the one they were built on, so build on Ubuntu 24.04, as
# .github/workflows/build.yml does. This refuses programs that would not run elsewhere.
set -eu
cd "$(dirname "$0")/.."
stop() { echo "package.sh: $1" >&2; exit 1; }
oldest_glibc=2.39 # Ubuntu 24.04 and Fedora 40

version=$(build/exon --version)
version=${version#exon }
for m in apps/cli/package.blood apps/window/package.blood; do
    grep -q "^    version: \"$version\"$" $m || stop "$m has another version than \`exon --version\`, which says $version"
done
notes=$(awk -v v="## $version" '$0 == v { on = 1; next } /^## / { on = 0 } on' CHANGELOG.md)
[ -n "$notes" ] || stop "CHANGELOG.md says nothing about $version"

for p in build/exon build/exon-window; do
    glibc=$(objdump -T $p | grep -o 'GLIBC_[0-9.]*' | sed 's/GLIBC_//' | sort -Vu | tail -1)
    [ "$(printf '%s\n' "$glibc" $oldest_glibc | sort -V | tail -1)" = $oldest_glibc ] || stop "$p needs glibc $glibc, and people have $oldest_glibc. Build it on Ubuntu 24.04."
done
if objdump -p build/exon-window | grep -q 'NEEDED.*wgpu'; then
    stop "exon-window needs libwgpu_native.so, which people don't have. Build it where /usr/local/lib holds only libwgpu_native.a."
fi

name=exon-linux-x86_64
mkdir -p build/download
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/$name/packaging" "$work/$name/licenses"
cp build/exon build/exon-window tools/install.sh "$work/$name"
cp packaging/exon.svg packaging/exon.desktop.in packaging/exon.service.in "$work/$name/packaging"
cp LICENSE THIRD-PARTY-NOTICES.md "$work/$name"
cp packaging/licenses/wgpu-native.txt "$work/$name/licenses"
# The programs hold parts of Blood's own library, so its notices go along.
blood=$(dirname "$(readlink -f "$(command -v blood)")")
for f in LICENSE THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt; do cp "$blood/$f" "$work/$name/licenses/blood-$f"; done
chmod -R u=rwX,go=rX "$work/$name"

# The same input gives the same file: sorted, owned by nobody in particular, dated like the last commit.
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$(git log -1 --format=%ct)" -C "$work" -cf - $name | gzip -9n > build/download/$name.tar.gz
(cd build/download && sha256sum $name.tar.gz > SHA256SUMS)
printf '%s\n' "$notes" > build/download/notes.md
echo "EXON $version: build/download/$name.tar.gz, $(du -h build/download/$name.tar.gz | cut -f1)"
