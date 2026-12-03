#!/usr/bin/env python3
"""hearth_house_figs.py -- the pictures of docs/hearth-house-lab-report.md, drawn again from what the
report keeps in docs/hearth-house: record.tsv (the cleaned record, `hearth-fit.py QUEUE --record`),
fit.json and fit-ksea.json (the fits on Boeing Field's air and on SeaTac's), stations.tsv (the two
stations' observations of the same hours). Reads nothing of the live queue.

    python3 tools/report/hearth_house_figs.py [docs/hearth-house]

Also writes compare.json, the numbers of the report's prediction table, so the table can be checked.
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
D = module("hearth_response", os.path.join(TOOLS, "hearth-response.py"))
text, picture, nice, esc = D.text, D.picture, D.nice, D.esc
BG, INK, DIM, FAINT, PANEL = D.BG, D.INK, D.DIM, D.FAINT, D.PANEL
# The house's colours, in the order that keeps neighbours apart for colour-blind eyes (blue, orange,
# violet, yellow: checked with the dataviz validator); every line is also named at its end, and the
# second of two alike is dashed.
BLUE, ORANGE, VIOLET, YELLOW, GREEN = D.BLUE, D.ORANGE, D.VIOLET, D.YELLOW, D.GREEN

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(TOOLS), "docs", "hearth-house")
FIT = json.load(open(os.path.join(OUT, "fit.json")))
KSEA = json.load(open(os.path.join(OUT, "fit-ksea.json")))


def rows_of(path):
    rows = []
    for l in open(path):
        if l.startswith("#"):
            continue
        w = l.rstrip("\n").split("\t")
        rows.append({"t": int(w[0]), "room": float(w[1]) if w[1] else None, "To": float(w[2]) if w[2] else None, "P": float(w[3]),
                     "sun": float(w[4]), "why": w[5] if w[5] in ("boot", "gap") else None, "event": w[5] == "event", "x": float(w[6])})
    return rows


ROWS = rows_of(os.path.join(OUT, "record.tsv"))
MASK = [r["event"] for r in ROWS]
T0, T1 = ROWS[0]["t"], ROWS[-1]["t"]
NEW = {"C": FIT["c_mj_c"] * 1e6, "UA": FIT["ua_w_c"], "P0": FIT["p0_w"], "S": FIT["sun_w"], "q": FIT["q"]}
BEFORE = {"C": 4.2e6, "UA": 66.3, "P0": 37.0, "S": 0.0, "q": 1.7e-5}       # the hold's figures until 27 November, 08:29
STEP = {"C": 4.2e6, "UA": 121.0, "P0": 1289.0, "S": 0.0, "q": 1.7e-5}     # the step of 17 November's best fit
GUESS = {"C": 4.2e6, "UA": 120.0, "P0": 0.0, "S": 0.0, "q": 1.7e-5}       # the figure in the code until 18 November


def days_panel(x, y, w, h, series, title, unit, ylim=None, bands=(), fmt="%.0f", label_end=True):
    """A panel ten days wide: series [(name, colour, [(t, v)], dashed)], ticks at midnights, bands
    [(t0, t1, colour)] drawn under the lines."""
    vs = [v for _, _, pts, _ in series for _, v in pts if v is not None]
    lo, hi = ylim or (min(vs), max(vs))
    if not ylim:
        pad = (hi - lo) * 0.08 or 0.5
        lo, hi = lo - pad, hi + pad
    X = lambda t: x + (t - T0) / (T1 - T0) * w
    Y = lambda v: y + h - (v - lo) / (hi - lo) * h
    b = '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" rx="6"/>' % (x - 70, y - 34, w + 70 + 150, h + 64, PANEL)
    b += text(x - 58, y - 12, title, 15, DIM, weight=700)
    for a0, a1, col in bands:
        b += '<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s" opacity="0.28"/>' % (X(a0), y, max(1.5, X(a1) - X(a0)), h, col)
    for v in nice(lo, hi):
        b += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (x, x + w, Y(v), Y(v), FAINT)
        b += text(x - 8, Y(v) + 5, (fmt % v) + unit, 13, DIM, "end")
    lt = time.localtime(T0)
    t = T0 - lt.tm_hour * 3600 - lt.tm_min * 60 - lt.tm_sec + 86400
    while t <= T1:
        b += '<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-width="1"/>' % (X(t), X(t), y, y + h + 5, FAINT)
        b += text(X(t) + 4, y + h + 20, time.strftime("%a %d", time.localtime(t)), 12, DIM)
        t += 86400
    ends = []
    for name, col, pts, dashed in series:
        d, pen = "", "M"
        for tt, v in pts:
            if v is None:
                pen = "M"
                continue
            d += "%s%.1f %.1f " % (pen, X(tt), Y(v))
            pen = "L"
        b += '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"%s/>' % (d, col, "1.6", ' stroke-dasharray="7 5"' if dashed else "")
        last = [p for p in pts if p[1] is not None][-1]
        ends.append([Y(last[1]), name, col, X(last[0])])
    if label_end:
        ends.sort()
        for i in range(1, len(ends)):
            if ends[i][0] - ends[i - 1][0] < 17:
                ends[i][0] = ends[i - 1][0] + 17
        for yy, name, col, xx in ends:
            b += '<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (xx, yy, col) + text(xx + 9, yy + 5, name, 13, INK)
    return b


def week():
    evs = FIT["events"]
    bands = [(e["from"], e["to"], BLUE if e["kind"] == "cold" else ORANGE) for e in evs]
    bands += [(r["t"] - 300, r["t"] + 300, DIM) for r in ROWS if r["why"] == "boot"]
    room = [(r["t"], r["room"]) for r in ROWS]
    body = days_panel(110, 120, 1260, 250, [("the room", YELLOW, room, False)], "THE ROOM, two probes, ten minutes a point; blue a cold event, orange a warm one, grey the probe machine starting", " C",
                      ylim=(21.0, 28.0), bands=bands, fmt="%.0f")
    out = [(r["t"], r["To"]) for r in ROWS]
    pairs = [l.split("\t") for l in open(os.path.join(OUT, "stations.tsv")) if l[0].isdigit()]
    sea = [(int(p[0]), float(p[2])) for p in pairs if T0 <= int(p[0]) <= T1]
    body += days_panel(110, 450, 1260, 190, [("Boeing Field", BLUE, out, False), ("SeaTac", ORANGE, sea, True)], "THE OUTSIDE, the two airports' observations", " C", fmt="%.0f")
    body += days_panel(110, 720, 1260, 170, [("the fleet", ORANGE, [(r["t"], r["P"]) for r in ROWS], False)], "THE FLEET'S WATTS, by the power model", " W", ylim=(0, 1600), fmt="%.0f")
    picture(os.path.join(OUT, "week.png"), 1560, 940, "Ten days and eighteen hours of the fleet heating the room",
            "16 November 14:05 to 27 November 08:35; the house's own heating off throughout; %d events marked, %d cold and %d warm" % (
                len(evs), sum(1 for e in evs if e["kind"] == "cold"), sum(1 for e in evs if e["kind"] == "warm")), body)


def scores():
    """Each set of figures predicting each half of the record from each hour: rms and mean miss pooled
    over both halves. The new figures are the halves' own fits, each on the half it did not see."""
    mid = (T0 + T1) / 2
    out = {}
    for name, p in (("guess", GUESS), ("step", STEP), ("before", BEFORE), ("whole", NEW)):
        a, b = F.predict(p, ROWS, MASK, T0, mid), F.predict(p, ROWS, MASK, mid, T1 + 1)
        out[name] = pool(a, b)
    hv = FIT["halves"]
    out["halves"] = pool(hv[0]["test"], hv[1]["test"])
    return out


