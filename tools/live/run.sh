#!/bin/bash
# Drives the real program with real key presses and mouse clicks on private desktops, in
# about three minutes. Needs mutter, Xwayland, ImageMagick, OpenSSH's server, and Python with PyGObject.
#
#   tools/live/run.sh [PROGRAM]     PROGRAM is build/exon-window unless given
#
# Pictures and logs stay in the folder it prints.
cd "$(dirname "$0")" || exit 2
program=$(realpath "${1:-../../build/exon-window}") || exit 2
out=$(mktemp -d "${TMPDIR:-/tmp}/exon-live.XXXXXX")
check() { mkdir "$out/$1"; timeout 90 ./desk.sh "$1" /usr/bin/python3 "$1.py" "$program" "$out/$1" > "$out/$1.txt" 2>&1; }
# Two at a time: each brings a desktop, an X server and a full shell startup.
check splits & check popouts & wait
check resume & check palette & wait
check servers
# Alone, because it also measures. The screen is small enough for one window to cover another.
SCREEN=1400x900 check wayland
failed=0
for t in splits popouts resume palette servers wayland; do
    echo "$t: $(grep -c ^PASS "$out/$t.txt") passed, $(grep -c ^FAIL "$out/$t.txt") failed"
    grep -E '^(FAIL|Traceback|     )' "$out/$t.txt"
    # Every script prints its log last, so a missing one means it stopped halfway.
    if grep -q -E '^(FAIL|Traceback)' "$out/$t.txt" || ! grep -q 'log: ' "$out/$t.txt"; then failed=1; fi
done
echo "details: $out"
exit $failed
