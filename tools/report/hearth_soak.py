#!/usr/bin/env python3
"""hearth_soak.py [DIR] -- every number of docs/hearth-soak-lab-report.md, from what the report keeps in DIR
(docs/hearth-soak by default). Reads nothing of the live queue and commands nothing.

    DIR/record.tsv        the cleaned record, ten minutes a line (`hearth-fit.py QUEUE --record F --out G`)
    DIR/fit-orrery.json   the figures the hold was using when the report was written (QUEUE/hearth/fit.json, 09:24)
    DIR/fit-now.json      the same fit made again to 13:15 (G above): the events it marked are in record.tsv

    writes DIR/soak.json  (every figure the report quotes) and DIR/curves.tsv (the 4-6 December window,
                          the room, the models' predictions and the walls' temperature, a line each ten minutes)

Paul, 6 December 2026: "we had a hot full tilt day, and went over the heat target. this should help us
calculate better specific heats and heat flow of the house. write a lab report, using an adjustment of the
heat capacity of the house. It looks like the thermal soak and reduced heat additions by lower wattage can be
used. Please provide example calcualtions of last nights time constant calculations and show the new orrery
values".

WHAT IS NEW HERE, AND WHY. The hold's figures (C 6.85 MJ/C, UA 63.65 W/C, P0 172 W, the sun 1,277 W an
index) come from a Kalman filter that is scored on its surprise ten minutes ahead. Ten minutes ahead the room
is mostly its air answering the last change of watts, so that score weighs the house's FAST part. The hold acts
on hours. So here the loss terms are kept exactly as the hold has them (UA, P0, the sun: the steady balance,
which the long record fixes well) and only the heat capacity is asked again, scored the way the hold uses it:
the room run forward from each hour, 1 to 12 hours, with the watts and the weather as they were. Two models
are asked:

    one store     C dT/dt = P + P0 + S sun - UA (T - To)                               (the hold's)
    two stores    Ca dTi/dt = P + P0 + S sun - UA (Ti - To) - H (Ti - Tm)                (the room)
                  Cm dTm/dt = H (Ti - Tm)                                                (the walls and floor)

The second is the "TiTm" model of Bacher and Madsen (2011): a heavy store inside the envelope that loses
nothing to the outside itself but takes heat from the room and gives it back. Its steady state is the first
one's (Ti = Tm = To + (P + P0 + S sun) / UA), so UA and P0 mean the same in both. A store in the envelope
(TiTe) was tried as well and collapses onto one store (its coupling runs to infinity), so it is reported and
not drawn. Every fit is made twice: on the whole record, and on the record before 08:00 on 5 December alone,
which is then made to predict the hot day, the night and the morning it never saw.

THE HAND CALCULATIONS come first in the document (soak.json "hand"): last night's time constant from two
points and from a straight line, the heat capacity from the night's slope and from the morning's, the energy
ledger of the night and of the morning, and the full-tilt night's steady balance. They need nothing but the
record and the hold's UA, P0 and sun.

    python3 tools/report/hearth_soak.py [docs/hearth-soak]       (about five minutes: the fits are a simplex search)
"""
import importlib.util
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)


def module(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = module("hearth_fit", os.path.join(TOOLS, "hearth-fit.py"))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(TOOLS), "docs", "hearth-soak")
B = 600
HOURS = list(range(1, 13))
# THE WALLS DO NOT WANDER BY THEMSELVES: their temperature follows from the room's history, so their own noise is
# kept tiny (0.03 C a day, as a standard deviation). Tied to the room's, as first written, it let the filter move
# 58 MJ/C of walls by 0.3 C in the hour after a window was shut, because the room's noise had run to its bound.
QM = 1e-8


def at(y, mo, d, h, mi):
    return int(time.mktime((y, mo, d, h, mi, 0, 0, 0, -1)))


