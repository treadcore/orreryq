#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""lineage-grove-check.py [QUEUE]: tools/report/lineage_grove.py, proved on a fake queue and then held to the
real one. Exits 1 on the first claim false.

THE FAKE QUEUE is small enough to work by hand. Treadcore: a git repository of its own with a weights! table
of four dials and one switch and three commits (main before any generation, a promotion that reached main, a
promotion the line lost), the two runs with their states, one failed promotion between them, five jobs in
events.jsonl, a trailer. Crucible: one home with a carried milestone and two of its own, each a net file of
the real layout (64-48-48-6, 5,766 floats) built so every norm is a square root one can do on paper, an
election by the rule and a forced one, four segments, a card, a montage whose mind.json has one step that hit.

THE REAL QUEUE (the argument, or ~/code/treadcore/build/queue/grove): the two documents are written again and
must load, with every row of the chart as long as its columns, every series as long as the generations,
every film on disk, no id twice and the times in order.
"""

import array
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lineage_grove", os.path.join(HERE, "lineage_grove.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

claims = 0


def claim(ok, what):
    global claims
    claims += 1
    print("%s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        sys.exit(1)


def near(a, b, tol=0.002):
    return a is not None and abs(a - b) <= tol


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f)


# ---- the fake treadcore ----------------------------------------------------------------------------

TABLE = """weights! {
    // Tactics: target selection.
    Near "w_near" %s, "target: worth of nearness";
    KiteIn "kite_in" %s, "kite: the ring a step in ends on, tiles";
    Jitter "jitter" %s, "smooth: a random nudge";
    Ladder "ladder" %s, "auto: the ladder's order (choice: as_built | hunt_first | expand_first)";
}

