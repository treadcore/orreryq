#!/usr/bin/env python3
"""house.py QUEUE OUT -- the numbers and figures of *Taking the House* (docs/house-lab-report.md).

Reads the trials gen_trial.py made on 3 December (QUEUE/archive/trials/NNNN) of the treadcore branch crucible-ammo:
P3 and P4 with the crates, the smelter and the guard first (0010), the same with the gate's first watchdog (0011)
and with it narrowed to the net's own spin (0012, its traces byte for byte 0011's), and P4 with the narrowed watchdog
and the guard off (0013); the two gauntlet A/B reads against main (the scratchpad's g-a/g-b, copied
to OUT/gauntlet-*.txt); and the version change's record (QUEUE/plan/version-change.json). Writes OUT/data.json and
the figures:

    fig-plan.html       where this stands in the whole plan: done, running, next, Paul's
    fig-watchdog.html   the gate and its watchdog, as crucible steps it
    fig-version.html    the version change, stage by stage, with who must be available at each
    fig-house.html      each generation on P3 (stages of 4) and P4 (runs of 8 that took the house), before and after
    fig-stuck.html      seconds pressed on a wall in a 180 s P4 run, before and after the watchdog

    python3 tools/report/house.py ~/code/treadcore/build/queue/grove docs/house
    python3 tools/report/house.py --redraw docs/house
"""
import html
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRIALS = {"0010": "crates, smelter, guard first", "0011": "+ the first watchdog", "0018": "+ the watchdog as merged",
          "0020": "the watchdog as merged, the guard off"}
FINAL, GUARD_OFF = "0018", "0020"
# T3 (take the ground and hold it), the two newest generations, 8 runs each, through the watchdog's forms.
T3 = {"0015": "no watchdog", "0014": "the narrowed watchdog", "0017": "armed by speed", "0019": "armed by 2 tiles driven (merged)"}


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def e(s):
    return html.escape(str(s), quote=True)


def gather(q, out):
    gt = load_mod("gen_trial", os.path.join(HERE, "gen_trial.py"))
    mt, _ = gt.mods()
    base = os.path.join(q, "archive", "trials")
    D = {"trials": {}, "gens": None}
    for w, label in TRIALS.items():
        if not os.path.exists(os.path.join(base, w, "trial.json")):
            continue
        info = json.load(open(os.path.join(base, w, "trial.json")))
        D["gens"] = D["gens"] or [{"id": g["id"][:5], "age": g["age"]} for g in info["gens"]]
        T = {"label": label, "crucible": info.get("crucible", ""), "host": info["host"], "maps": {}}
        for name in info["maps"]:
            tr = mt.Trace(os.path.join(base, w, "t-%s.bin" % name))
            n_st = len(gt.camp_stages(gt.map_path(mt, name)))
            wl = gt.walls_of(tr)
            rows = []
            for c in range(tr.nc):
                last = [tr.at(c, d, tr.champs[c]["lasted"][d] - 1) for d in range(tr.nd)]
                st = [int(r[21]) for r in last]
                rows.append({"stages": st, "of": n_st, "took": sum(1 for x in st if x >= n_st),
                             "pay": round(sum((r[21] - int(r[21])) * 1000 for r in last) / tr.nd, 2),
                             "castle_down": sum(1 for r in last if r[10] <= 0), "stuck": round(wl[c]["stuck_s"], 1)})
            T["maps"][name] = rows
        D["trials"][w] = T
    D["t3"] = {}
    for w, label in T3.items():
        if os.path.exists(os.path.join(base, w, "trial.json")):
            info = json.load(open(os.path.join(base, w, "trial.json")))
            tr = mt.Trace(os.path.join(base, w, "t-t3-build-a-base.bin"))
            D["t3"][w] = {"label": label, "held": {g["id"][:5]: sum(1 for v in tr.champs[c]["outcome"] if v == 1) for c, g in enumerate(info["gens"])}, "of": tr.nd}
    D["gauntlet"] = {}
    for k in ("guard", "first", "narrowed", "merged"):
        a, b = os.path.join(out, "gauntlet-%s-a.txt" % k), os.path.join(out, "gauntlet-%s-b.txt" % k)
        if os.path.exists(a) and os.path.exists(b):
            D["gauntlet"][k] = gauntlet_pair(a, b)
    D["version"] = json.load(open(os.path.join(q, "plan", "version-change.json"))) if os.path.exists(os.path.join(q, "plan", "version-change.json")) else None
    return D


