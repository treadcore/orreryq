#!/usr/bin/env python3
"""drills-first-check: a trial past its sequential read takes the families and the gauntlet's floors before its
held-out reads, and has the reads only if both hold; a drill that breaks or never answers holds nobody.

    python3 -I tools/plans/drills-first-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
import base64
import importlib.util
import json
import os
import sys
import tempfile
import time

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


class Enough(Exception):
    pass


def search(_):
    raise Enough


with tempfile.TemporaryDirectory() as q:
    p = object.__new__(tc.Plan)
    p.q, p.pd, p.name, p.home = q, q, "grove", "home"
    p.cfg = {"families": {"queue": True}, "weights": {"seeds": 150, "held_seeds": 400}}
    p.state = {"held_read": ["w1"], "guard": {"n": 0, "reads": {}}, "families_queued": [], "families_n": 0}
    seq = {"w1": "passed", "w2": "passed", "w3": "read on", "w4": "dropped"}
    p.sequential = lambda: {k: {"status": s, "text": "ore_reach = %s\n" % k[1:], "z": 2.0, "stage": 3} for k, s in seq.items()}
    commit = ["aaa"]
    p.short = lambda: commit[0]
    p.sha = lambda: commit[0]
    p.cdir = lambda: "~/c"
    p.after_host = lambda: ""
    p.cpu_ready = lambda: True
    p.defaults = lambda: "x"
    p.guard_ready = lambda: True
    p.held_pairs = lambda: {}
    p.evidence = lambda: {}
    p.ids = lambda *a: set()
    p.held_more_jobs = lambda s: []
    p.read_on_jobs = lambda s, room, w: []
    reads = p.state["guard"]["reads"]
    asked = []
    p.search = search
    p.held_read = lambda jid, k, text, high=True: asked.append(jid) or []

    def family(name, verdict):
        f = q + "/families.json"
        d = json.load(open(f)) if os.path.exists(f) else {}
        d["grove/" + name] = {"verdict": verdict, "families": []}
        json.dump(d, open(f, "w"))

    def held():
        """The held-out reads this pass asks for; what follows them in weight_jobs is not this check's."""
        del asked[:]
        try:
            p.weight_jobs(1)
        except Enough:
            pass
        return list(asked)

    claim(held() == [], "a trial that just passed: no held-out read yet", asked)
    names = [n for n, _ in p.family_candidates()]
    claim("grove/w2" in names and not {"grove/w1", "grove/w3", "grove/w4"} & set(names), "the families are asked for it, and for no trial still reading or dropped", names)
    js = p.guard_jobs(2)
    claim(len(js) == 1 and "grove/w2" in js[0]["title"] and base64.b64encode(b"ore_reach = 2\n").decode() in js[0]["cmd"], "and the gauntlet, with its own dials, at the same time", js)
    claim(p.guard_jobs(2) == [], "once")
    family("w2", "holds")
    claim(held() == [], "the families hold, the gauntlet still reads: it waits")
    reads["grove/w2"]["verdict"] = "under"
    claim(held() == [], "under the gauntlet's floor: no held-out read")
    commit[0] = "bbb"
    claim(p.drills_say("w2") is None and len(p.guard_jobs(2)) == 1, "a new commit may have mended the drill: the gauntlet is read again")
    reads["grove/w2"]["verdict"] = "holds"
    claim(held() == ["w2"], "both hold: its held-out read is asked", asked)
    claim(held() == [] and "w2" in p.state["held_read"], "once")
    seq["w5"] = seq["w6"] = seq["w7"] = "passed"
    family("w5", "UNDER")
    js = p.guard_jobs(9)
    claim("w5" not in str([j["title"] for j in js]) and len(js) == 2, "under a family's floor: no gauntlet read is spent on it", [j["title"] for j in js])
    claim(held() == [], "nor a held-out read")
    family("w6", "ERROR")
    reads["grove/w6"]["verdict"] = "failed"
    claim(held() == ["w6"], "drills that broke say nothing of the trial: it goes on as it did", asked)
    p.state["drill_asked"]["w7"][1] = time.time() - p.DRILL_WAIT_S - 1
    claim(held() == ["w7"], "a drill with no answer in three hours holds nobody", asked)
    seq["w8"] = "passed"
    p.guard_ready, p._guard_ready, p.cfg["families"] = (lambda: False), None, None
    claim(held() == ["w5", "w8"], "a game with no drills: every passed trial has its read, as before", asked)
print("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED))
sys.exit(1 if FAILED else 0)
