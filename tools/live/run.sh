#!/bin/bash
# Drives the real program with real key presses and mouse clicks on private desktops, in
# about seven minutes. Needs mutter, Xwayland, ImageMagick, OpenSSH's server, Python with PyGObject and,
# for the scans, nmap.
#
#   tools/live/run.sh [PROGRAM]     PROGRAM is build/exon-window unless given
#
# Pictures and logs stay in the folder it prints.
here=$(realpath "$(dirname "$0")")
program=$(realpath -e "${1:-$here/../../build/exon-window}") || exit 2
cd "$here" || exit 2
out=$(mktemp -d "${TMPDIR:-/tmp}/exon-live.XXXXXX")
check() { mkdir "$out/$1"; timeout 90 ./desk.sh "$1" /usr/bin/python3 -B "$1.py" "$program" "$out/$1" > "$out/$1.txt" 2>&1; }
# Two at a time: each brings a desktop, an X server and a full shell startup.
check splits & check popouts & wait
check resume & check palette & wait
check servers & check case & wait
check sound & check assistant & wait
check history & check workspaces & wait
check notices & check links & wait
# The assistant on the command line, against a stand-in: nothing is sent anywhere.
mkdir "$out/ask"; timeout 90 python3 -B ask.py "$(dirname "$program")/exon" "$out/ask" > "$out/ask.txt" 2>&1
# The research modules, in a private network with a made-up website and a second machine.
modules() { timeout 90 ./research.sh python3 -B research.py "$(dirname "$program")/exon" "$out/research-$1" "$1" > "$out/research-$1.txt" 2>&1; }
mkdir "$out/research-rest" "$out/research-scans"; modules rest & modules scans & wait
# Alone, because it also measures. The screen is small enough for one window to cover another.
SCREEN=1400x900 check wayland
failed=0
for t in splits popouts resume palette servers case sound assistant history workspaces notices links ask research-rest research-scans wayland; do
    echo "$t: $(grep -c ^PASS "$out/$t.txt") passed, $(grep -c ^FAIL "$out/$t.txt") failed"
    grep -E '^(FAIL|Traceback|     )' "$out/$t.txt"
    # Every script prints its log last, so a missing one means it stopped halfway.
    if grep -q -E '^(FAIL|Traceback)' "$out/$t.txt" || ! grep -q 'log: ' "$out/$t.txt"; then failed=1; fi
done
echo "details: $out"
exit $failed
