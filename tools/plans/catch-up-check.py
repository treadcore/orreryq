#!/usr/bin/env python3
"""catch-up-check: industry and island are devalued (a read under on them holds nothing inside their floor), and a
candidate's gain on them is its reward when candidates are ranked.

    python3 -I tools/plans/catch-up-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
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
Planner = next(c for c in vars(tc).values() if isinstance(c, type) and hasattr(c, "es_run"))
FAILED = []


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


def read(q, name, every, maps):
    """A census directory with its pooled.txt: every map, then {map: (d, se)}."""
    d = os.path.join(q, name, "")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "pooled.txt"), "w") as f:
        f.write("every map         %+.2f +/- %.2f over 400 seeds (outside the noise)\n" % every)
        for k, (dd, se) in maps.items():
            f.write("%-17s %+.2f +/- %.2f over  32 seeds (inside the noise)\n" % (k, dd, se))
    return d


def fresh():
    tc._POOLS.clear()


Planner.MAPS_DEVALUED, Planner.CATCH_UP = {"industry": 3.0, "island": 3.0}, {"industry": 0.25, "island": 0.25}
with tempfile.TemporaryDirectory() as q:
    # The line 2b1da4b's proof as it stood on 21 December (main read as the trial, so the signs are the line's turned over).
    line = {"industry": (1.16, 0.21), "island": (0.68, 0.17), "naval": (-1.14, 0.17), "fortressislesx": (-2.06, 0.20)}
    fresh()
    p = Planner.pool([read(q, "proof", (-0.38, 0.05), line)])
    claim(not p["above"], "the line 2b1da4b is no longer held off main by industry -1.16 and island -0.68", p)
    fresh()
    p = Planner.pool([read(q, "proof-naval", (-0.38, 0.05), dict(line, naval=(1.16, 0.21)))])
    claim(p["above"], "the same read under on naval, a map not devalued, still holds the line", p)
    fresh()
    p = Planner.pool([read(q, "proof-collapse", (-0.38, 0.05), dict(line, island=(3.5, 0.3)))])
    claim(p["above"], "island under by more than its floor (3.5 against 3.0 a seat) still holds", p)

    # A trial's own reads: below is what holds a held-out read and a short read.
    fresh()
    held = Planner.pool([read(q, "held-industry", (0.9, 0.2), {"industry": (-1.2, 0.3), "naval": (0.5, 0.3)})])
    claim(not held["below"], "a held-out read under on industry inside the floor is not held", held)
    claim(Planner.passes(os.path.join(q, "held-industry")), "nor is a short read")
    read(q, "short-naval", (0.9, 0.2), {"naval": (-1.2, 0.3)})
    claim(not Planner.passes(os.path.join(q, "short-naval")), "a short read under on naval is held, as before")
    claim(Planner.map_holds("naval", -0.7, 0.3) and not Planner.map_holds("island", -0.7, 0.3) and not Planner.map_holds("naval", -0.5, 0.3),
          "map_holds: two errors under holds, but not a devalued map inside its floor")

    # The reward: two candidates with the same held-out mean; the one that wins island back ranks first.
    pl = object.__new__(Planner)
    fresh()
    a = {"held_dirs": [read(q, "a", (0.8, 0.2), {"island": (1.0, 0.3), "industry": (0.0, 0.3)})], "held_mean": 0.8}
    b = {"held_dirs": [read(q, "b", (0.8, 0.2), {"island": (-0.4, 0.3), "industry": (0.0, 0.3)})], "held_mean": 0.8}
    ra, rb = 0.8 + pl.catch_up(a), 0.8 + pl.catch_up(b)
    claim(abs(ra - 1.05) < 1e-9 and abs(rb - 0.70) < 1e-9, "catch_up adds 0.25 of each named map's gain: 1.05 and 0.70", (ra, rb))
    claim(pl.catch_up({"held_mean": 0.8}) == 0.0, "a candidate with no held-out directories (a converge run's) gets no reward and no penalty")

    # plan.json may change both, and {} turns them off.
    with open(os.path.join(q, "plan.json"), "w") as f:
        json.dump({"maps_devalued": {}, "catch_up": {}}, f)
    try:
        Planner(q)
    except Exception:
        pass
    claim(Planner.MAPS_DEVALUED == {} and Planner.CATCH_UP == {}, "plan.json {} turns both off", (Planner.MAPS_DEVALUED, Planner.CATCH_UP))
    fresh()
    p = Planner.pool([read(q, "proof-off", (-0.38, 0.05), line)])
    claim(p["above"], "and with them off the line is held by industry and island again, as it was", p)
    fresh()
    claim(pl.catch_up(a) == 0.0, "and the reward is gone")

    # A candidate with no rank of its own (built by another check, or before the reward) ranks by its mean.
    claim(tc.rank({"held_mean": 0.7}) == 0.7 and tc.rank({"held_mean": 0.7, "rank": None}) == 0.7 and tc.rank({"held_mean": 0.7, "rank": 0.9}) == 0.9,
          "rank() falls back to the held-out mean")

    # The ranking calls use the reward.
    src = open(SRC).read()
    claim(src.count("rank(ev[k])") >= 3 and "rank(kv[1])" in src, "auto_promote, now, the batch and strongest rank by the reward",
          src.count("rank(ev[k])"))

print("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED))
sys.exit(1 if FAILED else 0)
