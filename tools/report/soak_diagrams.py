#!/usr/bin/env python3
"""soak_diagrams.py [DIR] -- the drawings of *The Soak* (docs/hearth-soak-lab-report.md), from what hearth_soak.py
left in DIR (docs/hearth-soak): soak.json and curves.tsv. Reads nothing of the live queue.

Paul, 6 December 2026: "Please provide example calcualtions of last nights time constant calculations and show the
new orrery values and diagrams. in fact, diagram create animations, with 1 or two diagrams per paragraph."

Twenty-one drawings on the attention report's canvas, so the house's colours, boxes and arrows read the same in light
and dark. Most move, with CSS inside the figure: lines that draw themselves along the hours they cover, heat as dots
travelling the way it flows, a tub that fills and a sponge that gives back, the two stores' current turning round at
night. A reader who asks for reduced motion sees each one still, at its most telling moment. Every number is the
report's own; a sketch says so in its caption.

ONE COLOUR, ONE THING, IN EVERY DRAWING: the room as measured is ink (it is the truth the others are judged by); the
outside is dim; the fleet's watts orange; the walls and the heat they give back yellow; Orrery's one store as it is
today grey and dashed; the one store asked again for the hours, blue; the two stores, green. Every line is named at
its end as well, so no reader needs the colour alone (the palette passed the dataviz validator in light and dark; its
green and yellow are under 3:1 on the light page, which is why the names are always written).

    python3 tools/report/soak_diagrams.py [docs/hearth-soak]
"""
import importlib.util
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


AD = load_mod("attention_diagrams", os.path.join(HERE, "attention_diagrams.py"))
C = AD.C
L, R = 20, 880
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "hearth-soak")
D = json.load(open(os.path.join(OUT, "soak.json")))
HD = D["hand"]
FT = D["fits"]["train"]
FW = D["fits"]["whole"]
ORR = D["orrery"]

ROOM, OUTS, FLEET, WALLS, OLD, HOURS, TWO = "var(--ink)", "var(--dim)", "var(--s2)", "var(--s4)", "var(--dim)", "var(--s1)", "var(--s3)"


def rows():
    out = []
    for l in open(os.path.join(OUT, "curves.tsv")):
        if l.startswith("#"):
            continue
        w = l.rstrip("\n").split("\t")
        f = lambda s: float(s) if s else None
        out.append({"t": int(w[0]), "room": f(w[1]), "To": f(w[2]), "P": f(w[3]), "sun": f(w[4]), "event": w[5] == "1", "walls": f(w[6]),
                    "soak": f(w[7]), "orrery": f(w[8]), "hours": f(w[9]), "two": f(w[10]), "two_walls": f(w[11])})
    return out


RW = rows()


def at(y, mo, d, h, mi):
    return int(time.mktime((y, mo, d, h, mi, 0, 0, 0, -1)))


def hm(t):
    return time.strftime("%H:%M", time.localtime(t))


def n(x, d=0):
    return ("{:,.%df}" % d).format(x)


# ---- motion -------------------------------------------------------------------------------------------------------

def slots(nn):
    p = 100.0 / nn
    return "@keyframes sk-slot%d { 0%%, %.2f%% { opacity: 1; } %.2f%%, 100%% { opacity: 0; } }\n.plf .sk-slot%d { animation: sk-slot%d var(--dur, 12s) step-end infinite; animation-delay: var(--d, 0s); }\n" % (
        nn, p - 0.01, p, nn, nn)


MOTION = """<style>
@keyframes sk-draw { 0% { stroke-dashoffset: 1; } 60%, 100% { stroke-dashoffset: 0; } }
@keyframes sk-go { 0% { transform: translate(0px, 0px); opacity: 0; } 10% { opacity: 1; } 85% { opacity: 1; } 100% { transform: translate(var(--dx, 0px), var(--dy, 0px)); opacity: 0; } }
@keyframes sk-pulse { 0%, 100% { opacity: .35; } 50% { opacity: 1; } }
@keyframes sk-lit { 0%, 100% { opacity: .25; } 5%, 30% { opacity: 1; } 36% { opacity: .25; } }
@keyframes sk-grow { 0% { transform: scaleX(0); } 35%, 100% { transform: scaleX(1); } }
@keyframes sk-rise { 0% { transform: scaleY(0); } 35%, 100% { transform: scaleY(1); } }
@keyframes sk-level { 0%, 100% { transform: scaleY(var(--a, 1)); } 50% { transform: scaleY(var(--b, 1)); } }
@keyframes sk-march { to { stroke-dashoffset: -24; } }
.plf .sk-draw { stroke-dasharray: 1; stroke-dashoffset: 1; animation: sk-draw var(--dur, 10s) linear infinite; animation-delay: var(--d, 0s); }
.plf .sk-go { animation: sk-go var(--dur, 3s) linear infinite; animation-delay: var(--d, 0s); }
.plf .sk-pulse { animation: sk-pulse var(--dur, 2.4s) ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .sk-lit { animation: sk-lit var(--dur, 12s) ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .sk-grow { transform-box: fill-box; transform-origin: left center; animation: sk-grow var(--dur, 7s) ease-out infinite; animation-delay: var(--d, 0s); }
.plf .sk-rise { transform-box: fill-box; transform-origin: center bottom; animation: sk-rise var(--dur, 7s) ease-out infinite; animation-delay: var(--d, 0s); }
.plf .sk-level { transform-box: fill-box; transform-origin: center bottom; animation: sk-level var(--dur, 8s) ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .sk-march { stroke-dasharray: 6 6; animation: sk-march var(--dur, 1.2s) linear infinite; }
.plf .sk-march.back { animation-direction: reverse; }
.plf g.col rect { fill: transparent; } .plf g.col:hover rect { fill: var(--ink); opacity: .07; }
""" + slots(2) + slots(4) + slots(6) + """@media (prefers-reduced-motion: reduce) {
  .plf .sk-draw { animation: none; stroke-dashoffset: 0; }
  .plf .sk-go { animation: none; opacity: 0; }
  .plf .sk-pulse, .plf .sk-lit { animation: none; opacity: 1; }
  .plf .sk-grow, .plf .sk-rise, .plf .sk-level, .plf .sk-march { animation: none; transform: none; }
  .plf .sk-slot2, .plf .sk-slot4, .plf .sk-slot6 { animation: none; opacity: 0; }
  .plf .sk-slot2.keep, .plf .sk-slot4.keep, .plf .sk-slot6.keep { opacity: 1; }
}
</style>"""


def raw(c, s):
    c.o.append(s)


def svg_of(cv, aria):
    return '<svg viewBox="0 0 900 %d" role="img" aria-label="%s">%s%s</svg>' % (cv.H, AD.e(aria), AD.DEFS, "".join(cv.o))


def slot_group(c, k, nn, dur, body, keep=False):
    """Everything drawn by body() shown in the k-th of nn equal parts of a dur-second loop."""
    raw(c, '<g class="sk-slot%d%s" style="--dur:%ss;--d:%.2fs">' % (nn, " keep" if keep else "", dur, k * dur / nn - dur))
    body()
    raw(c, "</g>")


def dots(c, x1, y1, x2, y2, col, k=4, dur=3.0, r=3.5, delay=0.0):
    """k dots travelling from (x1, y1) to (x2, y2), evenly spaced in time: heat going the way it goes."""
    for i in range(k):
        raw(c, '<circle class="sk-go" cx="%.1f" cy="%.1f" r="%s" style="fill:%s;--dx:%.1fpx;--dy:%.1fpx;--dur:%ss;--d:%.2fs"/>' % (
            x1, y1, r, col, x2 - x1, y2 - y1, dur, delay + i * dur / k))


def tline(c, x1, y1, x2, y2, col, sw=2.0, dash=None, cls="", style=""):
    raw(c, '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="%s" style="stroke:%s;stroke-width:%s%s;%s"/>' % (
        x1, y1, x2, y2, cls, col, sw, ";stroke-dasharray:%s" % dash if dash else "", style))


def text(c, x, y, s, size=11.5, col="var(--dim)", a="start", w=400, cls="", style=""):
    raw(c, '<text x="%.1f" y="%.1f" text-anchor="%s" class="halo %s" style="font-size:%spx;fill:%s;font-weight:%d;%s">%s</text>' % (
        x, y, {"s": "start", "m": "middle", "e": "end"}.get(a, a), cls, size, col, w, style, AD.e(s)))


# ---- a chart --------------------------------------------------------------------------------------------------------

