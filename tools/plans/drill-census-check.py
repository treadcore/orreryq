#!/usr/bin/env python3
"""drill-census-check: a new trial reads the gauntlet's drills before its census, and a trial under a drill today's
rules hold has no census; every other census command is as it was.

    python3 -I tools/plans/drill-census-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "treadcore.py")
spec = importlib.util.spec_from_file_location("planner_under_check", SRC)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)
Planner = next(c for c in vars(tc).values() if isinstance(c, type) and hasattr(c, "es_run"))
FAILED = []
FLOORS = {"G37 the base calls": 0.83, "G13 ore to the smelter": 0.95, "G20 the one that shot you, before the nearer one": 0.60}


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


def planner(q, reads):
    p = object.__new__(Planner)
    p.q, p.home, p.pd, p.name = q, "home", q, "grove"
    p.cfg = {"weights": {"secs": 900, "map": "all", "seeds": 55, "seed0": 1}}
    p.state = {"guard": {"reads": reads}}
    p.flagged = []
    p.flag = lambda kind, text, key=None, progress=False: p.flagged.append((kind, text))
    p.guard_ready = lambda: True
    p.short = lambda: "abc1234"
    p.cdir = lambda: "~/c"
    p.gauntlet_floors = lambda: dict(FLOORS)
    p.ranged = lambda t: t
    return p


def run_drill(cmd, q, shares):
    """The job's drill lines against a census-bin that writes these shares; True when the census would follow."""
    c = os.path.join(q, "c")
    os.makedirs(os.path.join(c, "wt"), exist_ok=True)
    rows = "".join("%s\tscripted\t0\t100\t%.4f\t0\t0\t0\\n" % (k, v) for k, v in shares.items())
    with open(os.path.join(c, "census-bin"), "w") as f:
        f.write("#!/bin/sh\nprintf 'item\\tbrain\\tpassed\\truns\\tshare\\tse\\tr\\tn\\n%s' > $OUT/gauntlet.tsv\n" % rows)
    os.chmod(os.path.join(c, "census-bin"), 0o755)
    head = cmd[:cmd.index("cd $C/wt && export CARGO")].replace("Q=~/home; C=~/c", "Q=%s/fq; C=%s" % (q, c))
    r = subprocess.run(["bash", "-c", head + "echo CENSUS-FOLLOWS\n"], capture_output=True, text=True)
    return "CENSUS-FOLLOWS" in r.stdout, r.stdout + r.stderr


with tempfile.TemporaryDirectory() as q:
    held = {"grove/w1": {"commit": "abc1234", "verdict": "holds", "under": []},
            "grove/w2": {"commit": "abc1234", "verdict": "under", "under": ["G37 3% under 83%"]}}
    p = planner(q, held)
    t = "answer_base = 0.1\n"
    plain = p.census_cmd(t, 55, 7, "w9")
    drilled = p.census_cmd(t, 55, 7, "w9", drill=True)
    claim("GAUNTLET_WEIGHTS=$Q/trials/w9.weights" in drilled and "GAUNTLET" not in plain, "a new trial's job reads the gauntlet first; any other census does not")
    claim(drilled.replace(p.predrill_cmd("w9"), "") == plain, "and after the drill its census is the same command")
    claim(set(p.predrill_floors()) == set(FLOORS), "the drills are those a guard read held at today's commit", p.predrill_floors())

    p2 = planner(q, dict(held, **{"grove/w3": {"commit": "abc1234", "verdict": "holds", "under": ["G20 57% under 60%"]}}))
    claim("G20 the one that shot you, before the nearer one" not in p2.predrill_floors(), "a drill a held read passed only by FLOOR_GIVE is left out")
    p3 = planner(q, {"grove/w1": {"commit": "old0000", "verdict": "holds", "under": []}, "grove/w2": held["grove/w2"]})
    claim(p3.predrill_floors() == {} and p3.census_cmd(t, 55, 7, "w9", drill=True) == plain, "with no read held at today's commit, no drill: the census as it was")
    p4 = planner(q, held)
    p4.PREDRILL = False
    claim(p4.census_cmd(t, 55, 7, "w9", drill=True) == plain, "PREDRILL False turns it off")

    follows, said = run_drill(drilled, q, {"G37 the base calls": 0.03, "G13 ore to the smelter": 1.0})
    out = os.path.join(q, "fq", "out", "w9", "drill-under.txt")
    claim(not follows and os.path.exists(out), "G37 at 3% against 83%: the job ends with drill-under.txt and no census", said)
    claim(os.path.exists(out) and open(out).read().startswith("G37 the base calls 3% under 83%"), "drill-under.txt names the drill, its share and floor",
          open(out).read() if os.path.exists(out) else None)
    claim(not os.path.exists(os.path.join(q, "fq", "trials", "w9.drill")), "the drill's folder is removed")
    follows, said = run_drill(drilled, q, {"G37 the base calls": 0.80, "G13 ore to the smelter": 0.95})
    claim(follows, "G37 at 80%, inside FLOOR_GIVE of 83%: the census follows", said)
    follows, said = run_drill(drilled, q, {"G1 fire at an enemy in reach": 0.0})
    claim(follows, "a drill not among today's held ones never stops a census", said)
    with open(os.path.join(q, "c", "census-bin"), "w") as f:
        f.write("#!/bin/sh\nexit 3\n")
    head = drilled[:drilled.index("cd $C/wt && export CARGO")].replace("Q=~/home; C=~/c", "Q=%s/fq; C=%s/c" % (q, q))
    r = subprocess.run(["bash", "-c", head + "echo CENSUS-FOLLOWS\n"], capture_output=True, text=True)
    claim("CENSUS-FOLLOWS" in r.stdout, "a gauntlet that fails to run stops nothing: the census follows", r.stdout + r.stderr)

    # The planner's count: each trial once, by drill, a line of news when the day turns.
    for jid, text in (("w9", "G37 the base calls 3% under 83%\n"), ("w10", "G13 ore to the smelter 1% under 95%\nG37 the base calls 2% under 83%\n")):
        d = os.path.join(q, "results", jid, "home", "out", jid)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "drill-under.txt"), "w").write(text)
    p.predrill_scan()
    p.predrill_scan()
    pd = p.state["predrill"]
    claim(pd["by"] == {"G37": 2, "G13": 1} and pd["today"] == 2, "each trial counted once, by drill", pd)
    pd["day"] = "2026-12-20"
    p.predrill_scan()
    claim(len(p.flagged) == 1 and "kept 2 trials from a census on 2026-12-20" in p.flagged[0][1] and "G37 2" in p.flagged[0][1],
          "when the day turns, one line of news says how many and by which drills", p.flagged)
    claim(pd["day"] == time.strftime("%Y-%m-%d") and pd["today"] == 0, "and the new day counts from nothing")

print("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED))
sys.exit(1 if FAILED else 0)
