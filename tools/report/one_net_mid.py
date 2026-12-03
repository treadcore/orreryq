#!/usr/bin/env python3
"""one_net_mid.py QUEUE OUT -- the numbers and figures of *Halfway to One Net* (docs/one-net-mid-lab-report.md).

Reads the trials gen_trial.py made on 3 December (QUEUE/archive/trials/NNNN): the pac-maze's twelve generations on
main (0003), with the hull's test (0004), with the test from where the tank stands and a way out of a corner
(0006), with the best cell in sight alone (0007), and the first fast lap (0008). For each generation: the
seconds a 120-second run spent pressed on a wall, the camp's stages, its speed through turns. Writes OUT/data.json
and the figures: fig-walls.html (each generation, main against the corner fix, a dumbbell) and fig-roadmap.html
(the work in four columns: done, running, next, Paul's).

    python3 tools/report/one_net_mid.py ~/code/treadcore/build/queue/grove docs/one-net-mid
    python3 tools/report/one_net_mid.py --redraw docs/one-net-mid
"""
import html
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRIALS = {"0003": "main", "0004": "the hull's test", "0006": "+ from where it stands, a way out", "0007": "the best cell alone",
          "0009": "the latest: tiers, trees, the near goal"}


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def gather(q):
    gt = load_mod("gen_trial", os.path.join(HERE, "gen_trial.py"))
    mt, _ = gt.mods()
    base = os.path.join(q, "archive", "trials")
    D = {"trials": {}, "gens": None}
    for w, label in TRIALS.items():
        info = json.load(open(os.path.join(base, w, "trial.json")))
        tr = mt.Trace(os.path.join(base, w, "t-p1-the-pac-maze.bin"))
        wl = gt.walls_of(tr)
        st = [sum(int(tr.at(c, d, tr.champs[c]["lasted"][d] - 1)[21]) for d in range(tr.nd)) / tr.nd for c in range(tr.nc)]
        D["gens"] = [{"id": g["id"][:5], "age": g["age"]} for g in info["gens"]]
        D["trials"][w] = {"label": label, "crucible": info.get("crucible", ""), "host": info["host"],
                          "stuck": [round(x["stuck_s"], 1) for x in wl], "turn": [round(x["turn_v"], 2) for x in wl],
                          "stages": [round(x, 2) for x in st]}
    tr = mt.Trace(os.path.join(base, "0009", "t-n4-the-fast-lap.bin"))
    D["lap_tight"] = [min([tr.champs[c]["lasted"][d] * tr.dt for d in range(tr.nd) if tr.champs[c]["outcome"][d] == 1] or [None]) for c in range(tr.nc)]
    tr = mt.Trace(os.path.join(base, "0008", "t-n4-the-fast-lap.bin"))
    D["lap"] = [min([tr.champs[c]["lasted"][d] * tr.dt for d in range(tr.nd) if tr.champs[c]["outcome"][d] == 1] or [None]) for c in range(tr.nc)]
    return D


def e(s):
    return html.escape(str(s), quote=True)


def fig_walls(D, pf):
    """Each generation's seconds pressed on walls in a 120 s run of the pac-maze: main (a hollow dot) to the corner
    fix (filled), a line between, sorted by main's."""
    a, b = D["trials"]["0003"]["stuck"], D["trials"]["0006"]["stuck"]
    order = sorted(range(len(a)), key=lambda c: -a[c])
    L, R, T, RH, W = 120, 70, 34, 24, 860
    H = T + RH * len(order) + 44
    sx = lambda v: L + (W - L - R) * v / 120.0
    out = ['<text x="%d" y="16" class="lab">seconds of a 120 s run pressed on a wall (within 1.15 tiles of one, under 1 tile a second)</text>' % L]
    for v in (0, 30, 60, 90, 120):
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="%s"/>' % (sx(v), T - 6, sx(v), T + RH * len(order), "zero" if v == 0 else "grid"))
        out.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d</text>' % (sx(v), T + RH * len(order) + 16, v))
    for i, c in enumerate(order):
        y = T + RH * i + 10
        g = D["gens"][c]
        out.append('<text x="%d" y="%d" text-anchor="end">%s <tspan class="lab">%s</tspan></text>' % (L - 10, y + 4, e(g["id"]), e(g["age"])))
        out.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%d" height="%d" class="hit"/>' % (
            e("%s: %.1f s on main, %.1f s with the corner fix" % (g["id"], a[c], b[c])), L, y - 10, W - L - R, RH))
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--s1);stroke-width:2"/>' % (sx(b[c]), y, sx(a[c]), y))
        out.append('<circle cx="%.1f" cy="%d" r="5" style="fill:var(--tile);stroke:var(--s2);stroke-width:2"/>' % (sx(a[c]), y))
        out.append('<circle cx="%.1f" cy="%d" r="5" class="pt" style="fill:var(--s1)"/></g>' % (sx(b[c]), y))
        out.append('<text x="%.1f" y="%d" class="tick">%.0f</text>' % (sx(a[c]) + 9, y + 4, a[c]))
    key = pf.legend([("var(--s2)", "main (trial 0003)"), ("var(--s1)", "the hull's test from where the tank stands, and a way out (0006)")])
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Seconds pressed on walls by generation, main against the corner fix">%s</svg>' % (W, H, "".join(out))
    return '<div class="plf">%s%s<div class="scroll">%s</div></div>' % (pf.STYLE, key, svg)


