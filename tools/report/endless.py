#!/usr/bin/env python3
"""endless.py QUEUE OUT -- the numbers and figures of *The Endless Siege* (docs/endless-lab-report.md).

Reads the trials of the treadcore branch crates-endless (QUEUE/archive/trials/NNNN): P5 the endless siege before the
endless learner's rise (0021) and with it (0022); and the crate counts of eight naval matches (treadcore-brain's
ignored `crate_count`, copied into CRATES below from its output). Writes OUT/data.json and the figures:

    fig-loop.html     the endless file's loop: take, the next rises with its guard, fall and rise, mend
    fig-takes.html    each generation's pillboxes taken on P5 in 8 runs, before the rise and with it
    fig-crates.html   each match's crates: dropped, taken by the fallen's side and by the other, shells moved

    python3 tools/report/endless.py ~/code/treadcore/build/queue/grove docs/endless
    python3 tools/report/endless.py --redraw docs/endless
"""
import html
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE, AFTER = "0021", "0022"
# crate_count (treadcore crates-endless d8260ad: naval, 16 seats in 3 teams, 3 respawns, 8 minutes), seeds 0 to 7.
CRATES = [  # kills, dropped, shells dropped, taken, taken by the fallen's side, shells taken, ore taken
    (33, 22, 339, 24, 22, 166, 0), (38, 29, 532, 27, 21, 171, 0), (30, 22, 379, 32, 31, 270, 8), (30, 22, 377, 28, 25, 249, 0),
    (28, 18, 327, 18, 13, 97, 0), (29, 23, 462, 36, 28, 198, 8), (32, 20, 363, 19, 10, 121, 0), (39, 27, 505, 28, 24, 278, 4)]


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def e(s):
    return html.escape(str(s), quote=True)


def gather(q):
    gt = load_mod("gen_trial", os.path.join(HERE, "gen_trial.py"))
    mt, _ = gt.mods()
    D = {"trials": {}, "gens": None, "crates": [dict(zip(("kills", "dropped", "shells_dropped", "taken", "own", "shells_taken", "ore_taken"), r)) for r in CRATES]}
    for w in (BEFORE, AFTER):
        base = os.path.join(q, "archive", "trials", w)
        info = json.load(open(os.path.join(base, "trial.json")))
        D["gens"] = [{"id": g["id"][:5], "age": g["age"]} for g in info["gens"]]
        tr = mt.Trace(os.path.join(base, "t-p5-the-endless-siege.bin"))
        rows = []
        for c in range(tr.nc):
            last = [tr.at(c, d, tr.champs[c]["lasted"][d] - 1) for d in range(tr.nd)]
            rows.append({"stages": [int(r[21]) for r in last], "takes": [int(r[39]) for r in last],
                         "lasted": [round(tr.champs[c]["lasted"][d] * tr.dt) for d in range(tr.nd)]})
        D["trials"][w] = rows
    return D


