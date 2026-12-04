#!/usr/bin/env python3
"""ready.py QUEUE OUT -- the numbers and figures of *Ready before the Fight* (docs/ready-lab-report.md).

Reads the trials gen_trial.py made on 3 December of the treadcore branch crucible-ready, twelve generations of the
maze home (--home crucible-world-hybrid-forest-nav), 8 runs a map, the same seed (QUEUE/archive/trials/NNNN):
P3 the empty gun and P4 the siege (180 s) with READY off (0023), its first form (0024), its second (0027) and as
built (0028); P5 the endless siege (300 s) off (0025), the second form (0026) and as built (0029); and trial 0018,
the trace that showed why no generation took P3's house. Writes OUT/data.json and the figures:

    fig-lives.html    M0082's run 0 on P3 from its delivery to the end: its armour and the castle's, READY off and on
    fig-rule.html     the rule, as crucible steps it: going for a standing pillbox, out of a fight, low -> home
    fig-forms.html    the three maps under each form of the rule: off, the first, the second, as built
    fig-gens.html     each generation's runs of 8 that took P3's house, off and as built

    python3 tools/report/ready.py ~/code/treadcore/build/queue/grove docs/ready
    python3 tools/report/ready.py --redraw docs/ready
"""
import html
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# The trials: (number, maps, the form of the rule).
TRIALS = [("0023", ("p3-the-empty-gun", "p4-the-siege"), "off"), ("0024", ("p3-the-empty-gun", "p4-the-siege"), "first"),
          ("0027", ("p3-the-empty-gun", "p4-the-siege"), "second"), ("0028", ("p3-the-empty-gun", "p4-the-siege"), "built"),
          ("0025", ("p5-the-endless-siege",), "off"), ("0026", ("p5-the-endless-siege",), "second"),
          ("0029", ("p5-the-endless-siege",), "built")]
NST = {"p3-the-empty-gun": 4, "p4-the-siege": 3, "p5-the-endless-siege": 3}
FORMS = [("off", "READY off"), ("first", "home whenever low"), ("second", "+ never from a fight"), ("built", "+ only while the pillbox stands")]
LIVES = ("0023", "0028", 10, 0)   # off, built; generation 10 (M0082), run 0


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
    base = os.path.join(q, "archive", "trials")
    D = {"trials": {}, "gens": None, "lives": {}}
    for w, maps, form in TRIALS:
        info = json.load(open(os.path.join(base, w, "trial.json")))
        D["gens"] = [{"id": g["id"][:5], "age": g["age"]} for g in info["gens"]]
        T = {"form": form, "host": info["host"], "flags": info["flags"].split()[-1], "maps": {}}
        for m in maps:
            tr = mt.Trace(os.path.join(base, w, "t-%s.bin" % m))
            rows = []
            for c in range(tr.nc):
                last = [tr.at(c, d, tr.champs[c]["lasted"][d] - 1) for d in range(tr.nd)]
                st = [int(r[21]) for r in last]
                rows.append({"stages": st, "took": sum(s >= NST[m] for s in st),
                             "takes": sum(int(r[39]) for r in last) if tr.trec >= 40 else 0,
                             "lasted": [round(tr.champs[c]["lasted"][d] * tr.dt, 1) for d in range(tr.nd)]})
            T["maps"][m] = rows
        D["trials"][w] = T
    # The two lives: M0082's run 0 on P3, from 5 s before its delivery to its end, every half second.
    for w in LIVES[:2]:
        tr = mt.Trace(os.path.join(base, w, "t-p3-the-empty-gun.bin"))
        c, d = LIVES[2], LIVES[3]
        L = tr.champs[c]["lasted"][d]
        wd = tr.nin + tr.nout
        mind = tr.champs[c]["mind"]
        t3 = next(t for t in range(L) if int(tr.at(c, d, t)[21]) >= 3)
        pts = []
        for t in range(max(0, t3 - 50), L, 5):
            s = tr.at(c, d, t)
            o = (d * tr.steps + t) * wd
            pts.append([round(t * tr.dt, 1), round(max(s[3], 0.0)), round(max(s[10], 0.0)), round(mind[o + 53] * 24), round(max(s[14], 0.0)), int(s[21])])
        D["lives"][w] = {"delivered": round(t3 * tr.dt, 1), "lasted": round(L * tr.dt, 1), "pts": pts}
    return D


def took(D, w, m):
    return sum(r["took"] for r in D["trials"][w]["maps"][m])


def takes(D, w, m):
    return sum(r["takes"] for r in D["trials"][w]["maps"][m])


# ---- the figures -------------------------------------------------------------------------------------------------