class Plot:
    def __init__(s, c, x, y, w, h, t0, t1, v0, v1):
        s.c, s.x, s.y, s.w, s.h, s.t0, s.t1, s.v0, s.v1 = c, x, y, w, h, t0, t1, v0, v1
        Plot.n = getattr(Plot, "n", 0) + 1
        s.clip = "pc%d_%d" % (Plot.n, int(x * 7 + y * 13 + w))
        raw(c, '<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath>' % (s.clip, x, y - 2, w, h + 4))

    def X(s, t):
        return s.x + s.w * (t - s.t0) / (s.t1 - s.t0)

    def Y(s, v):
        return s.y + s.h * (1 - (v - s.v0) / (s.v1 - s.v0))

    def ygrid(s, step, fmt="{:g}", unit="", first=None):
        v = first if first is not None else math.ceil(s.v0 / step) * step
        while v <= s.v1 + 1e-9:
            y = s.Y(v)
            tline(s.c, s.x, y, s.x + s.w, y, "var(--line)", 1)
            text(s.c, s.x - 6, y + 4, fmt.format(v) + unit, 10.5, "var(--dim)", "e")
            v += step

    def tgrid(s, every_h=6, days=True, label_every=None):
        lt = time.localtime(s.t0)
        t = s.t0 - lt.tm_min * 60 - lt.tm_sec
        while time.localtime(t).tm_hour % every_h:
            t += 3600
        while t <= s.t1:
            x = s.X(t)
            h = time.localtime(t).tm_hour
            tline(s.c, x, s.y, x, s.y + s.h, "var(--line)", 1.6 if h == 0 else 1)
            text(s.c, x, s.y + s.h + 14, time.strftime("%H:%M", time.localtime(t)), 10, "var(--dim)", "m")
            if days and h == 0:
                text(s.c, x + 4, s.y + 11, time.strftime("%a %-d Dec", time.localtime(t)), 10.5, "var(--ink)", "s", 600)
            t += every_h * 3600

    def d(s, pts):
        out, pen = [], False
        for t, v in pts:
            if v is None:
                pen = False
                continue
            out.append("%s%.1f,%.1f" % ("L" if pen else "M", s.X(t), s.Y(v)))
            pen = True
        return "".join(out)

    def line(s, pts, col, sw=2.0, dash=None, draw=None, delay=0.0, op=None):
        cls = ' class="sk-draw" pathLength="1"' if draw else ""
        st = "fill:none;stroke:%s;stroke-width:%s;stroke-linejoin:round;stroke-linecap:round" % (col, sw)
        if draw:
            st += ";--dur:%ss;--d:%ss" % (draw, delay)
        if op is not None:
            st += ";opacity:%s" % op
        if dash and not draw:
            st += ";stroke-dasharray:%s" % dash
        if dash and draw:
            # a dashed line that also draws itself: the dash is drawn by a mask of the same path
            mid = "m%d" % (abs(hash((s.x, s.y, col, len(pts), dash))) % 10 ** 8)
            raw(s.c, '<mask id="%s"><path d="%s" class="sk-draw" pathLength="1" style="fill:none;stroke:#fff;stroke-width:%s;--dur:%ss;--d:%ss"/></mask>' % (
                mid, s.d(pts), sw + 4, draw, delay))
            raw(s.c, '<path d="%s" mask="url(#%s)" clip-path="url(#%s)" style="fill:none;stroke:%s;stroke-width:%s;stroke-dasharray:%s%s"/>' % (
                s.d(pts), mid, s.clip, col, sw, dash, ";opacity:%s" % op if op is not None else ""))
            return
        raw(s.c, '<path d="%s"%s clip-path="url(#%s)" style="%s"/>' % (s.d(pts), cls, s.clip, st))

    def area(s, pts, col, base, op=0.35, cls="", style=""):
        good = [(t, v) for t, v in pts if v is not None]
        if not good:
            return
        d = "M%.1f,%.1f" % (s.X(good[0][0]), s.Y(base)) + "".join("L%.1f,%.1f" % (s.X(t), s.Y(v)) for t, v in good) + "L%.1f,%.1fZ" % (s.X(good[-1][0]), s.Y(base))
        raw(s.c, '<path d="%s" class="%s" style="fill:%s;opacity:%s;stroke:none;%s"/>' % (d, cls, col, op, style))

    def band(s, a, b, col="var(--dim)", op=0.13, label=None, ly=None, la="m", lc="var(--dim)"):
        x1, x2 = s.X(max(a, s.t0)), s.X(min(b, s.t1))
        raw(s.c, '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" style="fill:%s;opacity:%s"/>' % (x1, s.y, max(1, x2 - x1), s.h, col, op))
        if label:
            text(s.c, (x1 + x2) / 2 if la == "m" else (x1 + 3 if la == "s" else x2 - 3), ly if ly is not None else s.y + 24, label, 10, lc, la)

    def hline(s, v, col, label=None, dash="5 4", la="e", sw=1.3, below=False):
        y = s.Y(v)
        tline(s.c, s.x, y, s.x + s.w, y, col, sw, dash)
        if label:
            text(s.c, s.x + s.w - 4 if la == "e" else s.x + 4, y + 13 if below else y - 4, label, 10, col if col != "var(--line)" else "var(--dim)", la)

    def hover(s, cols, every=3):
        """A column a half hour wide for each third line, its values in a tooltip: the chart's hover layer."""
        for i in range(0, len(cols), every):
            t, tip = cols[i]
            w = s.w * (every * 600) / (s.t1 - s.t0)
            raw(s.c, '<g class="col"><title>%s</title><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></g>' % (AD.e(tip), s.X(t) - w / 2, s.y, w, s.h))


def tip(r):
    f = lambda v, u, d=2: "—" if v is None else ("%." + str(d) + "f%s") % (v, u)
    return "%s %s\nthe room %s, the walls %s\noutside %s, fleet %s%s" % (
        time.strftime("%a %-d Dec", time.localtime(r["t"])), hm(r["t"]), f(r["room"], " °C"), f(r["walls"], " °C"), f(r["To"], " °C", 1), f(r["P"], " W", 0),
        "\nthe walls give %+.0f W" % r["soak"] if r["soak"] is not None else "")


def pts(key, a=None, b=None):
    return [(r["t"], r[key]) for r in RW if (a is None or r["t"] >= a) and (b is None or r["t"] <= b)]


W0, W1 = RW[0]["t"], RW[-1]["t"]
FT0, FT1 = at(2026, 12, 4, 20, 8), at(2026, 12, 5, 20, 8)
WIN = D["windows"]
EVENTS = []
for r in RW:
    if r["event"]:
        if EVENTS and r["t"] - EVENTS[-1][1] <= 600:
            EVENTS[-1][1] = r["t"]
        else:
            EVENTS.append([r["t"], r["t"]])
BOOT = (RW[0]["t"], at(2026, 12, 4, 22, 30))
ST = HD["stretches"]


# ---- 1. the forty hours (animated) ----------------------------------------------------------------------------------

def d_story(c):
    p = Plot(c, 64, 26, 790, 168, W0, W1, 24.5, 29.0)
    p.ygrid(1, "{:g}", " °C")
    p.tgrid(6)
    p.band(FT0, FT1, "var(--s2)", 0.08, "full tilt, 24 hours", p.y + p.h - 6, la="e", lc="var(--s2)")
    for a, b in EVENTS:
        p.band(a - 300, b + 300, "var(--dim)", 0.16)
    p.hline(27.2, "var(--s2)", "ceiling 27.2 °C (81 °F)")
    p.hline(26.7, "var(--dim)", "target 26.7 °C (80 °F)", la="s", below=True)
    p.line(pts("room"), ROOM, 2.2, draw=14)
    marks = (("1", WIN["ft_steady"], "full tilt's night: flat at 27.6 °C on 1,271 W"),
             ("2", WIN["night"], "the watts cut: the room falls 2.3 °C"),
             ("3", WIN["recovery"], "the morning: back to 26.7 °C in 4.8 h"))
    for i, (k, (a, b), lab) in enumerate(marks):
        x1, x2 = p.X(a), p.X(b)
        raw(c, '<g class="sk-lit" style="--dur:14s;--d:%.1fs">' % (i * 4.2 + 0.5))
        raw(c, '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" style="fill:none;stroke:var(--s1);stroke-width:2.2"/>' % (x1, p.y + 2, x2 - x1, p.h - 4))
        raw(c, '<circle cx="%.1f" cy="%.1f" r="9" style="fill:var(--s1)"/>' % ((x1 + x2) / 2, p.y - 8 + 0))
        text(c, (x1 + x2) / 2, p.y - 4, k, 11, "var(--base)", "m", 700, style="paint-order:normal;stroke:none")
        raw(c, "</g>")
    q = Plot(c, 64, 226, 790, 70, W0, W1, 0, 1500)
    q.ygrid(500, "{:,.0f}", " W")
    q.area(pts("P"), FLEET, 0, 0.45)
    q.line(pts("P"), FLEET, 1.4, draw=14)
    text(c, q.x + 6, q.y + 12, "the fleet's watts", 10.5, "var(--ink)", "s", 600)
    q.tgrid(6, days=False)
    for i, (k, (a, b), lab) in enumerate(marks):
        text(c, 64 + 263 * i, 330, "%s  %s" % (k, lab), 11.5, "var(--ink)", "s", 600)
    p.hover([(r["t"], tip(r)) for r in RW])


# ---- 2. the record ------------------------------------------------------------------------------------------------

def d_record(c):
    p = Plot(c, 64, 20, 790, 160, W0, W1, 24.5, 29.0)
    p.ygrid(1, "{:g}", " °C")
    p.tgrid(6)
    p.band(*BOOT, "var(--dim)", 0.10, "restarting", p.y + p.h - 8)
    for a, b in EVENTS:
        p.band(a - 300, b + 300, "var(--dim)", 0.18)
    p.hline(27.2, "var(--s2)", "ceiling 27.2 °C")
    p.hline(26.7, "var(--dim)", "target 26.7 °C", la="s", below=True)
    p.line(pts("room"), ROOM, 2)
    notes = ((at(2026, 12, 5, 12, 10), 25.9, "a window: 28.0 → 26.6 °C", "m"),
             (at(2026, 12, 5, 19, 0), 28.72, "28.5 °C, 83.3 °F", "m"),
             (at(2026, 12, 6, 6, 50), 25.6, "lowest 25.85 °C at 06:45", "m"),
             (at(2026, 12, 6, 12, 5), 25.55, "a door", "m"))
    for t, v, s, a in notes:
        text(c, p.X(t), p.Y(v), s, 10.5, "var(--ink)", a)
    text(c, p.X(at(2026, 12, 5, 3, 0)), p.Y(27.9), "the room", 11, ROOM, "m", 650)
    q = Plot(c, 64, 214, 790, 70, W0, W1, 0, 12)
    q.ygrid(4, "{:g}", " °C")
    q.line(pts("To"), OUTS, 1.6, dash="4 3")
    text(c, q.x + 6, q.y + 12, "outside, Boeing Field", 10.5, "var(--ink)", "s", 600)
    q.tgrid(6, days=False)
    w = Plot(c, 64, 318, 790, 80, W0, W1, 0, 1500)
    w.ygrid(500, "{:,.0f}", " W")
    w.area(pts("P"), FLEET, 0, 0.45)
    w.line(pts("P"), FLEET, 1.3)
    text(c, w.x + 6, w.y + 12, "the fleet's watts", 10.5, "var(--ink)", "s", 600)
    for t, s, dy, a in ((at(2026, 12, 5, 20, 8), "full tilt ends: the hold sheds", 12, "e"), (at(2026, 12, 6, 2, 41), "calber does not wake", 44, "s"),
                        (at(2026, 12, 6, 4, 48), "all it may add: bosporus needs a hand", 28, "e")):
        tline(c, w.X(t), w.y, w.X(t), w.y + w.h, "var(--ink)", 1, "2 3")
        text(c, w.X(t) + (3 if a == "s" else -3), w.y + dy, s, 10, "var(--ink)", a)
    w.tgrid(6, days=False)
    p.hover([(r["t"], tip(r)) for r in RW])