def fig_takes(D, pf):
    """Each generation's pillboxes taken in its 8 runs of P5 (the house and the endless ones after it): before the
    rise (hollow) and with it (filled)."""
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    t = {w: [{"n": sum(r["takes"])} for r in D["trials"][w]] for w in (BEFORE, AFTER)}
    top = max(4, max(x["n"] for w in t for x in t[w]))
    top = 2 * ((top + 1) // 2)
    svg = hm.dumbbell(D, pf, t, "P5: pillboxes taken in 8 runs of 300 s", BEFORE, AFTER,
                      lambda r: r["n"], top, "taken", "before the rise", "with it")
    key = pf.legend([("var(--s2)", "a fallen learner's run ends (trial %s)" % BEFORE), ("var(--s1)", "it rises at its depot and mends first (trial %s)" % AFTER)])
    return '<div class="plf">%s%s<div style="max-width:600px">%s</div></div>' % (pf.STYLE.replace("min-width: 640px", "min-width: 0"), key, svg)


def fig_crates(D, pf):
    """Each of the eight matches: the crates dropped and the takes, split by whose side took (the fallen's own, or
    another's), as horizontal bars; the shells moved written at the right."""
    L, R, T, RH, W = 70, 150, 30, 30, 860
    rows = D["crates"]
    top = max(max(r["dropped"], r["taken"]) for r in rows)
    top = 10 * (top // 10 + 1)
    H = T + RH * len(rows) + 40
    sx = lambda v: L + (W - L - R) * v / top
    o = ['<text x="%d" y="16" class="lab">each match: crates dropped (above) and takes (below: the fallen\'s own side, then another)</text>' % L]
    for v in range(0, top + 1, 10):
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="%s"/>' % (sx(v), T - 4, sx(v), T + RH * len(rows), "zero" if v == 0 else "grid"))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d</text>' % (sx(v), T + RH * len(rows) + 16, v))
    for i, r in enumerate(rows):
        y = T + RH * i + 4
        o.append('<text x="%d" y="%d" text-anchor="end">seed %d</text>' % (L - 10, y + 15, i))
        o.append('<g class="mk"><title>%s</title>' % e("seed %d: %d kills, %d crates (%d shells), %d takes (%d by the fallen's side), %d shells taken" % (
            i, r["kills"], r["dropped"], r["shells_dropped"], r["taken"], r["own"], r["shells_taken"])))
        o.append('<rect x="%d" y="%d" width="%.1f" height="9" rx="2" style="fill:var(--s4)"/>' % (L, y, sx(r["dropped"]) - L))
        o.append('<rect x="%d" y="%d" width="%.1f" height="9" rx="2" style="fill:var(--s1)"/>' % (L, y + 12, sx(r["own"]) - L))
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="9" rx="2" style="fill:var(--s2)"/>' % (sx(r["own"]) + 1, y + 12, max(0.0, sx(r["taken"]) - sx(r["own"]) - 1)))
        o.append('<rect x="%d" y="%d" width="%d" height="%d" class="hit"/></g>' % (L, y - 2, W - L - R, RH))
        o.append('<text x="%d" y="%d" class="tick">%d shells moved</text>' % (W - R + 10, y + 15, r["shells_taken"]))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Crates dropped and taken in eight matches">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s4)", "crates dropped"), ("var(--s1)", "taken by the fallen tank's own side"), ("var(--s2)", "taken by another side")])
    return '<div class="plf">%s%s<div class="scroll">%s</div></div>' % (pf.STYLE, key, svg)


def fig_loop(D, pf):
    """The endless file's loop, drawn as stations on a ring: the stages, the take, the next rising with its guard,
    the crates, a fall and the rise at the depot, mending."""
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    W, H = 900, 380
    o = [hm.DEFS]
    o.append(hm.box(20, 140, 170, 86, "The stages", ["arm, deliver, take", "the house (P4's)"]))
    o.append(hm.box(250, 30, 190, 96, "Take the target", ["it stays the learner's", "and pays take_pay (2)"], "box-on"))
    o.append(hm.box(520, 30, 220, 96, "The next rises", ["the other side's, at the next", "[[site]], its guard beside it"]))
    o.append(hm.box(520, 250, 220, 106, "A tank falls", ["its crate lies where it fell", "(DROPS: shells, and ore)"], "box-warn"))
    o.append(hm.box(250, 250, 190, 106, "Rise, and mend", ["the learner rises at its depot;", "under 40% armour it mends", "there to 90% first"]))
    o.append(hm.box(760, 140, 130, 86, "Crates", ["taken in passing", "each shell paid"]))
    o.append('<path d="M190,170 C220,170 220,90 248,90" class="arr"/>')
    o.append('<path d="M440,78 L518,78" class="arr-on"/>')
    o.append('<path d="M630,126 L630,248" class="arr"/>')
    o.append('<path d="M518,300 L442,300" class="arr"/>')
    o.append('<path d="M345,248 L345,128" class="arr-on"/>')
    o.append('<path d="M740,300 C800,300 825,260 825,228" class="arr"/>')
    o.append('<text x="372" y="196" class="t-s">and on, to the run\'s end</text>')
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The endless loop: take, the next rises, a fall leaves a crate, rise and mend, take again">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def draw(D, out):
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    for name, f in (("fig-loop", fig_loop), ("fig-takes", fig_takes), ("fig-crates", fig_crates)):
        open(os.path.join(out, name + ".html"), "w").write(f(D, pf))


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