def pool(a, b):
    got = {}
    for h in ("1", "3", "6", "12"):
        (ra, ma, na), (rb, mb, nb) = a[h], b[h]
        got[h] = [round(math.sqrt((ra * ra * na + rb * rb * nb) / (na + nb)), 3), round((ma * na + mb * nb) / (na + nb), 3), na + nb]
    return got


def predict_fig(sc):
    x, y, w, h = 130, 130, 900, 420
    lo, hi = 0.0, 8.0
    X = lambda hr: x + (hr - 0) / 12 * w
    Y = lambda v: y + h - (v - lo) / (hi - lo) * h
    b = '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" rx="6"/>' % (x - 80, y - 40, w + 80 + 420, h + 90, PANEL)
    b += text(x - 66, y - 16, "THE MISS, root mean square, of the room predicted from each hour with the watts and weather as they were", 15, DIM, weight=700)
    for v in nice(lo, hi):
        b += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x, x + w, Y(v), Y(v), FAINT) + text(x - 8, Y(v) + 5, "%.0f C" % v, 13, DIM, "end")
    for hr in (1, 3, 6, 12):
        b += text(X(hr), y + h + 22, "%d h" % hr, 13, DIM, "middle")
    b += text(x + w / 2, y + h + 44, "hours ahead", 13, DIM, "middle")
    lines = [("the guess in the code to 18 Nov: C 4.2, UA 120, no other heat", BLUE, "guess", False),
             ("the step of 17 Nov: C 4.2, UA 121, P0 1,289 W", VIOLET, "step", True),
             ("the hold's to 27 Nov: C 4.2, UA 66, P0 37 W", ORANGE, "before", False),
             ("this fit, each half predicting the half it did not see", YELLOW, "halves", False)]
    ends = []
    for name, col, k, dashed in lines:
        pts = [(int(hh), sc[k][hh][0]) for hh in ("1", "3", "6", "12")]
        d = " ".join("%s%.1f %.1f" % ("M" if i == 0 else "L", X(a), Y(v)) for i, (a, v) in enumerate(pts))
        b += '<path d="%s" fill="none" stroke="%s" stroke-width="2.5"%s/>' % (d, col, ' stroke-dasharray="8 5"' if dashed else "")
        for a, v in pts:
            b += '<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s" stroke="%s" stroke-width="2"/>' % (X(a), Y(v), col, PANEL)
        ends.append([Y(pts[-1][1]), name, col, X(12), pts[-1][1]])
    ends.sort()
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i - 1][0] < 34:
            ends[i][0] = ends[i - 1][0] + 34
    for yy, name, col, xx, v in ends:
        words = name.split(": ") if ": " in name else name.split(", ", 1)
        b += '<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="3"/>' % (xx + 14, xx + 30, yy, yy, col)
        b += text(xx + 38, yy - 2, "%.2f C   %s" % (v, words[0]), 13, INK) + text(xx + 38, yy + 14, words[1] if len(words) > 1 else "", 12, DIM)
    picture(os.path.join(OUT, "predict.png"), 1500, 660, "Which figures predict the room", "Ten days and eighteen hours, each hour a start; events and the probe machine's starts not scored", b)