def gauntlet_pair(a, b):
    """Each file's share on main (a) and on the branch (b), and the mean line each wrote."""
    def read(p):
        rows, mean = {}, None
        for line in open(p).read().splitlines():
            if line.startswith("# gauntlet"):
                mean = line
                continue
            f = line.split("\t")
            if len(f) >= 10 and f[0] != "item":
                rows[f[0]] = (float(f[4]), float(f[5]))
        return rows, mean
    ra, ma = read(a)
    rb, mb = read(b)
    files = [{"file": k, "main": ra[k][0], "branch": rb[k][0], "se": ra[k][1] + rb[k][1]} for k in sorted(ra) if k in rb]
    return {"files": files, "worse": sum(1 for f in files if f["branch"] - f["main"] < -2 * f["se"]), "mean_main": ma, "mean_branch": mb}


# ---- the figures -------------------------------------------------------------------------------------------------

def frame(pf, svg, key=""):
    return '<div class="plf">%s%s<div class="scroll">%s</div></div>' % (pf.STYLE + DIAG, key, svg)


DIAG = """<style>
.plf .box { fill: var(--tile); stroke: var(--line); stroke-width: 1.5; }
.plf .box-on { fill: var(--tile); stroke: var(--s1); stroke-width: 2.5; }
.plf .box-warn { fill: var(--tile); stroke: var(--s2); stroke-width: 2.5; }
.plf .box-ok { fill: var(--tile); stroke: var(--s3); stroke-width: 2.5; }
.plf .arr { stroke: var(--dim); stroke-width: 1.6; fill: none; marker-end: url(#hd); }
.plf .arr-on { stroke: var(--s1); stroke-width: 2; fill: none; marker-end: url(#hd1); }
.plf .t-h { font-size: 14px; font-weight: 600; }
.plf .t-s { font-size: 12px; fill: var(--dim); }
.plf .t-v { font-family: var(--mono); font-size: 12px; }
</style>"""
DEFS = ('<defs><marker id="hd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" style="fill:var(--dim)"/></marker>'
        '<marker id="hd1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" style="fill:var(--s1)"/></marker></defs>')


def box(x, y, w, h, head, lines=(), cls="box", mono=()):
    out = ['<rect x="%d" y="%d" width="%d" height="%d" rx="6" class="%s"/>' % (x, y, w, h, cls),
           '<text x="%d" y="%d" class="t-h">%s</text>' % (x + 12, y + 22, e(head))]
    for i, l in enumerate(lines):
        out.append('<text x="%d" y="%d" class="%s"%s>%s</text>' % (x + 12, y + 42 + 17 * i, "t-v" if i in mono else "t-s", ' xml:space="preserve" style="white-space:pre"' if i in mono else "", e(l)))
    return "".join(out)


