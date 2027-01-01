#!/bin/bash
# Drives the real program with real key presses and mouse clicks on private desktops, in
# about seven minutes. Needs mutter, Xwayland, ImageMagick, OpenSSH's server, Python with PyGObject and,
# for the scans, nmap.
#
#   tools/live/run.sh [PROGRAM [TEST...]]     PROGRAM is build/exon-window unless given
#
# All tests run unless some are named; those run one after the other. Pictures and logs stay in the
# folder it prints.
all=(splits popouts resume palette servers case sound assistant history workspaces notices links processor ask research-rest research-scans wayland)
here=$(realpath "$(dirname "$0")")
program=$(realpath -e "${1:-$here/../../build/exon-window}") || exit 2
exon=$(dirname "$program")/exon
shift
for t in "$@"; do
    case " ${all[*]} " in *" $t "*) ;; *) echo "run.sh: no test is called $t. There are: ${all[*]}" >&2; exit 2 ;; esac
done
cd "$here" || exit 2
# Seconds for one test. They take about a minute on a laptop; a busy machine without a graphics card needs longer.
limit=240
out=$(mktemp -d "${TMPDIR:-/tmp}/exon-live.XXXXXX")
check() { # check TEST
    local began=$SECONDS
    mkdir "$out/$1"
    case $1 in
        # The assistant on the command line, against a stand-in: nothing is sent anywhere.
        ask) timeout $limit python3 -B ask.py "$exon" "$out/$1" ;;
        # The research modules, in a private network with a made-up website and a second machine.
        research-*) timeout $limit ./research.sh python3 -B research.py "$exon" "$out/$1" "${1#research-}" ;;
        # The screen is small enough for one window to cover another.
        wayland) SCREEN=1400x900 timeout $limit ./desk.sh "$1" /usr/bin/python3 -B "$1.py" "$program" "$out/$1" ;;
        *) timeout $limit ./desk.sh "$1" /usr/bin/python3 -B "$1.py" "$program" "$out/$1" ;;
    esac > "$out/$1.txt" 2>&1
    echo $((SECONDS - began)) > "$out/$1/seconds"
}
if [ $# -gt 0 ]; then
    tests=("$@")
    for t in "${tests[@]}"; do check "$t"; done
else
    tests=("${all[@]}")
    # Two at a time: each brings a desktop, an X server and a full shell startup.
    check splits & check popouts & wait
    check resume & check palette & wait
    check servers & check case & wait
    check sound & check assistant & wait
    check history & check workspaces & wait
    check notices & check links & wait
    # Alone, because it also measures, and so does the last one.
    check processor
    check ask
    check research-rest & check research-scans & wait
    check wayland
fi
failed=0
for t in "${tests[@]}"; do
    echo "$t: $(grep -c ^PASS "$out/$t.txt") passed, $(grep -c ^FAIL "$out/$t.txt") failed, $(cat "$out/$t/seconds") s"
    grep -E '^(FAIL|Traceback|     )' "$out/$t.txt"
    if grep -q -E '^(FAIL|Traceback)' "$out/$t.txt"; then failed=1; fi
    # Every script prints its log last.
    if ! grep -q 'log: ' "$out/$t.txt"; then
        echo "FAIL $t stopped before its end, after: $(grep ^PASS "$out/$t.txt" | tail -1)"
        failed=1
    fi
done
echo "details: $out"
exit $failed