def example():
    """The miss twelve hours ahead from every hour of the ten days: the figures before, and each half's
    own fit on the half it did not see. One night would prove nothing either way (on the night of 20
    November the fit missed by +1.0 C and the figures before by -0.7); every start shows the lean."""
    mid = (T0 + T1) / 2
    hv = FIT["halves"]
    half = lambda h: {"C": h["C_mj_c"] * 1e6, "UA": h["ua_w_c"], "P0": h["p0_w"], "S": h["sun_w"], "q": FIT["q"]}
    got = {"before": [], "fit": []}
    for name, p, lo, hi in (("before", BEFORE, T0, T1 + 1), ("fit", half(hv[0]), mid, T1 + 1), ("fit", half(hv[1]), T0, mid)):
        _, xs, _ = F.kf(p, ROWS, MASK, keep=True)
        for k0 in range(0, len(ROWS) - 72, 6):
            r = ROWS[k0]
            if not (lo <= r["t"] < hi) or MASK[k0] or r["why"]:
                continue
            x = xs[k0]
            for k in range(k0 + 1, k0 + 73):
                r0 = ROWS[k - 1]
                settle = r0["To"] + (r0["P"] + p["P0"] + p["S"] * r0["sun"]) / p["UA"]
                x = settle + (x - settle) * math.exp(-p["UA"] / p["C"] * (ROWS[k]["t"] - r0["t"]))
            end = ROWS[k0 + 72]
            if end["why"] is None and not MASK[k0 + 72] and end["room"] is not None:
                got[name].append((r["t"], end["room"] - x))
    mean = lambda v: sum(e for _, e in v) / len(v)
    body = days_panel(110, 130, 1260, 430, [("the figures before", ORANGE, sorted(got["before"]), False), ("this fit, unseen half", YELLOW, sorted(got["fit"]), False)],
                      "THE ROOM LESS WHAT WAS PREDICTED TWELVE HOURS BEFORE, by the hour the prediction began; over nought the room was warmer than said", " C",
                      ylim=(-4.0, 5.0), fmt="%+.0f")
    picture(os.path.join(OUT, "example.png"), 1560, 640, "Twelve hours ahead, from every hour",
            "Over nought the room was warmer than said. The figures before: %+.2f C on average; this fit, each half on the other: %+.2f C. Both wander together, two degrees over days" % (
                mean(got["before"]), mean(got["fit"])), body)