def fig_watchdog(D, pf):
    """The gate and its watchdog, a step of crucible's (0.1 s): the rules answer, the net corrects them through its
    gate, and the watchdog shuts the gate when the corrected turn has spun the tank on the spot for 1.5 s."""
    W, H = 900, 410
    o = [DEFS]
    o.append(box(20, 30, 200, 92, "The rules", ["the script's turn, speed, fire", "(the yardstick's own tank)"]))
    o.append(box(20, 160, 200, 92, "The net", ["71 senses in, 6 out:", "a correction, and its gate"]))
    o.append(box(300, 95, 230, 92, "The gate (out[3] > 0)", ["open: rules + the net's correction", "shut: the rules alone"], "box-on"))
    o.append(box(620, 95, 250, 92, "The driver", ["turn x pi = the heading error;", "past 2 rad it pivots where it stands"]))
    o.append('<path d="M220,76 C260,76 260,125 298,125" class="arr"/>')
    o.append('<path d="M220,206 C260,206 260,158 298,158" class="arr"/>')
    o.append('<path d="M530,141 L618,141" class="arr-on"/>')
    o.append(box(20, 270, 850, 122, "The watchdog (ANTI_SPIN, in crucible and in treadcore-brain alike), each step of 0.1 s", [
        "counts:  gate open, the rules want way (speed > SPIN_GO 0.3), their own turn would not pivot (|turn| <= 0.6),",
        "         the net's corrected turn > SPIN_TURN 0.6, the tank under SPIN_V 1 tile/s  ->  spin_t += 0.1 s",
        "spin_t reaches SPIN_S 1.5 s  ->  the gate is held shut SPIN_HOLD_S 2 s; the rules alone drive the tank out",
        "any other step               ->  spin_t = 0          ANTI_SPIN=0: as before",
        ], "box-warn", mono=(0, 1, 2, 3)))
    o.append('<path d="M415,268 L415,190" class="arr"/>')
    o.append('<text x="425" y="236" class="t-s">holds it shut</text>')
    o.append('<path d="M745,189 C745,230 700,250 700,268" class="arr"/>')
    o.append('<text x="752" y="236" class="t-s">speed, turn</text>')
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The rules and the net feed the gate; the gate feeds the driver; the watchdog reads the driver and holds the gate shut">%s</svg>' % (W, H, "".join(o))
    return frame(pf, svg)


VSTAGES = [
    ("wait", "(need=COMMIT) the islands train on until the commit is on origin/main", "a person: the merge"),
    ("drain", "the islands finish the segment in hand; queued ones leave the queue, none added", "the GPU islands: on, busy"),
    ("elect", "the window's best is elected: the old version's last generation (or the newest milestone stands)", "the Mac: the planner's passes"),
    ("switch", "treadcore's checkout to origin/main; plan.json's crucible keys set (near=1)", "the Mac"),
    ("build", "each island compiles the new crucible in its new home, plays 2 generations and 8 runs of every gauntlet file", "each GPU island: on, idle"),
    ("done", "the islands train again in the new home, from the parent's population widened", "every GPU island"),
]


def fig_version(D, pf):
    """The version change's five stages, left to right, what each does and who must be there for it; under them, the
    record of the live one (plan/version-change.json) when there is one."""
    W = 900
    v = D.get("version") or {}
    log = v.get("log") or []
    H = 260 + (24 * min(len(log), 8) + 30 if log else 0)
    o = [DEFS]
    bw, gap, x0 = 134, 15, 8
    reached = [s for s, _, _ in VSTAGES].index(v["stage"]) if v.get("stage") in [s for s, _, _ in VSTAGES] else -1
    for i, (st, what, who) in enumerate(VSTAGES):
        x = x0 + i * (bw + gap)
        cls = "box-ok" if i < reached or v.get("stage") == "done" else ("box-on" if i == reached else "box")
        o.append('<rect x="%d" y="20" width="%d" height="200" rx="6" class="%s"/>' % (x, bw, cls))
        o.append('<text x="%d" y="44" class="t-h">%d. %s</text>' % (x + 10, i + 1, e(st)))
        words, line, rows = what.split(), "", []
        for w in words:
            if len(line) + len(w) > 19:
                rows.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        rows.append(line)
        for k, r in enumerate(rows[:8]):
            o.append('<text x="%d" y="%d" class="t-s">%s</text>' % (x + 10, 66 + 16 * k, e(r)))
        o.append('<line x1="%d" y1="186" x2="%d" y2="186" class="grid"/>' % (x + 8, x + bw - 8))
        who_rows, line = [], ""
        for w in who.split():
            if len(line) + len(w) > 16:
                who_rows.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        who_rows.append(line)
        for k, r in enumerate(who_rows[:2]):
            o.append('<text x="%d" y="%d" class="t-v" style="font-size:11px">%s</text>' % (x + 8, 201 + 13 * k, e(r)))
        if i < len(VSTAGES) - 1:
            o.append('<path d="M%d,120 L%d,120" class="arr"/>' % (x + bw + 2, x + bw + gap - 2))
    if log:
        y = 252
        o.append('<text x="14" y="%d" class="t-h">The live one: version %s, %s</text>' % (y, e(v.get("name")), e(v.get("stage"))))
        for t, text in log[-8:]:
            y += 24
            o.append('<text x="14" y="%d" class="t-v">%s</text><text x="64" y="%d" class="t-s">%s</text>' % (y, e(t[11:16]), y, e(text[:120])))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The version change: drain, elect, switch, build, done">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s3)", "passed"), ("var(--s1)", "under way"), ("var(--line)", "to come")]) if log else ""
    return frame(pf, svg, key)


