#!/usr/bin/env python3
"""drill-streak-check: three candidates in a row held by one drill raise one flag for a person; a candidate that
passes the drill closes it; other drills, the defaults' reads and reads still running do not count.

    python3 -I tools/plans/drill-streak-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
import glob
import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "treadcore.py")
spec = importlib.util.spec_from_file_location("planner_under_check", SRC)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)
FAILED = []


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


with tempfile.TemporaryDirectory() as q:
    p = object.__new__(tc.Plan)
    p.q, p.name = q, "grove"
    p.state = {"guard": {"reads": {}}}
    p.evidence = lambda: {"grove/w3": {"held_mean": 2.21}, "grove/w1": {"held_mean": 0.8}}
    reads, fam = p.state["guard"]["reads"], {}

    def guard(name, n, *under):
        reads["grove/" + name] = {"job": "gx%04d" % n, "verdict": "under" if under else "holds", "under": list(under)}

    def family(name, n, *under):
        fam[name] = {"job": "f%04d" % n, "verdict": "UNDER" if under else "holds",
                     "families": [{"family": u, "verdict": "UNDER"} for u in under] + [{"family": "a-duel", "verdict": "holds"}]}

    def look():
        p._flag_keys = {}
        for f in glob.glob(q + "/flags/*.json"):
            p._flag_keys[json.load(open(f))["key"]] = f
        p.flag_keys = lambda: p._flag_keys
        p.watch_drills(fam)
        fl = [json.load(open(f)) for f in sorted(glob.glob(q + "/flags/*.json"))]
        return [f for f in fl if not f["ack"]], [f for f in fl if f["ack"]]

    G17, G37 = "G17 77% under 95%", "G37 3% under 83%"
    guard("w1", 1, G17)
    guard("w2", 2, G17, G37)
    claim(look()[0] == [], "two in a row: no flag")
    reads["grove/w9"] = {"job": "gx0009", "verdict": None}
    claim(look()[0] == [], "a read still running does not count")
    guard("w3", 3, G17, G37)
    up, _ = look()
    claim(len(up) == 1 and "G17" in up[0]["text"] and "3 candidates" in up[0]["text"], "three in a row on G17: one flag, and none for G37's two", up)
    claim(up and not up[0]["progress"] and "w3" in up[0]["text"] and "+2.21" in up[0]["text"], "it waits for a person, and names the best gain held", up)
    guard("w4", 4, G17, G37)
    up, _ = look()
    claim(len(up) == 2 and len([f for f in up if ":G17:" in f["key"]]) == 1, "a fourth: no second flag for G17, and G37's first", up)
    guard("w1", 5, G17, G37)
    claim(len(look()[0]) == 2, "a candidate read again counts once, and raises nothing new")
    guard("w5", 6, G37)
    up, down = look()
    claim([f["key"].split(":")[2] for f in up] == ["G37"] and len(down) == 1 and "passed G17" in down[0]["ack"]["by"], "one that passes G17 closes G17's flag and leaves G37's", (up, down))
    for i, n in enumerate(("w6", "w7", "w8")):
        guard(n, 10 + i, G17)
    up, down = look()
    claim([f["key"].split(":")[2] for f in up] == ["G17"] and len(down) == 2, "a second run of G17 is a flag of its own", (up, down))

    reads.clear()
    look()
    for i in range(3):
        family("defaults@%d" % i, i, "a-raid")
    claim(look()[0] == [], "the defaults' own family reads are no candidates")
    for i in range(3):
        family("grove/w%d" % (20 + i), 20 + i, "a-raid-on-the-held-ground")
    up, _ = look()
    claim(len(up) == 1 and "a raid on the held ground" in up[0]["text"] and "families" in up[0]["text"], "three in a row on a family: a flag", up)
print("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED))
sys.exit(1 if FAILED else 0)