def days_fig():
    dd = FIT["days"]
    x, y, w, h = 140, 130, 900, 460
    xs = [d["over"] for d in dd["rows"]]
    ys = [d["P"] + d["store_w"] + FIT["sun_w"] * d["sun"] for d in dd["rows"]]
    lo_x, hi_x, lo_y, hi_y = 12.0, 24.0, 0.0, 1600.0
    X = lambda v: x + (v - lo_x) / (hi_x - lo_x) * w
    Y = lambda v: y + h - (v - lo_y) / (hi_y - lo_y) * h
    b = '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" rx="6"/>' % (x - 90, y - 40, w + 90 + 380, h + 100, PANEL)
    b += text(x - 76, y - 16, "A DAY A POINT: the fleet's watts, and the heat the room stored and the sun brought, against how far the room stood over the outside", 15, DIM, weight=700)
    for v in nice(lo_y, hi_y):
        b += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x, x + w, Y(v), Y(v), FAINT) + text(x - 8, Y(v) + 5, "%.0f W" % v, 13, DIM, "end")
    for v in nice(lo_x, hi_x):
        b += '<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s"/>' % (X(v), X(v), y, y + h, FAINT) + text(X(v), y + h + 22, "%.0f C" % v, 13, DIM, "middle")
    b += text(x + w / 2, y + h + 46, "the room over the outside, the day's mean", 13, DIM, "middle")
    for name, ua, p0, col, dashed in (("the days' own line: UA %.0f, P0 %.0f W" % (dd["ua_w_c"], dd["p0_w"]), dd["ua_w_c"], dd["p0_w"], YELLOW, False),
                                      ("the hold's to 27 Nov: UA 66, P0 37 W", 66.3, 37.0, ORANGE, True),
                                      ("the step of 17 Nov: UA 121, P0 1,289 W", 121.0, 1289.0, VIOLET, True)):
        a, c = lo_x, hi_x
        pts = [(v, ua * v - p0) for v in (a, c)]
        pts = [(v, max(lo_y, min(hi_y, yy))) for v, yy in pts]
        b += '<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="2"%s/>' % (X(pts[0][0]), X(pts[1][0]), Y(ua * a - p0) if lo_y <= ua * a - p0 <= hi_y else Y(pts[0][1]), Y(pts[1][1]), col, ' stroke-dasharray="8 5"' if dashed else "")
    for xx, yy, d in zip(xs, ys, dd["rows"]):
        b += '<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="%s" stroke-width="2"/>' % (X(xx), Y(yy), YELLOW, PANEL)
        b += text(X(xx) + 9, Y(yy) - 8, time.strftime("%d", time.localtime(d["t"])), 12, DIM)
    ly = y + 20
    for name, col, dashed in (("the days' own line: UA %.1f +- %.1f W/C, P0 %.0f +- %.0f W" % (dd["ua_w_c"], dd["se_ua"], dd["p0_w"], dd["se_p0"]), YELLOW, False),
                              ("the hold's to 27 Nov: UA 66, P0 37 W", ORANGE, True), ("the step of 17 Nov: UA 121, P0 1,289 W", VIOLET, True)):
        b += '<line x1="%d" x2="%d" y1="%d" y2="%d" stroke="%s" stroke-width="3"%s/>' % (x + w + 20, x + w + 44, ly, ly, col, ' stroke-dasharray="8 5"' if dashed else "")
        words = name.split(": ")
        b += text(x + w + 52, ly - 2, words[0], 13, INK) + text(x + w + 52, ly + 14, words[1], 12, DIM)
        ly += 48
    b += text(x + w + 20, ly + 10, "A day's dots are numbered by the date.", 12, DIM)
    b += text(x + w + 20, ly + 28, "The line's slope is UA; where it meets", 12, DIM)
    b += text(x + w + 20, ly + 44, "no watts is the heat nothing reads.", 12, DIM)
    picture(os.path.join(OUT, "days.png"), 1500, 720, "The days' own balance", "Nine whole days, no filter: P + C dT/dt + S sun = UA (T - To) - P0", b)


