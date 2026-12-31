#!/bin/bash
# Tries the download the way a person would, in clean systems that have never seen EXON:
#
#   tools/try-download.sh IMAGE...        for example fedora:44 ubuntu:24.04
#
# In each it unpacks build/download/exon-linux-x86_64.tar.gz, does what the installer says is missing,
# and opens EXON on an invisible screen without a graphics card. Needs podman or docker.
set -u
if [ "${1:-}" != --inside ]; then
    cd "$(dirname "$0")/.." || exit 2
    runner=$(command -v podman || command -v docker) || { echo "try-download.sh needs podman or docker" >&2; exit 2; }
    failed=0
    for image in "$@"; do
        echo "== $image"
        "$runner" run --rm --init --security-opt label=disable -v "$PWD/build/download:/download:ro" -v "$PWD/tools/try-download.sh:/try.sh:ro" \
            "docker.io/library/$image" bash /try.sh --inside || failed=1
    done
    exit $failed
fi

failed=0
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; failed=1; fi; }
quietly() { "$@" > /tmp/quiet 2>&1 || { tail -20 /tmp/quiet; echo "FAIL could not run: $*"; exit 1; }; }
person() { su - tester -c "$1"; }
if command -v dnf >/dev/null; then
    quietly dnf install -y sudo util-linux tar gzip procps-ng
    screen=(dnf install -y xorg-x11-server-Xvfb dejavu-sans-mono-fonts)
else
    export DEBIAN_FRONTEND=noninteractive
    quietly apt-get update
    quietly apt-get install -y --no-install-recommends sudo procps
    rm -r /var/lib/apt/lists # as on a system that was just installed
    screen=(apt-get install -y --no-install-recommends xvfb fonts-dejavu-core) # after the installer's own update
fi
useradd -m -s /bin/bash tester
echo 'tester ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/tester

person 'tar -xzf /download/exon-linux-x86_64.tar.gz && exon-linux-x86_64/install.sh' > /tmp/first 2>&1
ok $? "it installs without root"
grep -q "can't open yet" /tmp/first; ok $? "the installer names the libraries this empty system lacks"
person 'exon-linux-x86_64/install.sh' | sed -n '/^ *sudo /s/ install / install -y /p' > /tmp/commands
[[ $(wc -l < /tmp/commands) = 2 ]]; ok $? "it says how to install them, and the tools it uses"
while read -r line; do quietly person "DEBIAN_FRONTEND=noninteractive $line" < /dev/null; done < /tmp/commands
person 'exon-linux-x86_64/install.sh' > /tmp/second 2>&1
ok $? "it installs over itself"
! grep -E "can't open yet|also use" /tmp/second; ok $? "after those two commands nothing is missing"

person 'exon --version'; ok $? "the command is found after logging in again"
person 'echo exon > word && exon hash word' > /tmp/hash 2>&1; ok $? "a research command works"
person 'exon key add hello "echo hi" >/dev/null && ~/.local/share/exon/bin/hello' 2>&1 | grep -q '^hi$'; ok $? "a keyword works"

quietly "${screen[@]}"
cat > /tmp/open.sh <<'E2'
mkdir -p ~/screen ~/run; chmod 700 ~/run; export XDG_RUNTIME_DIR=$HOME/run DISPLAY=:7; unset WAYLAND_DISPLAY
Xvfb :7 -screen 0 1400x900x24 -fbdir ~/screen >/dev/null 2>&1 & screen=$!
for _ in $(seq 100); do [ -e /tmp/.X11-unix/X7 ] && break; sleep .1; done
echo 'touch ~/shell-started' >> ~/.bashrc
exon-window --boot off > ~/log 2>&1 & exon=$!
for _ in $(seq 200); do [ -e ~/shell-started ] && break; sleep .1; done
sleep 5
kill -0 $exon; echo "open $?"
ls ~/shell-started >/dev/null 2>&1; echo "shell $?"
# How many different colors are on the screen: one when nothing was drawn.
echo "colors $(tail -c $((1400 * 900 * 4)) ~/screen/Xvfb_screen0 | od -An -v -tx4 -w4 | sort -u | wc -l)"
kill $exon; wait $exon 2>/dev/null; kill $screen; cat ~/log
E2
chmod 644 /tmp/open.sh
person 'bash /tmp/open.sh' > /tmp/opened 2>&1
grep -q '^open 0' /tmp/opened; ok $? "EXON opens and stays open"
grep -q '^shell 0' /tmp/opened; ok $? "a shell runs in it"
colors=$(sed -n 's/^colors //p' /tmp/opened)
[ "${colors:-0}" -gt 50 ]; ok $? "it draws its picture ($colors colors)"
[ $failed = 0 ] || cat /tmp/first /tmp/second /tmp/opened

person 'exon-linux-x86_64/install.sh --remove' >/dev/null 2>&1
! person 'ls ~/.local/bin/exon ~/.local/bin/exon-window ~/.local/share/applications/exon.desktop' >/dev/null 2>&1; ok $? "it can be removed"
exit $failed
