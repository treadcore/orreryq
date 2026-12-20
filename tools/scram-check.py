#!/usr/bin/env python3
"""scram-check: at 90 F every machine is powered off, in every mode (tools/hearth.py, `scram`).

    python3 tools/scram-check.py          ends PASSED, or says which claim failed

The pass is the real one, on a scratch queue with made-up machines. ssh is a stand-in that writes down what
it was told, so no machine is spoken to; the queue's own command is the real one, on the scratch queue.
"""
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hearth as H  # noqa: E402

FAILED, SSH = [], []
os.environ["HEARTH_NO_WAIT"] = "1"   # the look after a SCRAM is called here by hand
DEAF = set()


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


H.run_ssh = lambda target, script, timeout=60: (SSH.append((target, script)), (255, "no route") if target in DEAF else (0, ""))[1]
H.fetch_outside = lambda q, st, t: (None, "not asked here")
Q = None


def there(*a):
    return os.path.exists(os.path.join(Q, *a))


def new(mode):
    global Q
    if Q:
        shutil.rmtree(Q)
    Q = tempfile.mkdtemp(prefix="scram-check-")
    for d in ("hearth", "running", "queue", "telemetry/warm", "plan"):
        os.makedirs(os.path.join(Q, d))
    rule = "doas -n /sbin/poweroff"
    json.dump({"hosts": [{"name": "mac", "target": "-"}, {"name": "warm", "target": "u@warm", "poweroff": rule},
                         {"name": "card", "target": "u@card", "poweroff": rule, "paused": True},
                         {"name": "card-cuda", "target": "u@card", "lane_of": "card"}],
               "bench": [{"name": "spare", "target": "u@spare", "poweroff": rule}]}, open(os.path.join(Q, "config.json"), "w"))
    json.dump({"warm": {"keep": True}}, open(H.hp(Q, "machines.json"), "w"))
    json.dump({"id": "j1"}, open(os.path.join(Q, "running", "1-j1.json"), "w"))
    json.dump({"mode": mode, "target_c": 27.7, "set": {"law": "hold", "ceiling": 27.2}}, open(H.hp(Q, "state.json"), "w"))
    SSH.clear()


def room(*cs, age=0):
    t = time.time() - age
    with open(os.path.join(Q, "telemetry", "warm", "a.log"), "w") as f:
        for i in range(5):
            f.write("t=%d %s\n" % (t - 20 + 5 * i, " ".join("room.r%d.c=%s" % (n, c) for n, c in enumerate(cs))))


def flags():
    d = os.path.join(Q, "flags")
    return [f for f in os.listdir(d) if f.endswith("-scram.json")] if os.path.isdir(d) else []


claim(H.SCRAM_C <= (90 - 32) * 5 / 9 < H.SCRAM_C + 0.1, "the limit is 90 F, to the probes' tenth of a degree C")
for mode in H.MODES:
    new(mode)
    room(32.1, 32.1)
    H.scram(Q, H.state(Q), time.time(), H.controlled(H.probes(Q, H.state(Q), time.time()))[0], {}, [], False)
    claim(not SSH and not there("SHUTDOWN"), "%s: at 89.8 F nothing is shut down" % mode, SSH)
    room(32.2, 32.2)
    H.step(Q, dry=True)
    claim(not SSH and not there("SHUTDOWN"), "%s: a look (status) at 90 F changes nothing" % mode, SSH)
    plan = H.step(Q)
    claim(sorted(s[0] for s in SSH) == ["u@card", "u@spare", "u@warm"] and all("poweroff" in s[1] for s in SSH),
          "%s: at 90 F every machine with a rule is powered off, once each: paused, kept, on the bench, carrying the probes" % mode, SSH)
    claim(there("SHUTDOWN") and there("STOP_ADDING") and there("send-back", "j1"), "%s: the queue shuts down and the job in hand goes back on it" % mode)
    claim(json.load(open(H.hp(Q, "state.json")))["mode"] == ("off" if mode == "off" else "advise"), "%s: it is left where nothing is woken" % mode)
    claim("SCRAM" in plan["stopped"] and len(flags()) == 1 and plan["did"]["ok"], "%s: the plan says so and one flag is raised" % mode, plan)