# The stretches the report reads, local time (Pacific). Each is where the record says it is: full tilt from the
# hold's log (begun 20:08 on 4 December, ended 20:08 on 5 December); the rest from the room and the watts.
W = {
    "full_tilt": (at(2026, 12, 4, 20, 8), at(2026, 12, 5, 20, 8)),
    "ft_steady": (at(2026, 12, 4, 22, 30), at(2026, 12, 5, 6, 40)),     # full tilt's night: the room flat at 27.55
    "night": (at(2026, 12, 5, 20, 10), at(2026, 12, 6, 6, 50)),         # the hold sheds, the room falls to its lowest
    "clean_cool": (at(2026, 12, 5, 23, 10), at(2026, 12, 6, 2, 30)),    # the watts level at ~365 W: last night's tau
    "recovery": (at(2026, 12, 6, 6, 40), at(2026, 12, 6, 11, 40)),      # the lowest to the target
    "rising": (at(2026, 12, 6, 6, 40), at(2026, 12, 6, 9, 30)),         # the morning's climb, before the sun is much
    "plateau": (at(2026, 12, 6, 9, 0), at(2026, 12, 6, 10, 50)),        # the morning's level stretch
    "window": (at(2026, 12, 4, 19, 0), at(2026, 12, 6, 13, 20)),        # the pictures' span
}
CUT = at(2026, 12, 5, 8, 0)          # the training record's last start: its 12 hours end at 20:00, before the night
PRED_FROM = at(2026, 12, 5, 20, 25)  # the first line after full tilt's last machine was shed
TEST = (at(2026, 12, 5, 8, 0), at(2026, 12, 6, 1, 20))


# ---- the record -----------------------------------------------------------------------------------------------

def load(path):
    rows, mask = [], []
    for l in open(path):
        if l.startswith("#"):
            continue
        w = l.rstrip("\n").split("\t")
        rows.append({"t": int(w[0]), "room": float(w[1]) if w[1] else None, "To": float(w[2]) if w[2] else None,
                     "P": float(w[3]), "sun": float(w[4]), "why": None if w[5] in ("", "event") else w[5]})
        mask.append(w[5] == "event")
    return rows, mask


def span(rows, a, b):
    return [i for i, r in enumerate(rows) if a <= r["t"] < b]


def line(xs, ys):
    """Least squares y = a + b x: (a, b, standard error of b)."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    s2 = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys)) / max(1, n - 2)
    return a, b, math.sqrt(s2 / sxx)


# ---- two stores -----------------------------------------------------------------------------------------------

def matrix(p):
    Ca, Cm, H, Ua, Um = p["Ca"], p["Cm"], p["H"], p["Ua"], p.get("Um", 0.0)
    return [[-(H + Ua) / Ca, H / Ca], [H / Cm, -(H + Um) / Cm]]


def expm2(A, dt):
    """e^(A dt) for a 2x2 A with real distinct eigenvalues (any network of resistances and capacities has them),
    by Sylvester's formula."""
    a, b, c, d = A[0][0] * dt, A[0][1] * dt, A[1][0] * dt, A[1][1] * dt
    tr, det = a + d, a * d - b * c
    disc = math.sqrt(max(tr * tr / 4 - det, 1e-30))
    l1, l2 = tr / 2 + disc, tr / 2 - disc
    k1, k2 = math.exp(l1) / (l1 - l2), math.exp(l2) / (l2 - l1)
    return [[k1 * (a - l2) + k2 * (a - l1), (k1 + k2) * b], [(k1 + k2) * c, k1 * (d - l2) + k2 * (d - l1)]]


def settle2(p, phi, To):
    """Where the two stores settle for heat phi and outside To."""
    H, Ua, Um = p["H"], p["Ua"], p.get("Um", 0.0)
    frac = H / (H + Um)
    u = phi / (Ua + H * (1 - frac))
    return To + u, To + u * frac