def doors_fig():
    x, y, w, h = 130, 130, 820, 400
    X = lambda m: x + m / 120 * w
    Y = lambda v: y + h - v / 6.0 * h
    b = '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" rx="6"/>' % (x - 80, y - 40, w + 80 + 470, h + 100, PANEL)
    b += text(x - 66, y - 16, "HOW FAR UNDER the room the filter expects, from the lowest line on; the fitted way back dashed", 15, DIM, weight=700)
    for v in (0, 1, 2, 3, 4, 5, 6):
        b += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x, x + w, Y(v), Y(v), FAINT) + text(x - 8, Y(v) + 5, "%d C" % v, 13, DIM, "end")
    for m in (0, 20, 40, 60, 80, 100, 120):
        b += text(X(m), y + h + 22, "%d min" % m, 13, DIM, "middle")
    cols = [BLUE, ORANGE, VIOLET, YELLOW]
    at = {r["t"]: i for i, r in enumerate(ROWS)}
    ly = y + 10
    n = 0
    for d in FIT["doors"]:
        if not d["back_tau_min"]:
            continue
        col = cols[n % 4]
        n += 1
        k = at.get(d["low_t"])
        # only while the event stands: after it the filter reads the probes again and the gap closes by fiat
        pts = []
        for i in range(k, min(len(ROWS), k + 13)):
            if not ROWS[i]["event"] or ROWS[i]["room"] is None:
                break
            pts.append(((ROWS[i]["t"] - d["low_t"]) / 60, ROWS[i]["x"] - ROWS[i]["room"]))
        b += '<path d="%s" fill="none" stroke="%s" stroke-width="2"/>' % (" ".join("%s%.1f %.1f" % ("M" if i == 0 else "L", X(m), Y(max(0, v))) for i, (m, v) in enumerate(pts)), col)
        for m, v in pts:
            b += '<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s" stroke="%s" stroke-width="2"/>' % (X(m), Y(max(0, v)), col, PANEL)
        a0, tau = pts[0][1], d["back_tau_min"]
        b += '<path d="%s" fill="none" stroke="%s" stroke-width="1.5" stroke-dasharray="6 5"/>' % (" ".join("%s%.1f %.1f" % ("M" if i == 0 else "L", X(m), Y(a0 * math.exp(-m / tau))) for i, m in enumerate(range(0, 121, 5))), col)
        b += '<line x1="%d" x2="%d" y1="%d" y2="%d" stroke="%s" stroke-width="3"/>' % (x + w + 20, x + w + 44, ly, ly, col)
        b += text(x + w + 52, ly - 2, time.strftime("%a %d Nov %H:%M", time.localtime(d["t"])), 13, INK)
        b += text(x + w + 52, ly + 14, "%.1f to %.1f C in %d min; back with tau %d min" % (d["before_c"], d["low_c"], d["fell_min"], tau), 12, DIM)
        ly += 50
    picture(os.path.join(OUT, "doors.png"), 1460, 640, "A door, and the room's fast time constant",
            "The doors that took the room down 2 C or more in under forty minutes; the air is warmed back by the walls and the furniture", b)


