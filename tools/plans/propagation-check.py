#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""propagation-check: a machine that does not answer stops nothing, and one fault is one flag.

    python3 -I tools/plans/propagation-check.py [PLANNER]      ends PASSED, or says which claim failed

On a scratch queue shaped as the live one was on 14 December: three generations on the line, the
second and third moving values the first had set; machines that joined after the third and built
only it; a second lane with its machine's build; and a machine whose name resolves to nothing,
unreachable for two days with its build queued. The planner (propagation, _built_everywhere) must
confirm all three generations over the machines that answer, raise no flag for a person, and call
the commit built everywhere. Given the planner of before (PLANNER) the first claims show its
faults: 36 flags of one sentence, and the line's proof not asked for nine days.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "treadcore.py")
spec = importlib.util.spec_from_file_location("planner_under_check", SRC)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)

FAILED = []


def claim(ok, what):
    print("%s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        FAILED.append(what)


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(obj if isinstance(obj, str) else json.dumps(obj))


A, B, C = "aaaaaaa", "bbbbbbb", "ccccccc"          # the line: three commits, one a generation
DEFAULTS = {A: "turret = 1.5\ntiles = 12.5\nmargin = 0.075\nidle = 0.52\n",
            B: "turret = 1.12\ntiles = 6.2\nmargin = 0.075\nidle = 0.52\nreach = 1.6\n",
            C: "turret = 1.12\ntiles = 6.2\nmargin = 0.019\nidle = 0.52\nreach = 1.6\nbeta = 0.66\n"}
RUNS = {"r0001": (A, "2026-12-06T21:40:32", ["turret 3 -> 1.5", "tiles 6.2 -> 12.5", "margin 0.15 -> 0.075", "idle 0.5 -> 0.52"]),
        "r0002": (B, "2026-12-08T05:02:26", ["turret 1.5 -> 1.12", "tiles 12.5 -> 6.2", "reach 2.5 -> 1.6"]),
        "r0003": (C, "2026-12-10T20:41:28", ["margin 0.075 -> 0.019", "beta 0.33 -> 0.66"])}


def planner(q, hosts, built, queued=(), failed=(), unreachable=()):
    """A planner over a scratch queue. built: {machine: [commits]}."""
    shutil.rmtree(q, ignore_errors=True)
    p = tc.Plan.__new__(tc.Plan)
    p.q, p.pd, p.home, p.name = q, os.path.join(q, "plan"), "fleet/q-check", "check"
    p.hosts, p.qcfg = hosts, {"hosts": hosts}
    p._rsaves, p.raised = {}, []
    p.state = {"commits": {B: {"first_seen": RUNS["r0002"][1]}, C: {"first_seen": RUNS["r0003"][1]}}}
    done = set()
    for m, shorts in built.items():
        for s in shorts:
            done.add("prep-%s-%s" % (m, s))
            write(os.path.join(q, "results", "prep-%s-%s" % (m, s), p.home, "c", s, "defaults.toml"), DEFAULTS[s])
    sets = {"done": done, "queue": set(queued), "running": set(), "failed": set(failed), "stopped": set()}
    p.ids = lambda *dirs: set().union(*[sets[d] for d in dirs])
    for rid, (commit, at, changed) in RUNS.items():
        write(os.path.join(q, "runs", rid + ".json"), {"kind": "promote", "params": {"candidate": "check/" + rid}})
        write(os.path.join(p.pd, "runs", rid, "state.json"), {"status": "self-modified", "candidate": "check/" + rid, "commit": commit * 5, "approved": at, "changed": changed})
    for h in hosts:
        f = os.path.join(q, "lanes", h["name"] + ".json")
        write(f, {"host": h["name"], "state": "unreachable" if h["name"] in unreachable else "running"})
        if h["name"] in unreachable:
            os.utime(f, (time.time() - 2 * 86400,) * 2)
    p.short = lambda sha=None: C
    p.flag = lambda kind, text, key=None, progress=False: p.raised.append({"kind": kind, "text": text, "key": key, "progress": progress})
    p.rsave = lambda rid, st: p._rsaves.__setitem__(rid, st)
    return p


W = tempfile.mkdtemp(prefix="propagation-check-")
HOSTS = [{"name": "old"}, {"name": "old-2", "build_of": "old"}, {"name": "new"}, {"name": "typo"}]

# 14 December, as it stood: an old machine with every commit, a new one with the newest only, a name that is no machine.
p = planner(W, HOSTS, {"old": [A, B, C], "new": [C]}, queued=["prep-typo-" + C], unreachable=["typo"])
p.propagation()
for_a_person = [f for f in p.raised if not f["progress"]]
claim(not for_a_person, "no flag for a person: %s" % ([f["text"][:90] for f in for_a_person] or "none raised"))
claim(all(p._rsaves[r].get("confirmed") for r in RUNS), "all three generations are confirmed: %s" % {r: p._rsaves[r]["detail"] for r in RUNS})
claim(p._rsaves["r0001"]["hosts"]["new"].startswith("confirmed"), "a machine that built only the newest commit has the first generation's values, the moved ones not asked of it: %s" % p._rsaves["r0001"]["hosts"]["new"])
claim(p._rsaves["r0003"]["hosts"]["old-2"].startswith("confirmed"), "a second lane is confirmed by its machine's build: %s" % p._rsaves["r0003"]["hosts"]["old-2"])
claim(p._rsaves["r0003"]["hosts"]["typo"] == "cannot be reached" and "2 of 2" not in p._rsaves["r0003"]["detail"] and "3 of 3" in p._rsaves["r0003"]["detail"],
      "the machine that does not answer is named and not counted: %s" % p._rsaves["r0003"]["detail"])
claim(hasattr(p, "unreachable") and p._built_everywhere() is True, "the commit is built everywhere that answers: the proof and the yardstick are asked")

# A machine that answers and has not built is still waited for.
p = planner(W, HOSTS[:3], {"old": [A, B, C]}, queued=["prep-new-" + C])
claim(p._built_everywhere() is False, "a machine that answers and is still building is waited for")
p.propagation()
claim(not [f for f in p.raised if not f["progress"]] and not p._rsaves["r0003"].get("confirmed"), "and it is neither a fault nor a confirmation: %s" % p._rsaves["r0003"]["detail"])

# A machine out of reach for a minute is not passed over.
p = planner(W, HOSTS[:3], {"old": [A, B, C]}, queued=["prep-new-" + C], unreachable=["new"])
os.utime(os.path.join(W, "lanes", "new.json"), None)
claim(p._built_everywhere() is False, "a machine out of reach for a minute is still waited for")

# No machine answering is not "built everywhere".
p = planner(W, HOSTS[:1], {}, unreachable=["old"])
claim(p._built_everywhere() is False, "with no machine answering, nothing is built everywhere")

# A real fault: a machine whose build of the newest commit holds another value. One flag, however the fleet changes.
p = planner(W, HOSTS[:3], {"old": [A, B, C], "new": [C]})
write(os.path.join(W, "results", "prep-new-" + C, p.home, "c", C, "defaults.toml"), DEFAULTS[C].replace("beta = 0.66", "beta = 0.33"))
p.propagation()
first = [f for f in p.raised if not f["progress"]]
claim(len(first) == 1 and "r0003" in first[0]["key"] and "new" in first[0]["key"], "a machine whose build holds another value is one flag, of the promotion and the machine: %s" % [f["key"] for f in first])
p2 = planner(W, HOSTS[:3] + [{"name": "added"}], {"old": [A, B, C], "new": [C]}, queued=["prep-added-" + C])
write(os.path.join(W, "results", "prep-new-" + C, p2.home, "c", C, "defaults.toml"), DEFAULTS[C].replace("beta = 0.66", "beta = 0.33"))
p2.propagation()
second = [f for f in p2.raised if not f["progress"]]
claim([f["key"] for f in second] == [f["key"] for f in first] and second[0]["text"] != first[0]["text"],
      "with a machine added the sentence changes and the key does not: the same flag, not a new one")

shutil.rmtree(W, ignore_errors=True)
print("FAILED: %d claim(s)" % len(FAILED) if FAILED else "PASSED")
sys.exit(1 if FAILED else 0)