DEAF.add("u@card")
plan = H.step(Q)
claim(len(SSH) == 6 and len(flags()) == 1, "still 90 F at the next pass: the orders are sent again, and no second flag", (len(SSH), flags()))
claim("DID NOT TAKE IT" in plan["did"]["what"] and "card" in plan["did"]["what"] and not plan["did"]["ok"], "a machine that does not take it is named", plan["did"])

new("act")
room(40.0, 40.0, age=3600)
H.step(Q)
claim(not SSH, "a reading an hour old is not a temperature: no SCRAM on it", SSH)
room(85.0, 85.0)
H.step(Q)
claim(not SSH, "85.0, a counter with no reading, is no SCRAM", SSH)
# ---- the look after
def keys():
    d = os.path.join(Q, "flags")
    return sorted(json.load(open(os.path.join(d, f)))["key"].split(":")[0] for f in os.listdir(d)) if os.path.isdir(d) else []


new("act")
DEAF.clear()
H.scram_look(Q, 0)
claim(not SSH, "the look after ends at once when the queue is not shut down: a person has resumed it", SSH)
open(os.path.join(Q, "SHUTDOWN"), "w").close()
DEAF.update(("u@warm", "u@card", "u@spare"))
claim(H.scram_look(Q, 0) == 0 and not any("poweroff" in s[1] for s in SSH) and not keys(), "every machine gone: nothing is sent again", SSH)
DEAF.discard("u@card")
SSH.clear()
claim(H.scram_look(Q, 0) == 1 and [s[0] for s in SSH if "poweroff" in s[1]] == ["u@card"] * H.SCRAM_LOOKS and keys() == ["scram-on"],
      "a machine that still answers is sent it again, and is a flag when it never goes", (SSH, keys()))

# ---- told beforehand
import flags as F  # noqa: E402


def verdicts():
    d = os.path.join(Q, "flags")
    fl = type("Fleet", (), {"q": Q})()
    return [F.judge(json.load(open(os.path.join(d, f))), fl, 0)[0] for f in sorted(os.listdir(d))]


new("advise")
room(30.6, 30.6)
H.step(Q)
H.step(Q)
claim(keys() == ["scram-near"] and not SSH, "at 87 F a person is told, once, and nothing is shut down", keys())
claim(verdicts() == [False], "the warning stands while the room is there")
room(29.5, 29.5)
H.step(Q)
claim(verdicts() == [True], "and is closed when the room has cooled")
new("advise")
room(27.0, 27.0, age=3600)
H.step(Q)
claim(not keys(), "probes just gone stale: not told yet")
st = json.load(open(H.hp(Q, "state.json")))
st["blind_from"] -= 1000
json.dump(st, open(H.hp(Q, "state.json"), "w"))
H.step(Q)
claim(keys() == ["scram-blind"] and verdicts() == [False], "a quarter of an hour without a room probe: a person is told the SCRAM is blind", keys())
room(27.0, 27.0)
H.step(Q)
claim(verdicts() == [True], "and it is closed when a probe is fresh again")

# ---- what a person may set
def refused(*a):
    try:
        H.main(["hearth.py", Q] + list(a))
    except SystemExit as e:
        return str(e.code)


claim("SCRAM" in (refused("target", "31") or "") and not refused("target", "29"), "a target that would stand against the SCRAM is refused")
H.main(["hearth.py", Q, "machine", "warm", "mac", "02:00:00:00:00:01"])
H.run_ssh = lambda target, script, timeout=60: (0, "dev eth0\nmac 02:00:00:00:00:99\nbrd 10.0.0.255")
H.learn_macs(Q)
mine = json.load(open(H.hp(Q, "machines.json")))
claim(mine["warm"]["mac"].endswith(":01") and mine["card"]["mac"].endswith(":99"), "learn-macs leaves an address a person set, and learns the rest", mine)

claim("ceiling" not in H.state(Q)["set"], "a ceiling set by hand before is let go of: it follows the target")
shutil.rmtree(Q)
print("\n%s" % ("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED)))
sys.exit(1 if FAILED else 0)