def hours_fig():
    x, y, w, h = 130, 130, 1150, 300
    cold, warm = [0] * 24, [0] * 24
    for e in FIT["events"]:
        hr = time.localtime(e["from"] + 600).tm_hour
        (cold if e["kind"] == "cold" else warm)[hr] += 1
    top = max(max(cold), max(warm), 1) + 1
    bw = w / 24
    Y = lambda v: y + h - v / top * h
    b = '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" rx="6"/>' % (x - 70, y - 40, w + 70 + 60, h + 100, PANEL)
    b += text(x - 56, y - 16, "EVENTS BY THE HOUR THEY BEGAN, local time, all ten days", 15, DIM, weight=700)
    for v in range(0, top + 1):
        b += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x, x + w, Y(v), Y(v), FAINT) + text(x - 8, Y(v) + 5, "%d" % v, 13, DIM, "end")
    for hr in range(24):
        bx = x + hr * bw
        for j, (vals, col) in enumerate(((cold, BLUE), (warm, ORANGE))):
            v = vals[hr]
            if v:
                bx0 = bx + 4 + j * (bw / 2 - 3)
                b += '<path d="M%.1f %.1f V%.1f Q%.1f %.1f %.1f %.1f H%.1f Q%.1f %.1f %.1f %.1f V%.1f Z" fill="%s"/>' % (
                    bx0, Y(0), Y(v) + 4, bx0, Y(v), bx0 + 4, Y(v), bx0 + bw / 2 - 9, bx0 + bw / 2 - 5, Y(v), bx0 + bw / 2 - 5, Y(v) + 4, Y(0), col)
        if hr % 2 == 0:
            b += text(bx + bw / 2, y + h + 22, "%02d" % hr, 13, DIM, "middle")
    b += '<rect x="%d" y="%d" width="14" height="14" fill="%s" rx="2"/>' % (x + 10, y + h + 40, BLUE) + text(x + 32, y + h + 52, "cold: the room fell faster than the balance allows (a door, a window)", 13, INK)
    b += '<rect x="%d" y="%d" width="14" height="14" fill="%s" rx="2"/>' % (x + 620, y + h + 40, ORANGE) + text(x + 642, y + h + 52, "warm: it rose faster (an oven, the sun, people)", 13, INK)
    picture(os.path.join(OUT, "hours.png"), 1400, 560, "When the house does what the balance does not", "%d stretches, %d cold and %d warm" % (
        len(FIT["events"]), sum(cold), sum(warm)), b)


def stations_fig():
    pairs = [l.split("\t") for l in open(os.path.join(OUT, "stations.tsv")) if l[0].isdigit()]
    by = {}
    for p in pairs:
        by.setdefault(time.localtime(int(p[0])).tm_hour, []).append(float(p[1]) - float(p[2]))
    x, y, w, h = 130, 130, 1150, 300
    lo, hi = -1.5, 1.5
    Y = lambda v: y + h - (v - lo) / (hi - lo) * h
    bw = w / 24
    b = '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" rx="6"/>' % (x - 70, y - 40, w + 70 + 60, h + 120, PANEL)
    b += text(x - 56, y - 16, "BOEING FIELD LESS SEATAC, the mean of each hour's pair of observations, local time", 15, DIM, weight=700)
    for v in (-1.5, -1, -0.5, 0, 0.5, 1, 1.5):
        b += '<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x, x + w, Y(v), Y(v), DIM if v == 0 else FAINT) + text(x - 8, Y(v) + 5, "%+.1f C" % v, 13, DIM, "end")
    for hr in range(24):
        vs = by.get(hr, [])
        if not vs:
            continue
        m = sum(vs) / len(vs)
        bx = x + hr * bw + 6
        top, bot = (Y(m), Y(0)) if m >= 0 else (Y(0), Y(m))
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" rx="3"/>' % (bx, top, bw - 12, max(1.5, bot - top), BLUE if m >= 0 else ORANGE)
        if hr % 2 == 0:
            b += text(x + hr * bw + bw / 2, y + h + 22, "%02d" % hr, 13, DIM, "middle")
    allv = [float(p[1]) - float(p[2]) for p in pairs]
    mean = sum(allv) / len(allv)
    sd = math.sqrt(sum((v - mean) ** 2 for v in allv) / len(allv))
    b += text(x, y + h + 56, "%d hours paired, 14 to 27 November: Boeing Field %+.2f C on average, standing %.2f C apart from SeaTac in a given hour, %+.1f to %+.1f at the extremes" % (
        len(allv), mean, sd, min(allv), max(allv)), 13, INK)
    picture(os.path.join(OUT, "stations.png"), 1400, 560, "Two airports' air", "Boeing Field (KBFI) is the nearer, and it is warmer in the afternoon", b)