def kf2(p, rows, mask, keep=False):
    """The filter of hearth-fit.py with two stores: the probes read the room, the walls are inferred."""
    A, cache = matrix(p), {}
    x, P = [rows[0]["room"], rows[0]["room"]], [[0.01, 0.0], [0.0, 0.05]]
    q, qm = p["q"], p.get("qm", QM)
    nll, xs, zs = 0.0, [list(x)], [None]
    for k in range(1, len(rows)):
        r0, r1 = rows[k - 1], rows[k]
        dt = r1["t"] - r0["t"]
        E = cache.get(dt) or cache.setdefault(dt, expm2(A, dt))
        si, sm = settle2(p, r0["P"] + p["P0"] + p["S"] * r0["sun"], r0["To"])
        d0, d1 = x[0] - si, x[1] - sm
        x = [si + E[0][0] * d0 + E[0][1] * d1, sm + E[1][0] * d0 + E[1][1] * d1]
        a, b, c, d = E[0][0], E[0][1], E[1][0], E[1][1]
        p00, p01, p11 = P[0][0], P[0][1], P[1][1]
        n00 = a * a * p00 + 2 * a * b * p01 + b * b * p11 + q * dt
        n01 = a * c * p00 + (a * d + b * c) * p01 + b * d * p11
        n11 = c * c * p00 + 2 * c * d * p01 + d * d * p11 + qm * dt
        P = [[n00, n01], [n01, n11]]
        z = None
        if r1["why"] is None and not mask[k]:
            s2 = P[0][0] + F.R_PROBE
            nu = r1["room"] - x[0]
            k0, k1 = P[0][0] / s2, P[0][1] / s2
            x = [x[0] + k0 * nu, x[1] + k1 * nu]
            p00, p01, p11 = P[0][0], P[0][1], P[1][1]
            P = [[p00 - k0 * p00, p01 - k0 * p01], [p01 - k0 * p01, p11 - k1 * p01]]
            z = nu / math.sqrt(s2)
            nll += math.log(s2) + (z * z if abs(z) <= F.HUBER else 2 * F.HUBER * abs(z) - F.HUBER * F.HUBER)
        xs.append(list(x))
        zs.append(z)
    return (nll, xs, zs) if keep else nll


def eig(p):
    A = matrix(p)
    tr, det = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
    disc = math.sqrt(tr * tr / 4 - det)
    return tr / 2 + disc, tr / 2 - disc


# ---- running forward ------------------------------------------------------------------------------------------

def run1(p, rows, x, k0, k1):
    """The one store run forward from x at line k0 to k1 with the watts and weather as they were."""
    out = [x]
    for k in range(k0 + 1, k1):
        r0 = rows[k - 1]
        s = r0["To"] + (r0["P"] + p["P0"] + p["S"] * r0["sun"]) / p["UA"]
        x = s + (x - s) * math.exp(-p["UA"] / p["C"] * (rows[k]["t"] - r0["t"]))
        out.append(x)
    return out


def run2(p, rows, x, k0, k1, cache=None):
    A, cache = matrix(p), {} if cache is None else cache
    x, out = list(x), [list(x)]
    for k in range(k0 + 1, k1):
        r0 = rows[k - 1]
        dt = rows[k]["t"] - r0["t"]
        E = cache.get(dt) or cache.setdefault(dt, expm2(A, dt))
        si, sm = settle2(p, r0["P"] + p["P0"] + p["S"] * r0["sun"], r0["To"])
        d0, d1 = x[0] - si, x[1] - sm
        x = [si + E[0][0] * d0 + E[0][1] * d1, sm + E[1][0] * d0 + E[1][1] * d1]
        out.append(list(x))
    return out


