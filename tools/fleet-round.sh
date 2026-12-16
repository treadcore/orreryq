#!/bin/sh
# fleet-round.sh [--dry] [--no-restart] [--with ID]... MACHINE...|all -- each machine updated, set up and
# restarted, for ONE password a machine, typed by you in this terminal, all of them in a row at the start.
#
#   sh tools/fleet-round.sh nasser              one machine
#   sh tools/fleet-round.sh all                 every machine in the queue but the Macs
#   sh tools/fleet-round.sh --dry all           what would run on each, and why the rest would not
#
#   1. each machine is probed, and the steps chosen: the system's update always, and each setup made for
#      its system and not there yet. Two are never chosen by themselves, and --with ID adds one:
#      alpine-cuda (the screen becomes text only) and listener (it changes how the machine is logged in to)
#   2. its password is asked for, by the machine; the steps run there with this terminal let go, so the
#      next machine's password is asked for at once (fleet-everything.sh)
#   3. as each is done it is probed again, and the queue restarts it after its job in hand: its files
#      saved here first, one machine away at a time. --no-restart leaves that out
#
# A wrong password, a machine that does not answer, a step that fails: each is said, and the others go on.
# ROOT IS NEVER RUN FROM ORRERY: this is ssh -t, and no password is seen or kept here.
set -u
T=$(cd "$(dirname "$0")" && pwd)
Q=${ORRERY_QUEUE:-$HOME/code/treadcore/build/queue/grove}
[ "$(id -u)" != 0 ] || { echo "run it as yourself, without sudo: the password it needs is each machine's" >&2; exit 2; }
DRY=0; RESTART=1; WITH=""
while [ $# -gt 0 ]; do
    case "$1" in
        --dry) DRY=1 ;;
        --no-restart) RESTART=0 ;;
        --with) [ $# -gt 1 ] || { echo "--with wants a setup's name" >&2; exit 2; }; WITH="$WITH --with $2"; shift ;;
        -*) echo "no option $1" >&2; exit 2 ;;
        *) break ;;
    esac
    shift
done
[ $# -gt 0 ] || { sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
M() { python3 -I "$T/machines.py" "$Q" "$@"; }
[ "$1" = all ] && set -- $(M everything-names)
SSH="ssh -o ConnectTimeout=8"
R=/var/lib/fleet-everything
went=""; not=""
for m in "$@"; do
    echo "== $m"
    M probe "$m" | grep -v "^$m .*;" || true
    if [ "$DRY" = 1 ]; then M everything "$m" --dry $WITH; continue; fi
    if ! plan=$(M everything "$m" $WITH); then not="$not $m"; continue; fi
    printf '%s\n' "$plan" | sed '$d'
    cmd=$(printf '%s\n' "$plan" | tail -n 1)
    echo "   $m asks for its password:"
    if $SSH -t "$(M target "$m")" "$cmd"; then went="$went $m"; else echo "   not started on $m: its lines above say why"; not="$not $m"; fi
done
[ "$DRY" = 1 ] && exit 0
[ -z "$went" ] || { echo; echo "No more passwords. Each machine is followed here until it is done:$went"; }
left=$went; failed=""; n=0
while [ -n "$left" ] && [ $n -lt 720 ]; do
    still=""
    for m in $left; do
        said=$($SSH -n -o BatchMode=yes "$(M target "$m")" "cat $R/result" 2>/dev/null)
        if [ -z "$said" ]; then still="$still $m"; continue; fi
        echo "$m  $said"
        case "$said" in *"failed: none"*) ;; *) failed="$failed $m"; echo "   its log: ssh $(M target "$m") cat $R/log" ;; esac
        M probe "$m" >/dev/null 2>&1 || true
        [ "$RESTART" = 0 ] || python3 -I "$T/fleet-queue.py" "$Q" machine "$m" restart || echo "   $m is not restarted: the line above says why"
    done
    left=$still; n=$((n + 1))
    [ -z "$left" ] || sleep 10
done
echo
[ -z "$left" ] || echo "not done after two hours:$left (each one's log: $R/log there)"
[ -z "$not" ] || echo "not started:$not"
[ -z "$failed" ] || echo "a step failed on:$failed"
[ -n "$left$not$failed" ] || echo "all done:$went"
[ -z "$left$not$failed" ]