def house_fig():
    """The model as a picture: what goes in, the one store, what goes out, and the fast air."""
    b = ""
    box = lambda x, y, w, h, col: '<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, w, h, PANEL, col)
    arrow = lambda x1, y1, x2, y2, col, wd=6: ('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="%d"/>' % (x1, y1, x2 - (12 if x2 > x1 else -12 if x2 < x1 else 0), y2 - (12 if y2 > y1 else -12 if y2 < y1 else 0), col, wd)
                                              + '<path d="M%d %d L%d %d L%d %d Z" fill="%s"/>' % ((x2, y2, x2 - 16, y2 - 9, x2 - 16, y2 + 9, col) if x2 > x1 else (x2, y2, x2 - 9, y2 - 16, x2 + 9, y2 - 16, col) if y2 > y1 else (x2, y2, x2 + 16, y2 - 9, x2 + 16, y2 + 9, col)))
    b += box(470, 190, 480, 300, YELLOW)
    b += text(710, 232, "THE ROOM", 22, YELLOW, "middle", 700)
    b += text(710, 266, "the air, the walls, the floor, the furniture", 14, DIM, "middle")
    b += text(710, 318, "C = %.2f MJ/C" % FIT["c_mj_c"], 26, INK, "middle", 700)
    b += text(710, 348, "the joules that warm it a degree", 14, DIM, "middle")
    b += text(710, 400, "tau = C / UA = %.1f hours" % FIT["tau_h"], 20, INK, "middle", 700)
    b += text(710, 428, "the air alone, after a door: back in about %d minutes" % round(FIT["door_tau_min"] or 0), 14, DIM, "middle")
    b += text(710, 456, "(warmed by what is around it, which kept its heat)", 13, DIM, "middle")
    b += box(60, 160, 300, 110, ORANGE) + text(210, 202, "THE FLEET", 18, ORANGE, "middle", 700) + text(210, 230, "P, read each five minutes", 14, INK, "middle") + text(210, 252, "450 to 1,350 W this week", 13, DIM, "middle")
    b += arrow(360, 215, 470, 250, ORANGE)
    b += box(60, 300, 300, 90, VIOLET) + text(210, 338, "WHAT NOTHING READS", 16, VIOLET, "middle", 700) + text(210, 364, "P0 = %.0f W, people, the kitchen, the rest" % FIT["p0_w"], 13, INK, "middle")
    b += arrow(360, 345, 470, 340, VIOLET)
    b += box(60, 420, 300, 100, YELLOW) + text(210, 458, "THE SUN", 16, YELLOW, "middle", 700) + text(210, 484, "S x sun = %.0f W x the index" % FIT["sun_w"], 13, INK, "middle") + text(210, 504, "about %.0f W at a clear noon now" % (FIT["sun_w"] * 0.37), 13, DIM, "middle")
    b += arrow(360, 470, 470, 430, YELLOW)
    b += box(1060, 260, 300, 160, BLUE) + text(1210, 300, "THE OUTSIDE", 18, BLUE, "middle", 700) + text(1210, 328, "To: Boeing Field (KBFI)", 14, INK, "middle") + text(1210, 352, "1 to 15 C this week", 13, DIM, "middle")
    b += arrow(950, 340, 1060, 340, BLUE, 8)
    b += text(1005, 312, "UA (T - To)", 15, INK, "middle", 700) + text(1005, 380, "UA = %.0f W/C" % FIT["ua_w_c"], 15, INK, "middle") + text(1005, 400, "through the walls", 12, DIM, "middle")
    b += text(710, 560, "C dT/dt  =  P  +  P0  +  S sun  -  UA (T - To)", 24, INK, "middle", 700)
    b += text(710, 592, "and the room settles at  To + (P + P0 + S sun) / UA, a time constant after a change", 15, DIM, "middle")
    picture(os.path.join(OUT, "house.png"), 1420, 640, "The house, as the fit has it", "One store of heat, three ways in, one way out; every figure fitted from the ten days", b)


if __name__ == "__main__":
    sc = scores()
    json.dump(sc, open(os.path.join(OUT, "compare.json"), "w"), indent=1)
    for k, v in sc.items():
        print("%-7s %s" % (k, "  ".join("%sh %.2f (%+.2f)" % (h, v[h][0], v[h][1]) for h in ("1", "3", "6", "12"))))
    week()
    predict_fig(sc)
    example()
    days_fig()
    doors_fig()
    hours_fig()
    stations_fig()
    house_fig()
    print("pictures in", OUT)
