#!/bin/bash
# desk.sh NAME COMMAND...: runs a command inside a private, invisible Wayland desktop on its own
# message bus. SCREEN sets its size. Nothing appears on your screen and no key press reaches your programs.
export DESK="exon-$1" GVFS_DISABLE_FUSE=1 GIO_USE_VFS=local GSETTINGS_BACKEND=memory
shift
exec dbus-run-session -- bash -c '
mutter --headless --no-x11 --wayland-display "$DESK" --virtual-monitor "${SCREEN:-2400x900}" >/dev/null 2>&1 & desk=$!
for i in $(seq 50); do [ -S "$XDG_RUNTIME_DIR/$DESK" ] && break; sleep .1; done
export WAYLAND_DISPLAY=$DESK; unset DISPLAY
"$@"; code=$?
kill $desk; wait $desk 2>/dev/null; exit $code' desk "$@"
