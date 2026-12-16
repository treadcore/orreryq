#!/bin/sh
# The round on this Mac (fleet-round.sh), with stand-ins for ssh, the machines and the queue: each password
# asked for before any machine is waited on, and each failure said while the others go on.
#
#     sh tools/fleet-round-check.sh
set -eu
T=$(cd "$(dirname "$0")" && pwd)
D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
mkdir "$D/bin"; cp "$T/fleet-round.sh" "$D/"
ok() { echo "ok  $*"; }
cat > "$D/machines.py" <<'P'
import sys
a = sys.argv[2:]
if a[0] == "everything-names": print("good\nwrong\noff\nstep")
elif a[0] == "target": print("user@" + a[1])
elif a[0] == "everything":
    if a[1] == "off": sys.exit("   off does not answer")
    print("   runs  update"); print("run-it " + a[1])
P
cat > "$D/fleet-queue.py" <<'P'
import os, sys
open(os.environ["D"] + "/calls", "a").write("restart %s\n" % sys.argv[3])
P
cat > "$D/bin/ssh" <<'S'
#!/bin/sh
case "$*" in
    *" -t "*run-it*) echo "password $(echo "$*" | sed 's/.*run-it //')" >> "$D/calls"; case "$*" in *wrong*) exit 1 ;; esac ;;
    *@good*result*) echo "read good" >> "$D/calls"; echo "done: update; failed: none" ;;
    *@step*result*) echo "read step" >> "$D/calls"; echo "done: update; failed: sensors" ;;
esac
S
chmod +x "$D/bin/ssh"
export D PATH="$D/bin:$PATH" ORRERY_QUEUE="$D"
if sh "$D/fleet-round.sh" all > "$D/out" 2>&1; then echo "FAILED: it said all was well"; cat "$D/out"; exit 1; fi
ok "a round where something failed does not end as if all was well"
[ "$(tr '\n' ' ' < "$D/calls")" = "password good password wrong password step read good restart good read step restart step " ] || { echo FAILED; cat "$D/calls" "$D/out"; exit 1; }
ok "every password first, then each machine followed, and restarted by the queue"
grep -q "not started: wrong off" "$D/out" && ok "a wrong password and a machine that is off are named, and the rest went on"
grep -q "a step failed on: step" "$D/out" && ok "a machine whose step failed is named, with where its log is"
: > "$D/calls"; sh "$D/fleet-round.sh" --no-restart good > "$D/out" 2>&1 && ! grep -q restart "$D/calls" && grep -q "all done: good" "$D/out" && ok "--no-restart restarts nothing"
: > "$D/calls"; sh "$D/fleet-round.sh" --dry all > /dev/null 2>&1; [ ! -s "$D/calls" ] && ok "--dry asks for no password and runs nothing"
echo PASSED