def dumbbell(D, pf, rows, title, a_key, b_key, val, top, unit, label_a, label_b):
    L, R, T, RH, W = 120, 60, 34, 22, 430
    gens = D["gens"]
    Hh = T + RH * len(gens) + 40
    sx = lambda x: L + (W - L - R) * x / top
    o = ['<text x="%d" y="16" class="lab">%s</text>' % (L, e(title))]
    for k in range(0, int(top) + 1, max(1, int(top) // 4)):
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="%s"/>' % (sx(k), T - 6, sx(k), T + RH * len(gens), "zero" if k == 0 else "grid"))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d</text>' % (sx(k), T + RH * len(gens) + 16, k))
    for i, g in enumerate(gens):
        a, b = val(rows[a_key][i]), val(rows[b_key][i])
        y = T + RH * i + 8
        o.append('<text x="%d" y="%d" text-anchor="end">%s <tspan class="lab">%s</tspan></text>' % (L - 10, y + 4, e(g["id"]), e(g["age"])))
        o.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%d" height="%d" class="hit"/>' % (
            e("%s: %s %s, %s %s" % (g["id"], ("%.2f" % a).rstrip("0").rstrip("."), label_a, ("%.2f" % b).rstrip("0").rstrip("."), label_b)), L, y - 10, W - L - R, RH))
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--s1);stroke-width:2"/>' % (sx(a), y, sx(b), y))
        o.append('<circle cx="%.1f" cy="%d" r="5" style="fill:var(--tile);stroke:var(--s2);stroke-width:2"/>' % (sx(a), y))
        o.append('<circle cx="%.1f" cy="%d" r="5" class="pt" style="fill:var(--s1)"/></g>' % (sx(b), y))
    o.append('<text x="%d" y="%d" class="tick">%s</text>' % (W - R + 4, T + RH * len(gens) + 16, e(unit)))
    return '<svg viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg>' % (W, Hh, e(title), "".join(o))


def fig_house(D, pf):
    t = D["trials"]
    p3 = {w: t[w]["maps"]["p3-the-empty-gun"] for w in ("0010", FINAL)}
    p4 = {w: t[w]["maps"]["p4-the-siege"] for w in ("0010", FINAL)}
    left = dumbbell(D, pf, p3, "P3, the empty gun: stages reached, of 4 (mean of 8 runs)", "0010", FINAL,
                    lambda r: sum(r["stages"]) / len(r["stages"]), 4, "stages", "before", "with the watchdog")
    right = dumbbell(D, pf, p4, "P4, the siege: runs of 8 that took the house", "0010", FINAL,
                     lambda r: r["took"], 8, "runs", "before", "with the watchdog")
    key = pf.legend([("var(--s2)", "crates, smelter, guard first (trial 0010)"), ("var(--s1)", "+ the gate's watchdog (trial %s)" % FINAL)])
    return '<div class="plf">%s%s<div class="pair" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:18px">%s%s</div></div>' % (
        pf.STYLE.replace("min-width: 640px", "min-width: 0"), key, left, right)