def fig_lives(D, pf, hm):
    """Two panels, one y-scale: the learner's armour (blue) and the castle's (orange) from 5 s before the delivery to
    the run's end, READY off and as built; the falls, the trips home and the take marked."""
    W, PH, L, R, T, GAP = 900, 200, 56, 24, 40, 56
    t0 = min(p[0] for w in LIVES[:2] for p in D["lives"][w]["pts"])
    t1 = 180.0
    sx = lambda t: L + (W - L - R) * (t - t0) / (t1 - t0)
    o = []
    for k, (w, name) in enumerate(((LIVES[0], "READY off (trial %s)" % LIVES[0]), (LIVES[1], "READY as built (trial %s)" % LIVES[1]))):
        top = T + k * (PH + GAP)
        sy = lambda v, top=top: top + PH - PH * v / 100.0
        lv = D["lives"][w]
        o.append('<text x="%d" y="%d" class="lab">%s</text>' % (L, top - 12, e(name)))
        for v in (0, 50, 100):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (L, sy(v), W - R, sy(v), "zero" if v == 0 else "grid"))
            o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%d</text>' % (L - 8, sy(v) + 4, v))
        for t in range(int(t0 // 10 * 10 + 10), int(t1) + 1, 10):
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d s</text>' % (sx(t), top + PH + 16, t))
        pts = lv["pts"]
        ended = lv["lasted"] < t1 - 1 and not any(p[5] >= 4 for p in pts)
        for idx, var, dash in ((1, "--s1", ""), (2, "--s2", ";stroke-dasharray:6 4")):
            # The learner's line drops to 0 where it fell and starts again at its depot (its armour back to 100);
            # the castle's is dashed, drawn over it, so the two at 100 are both seen.
            seg, segs = [], []
            for i, p in enumerate(pts):
                if seg and idx == 1 and p[1] > pts[i - 1][1] + 40:
                    seg.append("%.1f,%.1f" % (sx(pts[i - 1][0]), sy(0)))
                    segs.append(seg)
                    seg = []
                seg.append("%.1f,%.1f" % (sx(p[0]), sy(p[idx])))
            if idx == 1 and ended:
                seg.append("%.1f,%.1f" % (sx(lv["lasted"]), sy(0)))
            segs.append(seg)
            for s in segs:
                o.append('<polyline points="%s" style="fill:none;stroke:var(%s);stroke-width:2;stroke-linejoin:round%s"/>' % (" ".join(s), var, dash))
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--dim);stroke-dasharray:3 3"/>' % (sx(lv["delivered"]), top, sx(lv["delivered"]), top + PH))
        o.append('<text x="%.1f" y="%.1f" class="tick">delivered, %d armour</text>' % (sx(lv["delivered"]) + 5, sy(0) - 8, next(p[1] for p in pts if p[0] >= lv["delivered"])))
        # Events: each fall (armour to 0), each take (the stage past 3).
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            if b[1] > a[1] + 40:
                o.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="5" style="fill:var(--tile);stroke:var(--s1);stroke-width:2"/></g>' % (
                    e("%.0f s: the learner falls; it rises at its depot with %d shells" % (a[0], b[3])), sx(a[0]), sy(0)))
            if b[5] > a[5] and b[5] >= 4:
                o.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="6" class="pt" style="fill:var(--s3)"/></g>' % (e("%.0f s: the house taken" % b[0]), sx(b[0]), sy(100)))
                o.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="end">the house taken, %.0f s</text>' % (sx(b[0]) + 4, sy(100) + 20, b[0]))
        if ended:
            o.append('<text x="%.1f" y="%.1f" class="tick">falls again: the run ends, %.0f s</text>' % (sx(lv["lasted"]) + 6, sy(0) - 8, lv["lasted"]))
        # The hover layer: a column every half second, both armours and the shells.
        step = (sx(pts[1][0]) - sx(pts[0][0])) if len(pts) > 1 else 4
        for p in pts:
            o.append('<g class="mk"><title>%s</title><rect x="%.1f" y="%d" width="%.1f" height="%d" class="hit"/></g>' % (
                e("%.1f s: the learner %d armour, %d shells; the castle %d; the house's pillbox %d" % (p[0], p[1], p[3], p[2], p[4])), sx(p[0]) - step / 2, top, step, PH))
    H = T + 2 * PH + GAP + 26
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="M0082 on P3: the learner and the castle, armour over time, READY off and on">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s1)", "the learner's armour"), ("var(--s2)", "the castle's armour"), ("var(--s3)", "the house taken")])
    return hm.frame(pf, svg, key)


