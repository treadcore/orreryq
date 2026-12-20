#!/usr/bin/env python3
"""enroll-check: a census a person asks with adopt=yes goes to its held-out reads whatever its own short read said;
adopt=no never does; one that says neither goes only when it passed.

    python3 -I tools/plans/enroll-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "treadcore.py")
spec = importlib.util.spec_from_file_location("planner_under_check", SRC)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)
Planner = next(c for c in vars(tc).values() if isinstance(c, type) and hasattr(c, "adopt_runs"))
FAILED = []


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


with tempfile.TemporaryDirectory() as q:
    open(q + "/defaults", "w").write("ore_reach = 40\nanswer_base = 0.44\n")
    runs = {}

    def run(rid, adopt, read, trial="ore_reach = 20\n"):
        d = os.path.join(q, "results", rid + "-00", "home", "out", rid + "-00", "stamp")
        os.makedirs(d)
        open(d + "/pooled.txt", "w").write("every map   %s over   55 seeds\n" % read)
        open(d + "/trial.weights", "w").write(trial)
        runs[rid] = {"id": rid, "kind": "census", "params": {"adopt": adopt} if adopt else {}}

    run("r1", "yes", "+0.41 +/- 1.60")
    run("r2", "no", "+9.00 +/- 1.00")
    run("r3", "", "+0.41 +/- 1.60")
    run("r4", "", "+9.00 +/- 1.00")
    run("r5", "yes", "+0.41 +/- 1.60", "bot_style = 17\nore_reach = 20\n")
    run("r6", "yes", "+0.41 +/- 1.60", "ore_reach = 40\n")
    p = object.__new__(Planner)
    p.q, p.home, p.state = q, "home", {"weights_n": 100}
    p.auto = lambda: True
    p.defaults = lambda: q + "/defaults"
    p.runs = lambda: list(runs.values())
    p.rstate = lambda rid: {"status": "done", "items": [{"job": rid + "-00"}]}
    p.adopt_runs()
    a = p.state["adopted"]
    claim(a["r1"] == "w0100", "adopt=yes is enrolled though its own read is inside the noise", a)
    claim(a["r2"] is None, "adopt=no is never enrolled, however well it read", a)
    claim(a["r3"] is None, "a census that says neither is not enrolled on a read inside the noise", a)
    claim(a["r4"] == "w0101", "and is enrolled on one that passes", a)
    claim(a["r5"] is None, "a bot style is never enrolled, asked or not", a)
    claim(a["r6"] is None, "a trial that moves nothing is not enrolled", a)
    p.adopt_runs()
    claim(len(p.state["adopt"]) == 2, "each is enrolled once", p.state["adopt"])
print("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED))
sys.exit(1 if FAILED else 0)