# ---- 3. like you're five: the tub (animated) -----------------------------------------------------------------------

def tub(c, x, y, w, h, level, col="var(--s2)", leak=True, tap=True, tap_k=4, sponge=None, level_b=None, label=True):
    """A tub of warmth: the water is the heat in the room, the tap the fleet, the hole the walls' loss."""
    raw(c, '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f" style="fill:none;stroke:var(--ink);stroke-width:2.5;stroke-linejoin:round"/>' % (
        x, y, x, y + h, x + w, y + h, x + w, y))
    wh = h * level
    cls = ' class="sk-level" style="--a:1;--b:%.3f;--dur:8s"' % (level_b / level) if level_b else ""
    raw(c, '<g%s><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" style="fill:%s;opacity:.55"/></g>' % (cls, x + 2, y + h - wh, w - 4, wh - 1.5, col))
    if sponge:
        sx, sw_, sh = x + w - sponge[0] - 6, sponge[0], sponge[1]
        raw(c, '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="7" style="fill:var(--s4);stroke:var(--ink);stroke-width:1.5;opacity:.95"/>' % (sx, y + h - sh - 3, sw_, sh))
        for i in range(6):
            raw(c, '<circle cx="%.1f" cy="%.1f" r="2.4" style="fill:var(--tile);opacity:.8"/>' % (sx + 10 + (i % 3) * (sw_ - 20) / 2, y + h - sh + 8 + (i // 3) * (sh - 18)))
    if tap:
        raw(c, '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f" style="fill:none;stroke:var(--ink);stroke-width:5;stroke-linecap:round"/>' % (
            x + 18, y - 34, x + 46, y - 34, x + 46, y - 22))
        dots(c, x + 46, y - 18, x + 46, y + h - wh + 4, FLEET, tap_k, 1.4, 3.2)
    if leak:
        raw(c, '<circle cx="%.1f" cy="%.1f" r="4" style="fill:var(--tile);stroke:var(--ink);stroke-width:1.5"/>' % (x + 26, y + h))
        dots(c, x + 26, y + h + 4, x + 26, y + h + 34, "var(--s1)", 3, 1.6, 3)


def d_tub(c):
    tub(c, 70, 60, 210, 150, 0.62, level_b=0.66)
    text(c, 70 + 46, 22, "the tap: the fleet's watts", 11.5, "var(--ink)", "s", 600)
    text(c, 70 + 40, 262, "the hole: heat leaking out to the cold outside", 11.5, "var(--ink)", "s", 600)
    text(c, 70 + 105, 128, "the water: the warmth", 11.5, "var(--ink)", "m", 600)
    text(c, 70 + 105, 144, "in the room", 11.5, "var(--ink)", "m", 600)
    lines = (("A wider tub rises and falls more slowly.", "Its width is the house's heat capacity, C."),
             ("The fuller the tub, the faster it leaks.", "The leak is UA times how much warmer inside than out."),
             ("Leave the tap alone and the water settles", "where what comes in equals what leaks out."),
             ("How long it takes to get most of the way there", "is the time constant, tau = C / UA."))
    for i, (a, b) in enumerate(lines):
        y = 54 + 52 * i
        raw(c, '<circle cx="352" cy="%d" r="11" style="fill:var(--s1)"/>' % (y - 4))
        text(c, 352, y, str(i + 1), 11.5, "var(--base)", "m", 700, style="stroke:none")
        text(c, 374, y - 2, a, 13, "var(--ink)", "s", 650)
        text(c, 374, y + 15, b, 11.5, "var(--dim)")


# ---- 4. the sponge (animated) -----------------------------------------------------------------------------------------

def d_sponge(c):
    for k, (title, sub, into) in enumerate((("Full tilt: the room warmer than the sponge, and the sponge drinks", "the tap runs hard; the walls take about %s W of it" % n(round(-D["soak_ft_steady_w"], -1)), True),
                                            ("Night: the tap turned down, the room falls below the sponge", "the sponge gives the heat back to the room", False))):
        def body(title=title, sub=sub, into=into):
            text(c, 450, 24, title, 14, "var(--ink)", "m", 700)
            text(c, 450, 42, sub, 11.5, "var(--dim)", "m")
            tub(c, 300, 92, 300, 130, 0.78 if into else 0.55, tap_k=6 if into else 2, sponge=(84, 86))
            sx, sy = 300 + 300 - 84 - 6, 92 + 130 - 86 - 3
            if into:
                dots(c, 380, 170, sx + 10, sy + 40, "var(--s2)", 5, 2.0, 3.5)
            else:
                dots(c, sx + 10, sy + 40, 380, 170, "var(--s4)", 5, 2.0, 3.5)
            text(c, sx + 42, 84, "the walls, the floor, the building", 10.5, "var(--ink)", "m", 600)
        slot_group(c, k, 2, 10, body, keep=(k == 1))
    text(c, 150, 150, "the sponge is huge and slow:", 11.5, "var(--ink)", "m", 600)
    text(c, 150, 166, "it sits at %.1f °C, where the" % D["walls"]["lowest"]["walls_c"], 11.5, "var(--dim)", "m")
    text(c, 150, 182, "room has been for three weeks", 11.5, "var(--dim)", "m")
    text(c, 740, 150, "by dawn it was giving back", 11.5, "var(--ink)", "m", 600)
    text(c, 740, 166, "about %s W, nearly as much as" % n(D["walls"]["lowest"]["soak_w"]), 11.5, "var(--dim)", "m")
    text(c, 740, 182, "the whole fleet at night", 11.5, "var(--dim)", "m")


# ---- 5. the story in four pictures (animated) ------------------------------------------------------------------------

def d_four(c):
    w = (R - L) / 4
    walls = D["walls"]
    frames = (("1  full tilt's night", "tap %s W, room %.1f °C" % (n(ST["ft_steady"]["P_w"]), ST["ft_steady"]["room_c"]), "the sponge drinks %s W" % n(round(-D["soak_ft_steady_w"], -1)), 0.72, 6, True),
              ("2  the hot evening", "28.5 °C: over the ceiling", "the sponge drinks %s W" % n(round(-walls["full_tilt_ended"]["soak_w"], -1)), 0.86, 6, True),
              ("3  the tap turned down", "%s W at night, room falls" % n(ST["clean_cool"]["P_w"]), "the sponge gives %s W by dawn" % n(walls["lowest"]["soak_w"]), 0.42, 2, False),
              ("4  the morning", "tap %s W, back in %.1f h" % (n(ST["recovery"]["P_w"]), ST["recovery"]["hours"]), "the sponge still helps", 0.62, 5, False))
    for i, (h, a, b, lev, k, into) in enumerate(frames):
        x = L + i * w
        raw(c, '<g class="sk-lit" style="--dur:16s;--d:%.1fs">' % (i * 4))
        raw(c, '<rect x="%.1f" y="6" width="%.1f" height="246" rx="8" style="fill:var(--tile);stroke:var(--s1);stroke-width:2.2"/>' % (x + 4, w - 10))
        raw(c, "</g>")
        text(c, x + 16, 28, h, 13, "var(--ink)", "s", 700)
        tub(c, x + 34, 82, w - 80, 104, lev, tap_k=k, sponge=(46, 52))
        if i == 1:
            tline(c, x + 30, 82 + 104 * 0.2, x + w - 42, 82 + 104 * 0.2, "var(--s2)", 1.4, "4 3")
        sx, sy = x + 34 + w - 80 - 46 - 6, 82 + 104 - 52 - 3
        if into:
            dots(c, x + 70, 150, sx + 6, sy + 24, "var(--s2)", 3, 2.2, 3)
        else:
            dots(c, sx + 6, sy + 24, x + 70, 150, "var(--s4)", 3, 2.2, 3)
        text(c, x + 16, 236, a, 11, "var(--ink)", "s", 600)
        text(c, x + 16, 250 - 0, "", 1)
        text(c, x + w / 2 - 3, 76, b, 10.5, "var(--dim)", "m")


# ---- 6. two buckets (animated) -----------------------------------------------------------------------------------------

def d_buckets(c):
    two = FT["two"]
    for k, (title, back) in enumerate((("full tilt: the room is warmer than the walls, heat flows into them", False),
                                       ("night: the room falls below the walls, heat flows back", True))):
        def body(title=title, back=back):
            text(c, 450, 22, title, 13, "var(--ink)", "m", 700)
            # the room: small and quick
            raw(c, '<path d="M150,70 L150,200 L290,200 L290,70" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>')
            lv = 0.80 if not back else 0.48
            raw(c, '<rect x="152" y="%.1f" width="136" height="%.1f" style="fill:var(--s2);opacity:.55"/>' % (200 - 130 * lv, 130 * lv - 1.5))
            # the walls: wide and slow
            raw(c, '<path d="M470,60 L470,200 L800,200 L800,60" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>')
            raw(c, '<rect x="472" y="%.1f" width="326" height="%.1f" style="fill:var(--s4);opacity:.6"/>' % (200 - 140 * 0.62, 140 * 0.62 - 1.5))
            # the pipe between them
            raw(c, '<rect x="290" y="180" width="180" height="14" style="fill:var(--tile);stroke:var(--ink);stroke-width:1.5"/>')
            raw(c, '<line x1="296" y1="187" x2="464" y2="187" class="sk-march%s" style="stroke:%s;stroke-width:4"/>' % (" back" if back else "", "var(--s4)" if back else "var(--s2)"))
            text(c, 380, 214, "H = %s W per °C between them" % n(two["H"]), 11, "var(--ink)", "m", 600)
            tub_tap = 6 if not back else 2
            raw(c, '<path d="M168,36 L196,36 L196,48" style="fill:none;stroke:var(--ink);stroke-width:5;stroke-linecap:round"/>')
            dots(c, 196, 52, 196, 200 - 130 * lv + 4, FLEET, tub_tap, 1.4, 3.2)
            raw(c, '<circle cx="170" cy="200" r="4" style="fill:var(--tile);stroke:var(--ink);stroke-width:1.5"/>')
            dots(c, 170, 204, 170, 232, "var(--s1)", 3, 1.6, 3)
        slot_group(c, k, 2, 10, body, keep=(k == 1))
    text(c, 220, 252, "the room: %.1f MJ/°C" % (two["Ca"] / 1e6), 12, "var(--ink)", "m", 700)
    text(c, 220, 268, "air, furniture, the walls' faces", 10.5, "var(--dim)", "m")
    text(c, 635, 252, "the walls and floor: %.1f MJ/°C" % (two["Cm"] / 1e6), 12, "var(--ink)", "m", 700)
    text(c, 635, 268, "the walls, the floor, the rest of the building", 10.5, "var(--dim)", "m")


# ---- 7. what changes, in one line (animated) ----------------------------------------------------------------------

def chips(c, items, y=20, h=104):
    w = (R - L - 40) / len(items)
    for i, (big, small, sub, tone) in enumerate(items):
        x = L + i * (w + 20)
        raw(c, '<g class="sk-lit" style="--dur:%ds;--d:%.1fs">' % (3 * len(items), i * 3))
        c.box(x, y, w, h, None, (), tone)
        raw(c, "</g>")
        c.t(x + w / 2, y + 36, big, 21, "ink", "m", 700)
        c.t(x + w / 2, y + 60, small, 12, "ink", "m", 600)
        c.t(x + w / 2, y + 80, sub, 10.5, "dim", "m")
        if i < len(items) - 1:
            c.a(x + w + 2, y + h / 2, x + w + 18, y + h / 2)


def d_change(c):
    one, two = FT["one"], FT["two"]
    chips(c, (("%.2f MJ/°C" % ORR["c_mj_c"], "Orrery today: one store", "tau %.0f h, judged ten minutes ahead" % ORR["tau_h"], None),
              ("%.1f MJ/°C" % (one["C"] / 1e6), "one store, for the hours", "tau %.0f h, judged 1 to 12 hours ahead" % (one["C"] / one["UA"] / 3600), "on"),
              ("%.1f + %.1f" % (two["Ca"] / 1e6, two["Cm"] / 1e6), "two stores, MJ/°C", "the room and the walls, %s W/°C apart" % n(two["H"]), "ok")))
    text(c, 450, 150, "UA %.2f W/°C, P0 %s W and the sun's %s W are kept as they are: only the heat capacity is asked again." % (ORR["ua_w_c"], n(ORR["p0_w"]), n(ORR["sun_w"])), 11.5, "var(--dim)", "m")


# ---- 8. one store as a circuit (animated) --------------------------------------------------------------------------

def d_circuit1(c):
    # source -> node T -> resistor -> To; capacitor from T down to ground
    raw(c, '<circle cx="120" cy="110" r="30" style="fill:var(--tile);stroke:var(--ink);stroke-width:2"/>')
    text(c, 120, 106, "P + P0", 12, "var(--ink)", "m", 700)
    text(c, 120, 121, "+ S·sun", 11, "var(--ink)", "m", 600)
    tline(c, 150, 110, 420, 110, "var(--ink)", 2)
    raw(c, '<circle cx="420" cy="110" r="6" style="fill:var(--ink)"/>')
    text(c, 420, 92, "T, the room", 12.5, "var(--ink)", "m", 700)
    # resistor zigzag
    zz = "M420,110 L520,110 " + "".join("L%d,%d " % (530 + 12 * i, 98 if i % 2 == 0 else 122) for i in range(8)) + "L630,110 L760,110"
    raw(c, '<path d="%s" style="fill:none;stroke:var(--ink);stroke-width:2;stroke-linejoin:round"/>' % zz)
    text(c, 580, 88, "1/UA = %.4f °C per W" % (1 / ORR["ua_w_c"]), 11.5, "var(--ink)", "m", 600)
    raw(c, '<circle cx="790" cy="110" r="30" style="fill:var(--tile);stroke:var(--dim);stroke-width:2"/>')
    text(c, 790, 107, "To", 13, "var(--ink)", "m", 700)
    text(c, 790, 122, "outside", 10.5, "var(--dim)", "m")
    # capacitor
    tline(c, 420, 110, 420, 176, "var(--ink)", 2)
    tline(c, 392, 176, 448, 176, "var(--ink)", 3)
    tline(c, 392, 188, 448, 188, "var(--ink)", 3)
    tline(c, 420, 188, 420, 222, "var(--ink)", 2)
    for i in range(3):
        tline(c, 404 + 6 * i, 222 + 5 * i, 436 - 6 * i, 222 + 5 * i, "var(--ink)", 2)
    text(c, 462, 186, "C = %.2f MJ/°C" % ORR["c_mj_c"], 12, "var(--ink)", "s", 700)
    text(c, 462, 202, "Orrery's figure: the room's store of heat", 10.5, "var(--dim)")
    dots(c, 152, 110, 414, 110, FLEET, 5, 2.4, 3.5)
    dots(c, 426, 110, 756, 110, "var(--s1)", 4, 3.0, 3.5, 0.6)
    dots(c, 420, 118, 420, 170, "var(--s4)", 2, 2.0, 3.2, 1.0)
    text(c, 280, 132, "heat in, watts", 10.5, "var(--dim)", "m")
    text(c, 680, 132, "UA (T − To) through the walls", 10.5, "var(--dim)", "m")
    text(c, 300, 186, "C dT/dt: what the", 10.5, "var(--dim)", "e")
    text(c, 300, 200, "room keeps or gives up", 10.5, "var(--dim)", "e")


# ---- 9. three experiments (animated) --------------------------------------------------------------------------------

def mini(c, x, y, w, h, a, b, v0, v1, series, title, sub, step=0.5):
    p = Plot(c, x + 34, y + 34, w - 44, h - 70, a, b, v0, v1)
    text(c, x, y + 12, title, 12.5, "var(--ink)", "s", 700)
    text(c, x, y + 27, sub, 10.5, "var(--dim)")
    p.ygrid(step, "{:.1f}")
    p.tgrid(2 if (b - a) < 6 * 3600 else 3, days=False)
    for k, sr in enumerate(series):
        pp, col, lab, dash = sr[:4]
        pos = sr[4] if len(sr) > 4 else "end"
        p.line(pp, col, 2.2 if col == ROOM else 1.8, dash=dash, draw=9, delay=0.4 * k)
        good = [q for q in pp if q[1] is not None and a <= q[0] <= b]
        if good and lab:
            q = good[0] if pos == "start" else (good[len(good) * 2 // 3] if pos == "low" else good[-1])
            text(c, p.X(q[0]) + (4 if pos == "start" else -2), p.Y(q[1]) + (14 if pos == "low" else -7), lab, 10, col if col not in (OLD,) else "var(--dim)",
                 "s" if pos == "start" else "e", 650)
    return p


def run_one(c_j, a, b, x0):
    """One store of c_j joules a degree run from x0 at a to b with the record's watts and weather."""
    o = {"UA": ORR["ua_w_c"], "P0": ORR["p0_w"], "S": ORR["sun_w"]}
    out, x = [], x0
    rs = [r for r in RW if a <= r["t"] <= b]
    for i, r in enumerate(rs):
        if i:
            r0 = rs[i - 1]
            s = r0["To"] + (r0["P"] + o["P0"] + o["S"] * r0["sun"]) / o["UA"]
            x = s + (x - s) * math.exp(-o["UA"] / c_j * (r["t"] - r0["t"]))
        out.append((r["t"], x))
    return out


def run_two(a, b, x0, w0, extra=0.0):
    """The two stores fitted before last night, run from the room x0 and the walls w0 at a to b, a minute a step."""
    two, o = FT["two"], {"UA": ORR["ua_w_c"], "P0": ORR["p0_w"] + extra, "S": ORR["sun_w"]}
    out, x, w = [], x0, w0
    rs = [r for r in RW if a <= r["t"] <= b]
    for i, r in enumerate(rs):
        if i:
            r0 = rs[i - 1]
            for _ in range(int((r["t"] - r0["t"]) // 60)):
                phi = r0["P"] + o["P0"] + o["S"] * r0["sun"]
                dx = (phi - o["UA"] * (x - r0["To"]) - two["H"] * (x - w)) / two["Ca"]
                dw = two["H"] * (x - w) / two["Cm"]
                x, w = x + 60 * dx, w + 60 * dw
        out.append((r["t"], x))
    return out


def d_three(c):
    w = (R - L) / 3
    a, b = WIN["ft_steady"]
    s = ST["ft_steady"]
    mini(c, L, 6, w - 10, 250, a, b, 27.0, 29.0, ((pts("room", a, b), ROOM, "the room", None),
                                                  (run_one(ORR["c_mj_c"] * 1e6, a, b, s["first_c"]), OLD, "one store", "5 4")),
         "1  Full tilt's night", "1,271 W held 8 h: the room stood still")
    a, b = WIN["clean_cool"]
    s = ST["clean_cool"]
    mini(c, L + w, 6, w - 10, 250, a, b, 26.0, 27.6, ((pts("room", a, b), ROOM, "the room", None, "start"),
                                                      (run_one(ORR["c_mj_c"] * 1e6, a, b, s["first_c"]), OLD, "C %.2f" % ORR["c_mj_c"], "5 4", "low"),
                                                      (run_one(HD["sim"]["c_mj_c"] * 1e6, a, b, s["first_c"]), HOURS, "C %.1f" % HD["sim"]["c_mj_c"], None)),
         "2  Last night, the watts at %s W" % n(s["P_w"]), "the room fell slower than one store says", step=0.4)
    a, b = WIN["recovery"]
    s, mo = ST["recovery"], D["morning"]
    mini(c, L + 2 * w, 6, w - 10, 250, a, b, 25.6, 27.0, ((pts("room", a, b), ROOM, "the room", None, "start"),
                                                          (run_one(ORR["c_mj_c"] * 1e6, a, b, s["first_c"]), OLD, "one store", "5 4", "low"),
                                                          (run_two(a, b, s["first_c"], mo["walls_c"]), TWO, "two stores", None, "low"),
                                                          (run_two(a, b, s["first_c"], mo["walls_c"], mo["extra_w"]["two"]), TWO, "+%s W" % n(round(mo["extra_w"]["two"], -1)), "3 3")),
         "3  This morning, %s W" % n(s["P_w"]), "faster than either: the walls, and heat nothing reads", step=0.4)


# ---- 10. last night's slope and two points (animated) --------------------------------------------------------------

def d_night(c):
    a, b = WIN["clean_cool"]
    tp = HD["two_point"]
    p = Plot(c, 70, 24, 520, 220, a - 1200, b + 1200, 26.2, 27.8)
    p.ygrid(0.2, "{:.1f}", " °C")
    p.tgrid(1, days=False)
    p.line(pts("room", a - 1200, b + 1200), ROOM, 2.4, draw=9)
    for t, v, lab in ((tp["t1"], tp["T1"], "T1 = %.2f °C at %s" % (tp["T1"], hm(tp["t1"]))), (tp["t2"], tp["T2"], "T2 = %.2f °C at %s" % (tp["T2"], hm(tp["t2"])))):
        raw(c, '<circle class="sk-pulse" cx="%.1f" cy="%.1f" r="6" style="fill:var(--s1)"/>' % (p.X(t), p.Y(v)))
        text(c, p.X(t) + (10 if t == tp["t1"] else -10), p.Y(v) + (-10 if t == tp["t1"] else 22), lab, 11, "var(--ink)", "s" if t == tp["t1"] else "e", 650)
    sl = HD["slope_night"]
    mid_t, mid_v = (a + b) / 2, ST["clean_cool"]["room_c"]
    for slope, col, lab, dash, d in ((sl["slope_c_h"], HOURS, "", None, 3),
                                     (sl["predicted_slope_c_h"], OLD, "one store of %.2f MJ/°C: %.3f °C an hour" % (ORR["c_mj_c"], sl["predicted_slope_c_h"]), "6 4", 5)):
        t1, t2 = a - 600, b + 600
        p.line([(t1, mid_v + slope * (t1 - mid_t) / 3600), (t2, mid_v + slope * (t2 - mid_t) / 3600)], col, 1.8, dash=dash, draw=9, delay=d)
    for k, (col, dash, lab) in enumerate(((HOURS, None, "the slope as measured: %.3f °C an hour" % sl["slope_c_h"]),
                                          (OLD, "6 4", "the slope one store of %.2f MJ/°C says: %.3f °C an hour" % (ORR["c_mj_c"], sl["predicted_slope_c_h"])))):
        y = p.Y(26.42) + 16 * k
        tline(c, p.x + 10, y - 4, p.x + 34, y - 4, col, 2, dash)
        text(c, p.x + 40, y, lab, 10.5, "var(--ink)", "s", 600)
    # the side card: where the room is going, far below
    c.box(612, 26, 268, 218, "Where the room was headed", ("T_ss = To + (P + P0) / UA", "    = %.2f + (%.0f + %.0f) / %.2f" % (tp["To"], tp["P"], ORR["p0_w"], ORR["ua_w_c"]),
                                                          "    = %.1f °C" % tp["T_ss"], "", "%.1f °C under the room: 3 h is only" % (tp["T1"] - tp["T_ss"]),
                                                          "the first %.0f%% of one time constant," % (100 * tp["dt_h"] / tp["tau_h"]), "so the fall looks straight.", "",
                                                          "tau = %.2f h / ln(%.2f / %.2f)" % (tp["dt_h"], tp["T1"] - tp["T_ss"], tp["T2"] - tp["T_ss"]),
                                                          "    = %.1f hours" % tp["tau_h"]), "on", 11, True)


# ---- 11. the ledger (animated) ------------------------------------------------------------------------------------

def d_ledger(c):
    x0, sc = 600, 6.6           # the zero line, and pixels a megajoule
    for i, (key, title) in enumerate((("ledger_night", "Last night, %s to %s (%.1f h): the room fell %.2f °C"),
                                      ("ledger_morning", "This morning, %s to %s (%.1f h): the room rose %.2f °C"))):
        e = HD[key]
        a, b = WIN["night"] if i == 0 else WIN["recovery"]
        y0 = 12 + i * 206
        text(c, L, y0 + 10, title % (hm(a), hm(b), e["hours"], abs(e["dT_c"])), 13, "var(--ink)", "s", 700)
        bars = (("in: the fleet", e["fleet"], FLEET), ("in: the other heat, P0", e["p0"], FLEET), ("in: the sun", e["sun"], WALLS),
                ("out: through the walls, UA (T − To)", -e["walls"], "var(--s1)"), ("what the house gave up (−) or kept (+)", e["net"], "var(--ink)"))
        j = 0
        for lab, v, col in bars:
            if abs(v) < 0.01:
                continue
            yy = y0 + 22 + 20 * j
            text(c, 240, yy + 11, lab, 11, "var(--ink)", "e", 650 if "house" in lab else 400)
            x = x0 if v > 0 else x0 + v * sc
            raw(c, '<rect class="sk-grow" x="%.1f" y="%.1f" width="%.1f" height="14" rx="3" style="fill:%s;--d:%.1fs;%s%s"/>' % (
                x, yy, max(1.0, abs(v) * sc), col, 0.3 * j, "transform-origin:right center;" if v < 0 else "", "opacity:.8" if col == "var(--ink)" else ""))
            text(c, (x + abs(v) * sc + 6) if v > 0 else x0 + 6, yy + 11, "%+.1f MJ" % v, 11, "var(--ink)", "s", 650)
            j += 1
        tline(c, x0, y0 + 18, x0, y0 + 22 + 20 * j, "var(--ink)", 1.2)
        yy = y0 + 32 + 20 * j
        text(c, L, yy, "one store of %.2f MJ/°C for %+.2f °C says %+.1f MJ, so %+.1f MJ are not explained by it." % (ORR["c_mj_c"], e["dT_c"], e["one_store"], e["unexplained"]), 11, "var(--dim)")
        text(c, L, yy + 22, "apparent heat capacity = %.1f MJ / %.2f °C =" % (e["net"], e["dT_c"]), 11.5, "var(--ink)", "s", 650)
        gx = 300
        for k, (v, col, lab) in enumerate(((e["c_apparent_mj_c"], HOURS if i == 0 else TWO, "%.1f MJ/°C, %s" % (e["c_apparent_mj_c"], "the night" if i == 0 else "the morning")),
                                           (ORR["c_mj_c"], "var(--dim)", "%.2f MJ/°C, Orrery's"% ORR["c_mj_c"]))):
            raw(c, '<rect class="sk-grow" x="%.1f" y="%.1f" width="%.1f" height="14" rx="3" style="fill:%s;--d:%.1fs"/>' % (gx, yy + 11 + 18 * k, v * 18, col, 1.4 + 0.3 * k))
            text(c, gx + v * 18 + 6, yy + 22 + 18 * k, lab, 11, "var(--ink)", "s", 600)


# ---- 12. two stores as a circuit (animated) ------------------------------------------------------------------------

def d_circuit2(c):
    two = FT["two"]
    w = D["walls"]
    for k, (title, back, ix) in enumerate((("%s, full tilt ending: the room %.2f °C, the walls %.2f °C: %s W into the walls" % (
            hm(w["full_tilt_ended"]["t"]), w["full_tilt_ended"]["room_c"], w["full_tilt_ended"]["walls_c"], n(-w["full_tilt_ended"]["soak_w"])), False, "full_tilt_ended"),
            ("%s, the lowest: the room %.2f °C, the walls %.2f °C: %s W back to the room" % (
                hm(w["lowest"]["t"]), w["lowest"]["room_c"], w["lowest"]["walls_c"], n(w["lowest"]["soak_w"])), True, "lowest"))):
        def body(title=title, back=back):
            text(c, 450, 22, title, 12.5, "var(--ink)", "m", 700)
            if back:
                dots(c, 600, 110, 366, 110, WALLS, 5, 2.2, 3.6)
            else:
                dots(c, 366, 110, 600, 110, FLEET, 5, 2.2, 3.6)
        slot_group(c, k, 2, 10, body, keep=(k == 1))
    raw(c, '<circle cx="80" cy="110" r="28" style="fill:var(--tile);stroke:var(--ink);stroke-width:2"/>')
    text(c, 80, 106, "P + P0", 11.5, "var(--ink)", "m", 700)
    text(c, 80, 120, "+ S·sun", 10.5, "var(--ink)", "m", 600)
    tline(c, 108, 110, 360, 110, "var(--ink)", 2)
    dots(c, 110, 110, 352, 110, FLEET, 4, 2.0, 3.2)
    raw(c, '<circle cx="360" cy="110" r="6" style="fill:var(--ink)"/>')
    text(c, 360, 92, "Ti, the room", 12, "var(--ink)", "m", 700)
    zz = "M360,110 L430,110 " + "".join("L%d,%d " % (440 + 12 * i, 98 if i % 2 == 0 else 122) for i in range(8)) + "L540,110 L606,110"
    raw(c, '<path d="%s" style="fill:none;stroke:var(--ink);stroke-width:2;stroke-linejoin:round"/>' % zz)
    text(c, 490, 140, "1/H, H = %s W/°C" % n(two["H"]), 11, "var(--ink)", "m", 600)
    raw(c, '<circle cx="606" cy="110" r="6" style="fill:var(--ink)"/>')
    text(c, 606, 92, "Tm, the walls", 12, "var(--ink)", "m", 700)
    for x, lab, cap in ((360, "Ca = %.1f MJ/°C" % (two["Ca"] / 1e6), "the room"), (606, "Cm = %.1f MJ/°C" % (two["Cm"] / 1e6), "the walls")):
        tline(c, x, 116, x, 176, "var(--ink)", 2)
        tline(c, x - 26, 176, x + 26, 176, "var(--ink)", 3)
        tline(c, x - 26, 188, x + 26, 188, "var(--ink)", 3)
        tline(c, x, 188, x, 214, "var(--ink)", 2)
        for i in range(3):
            tline(c, x - 14 + 5 * i, 214 + 5 * i, x + 14 - 5 * i, 214 + 5 * i, "var(--ink)", 2)
        text(c, x + 34, 186, lab, 11.5, "var(--ink)", "s", 700)
    # the room's leak to the outside, drawn down and round
    raw(c, '<path d="M320,110 L320,250 L790,250 L790,140" style="fill:none;stroke:var(--ink);stroke-width:2;stroke-linejoin:round"/>')
    raw(c, '<circle cx="320" cy="110" r="5" style="fill:var(--ink)"/>')
    zz2 = "M520,250 " + "".join("L%d,%d " % (530 + 12 * i, 238 if i % 2 == 0 else 262) for i in range(8)) + "L630,250"
    raw(c, '<path d="%s" style="fill:var(--tile);stroke:var(--ink);stroke-width:2;stroke-linejoin:round"/>' % zz2)
    text(c, 580, 280, "1/UA, UA = %.2f W/°C: the room loses heat to the outside; the walls only through the room" % ORR["ua_w_c"], 11, "var(--ink)", "m", 600)
    raw(c, '<circle cx="790" cy="114" r="26" style="fill:var(--tile);stroke:var(--dim);stroke-width:2"/>')
    text(c, 790, 111, "To", 13, "var(--ink)", "m", 700)
    text(c, 790, 125, "outside", 10, "var(--dim)", "m")
    dots(c, 320, 250, 784, 250, "var(--s1)", 4, 3.2, 3.2, 0.5)


# ---- 13. the walls and the soak over forty hours (animated) ---------------------------------------------------------

def d_walls(c):
    p = Plot(c, 64, 24, 790, 170, W0, W1, 25.0, 29.0)
    p.ygrid(1, "{:g}", " °C")
    p.tgrid(6)
    for a, b in EVENTS:
        p.band(a - 300, b + 300, "var(--dim)", 0.16)
    p.line(pts("room"), ROOM, 2.2, draw=14)
    p.line(pts("walls"), WALLS, 2.6, draw=14, delay=0.6)
    text(c, p.X(at(2026, 12, 5, 3, 0)), p.Y(26.35), "the walls, Tm", 11, WALLS, "m", 700)
    text(c, p.X(at(2026, 12, 6, 4, 0)), p.Y(25.55), "the room, Ti", 11, ROOM, "m", 700)
    q = Plot(c, 64, 228, 790, 120, W0, W1, -600, 600)
    q.ygrid(300, "{:+,.0f}", " W", first=-600)
    q.area(pts("soak"), WALLS, 0, 0.55)
    q.line(pts("soak"), WALLS, 1.6, draw=14, delay=0.6)
    tline(c, q.x, q.Y(0), q.x + q.w, q.Y(0), "var(--ink)", 1.2)
    text(c, q.x + 6, q.y + 12, "H (Tm − Ti): what the walls give the room (+) or take from it (−)", 10.5, "var(--ink)", "s", 600)
    lw = D["walls"]["lowest"]
    text(c, q.X(lw["t"]), q.Y(lw["soak_w"]) - 8, "+%s W at %s" % (n(lw["soak_w"]), hm(lw["t"])), 10.5, "var(--ink)", "m", 650)
    fe = D["walls"]["full_tilt_ended"]
    text(c, q.X(fe["t"]) + 10, q.Y(fe["soak_w"]) + 4, "%s W at %s" % (n(fe["soak_w"]), hm(fe["t"])), 10.5, "var(--ink)", "s", 650)
    q.tgrid(6, days=False)
    p.hover([(r["t"], tip(r)) for r in RW])


# ---- 14. last night predicted by fits that never saw it (animated) --------------------------------------------------

def d_predict(c):
    a = D["pred_from"]
    b = W1
    p = Plot(c, 64, 24, 640, 250, a, b, 24.5, 28.5)
    p.ygrid(0.5, "{:.1f}", " °C")
    p.tgrid(3)
    for e0, e1 in EVENTS:
        if e1 > a:
            p.band(e0 - 300, e1 + 300, "var(--dim)", 0.16)
    p.hline(26.7, "var(--line)", "target", la="s")
    p.line(pts("room", a), ROOM, 2.4, draw=12)
    series = (("orrery", OLD, "one store, C %.2f (Orrery)" % ORR["c_mj_c"], "6 4"), ("hours", HOURS, "one store, C %.1f" % (FT["one"]["C"] / 1e6), None),
              ("two", TWO, "two stores", None), ("two_walls", WALLS, "the walls (two stores)", "2 3"))
    ends = {}
    for k, (key, col, lab, dash) in enumerate(series):
        pp = pts(key, a)
        p.line(pp, col, 2.0 if key != "two_walls" else 1.5, dash=dash, draw=12, delay=0.5 * (k + 1))
        ends[key] = pp[-1][1]
    order = sorted(ends.items(), key=lambda kv: -kv[1])
    ly = {}
    last = -99
    for key, v in order:
        y = max(p.Y(v), last + 15)
        ly[key] = y
        last = y
    for key, col, lab, dash in series:
        text(c, p.x + p.w + 6, ly[key] + 4, lab, 10.5, col if col != OLD else "var(--dim)", "s", 650)
    text(c, p.x + p.w + 6, p.Y(RW[-1]["room"] or 26.7) + 4 - 14, "", 1)
    np_ = D["night_prediction"]
    rows_ = [("Orrery's one store", np_["orrery"]), ("one store, C for the hours", np_["one_hours"]), ("two stores", np_["two"])]
    y0 = 318
    text(c, 64, y0, "The miss, the room less the prediction, °C (rms, mean):", 11.5, "var(--ink)", "s", 650)
    text(c, 380, y0, "the night", 11, "var(--dim)", "m")
    text(c, 500, y0, "the morning", 11, "var(--dim)", "m")
    text(c, 620, y0, "lowest it says", 11, "var(--dim)", "m")
    for i, (name, v) in enumerate(rows_):
        yy = y0 + 18 + 16 * i
        text(c, 64, yy, name, 11, "var(--ink)")
        text(c, 380, yy, "%.2f (%+.2f)" % tuple(v["night"][:2]), 11, "var(--ink)", "m", 600)
        text(c, 500, yy, "%.2f (%+.2f)" % tuple(v["morning"][:2]), 11, "var(--ink)", "m", 600)
        text(c, 620, yy, "%.2f °C at %s" % (v["lowest"][1], hm(v["lowest"][0])), 11, "var(--ink)", "m", 600)
    p.hover([(r["t"], tip(r) + "\nOrrery %s · hours %s · two stores %s" % tuple("—" if r[k] is None else "%.2f" % r[k] for k in ("orrery", "hours", "two"))) for r in RW if r["t"] >= a])


# ---- 15. the miss by horizon --------------------------------------------------------------------------------------

def d_horizons(c):
    hz = D["horizons_whole"]
    p = Plot(c, 64, 20, 560, 200, 0.5, 12.5, 0, 0.8)
    p.ygrid(0.2, "{:.1f}", " °C")
    for h in range(1, 13):
        x = p.X(h)
        text(c, x, p.y + p.h + 14, "%d h" % h, 10, "var(--dim)", "m")
    for k, (key, col, lab, dash) in enumerate((("orrery", OLD, "Orrery's one store", "6 4"), ("one_hours", HOURS, "one store, for the hours", None), ("two", TWO, "two stores", None))):
        pp = [(h, hz[key][str(h)][0]) for h in range(1, 13)]
        p.line(pp, col, 2.2, dash=dash, draw=8, delay=0.6 * k)
        for h, v in pp:
            raw(c, '<g class="mk"><title>%s, %d h ahead: %.2f °C rms over %d starts</title><circle cx="%.1f" cy="%.1f" r="4.5" style="fill:%s;stroke:var(--tile);stroke-width:2"/></g>' % (
                lab, h, v, hz[key][str(h)][2], p.X(h), p.Y(v), col))
        text(c, p.X(12) + 10, p.Y(pp[-1][1]) + 4, "%s %.2f" % (lab, pp[-1][1]), 10.5, col if col != OLD else "var(--dim)", "s", 650)
    text(c, p.x, p.y + p.h + 32, "hours ahead, from every second hour of the twenty days (whole record)", 10.5, "var(--dim)")


# ---- 15b. the best C depends on how far ahead (animated) -----------------------------------------------------------

def d_scan(c):
    sc = D["scan_from_probes"]
    cs = sorted(sc, key=float)
    p = Plot(c, 64, 20, 560, 200, 4, 25, 0.1, 1.1)
    p.ygrid(0.2, "{:.1f}", " °C", first=0.1)
    for v in (4, 6.85, 10, 13.2, 16, 20, 25):
        x = p.X(v)
        tline(c, x, p.y, x, p.y + p.h, "var(--line)", 1)
        text(c, x, p.y + p.h + 14, "%g" % v, 10, "var(--dim)", "m")
    text(c, p.x + p.w / 2, p.y + p.h + 30, "C, MJ/°C (one store, each prediction started from the probes' reading)", 10.5, "var(--dim)", "m")
    for k, (hz, col) in enumerate((("1", "var(--dim)"), ("3", HOURS), ("6", TWO), ("12", WALLS))):
        pp = [(float(cc), sc[cc]["rms"][hz][0]) for cc in cs]
        p.line(pp, col, 2.2, draw=8, delay=0.5 * k)
        best = min(pp, key=lambda q: q[1])
        raw(c, '<g class="mk"><title>%s h ahead: least miss %.3f °C at C %.1f MJ/°C</title><circle class="sk-pulse" cx="%.1f" cy="%.1f" r="6" style="fill:%s;stroke:var(--tile);stroke-width:2;--d:%.1fs"/></g>' % (
            hz, best[1], best[0], p.X(best[0]), p.Y(best[1]), col, 0.4 * k))
        text(c, p.X(25) + 8, p.Y(pp[-1][1]) + 4, "%s h ahead: least at C %g" % (hz, best[0]), 10.5, col if col != "var(--dim)" else "var(--ink)", "s", 650)
    x = p.X(float(cs[[float(q) for q in cs].index(min((float(q) for q in cs), key=lambda q: abs(q - D["orrery"]["c_mj_c"])))]))
    tline(c, p.X(D["orrery"]["c_mj_c"]), p.y, p.X(D["orrery"]["c_mj_c"]), p.y + p.h, "var(--ink)", 1.4, "4 3")
    text(c, p.X(D["orrery"]["c_mj_c"]) + 4, p.y + 12, "Orrery's C", 10.5, "var(--ink)", "s", 650)


# ---- 16. every clock of the house (animated) ------------------------------------------------------------------------

def d_clocks(c):
    lo, hi = math.log10(10 / 60), math.log10(24 * 60)
    X = lambda h: 60 + 780 * (math.log10(h) - lo) / (hi - lo)
    tline(c, 60, 120, 840, 120, "var(--ink)", 1.6)
    for h, lab in ((1 / 6, "10 min"), (1, "1 h"), (6, "6 h"), (24, "1 day"), (24 * 7, "1 week"), (24 * 30, "30 days"), (24 * 60, "60 days")):
        tline(c, X(h), 114, X(h), 126, "var(--ink)", 1.4)
        text(c, X(h), 142, lab, 10.5, "var(--dim)", "m")
    two = FT["two"]
    marks = ((ORR["door_tau_min"] / 60, "the air after a door", "%.0f min" % ORR["door_tau_min"], "var(--dim)", 1),
             (two["tau_fast_h"], "the room store (two stores)", "%.1f h" % two["tau_fast_h"], TWO, 0),
             (ORR["tau_h"], "Orrery's one store", "%.0f h" % ORR["tau_h"], "var(--dim)", 1),
             (FT["one"]["C"] / FT["one"]["UA"] / 3600, "one store, for the hours", "%.0f h" % (FT["one"]["C"] / FT["one"]["UA"] / 3600), HOURS, 0),
             (HD["two_point"]["tau_h"], "last night, two points", "%.1f h" % HD["two_point"]["tau_h"], "var(--ink)", 1),
             (two["tau_slow_h"], "the walls (two stores)", "%.0f h, %.1f days" % (two["tau_slow_h"], two["tau_slow_h"] / 24), WALLS, 0))
    place = ((48, "m"), (186, "m"), (40, "m"), (186, "m"), (84, "m"), (208, "e"))
    for i, (h, lab, v, col, up) in enumerate(marks):
        x = X(h)
        y, a = place[i]
        tline(c, x, 120, x, y + 8 if y < 120 else y - 14, col if col != "var(--dim)" else "var(--ink)", 1.2, "2 2")
        raw(c, '<circle class="sk-pulse" cx="%.1f" cy="120" r="7" style="fill:%s;--d:%.1fs"/>' % (x, col if col != "var(--dim)" else "var(--ink)", 0.4 * i))
        text(c, x + (8 if a == "e" else 0), y, lab, 11, "var(--ink)", a, 650)
        text(c, x + (8 if a == "e" else 0), y + 14 if y < 120 else y + 14, v, 10.5, "var(--dim)", a)


# ---- 17. the one store's solution (animated) -----------------------------------------------------------------------

def d_expo(c):
    tp = HD["two_point"]
    tau, T1, Ts = tp["tau_h"], tp["T1"], tp["T_ss"]
    p = Plot(c, 64, 20, 500, 220, 0, 3 * tau, Ts - 1, T1 + 1)
    p.ygrid(2, "{:.0f}", " °C", first=math.ceil(Ts - 1))
    for k in (1, 2, 3):
        x = p.X(k * tau)
        tline(c, x, p.y, x, p.y + p.h, "var(--line)", 1)
        text(c, x, p.y + p.h + 14, "%dτ = %.0f h" % (k, k * tau), 10, "var(--dim)", "m")
    text(c, p.X(0), p.y + p.h + 14, "0", 10, "var(--dim)", "m")
    curve = [(t, Ts + (T1 - Ts) * math.exp(-t / tau)) for t in [i * 3 * tau / 120 for i in range(121)]]
    p.line(curve, HOURS, 2.4, draw=9)
    p.hline(Ts, "var(--dim)", "T_ss = %.1f °C" % Ts, la="s")
    p.line([(0, T1), (tau, Ts)], "var(--ink)", 1.4, dash="5 4", draw=9, delay=1.5)
    text(c, p.X(tau * 0.55), p.Y(T1 - (T1 - Ts) * 0.5) - 8, "the first slope reaches T_ss at t = τ", 10.5, "var(--ink)", "s")
    v63 = Ts + (T1 - Ts) * math.exp(-1)
    raw(c, '<circle class="sk-pulse" cx="%.1f" cy="%.1f" r="6" style="fill:var(--s1)"/>' % (p.X(tau), p.Y(v63)))
    text(c, p.X(tau) + 10, p.Y(v63) - 6, "63%% of the way: %.1f °C" % v63, 10.5, "var(--ink)", "s", 650)
    x1, x2 = p.X(0), p.X(tp["dt_h"])
    raw(c, '<rect class="sk-pulse" x="%.1f" y="%.1f" width="%.1f" height="%.1f" style="fill:var(--s2);opacity:.6"/>' % (x1, p.y, max(3, x2 - x1), p.h))
    text(c, x2 + 6, p.y + 14, "last night's %.1f hours" % tp["dt_h"], 10.5, "var(--ink)", "s", 650)
    c.box(586, 22, 294, 216, "The one store's answer", ("T(t) = T_ss + (T1 − T_ss) e^(−t/τ)", "", "τ = C / UA", "", "two points:", "τ = Δt / ln((T1 − T_ss)/(T2 − T_ss))", "",
                                                       "tau %.1f h → C = τ·UA" % tau, "  = %.1f MJ/°C" % tp["c_mj_c"]), "on", 11, True)


# ---- 18. the two modes (animated) ------------------------------------------------------------------------------------

def d_modes(c):
    e = D["eig"]
    for k, (lam, name, tau) in enumerate(((e["l_fast"], "the fast mode", e["tau_fast_h"]), (e["l_slow"], "the slow mode", e["tau_slow_h"]))):
        x0 = L + k * 440
        v = (e["a12"], lam - e["a11"])         # (A - lam I) v = 0 from the first row
        m = max(abs(v[0]), abs(v[1]))
        v = (v[0] / m, v[1] / m)
        text(c, x0, 20, "%s: τ = %.1f %s" % (name, tau if tau < 48 else tau / 24, "hours" if tau < 48 else "days"), 13.5, "var(--ink)", "s", 700)
        text(c, x0, 38, "λ = %.3e per second; the shape (room, walls) = (%.2f, %.2f)" % (lam, v[0], v[1]), 10.5, "var(--dim)")
        for j, (lab, val, col) in enumerate((("the room", v[0], ROOM), ("the walls", v[1], WALLS))):
            bx = x0 + 60 + j * 150
            base = 150
            h = 80 * val
            tline(c, bx - 10, base, bx + 90, base, "var(--ink)", 1.2)
            raw(c, '<g class="sk-level" style="--a:1;--b:%.3f;--dur:%ss"><rect x="%.1f" y="%.1f" width="80" height="%.1f" rx="3" style="fill:%s;opacity:.75"/></g>' % (
                0.08 if k == 0 else 0.92, 4 if k == 0 else 14, bx, base - max(h, 0), abs(h) if abs(h) > 0.5 else 1, col if col != ROOM else "var(--ink)"))
            if h < 0:
                pass
            text(c, bx + 40, base + 18 + (abs(h) if h < 0 else 0), lab, 11, "var(--ink)", "m", 650)
            text(c, bx + 40, base - max(h, 0) - 6, "%+.2f" % val, 10.5, "var(--dim)", "m")
        text(c, x0, 196, ("the room moves alone toward the walls; it is gone in a day" if k == 0 else "room and walls move together; it takes weeks"), 11, "var(--ink)", "s")
        text(c, x0, 212, ("(both bars shrink in 4 s here: a fast mode)" if k == 0 else "(both shrink in 14 s here: the slow mode)"), 10.5, "var(--dim)")


# ---- 19. what the capacities weigh (animated) -------------------------------------------------------------------------

def d_mass(c):
    eq = D["equivalents"]
    rows_ = (("orrery", "Orrery's one store today", "var(--dim)"), ("hours_one", "one store, for the hours", HOURS), ("room", "two stores: the room", TWO),
             ("walls", "two stores: the walls", WALLS))
    sc = 300 / max(v["water_kg"] for k, v in eq.items() if k != "both")
    for i, (k, lab, col) in enumerate(rows_):
        v = eq[k]
        y = 22 + 36 * i
        text(c, 220, y + 13, lab, 11.5, "var(--ink)", "e", 600)
        raw(c, '<rect class="sk-grow" x="230" y="%d" width="%.1f" height="18" rx="3" style="fill:%s;--d:%.1fs"/>' % (y, v["water_kg"] * sc, col, 0.3 * i))
        text(c, 236 + v["water_kg"] * sc, y + 13, "%s MJ/°C · %.1f t of water · %.0f t of concrete" % ("%.2f" % v["mj_c"] if v["mj_c"] < 10 else "%.1f" % v["mj_c"], v["water_kg"] / 1000, v["concrete_t"]), 10.5, "var(--ink)", "s", 600)
    text(c, 230, 174, "specific heats: water 4,186 J/(kg·°C); concrete about 880; air 1,005 (a room of 60 m³ holds 0.07 MJ/°C)", 10.5, "var(--dim)")


# ---- 20. the hold's slope term with each capacity (animated) ---------------------------------------------------------

def d_hold(c):
    ht = D["hold_terms"]
    sc, cx = 0.2, 560
    for i, (key, title) in enumerate((("night_0104", "01:04 last night: the room 26.85 °C, falling 0.29 °C an hour"), ("morning_1117", "11:17 this morning: 26.55 °C, rising 0.37 °C an hour, the sun out"))):
        h = ht[key]
        y0 = 14 + i * 124
        text(c, L, y0 + 10, title, 12.5, "var(--ink)", "s", 700)
        for j, (k, lab, col) in enumerate((("orrery", "C %.2f, Orrery's" % ORR["c_mj_c"], "var(--dim)"), ("room", "C %.1f, the room of two stores" % (FT["two"]["Ca"] / 1e6), TWO),
                                           ("hours_one", "C %.1f, one store for the hours" % (FW["one"]["C"] / 1e6), HOURS))):
            v = -h["c_term_w"][k]          # the budget's slope part: watts to add (+) or shed (-)
            y = y0 + 22 + 24 * j
            text(c, 270, y + 13, lab, 11, "var(--ink)", "e")
            x = cx if v > 0 else cx + v * sc
            raw(c, '<rect class="sk-grow" x="%.1f" y="%d" width="%.1f" height="16" rx="3" style="fill:%s;--d:%.1fs;%s"/>' % (
                x, y, abs(v) * sc, col, 0.3 * j, "transform-origin:right center" if v < 0 else ""))
            text(c, 930, y + 13, "%+.0f W" % v, 11, "var(--ink)", "e", 650)
        for cl in (-600, 600):
            tline(c, cx + cl * sc, y0 + 18, cx + cl * sc, y0 + 96, "var(--s2)", 1.3, "4 3")
        text(c, cx + 600 * sc + 4, y0 + 14, "the clamp, ±600 W", 10, "var(--s2)", "s")
        tline(c, cx, y0 + 18, cx, y0 + 96, "var(--ink)", 1.2)
    text(c, L, 262, "−C·dT/dt, the hold's slope term: + adds watts, − sheds them. Its UA term was under 10 W at both moments.", 10.5, "var(--dim)")


# ---- 21. the values, old and new --------------------------------------------------------------------------------------

def d_values(c):
    one, two = FT["one"], FT["two"]
    cols = (("In Orrery now", "the daily fit of %s" % ORR["made"][:10], (("C", "%.2f MJ/°C" % ORR["c_mj_c"]), ("τ", "%.1f h" % ORR["tau_h"]), ("UA", "%.2f W/°C" % ORR["ua_w_c"]),
                                                                       ("P0", "%s W" % n(ORR["p0_w"])), ("sun", "%s W an index" % n(ORR["sun_w"])), ("door", "%.0f min" % ORR["door_tau_min"])), None),
            ("One store, for the hours", "fitted before last night, %d starts" % D["fits"]["train"]["starts"], (("C", "%.1f MJ/°C" % (one["C"] / 1e6)), ("τ", "%.1f h" % (one["C"] / one["UA"] / 3600)),
                                                                          ("UA, P0, sun", "kept"), ("whole record", "%.1f MJ/°C" % (FW["one"]["C"] / 1e6)), ("last night alone", "%.1f MJ/°C" % HD["sim"]["c_mj_c"]), ("", "")), "on"),
            ("Two stores", "fitted before last night", (("Ca, the room", "%.1f MJ/°C" % (two["Ca"] / 1e6)), ("Cm, the walls *", "%.0f MJ/°C" % (two["Cm"] / 1e6)), ("H", "%s W/°C" % n(two["H"])),
                                                       ("τ fast", "%.1f h" % two["tau_fast_h"]), ("τ slow *", "%.0f days" % (two["tau_slow_h"] / 24)),
                                                       ("* walls free to wander", "%.0f MJ/°C, %.0f d" % (D["fits"]["train_tied"]["two"]["Cm"] / 1e6, D["fits"]["train_tied"]["two"]["tau_slow_h"] / 24))), "ok"))
    w = (R - L - 30) / 3
    for i, (h, sub, lines, tone) in enumerate(cols):
        x = L + i * (w + 15)
        raw(c, '<g class="sk-lit" style="--dur:12s;--d:%ds">' % (i * 4))
        c.box(x, 8, w, 214, None, (), tone)
        raw(c, "</g>")
        c.t(x + 14, 32, h, 14, "ink", "s", 700)
        c.t(x + 14, 49, sub, 10.5, "dim")
        for j, (k, v) in enumerate(lines):
            c.t(x + 14, 78 + 23 * j, k, 11.5, "dim")
            c.t(x + w - 14, 78 + 23 * j, v, 13, "ink", "e", 700)


R_ = [
    (d_story, 340, "The forty hours, animated: the room through full tilt, the night after it and this morning, the three experiments lit in turn, and the fleet's watts below."),
    (d_record, 412, "The record of 4 to 6 December: the room with its target and ceiling, the outside at Boeing Field, and the fleet's watts, with the events marked."),
    (d_tub, 280, "Like you're five, animated: a tub of warmth, the fleet's tap, the leak to the outside."),
    (d_sponge, 250, "Like you're five, animated: the sponge soaks heat up on the hot day and gives it back at night."),
    (d_four, 262, "The story in four pictures, lit in turn: full tilt's night, the hot evening, the tap turned down, the morning."),
    (d_buckets, 280, "Two buckets, animated: the small quick room and the wide slow walls, the pipe between them running one way, then the other."),
    (d_change, 164, "What changes: Orrery's heat capacity today, the one store asked again for the hours, and the two stores."),
    (d_circuit1, 240, "One store as a circuit, animated: the heat in, the room's store, the walls' loss to the outside."),
    (d_three, 262, "The three experiments, each drawn as it happened, with one store's prediction beside the room."),
    (d_night, 262, "Last night's slope and two points, animated: the room from 23:10 to 02:30, the slope one store expects and the slope it had."),
    (d_ledger, 424, "The ledger of the night and of the morning, animated: the heat in, the heat out, and the apparent heat capacity."),
    (d_circuit2, 292, "Two stores as a circuit, animated: heat into the walls at the end of full tilt, and back out of them at dawn."),
    (d_walls, 368, "The walls' temperature and the heat they gave or took over forty hours, from the two stores' filter, animated."),
    (d_predict, 374, "Last night and this morning predicted from 20:25 by three models fitted on the record before 08:00 on 5 December, animated."),
    (d_horizons, 260, "The miss at 1 to 12 hours ahead over the whole record, for Orrery's one store, the one store for the hours, and the two stores."),
    (d_scan, 262, "The miss 1, 3, 6 and 12 hours ahead against one store's heat capacity, each prediction started from the probes: the best C grows with the horizon."),
    (d_clocks, 236, "Every clock of the house on one log scale, from the air after a door to the walls' five weeks."),
    (d_expo, 262, "The one store's answer, animated: the exponential toward T_ss, the time constant, and last night's three hours at its very start."),
    (d_modes, 226, "The two stores' two modes, animated: the fast one where the room moves alone, the slow one where room and walls move together."),
    (d_mass, 186, "What each heat capacity weighs in water and in concrete."),
    (d_hold, 274, "The hold's slope term at two moments of its own log, with each heat capacity, animated."),
    (d_values, 230, "The values: Orrery's now, one store for the hours, and two stores."),
]


def main():
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hmod = load_mod("house", os.path.join(HERE, "house.py"))
    AD.DEFS = hmod.DEFS
    for f in os.listdir(OUT):
        if f.startswith("d-") and f.endswith(".html"):
            os.remove(os.path.join(OUT, f))
    keys = {
        d_story: pf.legend([(ROOM, "the room, measured"), (FLEET, "the fleet's watts"), ("var(--s1)", "the three experiments"), ("var(--dim)", "an event (a window, a door)")]),
        d_record: pf.legend([(ROOM, "the room"), (OUTS, "outside (dashed)"), (FLEET, "the fleet's watts"), ("var(--dim)", "events and restarts, shaded")]),
        d_three: pf.legend([(ROOM, "the room"), (OLD, "one store, Orrery's C (dashed)"), (HOURS, "one store, C for the night"), (TWO, "two stores; dashed, with heat nothing reads")]),
        d_walls: pf.legend([(ROOM, "the room, Ti"), (WALLS, "the walls, Tm, and their heat"), ("var(--dim)", "events, shaded")]),
        d_predict: pf.legend([(ROOM, "the room"), (OLD, "Orrery's one store (dashed)"), (HOURS, "one store for the hours"), (TWO, "two stores"), (WALLS, "the walls (dotted)")]),
        d_horizons: pf.legend([(OLD, "Orrery's one store (dashed)"), (HOURS, "one store for the hours"), (TWO, "two stores")]),
        d_scan: pf.legend([("var(--dim)", "1 hour ahead"), (HOURS, "3 hours"), (TWO, "6 hours"), (WALLS, "12 hours")]),
    }
    for num, (fn, H, aria) in enumerate(R_, 1):
        cv = C(H)
        fn(cv)
        open(os.path.join(OUT, "d-%03d.html" % num), "w").write(hmod.frame(pf, svg_of(cv, aria), MOTION + keys.get(fn, "")))
    print("%d drawings in %s" % (len(R_), OUT))


if __name__ == "__main__":
    main()
