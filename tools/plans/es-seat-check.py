#!/usr/bin/env python3
"""es-seat-check: evolution paid by the net's own seats (fit=seat) reads those seats and no other, pairs the same games,
and leaves a run begun without it as it was.

    python3 -I tools/plans/es-seat-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
import importlib.util
import os
import subprocess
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


def log(games):
    """A census's game log: {(seed, team): ([the net's scores], [the rules' scores])}."""
    out = "\nrunning 1 test\nbrain_census: rewards on\n"
    for (seed, team), (net, rules) in games.items():
        out += "seed %s on naval: trial team %d, over false at 900 s, won by None\n" % (seed, team)
        out += "  team %d (trial): score 33.00, kills 7, deaths 17\n" % team
        for i, (who, s) in enumerate([("rules", x) for x in rules] + [("Pilot", x) for x in net]):
            out += "    seat %d (%s): score %.2f, kills 3, deaths 2, built 2\n" % (i, who, s)
    return out + "brain_census: difference -20.00 a seat, standard error 1.00 over 2 seeds (outside the noise); a seed: -21.00 -19.00\n"


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


with tempfile.TemporaryDirectory() as q:
    p = object.__new__(Planner)
    p.q, p.home, p.pd, p.state = q, "home", q, {}
    p.flag = lambda *a, **k: FLAGS.append(a[1])
    FLAGS = []
    out = lambda jid: os.path.join(q, "results", jid, "home", "out", jid)

    # The job's own shell cuts the seat lines from the logs: run its line, not a copy of it.
    p.cdir, p.after_host = (lambda: "~/c"), (lambda: "")
    job = p.es_job("r1-p0", "t", "a", "b", 8, 1, 900, "all", style="18:2")
    cuts = [l for l in job["cmd"].splitlines() if "seats.txt" in l]
    claim(len(cuts) == 2, "each side of a pair sends its seat lines home", len(cuts))
    d = os.path.join(q, "cut")
    put(d + "/g-1.log", log({("aa", 0): ([10, 20], [90]), ("aa", 1): ([-5.5], [70])}))
    grep = cuts[0][cuts[0].index("grep"):cuts[0].index("; rm -rf")].split(">")[0]
    cut = subprocess.run(["bash", "-c", "set -e; d=%s; %s" % (d, grep)], capture_output=True, text=True).stdout
    put(d + "/seats.txt", cut)
    claim("(rules)" not in cut and cut.count("(Pilot)") == 3, "the cut holds the net's seats and none of the rules'", cut)
    claim(p.es_seats([d + "/seats.txt"]) == {("aa", "0"): 15.0, ("aa", "1"): -5.5}, "a game is its seed and its trial team, a score below zero is read", p.es_seats([d + "/seats.txt"]))
    claim(p.es_seats([d + "/g-1.log"]) == p.es_seats([d + "/seats.txt"]), "a whole game log reads the same as its cut")

    put(out("r1-p1") + "/plus/seats.txt", log({("aa", 0): ([10, 20], []), ("bb", 0): ([100], [])}))
    put(out("r1-p1") + "/minus/seats.txt", log({("aa", 0): ([12], [])}))
    for s in ("plus", "minus"):
        put(out("r1-p1") + "/%s/pooled.txt" % s, "every map   %s over    8 seeds (outside the noise)\n" % ("-20.00 +/- 1.00" if s == "plus" else "-23.00 +/- 1.00"))
    claim(p.es_pair("r1-p1", "seat") == (15.0, 12.0), "a pair is read on the games both sides played", p.es_pair("r1-p1", "seat"))
    claim(p.es_pair("r1-p1", "team") == (-20.0, -23.0), "a run paid by the team is read as before", p.es_pair("r1-p1", "team"))
    put(out("r1-p2") + "/plus/seats.txt", "")
    claim(p.es_pair("r1-p2", "seat") == (None, None), "a pair that brought no seats home is not read as zero")
    claim([p.es_fit(x) for x in ({}, {"fit": "team"}, {"fit": "seat"})] == ["team", "team", "seat"], "fit= is asked for, never assumed")

    # The judge: the net's seats gain 2 a seed, the team's number says nothing.
    put(out("r1-jfirst") + "/x/g-5.log", log({("aa", 0): ([10], [90]), ("bb", 0): ([20], [50]), ("cc", 0): ([30], [50])}))
    put(out("r1-jlast") + "/x/g-5.log", log({("aa", 0): ([12], [10]), ("bb", 0): ([22.5], [20]), ("cc", 0): ([31.5], [20])}))
    got = p.es_paired("r1-jfirst", "r1-jlast", "seat")
    claim(got and abs(got[0] - 2) < 1e-9 and got[2] == 3, "the judge is seed by seed on the net's seats", got)
    claim(p.es_paired("r1-jfirst", "r1-jlast")[0] == 0, "and the team's pairing is as it was")
    p.rdir = lambda rid: os.path.join(q, rid)
    p.crucible_dir = lambda *a: os.path.join(q, "cr", *a)
    p.crucible_home = lambda: "h"
    put(os.path.join(q, "r1", "center-003.bin"), "x")
    res = {"first": (-20.0, 1.0), "last": (-20.0, 1.0)}
    for fit, want in (("seat", True), (None, False)):
        st = {"v": 3, "judge": {"first": {"job": "r1-jfirst"}, "last": {"job": "r1-jlast"}}, "steps": []}
        if fit:
            st["fit"] = fit
        p.es_credit("r1", {}, st, res)
        claim(st["credited"] is want, "a gain of the seat's %s a run %s" % (("credits", "paid by it") if want else ("does not credit", "begun before fit=")), st)
    claim(open(os.path.join(q, "es-ledger.tsv")).read().splitlines()[1].split("\t")[11] == "seat", "the ledger says which kind of read a gain is")
    claim("net's own seats" in FLAGS[0] and "net's own seats" not in FLAGS[1], "and so does the news")

    # The chain: credited, from the last center; not, from where it began; fresh=1, from the cards, as before.
    asked = []
    p.new_run = lambda kind, q_, by: asked.append(q_["start"]) or "r2"
    for credit, fresh in ((True, ""), (False, ""), (False, "1")):
        p.es_paired = lambda a, b, fit="team", c=credit: (2.0 if c else -2.0, 0.5, 384)
        p.es_credit("r1", {"follow": "1", "fresh": fresh}, {"v": 3, "fit": "seat", "start": "S.bin", "judge": {"first": {"job": "a"}, "last": {"job": "b"}}, "steps": []}, res)
    claim([os.path.basename(x) for x in asked] == ["center-003.bin", "S.bin", "@gpu"], "a chain keeps what it won: from the last center, or from where the run began", asked)

    # The judge's seeds: a seat run's own, a team run's as ever.
    a, b, c = p.es_judge0("r0438", {"fit": "seat"}, 384), p.es_judge0("r0439", {"fit": "seat"}, 384), p.es_judge0("r0439", {}, 384)
    claim(b - a >= 384 and a > p.ES_JUDGE0 + 384 and c == p.ES_JUDGE0, "each seat run is judged on seeds no other run was", (a, b, c))
    s1, s2 = p.es_seed0("r0438", {"fit": "seat"}), p.es_seed0("r0439", {"fit": "seat"})
    claim(s2 - s1 >= 8 * 5000 and p.es_seed0("r0439", {}) == p.ES_SEED0, "each seat run's pairs train on seeds of their own", (s1, s2))
    claim(max(p.es_seed0("r%04d" % n, {"fit": "seat"}) for n in range(10000)) + 8 * 5000 <= p.ES_JUDGE0, "and never on the judges' seeds")

print("PASSED" if not FAILED else "%d FAILED" % len(FAILED))
sys.exit(1 if FAILED else 0)