def starts(rows, mask, a, b, every_h=2):
    return [k for k in range(0, len(rows) - 1, every_h * 3600 // B) if a <= rows[k]["t"] < b and not mask[k] and rows[k]["why"] is None]


def misses(p, rows, mask, ks, two):
    """The room less the prediction, 1 to 12 hours from each start: {hour: [miss, ...]}."""
    _, xs, _ = (kf2 if two else F.kf)(p, rows, mask, keep=True)
    err, cache = {h: [] for h in HOURS}, {}
    for k0 in ks:
        k1 = min(len(rows), k0 + 1 + 12 * 3600 // B)
        path = run2(p, rows, xs[k0], k0, k1, cache) if two else run1(p, rows, xs[k0], k0, k1)
        for j, x in enumerate(path):
            k = k0 + j
            if j and j % 6 == 0 and rows[k]["why"] is None and not mask[k]:
                err[j // 6].append(rows[k]["room"] - (x[0] if two else x))
    return err


def score(err):
    """The fit's cost: the mean square miss at each horizon, summed over the twelve."""
    return sum(sum(e * e for e in v) / len(v) for v in err.values() if v)


def table(err):
    return {str(h): [round(math.sqrt(sum(e * e for e in v) / len(v)), 3), round(sum(v) / len(v), 3), len(v)] for h, v in err.items() if v}


def fit_one(rows, mask, ks, fixed, c0=6.85e6):
    def cost(v):
        p = dict(fixed, C=math.exp(v[0]), q=math.exp(v[1]))
        return score(misses(p, rows, mask, ks, False)) if 1e5 < p["C"] < 1e8 and 1e-9 < p["q"] < 1e-3 else 1e12
    v, f = F.nelder(cost, [math.log(c0), math.log(5e-6)], [0.4, 0.8], iters=600)
    return dict(fixed, C=math.exp(v[0]), q=math.exp(v[1]), cost=f)


def fit_two(rows, mask, ks, fixed, seeds=((2e6, 10e6, 300.0), (4e6, 30e6, 80.0)), tied=False):
    """tied: the walls' own noise a tenth of the room's, as first written; kept as the sensitivity of Cm."""
    def unpack(v):
        p = dict(fixed, Ca=math.exp(v[0]), Cm=math.exp(v[1]), H=math.exp(v[2]), Ua=fixed["UA"], Um=0.0, q=math.exp(v[3]))
        if tied:
            p["qm"] = p["q"] * 0.1
        return p

    def cost(v):
        p = unpack(v)
        if not (1e5 < p["Ca"] < 4e7 and 1e5 < p["Cm"] < 2e8 and 1 < p["H"] < 2e4 and 1e-9 < p["q"] < 1e-3):
            return 1e12
        try:
            return score(misses(p, rows, mask, ks, True))
        except (ValueError, OverflowError, ZeroDivisionError):
            return 1e12
    tried, best = [], None
    for ca, cm, h in seeds:
        v, f = F.nelder(cost, [math.log(ca), math.log(cm), math.log(h), math.log(5e-6)], [0.6, 0.6, 0.6, 0.8], iters=900)
        p = unpack(v)
        tried.append({"from": [ca, cm, h], "Ca": p["Ca"], "Cm": p["Cm"], "H": p["H"], "cost": f})
        if best is None or f < best["cost"]:
            best = dict(p, cost=f)
    l1, l2 = eig(best)
    best.update(tau_fast_h=-1 / l2 / 3600, tau_slow_h=-1 / l1 / 3600, tried=tried)
    return best


# ---- the hand calculations ------------------------------------------------------------------------------------

def stretch(rows, mask, a, b):
    ix = [i for i in span(rows, a, b) if rows[i]["why"] is None and not mask[i] and rows[i]["room"] is not None]
    rs = [rows[i] for i in ix]
    h = [(r["t"] - rs[0]["t"]) / 3600 for r in rs]
    _, slope, se = line(h, [r["room"] for r in rs])
    mean = lambda k: sum(r[k] for r in rs) / len(rs)
    return {"from": rs[0]["t"], "to": rs[-1]["t"], "lines": len(rs), "hours": round(h[-1], 2), "P_w": mean("P"), "To_c": mean("To"),
            "sun": mean("sun"), "room_c": mean("room"), "first_c": rs[0]["room"], "last_c": rs[-1]["room"],
            "low_c": min(r["room"] for r in rs), "high_c": max(r["room"] for r in rs), "slope_c_h": slope, "slope_se": se}


def ledger(rows, a, b, o):
    """The night's heat, line by line, in megajoules: in from the fleet, the other heat and the sun; out
    through the walls; and what one store of C would have given up for the room's fall."""
    ix = span(rows, a, b)
    e = {"fleet": 0.0, "p0": 0.0, "sun": 0.0, "walls": 0.0}
    for i in ix[:-1]:
        r, dt = rows[i], rows[i + 1]["t"] - rows[i]["t"]
        e["fleet"] += r["P"] * dt
        e["p0"] += o["P0"] * dt
        e["sun"] += o["S"] * r["sun"] * dt
        e["walls"] += o["UA"] * (r["room"] - r["To"]) * dt
    e = {k: v / 1e6 for k, v in e.items()}
    first, last = rows[ix[0]]["room"], rows[ix[-1]]["room"]
    e.update(hours=(rows[ix[-1]]["t"] - rows[ix[0]]["t"]) / 3600, first_c=first, last_c=last, dT_c=last - first)
    e["net"] = e["fleet"] + e["p0"] + e["sun"] - e["walls"]          # what the house must have given up (-) or kept (+)
    e["one_store"] = o["C"] * e["dT_c"] / 1e6                         # what one store of C says it gave up or kept
    e["unexplained"] = e["net"] - e["one_store"]
    e["c_apparent_mj_c"] = e["net"] / e["dT_c"]
    return e


def hand(rows, mask, o):
    h = {k: stretch(rows, mask, *W[k]) for k in ("ft_steady", "night", "clean_cool", "recovery", "rising", "plateau")}
    UA, P0, S, C = o["UA"], o["P0"], o["S"], o["C"]
    cc = h["clean_cool"]
    # Last night's time constant, two points: the room at 23:15 and at 02:25, the watts and outside their mean.
    ts = cc["To_c"] + (cc["P_w"] + P0 + S * cc["sun"]) / UA
    two = {"t1": cc["from"], "t2": cc["to"], "T1": cc["first_c"], "T2": cc["last_c"], "dt_h": (cc["to"] - cc["from"]) / 3600,
           "T_ss": ts, "P": cc["P_w"], "To": cc["To_c"]}
    two["tau_h"] = two["dt_h"] / math.log((two["T1"] - ts) / (two["T2"] - ts))
    two["c_mj_c"] = two["tau_h"] * 3600 * UA / 1e6
    # The same with each line's own outside and watts: one store run from the first line, C the one that
    # misses the room least. (A straight line through ln(T - T_ss) fails here: the outside fell from 6 to 3 C,
    # so T_ss fell faster than the room and the gap GREW while the room cooled.)
    def best_c(a, b):
        ix = [i for i in span(rows, a, b)]
        def rms(c):
            path = run1(dict(o, C=c), rows, rows[ix[0]]["room"], ix[0], ix[-1] + 1)
            e = [rows[i]["room"] - x for i, x in zip(ix, path) if rows[i]["why"] is None and not mask[i]]
            return math.sqrt(sum(v * v for v in e) / len(e))
        lo, hi = 1e6, 60e6
        for _ in range(80):              # golden section on C
            m1, m2 = lo + 0.382 * (hi - lo), lo + 0.618 * (hi - lo)
            lo, hi = (lo, m2) if rms(m1) < rms(m2) else (m1, hi)
        c = (lo + hi) / 2
        return {"c_mj_c": c / 1e6, "tau_h": c / UA / 3600, "rms_c": rms(c), "rms_orrery_c": rms(C), "lines": len(ix)}
    fitline = best_c(*W["clean_cool"])
    fitnight = best_c(*W["night"])
    # The slope method: the heat the balance says is missing, over the rate the room fell.
    def slope_c(s):
        imb = s["P_w"] + P0 + S * s["sun"] - UA * (s["room_c"] - s["To_c"])
        return {"imbalance_w": imb, "slope_c_h": s["slope_c_h"], "c_mj_c": imb / (s["slope_c_h"] / 3600) / 1e6,
                "predicted_slope_c_h": imb / C * 3600}
    # Full tilt's night: the room stood still, so the balance closes with no store term.
    fs = h["ft_steady"]
    over = fs["room_c"] - fs["To_c"]
    steady = {"over_c": over, "P": fs["P_w"], "slope_c_h": fs["slope_c_h"], "ua_if_p0": (fs["P_w"] + P0) / over,
              "p0_if_ua": UA * over - fs["P_w"], "settle_c": fs["To_c"] + (fs["P_w"] + P0) / UA,
              "one_store_rise_c_h": (fs["P_w"] + P0 - UA * over) / C * 3600}
    # The morning's climb by one store: from the lowest to the target with the morning's watts and weather.
    rc = h["recovery"]
    rss = rc["To_c"] + (rc["P_w"] + P0 + S * rc["sun"]) / UA
    climb = {"T_ss": rss, "from_c": rc["first_c"], "to_c": rc["last_c"], "took_h": rc["hours"]}
    for k, c in (("orrery", C), ("hours", fitline["c_mj_c"] * 1e6)):
        climb[k + "_h"] = c / UA / 3600 * math.log((rss - rc["first_c"]) / (rss - rc["last_c"]))
    return {"stretches": h, "two_point": two, "sim": fitline, "sim_night": fitnight, "climb": climb, "slope_night": slope_c(cc), "slope_morning": slope_c(h["rising"]),
            "slope_plateau": slope_c(h["plateau"]), "steady_full_tilt": steady,
            "ledger_night": ledger(rows, *W["night"], o), "ledger_morning": ledger(rows, *W["recovery"], o)}


# ---- main -----------------------------------------------------------------------------------------------------

def main():
    t_run = time.time()
    rows, mask = load(os.path.join(OUT, "record.tsv"))
    orr = json.load(open(os.path.join(OUT, "fit-orrery.json")))
    now = json.load(open(os.path.join(OUT, "fit-now.json")))
    o = {"C": orr["c_mj_c"] * 1e6, "UA": orr["ua_w_c"], "P0": orr["p0_w"], "S": orr["sun_w"], "q": orr["q"]}
    global ORR_C
    ORR_C = orr["c_mj_c"]
    fixed = {"UA": o["UA"], "P0": o["P0"], "S": o["S"]}
    doc = {"made": time.strftime("%Y-%m-%dT%H:%M:%S"), "orrery": orr, "now": {k: now[k] for k in ("made", "c_mj_c", "ua_w_c", "p0_w", "sun_w", "tau_h", "hours", "door_tau_min")},
           "windows": W, "cut": CUT, "pred_from": PRED_FROM}
    doc["hand"] = hand(rows, mask, o)
    print("hand calculations done", flush=True)

    every = starts(rows, mask, rows[0]["t"], rows[-1]["t"] + 1)
    train = starts(rows, mask, rows[0]["t"], CUT)
    test = starts(rows, mask, *TEST, every_h=1)
    fits = {}
    for name, ks in (("whole", every), ("train", train)):
        one = fit_one(rows, mask, ks, fixed)
        two = fit_two(rows, mask, ks, fixed)
        fits[name] = {"one": one, "two": two, "starts": len(ks)}
        print("%s: one store C %.2f MJ/C (tau %.1f h); two stores Ca %.2f Cm %.2f H %.0f (tau %.1f h and %.0f h)" % (
            name, one["C"] / 1e6, one["C"] / one["UA"] / 3600, two["Ca"] / 1e6, two["Cm"] / 1e6, two["H"], two["tau_fast_h"], two["tau_slow_h"]), flush=True)
    t2 = fit_two(rows, mask, train, fixed, tied=True)
    fits["train_tied"] = {"two": t2, "starts": len(train)}
    print("train, the walls' noise tied to the room's: Ca %.2f Cm %.2f H %.0f (tau %.1f h and %.0f h)" % (t2["Ca"] / 1e6, t2["Cm"] / 1e6, t2["H"], t2["tau_fast_h"], t2["tau_slow_h"]), flush=True)
    doc["fits"] = fits
    oq = dict(o, q=max(o["q"], 1e-7))
    models = {"orrery": (oq, False), "one_hours": (fits["train"]["one"], False), "two": (fits["train"]["two"], True)}
    whole_models = {"orrery": (oq, False), "one_hours": (fits["whole"]["one"], False), "two": (fits["whole"]["two"], True)}
    # THE SAME QUESTION WITHOUT THE FILTER: each prediction starts from the probes' own reading, one store, C scanned.
    # The hours fit's filter ran its noise to the floor, so its starts are a smoothed room, and a smoothed state carries
    # a memory that could stand in for a second store; read from the probes, no state carries anything.
    scan = {}
    for c in (4, 5, 6, ORR_C, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 25):
        err = {h: [] for h in HOURS}
        for k0 in every:
            path = run1(dict(fixed, C=c * 1e6), rows, rows[k0]["room"], k0, min(len(rows), k0 + 1 + 12 * 3600 // B))
            for j, x in enumerate(path):
                k = k0 + j
                if j and j % 6 == 0 and rows[k]["why"] is None and not mask[k]:
                    err[j // 6].append(rows[k]["room"] - x)
        scan[str(c)] = {"cost": score(err), "rms": table(err)}
    doc["scan_from_probes"] = scan
    doc["horizons_whole"] = {k: table(misses(p, rows, mask, every, two)) for k, (p, two) in whole_models.items()}
    doc["horizons_test"] = {k: table(misses(p, rows, mask, test, two)) for k, (p, two) in models.items()}
    doc["test_starts"] = len(test)

    # Last night, run forward from 20:25 by each model fitted on the training record alone.
    k0 = next(i for i, r in enumerate(rows) if r["t"] >= PRED_FROM)
    kw = span(rows, *W["window"])
    paths = {}
    for k, (p, two) in models.items():
        _, xs, _ = (kf2 if two else F.kf)(p, rows, mask, keep=True)
        paths[k] = run2(p, rows, xs[k0], k0, len(rows)) if two else run1(p, rows, xs[k0], k0, len(rows))
        if two:
            filt = xs
    night = {}
    for k, path in paths.items():
        for name, (a, b) in (("night", (PRED_FROM, W["night"][1])), ("morning", W["recovery"]), ("both", (PRED_FROM, W["recovery"][1]))):
            e = [rows[k0 + j]["room"] - (x[0] if isinstance(x, list) else x) for j, x in enumerate(path)
                 if a <= rows[k0 + j]["t"] < b and rows[k0 + j]["why"] is None and not mask[k0 + j]]
            night.setdefault(k, {})[name] = [round(math.sqrt(sum(v * v for v in e) / len(e)), 3), round(sum(e) / len(e), 3), round(max(e, key=abs), 3)]
        low = min(range(len(path)), key=lambda j: path[j][0] if isinstance(path[j], list) else path[j])
        night[k]["lowest"] = [rows[k0 + low]["t"], round(path[low][0] if isinstance(path[low], list) else path[low], 2)]
    doc["night_prediction"] = night
    p2 = fits["train"]["two"]
    with open(os.path.join(OUT, "curves.tsv"), "w") as f:
        f.write("#t\troom_c\toutside_c\tfleet_w\tsun\tevent\twalls_c\tsoak_w\torrery_c\tone_hours_c\ttwo_c\ttwo_walls_c\n")
        for i in kw:
            r = rows[i]
            j = i - k0
            g = lambda k: ("%.3f" % (paths[k][j][0] if k == "two" else paths[k][j])) if 0 <= j < len(paths[k]) else ""
            f.write("%d\t%s\t%.2f\t%.0f\t%.3f\t%s\t%.3f\t%.0f\t%s\t%s\t%s\t%s\n" % (
                r["t"], "" if r["room"] is None or r["why"] else "%.3f" % r["room"], r["To"], r["P"], r["sun"], "1" if mask[i] else "",
                filt[i][1], p2["H"] * (filt[i][1] - filt[i][0]), g("orrery"), g("one_hours"), g("two"),
                ("%.3f" % paths["two"][j][1]) if 0 <= j < len(paths["two"]) else ""))
    # The walls at the moments the report names, and the soak's heat over the night.
    def walls_at(t):
        i = min(range(len(rows)), key=lambda i: abs(rows[i]["t"] - t))
        return {"t": rows[i]["t"], "room_c": filt[i][0], "walls_c": filt[i][1], "soak_w": p2["H"] * (filt[i][1] - filt[i][0])}
    doc["walls"] = {name: walls_at(t) for name, t in (("full_tilt_began", W["full_tilt"][0]), ("full_tilt_ended", W["full_tilt"][1]),
                                                      ("clean_cool_began", W["clean_cool"][0]), ("lowest", at(2026, 12, 6, 6, 45)),
                                                      ("target_again", at(2026, 12, 6, 11, 35)))}
    soak = [p2["H"] * (filt[i][1] - filt[i][0]) * (rows[i + 1]["t"] - rows[i]["t"]) for i in span(rows, *W["night"])[:-1]]
    doc["soak_night_mj"] = sum(soak) / 1e6
    ft = span(rows, *W["ft_steady"])
    doc["soak_ft_steady_w"] = sum(p2["H"] * (filt[i][1] - filt[i][0]) for i in ft) / len(ft)
    cross = next((rows[i]["t"] for i in span(rows, *W["night"]) if filt[i][0] < filt[i][1]), None)
    doc["night_crossing"] = cross
    # THIS MORNING FROM ITS OWN START. Each model run from the room's 25.85 C at 06:45 (and the walls where the filter
    # had them) to 11:35, with the watts and the weather as they were; then the steady extra heat each would need to end
    # where the room did; then the morning cut where it changed its pace, with the balance at the measured room.
    m0, m1 = at(2026, 12, 6, 6, 45), at(2026, 12, 6, 11, 35)
    k0m = next(k for k, r in enumerate(rows) if r["t"] == m0)
    k1m = next(k for k, r in enumerate(rows) if r["t"] == m1) + 1
    end = rows[k1m - 1]["room"]
    two_m = dict(fixed, Ca=p2["Ca"], Cm=p2["Cm"], H=p2["H"], Ua=fixed["UA"], Um=0.0)
    wall0 = filt[k0m][1]
    def ends(c, extra=0.0):
        q = dict(fixed, P0=fixed["P0"] + extra)
        if c is None:
            return run2(dict(two_m, P0=fixed["P0"] + extra), rows, [rows[k0m]["room"], wall0], k0m, k1m)[-1][0]
        return run1(dict(q, C=c), rows, rows[k0m]["room"], k0m, k1m)[-1]
    def extra_for(c):
        lo, hi = 0.0, 3000.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ends(c, mid) < end else (lo, mid)
        return lo
    caps_m = {"orrery": o["C"], "hours_one": fits["train"]["one"]["C"], "two": None}
    doc["morning"] = {"from_c": rows[k0m]["room"], "to_c": end, "walls_c": wall0,
                      "ends": {k: ends(c) for k, c in caps_m.items()}, "extra_w": {k: extra_for(c) for k, c in caps_m.items()},
                      "walls_gave_mj": sum(p2["H"] * (filt[i][1] - filt[i][0]) * (rows[i + 1]["t"] - rows[i]["t"]) for i in range(k0m, k1m - 1)) / 1e6,
                      "parts": {}}
    for name, (x, y) in (("rise", (m0, at(2026, 12, 6, 9, 25))), ("flat", (at(2026, 12, 6, 9, 25), at(2026, 12, 6, 10, 45))),
                         ("sun", (at(2026, 12, 6, 10, 45), m1))):
        ks = [k for k in range(len(rows)) if x <= rows[k]["t"] <= y and rows[k]["room"] is not None and rows[k]["why"] is None]
        hrs, dT = (y - x) / 3600, rows[ks[-1]]["room"] - rows[ks[0]]["room"]
        Tm = sum(rows[k]["room"] for k in ks) / len(ks)
        P, To, sun = (sum(rows[k][f] for k in ks) / len(ks) for f in ("P", "To", "sun"))
        bal = P + fixed["P0"] + fixed["S"] * sun - fixed["UA"] * (Tm - To)
        walls = sum(p2["H"] * (filt[k][1] - filt[k][0]) for k in ks) / len(ks)
        need = p2["Ca"] * dT / (hrs * 3600)
        doc["morning"]["parts"][name] = {"hours": hrs, "from_c": rows[ks[0]]["room"], "to_c": rows[ks[-1]]["room"], "P_w": P, "To_c": To, "sun": sun,
                                         "balance_w": bal, "walls_w": walls, "need_w": need, "short_w": need - bal - walls}
    # The derivation's numbers (Pass 3 substitutes them): the matrix, its trace and determinant, the two roots.
    A = matrix(p2)
    tr, det = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
    l1, l2 = eig(p2)
    doc["eig"] = {"a11": A[0][0], "a12": A[0][1], "a21": A[1][0], "a22": A[1][1], "trace": tr, "det": det, "l_slow": l1, "l_fast": l2,
                  "tau_slow_h": -1 / l1 / 3600, "tau_fast_h": -1 / l2 / 3600}
    # What each capacity is in water and in concrete (specific heats 4,186 and 880 J/kg K), and in air (1,005 J/kg K at 1.2 kg/m3).
    caps = {"orrery": o["C"], "hours_one": fits["whole"]["one"]["C"], "room": p2["Ca"], "walls": p2["Cm"], "both": p2["Ca"] + p2["Cm"]}
    doc["equivalents"] = {k: {"mj_c": c / 1e6, "water_kg": c / 4186, "concrete_t": c / 880 / 1000, "air_m3": c / 1005 / 1.2} for k, c in caps.items()}
    # The hold's slope term at two moments of its own log, with each capacity.
    doc["hold_terms"] = {name: {"slope_c_h": sl, "over_c": ov, "ua_term_w": o["UA"] * ov,
                                "c_term_w": {k: c * sl / 3600 for k, c in caps.items() if k in ("orrery", "hours_one", "room")}}
                         for name, sl, ov in (("night_0104", -0.29, 0.15), ("morning_1117", 0.37, -0.15))}
    doc["run_s"] = round(time.time() - t_run)
    json.dump(doc, open(os.path.join(OUT, "soak.json"), "w"), indent=1, default=float)
    print("written %s and curves.tsv (%d s)" % (os.path.join(OUT, "soak.json"), doc["run_s"]))


if __name__ == "__main__":
    main()
