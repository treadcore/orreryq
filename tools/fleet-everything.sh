#!/bin/sh
# fleet-everything.sh: every setup a machine wants, and its update, under ONE password (Paul, 15 December:
# "Is there a way to run all scripts available to that fleet member, entering the password only once? In
# fact, during all scripts, it would update and upgrade the system, both Alpine and Ubuntu. And reboot. All
# with one password, running only the ones that will be successful and apply.").
#
# Run ON THE MACHINE, as root, with the steps as ID=COMMAND. Which steps, orrery decides from what the
# machine's probe read (tools/machines.py, everything): those made for its system and not there yet.
#
#   cd ~/orrery-recipes && doas sh fleet-everything.sh 'update=sh fleet-update.sh' 'sensors=sh fleet-sensors.sh'
#
# --detach: the scripts are copied to a folder of root's own and the steps run from there with the
# terminal let go, so the next machine's password can be typed at once (tools/fleet-round.sh).
#
# A step that fails is said and the next one runs: each stands alone. What was done is in
# /var/lib/fleet-everything: `log`, and `result`, one line, written when all is over.
# NOTHING HERE RESTARTS THE MACHINE: a job may be in hand. The queue's Restart does that after it, its
# files saved first. And on Ubuntu, while a program is on the card, the update holds NVIDIA's driver back
# (fleet-update.sh --auto): a driver replaced under it fails every CUDA program until the boot.
set -u
[ "$(id -u)" = 0 ] || { echo "run as root (doas or sudo)" >&2; exit 1; }
D=${EVERYTHING_DIR:-/var/lib/fleet-everything}
HERE=$(cd "$(dirname "$0")" && pwd)
umask 022
if [ "${1:-}" = --detach ]; then
    shift
    [ -f "$D/running" ] && kill -0 "$(cat "$D/running")" 2>/dev/null && { echo "a run is going already: $D/log" >&2; exit 1; }
    rm -rf "$D/scripts" "$D/result"
    mkdir -p "$D/scripts"
    cp "$HERE"/*.sh "$D/scripts/"
    cp "$HERE"/*.pub "$D/scripts/" 2>/dev/null || true   # the listener's certificate, where it was sent
    cd "$D/scripts" || exit 1
    nohup setsid sh fleet-everything.sh "$@" > "$D/log" 2>&1 < /dev/null &
    echo $! > "$D/running"
    echo "started: $# step(s); this terminal is free"
    sleep 1   # a pty closed at once takes a child not yet in its own session with it
    exit 0
fi
[ $# -gt 0 ] || { echo "no steps given" >&2; exit 2; }
mkdir -p "$D"
echo $$ > "$D/running"
rm -f "$D/result"
cd "$HERE" || exit 1
good=""; bad=""
for step in "$@"; do
    id=${step%%=*}; cmd=${step#*=}
    if [ "$id" = update ] && command -v apt-get >/dev/null && nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null | grep -q '[0-9]'; then
        cmd="$cmd --auto"
        echo "a program is on the card: NVIDIA's driver is held back in this update"
    fi
    echo
    echo "== $id: $cmd"
    if sh -c "$cmd"; then good="$good $id"; else bad="$bad $id"; echo "== $id FAILED (its lines above say why); the next one runs"; fi
done
echo
echo "== done:${good:- none}; failed:${bad:- none}"
echo "done:${good:- none}; failed:${bad:- none}" > "$D/result.tmp" && mv "$D/result.tmp" "$D/result"
rm -f "$D/running"
[ -z "$bad" ]