def fig_rule(D, pf, hm):
    """The rule each step, in crucible (and OneNetBrain's ready_goal): four questions, then the route's goal."""
    W, H = 900, 400
    o = [hm.DEFS]
    o.append(hm.box(20, 20, 250, 92, "Going for a pillbox?", ["a take or destroy stage, or an", "endless file's next; it stands"]))
    o.append(hm.box(330, 20, 250, 92, "In a fight?", ["the guard alive, in the gun's", "reach, seen, in a clear line"]))
    o.append(hm.box(640, 20, 240, 92, "Low?", ["the living guard's one shell", "would end it (armour <= 45),", "or 4 shells or fewer"]))
    o.append(hm.box(640, 170, 240, 92, "Home first", ["the route goes to its depot:", "4 armour a half second,", "a shell a second (two with stock)"], "box-on"))
    o.append(hm.box(330, 170, 250, 92, "Ready?", ["90% of its armour (while the", "guard lives) and a full gun, 24"]))
    o.append(hm.box(20, 170, 250, 92, "To the pillbox", ["the rules' errand, as before;", "the guard first (GUARD_FIRST)"], "box-ok"))
    o.append('<path d="M270,66 L328,66" class="arr"/><text x="282" y="58" class="t-s">yes</text>')
    o.append('<path d="M580,66 L638,66" class="arr"/><text x="592" y="58" class="t-s">no</text>')
    o.append('<path d="M760,112 L760,168" class="arr-on"/><text x="768" y="146" class="t-s">yes</text>')
    o.append('<path d="M638,216 L582,216" class="arr"/><text x="610" y="236" class="t-s" text-anchor="middle">until</text>')
    o.append('<path d="M328,216 L272,216" class="arr"/><text x="286" y="208" class="t-s">yes</text>')
    o.append('<path d="M455,112 C455,152 145,148 145,168" class="arr"/><text x="300" y="132" class="t-s" text-anchor="middle">yes: it stays in the fight</text>')
    o.append('<path d="M70,112 L70,168" class="arr"/><text x="78" y="146" class="t-s">no: as before</text>')
    o.append('<path d="M690,112 C690,160 240,150 228,168" class="arr"/><text x="672" y="146" class="t-s" text-anchor="end">no</text>')
    o.append(hm.box(20, 300, 860, 82, "Why each question is there", [
        "in a fight:  the first form turned home at the castle's first shell, before it fired back  (P4: 15 runs to 0)",
        "it stands:   the second went home from rubble it had made, with 4 shells, before driving onto it  (P4: 15 to 12)",
        ], "box-warn", mono=(0, 1)))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The READY rule: going for a standing pillbox, not in a fight, low: home until ready">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_forms(D, pf, hm):
    """Small multiples, each its own scale: the house on P3 and P4 (runs of 96) and P5's pillboxes, under each form."""
    by = {}
    for w, maps, form in TRIALS:
        for m in maps:
            by[(m, form)] = (takes(D, w, m) if m.startswith("p5") else took(D, w, m), w)
    panels = [("p3-the-empty-gun", "P3, the empty gun: runs that took the house", 96),
              ("p4-the-siege", "P4, the siege: runs that took the house", 96),
              ("p5-the-endless-siege", "P5, the endless siege: pillboxes taken", 80)]
    PW, L, RH, T = 290, 150, 26, 34
    o = []
    for k, (m, title, top) in enumerate(panels):
        x0 = k * (PW + 16)
        sx = lambda v, x0=x0: x0 + L + (PW - L - 30) * v / top
        o.append('<text x="%d" y="16" class="lab">%s</text>' % (x0, e(title)))
        for i, (form, name) in enumerate(FORMS):
            y = T + RH * i
            o.append('<text x="%d" y="%d" text-anchor="end">%s</text>' % (x0 + L - 8, y + 13, e(name)))
            if (m, form) not in by:
                o.append('<text x="%d" y="%d" class="tick">not run</text>' % (x0 + L + 4, y + 13))
                continue
            v, w = by[(m, form)]
            col = "var(--s1)" if form == "built" else ("var(--same)" if form == "off" else "var(--s2)")
            o.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%.1f" height="14" rx="3" style="fill:%s"/>' % (
                e("%s, %s: %d (trial %s)" % (title.split(":")[0], name, v, w)), x0 + L, y + 2, max(sx(v) - x0 - L, 1.5), col))
            o.append('<rect x="%d" y="%d" width="%d" height="%d" class="hit"/></g>' % (x0 + L, y - 2, PW - L - 10, RH))
            o.append('<text x="%.1f" y="%d" class="tick">%d</text>' % (sx(v) + 5, y + 13, v))
    W = 3 * PW + 32
    H = T + RH * len(FORMS) + 10
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The three maps under each form of the rule">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--same)", "READY off"), ("var(--s2)", "a form that was not kept"), ("var(--s1)", "as built")])
    return hm.frame(pf, svg, key)


def fig_gens(D, pf, hm):
    rows = {w: D["trials"][w]["maps"]["p3-the-empty-gun"] for w in ("0023", "0028")}
    svg = hm.dumbbell(D, pf, rows, "P3, the empty gun: runs of 8 that took the house", "0023", "0028", lambda r: r["took"], 8, "", "READY off", "as built")
    key = pf.legend([("var(--s2)", "READY off (trial 0023)"), ("var(--s1)", "as built (trial 0028)")])
    return '<div class="plf">%s%s<div style="max-width:600px">%s</div></div>' % (pf.STYLE.replace("min-width: 640px", "min-width: 0") + hm.DIAG, key, svg)


def draw(D, out):
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    for name, f in (("fig-lives", fig_lives), ("fig-rule", fig_rule), ("fig-forms", fig_forms), ("fig-gens", fig_gens)):
        open(os.path.join(out, name + ".html"), "w").write(f(D, pf, hm))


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
