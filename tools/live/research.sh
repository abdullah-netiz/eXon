#!/bin/bash
# research.sh COMMAND...: runs a command as "root" of a private network that has no way out. It holds
# this machine as 10.77.0.1 and a second one, 10.77.0.2, that lives in its own network.
exec unshare -Urnmp --mount-proc --fork --kill-child bash -c '
ip link set lo up
unshare -n sleep 300 & far=$!
until [ "$(readlink /proc/$far/ns/net)" != "$(readlink /proc/$$/ns/net)" ]; do sleep .02; done
ip link add eth0 type veth peer name far netns $far
ip addr add 10.77.0.1/24 dev eth0; ip link set eth0 up
inside() { nsenter -t $far -n "$@"; }
inside ip link set lo up; inside ip addr add 10.77.0.2/24 dev far; inside ip link set far up
export FAR=$far
"$@"' research "$@"