caps! {
    PINGS 1 "pings" %s, "calls for help";
}
"""


def commit(tc, vals, subject):
    write(os.path.join(tc, L.WEIGHTS_RS), TABLE % vals)
    for a in (["add", "-A"], ["-c", "user.name=check", "-c", "user.email=check@example.invalid", "commit", "-q", "-m", subject]):
        subprocess.run(["git", "-C", tc] + a, check=True, capture_output=True)
    return subprocess.run(["git", "-C", tc, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def fake_treadcore(q):
    tc = tempfile.mkdtemp(prefix="lineage-check-tc-")
    subprocess.run(["git", "-C", tc, "init", "-q"], check=True, capture_output=True)
    base = commit(tc, ("1.0", "8.0", "0.0", "0.0", "true"), "main before any generation")
    a = commit(tc, ("2.0", "4.0", "0.0", "0.0", "false"), "promote grove/w0001")
    b = commit(tc, ("0.5", "4.0", "0.5", "2.0", "false"), "promote grove/w0003")
    write(os.path.join(q, "runs", "r0001.json"), {"kind": "promote", "params": {"candidate": "grove/w0001"}, "asked": "2026-11-01T10:19:00", "by": "auto"})
    write(os.path.join(q, "plan", "runs", "r0001", "state.json"), {
        "status": "approved", "candidate": "grove/w0001", "commit": a, "approved": "2026-11-01T10:21:30", "detail": "on main at %s" % a[:7],
        "changed": ["w_near 1.0 -> 2.0", "kite_in 8.0 -> 4.0", "  Tactics::default() w_near: 1.0 -> 2.0", "caps pings on -> off"],
        "evidence": {"census": [1.5, 0.75], "held": [[1.0, 0.5], [2.0, 0.5]], "families": "holds"}})
    write(os.path.join(q, "runs", "r0002.json"), {"kind": "promote", "params": {"candidate": "grove/w0003"}, "asked": "2026-11-01T11:00:00", "by": "auto"})
    write(os.path.join(q, "plan", "runs", "r0002", "state.json"), {"status": "failed", "candidate": "grove/w0003", "why": "the brain's tests failed (a::b): see logs/r0002-promote.log"})
    write(os.path.join(q, "runs", "r0003.json"), {"kind": "promote", "params": {"candidate": "grove/w0003"}, "asked": "2026-11-01T12:00:00", "by": "auto"})
    write(os.path.join(q, "plan", "runs", "r0003", "state.json"), {
        "status": "orphaned", "candidate": "grove/w0003", "commit": b, "approved": "2026-11-01T12:05:00", "orphaned": "2026-11-01T18:00:00",
        "detail": "orphaned: the line read +0.01 +/- 0.10 over main, under the 0.25 a generation is worth",
        "changed": ["ladder 0 -> 2", "jitter 0 -> 0.5", "w_near 2.0 -> 0.5"], "evidence": {"census": [0.4, 0.4], "held": [[0.3, 0.2]]}})
    write(os.path.join(q, "runs", "r0004.json"), {"kind": "census", "asked": "2026-11-01T13:00:00"})     # not a promotion: not a generation
    write(os.path.join(q, "plan", "done-titles.json"), {
        "1.json": ["w0001", "sample-0: w_near"], "2.json": ["h0001", "held-out read 1 of w0001"], "3.json": ["r0001-promote", "promote grove/w0001"],
        "4.json": ["w0002", "another trial's read"], "5.json": ["r0003-promote", "promote grove/w0003"]})
    ev = [("2026-11-01T10:00:00", "started", "w0001", 0), ("2026-11-01T10:05:00", "done", "w0001", 300),
          ("2026-11-01T10:06:00", "started", "h0001", 0), ("2026-11-01T10:16:00", "done", "h0001", 600),
          ("2026-11-01T10:20:00", "started", "r0001-promote", 0), ("2026-11-01T10:21:00", "done", "r0001-promote", 60),
          ("2026-11-01T10:30:00", "started", "w0002", 0), ("2026-11-01T10:40:00", "done", "w0002", 999),
          ("2026-11-01T12:03:00", "started", "r0003-promote", 0), ("2026-11-01T12:04:00", "done", "r0003-promote", 45)]
    return tc, base, a, b, ev


# ---- the fake crucible -----------------------------------------------------------------------------

HOME = "crucible-world-hybrid-forest-nav"
NIN, H, NOUT = 64, 48, 6


def net(path, edit=None):
    """A net of the real layout with every weight 1.0, then `edit(w1, b1, w2, b2, w3, b3)` on lists."""
    parts = [[1.0] * (NIN * H), [1.0] * H, [1.0] * (H * H), [1.0] * H, [1.0] * (H * NOUT), [1.0] * NOUT]
    if edit:
        edit(*parts)
    w = array.array("f", [v for p in parts for v in p])
    if sys.byteorder != "little":
        w.byteswap()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(w.tobytes())


def fake_crucible(q, ev):
    md = os.path.join(q, HOME, "milestones")
    m1, m2, m3 = "M0001-a-cuda-g10", "M0002-a-cuda-g100", "M0003-a-cuda-g300"

    def second(w1, b1, w2, b2, w3, b3):
        for j in range(H):
            for i in range(24):                 # the rays: every weight 1.0 -> 1.5
                w1[j * NIN + i] = 1.5
        w1[5 * NIN + 30] = 9.0                  # one body weight (input 30, unit 5): the strongest wire
        for i in range(2 * H, 3 * H):           # the fire head: 1.0 -> 3.0
            w3[i] = 3.0

    def third(w1, b1, w2, b2, w3, b3):
        second(w1, b1, w2, b2, w3, b3)
        b3[5] = 4.0                             # one output bias: 1.0 -> 4.0

    net(os.path.join(md, m1 + ".bin"))
    net(os.path.join(md, m2 + ".bin"), second)
    net(os.path.join(md, m3 + ".bin"), third)
    write(os.path.join(md, m2 + ".card.json"), {"id": m2, "parent": m1, "gauntlet": {"A": 0.5, "B": 1.0}, "footage": {"passed": 7, "runs": 8},
                                               "game": {"diff": -1.5, "se": 0.5, "credited": False}, "training": {"net": "64-48-48-6 (world hybrid): 5766 weights"}})
    write(os.path.join(q, "plan", "state.json"), {"crucible_ladder:" + HOME: {"began": "2026-11-06T10:00:00", "milestones": [
        {"id": m1, "job": "x-a-cuda-9", "island": "a-cuda", "gen": 10, "after": None, "margin_se": None, "made": "2026-11-05T09:00:00", "carried": "crucible-world-hybrid-forest"},
        {"id": m2, "job": "x-a-cuda-1", "island": "a-cuda", "gen": 100, "after": m1, "margin_se": 2.5, "made": "2026-11-06T12:00:00"},
        {"id": m3, "job": "x-a-cuda-3", "island": "a-cuda", "gen": 300, "after": m2, "margin_se": -1.25, "made": "2026-11-06T15:00:00", "elected": True, "zg": 0.5, "zy": -0.1}]}})
    rows = [("2026-11-06T11:00:00", "x-a-cuda-0", "50", m1, "1.00", "0.10", "2.00", "kept: the gauntlet +1.00 z, against the bar 2.00"),
            ("2026-11-06T12:00:00", "x-a-cuda-1", "100", m1, "3.50", "0.40", "2.00", "milestone %s: the gauntlet +3.50 z (weighed by difficulty), against the bar 2.00" % m2),
            ("2026-11-06T13:00:00", "x-b-cuda-2", "70", m2, "-1.00", "0.00", "2.25", "kept: the gauntlet -1.00 z, against the bar 2.25"),
            ("2026-11-06T15:00:00", "x-a-cuda-3", "300", m2, "0.50", "-0.10", "1.00", "kept: the gauntlet +0.50 z, against the bar 1.00")]
    write(os.path.join(q, HOME, "elect.tsv"), "time\tjob\tisland\tgen\tagainst\tzg\tzy\tbar\tholds\tguard\tmargin_se\tchampion_share\tagainst_share\tresult\n" + "".join(
        "%s\t%s\ta-cuda\t%s\t%s\t%s\t%s\t%s\tyes\tyes\t0.0\t0.5\t0.5\t%s\n" % r for r in rows))
    write(os.path.join(q, HOME, "lineage.tsv"), "time\tjob\tisland\tgen\tyard_win\tagainst\twin\tdraw\tloss\tmargin_se\tladder_mean\tresult\n" + "".join(
        "%s\t%s\ta-cuda\t%s\t0.5\t%s\t0.1\t0.8\t0.1\t0.0\t0.2\t%s\n" % (r[0], r[1], r[2], r[3], r[7]) for r in rows))
    ev += [("2026-11-06T10:40:00", "started", "x-a-cuda-0", 0), ("2026-11-06T10:59:00", "done", "x-a-cuda-0", 1000),
           ("2026-11-06T11:20:00", "started", "x-a-cuda-1", 0), ("2026-11-06T11:59:00", "done", "x-a-cuda-1", 2000),
           ("2026-11-06T12:40:00", "started", "x-b-cuda-2", 0), ("2026-11-06T12:59:00", "done", "x-b-cuda-2", 500),
           ("2026-11-06T14:10:00", "started", "x-a-cuda-3", 0), ("2026-11-06T14:59:00", "done", "x-a-cuda-3", 3000)]
    # One montage: a chapter for the second milestone, whose second recorded step hit; and the line's act.
    mdir = os.path.join(q, "archive", "montages", "0001")
    write(os.path.join(mdir, "montage.mp4"), "not a film: the index says how long it is")
    write(os.path.join(q, "archive", "montages", "index.json"), {"montages": [{"n": 1, "at": "2026-11-06T16:00:00", "home": HOME, "seconds": 100.0, "mp4": "archive/montages/0001/montage.mp4"}]})
    write(os.path.join(mdir, "summary.json"), {"n": 1, "chapters": [{"label": m2}, {"label": "a champion of no milestone"}], "line": {"gens": [{"run": "r0001"}, {"run": "r9999"}]}})
    write(os.path.join(mdir, "mind.json"), {"n": 1, "inputs": 64, "hidden": 48, "outputs": 6, "chapters": [{"label": m2, "clips": [{"duel": 3, "what": "A hit", "steps": [
        {"t": 10, "x": [0.0] * 64, "h1": [0.0] * 48, "h2": [0.0] * 48, "y": [0.0] * 6, "s": ""},
        {"t": 11, "x": [0.5] * 64, "h1": [1.0] * 48, "h2": [-1.0] * 48, "y": [1.0, 0.0, 0.0, 0.0, 0.0, 0.0], "s": "hit"}]}]}]})
    tdir = os.path.join(q, "archive", "trailers", "0001")
    write(os.path.join(tdir, "trailer.mp4"), "not a film either")
    write(os.path.join(q, "archive", "trailers", "index.json"), {"trailers": [{"n": 1, "at": "2026-11-01T11:00:00", "runs": ["r0001"], "seconds": 30.5, "mp4": "archive/trailers/0001/trailer.mp4"}]})
    return m1, m2, m3


def shape(doc, project):
    need = ("project", "at", "title", "measure", "gens", "series", "change", "parts", "changes", "net", "films", "open")
    claim(all(k in doc for k in need) and doc["project"] == project, "the %s document has every key of the one shape, and names its project" % project)
    claim(all(k in doc["measure"] for k in ("name", "unit", "zero", "bar")) and all(k in doc["change"] for k in ("what", "signed", "full")),
          "its measure says its name, unit, zero and rule; its chart says what a cell is, whether it is signed, and the full colour")
    claim(len(doc["changes"]) == len(doc["gens"]) and all(len(c["rel"]) == len(doc["parts"]) for c in doc["changes"]),
          "the chart has a row a generation and every row is as long as the columns")
    claim(0 < len(doc["series"]) <= 6 and all(len(s["values"]) == len(doc["gens"]) for s in doc["series"]), "at most six series, each as long as the generations")
    ids = [g["id"] for g in doc["gens"]]
    claim(len(ids) == len(set(ids)) and [g["t"] for g in doc["gens"]] == sorted(g["t"] for g in doc["gens"]), "no generation's id twice, and the times in order")
    claim(all(os.path.isfile(f["path"]) for f in doc["films"]) and all(set(f["gens"]) <= set(ids) for f in doc["films"]),
          "every film is a file on disk, and tells only generations the document has")
    claim(set(doc["net"]["of"]) <= set(ids) and all(len(v.get("act", doc["net"]["layers"])) == len(doc["net"]["layers"]) for v in doc["net"]["of"].values()),
          "a net is drawn only for a generation the document has, a row of activations a layer")
    for v in doc["net"]["of"].values():
        if v.get("act"):
            if not all(len(a) == l["n"] for a, l in zip(v["act"], doc["net"]["layers"])):
                claim(False, "every layer's activations are as many as its units")
    claim(True, "every layer's activations are as many as its units")


# ---- the claims ------------------------------------------------------------------------------------

q = tempfile.mkdtemp(prefix="lineage-check-")
tc, base, ca, cb, ev = fake_treadcore(q)
m1, m2, m3 = fake_crucible(q, ev)
write(os.path.join(q, "events.jsonl"), "".join(json.dumps({"t": t, "event": e, "job": j, "seconds": s} if e == "done" else {"t": t, "event": e, "job": j}) + "\n" for t, e, j, s in ev))

t = L.treadcore(q, tc=tc)
shape(t, "treadcore")
g1, g3 = t["gens"]
claim([g["id"] for g in t["gens"]] == ["r0001", "r0003"], "a failed promotion and a run that is not a promotion are not generations: two stand")
claim(g1["kept"] and not g3["kept"] and g3["why"].startswith("not kept. orphaned"), "the one main has is kept; the one the line lost is not, and says why in its record's words")
claim(g1["value"] == 2.0 and g1["se"] == 0.5 and g1["z"] == 4.0, "a generation's claim is its LAST held-out read: +2.0 ± 0.5, z 4")
claim(g1["cost_s"] == 960 and g1["wall_s"] == 1290, "its cost is its own jobs' seconds (300 + 600 + 60, not the other trial's 999); its turnaround its first start to the line (21.5 min)")
claim(g1["from"].startswith("main before the first generation (%s" % base[:7]) and g3["from"] == "r0001", "the first read against main before any generation, the second against the first")
claim(any("1 promotion failed before it, 1 of them its own trial" in n for n in g3["notes"]), "the failed attempt is a note on the next generation, and is counted as its own trial's")
names = [p["name"] for p in t["parts"]]
claim(names == ["w_near", "kite_in", "jitter", "ladder", "pings"] and [p["group"] for p in t["parts"]] == ["target", "kite", "smooth", "auto", "switches"],
      "the columns are the dials that moved, in the table's order, each in the family written beside it; the switch last")
claim(t["changes"][0]["rel"] == [1.0, -1.0, None, None, -1.0], "a doubling is +1, a halving -1, a switch turned off -1, an untouched dial empty; the echoed Tactics line is not a second move")
claim(t["changes"][1]["rel"] == [-2.0, None, 1.0, 2.0, None], "a quartering is -2, a dial leaving zero +1 as a switch would be, a whole-number choice its step of 2")
claim(t["change"]["signed"] is True and t["change"]["full"] == 1.85, "the chart is signed, and its full colour is the 95th percentile of the dials' moves (1, 1, 1 and 2: 1.85), never under a doubling")
a1, a3 = t["net"]["of"]["r0001"]["act"][1], t["net"]["of"]["r0003"]["act"][1]
claim(near(a1[0], math.tanh(1)) and near(a1[1], -math.tanh(1)) and a1[2:] == [0.0, 0.0, -1.0], "the dials as a net, at the commit main has: tanh(log2(2/1)) = +0.762, -0.762, two unmoved, the switch -1")
claim(near(a3[0], -math.tanh(1)) and a3[2] == 1.0 and near(a3[3], math.tanh(2)), "and at the newest generation's own commit, though main never had it: -0.762, +1 from zero, tanh(2) = +0.964")
claim(near(t["net"]["of"]["r0001"]["norm"][0], math.sqrt(2 * math.tanh(1) ** 2 + 1)), "its one norm is the length of the whole vector: sqrt(0.762² + 0.762² + 1²) = 1.47")
claim(t["net"]["layers"][0]["labels"] == ["target", "kite", "smooth", "auto", "switches"] and t["net"]["of"]["r0001"]["act"][0][0] == a1[0], "a family is the mean of its dials")
sv = {s["name"]: s["values"] for s in t["series"]}
claim(sv["turnaround"][0] == 21.5 and sv["wait for main"] == [None, None], "the series say 21.5 minutes of turnaround, and no wait for main where no record says when main moved")
claim(sv["dials moved"] == [3, 3] and sv["jobs"][0] == 3 and sv["census claim"] == [1.5, 0.4], "three dials moved each, three jobs, and the first census of each")
kinds = sorted((f["kind"], tuple(f["gens"]), f["seconds"]) for f in t["films"])
claim(kinds == [("montage", ("r0001",), 100.0), ("trailer", ("r0001",), 30.5)], "its films are the trailer and the montage's line act, each with the generations it tells that the document has")

c = L.crucible(q)
shape(c, "crucible")
k2, k3 = c["gens"]
claim([g["id"] for g in c["gens"]] == [m2, m3] and all(g["home"] == HOME for g in c["gens"]), "a carried milestone is another home's generation: two are this home's")
claim(k2["value"] == 3.5 and k2["bar"] == 2.0 and k2["why"].startswith("the gauntlet +3.50 z"), "elected by the rule: its weighed z, the bar it met, and the election's own sentence")
claim(k3["value"] == 0.5 and k3["bar"] == 1.0 and "elected with no generation for three hours" in k3["why"] and any("forced" in n for n in k3["notes"]),
      "a forced election: the ladder's z, the bar its segment fell under, and it is said to be forced")
claim(k2["cost_s"] == 3000 and k2["wall_s"] == 2400 and k3["cost_s"] == 3500, "its cost is every segment since the generation before (1000 + 2000; then 500 + 3000); its own segment took 40 minutes to the election")
cs = {s["name"]: s["values"] for s in c["series"]}
claim(cs["segments refused before it"] == [1, 1] and cs["head to head"] == [2.5, -1.25] and cs["yardstick"] == [0.4, -0.1], "one segment refused before each; the margins and the yardstick as recorded")
claim(cs["footage passed"] == [0.875, None] and cs["gauntlet mean share"] == [0.75, None] and cs["in the game"] == [-1.5, None], "7 of 8 filmed runs, a mean share of 0.75, -1.5 in the game; nothing invented for the one with no card")
pn = [p["name"] for p in c["parts"]]
r2 = dict(zip(pn, c["changes"][0]["rel"]))
claim(near(r2["rays"], 0.5) and near(r2["fire"], 2.0) and r2["world"] == 0.0 and r2["turn"] == 0.0, "the rays moved by half their norm (every weight 1.0 to 1.5), the fire head by twice its own (1.0 to 3.0), the rest not at all")
claim(near(r2["body"], 8 / math.sqrt(48 * 8), 0.0005), "one body weight from 1.0 to 9.0 is 8 over the body's norm sqrt(384): 0.408")
r3 = dict(zip(pn, c["changes"][1]["rel"]))
claim(near(r3["bias 3"], 3 / math.sqrt(6), 0.0005) and r3["rays"] == 0.0, "then one output bias from 1.0 to 4.0: 3 over sqrt(6) = 1.225, and nothing else")
o2, o3 = c["net"]["of"][m2], c["net"]["of"][m3]
claim(o2["wires"][0] == [0, 30, 5, 9.0], "the strongest wire is the one weight of 9.0: from input 30 to unit 5 of the first layer")
claim(near(o2["norm"][0], math.sqrt(1152 * 2.25 + 1919 + 81), 0.01) and near(o2["norm"][1], 48.0, 0.01), "the first matrix's norm is sqrt(4592) = 67.76, the second's 48")
claim(o2["act"][0][0] == 0.5 and o2["act"][2][0] == -1.0 and o2["probe"].startswith("montage 1, duel 3, step 11: its shell hit"), "its activations are the montage's first step that HIT (step 11), not the clip's first")
claim("act" not in o3 and any(m3[:5] in s and "not recorded" in s for s in c["open"]), "a generation no montage traced has wires and norms and no activations, and `open` says its play was not recorded")
claim([f["gens"] for f in c["films"]] == [[m2]], "the montage tells the one milestone that is a generation here, not the champion of no milestone")
claim([l["n"] for l in c["net"]["layers"]] == [64, 48, 48, 6] and sum(g["n"] for g in c["net"]["layers"][0]["groups"]) == 64, "the layers are the net's, and the inputs' groups add up to them")

# ---- the real queue --------------------------------------------------------------------------------

real = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/code/treadcore/build/queue/grove")
if os.path.isdir(os.path.join(real, "plan")) and os.path.isdir(os.path.join(real, "runs")):
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "lineage_grove.py"), real], capture_output=True, text=True, timeout=120)
    claim(r.returncode == 0 and len(r.stdout.strip().splitlines()) == 2, "on the real queue the tool writes both documents and says one line of each: %s" % (r.stdout.strip() or r.stderr.strip()[-300:]).replace("\n", " | "))
    for name in ("treadcore", "crucible"):
        with open(os.path.join(real, "plan", "lineage", name + ".json")) as f:
            doc = json.load(f)
        shape(doc, name)
        claim(len(doc["gens"]) >= 30 and len(doc["net"]["of"]) >= 10 and len(doc["films"]) >= 10, "the real %s document holds %d generations, %d nets and %d films" % (
            name, len(doc["gens"]), len(doc["net"]["of"]), len(doc["films"])))
else:
    print("      (no real queue at %s: the fake one only)" % real)

print("%d claims, all true" % claims)