def fig_stuck(D, pf):
    t = D["trials"]
    p4 = {w: t[w]["maps"]["p4-the-siege"] for w in ("0010", FINAL)}
    top = max(r["stuck"] for w in p4 for r in p4[w])
    top = 30 * (int(top) // 30 + 1)
    svg = dumbbell(D, pf, p4, "P4: seconds of a 180 s run pressed on a wall (within 1.15 tiles, under 1 tile/s)", "0010", FINAL,
                   lambda r: r["stuck"], top, "s", "before", "with the watchdog")
    key = pf.legend([("var(--s2)", "before (trial 0010)"), ("var(--s1)", "with the watchdog (%s)" % FINAL)])
    return frame(pf, svg.replace('viewBox="0 0 430', 'viewBox="0 0 430'), key)


def fig_guard(D, pf):
    """P4 with the watchdog, the guard off (0013) and on (0012): runs of 8 in which the castle's tank died, and in which
    the house was taken."""
    t = D["trials"]
    p4 = {w: t[w]["maps"]["p4-the-siege"] for w in (GUARD_OFF, FINAL)}
    left = dumbbell(D, pf, p4, "P4: runs of 8 in which the castle's tank died", GUARD_OFF, FINAL, lambda r: r["castle_down"], 8, "runs", "guard off", "guard first")
    right = dumbbell(D, pf, p4, "P4: runs of 8 that took the house", GUARD_OFF, FINAL, lambda r: r["took"], 8, "runs", "guard off", "guard first")
    key = pf.legend([("var(--s2)", "the guard off, R_GUARD_FIRST=0 (trial %s)" % GUARD_OFF), ("var(--s1)", "the guard first (trial %s)" % FINAL)])
    return '<div class="plf">%s%s<div class="pair" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:18px">%s%s</div></div>' % (
        pf.STYLE.replace("min-width: 640px", "min-width: 0"), key, left, right)


ROADMAP = [
    ("Done", "var(--s1)", [
        "Crates of shells ([[ammo]]), ammo_pay for each shell gained, smelt (ore into the depot's stock)",
        "GUARD_FIRST: a seen guard in reach is fought before the goal pillbox; the siege's houses 4 to 15 runs",
        "ANTI_SPIN, the gate's watchdog, in both: the empty gun's three stages in every run; the siege's house by 7 of 12",
        "The gauntlet: all 24 files at main's share; T3 caught twice, 8 of 8 as merged",
        "P3 given crates and the smelter; P4 the siege, built to be taken",
        "The version change in orrery (wait, drain, elect, switch, build, done) and the availability it says",
        "A NEAR home in the planner (71 inputs, begun from the maze's milestones widened)"]),
    ("Running", "var(--s4)", [
        "Version brain-2: waits for crucible-ammo on treadcore main (PR #1), then drains the islands, elects the old version's last generation, switches to the NEAR home, builds it on every island, and trains"]),
    ("Next", "var(--s3)", [
        "P3's fourth stage: from the depot through the gate to the house",
        "U2's rest: senses parity fixtures; a champion that fights in the game",
        "U3 the rules' parity (and whether a tank's shell may kill its own pillbox); U4's rest; U5 the scatter's election; U6 one line",
        "The reward in the game: a worth ledger, vesting, a city's win rate"]),
    ("Paul's", "var(--s2)", [
        "Merge treadcore PR #1 (crucible-ammo): brain-2 goes on by itself",
        "Turn on xinanjiang; the Raspberry Pis join from Machines, Join",
        "P1 to P4 into training (crucible/gauntlet)",
        "g37's nightly read for treadcore-33 (4 December)"]),
]


def fig_plan(D, pf):
    mid = load_mod("one_net_mid", os.path.join(HERE, "one_net_mid.py"))
    mid.ROADMAP = ROADMAP
    return mid.fig_roadmap(D, pf)


def draw(D, out):
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    figs = {"fig-plan": fig_plan, "fig-watchdog": fig_watchdog, "fig-version": fig_version}
    if "0010" in D["trials"] and FINAL in D["trials"]:
        figs.update({"fig-house": fig_house, "fig-stuck": fig_stuck})
    if GUARD_OFF in D["trials"] and FINAL in D["trials"]:
        figs["fig-guard"] = fig_guard
    for name, f in figs.items():
        open(os.path.join(out, name + ".html"), "w").write(f(D, pf))


def main(a):
    if len(a) == 2 and a[0] == "--redraw":
        draw(json.load(open(os.path.join(a[1], "data.json"))), a[1])
        return
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    os.makedirs(a[1], exist_ok=True)
    D = gather(os.path.expanduser(a[0]), a[1])
    json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
    draw(D, a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
