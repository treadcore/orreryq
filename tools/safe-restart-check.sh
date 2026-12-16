#!/bin/sh
# The restart that loses nothing (Paul, 15 December: "restart after job done. is there a way to ensure
# that even if it does not come back up, the files are synced?"), against a real keeper and real jobs on
# this machine: a reboot is a line appended to a boot id file, a card is a file that says GPU, and $HOME
# is a folder of the check's own. Each line is a claim; the first false one ends it.
#
#     sh tools/safe-restart-check.sh [KEEPER.py]
set -eu
T=$(cd "$(dirname "$0")" && pwd)
K=${1:-$T/fleet-queue.py}
D=$(mktemp -d); Q=$D/grove; HOME=$D/home; export HOME
mkdir -p "$Q" "$HOME/isle" "$HOME/other"
q() { python3 "$K" "$Q" "$@"; }
trap 'q stop-now >/dev/null 2>&1 || true; sleep 1; rm -rf "$D"' EXIT
fail() { echo "FAILED: $*"; tail -12 "$Q/events.jsonl"; exit 1; }
ok() { echo "ok  $*"; }
said() { grep "\"event\": \"$1\"" "$Q/events.jsonl" 2>/dev/null | grep -c "\"host\": \"$2\"" || true; }
where() { for d in queue done stopped failed; do ls "$Q/$d" | grep -q -- "-$1.json" && { echo "$d"; return; }; done; ls "$Q"/running/* 2>/dev/null | grep -q -- "-$1.json" && echo running || echo nowhere; }
until_() { want=$1; shift; i=0; until [ "$("$@")" = "$want" ]; do i=$((i + 1)); [ $i -lt 100 ] || fail "$* said $("$@"), not $want"; sleep 0.3; done; }
job() { printf '{"id": "%s", "kind": "k1", "title": "%s", "needs": "host:%s", "cmd": "%s"}\n' "$1" "$1" "$2" "$3" > "$Q/$1.in"; q add "$Q/$1.in" >/dev/null; }
host() { python3 - "$Q/config.json" "$@" <<'PY'
import json, os, sys
p, name, key, val = sys.argv[1:5]
c = json.load(open(p))
for h in c["hosts"]:
    if h["name"] == name:
        h[key] = val
json.dump(c, open(p + ".n", "w")); os.replace(p + ".n", p)
PY
}
state() { python3 -c "
import json, sys
h = {h['name']: h for h in json.load(open('$Q/config.json'))['hosts']}['$1']
print(('restarting ' + h['restarting']['stage']) if h.get('restarting') else 'paused' if h.get('paused') else 'working')"; }
flagged() { cat "$Q"/flags/* 2>/dev/null | grep -c "$1" || true; }
for m in a b c; do printf one > "$Q/boot-$m"; done
echo "generation 100" > "$HOME/isle/island.state"
cat > "$Q/config.json" <<J
{"hosts": [{"name": "a", "target": "-", "caps": ["cpu"], "reboot": "printf x >> $Q/boot-a", "boot_id_cmd": "cat $Q/boot-a", "keep": ["isle/*.state"], "card_cmd": "cat $Q/card"},
           {"name": "a-cuda", "target": "-", "caps": ["cuda"], "lane_of": "a"},
           {"name": "b", "target": "-", "caps": ["cpu"], "reboot": "printf x >> $Q/boot-b", "boot_id_cmd": "cat $Q/boot-b"},
           {"name": "c", "target": "-", "caps": ["cpu"], "reboot": "printf x >> $Q/boot-c", "boot_id_cmd": "cat $Q/boot-c"}],
 "poll_s": 1, "keep_awake": false, "sync_s": 0, "low_water": 0, "restart_poll_s": 1, "restart_wait_s": 600}
J
q resume >/dev/null

# 1. The job ends, its last progress comes home, then the reboot; the card's lane waits for the card.
job seg a-cuda "sleep 3; echo generation 200 > $HOME/isle/island.state"
until_ running where seg
q machine a restart >/dev/null
[ "$(cat "$Q/boot-a")" = one ] && ok "no reboot is sent while the card's job runs"
until_ 1 said "machine rebooting" a
[ "$(where seg)" = done ] && grep -q "generation 200" "$Q/keep/a/isle/island.state" && ok "the job ended first, and its last progress is here before the reboot"
job cpu1 a true; job seg2 a-cuda true
until_ "restarting card" state a
until_ done where cpu1
sleep 2
[ "$(where seg2)" = queue ] && ok "back, its CPU lane works, and its card's lane waits while the card does not answer"
q status --json | grep -q "back, waiting for its card" && ok "the status says what it waits for"
echo "GPU 0" > "$Q/card"
until_ done where seg2
until_ working state a
ok "the card answers, and its lane takes work"

# 2. A file the restart damages is put back, and the damaged one kept.
host a reboot "echo zeros > $HOME/isle/island.state; printf x >> $Q/boot-a"
q machine a restart >/dev/null
until_ 2 said "machine back from restart" a
until_ working state a
grep -q "generation 200" "$HOME/isle/island.state" && grep -q zeros "$HOME"/isle/island.state.bad-* && ok "a file damaged over the restart is put back from its copy, the damaged one kept beside it"
[ "$(flagged 'put back from the copy')" -ge 1 ] && ok "and a flag says so"

# 3. No copy, no reboot: the machine works on.
echo "generation 300" > "$HOME/isle/island.state"
chmod a-w "$Q/keep/a/isle"
q machine a restart >/dev/null
until_ 1 said "machine not restarted" a
chmod u+w "$Q/keep/a/isle"
[ "$(cat "$Q/boot-a")" = onexx ] && [ "$(state a)" = working ] && ok "where the copy cannot be made there is no reboot, and the machine works on"
[ "$(flagged 'was NOT restarted')" -ge 1 ] && ok "and a flag says why"

# 4. All of them: one away at a time, and a lane that rested before rests after.
q machine b pause >/dev/null
q restart-all >/dev/null
until_ 1 said "machine back from restart" c
for m in a b c; do until_ "$([ $m = b ] && echo paused || echo working)" state $m; done
python3 - "$Q/events.jsonl" <<'PY' && ok "restart-all: each rebooted once, never two away at once"
import json, sys
away, most, n = set(), 0, 0
for l in open(sys.argv[1]):
    e = json.loads(l)
    if e["event"] == "machine rebooting":
        away.add(e["host"]); n += 1
    elif e["event"] == "machine back from restart":
        away.discard(e["host"])
    most = max(most, len(away))
assert most == 1 and n == 5, (most, n)
PY
ok "the machine that was paused is paused still"

# 5. One that does not come back stops the rest, and its files are here.
host a reboot "true"
python3 - "$Q/config.json" <<'PY'
import json, os, sys
c = json.load(open(sys.argv[1])); c["restart_wait_s"] = 4
json.dump(c, open(sys.argv[1] + ".n", "w")); os.replace(sys.argv[1] + ".n", sys.argv[1])
PY
job hold1 c "sleep 12"
until_ running where hold1
B=$(cat "$Q/boot-c")
q machine b remove >/dev/null
q restart-all >/dev/null
until_ 1 said "restart called off" c
[ "$(state c)" = working ] && [ "$(cat "$Q/boot-c")" = "$B" ] && ok "a machine that does not come back calls off those not sent yet, and they work on"
[ "$(flagged 'did not come back')" -ge 1 ] && grep -q "generation 300" "$Q/keep/a/isle/island.state" && ok "it is flagged, and what it alone held is here"
echo "PASSED"