ROADMAP = [
    ("Done", "var(--s1)", [
        "Trial films: 30 s timed trials, the yardstick head to head, blue / red / green (gen_trial.py)",
        "P1 to P3: the pac-maze, the pac-mine (pellets, ore, expansion, vesting), the empty gun",
        "crucible's economy: shells, depots, ore, pellets, deliver and arm stages, vest",
        "The sensor projection in the film and in Orrery's Mind player",
        "The switches off proved: main to the bit on every gauntlet file",
        "U0 the spec (186 inputs); U1 one net on GPU and CPU (2.83e-7); U4 crucible reads TCNET2",
        "U2 in Rust: crucible's senses, route, rules and a brain on treadcore's map (16 tests)",
        "Walls: 69 s of 120 pressed on them to 3.3 s on the pac-maze",
        "The route holds all 24 gauntlet files against main (mean 0.844 against 0.840)",
        "Merged to treadcore main (868bb6d); the brain's version 2 declared (SPEC-BRAIN-2.md)"]),
    ("Running", "var(--s4)", [
        "The islands' first segments on the new route (from the next dispatch)"]),
    ("Next", "var(--s3)", [
        "Taking the house: the guard first, then the pillbox through the gate",
        "A selector for corners that measures the nets: N4 now measures the route (every net laps 72.5 s)",
        "U2's rest: senses parity on the same arenas; a champion that fights in the game",
        "U3 the rules' parity (wall contact halves speed in crucible)",
        "U4's rest: crucible writes TCNET2; U5 the election from the two yardsticks' scatter; U6 one line",
        "The reward in the game: a worth ledger, vesting, a city's own win rate"]),
    ("Paul's", "var(--s2)", [
        "P1 to P3 into training (crucible/gauntlet)",
        "A NEAR home of its own (71 inputs)",
        "g37's nightly read for treadcore-33 (4 December)"]),
]


def fig_roadmap(D, pf):
    cols = []
    for title, col, items in ROADMAP:
        lis = "".join('<li>%s</li>' % e(x) for x in items)
        cols.append('<div class="rm-col"><div class="rm-head"><i class="sw" style="background:%s"></i>%s <span class="rm-n">%d</span></div><ul>%s</ul></div>' % (
            col, e(title), len(items), lis))
    style = """<style>
.rm { display: grid; grid-template-columns: repeat(auto-fit, minmax(13em, 1fr)); gap: 14px; margin: 0.6em 0; }
.rm-col { border-top: 3px solid var(--line); padding-top: 8px; min-width: 0; }
.rm-head { font: 600 15px var(--cond); color: var(--ink); display: flex; align-items: center; gap: 8px; }
.rm-n { color: var(--dim); font-weight: 400; }
.rm ul { margin: 6px 0 0; padding-left: 1.1em; font: 14px/1.45 var(--cond); color: var(--ink); }
.rm li { margin: 0 0 5px; }
</style>"""
    return '<div class="plf">%s%s<div class="rm">%s</div></div>' % (pf.STYLE, style, "".join(cols))


def draw(D, out):
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    open(os.path.join(out, "fig-walls.html"), "w").write(fig_walls(D, pf))
    open(os.path.join(out, "fig-roadmap.html"), "w").write(fig_roadmap(D, pf))


def main(a):
    if len(a) == 2 and a[0] == "--redraw":
        draw(json.load(open(os.path.join(a[1], "data.json"))), a[1])
        return
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    os.makedirs(a[1], exist_ok=True)
    D = gather(os.path.expanduser(a[0]))
    json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
    draw(D, a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
