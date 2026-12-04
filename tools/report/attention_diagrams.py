#!/usr/bin/env python3
"""attention_diagrams.py DIR REPORT.md -- a diagram beside nearly every paragraph of *Where the Tank Looks*.

Paul, 4 December 2026: "i want a number of diagrams for just about every paragraph. even if its just a reminder or
back explanation or imagery to lets us know about our part, outward in, context diagrams, technical diagrams ... the
diagrams added can also be net and arrows, uml, or just conceptualation of squares and geomectric shapes ... we can
have more than one diagram per paragraph."

Every diagram has the same left edge: the system drawn outward in -- the game, the fleet, an island, a generation, a
run, a step, the net -- each nested in the one before, with the levels the paragraph is about outlined in blue. The
rest draws the paragraph's own mechanism: what flows where, what changes between two options, what a number is made
of. Data comes from DIR/data.json (attention.py) and DIR/attend.json (attend.py); a diagram that is a sketch and not a
measurement says so in its caption.

`main` strips the diagrams it inserted before, finds each diagram's paragraph by the words it opens with, numbers the
diagrams in reading order, writes DIR/d-NNN.html, and puts `!html(...)` and a caption after the paragraph (after its
list or table, when the paragraph introduces one).

    python3 tools/report/attention_diagrams.py docs/attention docs/attention-lab-report.md
"""
import html
import importlib.util
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
X0, X1 = 218, 890                       # the content area, right of the outward-in panel
LEVELS = ("the game", "the fleet", "an island", "a generation", "a run", "a step", "the net")
COL = {"ink": "var(--ink)", "dim": "var(--dim)", "line": "var(--line)", "tile": "var(--tile)", "same": "var(--same)",
       "s1": "var(--s1)", "s2": "var(--s2)", "s3": "var(--s3)", "s4": "var(--s4)", "base": "var(--base)"}
TONE = {None: "box", "on": "box-on", "warn": "box-warn", "ok": "box-ok"}


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def e(s):
    return html.escape(str(s), quote=True)


def col(c):
    return COL.get(c, c)


class C:
    """A canvas: the elements of one diagram, in drawing order."""

    def __init__(self, H):
        self.H, self.o = H, []

    def t(self, x, y, txt, size=12, c="dim", a="start", w=400, mono=False, halo=False):
        self.o.append('<text x="%.1f" y="%.1f" text-anchor="%s" class="%s" style="font-size:%spx;fill:%s;font-weight:%d%s">%s</text>' % (
            x, y, {"s": "start", "m": "middle", "e": "end"}.get(a, a), "halo" if halo else "", size, col(c), w,
            ";font-family:var(--mono)" if mono else "", e(txt)))

    def h(self, x, y, txt, size=12.5, a="start", c="ink"):
        self.t(x, y, txt, size, c, a, 600)

    def r(self, x, y, w, h, fill="none", stroke="line", sw=1.3, rx=5, dash=None, op=None, title=None):
        s = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" style="fill:%s;stroke:%s;stroke-width:%s%s%s"/>' % (
            x, y, max(w, 0.5), max(h, 0.5), rx, col(fill), col(stroke) if stroke else "none", sw,
            ";stroke-dasharray:%s" % dash if dash else "", ";opacity:%s" % op if op is not None else "")
        self.o.append('<g class="mk"><title>%s</title>%s</g>' % (e(title), s) if title else s)

    def box(self, x, y, w, h, head=None, lines=(), tone=None, size=11.5, mono=False, dash=None):
        self.o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" class="%s"%s/>' % (
            x, y, w, h, TONE[tone], ' style="stroke-dasharray:%s"' % dash if dash else ""))
        yy = y + 17
        if head:
            self.h(x + 9, yy, head, 12.5)
            yy += 16
        for ln in lines:
            self.t(x + 9, yy, ln, size, "dim", mono=mono)
            yy += size + 3.5

    def a(self, x1, y1, x2, y2, lab=None, on=False, bend=0.0, lx=None, ly=None, la="m", dash=None, c=None):
        if bend:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            cx, cy = mx - dy * bend, my + dx * bend
            d = "M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % (x1, y1, cx, cy, x2, y2)
            px, py = (mx + cx) / 2, (my + cy) / 2
        else:
            d = "M%.1f,%.1f L%.1f,%.1f" % (x1, y1, x2, y2)
            px, py = (x1 + x2) / 2, (y1 + y2) / 2 - 5
        st = ""
        if dash:
            st += "stroke-dasharray:%s;" % dash
        if c:
            st += "stroke:%s;" % col(c)
        self.o.append('<path d="%s" class="%s"%s/>' % (d, "arr-on" if on else "arr", ' style="%s"' % st if st else ""))
        if lab:
            self.t(lx if lx is not None else px, ly if ly is not None else py, lab, 10.5, "dim", la, halo=True)

    def l(self, x1, y1, x2, y2, c="dim", sw=1.2, dash=None, op=None):
        self.o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" style="stroke:%s;stroke-width:%s%s%s"/>' % (
            x1, y1, x2, y2, col(c), sw, ";stroke-dasharray:%s" % dash if dash else "", ";opacity:%s" % op if op is not None else ""))

    def dot(self, x, y, r=4, c="s1", stroke=None, op=None, title=None):
        s = '<circle cx="%.1f" cy="%.1f" r="%s" style="fill:%s%s%s"/>' % (x, y, r, col(c), ";stroke:%s;stroke-width:1.5" % col(stroke) if stroke else "",
                                                                          ";opacity:%s" % op if op is not None else "")
        self.o.append('<g class="mk"><title>%s</title>%s</g>' % (e(title), s) if title else s)

    def ring(self, x, y, r, c="dim", sw=1.3, dash=None):
        self.o.append('<circle cx="%.1f" cy="%.1f" r="%s" style="fill:none;stroke:%s;stroke-width:%s%s"/>' % (x, y, r, col(c), sw, ";stroke-dasharray:%s" % dash if dash else ""))

    def path(self, d, c="dim", sw=1.4, fill="none", dash=None, marker=False):
        self.o.append('<path d="%s" style="fill:%s;stroke:%s;stroke-width:%s%s"%s/>' % (d, col(fill), col(c), sw, ";stroke-dasharray:%s" % dash if dash else "",
                                                                                     ' marker-end="url(#hd)"' if marker else ""))

    def chip(self, x, y, w, h, big, small, tone=None):
        self.box(x, y, w, h, None, (), tone)
        self.t(x + w / 2, y + h / 2 + 1, big, 15, "ink", "m", 700)
        self.t(x + w / 2, y + h / 2 + 17, small, 10.5, "dim", "m")


def flow(c, y, h, items, tones=None, labels=None, x0=X0, x1=X1, gap=30, size=11):
    """Boxes left to right, evenly, an arrow between each pair (labelled above the arrow when given)."""
    n = len(items)
    w = (x1 - x0 - gap * (n - 1)) / n
    xs = []
    for i, (head, lines) in enumerate(items):
        x = x0 + i * (w + gap)
        c.box(x, y, w, h, head, lines, (tones or [None] * n)[i], size)
        xs.append(x)
        if i:
            c.a(x - gap + 2, y + h / 2, x - 2, y + h / 2, (labels or [None] * n)[i - 1] if labels else None)
    return xs, w


def hbars(c, x, y, rows, vmax, bw, rh=22, lw=150, fmt="{:,}", vmin=0.0):
    """Horizontal bars: (label, value, colour, note). One scale; the value's figure past the bar's end."""
    for i, (lab, v, cc, note) in enumerate(rows):
        yy = y + i * rh
        c.t(x + lw - 8, yy + 12, lab, 11.5, "ink", "e")
        ww = bw * (v - vmin) / (vmax - vmin)
        c.r(x + lw, yy + 3, max(ww, 1.5), rh - 9, cc, None, rx=3, title="%s: %s" % (lab, fmt.format(v)))
        c.t(x + lw + max(ww, 1.5) + 5, yy + 12, (fmt.format(v)) + ((" " + note) if note else ""), 10.5, "dim")


def nest(on, H):
    o = []
    for k, name in enumerate(LEVELS):
        x, y, w, h = 6 + 11 * k, 8 + 17 * k, 192 - 22 * k, H - 16 - 21 * k
        hot = k in on
        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="5" style="fill:%s;stroke:%s;stroke-width:%s"/>' % (
            x, y, w, max(h, 8), "var(--tile)" if k == 0 else "none", "var(--s1)" if hot else "var(--line)", 2.2 if hot else 1))
        o.append('<text x="%d" y="%d" style="font-size:10.5px;fill:%s;font-weight:%d">%s</text>' % (
            x + 5, y + 12, "var(--ink)" if hot else "var(--dim)", 650 if hot else 400, name))
    o.append('<line x1="208" y1="8" x2="208" y2="%d" style="stroke:var(--line);stroke-width:1;stroke-dasharray:2 4"/>' % (H - 8))
    return "".join(o)


def svg_of(cv, on, aria):
    return '<svg viewBox="0 0 900 %d" role="img" aria-label="%s">%s%s%s</svg>' % (cv.H, e(aria), DEFS, nest(on, cv.H), "".join(cv.o))


DEFS = ""
# The diagrams: each a function of the canvas, data.json (D) and attend.json (A). The register at the foot pairs
# each with the words its paragraph opens with, the levels it sits at, its height and its caption.


# ---- the front matter and the abstract ---------------------------------------------------------------------------

def d_companions(c, D, A):
    src = [("growth.tsv", "9,471 segments, 6 homes"), ("elect.tsv", "2,358 elections"), ("events.jsonl", "every segment's clock"),
           ("milestones", "83 nets and their cards"), ("trial 0028", "12 generations traced")]
    for i, (a, b) in enumerate(src):
        y = 14 + i * 40
        c.box(X0, y, 150, 32, None)
        c.h(X0 + 9, y + 14, a, 11.5)
        c.t(X0 + 9, y + 27, b, 10.5)
        c.a(X0 + 152, y + 16, 398, 112, None)
    c.box(400, 62, 160, 104, "the scripts", ["attention.py: gather,", "trace_stats, schedule", "attend.py: ATTEND", "attention_diagrams.py"], "on")
    c.a(562, 114, 598, 114, "writes")
    c.box(600, 84, 118, 58, "the data", ["data.json", "attend.json"])
    c.a(720, 100, 746, 50)
    c.a(720, 114, 746, 114)
    c.a(720, 128, 746, 178)
    c.box(748, 18, 142, 52, "figures, diagrams", ["fig-*.html, d-*.html"])
    c.box(748, 86, 142, 56, "the report", ["the .md, built to .html", "by build.py"])
    c.box(748, 158, 142, 52, "the page, the film", ["published; captions"])


def d_asks(c, D, A):
    qs = [("Lock a generation and its senses?", "Yes: M0083 has held 282 elections; the 71 senses fill 48 KB", "ok"),
          ("Where should the tank look?", "Attention: ATTEND, 5,418 genes; ATTEND-plus keeps M0083 whole", "on"),
          ("A world for every tank?", "Already: 524,288 a generation; the films will draw each", "ok"),
          ("Then: more, built, planned", "training, plain words, diagrams, attend.py, the Gantt chart", None)]
    for i, (q, a, tone) in enumerate(qs):
        y = 12 + i * 44
        c.box(X0, y, 220, 34, None, (), None)
        c.t(X0 + 10, y + 21, q, 12, "ink")
        c.a(X0 + 222, y + 17, 476, y + 17, "answer" if i < 3 else "and")
        c.box(478, y, X1 - 478, 34, None, (), tone)
        c.t(488, y + 21, a, 11.5, "ink")


def d_locking(c, D, A):
    # The ladder's last steps, then flat; the refusals as ticks along the flat.
    xs = [(X0 + 10, 150, "M0081"), (X0 + 50, 128, "M0082"), (X0 + 90, 106, "M0083")]
    d = "M%d,%d" % (X0, 160)
    for x, y, _ in xs:
        d += " H%d V%d" % (x, y)
    d += " H%d" % (X0 + 300)
    c.path(d, "dim", 1.6)
    for x, y, n in xs:
        c.dot(x, y, 4, "s1")
        c.t(x, y - 8, n, 10.5, "ink", "m")
    for k in range(28):
        x = X0 + 104 + k * 7
        c.l(x, 100, x, 112, "s2", 1.2)
    c.t(X0 + 200, 92, "282 refused since 30 November", 11, "ink", "m")
    c.t(X0 + 10, 182, "the ladder: 2.7 milestones a day, then none", 10.5)
    # Right: the NEAR candidates win the duel and fall under two floors.
    x0, w = 540, 250
    c.h(x0, 22, "a NEAR candidate against M0083", 12)
    c.t(x0, 44, "head to head", 11, "ink")
    c.r(x0 + 90, 34, w * 33.4 / 60, 13, "s3", None, rx=3)
    c.t(x0 + 96 + w * 33.4 / 60, 45, "+27 to +33 se", 10.5)
    for i, (lab, lo, hi, fl) in enumerate((("C7 share", 0.27, 0.45, 0.88), ("T3 share", 0.73, 0.83, 0.94))):
        y = 70 + i * 40
        c.t(x0, y + 10, lab, 11, "ink")
        c.r(x0 + 90, y, w, 13, "same", None, rx=3, op=0.5)
        c.r(x0 + 90 + w * lo, y, w * (hi - lo), 13, "s2", None, rx=3)
        c.l(x0 + 90 + w * fl, y - 5, x0 + 90 + w * fl, y + 18, "ink", 2)
        c.t(x0 + 90 + w * fl, y + 30, "floor %.2f" % fl, 10, "ink", "m")
    c.t(x0, 168, "wins the fight, loses two skills: refused", 11, "s2", w=600)


def d_cascade(c, D, A):
    T = D["training"]
    gens = int(sum(sum(v.values()) for v in T["gens"].values()))
    chips = [("6", "homes since 28 Oct"), ("{:,}".format(gens), "generations"), ("130 bn", "runs, the maze home"),
             ("{:,}".format(len(T["elections"])), "elections"), ("68", "milestones: 35 + 33"), ("0", "since M0083")]
    w, g = 98, 17
    for i, (b, s) in enumerate(chips):
        x = X0 + i * (w + g)
        c.chip(x, 52, w, 62, b, s, "warn" if i == 5 else None)
        if i:
            c.a(x - g + 1, 83, x - 1, 83)
    c.t(X0, 34, "five weeks of the crucible, from the queue's own tables", 11.5, "ink")
    c.t(X0, 150, "each run its own world; an election at the end of every 100 generations; a milestone when no skill is lost", 10.5)


def d_redqueen(c, D, A):
    x0, y0, w, h = X0 + 10, 26, 300, 130
    c.l(x0, y0 + h, x0 + w, y0 + h, "dim")
    c.l(x0, y0, x0, y0 + h, "dim")
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (x0, y0 + h - 20, x0 + 100, y0 + h - 50, x0 + 200, y0 + 40, x0 + w, y0 + 10), "s1", 2.2)
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (x0, y0 + h - 8, x0 + 100, y0 + h - 38, x0 + 200, y0 + 52, x0 + w, y0 + 22), "s2", 2.2, dash="5 3")
    c.t(x0 + w - 4, y0 + 4, "the population", 10.5, "s1", "e", 600)
    c.t(x0 + w - 4, y0 + 62, "its opponents (hall, ladder)", 10.5, "s2", "e", 600)
    c.t(x0 + w / 2, y0 + h + 16, "weeks (a sketch: skill is not measured directly)", 10.5, "dim", "m")
    x1 = 600
    c.h(x1, 26, "what each is", 12)
    c.l(x1, 70, x1 + 270, 70, "ink", 2.2)
    c.t(x1, 62, "the pay: the gap between the two, level", 11)
    c.path("M%d,150 H%d V136 H%d V122 H%d V108 H%d V94" % (x1, x1 + 60, x1 + 120, x1 + 180, x1 + 240), "s1", 2)
    c.t(x1, 168, "the ladder: frozen rivals, so it climbs (M0020 to M0083)", 11)


def d_net_abs(c, D, A):
    R = D["trace"]["raster"]["M0083"][40]
    xs = (X0 + 20, X0 + 190, X0 + 330, X0 + 470)
    c.t(xs[0], 20, "71 senses", 11, "ink", "m")
    for k in range(18):
        c.dot(xs[0], 34 + k * 8.2, 2.6, "dim")
    for li, xx in enumerate(xs[1:3]):
        c.t(xx, 20, "48, tanh", 11, "ink", "m")
        for k in range(24):
            v = R[(k * 2 + li) % 48]
            c.r(xx - 5, 30 + k * 6.4, 10, 5, "s1" if v > 0.99 else "s2" if v < -0.99 else "same", None, rx=1)
    c.t(xs[3], 20, "6 out", 11, "ink", "m")
    for k, lab in enumerate(("turn", "throttle", "fire", "gate", "memory", "memory")):
        c.dot(xs[3], 44 + k * 22, 4, "s4" if k >= 4 else "s1")
        c.t(xs[3] + 10, 48 + k * 22, lab, 10.5)
    for a, b in ((xs[0], xs[1]), (xs[1], xs[2]), (xs[2], xs[3])):
        c.a(a + 12, 100, b - 12, 100)
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (xs[3], 160, xs[3] - 60, 196, xs[0] + 40, 196, xs[0], 180), "s4", 1.6, marker=True)
    c.t((xs[0] + xs[3]) / 2, 194, "two memories come back next step: 2 bits", 10.5, "dim", "m")
    c.t(X1, 186, "blue +1, orange -1, grey between: 97.5% at +-1", 10.5, "dim", "e")


def tank(c, x, y, s=1.0, ccol="s1"):
    c.r(x - 7 * s, y - 9 * s, 14 * s, 18 * s, ccol, None, rx=3)
    c.l(x, y, x, y - 15 * s, "ink", 2.2)


def d_attn_abs(c, D, A):
    cx, cy = X0 + 90, 100
    tank(c, cx, cy)
    for r in range(12):
        a = -math.pi / 2 + r * math.pi / 6
        c.dot(cx + 62 * math.cos(a), cy + 62 * math.sin(a), 4, "same", "dim")
    for name, deg, cc in (("enemy", 50, "s2"), ("pillbox", 200, "ink"), ("waypoint", -40, "s3")):
        a = math.radians(deg - 90)
        c.dot(cx + 44 * math.cos(a), cy + 44 * math.sin(a), 5, cc)
    c.t(cx, 186, "23 tokens now, each with its bearing", 10.5, "dim", "m")
    for h in range(4):
        y = 26 + h * 38
        c.box(420, y, 110, 30, None)
        c.t(430, y + 19, "head %d asks" % (h + 1), 11.5, "ink")
        c.a(cx + 70, cy, 418, y + 15, None, on=(h == 0))
    c.a(532, 100, 580, 100, "reads")
    c.box(582, 70, 120, 60, "today's tail", ["48, 48, 6"])
    c.h(722, 40, "genes", 12)
    for i, (n, v, cc) in enumerate((("today", 6102, "same"), ("ATTEND", 5418, "s1"), ("ATTEND-plus", 8298, "s4"))):
        y = 56 + i * 30
        c.t(722, y + 10, n, 10.5, "ink")
        c.r(790, y, 95 * v / 8298, 12, cc, None, rx=3)
        c.t(790, y + 25, "{:,}".format(v), 10, "dim")
    c.l(790 + 95 * 6144 / 8298, 48, 790 + 95 * 6144 / 8298, 146, "ink", 1.3, "3 2")
    c.t(790 + 95 * 6144 / 8298, 160, "6,144 a net fits", 10, "ink", "m")


def d_impl_abs(c, D, A):
    c.box(X0, 20, 190, 150, "attend.py", ["the tokens and the latent", "the turn by bearing, by age", "absorbed queries, QK-norm",
                                          "the online softmax", "moments: reads + decisions", "the expansion from an MLP"], "on")
    tests = A["unit"]
    for i, t in enumerate(tests):
        y = 20 + i * 24
        c.r(430, y, 16, 16, "s3", None, rx=8)
        c.t(438, y + 12, "ok", 9, "base", "m", 700)
        c.t(454, y + 12, t["test"].split(":")[0], 11, "ink")
    c.a(X0 + 192, 70, 426, 70, "tests")
    ex = A.get("expansion", [])
    n = sum(x["steps"] for x in ex)
    bad = sum(x["unequal_bits"] for x in ex)
    c.box(640, 20, 250, 92, "ATTEND-plus = M0083", ["trial 0028's 12 generations", "{:,} steps read".format(n), "%d outputs differ in any bit" % bad], "ok")
    c.box(640, 124, 250, 46, None, ["a 7th output can send up a recon drone"], None)


def d_worlds_abs(c, D, A):
    rnd = random.Random(3)
    c.t(X0, 18, "training: a board for every run", 11.5, "ink")
    for m in range(5):
        for k in range(12):
            x, y = X0 + k * 26, 28 + m * 28
            c.r(x, y, 22, 22, "tile", "line", 1)
            hp = rnd.random()
            c.r(x + 4, y + 15, 14, 3, "same", None, rx=1)
            c.r(x + 4, y + 15, 14 * hp, 3, "s1", None, rx=1)
            c.r(x + 8, y + 5, 6, 6, "dim", None, rx=1)
    c.t(X0, 182, "2,048 members x 256 runs = 524,288 boards", 10.5)
    x0 = 600
    c.t(x0, 18, "the films: one board, every ghost", 11.5, "ink")
    c.r(x0, 28, 280, 136, "tile", "line", 1)
    c.r(x0 + 130, 80, 16, 16, "dim", None, rx=2)
    c.r(x0 + 120, 102, 36, 4, "s1", None, rx=1)
    for k in range(9):
        a = k * 0.7
        c.r(x0 + 138 + 90 * math.cos(a) - 5, 88 + 48 * math.sin(a) - 6, 10, 12, "s1", None, rx=2, op=0.45)
    c.t(x0, 182, "one health bar: the followed run's", 10.5)


def d_goal(c, D, A):
    w, g = 158, 14
    for i, (head, lab) in enumerate((("finds its way", "round walls and trees"), ("takes a pillbox", "from outside its reach"),
                                     ("builds a base", "takes ground and holds it"), ("wins a duel", "aims, fires, survives"))):
        x = X0 + i * (w + g)
        c.box(x, 14, w, 128, head, (lab,), "on" if i < 3 else None)
        cx, cy = x + w / 2, 98
        if i == 0:
            c.l(cx - 10, cy - 30, cx - 10, cy + 10, "ink", 3)
            c.path("M%d,%d C%d,%d %d,%d %d,%d" % (cx - 50, cy, cx - 20, cy + 30, cx + 20, cy + 30, cx + 40, cy - 20), "s1", 2, marker=True)
        elif i == 1:
            c.ring(cx + 20, cy - 4, 24, "s2", 1.3, "3 2")
            c.r(cx + 14, cy - 10, 12, 12, "dim", None, rx=2)
            tank(c, cx - 45, cy, 0.8)
            c.l(cx - 38, cy - 3, cx + 12, cy - 4, "s1", 1.5, "2 2")
        elif i == 2:
            c.r(cx - 40, cy - 22, 80, 40, "s3", "s3", op=0.25)
            c.l(cx, cy - 26, cx, cy + 6, "ink", 1.6)
            c.path("M%d,%d L%d,%d L%d,%d Z" % (cx, cy - 26, cx + 18, cy - 20, cx, cy - 14), "ink", 1, "s2")
        else:
            tank(c, cx - 30, cy, 0.8)
            tank(c, cx + 30, cy, 0.8, "s2")
            c.dot(cx, cy - 4, 2.5, "ink")
    c.a(X0, 166, X1, 166, None, on=True)
    c.t(X0 + 4, 186, "learned by the fleet, each new brain measured against the one before (the ladder)", 11, "ink")


def d_howto(c, D, A):
    c.h(X0, 22, "the left edge of every diagram", 12)
    names = [("the game", "treadcore, the multiplayer tank game"), ("the fleet", "orrery's Mac and its machines"),
             ("an island", "one GPU and its population"), ("a generation", "2,048 brains, 256 runs each"),
             ("a run", "one world, up to 2 minutes of game"), ("a step", "0.1 s: senses in, actions out"),
             ("the net", "71 -> 48 -> 48 -> 6, the brain")]
    for i, (a, b) in enumerate(names):
        y = 38 + i * 20
        c.t(X0 + 4, y + 10, a, 11.5, "s1" if i in (3, 4) else "ink", w=650 if i in (3, 4) else 400)
        c.t(X0 + 100, y + 10, b, 11)
    c.box(560, 30, 330, 140, "reading one", ["outlined in blue: the levels a paragraph is about",
                                              "(here: a generation and a run)", "the rest: the paragraph's mechanism,",
                                              "flows left to right, labels on the arrows;", "a sketch says so in its caption"], "on")


def d_day(c, D, A):
    ev = [(8.5, "PRs #3, #4, #5 merged", "4da7125 1d82591 f45bf75"), (9.15, "the read", "09:09"), (9.3, "first edition", "15f859f"),
          (9.6, "its film", "fa1b2c4"), (11.67, "second edition", "60427b0"), (12.6, "third edition", "this")]
    t0, t1 = 8.0, 13.0
    sx = lambda t: X0 + 20 + (X1 - X0 - 40) * (t - t0) / (t1 - t0)
    c.l(sx(t0), 100, sx(t1), 100, "dim", 1.6)
    for hh in range(8, 14):
        c.l(sx(hh), 96, sx(hh), 104, "dim")
        c.t(sx(hh), 118, "%02d:00" % hh, 10.5, "dim", "m")
    for i, (t, a, b) in enumerate(ev):
        up = i % 2 == 0
        c.dot(sx(t), 100, 5, "s1" if i != 5 else "s3")
        y = 40 if up else 150
        c.l(sx(t), 100, sx(t), y + (8 if up else -14), "line")
        c.t(sx(t), y, a, 11, "ink", "m", 600)
        c.t(sx(t), y + 14, b, 10, "dim", "m", mono=True)


def d_asks2(c, D, A):
    rows = [("\"more details. more graphs\"", "17 figures, and these diagrams"), ("\"describe the raining\"", "Section V, from five weeks of tables"),
            ("\"high level overviews ... ELI5\"", "At a glance; Section II's words"), ("\"how we can add implimentation\"", "Section XV, file by file"),
            ("\"a plan ... gantt chart\"", "Section XVI, Fig. 20, Table XIII")]
    for i, (a, b) in enumerate(rows):
        y = 12 + i * 34
        c.box(X0, y, 260, 26, None)
        c.t(X0 + 9, y + 17, a, 11.5, "ink")
        c.a(X0 + 262, y + 13, 540, y + 13)
        c.box(542, y, X1 - 542, 26, None, (), "on")
        c.t(551, y + 17, b, 11.5, "ink")


def d_asks3(c, D, A):
    rows = [("a diagram per paragraph", "these: the system outward in, then the mechanism"), ("the sensor level", "Section VII"),
            ("the future architecture, outside in", "Section XII: one brain, the fleet"), ("grow the matrix, keep the past", "Section IX: ATTEND-plus"),
            ("vision bots", "Section XII: the recon drone's tokens"), ("recent inputs and decisions", "Section XII: the cache of moments"),
            ("an implementation", "attend.py, Section XV, Table XII")]
    for i, (a, b) in enumerate(rows):
        y = 8 + i * 27
        c.box(X0, y, 250, 22, None)
        c.t(X0 + 9, y + 15, a, 11, "ink")
        c.a(X0 + 252, y + 11, 530, y + 11)
        c.box(532, y, X1 - 532, 22, None, (), "on")
        c.t(541, y + 15, b, 11, "ink")


def d_readonly(c, D, A):
    c.box(X0, 20, 170, 70, "treadcore main", ["f45bf75, crucible.cu,", "the game's source"])
    c.box(X0, 110, 170, 70, "the queue", ["tables, milestones,", "the trace of trial 0028"])
    c.box(500, 60, 170, 80, "orrery (this report)", ["reads; computes;", "writes only docs/ and", "tools/report/"], "on")
    c.a(X0 + 172, 55, 498, 90, "reads")
    c.a(X0 + 172, 145, 498, 115, "reads")
    c.box(720, 20, 170, 60, "the islands", ["no job sent"], None, dash="4 3")
    c.box(720, 110, 170, 60, "treadcore's PRs", ["none opened"], None, dash="4 3")
    c.a(672, 90, 718, 52, "no write", dash="3 3")
    c.a(672, 110, 718, 138, "no write", dash="3 3")


# ---- II to V -----------------------------------------------------------------------------------------------------

def d_outward(c, D, A):
    rows = [("the game", "treadcore: tanks, pillboxes, bases, ore, drones; a city to win"),
            ("the fleet", "orrery on the Mac plans and elects; CPU lanes test the game's own brain"),
            ("an island", "one GPU (calber, whitewolf, boburner), one population of 2,048"),
            ("a segment", "100 generations, 3 to 4 hours, one job in the queue; then an election"),
            ("a generation", "2,048 brains x 256 runs, about 2 minutes; the best quarter breed"),
            ("a run", "one world: its walls, pillboxes and their health; up to 2 minutes of game"),
            ("a step", "0.1 s: the senses measured, the rules decide, the net corrects"),
            ("the net", "71 -> 48 -> 48 -> 6: 6,102 numbers, its genes")]
    for k, (a, b) in enumerate(rows):
        x, y, w, h = X0 + 16 * k, 8 + 30 * k, X1 - X0 - 32 * k, c.H - 16 - 34 * k
        c.r(x, y, w, h, "tile" if k == 0 else "none", "s1" if k in (2, 4, 7) else "line", 1.6 if k in (2, 4, 7) else 1.1)
        c.h(x + 8, y + 17, a, 12)
        c.t(x + 96, y + 17, b, 11)


def d_throne(c, D, A):
    n = sum(1 for x in D["training"]["elections"] if x["t"] > D["milestones"][-1]["made"][:16])
    for k in range(n):
        c.dot(X0 + 6 + (k % 24) * 9, 22 + (k // 24) * 12, 3, "s2" if k >= n - 9 else "dim", op=0.8)
    c.t(X0, 180, "%d challengers since 30 November (orange: the NEAR home's)" % n, 10.5)
    c.a(X0 + 222, 90, 470, 90, "each one asks")
    c.box(472, 54, 170, 72, "a skill lost?", ["any gauntlet floor broken", "C7, T3, K3 ..."], "warn")
    c.a(644, 72, 716, 46, "no: elected")
    c.a(644, 110, 716, 140, "yes: kept M0083", on=True)
    c.box(718, 20, 170, 48, None, ["(none since 30 November)"], None, dash="4 3")
    c.box(718, 112, 170, 60, "M0083 stays", ["the anchor in practice"], "on")


def d_dumbbell(c, D, A):
    x0, w = X0 + 120, 420
    sx = lambda v: x0 + w * v
    c.t(x0, 18, "share of the gauntlet file passed (0 to 1); M0083 blue, the NEAR candidates orange, the floor black", 10.5)
    rows = [("C7, outside the ring", 0.94, (0.27, 0.45), 0.88), ("T3, build a base", 1.0, (0.73, 0.83), 0.94), ("all 24, mean", 0.843, (0.77, 0.81), None)]
    for i, (lab, m, (lo, hi), fl) in enumerate(rows):
        y = 44 + i * 36
        c.t(x0 - 10, y + 4, lab, 11.5, "ink", "e")
        c.l(sx(0), y, sx(1), y, "line", 1)
        c.r(sx(lo), y - 5, sx(hi) - sx(lo), 10, "s2", None, rx=4)
        c.l(sx(hi), y, sx(m), y, "dim", 1, "2 2")
        c.dot(sx(m), y, 5, "s1")
        if fl:
            c.l(sx(fl), y - 10, sx(fl), y + 10, "ink", 2)
    for v in (0, 0.5, 1):
        c.t(sx(v), 158, "%g" % v, 10, "dim", "m")
    c.box(X0 + 560, 30, 112, 110, "duel", ["+27 to +33 se", "for NEAR:", "it wins the", "fight"], "ok")


def d_funnel(c, D, A):
    rows = [("elections in the maze home", 2303, "s1"), ("beat the newest by > 2 se", 871, "s1"), ("elected", 31, "s3")]
    for i, (lab, v, cc) in enumerate(rows):
        y = 20 + i * 34
        w = 420 * v / 2303
        c.r(X0 + 160 - 0, y, max(w, 3), 24, cc, None, rx=4, op=0.85)
        c.t(X0 + 150, y + 16, lab, 11.5, "ink", "e")
        c.t(X0 + 166 + max(w, 3), y + 16, "{:,}".format(v) + ("" if i == 0 else "  (%.1f%%)" % (100 * v / 2303)), 11, "ink")
    c.box(X0, 128, X1 - X0, 50, "M0083 itself", ["-0.4 se head to head, yet elected: the gauntlet +1.48 z against a bar eased to 1.00 (a step forward)"], "on")


def d_tags(c, D, A):
    c.box(X0 + 10, 60, 150, 70, "M0083", ["23,064 bytes", "of bare floats"], "on")
    tags = [("a fingerprint", "a hash, checked on every island"), ("a name", "the anchor; calber 4348 the challenger"),
            ("its senses", "SENSES-71 in the spec"), ("its source", "crucible.cu pinned by brain-3")]
    for i, (a, b) in enumerate(tags):
        y = 14 + i * 42
        c.box(470, y, 330, 34, None)
        c.h(480, y + 15, a, 11.5)
        c.t(480, y + 28, b, 10.5)
        c.a(X0 + 162, 95, 468, y + 17)
    c.t(X1, 186, "locking writes down what already holds", 10.5, "dim", "e")


def d_file(c, D, A):
    c.h(X0, 20, "today", 12)
    c.r(X0, 30, 260, 34, "same", None, op=0.5)
    c.t(X0 + 8, 52, "5,766 floats, no header", 11, "ink", mono=True)
    c.t(X0, 86, "not in nets.py; its shape guessed from its size", 10.5)
    c.a(X0 + 264, 47, 500, 47, "register (L1)", on=True)
    c.h(502, 20, "locked", 12)
    parts = [("TCNET2", 60, "s1"), ("spec", 34, "s4"), ("NIN", 30, "s4"), ("H", 24, "s4"), ("NOUT", 34, "s4"), ("weights ...", 202, "same")]
    x = 502
    for n, w, cc in parts:
        c.r(x, 30, w - 2, 34, cc, None, op=0.75 if cc != "same" else 0.5)
        c.t(x + (w - 2) / 2, 52, n, 10.5, "ink", "m", mono=True)
        x += w
    c.t(502, 86, "a header, a hash, an entry in nets.py; a role", 10.5)
    for i, (r, d) in enumerate((("anchor", "M0083: the floors, the census"), ("challenger", "calber 4348: the duel"))):
        c.box(502 + i * 196, 104, 186, 52, r, [d], "on" if i == 0 else None)


def d_anchor(c, D, A):
    c.box(X0 + 250, 70, 160, 60, "M0083, pinned", ["the anchor: fixed"], "on")
    for i, n in enumerate(("calber", "whitewolf", "boburner")):
        x = X0 + 20 + i * 220
        y = 10 if i != 1 else 150
        if i == 1:
            continue
        c.box(x, y, 150, 40, n, ["keeps searching"])
    c.box(X0 + 20, 150, 150, 40, "whitewolf", ["keeps searching"])
    c.a(X0 + 170, 30, X0 + 248, 84, "a candidate")
    c.a(X0 + 170, 170, X0 + 248, 116, "a candidate")
    c.a(X0 + 412, 100, 700, 100, "its floors held?", ly=92)
    c.box(702, 70, 186, 60, "a successor", ["only then; the bar moves up"], "ok")


def d_budget(c, D, A):
    sx = lambda b: X0 + 620 * b / 52000
    segs = [("the learner: 6,102 floats", 24408, "s1"), ("its opponent: 6,102", 24408, "same"), ("spare", 336, "s3")]
    x = sx(0)
    for lab, b, cc in segs:
        c.r(x, 40, sx(b) - sx(0) - 1, 34, cc, None, rx=3, title="%s: %s bytes" % (lab, format(b, ",")))
        if b > 1000:
            c.t(x + 8, 62, lab, 11, "ink")
        x = x + sx(b) - sx(0)
    c.l(sx(49152), 30, sx(49152), 132, "ink", 2, "4 3")
    c.t(sx(49152), 24, "49,152 bytes: a Pascal block", 10.5, "ink", "m")
    c.t(sx(48816) - 4, 92, "336 bytes spare", 10.5, "s3", "e")
    c.r(sx(0), 108, sx(48816) - sx(0), 18, "same", None, rx=3, op=0.4)
    c.r(sx(48816), 108, sx(49200) - sx(48816) + 1, 18, "s2", None, rx=2)
    c.t(sx(0) + 6, 121, "one more sense: 48 weights a net, x2 nets, x4 bytes = 384 bytes", 10.5, "ink")
    c.t(sx(0), 152, "74 inputs would need 49,968 bytes: the build fails at the static_assert (crucible.cu:173)", 10.5)


def d_blockers(c, D, A):
    gates = [("C7, T3", ["no NEAR net", "holds both"], "N1, N2"), ("live source", ["every segment", "ships it"], "L3, brain-3"),
             ("no register", ["bare floats,", "no TCNET2"], "L1, U4"), ("two brains", ["71 senses", "and 160"], "U2-U6"),
             ("lost hours", ["the driver,", "the 4 h limit"], "watch")]
    c.t(X0, 18, "today", 11.5, "ink")
    c.t(X1, 18, "locked", 11.5, "ink", "e")
    c.a(X0, 30, X1, 30, None, on=True)
    w = (X1 - X0) / 5
    for i, (a, b, fix) in enumerate(gates):
        x = X0 + i * w + 6
        c.box(x, 44, w - 12, 64, a, b, "warn", 10.5)
        c.a(x + (w - 12) / 2, 110, x + (w - 12) / 2, 132, "removed by")
        c.box(x, 134, w - 12, 34, None, (), "ok")
        c.t(x + (w - 12) / 2, 156, fix, 11.5, "ink", "m", 600)


def d_compass(c, D, A):
    cx, cy = X0 + 150, 110
    c.ring(cx, cy, 70, "s1", 1.2, "4 3")
    c.t(cx, cy + 86, "the rays see the enemy to 10 tiles", 10.5, "s1", "m")
    tank(c, cx, cy)
    c.r(cx + 90, 40, 10, 130, "ink", None, rx=2)
    for k in range(5):
        c.dot(cx + 130 + (k % 2) * 14, 60 + k * 18, 7, "s3", op=0.55)
    c.dot(cx + 160, 80, 7, "s2")
    c.t(cx + 172, 76, "the enemy", 10.5, "s2")
    c.a(cx + 4, cy - 4, cx + 150, 84, None, dash="5 3", c="s2")
    c.t(cx + 40, 20, "in[27-29]: its bearing,", 10.5, "s2", "m", halo=True)
    c.t(cx + 40, 34, "at any range, through walls", 10.5, "s2", "m", halo=True)
    c.r(cx - 120, 150, 12, 10, "s4", None, rx=2)
    c.t(cx - 104, 159, "a crate: not sensed", 10.5)
    c.box(600, 20, 288, 72, "the game's player", ["sees within 10 tiles, and not", "into the trees"], None)
    c.box(600, 104, 288, 72, "the net today", ["the same rays, and a compass", "to the enemy (decide: D2)"], "warn")


def d_three_ways(c, D, A):
    c.box(X0, 66, 140, 60, "the lock", ["M0083, 71 senses"], "on")
    ways = [("measure", "E1 to E3: what each sense is worth"), ("win back", "C7 and T3 in the NEAR home"), ("attention", "ATTEND-plus on one island")]
    for i, (a, b) in enumerate(ways):
        y = 10 + i * 60
        c.box(480, y, 400, 48, a, [b], "ok" if i < 2 else "on")
        c.a(X0 + 142, 96, 478, y + 24)


def d_lineage(c, D, A):
    rnd = random.Random(11)
    cols = 5
    pts = {}
    for g in range(cols):
        for k in range(8):
            x, y = X0 + 40 + g * 140, 22 + k * 20
            pts[g, k] = (x, y)
    keep = {}
    for g in range(cols):
        ranked = list(range(8))
        keep[g] = ranked[:2]
        for k in range(8):
            x, y = pts[g, k]
            c.dot(x, y, 6, "s1" if k < 2 else "same", "dim" if k >= 2 else None)
        c.t(pts[g, 0][0], 190, "generation %s" % ("g" if g == 0 else "g+%d" % g), 10.5, "dim", "m")
        if g:
            for k in range(8):
                p = rnd.choice(keep[g - 1])
                c.l(pts[g - 1, p][0] + 6, pts[g - 1, p][1], pts[g, k][0] - 6, pts[g, k][1], "s1" if k < 2 else "line", 1.1, op=0.8)



def d_ga(c, D, A):
    items = [("score", ["2,048 means", "of 256 runs"]), ("sort", ["best first"]), ("keep 16", ["the elite,", "copied as is"]),
             ("pick parents", ["evenly from", "the best 512"]), ("mutate", ["+ N(0, 0.03^2)", "on all 6,102"])]
    flow(c, 30, 70, items, [None, None, "ok", "on", "on"])
    c.box(X0, 124, 300, 50, None, ["crossover: none; sigma: fixed", "the only signal: a run's total pay"], "warn")
    c.box(540, 124, 350, 50, None, ["no gradient, no credit to a step,", "a unit or a sense: only the rank"], None)


def d_tests(c, D, A):
    fam = [("B", "breach", ["B1"]), ("C", "combat", ["C1", "C2", "C7", "C8", "C19", "C21"]), ("F", "forest", ["F1", "F2", "F3"]),
           ("K", "keep", ["K1", "K2", "K3"]), ("M", "mazes", ["M0", "M1", "M2", "M3"]), ("N", "mazes, in reach", ["N0", "N1", "N2", "N3"]),
           ("T", "territory", ["T1", "T2", "T3"])]
    for i, (f, n, ids) in enumerate(fam):
        y = 10 + i * 24
        c.t(X0 + 110, y + 15, n, 11.5, "ink", "e")
        for k, t in enumerate(ids):
            x = X0 + 120 + k * 62
            hot = t in ("C7", "T3")
            c.r(x, y, 56, 20, "s2" if hot else "tile", "s2" if hot else "line", 1.2, op=None)
            c.t(x + 28, y + 14, t, 11, "base" if hot else "ink", "m", 600)
    c.box(728, 20, 160, 140, "24 files", ["asked at a segment's", "end; half of every", "member's runs", "rehearse their", "families (task-p 0.5)", "orange: NEAR loses"], None, 10.5)


def d_c7t3(c, D, A):
    cx, cy = X0 + 150, 100
    c.ring(cx, cy, 64, "s2", 1.4, "4 3")
    c.r(cx - 7, cy - 7, 14, 14, "ink", None, rx=2)
    c.t(cx + 60, cy - 66, "its ring, 8 tiles", 10.5, "s2", "m")
    tx = cx - 78
    tank(c, tx, cy + 4, 0.9)
    c.l(tx + 6, cy, cx - 8, cy, "s1", 1.6, "3 2")
    c.t(tx, cy - 26, "the gun reaches 10", 10.5, "s1", "m")
    c.t(cx, 20, "C7: shell it from outside its reach", 11, "ink", "m", 600)
    x0 = 560
    c.r(x0 + 20, 40, 160, 100, "s3", "s3", op=0.2)
    c.r(x0 + 90, 80, 14, 14, "ink", None, rx=2)
    tank(c, x0 + 60, 96, 0.9)
    c.t(x0 + 100, 20, "T3: take the ground, then hold it", 11, "ink", "m", 600)
    for k in range(6):
        c.r(x0 + 200 + k * 14, 84, 10, 10, "s3" if k < 4 else "same", None, rx=2)
    c.t(x0 + 240, 112, "held, time running", 10.5, "dim", "m")
    c.t(x0 + 100, 160, "NEAR's candidates: 0.73-0.83, floor 0.94", 10.5, "s2", "m")
    c.t(cx, 172, "NEAR's candidates: 0.27-0.45, floor 0.88", 10.5, "s2", "m")


def d_homes(c, D, A):
    T = D["training"]
    import datetime as dt
    ep = lambda s_: dt.datetime.fromisoformat(s_[:16]).timestamp()
    t0, t1 = ep(T["homes"][0]["from"]), ep(T["homes"][-1]["to"])
    sx = lambda t: X0 + (X1 - X0) * (t - t0) / (t1 - t0)
    shapes = {"duel": "32-32-32-3", "hybrid": "35-32-32-4", "world": "55-48-48-4", "forest": "55-48-48-4", "maze": "64-48-48-6", "NEAR": "71-48-48-6"}
    for i, h in enumerate(T["homes"]):
        a, b = sx(ep(h["from"])), sx(ep(h["to"]))
        g = int(sum(T["gens"][h["short"]].values()))
        c.r(a, 40, max(b - a - 2, 3), 40, "s1", None, rx=3, op=0.25 + 0.12 * i)
        hgt = 60 * math.log10(g) / math.log10(521737)
        c.r(a, 150 - hgt, max(b - a - 2, 3), hgt, "s4", None, rx=2, op=0.8, title="%s: %s generations" % (h["short"], format(g, ",")))
        if b - a > 40:
            c.t((a + b) / 2, 56, h["short"], 11, "ink", "m", 600)
            if b - a > 95:
                c.t((a + b) / 2, 72, shapes[h["short"]], 10, "ink", "m", mono=True)
            c.t((a + b) / 2, 166, "{:,}".format(g), 10.5, "ink", "m")
    c.t(X0, 24, "the homes, 28 October to 4 December (the net's shape in each)", 10.5)
    c.t(X0, 184, "generations played in each (bar height on a log scale); forest and NEAR are too short to label", 10.5)


def d_multiply(c, D, A):
    items = [("247,632", "generations"), ("2,048", "brains each"), ("256", "runs each"), ("129.8 billion", "runs")]
    w = 140
    for i, (b, s) in enumerate(items):
        x = X0 + i * (w + 36)
        c.chip(x, 40, w, 64, b, s, "on" if i == 3 else None)
        if i:
            c.t(x - 18, 78, "=" if i == 3 else "x", 20, "ink", "m", 700)
    c.t(X0, 26, "the maze home, 6 November to 3 December", 11, "ink")
    for k in range(40):
        c.r(X0 + k * 16.8, 130, 13, 13, "tile", "line", 1)
        c.r(X0 + k * 16.8 + 4, 134, 5, 5, "dim", None, rx=1)
    c.t(X0, 164, "each run a world of its own: its own walls, pillboxes and their health", 10.5)


def d_paths(c, D, A):
    x0, w = X0 + 120, 520
    sx = lambda v: x0 + w * v / 83
    c.t(x0 - 10, 46, "how made", 11.5, "ink", "e")
    x = sx(0)
    for lab, n, cc in (("early", 15, "same"), ("by the rule", 35, "s1"), ("forced, 3 h dry", 33, "s4")):
        c.r(x, 30, sx(n) - sx(0) - 1, 26, cc, None, rx=3)
        c.t(x + 6, 48, "%s: %d" % (lab, n), 11, "ink")
        x += sx(n) - sx(0)
    c.t(x0 - 10, 100, "made on", 11.5, "ink", "e")
    x = sx(0)
    for lab, n, cc in (("boburner", 40, "s1"), ("calber", 30, "s2"), ("whitewolf", 13, "s3")):
        c.r(x, 84, sx(n) - sx(0) - 1, 26, cc, None, rx=3)
        c.t(x + 6, 102, "%s: %d" % (lab, n), 11, "ink")
        x += sx(n) - sx(0)
    c.t(x0, 140, "83 milestones on the world ladder, M0001 to M0083", 10.5)


def d_forced(c, D, A):
    rows = [("refused since M0083", 282, "dim"), ("held every floor", 66, "s1"), ("yardstick no worse than -2 z", 66, "s1"),
            ("stepped forward on the gauntlet (z > 0)", 0, "s2")]
    for i, (lab, v, cc) in enumerate(rows):
        y = 16 + i * 36
        w = 380 * v / 282
        c.t(X0 + 250, y + 16, lab, 11.5, "ink", "e")
        c.r(X0 + 260, y, max(w, 2), 24, cc, None, rx=3, op=0.85)
        c.t(X0 + 266 + max(w, 2), y + 16, str(v) + ("  (the best: -0.29 z)" if i == 3 else ""), 11.5, "ink")
    c.t(X0, 172, "the forced election takes the window's best that passed all three; since M0083 there has been none", 10.5)


def d_curves(c, D, A):
    T = D["training"]
    pts = [p for p in T["points"] if p["island"] == "calber-cuda" and p["home"] == 4]
    keys = [("mean", "pay: level", 1.5, 2.6), ("yard", "yardstick: spent", 0.55, 0.68), ("pill", "pillboxes taken: fell", 0.0, 0.4)]
    w, g = 150, 18
    for i, (k, lab, lo, hi) in enumerate(keys):
        x = X0 + i * (w + g)
        c.r(x, 30, w, 110, "tile", "line", 1)
        vs = [p[k] for p in pts if p[k] is not None]
        d = " ".join("%.1f,%.1f" % (x + 6 + (w - 12) * j / (len(vs) - 1), 132 - 96 * (min(max(v, lo), hi) - lo) / (hi - lo)) for j, v in enumerate(vs))
        c.o.append('<polyline points="%s" style="fill:none;stroke:var(--s2);stroke-width:1.8"/>' % d)
        c.t(x + w / 2, 160, lab, 11, "ink", "m", 600)
    x = X0 + 3 * (w + g)
    c.r(x, 30, w, 110, "tile", "line", 1)
    for j, (lab, v) in enumerate((("duel", 1.5), ("world", 7), ("maze", 25), ("NEAR", 120))):
        hh = 96 * math.log10(v * 10) / math.log10(1300)
        c.r(x + 10 + j * 34, 136 - hh, 24, hh, "s4", None, rx=2)
        c.t(x + 22 + j * 34, 150, lab, 9.5, "dim", "m")
    c.t(x + w / 2, 166, "seconds a generation: x5", 11, "ink", "m", 600)
    c.t(X0, 20, "calber in the maze home, one point a day (the line breaks between homes)", 10.5)


def d_timescales(c, D, A):
    bands = [("a step, 0.1 s", "the gate: rules alone, or corrected", 0.16, None), ("a run, up to 120 s", "memory (2 bits), route cache, READY, watchdog", 0.44, None),
             ("generations: hours to weeks", "the genes: chosen by the crucible", 1.0, "on")]
    for i, (a, b, f, tone) in enumerate(bands):
        w = (X1 - X0) * f
        y = 14 + i * 54
        c.box(X0, y, w, 46, a, [b], tone)
    c.t(X1, 186, "only the slowest is chosen; the other two are fixed for a run", 10.5, "dim", "e")


def d_shared(c, D, A):
    c.h(X0, 18, "today: a slot's own weights", 12)
    for r in range(12):
        x = X0 + r * 24
        c.r(x, 28, 20, 60, "s2", None, rx=2, op=0.35 + 0.05 * (r % 3))
        c.t(x + 10, 102, str(r), 10, "dim", "m")
    c.t(X0, 124, "24 ray inputs x 48 = 1,152 weights; a mutation moves one slot", 10.5)
    x0 = 560
    c.h(x0, 18, "ATTEND: one reader for all twelve", 12)
    c.box(x0 + 110, 30, 90, 36, "P_ray", ["8 x 3 = 24"], "on")
    for r in range(12):
        x = x0 + r * 26
        c.r(x, 110, 20, 20, "tile", "line", 1)
        c.l(x0 + 155, 66, x + 10, 110, "s1", 1, op=0.7)
    c.t(x0, 150, "one mutation of P_ray changes all 12 readings,", 10.5)
    c.t(x0, 164, "every step: few, shared weights (an argument)", 10.5)


def d_levers(c, D, A):
    rows = [("one opponent a member", "common random numbers", "M5, M6"), ("each member its own dice", "common random numbers", "M6"),
            ("sigma fixed, no pull", "QK-norm, temperatures, a pull", "D4"), ("credit only by rank", "shared weights (ATTEND)", "A, T"),
            ("a floor refuses any loss", "find the sense that costs it", "N1, N2"), ("the route's time", "PR #5, and the rest", "backlog 5")]
    for i, (a, b, ids) in enumerate(rows):
        y = 8 + i * 30
        c.box(X0, y, 250, 24, None, (), "warn")
        c.t(X0 + 9, y + 16, a, 11.5, "ink")
        c.a(X0 + 252, y + 12, 520, y + 12)
        c.box(522, y, 280, 24, None, (), "ok")
        c.t(531, y + 16, b, 11.5, "ink")
        c.t(X1, y + 16, ids, 11, "s1", "e", 600)


# ---- VI: the net as it runs today ---------------------------------------------------------------------------------

def d_step(c, D, A):
    items = [("measure", ["71 senses"]), ("the rules", ["turn, throttle,", "fire"]), ("the net", ["reads the 71", "and the rules' 3"]),
             ("6 outputs", ["3 corrections,", "gate, 2 memories"]), ("act", ["gate > 0: rules", "+ correction"])]
    flow(c, 40, 66, items, [None, None, "on", None, "ok"])
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (X0 + 3.5 * 140, 108, X0 + 400, 170, X0 + 100, 170, X0 + 60, 108), "s4", 1.6, marker=True)
    c.t(X0 + 270, 166, "out[4..5] read back as in[62..63], the next step", 10.5, "dim", "m")
    c.t(X0, 26, "one step, 0.1 s of game", 11, "ink")


def d_layers(c, D, A):
    cols = [(71, "71 in"), (48, "48"), (48, "48"), (6, "6 out")]
    xs = [X0 + 20, X0 + 210, X0 + 400, X0 + 590]
    for (n, lab), x in zip(cols, xs):
        h = 140 * n / 71
        c.r(x, 30 + (140 - h) / 2, 22, h, "s1" if n != 71 else "same", None, rx=3, op=0.8)
        c.t(x + 11, 186, lab, 11, "ink", "m", 600)
    for (a, b, w, m) in ((0, 1, "71 x 48 + 48 = 3,456", "3,408 multiply-adds"), (1, 2, "48 x 48 + 48 = 2,352", "2,304"), (2, 3, "48 x 6 + 6 = 294", "288")):
        c.a(xs[a] + 26, 100, xs[b] - 4, 100)
        c.t((xs[a] + xs[b]) / 2 + 13, 82, w, 10.5, "ink", "m")
        c.t((xs[a] + xs[b]) / 2 + 13, 124, m, 10.5, "dim", "m")
    c.t(X1, 24, "6,102 weights; 6,000 multiply-adds a step", 11, "ink", "e", 600)


def d_hybrid(c, D, A):
    c.box(X0, 20, 150, 50, "the rules", ["turn, throttle, fire"])
    c.box(X0, 110, 150, 50, "the net", ["3 corrections, a gate"], "on")
    c.dot(560, 45, 14, "tile", "ink")
    c.t(560, 50, "+", 16, "ink", "m", 700)
    c.a(X0 + 152, 45, 544, 45, "always")
    # the switch: open unless the gate's output is above zero
    c.l(X0 + 152, 135, 420, 135, "dim", 1.6)
    c.dot(420, 135, 3, "ink")
    c.l(420, 135, 470, 112, "ink", 2)
    c.dot(476, 135, 3, "ink")
    c.t(445, 156, "closed when out[3] > 0", 10.5, "ink", "m")
    c.path("M476,135 H560 V61", "dim", 1.6, marker=True)
    c.a(576, 45, 640, 45)
    c.box(642, 20, 120, 50, "clamp", ["to each range"])
    c.a(764, 45, 806, 45)
    c.box(808, 20, 82, 50, "act", [])
    c.t(X0, 186, "gate shut: the tank plays the rules exactly; open: the rules corrected", 10.5)


def d_outputs(c, D, A):
    c.h(X0, 20, "turn", 12)
    cx, cy = X0 + 90, 110
    c.path("M%d,%d A70,70 0 0,1 %d,%d" % (cx - 70, cy, cx + 70, cy), "line", 1.5)
    for v in (-1, -0.5, 0, 0.5, 1):
        a = math.pi / 2 - v * math.pi / 2
        c.l(cx, cy, cx + 70 * math.cos(a), cy - 70 * math.sin(a), "s1" if v == 0.5 else "line", 1.6 if v == 0.5 else 0.8)
        c.t(cx + 84 * math.cos(a), cy - 84 * math.sin(a) + 4, "%g" % v, 10, "dim", "m")
    c.t(cx, cy + 22, "a heading error of out x pi", 10.5, "ink", "m")
    x0 = X0 + 230
    c.h(x0, 20, "throttle", 12)
    c.l(x0, 80, x0 + 180, 80, "dim", 1.4)
    c.r(x0, 74, 90, 12, "same", None, rx=2, op=0.6)
    c.r(x0 + 90, 74, 90, 12, "s1", None, rx=2)
    c.t(x0 + 45, 104, "below zero: stop", 10.5, "dim", "m")
    c.t(x0 + 135, 104, "forward", 10.5, "ink", "m")
    c.t(x0 + 90, 124, "no reverse", 10.5, "ink", "m", 600)
    x0 = X0 + 460
    c.h(x0, 20, "fire: all of", 12)
    for i, t in enumerate(("the net says fire", "the gun is ready", "no shell of its own in flight", "a shell left")):
        c.box(x0, 30 + i * 30, 170, 24, None)
        c.t(x0 + 8, 46 + i * 30, t, 11, "ink")
        c.a(x0 + 172, 42 + i * 30, x0 + 196, 90)
    c.dot(x0 + 204, 90, 9, "s1")
    c.t(x0 + 204, 94, "&", 11, "base", "m", 700)


def d_loops(c, D, A):
    cx, cy = X0 + 330, 100
    c.box(cx - 60, cy - 26, 120, 52, "the net", ["71 -> 6"], "on")
    loops = [("memory", "every step: out[4..5] back in", -150, -60), ("the errand", "the route to the goal", 150, -60),
             ("watchdog", "1.5 s spin: gate shut 2 s", -190, 40), ("READY", "low: the depot first", 190, 40), ("route cache", "rebuilt on change", 0, 78)]
    for a, b, dx, dy in loops:
        x, y = cx + dx, cy + dy
        c.box(x - 80, y - 16, 160, 36, a, [b] if False else (), None)
        c.t(x - 72, y + 14, b, 10, "dim")
        if dx < 0:
            c.a(x + 80, y, cx - 62, cy + dy * 0.2)
        elif dx > 0:
            c.a(x - 80, y, cx + 62, cy + dy * 0.2)
        else:
            c.a(x, y - 18, cx, cy + 28)


def d_twins(c, D, A):
    c.box(X0, 30, 220, 80, "crucible.cu: think()", ["CUDA, on the islands", "trains the line"], "on")
    c.box(660, 30, 228, 80, "onenet.rs: think()", ["Rust, in the game", "plays the elected net"], "on")
    c.a(X0 + 222, 60, 658, 60, "the same sums")
    c.a(658, 80, X0 + 222, 80, "parity: 2.83e-7")
    c.box(X0 + 240, 130, 400, 46, None, ["the game pads NEAR's 7 senses with zeros today;", "its champion \"plays but does not yet fight\" (SPEC-BRAIN-2)"], "warn")


# ---- VII: the senses at the sensor level --------------------------------------------------------------------------

def d_instruments(c, D, A):
    items = [("rays", ["12 x 3 channels", "every step"]), ("own, enemy", ["8 numbers"]), ("nearest pillbox", ["one slot, 8"]),
             ("route", ["a grid search", "every 3 steps"]), ("arcs, whiskers", ["imagined drives", "and feelers"])]
    flow(c, 20, 60, items, gap=14)
    c.a(X0 + 330, 84, X0 + 330, 116, "71 numbers in -1..1")
    c.box(X0 + 230, 118, 200, 50, "the net (or ATTEND)", ["reads numbers, never the arena"], "on")


def d_rays(c, D, A):
    cx, cy = X0 + 150, 104
    c.r(X0 + 20, 14, 270, 176, "none", "ink", 1.6, rx=2)
    c.ring(cx + 90, cy - 40, 14, "ink", 1.6)
    c.r(cx - 120, cy + 30, 60, 10, "s3", None, op=0.6)
    tank(c, cx, cy)
    for r in range(12):
        a = -math.pi / 2 + r * math.pi / 6
        dx, dy = math.cos(a), math.sin(a)
        t = 200
        for x_, y_ in ((X0 + 20, None), (X0 + 290, None)):
            if dx:
                tt = (x_ - cx) / dx
                if tt > 0:
                    t = min(t, tt)
        for y_ in (14, 190):
            if dy:
                tt = (y_ - cy) / dy
                if tt > 0:
                    t = min(t, tt)
        c.l(cx, cy, cx + t * dx, cy + t * dy, "s1" if r in (1, 2) else "line", 1.2)
    c.dot(cx + 34, cy - 60, 6, "s2")
    c.t(cx + 44, cy - 62, "enemy, within 10", 10, "s2")
    c.box(560, 14, 328, 160, "one ray, three numbers", ["wall, pillar or tank: 1 - t/40", "    (1 touching, 0 nothing within 40)",
                                                       "the enemy on it: within 10 tiles,", "    not deep in trees beyond 3",
                                                       "a live pillbox not its own on it", "", "12 rays every 30 degrees from the heading"], None, 11, mono=False)


def d_body(c, D, A):
    rows = [("24", "own speed", "/ top speed"), ("25", "own armour", "/ 100"), ("26", "gun ready", "1 or 0"), ("27", "the enemy's armour", "/ 100"),
            ("28-29", "its bearing", "sin, cos: any range"), ("30", "its shell", "nearness within 10"), ("31", "a constant", "1")]
    for i, (k, a, b) in enumerate(rows):
        y = 10 + i * 25
        c.r(X0, y, 54, 20, "s2" if k == "28-29" else "tile", "line", 1)
        c.t(X0 + 27, y + 14, k, 10.5, "base" if k == "28-29" else "ink", "m", 600, mono=True)
        c.t(X0 + 64, y + 14, a, 11.5, "ink")
        c.t(X0 + 220, y + 14, b, 11)
    c.box(600, 40, 288, 90, "the compass", ["28-29 are given through walls", "and trees, at any range:", "Section IV's question (D2)"], "warn")


def d_slot(c, D, A):
    cx, cy = X0 + 120, 100
    for k, (x, y) in enumerate(((cx + 90, cy - 50), (cx + 140, cy + 30), (cx - 80, cy + 60))):
        c.r(x - 7, y - 7, 14, 14, "ink" if k == 0 else "same", None, rx=2)
    c.ring(cx + 90, cy - 50, 60, "s2", 1.2, "4 3")
    tank(c, cx, cy)
    c.l(cx, cy, cx + 90, cy - 50, "s1", 1.6)
    c.t(cx + 30, cy - 36, "the nearest", 10.5, "s1", halo=True)
    c.box(520, 10, 368, 168, "inputs 47-54", ["47-48  its bearing: sin, cos", "49     nearness, to 40 tiles", "50     its reload (0: it can fire)",
                                               "51     its health", "52     it has you: in its 8-tile ring,", "       and a clear line",
                                               "53-54  own shells /24, reload /4 s"], None, 11, mono=True)


def d_route(c, D, A):
    n, cs, x0, y0 = 10, 16, X0 + 10, 14
    walls = {(3, k) for k in range(1, 8)} | {(6, k) for k in range(3, 10)}
    goal = (8, 2)
    dist = {goal: 0}
    q = [goal]
    while q:
        a = q.pop(0)
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b = (a[0] + d[0], a[1] + d[1])
            if 0 <= b[0] < n and 0 <= b[1] < n and b not in walls and b not in dist:
                dist[b] = dist[a] + 1
                q.append(b)
    for i in range(n):
        for j in range(n):
            x, y = x0 + i * cs, y0 + j * cs
            if (i, j) in walls:
                c.r(x, y, cs - 1, cs - 1, "ink", None, rx=1)
            else:
                c.r(x, y, cs - 1, cs - 1, "tile", "line", 0.6, rx=1)
                c.t(x + cs / 2, y + cs / 2 + 4, str(dist.get((i, j), "")), 8.5, "s3" if (i, j) == goal else "dim", "m")
    start = (1, 8)
    p = start
    pts = [p]
    while dist.get(p, 0) > 0:
        p = min(((p[0] + d[0], p[1] + d[1]) for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (p[0] + d[0], p[1] + d[1]) in dist), key=lambda b: dist[b])
        pts.append(p)
    c.path("M" + " L".join("%.1f,%.1f" % (x0 + a * cs + cs / 2, y0 + b * cs + cs / 2) for a, b in pts), "s1", 2.2)
    c.dot(x0 + start[0] * cs + cs / 2, y0 + start[1] * cs + cs / 2, 5, "s1")
    c.dot(x0 + goal[0] * cs + cs / 2, y0 + goal[1] * cs + cs / 2, 5, "s3")
    c.box(420, 14, 468, 150, "the route", ["32 x 32 cells of 2 tiles; a cell shut under a wall or pillar",
                                           "breadth-first from the goal: each cell its steps to go",
                                           "the waypoint is downhill; no local minimum survives",
                                           "made only when the straight line is shut; again when the",
                                           "goal changes cell and 30 steps passed, or a wall falls",
                                           "in 55-58: the waypoint's bearing, the length, walled off"], None, 11)
    c.t(x0, 186, "(a 10 x 10 corner of the grid, worked)", 10)


def d_arcs(c, D, A):
    cx, cy = X0 + 160, 170
    tank(c, cx, cy)
    c.r(cx + 40, 40, 90, 12, "ink", None, rx=2)
    for k, cc in ((-1, "s1"), (0, "s1"), (1, "s1")):
        x, y, a = cx, cy, -math.pi / 2
        pts = [(x, y)]
        hit = None
        for i in range(1, 7):
            a += k * 0.28
            x += 22 * math.cos(a)
            y += 22 * math.sin(a)
            if hit is None and cx + 40 <= x <= cx + 130 and 40 <= y <= 56:
                hit = i
            pts.append((x, y))
        c.path("M" + " L".join("%.1f,%.1f" % p for p in pts), cc, 1.6, dash="4 3")
        for i, (px, py) in enumerate(pts[1:], 1):
            c.dot(px, py, 3, "s2" if hit and i >= hit else cc)
    c.box(470, 20, 418, 140, "three imagined drives", ["1.5 s each, stepped every 0.25 s (6 steps)", "turning one way at half the turn rate, straight,",
                                                     "and turning the other way", "at the tank's speed, at least half the top speed",
                                                     "each reports the share of steps before the hull", "meets a wall: a wall felt 1.5 s ahead"], None, 11)


def d_whiskers(c, D, A):
    cx, cy = X0 + 150, 150
    tank(c, cx, cy)
    c.l(cx - 140, 60, cx + 140, 60, "ink", 3)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * math.pi / 4
        L = 120
        stop = None
        for i in range(1, 9):
            px, py = cx + i * 15 * math.cos(a), cy + i * 15 * math.sin(a)
            if py <= 62:
                stop = i
                break
            c.dot(px, py, 2, "s1")
        L = (stop - 1) * 15 if stop else 120
        c.l(cx, cy, cx + L * math.cos(a), cy + L * math.sin(a), "s1", 1.5)
        c.t(cx + (L + 12) * math.cos(a), cy + (L + 12) * math.sin(a) + 4, "%.2f" % (L / 120), 10, "ink", "m")
    c.box(470, 20, 418, 130, "five whiskers and the bend", ["at -90, -45, 0, 45, 90 degrees from the heading", "sampled every half tile to 4 tiles: the clear share",
                                                         "the bend: the route again from the waypoint,", "the turn between the two legs (-1..1 is -pi..pi)",
                                                         "the waypoint's distance / 40"], None, 11)


def d_often(c, D, A):
    sx = lambda t: X0 + 20 + t * 20
    rows = [("rays, own state, memory", 1, "s1"), ("waypoint, arcs, whiskers", 3, "s3"), ("the route's field, at most", 30, "s4")]
    for i, (lab, every, cc) in enumerate(rows):
        y = 40 + i * 42
        c.t(sx(0), y - 8, lab + (" every %d steps" % every if every > 1 else " every step"), 11, "ink")
        c.l(sx(0), y + 8, sx(32), y + 8, "line", 1)
        for t in range(0, 33, every):
            c.r(sx(t) - 3, y, 6, 16, cc, None, rx=1)
    for t in (0, 10, 20, 30):
        c.t(sx(t), 178, "%.0f s" % (t / 10), 10, "dim", "m")


def d_gamesense(c, D, A):
    c.box(X0, 30, 200, 70, "crucible.cu: sense()", ["on the islands"], "on")
    c.box(690, 30, 198, 70, "onenet_senses.rs", ["onenet_route.rs, in the game"], "on")
    c.a(X0 + 202, 55, 688, 55, "the same 71 numbers")
    c.a(688, 78, X0 + 202, 78, "fixtures, to 1e-5: not yet for every sense", dash="4 3")
    c.box(X0 + 220, 124, 260, 50, "the game's Observation", ["and its map: the source"], None)
    c.a(X0 + 480, 140, 688, 96)


# ---- VIII: what the net does with its senses ----------------------------------------------------------------------

def d_tanh(c, D, A):
    x0, y0, w, h = X0 + 10, 20, 300, 150
    sx = lambda u: x0 + w * (u + 6) / 12
    sy = lambda v: y0 + h / 2 - (h / 2 - 6) * v
    c.r(sx(-6), y0, sx(-2.65) - sx(-6), h, "s2", None, rx=0, op=0.12)
    c.r(sx(2.65), y0, sx(6) - sx(2.65), h, "s1", None, rx=0, op=0.12)
    c.l(sx(-6), sy(0), sx(6), sy(0), "line")
    c.path("M" + " L".join("%.1f,%.1f" % (sx(u / 10), sy(math.tanh(u / 10))) for u in range(-60, 61)), "ink", 2)
    c.t(sx(0), y0 + h + 14, "the dimmer: |sum| < 2.65", 10.5, "ink", "m")
    c.t(sx(-4.3), y0 + 14, "switch: -1", 10.5, "s2", "m")
    c.t(sx(4.3), y0 + 14, "switch: +1", 10.5, "s1", "m")
    x1, w1 = 580, 290
    lx = lambda v: x1 + w1 * math.log10(v) / 2.3
    c.l(lx(1), 110, lx(200), 110, "dim", 1.2)
    for v in (1, 2.65, 10, 26, 66, 100):
        c.l(lx(v), 104, lx(v), 116, "dim")
    c.t(lx(2.65), 132, "2.65", 10, "ink", "m")
    c.t(lx(10), 132, "10", 10, "dim", "m")
    c.t(lx(100), 132, "100", 10, "dim", "m")
    c.dot(lx(26), 110, 6, "same", "dim")
    c.t(lx(26), 92, "M0020: 26", 10.5, "ink", "m")
    c.dot(lx(66), 110, 6, "s1")
    c.t(lx(66), 76, "M0083: 66", 10.5, "ink", "m", 600)
    c.t(x1, 40, "the median |sum| before the tanh", 11, "ink")
    c.t(x1, 160, "log scale: M0083 sits 25 times past the switch point", 10.5)


def d_method(c, D, A):
    items = [("trial 0028", ["P4, 8 runs a", "generation"]), ("12 nets", ["their .bin files"]), ("the trace", ["every input", "every step"]),
             ("every 5th step", ["through each net's", "own weights"]), ("the shares", ["units at +-1,", "the gate, the sums"])]
    flow(c, 50, 70, items, [None, None, None, "on", "ok"], gap=22)
    c.t(X0, 34, "recomputed, not recorded: the trace holds what each net read and did", 10.5)
    c.t(X0, 160, "the check: each net's memory output equals the next step's memory input (7e-6)", 10.5)


def raster(c, rows, x0, y0, cw, ch, units=48):
    for t, row in enumerate(rows):
        for j in range(units):
            v = row[j]
            cc = "s1" if v > 0.99 else "s2" if v < -0.99 else "same"
            c.r(x0 + t * cw, y0 + j * ch, cw - 0.4, ch - 0.4, cc, None, rx=0)


def d_onestep(c, D, A):
    R = D["trace"]["raster"]
    for i, (k, lab) in enumerate((("M0020", "M0020, 6 November"), ("M0083", "M0083, 30 November"))):
        row = R[k][60]
        y = 30 + i * 70
        c.t(X0, y - 6, lab + ": its 48 first-layer units at step 60 of run 0", 11, "ink")
        for j, v in enumerate(row):
            cc = "s1" if v > 0.99 else "s2" if v < -0.99 else "same"
            c.r(X0 + j * 13.5, y, 12, 28, cc, None, rx=2, title="unit %d: %.2f" % (j, v))
        dim = sum(1 for v in row if abs(v) <= 0.99)
        c.t(X0 + 48 * 13.5 + 6, y + 18, "%d between" % dim, 10.5)
    c.t(X0, 182, "blue: +1, orange: -1, grey: between (a dimmer); measured, trial 0028", 10.5)


def d_flips(c, D, A):
    rows = D["trace"]["raster"]["M0083"]
    raster(c, rows, X0, 14, 5.4, 3.3)
    flips = 0
    for t in range(1, len(rows)):
        for j in range(48):
            if (rows[t][j] > 0) != (rows[t - 1][j] > 0):
                c.r(X0 + t * 5.4, 14 + j * 3.3, 5, 3, "ink", None, rx=0)
                flips += 1
    c.t(X0, 184, "M0083, run 0, steps 0-%d across, its 48 units down; black: a unit that changed sign that step (%d in all)" % (len(rows) - 1, flips), 10.5)


def d_gates(c, D, A):
    G = D["trace"]["gens"]
    w = (X1 - X0) / len(G)
    for i, g in enumerate(G):
        h = 130 * g["gate"]
        x = X0 + i * w
        c.r(x + 4, 150 - h, w - 8, h, "s1" if g["id"] in ("M0081", "M0083") else "same", None, rx=3, title="%s: gate open %.0f%%" % (g["id"], 100 * g["gate"]))
        c.t(x + w / 2, 145 - h, "%.0f%%" % (100 * g["gate"]), 10, "ink", "m")
        c.t(x + w / 2, 166, g["id"], 9.5, "dim", "m")
    c.t(X0, 186, "the share of P4's steps with the gate open, each generation of trial 0028", 10.5)


def d_memcheck(c, D, A):
    c.box(X0, 40, 200, 70, "step t", ["the net computes", "out[4], out[5]"], "on")
    c.box(620, 40, 268, 70, "step t + 1", ["the trace recorded", "in[62], in[63]"], "on")
    c.a(X0 + 202, 75, 618, 75, "the same numbers?")
    c.t((X0 + 620) / 2 + 100, 140, "equal to 7e-6 over 2,147 steps: the net that played is the net recomputed", 11, "ink", "m")


def d_twobits(c, D, A):
    M = D["trace"]["memory"]
    P = M["patterns"]
    for i, k in enumerate(("--", "-+", "+-", "++")):
        x, y = X0 + 40 + (i % 2) * 120, 26 + (i // 2) * 76
        v = P[k] / M["steps"]
        c.r(x, y, 110, 68, "s1", "line", 1, op=0.1 + 0.9 * v, title="%s: %d steps" % (k, P[k]))
        c.t(x + 55, y + 30, "in62 %s, in63 %s" % (k[0], k[1]), 11, "ink", "m")
        c.t(x + 55, y + 50, "%.1f%%" % (100 * v), 13, "ink", "m", 700)
    c.box(520, 30, 368, 120, "two numbers, four states", ["at +-1 in %.1f%% of %s steps (M0083, P4)" % (100 * M["saturated"], format(M["steps"], ",")),
                                                         "all four occur, but one holds %.0f%%:" % (100 * P["-+"] / M["steps"]),
                                                         "the memory is two bits, mostly one", "state; a run of the other is an event"], None, 11)


def d_norms(c, D, A):
    G = [("rays", 0, 24), ("body", 24, 32), ("rules", 32, 35), ("world", 35, 55), ("route", 55, 59), ("arcs", 59, 62), ("memory", 62, 64)]
    v = D["M0083"]
    rows = [(g, sum(v[a:b]) / (b - a), "s1", "") for g, a, b in G]
    hbars(c, X0, 14, rows, 140, 420, 23, 100, "{:.0f}")
    c.t(X0, 186, "M0083: the mean norm of the 48 first-layer weights that read each input, by group", 10.5)


def d_walk(c, D, A):
    rnd = random.Random(5)
    x0, y0, w, h = X0 + 40, 20, 420, 150
    K = 80000
    sx = lambda k: x0 + w * k / K
    sy = lambda v: y0 + h / 2 - h / 2 * v / 12
    c.l(x0, sy(0), x0 + w, sy(0), "line")
    env = " L".join("%.1f,%.1f" % (sx(k), sy(0.03 * math.sqrt(k))) for k in range(0, K + 1, 2000))
    env2 = " L".join("%.1f,%.1f" % (sx(k), sy(-0.03 * math.sqrt(k))) for k in range(0, K + 1, 2000))
    c.path("M" + env, "s4", 1.6, dash="4 3")
    c.path("M" + env2, "s4", 1.6, dash="4 3")
    for j in range(5):
        v, pts = 0.0, []
        for k in range(K + 1):
            if k:
                v += 0.03 * rnd.gauss(0, 1)
            if k % 2000 == 0:
                pts.append((sx(k), sy(v)))
        c.path("M" + " L".join("%.1f,%.1f" % p for p in pts), "s1", 1.1)
    c.t(x0 + w + 6, sy(0.03 * math.sqrt(K)) + 4, "+sigma sqrt k", 10.5, "s4")
    c.t(x0 + w + 6, sy(-0.03 * math.sqrt(K)) + 4, "-sigma sqrt k", 10.5, "s4")
    c.t(x0, y0 + h + 16, "five weights, mutation alone, 80,000 generations (simulated: sigma 0.03, nothing pulls back)", 10.5)


def d_numberline(c, D, A):
    sx = lambda v: X0 + 40 + 560 * v / 10
    c.l(sx(0), 90, sx(10), 90, "dim", 1.4)
    for v in range(11):
        c.l(sx(v), 86, sx(v), 94, "dim")
        c.t(sx(v), 110, str(v), 10, "dim", "m")
    c.r(sx(8.1), 78, sx(8.8) - sx(8.1), 24, "s1", None, rx=3, op=0.6)
    c.t((sx(8.1) + sx(8.8)) / 2, 70, "measured: 8.1-8.8 a weight", 11, "ink", "m", 600)
    for v, lab, y in ((7.7, "0.03 x sqrt 66,000 = 7.7", 140), (8.5, "0.03 x sqrt 80,000 = 8.5", 160)):
        c.l(sx(v), 96, sx(v), y - 12, "s4", 1.4)
        c.dot(sx(v), 90, 4, "s4")
        c.t(sx(v), y, lab, 10.5, "s4", "m")
    c.t(X0, 30, "the route, arc and memory columns: zero on 7 November, by 30 November", 11, "ink")


def d_moved(c, D, A):
    mv = D["milestones"][-1]["moved"]
    rows = [(g, mv[g], "s1", "") for g in ("rays", "body", "rules", "world", "route", "arcs", "memory") if g in mv]
    hbars(c, X0, 14, rows, 4.5, 420, 23, 100, "{:.2f}")
    c.t(X0, 186, "M0083 against M0082: how far each group's weights moved, per weight; every group alike (3.56-3.84)", 10.5)


def d_ablate(c, D, A):
    c.box(X0, 20, 190, 56, "the anchor", ["every sense as it is"], "on")
    c.box(X0, 110, 190, 56, "the anchor, one sense", ["zeroed, held, or stale"], "warn")
    c.box(470, 60, 150, 56, "the same dice", ["run k for run k"])
    c.a(X0 + 192, 48, 468, 80)
    c.a(X0 + 192, 138, 468, 98)
    c.a(622, 88, 690, 88, "the difference")
    c.box(692, 60, 196, 56, "its worth", ["+- se, per group, per input"], "ok")
    c.t(X1, 186, "not the weights' sizes: they grew alike", 10.5, "dim", "e")


def d_softmax(c, D, A):
    sc = [0.9, 0.6, 0.5, 0.2, 0.1]
    for g, (k, lab) in enumerate(((1, "x1: spread"), (5, "x5"), (25, "x25: one wins"))):
        ex = [math.exp(k * v) for v in sc]
        s = sum(ex)
        x0 = X0 + g * 230
        for i, v in enumerate(ex):
            h = 120 * v / s
            c.r(x0 + i * 34, 150 - h, 26, h, "s1", None, rx=2)
        c.t(x0 + 80, 170, lab, 11, "ink", "m", 600)
    c.t(X0, 20, "the same five scores, scaled up as weights drift: the softmax hardens into a choice of one", 10.5)
    c.t(X0, 186, "the cure: unit-length queries and keys, and a temperature gene in a range", 10.5, "s1")


# ---- IX: growing the matrix ---------------------------------------------------------------------------------------

def matrix(c, x, y, rows, cols, cw, ch, blocks, label=None):
    """A matrix as a grid of cells; `blocks`: (first column, last column, colour) drawn over it."""
    c.r(x, y, cols * cw, rows * ch, "tile", "line", 1, rx=1)
    for a, b, cc, op in blocks:
        c.r(x + a * cw, y, (b - a) * cw, rows * ch, cc, None, rx=0, op=op)
    if label:
        c.t(x + cols * cw / 2, y + rows * ch + 14, label, 10.5, "ink", "m")


def d_grow_plain(c, D, A):
    matrix(c, X0, 30, 12, 16, 9, 9, [(0, 16, "s1", 0.55)], "today: rows = units, columns = senses")
    c.a(X0 + 160, 84, X0 + 230, 84, "a new sense", on=True)
    matrix(c, X0 + 240, 30, 12, 17, 9, 9, [(0, 16, "s1", 0.55), (16, 17, "s3", 0.9)], "a new column, all zero")
    c.t(X0 + 240 + 16.5 * 9, 26, "0", 10, "s3", "m", 700)
    c.a(X0 + 400, 84, X0 + 470, 84, "selection", on=True)
    matrix(c, X0 + 480, 30, 12, 17, 9, 9, [(0, 16, "s1", 0.55), (16, 17, "s1", 0.35)], "grown, if the sense helps")
    c.t(X0, 182, "a column of zeros multiplies the new sense by zero: the net answers exactly as before", 10.5)


def d_column(c, D, A):
    c.t(X0, 22, "h = tanh(W1 x + b1)", 13, "ink", mono=True)
    matrix(c, X0, 40, 10, 12, 12, 12, [(0, 11, "s1", 0.5), (11, 12, "s3", 0.9)])
    c.t(X0 + 6 * 12, 172, "W1: 48 rows x n columns", 10.5, "ink", "m")
    for k in range(12):
        c.r(X0 + 170, 40 + k * 10, 16, 9, "s3" if k == 11 else "same", None, rx=1)
    c.t(X0 + 178, 172, "x", 11, "ink", "m", mono=True)
    c.t(X0 + 162, 104, "x", 13, "ink", "m")
    c.box(430, 40, 458, 110, "column j at zero", ["sum_i W1[r,i] x_i is the same for every row r,",
                                                  "whatever x_j holds: 0 x x_j = 0, exactly",
                                                  "crucible's widen does this when an older champion",
                                                  "is read into a wider build (read_champion, :3014)"], "ok", 11)


def d_units(c, D, A):
    c.t(X0, 18, "a new hidden unit", 12, "ink", w=600)
    matrix(c, X0, 30, 9, 10, 10, 10, [(0, 10, "s1", 0.5)])
    c.r(X0, 30 + 9 * 10, 100, 10, "s3", None, rx=0, op=0.9)
    c.t(X0 + 50, 140, "a zero row of W1", 10.5, "ink", "m")
    matrix(c, X0 + 150, 30, 10, 9, 10, 10, [(0, 9, "s1", 0.5)])
    c.r(X0 + 150 + 90, 30, 10, 100, "s3", None, rx=0, op=0.9)
    c.t(X0 + 200, 140, "a zero column of W2", 10.5, "ink", "m")
    c.t(X0 + 140, 168, "its output is tanh(0) = 0, and nothing reads it", 10.5, "ink", "m")
    c.t(560, 18, "a new output", 12, "ink", w=600)
    c.box(560, 30, 320, 60, "the hybrid's gate", ["a new row of W3, its bias -0.5: shut,", "so the rules play as before"], "ok")
    c.box(560, 104, 320, 60, "the memories", ["two new outputs, read back as inputs", "whose columns start at zero"], "ok")


def d_five(c, D, A):
    W = A["widen"][:5]
    mx = 6102
    for i, r in enumerate(W):
        x = X0 + i * 134
        h = 120 * r["weights"] / mx
        c.r(x + 20, 150 - h, 70, h, "s1", None, rx=3, op=0.4 + 0.12 * i, title="%s: %s weights" % (r["home"], format(r["weights"], ",")))
        c.r(x + 20, 150 - h, 70, h * 0 + 2, "ink", None, rx=0)
        c.t(x + 55, 145 - h, "{:,}".format(r["weights"]), 10.5, "ink", "m")
        c.t(x + 55, 166, r["home"], 11, "ink", "m", 600)
        c.t(x + 55, 182, "%d-%d-%d-%d" % (r["inputs"], r["hidden"], r["hidden"], r["outputs"]), 10, "dim", "m", mono=True)
        if i:
            c.a(x - 40, 60, x + 16, 60, "+ zeros")
    c.t(X0, 22, "each shape holds the last: new columns, units and outputs at zero (widen)", 10.5)


def d_oldest(c, D, A):
    c.box(X0, 50, 170, 70, "M0001", ["30 October", "35-32-32-4, 2,340"], None)
    c.a(X0 + 172, 85, 470, 85, "widened: +36 columns, +16 units, +2 outputs, all zero")
    c.box(472, 50, 200, 70, "in the NEAR build", ["71-48-48-6, 6,102", "the ladder's oldest rung"], "on")
    c.t(X0, 160, "it plays as it did on 30 October: the zeros keep its answers", 10.5)


def d_attn_cols(c, D, A):
    matrix(c, X0, 30, 12, 24, 7, 9, [(0, 24, "s1", 0.5)], "M0083's W1: 48 x 71, kept whole")
    c.a(X0 + 176, 84, X0 + 214, 84, None, on=True)
    matrix(c, X0 + 222, 30, 12, 35, 7, 9, [(0, 24, "s1", 0.5), (24, 35, "s4", 0.85)], "ATTEND-plus: + 32 columns at zero")
    c.t(X0 + 222 + 29.5 * 7, 24, "the heads' z", 10, "s4", "m", 600)
    c.box(700, 30, 188, 120, "fed by", ["the kinds' projections", "the heads' queries", "temperatures", "decisions into memory", "660 genes"], "on", 11)
    c.a(698, 80, X0 + 222 + 33 * 7, 60)
    ex = A.get("expansion", [])
    c.t(X0, 184, "generation 0 = M0083: %s steps of trial 0028, %d outputs differ in any bit" % (format(sum(x["steps"] for x in ex), ","), sum(x["unequal_bits"] for x in ex)), 11, "s3", w=600)


def d_keep_cost(c, D, A):
    rows = [(r["pairing"], r["bytes"], "s1" if r["fits"] else "s2", "") for r in A["shared"]]
    hbars(c, X0, 14, rows, 64000, 280, 30, 260, "{:,}")
    xl = X0 + 260 + 280 * 49152 / 64000
    c.l(xl, 8, xl, 14 + 30 * len(rows), "ink", 1.6, "4 3")
    c.t(xl, 160, "48 KB, a Pascal block (all three islands)", 10.5, "ink", "m")
    c.t(X0, 184, "bytes of shared memory a block needs; the last keeps the opponent in global memory, read through __ldg", 10.5)


def d_prune(c, D, A):
    matrix(c, X0, 30, 12, 35, 8, 8, [(0, 24, "s1", 0.5), (24, 35, "s4", 0.85)], "ATTEND-plus, grown")
    c.a(X0 + 290, 78, X0 + 340, 78, "E1 on it", on=True)
    matrix(c, X0 + 350, 30, 12, 35, 8, 8, [(0, 4, "s1", 0.5), (4, 20, "same", 0.25), (20, 24, "s1", 0.5), (24, 35, "s4", 0.85)], "unused slot columns set to 0")
    c.a(X0 + 640, 78, X0 + 655, 78, None, on=True)
    c.t(X1, 140, "lean ATTEND:", 11, "ink", "e", 600)
    c.t(X1, 156, "5,418 genes, both nets", 10.5, "dim", "e")
    c.t(X1, 170, "in shared memory again", 10.5, "dim", "e")


# ---- X: attention, in a tank's terms -----------------------------------------------------------------------------

def d_spotlight(c, D, A):
    sits = ["fleeing", "mending", "sieging"]
    c.h(X0, 18, "today: a fixed importance", 12)
    for i, s in enumerate(sits):
        x = X0 + i * 100
        c.r(x + 30, 60, 30, 70, "s2", None, rx=3, op=0.6)
        c.t(x + 45, 150, s, 10.5, "ink", "m")
    c.t(X0, 176, "a pillbox ray weighs the same in all three", 10.5)
    x0 = 560
    c.h(x0, 18, "attention: chosen each step", 12)
    for i, (s, v) in enumerate(zip(sits, (0.2, 0.5, 1.0))):
        x = x0 + i * 100
        c.r(x + 30, 130 - 70 * v, 30, 70 * v, "s1", None, rx=3)
        c.t(x + 45, 150, s, 10.5, "ink", "m")
    c.t(x0, 176, "the same ray, weighed by what the tank needs (a sketch)", 10.5)


def d_words(c, D, A):
    ws = ["the", "tank", "turns", "left"]
    for i, w_ in enumerate(ws):
        x = X0 + 20 + i * 90
        c.box(x, 20, 70, 28, None)
        c.t(x + 35, 39, w_, 12, "ink", "m")
    for i in (0, 1, 3):
        c.a(X0 + 20 + 2 * 90 + 35, 20, X0 + 20 + i * 90 + 35, 20, None, bend=0.35 if i < 2 else -0.4)
    c.t(X0 + 200, 76, "words: each token asks about the ones before it", 10.5, "dim", "m")
    cx, cy = 680, 112
    tank(c, cx, cy)
    for name, deg, cc in (("ray 3", 90, "same"), ("enemy", 40, "s2"), ("pillbox", 200, "ink"), ("waypoint", -40, "s3")):
        a = math.radians(deg - 90)
        x, y = cx + 70 * math.cos(a), cy + 56 * math.sin(a)
        c.dot(x, y, 6, cc, "dim" if cc == "same" else None)
        c.t(x, y + 18 if y > cy else y - 10, name, 10.5, "ink", "m")
        c.a(cx, cy, x - 6 * math.cos(a), y - 6 * math.sin(a), None, on=True)
    c.t(cx, 186, "senses: one tank asks about everything round it", 10.5, "dim", "m")


def d_datacontrol(c, D, A):
    c.box(X0, 20, 170, 56, "genes", ["P, A, t: fixed for a run"], None)
    c.box(X0, 110, 170, 56, "the scene", ["x_j, bearing, s: each step"], "on")
    c.box(430, 20, 150, 56, "q_h, c_j", ["queries, latents"])
    c.box(430, 110, 150, 56, "a_hj", ["softmax of t_h cos"], "on")
    c.box(690, 64, 198, 56, "z_h", ["what head h reads"], "ok")
    c.a(X0 + 172, 48, 428, 48, "define")
    c.a(X0 + 172, 138, 428, 60, "fills")
    c.a(505, 78, 505, 108, "score")
    c.a(582, 138, 688, 100, "weights")
    c.t(X0, 186, "the weights a_hj are made from the data each step; the genes only say what a query and a key mean", 10.5)


def d_bottleneck(c, D, A):
    c.h(X0, 18, "DeepSeek: the cache's reads", 12)
    for i, (lab, v) in enumerate((("multi-head", 4.0), ("MLA", 0.07))):
        y = 34 + i * 40
        c.t(X0, y + 14, lab, 11, "ink")
        c.r(X0 + 80, y, 220 * v / 4.0 + 2, 20, "s2" if i == 0 else "s1", None, rx=3)
        c.t(X0 + 86 + 220 * v / 4.0, y + 14, "4 MB a token" if i == 0 else "70 KB", 10.5)
    c.t(X0, 130, "every new token reads every cached one", 10.5)
    x0 = 560
    c.h(x0, 18, "crucible: one block's 48 KB", 12)
    c.r(x0, 30, 320, 40, "tile", "ink", 1.6)
    c.r(x0 + 4, 34, 154, 32, "s1", None, rx=2, op=0.7)
    c.r(x0 + 162, 34, 154, 32, "same", None, rx=2)
    c.t(x0 + 81, 55, "the learner", 11, "base", "m", 600)
    c.t(x0 + 239, 55, "its opponent", 11, "ink", "m")
    for k in range(16):
        c.l(x0 + 10 + k * 19.5, 74, x0 + 10 + k * 19.5, 110, "line", 0.8)
    c.t(x0 + 160, 128, "256 threads read the same weights each step", 10.5, "dim", "m")
    c.t(x0 + 160, 160, "the latent serves this budget", 11, "s1", "m", 600)


def d_absorb(c, D, A):
    c.h(X0, 20, "DeepSeek: trained as factors, multiplied once", 12)
    c.box(X0, 32, 90, 40, "Q_h", [])
    c.box(X0 + 110, 32, 90, 40, "U_h", [])
    c.a(X0 + 202, 52, 470, 52, "after training: A_h = U_h^T Q_h")
    c.box(472, 32, 90, 40, "A_h", [], "on")
    c.h(X0, 108, "crucible: no gradient, so no factors at all", 12)
    c.box(X0, 120, 90, 40, "A_h", [], "on")
    c.t(X0 + 104, 145, "evolved directly, gene by gene, from the start", 11, "ink")
    c.t(600, 70, "(Q s).(U c) = (U^T Q s).c", 13, "ink", mono=True)
    c.t(600, 92, "attend.py: equal to 1.1e-14", 10.5, "s3")


# ---- XI: the designs compared ------------------------------------------------------------------------------------

def d_tiles(c, D, A):
    ds = {d["key"]: d for d in D["costs"]["designs"]}
    rows = [("today: MLP", 6102), ("multi-head", ds["mha"]["weights"]), ("multi-query", ds["mqa"]["weights"]), ("ATTEND", A["costs"][1]["genes"])]
    for i, (lab, n) in enumerate(rows):
        y = 12 + i * 40
        c.t(X0 + 110, y + 20, lab, 11.5, "ink", "e")
        c.r(X0 + 120, y, 430, 30, "none", "ink", 1.4, rx=3)
        w = 430 * n / 12288
        fits = 2 * n <= 12288
        c.r(X0 + 122, y + 2, min(w, 426) - 2, 26, "s1" if fits else "s2", None, rx=2, op=0.8)
        c.r(X0 + 122 + w, y + 2, min(w, 426 - w) - 2 if 2 * w < 430 else 426 - w, 26, "same" if fits else "s2", None, rx=2, op=0.6)
        c.t(X0 + 560, y + 20, ("fits" if fits else "over") + ": 2 x " + format(n, ","), 11, "ink" if fits else "s2")
    c.t(X0 + 120, 182, "the box: 48 KB = 12,288 floats; two nets of the same design must share it", 10.5)


def d_prior(c, D, A):
    c.h(X0, 18, "Tang, Nguyen, Ha: patches", 12)
    for i in range(6):
        for j in range(6):
            hot = (i, j) in ((1, 2), (2, 2), (4, 1), (3, 4))
            c.r(X0 + i * 22, 30 + j * 22, 20, 20, "s1" if hot else "tile", "line", 0.8, rx=1)
    c.a(X0 + 140, 96, X0 + 200, 96, "top few")
    c.box(X0 + 202, 72, 110, 48, "a small net", ["CMA-ES"])
    x0 = 580
    c.h(x0, 18, "Tang, Ha: a neuron a sensor", 12)
    for k in range(6):
        c.dot(x0 + 10, 36 + k * 22, 5, "dim")
        c.r(x0 + 34, 30 + k * 22, 40, 14, "s1", None, rx=3, op=0.6)
        c.a(x0 + 76, 37 + k * 22, x0 + 140, 96)
    c.box(x0 + 142, 70, 140, 50, "attention", ["order does not matter"], "on")
    c.t(x0, 180, "shuffle the sensors mid-run: no harm", 10.5)


def d_pipeline(c, D, A):
    items = [("x_j", ["f features", "a token"]), ("P_k x + e_k", ["8, one matrix", "a kind"]), ("turn", ["by its bearing"]),
             ("score", ["t_h cos(q_h, c)"]), ("softmax", ["over 31 tokens"]), ("z_h", ["8 a head, x4"]), ("tail", ["43 -> 48", "-> 48 -> 6"])]
    flow(c, 60, 64, items, [None, "on", None, None, "on", None, "ok"], gap=12, size=10.5)
    c.box(X0 + 200, 150, 220, 34, None, ["q_h = A_h s + a_h, from the tank's own 11"], None, 10.5)
    c.a(X0 + 310, 148, X0 + 310 + 0, 128)
    c.t(X0, 40, "ATTEND, one step", 11, "ink")


def d_changes(c, D, A):
    rows = [("the ray reader", 1152, 24, "per slot", "shared"), ("a new 4-number sense", 192, 40, "4 x 48", "8 x 4 + 8")]
    for i, (lab, a, b, la, lb) in enumerate(rows):
        y = 26 + i * 76
        c.h(X0, y, lab, 12)
        c.r(X0, y + 10, 400 * a / 1152, 18, "s2", None, rx=3)
        c.t(X0 + 6 + 400 * a / 1152, y + 23, "today: %s (%s)" % (format(a, ","), la), 10.5)
        c.r(X0, y + 34, 400 * b / 1152 + 2, 18, "s1", None, rx=3)
        c.t(X0 + 10 + 400 * b / 1152, y + 47, "ATTEND: %d (%s)" % (b, lb), 10.5)


# ---- XII: the future architecture, outside in ---------------------------------------------------------------------

def d_zoom(c, D, A):
    rows = [("the fleet", "plans, trains, elects"), ("one brain", "one spec, one file, one election"), ("crucible's homes", "NEAR's MLP; ATTEND-plus"),
            ("inside the brain", "now, the past, the drone's eyes"), ("the heads", "4 questions, 31+ tokens")]
    for k, (a, b) in enumerate(rows):
        x, y, w, h = X0 + 22 * k, 8 + 30 * k, X1 - X0 - 44 * k, c.H - 16 - 34 * k
        c.r(x, y, w, h, "tile" if k == 0 else "none", "s1" if k >= 3 else "line", 1.6 if k >= 3 else 1.1)
        c.h(x + 8, y + 17, a, 12)
        c.t(x + 140, y + 17, b, 11)
    tank(c, X0 + 330, c.H - 34, 0.9)


def d_fleet(c, D, A):
    c.box(X0, 66, 160, 70, "orrery, the Mac", ["plans, queues, elects,", "films"], "on")
    for i, n in enumerate(("calber (1080 Ti)", "whitewolf (1080)", "boburner (1070 Ti)")):
        y = 8 + i * 58
        c.box(470, y, 200, 48, n, ["a crucible home"])
        c.a(X0 + 162, 100, 468, y + 24, "segments" if i == 0 else None)
        c.a(468, y + 34, X0 + 162, 112, "champions" if i == 2 else None, dash="3 3")
    c.box(720, 20, 168, 56, "CPU lanes", ["treadcore's census,", "its trainer"])
    c.box(720, 104, 168, 56, "the game", ["ships the elected", "brain"], "ok")
    c.a(672, 32, 718, 44)
    c.path("M%d,138 V176 H804 V162" % (X0 + 80), "s1", 1.8, marker=True)
    c.t(560, 172, "the milestone", 10.5, "s1", "m", halo=True)


def d_onebrain(c, D, A):
    c.box(X0, 20, 170, 46, "one spec", ["senses, actions as data"], "on")
    c.box(X0, 80, 170, 46, "one file", ["TCNET2; ATTEND spec 2"], "on")
    c.box(X0, 140, 170, 46, "one election", ["both yardsticks (U5)"], "on")
    c.box(520, 20, 170, 56, "CUDA", ["crucible, the islands"])
    c.box(520, 120, 170, 56, "Rust", ["treadcore-brain, the game"])
    c.a(X0 + 172, 43, 518, 48)
    c.a(X0 + 172, 103, 518, 148)
    c.a(605, 78, 605, 118, "fixtures: 1e-5")
    c.a(692, 48, 760, 96)
    c.a(692, 148, 760, 104)
    c.box(762, 76, 126, 48, "one line", ["(U6)"], "ok")


def d_shape(c, D, A):
    for i, (lab, mid, tone) in enumerate((("NEAR", "48, 48 (MLP)", None), ("ATTEND", "tokens, 4 heads, 48, 48", "on"))):
        y = 20 + i * 80
        c.box(X0, y, 140, 56, "71 senses", ["the same"])
        c.a(X0 + 142, y + 28, X0 + 200, y + 28)
        c.box(X0 + 202, y, 260, 56, lab, [mid], tone)
        c.a(X0 + 464, y + 28, X0 + 520, y + 28)
        c.box(X0 + 522, y, 150, 56, "6 outputs", ["the same"])
    c.t(X0, 184, "a shape in the one-net plan: the same senses, the same outputs, a different middle", 10.5)


def d_turnover(c, D, A):
    cols = [("during the trial", ["NEAR", "NEAR", "ATTEND-plus"]), ("if ATTEND wins", ["ATTEND-plus", "NEAR", "ATTEND-plus"]),
            ("then", ["ATTEND", "ATTEND", "ATTEND"])]
    for j, (head, homes) in enumerate(cols):
        x = X0 + j * 230
        c.h(x, 18, head, 12)
        for i, h_ in enumerate(homes):
            c.box(x, 28 + i * 48, 190, 40, None, (), "on" if "ATTEND" in h_ else None)
            c.t(x + 10, 52 + i * 48, ("calber", "whitewolf", "boburner")[i] + ": " + h_, 11, "ink")
        if j:
            c.a(x - 36, 100, x - 6, 100, "pruned" if j == 2 else "gate")


def d_inside(c, D, A):
    c.box(X0, 10, 190, 50, "now: 23 tokens", ["turned by bearing"], "on")
    c.box(X0, 70, 190, 50, "the past: 8 moments", ["turned by age"], "on")
    c.box(X0, 130, 190, 50, "the drone's eyes", ["a token a sighting"], None, dash="4 3")
    for i in range(4):
        y = 22 + i * 40
        c.box(500, y, 110, 30, None)
        c.t(510, y + 20, "head %d" % (i + 1), 11.5, "ink")
    for y in (35, 95, 155):
        c.a(X0 + 192, y, 498, 98)
    c.a(612, 98, 680, 98, "32 numbers")
    c.box(682, 60, 206, 76, "today's tail", ["+ the tank's own 11 (or all 71)", "-> 6 outputs, with recon 7"], "ok")


def d_tailjoin(c, D, A):
    segs = [("s: own 11", 11, "s4"), ("z1", 8, "s1"), ("z2", 8, "s1"), ("z3", 8, "s1"), ("z4", 8, "s1")]
    x = X0
    for lab, n, cc in segs:
        c.r(x, 40, n * 12 - 2, 30, cc, None, rx=2, op=0.8)
        c.t(x + n * 6, 60, lab, 10.5, "base" if cc == "s1" else "ink", "m", 600)
        x += n * 12
    c.t(X0, 30, "ATTEND: 43 in", 11, "ink")
    x = X0
    c.t(X0, 104, "ATTEND-plus: 103 in", 11, "ink")
    for lab, n, cc in (("all 71 inputs", 71, "same"), ("z1-z4", 32, "s1")):
        c.r(x, 114, n * 5.6 - 2, 30, cc, None, rx=2, op=0.8)
        c.t(x + n * 2.8, 134, lab, 10.5, "ink", "m", 600)
        x += n * 5.6
    c.a(X0 + 560, 92, 790, 92, "48, 48")
    c.box(792, 64, 96, 56, "outputs", ["6 (+1)"], "ok")


def d_kv(c, D, A):
    sx = lambda t: X0 + 20 + t * 15
    c.l(sx(0), 60, sx(40), 60, "dim", 1.4)
    for t in range(41):
        c.l(sx(t), 56, sx(t), 64, "line")
    for k in range(8):
        t = 40 - 5 * k
        c.r(sx(t) - 9, 74, 18, 40, "s1", None, rx=3, op=1.0 - 0.1 * k)
        c.t(sx(t), 128, "m%d" % k, 10, "ink", "m")
        c.path("M%.1f,74 Q%.1f,%d %.1f,60" % (sx(t), sx(t) + (40 - t) * 7.5 / 2, 20, sx(40)), "s4", 1, dash="2 2") if k else None
    c.dot(sx(40), 60, 6, "s2")
    c.t(sx(40), 46, "now", 10.5, "s2", "m", 600)
    c.t(sx(0), 46, "4 s ago", 10.5, "dim", "m")
    c.box(X0 + 640 - 0, 10, 0, 0) if False else None
    c.t(X0, 152, "every 0.5 s a moment's latent: the heads' mean read + P_act x the decision (8 numbers);", 10.5)
    c.t(X0, 168, "the 8 newest kept; each turned by its age; the heads read them beside the senses", 10.5)


def d_cachesize(c, D, A):
    rows = [(r["design"], r["per_block_kb"], "s2" if r["per_moment"] > 8 else "s1", "KB a block") for r in A["cache"]]
    hbars(c, X0, 20, rows, 540, 380, 30, 170, "{:.0f}")
    c.t(X0, 160, "8 remembered moments a tank, 256 tanks a block, 4 bytes a float", 10.5)
    c.t(X0, 176, "a moment: 64 floats as multi-head keys and values, 8 as one latent (8x; DeepSeek's 57x)", 10.5)


def d_rope(c, D, A):
    c.h(X0, 18, "DeepSeek: the query moves along the text", 12)
    for i in range(6):
        c.box(X0 + i * 50, 30, 42, 26, None)
        c.t(X0 + 21 + i * 50, 48, "t%d" % i, 10.5, "ink", "m")
    c.a(X0 + 5 * 50 + 21, 60, X0 + 2 * 50 + 21, 60, None, bend=0.3)
    c.t(X0, 104, "the rotation depends on the query's place, and falls", 10.5)
    c.t(X0, 118, "between U and q: absorption breaks; decoupled RoPE", 10.5)
    x0 = 560
    c.h(x0, 18, "a tank: the query is always here, now", 12)
    tank(c, x0 + 60, 100)
    c.ring(x0 + 60, 100, 50, "line", 1, "3 3")
    c.t(x0 + 60, 168, "bearing 0, age 0", 10.5, "ink", "m")
    c.box(x0 + 130, 50, 200, 76, "so", ["the turn acts on the cached", "latent; A_h stays one matrix", "(attend.py: exact to 1e-14)"], "ok", 10.5)


def d_recon_geo(c, D, A):
    cx, cy = X0 + 110, 150
    c.ring(cx, cy, 40, "s1", 1.3, "4 3")
    tank(c, cx, cy)
    c.t(cx, cy + 54, "the tank: 10 tiles", 10.5, "s1", "m")
    dx, dy = cx + 210, 70
    c.ring(dx, dy, 80, "s3", 1.3, "4 3")
    c.path("M%d,%d L%d,%d L%d,%d L%d,%d Z" % (dx, dy - 6, dx + 6, dy, dx, dy + 6, dx - 6, dy), "ink", 1, "s3")
    c.ring(dx, dy, 14, "s3", 1)
    c.t(dx + 18, dy + 98, "a recon drone: 20 tiles, 150 s, orbits a point", 10.5, "s3", "m")
    c.a(cx + 6, cy - 10, dx - 10, dy + 8, "launch: orbit over the goal", dash="4 3")
    for (px, py, cc) in ((dx + 40, dy - 30, "s2"), (dx + 50, dy + 30, "ink")):
        c.dot(px, py, 6, cc)
        c.a(px - 6, py + 2, cx + 10, cy - 8, None, on=True, bend=-0.1)
    c.box(640, 20, 248, 130, "recon tokens", ["for each thing the drone sees:", "its bearing from the tank,", "nearness, health, the age", "of the sighting; any number", "of them: no new slot"], "on", 11)


def d_recon_seq(c, D, A):
    lanes = [("the net", X0 + 40), ("the tank", X0 + 210), ("the game", X0 + 380), ("the drone", X0 + 550)]
    for n, x in lanes:
        c.box(x - 60, 6, 120, 24, None)
        c.t(x, 22, n, 11.5, "ink", "m", 600)
        c.l(x, 30, x, 188, "line", 1, "3 3")
    msgs = [(0, 1, 46, "output 7 > 0: send eyes up"), (1, 2, 70, "Launch{Recon, Orbit(goal)}"), (2, 3, 94, "flies: 5 tiles a second"),
            (3, 2, 118, "sees within 20 tiles"), (2, 1, 142, "sightings"), (1, 0, 166, "recon tokens, next step")]
    for a, b, y, lab in msgs:
        xa, xb = lanes[a][1], lanes[b][1]
        c.a(xa + (4 if xb > xa else -4), y, xb + (-4 if xb > xa else 4), y, None, on=(b == 0))
        c.t((xa + xb) / 2, y - 4, lab, 10, "dim", "m", halo=True)
    c.box(X0 + 640, 50, 32, 0) if False else None
    c.t(X1, 186, "conditions: a drone in the bay, none up", 10, "dim", "e")


def d_participation(c, D, A):
    comps = [("crucible.cu", "on the islands", ["tokens, heads, cache;", "two shapes; the drone"], X0, 10), ("treadcore-brain", "CPU lanes, the game", ["the Rust twin;", "the drone's command"], X0 + 230, 10),
             ("orrery", "on the Mac", ["the home, elections,", "films; attend.py"], X0 + 460, 10), ("Paul", "", ["ranges, the island,", "the gate"], X0 + 230, 120)]
    for n, where, lines, x, y in comps:
        c.box(x, y, 210, 82 if where else 70, n, ([where] if where else []) + lines, "on" if n == "orrery" else "ok" if n == "Paul" else None, 11)
    c.a(X0 + 458, 100, X0 + 212, 100, "fixtures: the answer key", dash="4 3", ly=112)
    c.a(X0 + 335, 118, X0 + 335, 94, None)


# ---- XIII, XIV ----------------------------------------------------------------------------------------------------

def gauge(c, x, y, v, cover=False, lie=False, turn=False):
    c.ring(x, y, 26, "ink", 1.4)
    a = math.pi * (1 - v)
    c.l(x, y, x + 22 * math.cos(a), y - 22 * math.sin(a), "s1", 2.2)
    if lie:
        a2 = a - 0.5
        c.l(x, y, x + 22 * math.cos(a2), y - 22 * math.sin(a2), "s2", 2, "2 2")
    if cover:
        c.r(x - 28, y - 8, 56, 16, "s2", None, rx=3, op=0.85)
    if turn:
        c.path("M%.1f,%.1f A32,32 0 0,1 %.1f,%.1f" % (x - 30, y - 12, x + 12, y - 30), "s2", 1.6, marker=True)


def d_cover(c, D, A):
    for i, (lab, test, kw) in enumerate((("cover it", "E1: what it is worth", {"cover": True}), ("make it lie", "E2: how wrong it may be", {"lie": True}),
                                         ("turn them", "E3: positions or directions?", {"turn": True}))):
        x = X0 + 60 + i * 220
        gauge(c, x, 70, 0.6, **kw)
        c.t(x, 120, lab, 11.5, "ink", "m", 600)
        c.t(x, 138, test, 10.5, "dim", "m")
    c.t(X0, 178, "each: the same games with and without the change; the score's difference +- se", 10.5)


def d_paired(c, D, A):
    for k in range(6):
        y = 12 + k * 22
        c.t(X0, y + 13, "dice %d" % (k + 1), 10.5, "dim")
        c.r(X0 + 60, y, 90, 16, "s1", None, rx=3, op=0.8)
        c.r(X0 + 160, y, 90, 16, "s2", None, rx=3, op=0.8)
        c.a(X0 + 254, y + 8, X0 + 300, y + 8)
        c.t(X0 + 306, y + 12, "d%d" % (k + 1), 10.5, "ink")
    c.t(X0 + 105, 156, "anchor", 10.5, "s1", "m")
    c.t(X0 + 205, 156, "variant", 10.5, "s2", "m")
    c.box(X0 + 360, 40, 150, 60, "mean of d", ["+- its se"], "ok")
    c.a(X0 + 330, 70, X0 + 358, 70)
    c.t(X0 + 560, 30, "on the bench:", 11, "ink")
    for i, (lab, cc) in enumerate((("segment", "same"), ("bench", "s3"), ("segment", "same"), ("bench", "s3"))):
        c.r(X0 + 560 + i * 28, 40, 26, 80, cc, None, rx=2, op=0.7)
    c.t(X0 + 560, 140, "never during a segment", 10.5)


def d_boards(c, D, A):
    d_worlds_abs(c, D, A)


def d_grid(c, D, A):
    c.h(X0, 18, "play<<<2048, 256>>>", 12)
    for m in range(5):
        y = 28 + m * 30
        c.r(X0, y, 330, 24, "tile", "line", 1)
        c.t(X0 + 6, y + 16, "block %s" % (m if m < 4 else "2,047"), 10, "ink")
        for t in range(14):
            c.r(X0 + 60 + t * 19, y + 4, 15, 16, "s1", None, rx=2, op=0.35)
    c.t(X0, 186, "a block a member; a thread a run, its Arena its own", 10.5)
    c.box(590, 28, 298, 70, "a block's shared memory", ["the member's net and its opponent's:", "read only; the score counters"], "on", 11)
    c.box(590, 108, 298, 64, "a thread's own", ["Arena w: walls, pillboxes, health,", "crates, ore; its tanks"], "ok", 11)
    c.a(X0 + 332, 60, 588, 60)
    c.a(X0 + 332, 120, 588, 140)


def d_filmpipe(c, D, A):
    items = [("the trace", ["the followed run's", "world, every step"]), ("the ghosts", ["each run's tank,", "its position only"]),
             ("montage.py", ["draws one world", "and every ghost"]), ("the film", ["one pillbox set:", "the followed run's"])]
    flow(c, 40, 66, items, [None, None, None, "warn"])
    c.t(X0, 150, "a ghost's shells change nothing on screen; a crate taken by the followed tank vanishes under all", 10.5)


def d_crn(c, D, A):
    for j, (head, same) in enumerate((("today", False), ("common random numbers", True))):
        x0 = X0 + j * 340
        c.h(x0, 18, head, 12)
        for i, m in enumerate(("member A", "member B")):
            y = 30 + i * 60
            c.t(x0, y + 22, m, 11, "ink")
            c.box(x0 + 70, y, 110, 44, "arena", ["k" if same else ("a%d" % (i + 1))], "ok" if same else None)
            c.box(x0 + 190, y, 110, 44, "opponent", ["k" if same else ("a bot" if i == 0 else "the hall")], "ok" if same else "warn")
        c.t(x0, 160, "the difference: skill" if same else "the difference: skill and luck", 10.5, "s3" if same else "s2", w=600)


# ---- XV: how ATTEND would be built --------------------------------------------------------------------------------

def d_newmid(c, D, A):
    c.box(X0, 60, 140, 60, "71 senses", ["the same"])
    c.box(X0 + 240, 14, 200, 52, "think()", ["the MLP, today"], None)
    c.box(X0 + 240, 108, 200, 52, "think_attend()", ["tokens, heads, memory"], "on")
    c.box(X0 + 540, 60, 132, 60, "6 outputs", ["the same tail"])
    c.a(X0 + 142, 80, X0 + 238, 40)
    c.a(X0 + 142, 100, X0 + 238, 134, None, on=True)
    c.a(X0 + 442, 40, X0 + 538, 80)
    c.a(X0 + 442, 134, X0 + 538, 100, None, on=True)


def d_impl(c, D, A):
    parts = [("Form", "lean, plus, + recon"), ("tokens()", "23 from the 71"), ("latent(), turn()", "P x + e; by bearing"), ("think()", "heads, softmax, tail"),
             ("Mind", "the ring of moments"), ("expand()", "an MLP, kept whole")]
    for i, (a, b) in enumerate(parts):
        x, y = X0 + (i % 3) * 160, 14 + (i // 3) * 64
        c.box(x, y, 150, 54, a, [b], "on" if a == "think()" else None)
    c.box(X0 + 500, 14, 172, 118, "tests", ["order, absorption, turn,", "masks, online softmax,", "memory, expansion", "(Table XII)"], "ok")
    c.a(X0 + 482, 70, X0 + 498, 70)
    c.t(X0, 160, "pure Python, no dependencies: the answer key CUDA, Rust and the films must match", 10.5)


def d_gather(c, D, A):
    kinds = {}
    for r in range(12):
        kinds[2 * r] = kinds[2 * r + 1] = kinds[35 + r] = "s1"
    for i in (24, 25, 26, 31, 32, 33, 34, 53, 54, 62, 63):
        kinds[i] = "s4"
    for i in (27, 28, 29, 30):
        kinds[i] = "s2"
    for i in range(47, 53):
        kinds[i] = "ink"
    for i in (55, 56, 57, 58, 69, 70):
        kinds[i] = "s3"
    for i in range(59, 62):
        kinds[i] = "dim"
    for i in range(64, 69):
        kinds[i] = "same"
    for i in range(71):
        c.r(X0 + i * 9.4, 30, 8.4, 24, kinds.get(i, "line"), None, rx=1, title="input %d" % i)
    for i in (0, 24, 35, 47, 55, 59, 62, 64, 70):
        c.t(X0 + i * 9.4 + 4, 70, str(i), 9.5, "dim", "m")
    leg = [("s1", "rays: 12 tokens of 3"), ("s2", "the enemy"), ("ink", "the pillbox"), ("s3", "the waypoint"), ("dim", "arcs"),
           ("same", "whiskers"), ("s4", "the tank itself: the query")]
    for i, (cc, lab) in enumerate(leg):
        x, y = X0 + (i % 4) * 168, 96 + (i // 4) * 26
        c.r(x, y, 14, 14, cc, None, rx=2)
        c.t(x + 20, y + 12, lab, 11, "ink")
    c.t(X0, 20, "the 71 inputs, by the token each feeds", 10.5)


def d_genes(c, D, A):
    L = A["layout"]
    def strip(y, name, lay, total):
        x = X0 + 110
        c.t(X0 + 100, y + 16, name, 11.5, "ink", "e", 600)
        groups = [("attention", sum(v[1] for k, v in lay.items() if not k.startswith(("W", "b"))), "s4"),
                  ("W1, b1", lay["W1"][1] + lay["b1"][1], "s1"), ("W2, b2", lay["W2"][1] + lay["b2"][1], "same"), ("W3, b3", lay["W3"][1] + lay["b3"][1], "s3")]
        for lab, n, cc in groups:
            w = 500 * n / 8298
            c.r(x, y, w - 1, 24, cc, None, rx=2, op=0.85, title="%s: %s" % (lab, format(n, ",")))
            if w > 50:
                c.t(x + w / 2, y + 16, "%s %s" % (lab, format(n, ",")), 10, "ink", "m")
            x += w
        c.t(x + 6, y + 16, "{:,}".format(total), 10.5, "ink")
    mlp = {"W1": (0, 3408), "b1": (0, 48), "W2": (0, 2304), "b2": (0, 48), "W3": (0, 288), "b3": (0, 6)}
    strip(20, "today", mlp, 6102)
    lean = L["ATTEND"]
    strip(70, "ATTEND", lean, sum(v[1] for v in lean.values()))
    plus = L["ATTEND-plus"]
    strip(120, "ATTEND-plus", plus, sum(v[1] for v in plus.values()))
    c.t(X0, 176, "one flat array each, so breed() and the files need nothing new; the tail's W2 and W3 are today's", 10.5)


def d_online(c, D, A):
    for j in range(4):
        x = X0 + 10 + j * 70
        c.box(x, 20, 56, 40, "c%d" % (j + 1), [])
        c.a(x + 28, 62, X0 + 200, 110)
    c.box(X0 + 130, 112, 170, 66, "per head: m, d, z", ["registers, never a", "stored token"], "on")
    c.box(500, 28, 388, 136, "for each token, as it comes", ["m' = max(m, s)", "d' = d e^(m - m') + e^(s - m')", "z' = z e^(m - m') + e^(s - m') c",
                                                            "", "at the end: z / d; equal to the two-pass", "softmax to 2.2e-16 (attend.py)"], None, 11, mono=True)


def d_twoshape(c, D, A):
    c.r(X0 + 180, 40, 300, 100, "none", "ink", 1.6)
    c.t(X0 + 330, 32, "one block's shared memory", 10.5, "ink", "m")
    c.r(X0 + 186, 50, 140, 80, "s1", None, rx=3, op=0.7)
    c.t(X0 + 256, 94, "the learner", 11, "base", "m", 600)
    c.r(X0 + 334, 50, 140, 80, "same", None, rx=3)
    c.t(X0 + 404, 86, "its opponent", 11, "ink", "m")
    c.t(X0 + 404, 102, "of either kind", 10, "dim", "m")
    c.box(X0, 20, 150, 46, "the hall of fame", ["ATTEND nets"])
    c.box(X0, 110, 150, 46, "the ladder", ["MLP milestones"])
    c.a(X0 + 152, 43, X0 + 332, 70)
    c.a(X0 + 152, 133, X0 + 332, 110)
    c.box(720, 30, 168, 50, None, ["think_attend(), or"], None)
    c.box(720, 100, 168, 50, None, ["think(), by the kind"], None)
    c.a(X0 + 482, 70, 718, 55)
    c.a(X0 + 482, 110, 718, 125)
    c.t(X1, 176, "one kind a block: no warp diverges", 10.5, "dim", "e")


def d_migrants(c, D, A):
    c.box(X0, 20, 160, 50, "whitewolf: NEAR", ["MLP"])
    c.box(X0, 110, 160, 50, "boburner: NEAR", ["MLP"])
    c.box(560, 64, 200, 52, "calber: ATTEND-plus", ["learner 33,192 bytes"], "on")
    c.a(X0 + 162, 45, 558, 80, "champions, as opponents (ladder slots)")
    c.a(X0 + 162, 135, 558, 100, None)
    c.a(558, 120, X0 + 162, 150, "no migrants either way", dash="4 3", c="s2")
    c.t(X1, 186, "a migrant must be of the island's shape", 10.5, "dim", "e")


def d_expand(c, D, A):
    blocks = [("W1 71 cols", 3408, "s1"), ("b1", 48, "s1"), ("W2, b2", 2352, "same"), ("W3, b3", 294, "s3")]
    x = X0 + 100
    c.t(X0 + 90, 40, "M0083", 11.5, "ink", "e", 600)
    for lab, n, cc in blocks:
        w = 520 * n / 8298
        c.r(x, 26, w - 1, 22, cc, None, rx=2, op=0.85)
        if w > 40:
            c.t(x + w / 2, 41, lab, 10, "ink", "m")
        x += w
    x = X0 + 100
    c.t(X0 + 90, 120, "ATTEND-plus", 11.5, "ink", "e", 600)
    for lab, n, cc in (("att.", 660, "s4"), ("W1: 71 kept", 3408, "s1"), ("+32 cols: 0", 1536, "line"), ("b1", 48, "s1"), ("W2, b2", 2352, "same"), ("W3, b3", 294, "s3")):
        w = 520 * n / 8298
        c.r(x, 106, w - 1, 22, cc, None, rx=2, op=0.85)
        if w > 40:
            c.t(x + w / 2, 121, lab, 10, "ink", "m")
        x += w
    c.a(X0 + 100 + 520 * 1704 / 8298, 50, X0 + 100 + 520 * (660 + 1704) / 8298, 104, "copied")
    c.t(X0, 168, "noise on the attention genes moves nothing: the heads' columns are zero; generation 0 is M0083", 10.5)


def d_scalar(c, D, A):
    c.l(X0 + 40, 90, X0 + 440, 90, "dim", 2)
    c.dot(X0 + 40, 90, 8, "s1")
    c.t(X0 + 40, 70, "0 at the start", 10.5, "ink", "m")
    c.a(X0 + 60, 110, X0 + 400, 110, "selection grows it, if looking helps", on=True)
    c.t(X0 + 440, 70, "as much as helps", 10.5, "ink", "m")
    c.t(X0, 30, "the heads' columns: an either/or made a scalar weight", 11, "ink")
    c.box(620, 40, 268, 90, "lean ATTEND's fallback", ["fit to M0083's recorded choices", "(imitation), then evolve"], None, 11, dash="4 3")


def d_mutate(c, D, A):
    items = [("a gene", ["fp32, in the", "flat array"]), ("+ N(0, 0.03^2)", ["breed(),", "unchanged"]), ("clamp t_h", ["to Paul's range", "(D4)"]),
             ("score", ["t_h x cosine:", "in [-t_h, t_h]"]), ("a pull?", ["shrink each", "generation (D4)"])]
    flow(c, 50, 70, items, [None, None, "warn", "ok", None])
    c.t(X0, 160, "however far a weight drifts, QK-norm keeps a head's softmax from hardening into one choice", 10.5)


def d_ladder(c, D, A):
    steps = [("attend.py", "passed", "s3"), ("parity, 1e-5", "A2, A4", "s1"), ("two shapes", "A3", "s1"), ("generation 0", "A5, A6", "s1"),
             ("nothing else moves", "the gauntlet", "s1"), ("the trial", "T1", "s4")]
    for i, (a, b, cc) in enumerate(steps):
        x, y = X0 + i * 112, 150 - i * 24
        c.r(x, y, 104, 30, cc, None, rx=4, op=0.85)
        c.t(x + 52, y + 13, a, 10.5, "base" if cc == "s1" else "ink", "m", 600)
        c.t(x + 52, y + 26, b, 9.5, "base" if cc == "s1" else "ink", "m")
    c.t(X0, 24, "each a gate before the next; the first is passed", 10.5)


def d_orrery(c, D, A):
    c.box(X0 + 250, 64, 170, 52, "the ATTEND home", ["one island"], "on")
    sp = [("the planner", "flags; no migrants", X0, 10), ("netcard.py", "Table XI's blocks; t_h", X0 + 470, 10),
          ("nets.py", "TCNET2 header", X0, 120), ("the films", "attend.py; head maps", X0 + 470, 120)]
    for a, b, x, y in sp:
        c.box(x, y, 200, 50, a, [b])
        c.a(x + (200 if x < X0 + 250 else 0), y + 25, X0 + 335 + (-85 if x < X0 + 250 else 85), 90)


def d_tcnet(c, D, A):
    parts = [("TCNET2\\0\\0", 8, "s1"), ("spec 2", 4, "s4"), ("NIN 71", 4, "s4"), ("H 48", 4, "s4"), ("NOUT 6", 4, "s4"), ("genes, 4 bytes each", 40, "same")]
    x = X0
    off = 0
    for lab, n, cc in parts:
        w = 14 * n if n < 40 else 260
        c.r(x, 40, w - 2, 34, cc, None, rx=2, op=0.8)
        c.t(x + (w - 2) / 2, 61, lab, 10.5, "ink", "m", mono=True)
        c.t(x, 90, str(off), 10, "dim")
        x += w
        off += n
    c.t(X0, 28, "the file, byte by byte", 10.5)
    c.box(X0, 116, 330, 56, "OneNetBrain", ["plays either kind by the header;", "a ring of moments for each tank"], "on")
    c.box(570, 116, 318, 56, "cargo test", ["held to crucible's answers to 1e-5"], "ok")


def d_unchanged(c, D, A):
    c.h(X0, 18, "changes", 12)
    for i, t in enumerate(("think_attend()", "play(): the opponent's kind", "the gauntlet kernel: a template", "the planner's ATTEND home", "the films: head maps")):
        c.box(X0, 28 + i * 30, 240, 24, None, (), "on")
        c.t(X0 + 9, 44 + i * 30, t, 11, "ink")
    c.h(500, 18, "does not change", 12)
    for i, t in enumerate(("the senses, the rules, the gate", "the worlds, the pay", "selection and mutation", "the gauntlet, the elections", "GAME_VERSION; the MLP homes")):
        c.box(500, 28 + i * 30, 388, 24, None, (), "ok")
        c.t(509, 44 + i * 30, t, 11, "ink")


def d_risks(c, D, A):
    rows = [("the opponent from global memory is slow", "A6 times it"), ("registers spill", "A6: -Xptxas -v"), ("heads never specialise", "Deep Sets: still shared, still no loss"),
            ("two shapes mixed up", "Table XII's two-shapes test"), ("the cost a step", "A6; the route still dominates")]
    for i, (a, b) in enumerate(rows):
        y = 10 + i * 34
        c.box(X0, y, 300, 26, None, (), "warn")
        c.t(X0 + 9, y + 17, a, 11, "ink")
        c.a(X0 + 302, y + 13, 568, y + 13, "caught by")
        c.box(570, y, 318, 26, None, (), "ok")
        c.t(579, y + 17, b, 11, "ink")


# ---- XVI: the plan -----------------------------------------------------------------------------------------------

def d_road(c, D, A):
    items = [("decide", ["D1-D5, Paul's"]), ("lock", ["L1-L3, 3 days"]), ("measure", ["E1-E3, N1, to", "22 December"]), ("trial", ["ATTEND-plus,", "23 Dec - 6 Jan"]),
             ("the gate", ["7 January"])]
    flow(c, 50, 64, items, ["ok", None, None, "on", "warn"])
    c.box(X0 + 260, 136, 260, 40, None, ["ATTEND's build alongside (A2-A7)"], None, 11)
    c.t(X0, 34, "seven weeks, from Monday 7 December", 10.5)


def d_sched(c, D, A):
    lanes = [("the builder", "s1", [(0, 1, "L1"), (1, 2, "L2"), (2, 3, "L3"), (3, 5, "M1"), (5, 6, "M5"), (6, 9, "A2")]),
             ("the bench", "s3", [(5, 8, "M2"), (8, 11, "M3"), (11, 13, "M4")]), ("the islands", "s4", [(6, 13, "M6")])]
    for i, (lab, cc, tasks) in enumerate(lanes):
        y = 30 + i * 44
        c.t(X0 + 90, y + 18, lab, 11.5, "ink", "e")
        c.l(X0 + 100, y + 30, X1, y + 30, "line", 1)
        for a, b, n in tasks:
            c.r(X0 + 100 + a * 42, y + 6, (b - a) * 42 - 3, 22, cc, None, rx=3, op=0.85)
            c.t(X0 + 100 + (a + b) / 2 * 42, y + 21, n, 10.5, "ink", "m", 600)
    c.a(X0 + 100 + 5 * 42, 60, X0 + 100 + 5 * 42, 80, None)
    c.t(X0, 18, "a task starts when what it needs is done and its worker is free (the first two weeks)", 10.5)
    c.t(X0, 176, "M2 waits for M1 (the switches); M3 waits for the bench", 10.5)


def d_path(c, D, A):
    P = {t["id"]: t for t in D["plan"]["tasks"]}
    path = D["plan"]["path"]
    w = (X1 - X0) / len(path)
    for i, k in enumerate(path):
        t = P[k]
        x = X0 + i * w
        cc = {"paul": "ink", "build": "s1", "bench": "s3", "island": "s4"}.get(t["who"], "same")
        c.r(x + 2, 50, w - 8, 40, cc, None, rx=4, op=0.85)
        c.t(x + w / 2 - 2, 75, k, 11, "base" if cc in ("ink", "s1") else "ink", "m", 700)
        c.t(x + w / 2 - 2, 108, ("%dd" % t["days"]) if t["days"] else "", 10, "dim", "m")
        if i:
            c.l(x - 6, 70, x + 2, 70, "dim", 1.4)
    c.t(X0, 30, "the path to the gate, as scheduled; days under each", 10.5)
    c.t(X0, 140, "a day lost anywhere on it is a day later for G1 (%s)" % P["G1"]["from"], 10.5, "ink")


def d_versions(c, D, A):
    ev = [("first edition", "15f859f, 09:18"), ("its film", "fa1b2c4, 09:36"), ("second edition", "60427b0, 11:40"), ("third edition", "attend.py, diagrams")]
    xs, w = flow(c, 50, 60, [(a, [b]) for a, b in ev], [None, None, None, "on"])
    c.t(X0, 34, "4 December 2026", 10.5)


# ---- the register: the words a paragraph opens with, the levels it sits at, the height, the caption ---------------
R = [
    ("Companions: orrery", (1,), 230, d_companions, "Where this report's numbers come from: the queue's tables and the trial's trace, through three scripts, into the data, the figures, these diagrams, the page and the film."),
    ("Paul asked whether a generation", (0, 1, 2), 196, d_asks, "Paul's three questions, their answers, and what the later editions add."),
    ("**Locking.**", (1, 3), 196, d_locking, "Why the ladder is locked: it climbed to M0083 and stopped; the NEAR candidates win the duel and fall under C7's and T3's floors."),
    ("**The training.** Section V", (1, 2, 3), 170, d_cascade, "Five weeks of training as a cascade, from the homes to the elections; nothing elected since M0083."),
    ("The population's pay has stayed level", (2, 3), 190, d_redqueen, "The Red Queen, sketched: the population and its opponents rise together, so the pay stays level while the frozen ladder climbs."),
    ("**The net.** It is a 71-48-48-6", (5, 6), 206, d_net_abs, "The net, with M0083's own first-layer units at one recorded step: nearly every unit is a switch at +1 or -1."),
    ("**Attention.** Applied to a tank", (6,), 196, d_attn_abs, "Attention for a tank: tokens round the hull, four heads asking, today's tail; the genes of each form against the 6,144 a net may have."),
    ("**The implementation.**", (6,), 190, d_impl_abs, "attend.py and its tests: all passed; ATTEND-plus is M0083 bit for bit on the recorded trial."),
    ("**Worlds.** Every tank", (3, 4), 196, d_worlds_abs, "Training gives every run a board of its own; the films draw every ghost on one board (the health bars are illustrative)."),
    ("**The goal.** A tank that plays", (0,), 196, d_goal, "The goal in four skills, each learned, each measured against the brain before it."),
    ("**How to read it.**", (3, 4), 190, d_howto, "How to read the diagrams: the left edge is the system outward in; blue marks the levels a paragraph is about."),
    ("Paul, 4 December, after \"merge", (0, 1), 180, d_day, "4 December: the merges, the read, and the three editions, in order."),
    ("After the first edition:", (1,), 190, d_asks2, "The second request, ask by ask, and where each is answered."),
    ("Then, the same day: \"i want a number", (1,), 200, d_asks3, "The third request, ask by ask, and where each is answered."),
    ("It changes no code in treadcore", (0, 1), 196, d_readonly, "This report reads treadcore and the queue, and writes only orrery's docs and tools."),
    ("**In plain words.** treadcore is a tank game.", (0, 1, 2, 3, 4, 5, 6), 280, d_outward, "The whole system outward in, with a number for each level: the game, the fleet, an island, a segment, a generation, a run, a step, the net."),
    ("**In plain words.** The newest brain to earn", (1, 3), 196, d_throne, "Each of the 282 challengers since 30 November met the same question, and every one had lost a skill."),
    ("The GPU line has not stopped improving.", (3,), 176, d_dumbbell, "M0083 against the NEAR candidates on the two files that refuse them, and on all 24; the floors are black."),
    ("In the maze home, 38%", (1,), 190, d_funnel, "From 2,303 maze-home elections to 31 milestones; M0083 itself was elected on the gauntlet, behind head to head."),
    ("**In plain words.** Yes. M0083 is already", (1, 6), 196, d_tags, "Locking as four tags on one file: a fingerprint, a name, its senses and its source."),
    ("**A generation.** The elections have held", (1,), 176, d_file, "M0083's file today and locked: a TCNET2 header, a hash and a role."),
    ("Locking does not stop training.", (1, 2), 200, d_anchor, "The anchor is fixed; the islands keep searching; only a candidate that clears its floors succeeds."),
    ("**The senses.** The 71 inputs cannot grow", (2, 6), 176, d_budget, "Two nets in 48 KB: 336 bytes spare; one more sense does not fit."),
    ("**What stands in the way.**", (0, 1), 180, d_blockers, "Five blockers between today and the lock, and what removes each."),
    ("**Two senses worth deciding", (5, 6), 196, d_compass, "The rays see the enemy to 10 tiles; inputs 27-29 give its bearing through walls at any range; crates are not sensed (a sketch)."),
    ("**Recommended.** Lock M0083", (1, 2), 180, d_three_ways, "From the lock, three ways forward at once."),
    ("**In plain words.** The crucible is a breeding", (2, 3), 206, d_lineage, "Breeding, sketched: each generation ranked, the best quarter breed, and a line of descent runs through the parents."),
    ("This is the genetic algorithm Such", (3,), 186, d_ga, "The crucible's operators in order; no crossover, a fixed sigma, and only the rank as credit."),
    ("**The 24 tests**", (2, 4), 186, d_tests, "The gauntlet's 24 files in seven families; C7 and T3, the two the NEAR candidates lose, in orange."),
    ("The NEAR candidates' C7 and T3", (4,), 186, d_c7t3, "C7 and T3 drawn: shell a pillbox from outside its 8-tile ring; take ground and hold it (sketches)."),
    ("**Five weeks in numbers.**", (1, 2), 196, d_homes, "The six homes on one time axis, the net's shape in each, and the generations each played."),
    ("The maze home alone played", (2, 3, 4), 176, d_multiply, "What 130 billion runs is made of."),
    ("The ladder's 83 milestones came", (1,), 156, d_paths, "The 83 milestones by how they were made and by the island that made them."),
    ("Since M0083, 66 candidates", (1,), 186, d_forced, "The forced election's three conditions, and how many candidates since M0083 passed each."),
    ("**What the curves say.**", (2, 3), 176, d_curves, "The shapes Fig. 5 shows, small: calber's pay, yardstick and pillboxes in the maze home, and the seconds a generation by home."),
    ("**The net adapts at three timescales", (3, 4, 5), 196, d_timescales, "Three timescales of adapting; only the slowest is chosen by the crucible."),
    ("That has a consequence for attention.", (6,), 176, d_shared, "Today each ray slot has weights of its own; in ATTEND one small matrix reads all twelve."),
    ("**Where the training is weak.**", (2, 3), 196, d_levers, "Six weaknesses of today's training, and the lever for each."),
    ("**In plain words.** Every tenth of a second", (5,), 186, d_step, "One step, 0.1 s of game, as a flow; the memories come back next step."),
    ("The net is a multilayer perceptron", (6,), 196, d_layers, "The layers to scale, the weights between them, and the multiply-adds."),
    ("It is *hybrid*.", (5, 6), 196, d_hybrid, "The gate as a switch: closed, the net's correction joins the rules'; open, the rules play alone."),
    ("The turn is a heading error", (5,), 176, d_outputs, "What three of the outputs become: a heading error, a forward throttle, and a shot that needs four things."),
    ("**The feedback mechanisms around the net**", (4, 5), 196, d_loops, "The five loops round the net, each with its timing."),
    ("Treadcore's `OneNetBrain` runs", (0, 6), 186, d_twins, "One net, two targets: crucible's think() and the game's, held to 2.83e-7."),
    ("**In plain words.** Before any net, there are instruments.", (5,), 176, d_instruments, "The instruments, before any net: five kinds of measurement, 71 numbers."),
    ("**Rays.** Twelve rays leave the hull", (4, 5), 200, d_rays, "Twelve rays cast from the hull; each gives three numbers: the nearest obstacle, the enemy within 10 tiles, a pillbox."),
    ("**The tank and its enemy.**", (5,), 186, d_body, "Inputs 24-31, the tank and its enemy; 28-29 come through walls, at any range."),
    ("**The nearest pillbox, in one slot.**", (4, 5), 186, d_slot, "Only the nearest live pillbox is reported, in one slot of eight numbers."),
    ("**The route.** The arena is cut", (4, 5), 196, d_route, "The route's field, worked on a 10 x 10 corner: each cell its steps to the goal, and the route downhill round two walls."),
    ("**The arcs.** Three imagined drives", (5,), 186, d_arcs, "The three arcs: imagined drives of 1.5 s; the steps after a wall is met are orange (a sketch)."),
    ("**The whiskers and the bend (NEAR).**", (5,), 186, d_whiskers, "Five whiskers feel to 4 tiles; each reports its clear share (a sketch against one wall)."),
    ("**How often.** Rays, the tank's state", (5,), 186, d_often, "How often each sense is measured, over three seconds."),
    ("**In the game.** treadcore-brain computes", (0, 5), 186, d_gamesense, "The same senses on both sides; the fixtures that will hold them equal are not yet all written."),
    ("**In plain words.** A neuron in this net", (6,), 196, d_tanh, "The tanh: a dimmer near zero, a switch past 2.65; where M0020's and M0083's sums sit."),
    ("**The hidden units are switches.**", (4, 5, 6), 176, d_method, "How the switches were measured: recomputed from the trace through each generation's own weights."),
    ("At those steps, 97.5%", (6,), 196, d_onestep, "One recorded step: M0020's and M0083's 48 first-layer units."),
    ("On M0083's first run, every step", (5, 6), 196, d_flips, "M0083's first layer over its first steps of run 0: about one unit changes sign a step (measured)."),
    ("The gate is open in 42%", (6,), 196, d_gates, "How often the gate opens, generation by generation."),
    ("The check that this is the net", (5, 6), 156, d_memcheck, "The check: each step's memory output equals the next step's recorded memory input."),
    ("**The memory is two bits.**", (5, 6), 186, d_twobits, "M0083's two memories over 6,447 steps: four states, one of them nearly always."),
    ("**Every sense's weights are about the same size.**", (6,), 196, d_norms, "M0083's weights by group: within a group nearly level."),
    ("**They grew as mutation alone", (3, 6), 196, d_walk, "What mutation alone does to a weight: a random walk inside sigma times the root of k (simulated)."),
    ("The route, arc and memory columns started", (2, 6), 176, d_numberline, "The prediction of the random walk against the measured size of the columns that began at zero."),
    ("The second sign is between milestones.", (6,), 196, d_moved, "M0083 against M0082: every group moved alike."),
    ("So nothing in the weights' sizes", (4, 6), 196, d_ablate, "How a sense's worth is measured: by taking it away on the same dice."),
    ("The same finding constrains attention.", (6,), 196, d_softmax, "The same five scores, scaled as drift scales them: the softmax hardens."),
    ("**In plain words.** The brain has grown four times", (6,), 196, d_grow_plain, "A sense is a column: added at zero, grown by selection."),
    ("**A sense is a column.**", (6,), 186, d_column, "Why a zero column changes nothing."),
    ("**New units and outputs, too.**", (6,), 176, d_units, "New hidden units and outputs, added at zero."),
    ("**Five shapes, one line.**", (2, 6), 196, d_five, "The five shapes the line has had; each holds the last."),
    ("M0001 of 30 October still plays", (1, 6), 176, d_oldest, "M0001, widened, still plays in today's build."),
    ("**Attention is the next block of columns.**", (6,), 196, d_attn_cols, "ATTEND-plus: M0083's matrix kept whole, 32 columns for the heads at zero; proven bit for bit."),
    ("**What keeping the past costs.**", (2, 3), 196, d_keep_cost, "The shared memory each pairing needs; ATTEND-plus fits with the opponent read from global memory."),
    ("**Then prune.**", (6,), 180, d_prune, "Pruning: the census says which slot columns attention made redundant; lean ATTEND when all can go."),
    ("**In plain words.** Today's net gives each gauge", (6,), 186, d_spotlight, "A fixed importance against one chosen each step (a sketch)."),
    ("The video [3] explains attention for words.", (6,), 196, d_words, "Words attend to the words before them; a tank attends to the things round it."),
    ("**The weights come from the data.**", (5, 6), 196, d_datacontrol, "What the genes set and what the scene sets: the attention weights are made each step from the data."),
    ("**Why the latent, for us.**", (2, 3), 176, d_bottleneck, "Two bottlenecks: DeepSeek's cache reads, and crucible's 48 KB that 256 threads read each step."),
    ("**Absorption is free under evolution.**", (6,), 176, d_absorb, "DeepSeek multiplies its factors once after training; crucible never has factors."),
    ("**In plain words.** There are several ways to build attention", (2, 6), 196, d_tiles, "Two nets of each design in the 48 KB box."),
    ("Tang, Nguyen and Ha [8] evolved", (6,), 196, d_prior, "The two evolved attention agents closest to ATTEND."),
    ("**The proposed net, ATTEND.**", (6,), 196, d_pipeline, "ATTEND's step as a pipeline, with each stage's shape."),
    ("What it changes:", (6,), 176, d_changes, "Two of the changes in weights: the ray reader, and the cost of a new sense."),
    ("**In plain words.** Zoom out first.", (0, 1, 2, 6), 196, d_zoom, "The future architecture, outside in: the fleet, one brain, the homes, inside the brain, the heads."),
    ("**The fleet, and who does what.**", (0, 1, 2), 186, d_fleet, "The fleet and its parts: who plans, who trains, who tests, and where a milestone goes."),
    ("**One brain.** The one-net plan", (0, 1), 196, d_onebrain, "One spec, one file, one election, two targets held equal by fixtures: one line."),
    ("ATTEND enters that plan as a shape", (6,), 196, d_shape, "ATTEND as a shape: the same senses and outputs, a different middle."),
    ("**The homes.** During the trial", (1, 2), 186, d_turnover, "The homes during the trial, after the gate, and after pruning."),
    ("**Inside the brain.** Each step", (5, 6), 196, d_inside, "Three sources of tokens, four heads, today's tail."),
    ("The heads' 32 numbers join", (6,), 176, d_tailjoin, "What the tail reads in each form."),
    ("**The past as context: the KV cache.**", (4, 5, 6), 186, d_kv, "The cache of moments: one latent every 0.5 s, holding the reads and the decision; the eight newest attended to now."),
    ("**Why the latent matters here.**", (3, 4), 186, d_cachesize, "The cache a block keeps, by design: the latent is 8 times smaller than multi-head keys and values."),
    ("**Why the turn keeps absorption exact.**", (6,), 186, d_rope, "Why DeepSeek needed decoupled RoPE and a tank does not."),
    ("**Vision bots.** Paul:", (0, 4, 5), 206, d_recon_geo, "The recon drone: 20 tiles of sight against the tank's 10; what it sees comes back as tokens (a sketch)."),
    ("The design:", (0, 4, 5, 6), 196, d_recon_seq, "Sending eyes up, as a sequence: from the seventh output to recon tokens a step later."),
    ("**Participation.** Each piece", (0, 1, 2), 196, d_participation, "Who builds what: crucible, treadcore-brain, orrery and Paul."),
    ("**In plain words.** To learn which gauges matter", (4, 6), 186, d_cover, "The three kinds of test: cover a gauge, make it lie, turn the gauges."),
    ("\"We want to vary the values", (2, 4), 176, d_paired, "The paired design: each variant on the anchor's own dice, run for run; on the bench, between segments."),
    ("**In plain words.** You asked for parallel universes", (3, 4), 196, d_boards, "A board for every run in training; one board under every ghost in the films."),
    ("The parallel universes Paul asks for", (2, 3, 4), 196, d_grid, "The CUDA launch: a block a member, a thread a run; the nets in shared memory, each world in its thread."),
    ("The shared pillbox is the films'.", (1, 4), 166, d_filmpipe, "Why the films show one pillbox set: the pipeline from the trace to the film."),
    ("Three changes follow, in the order of their cost:", (3, 4), 176, d_crn, "Common random numbers: two members on the same arena and opponent, so the difference is skill."),
    ("**In plain words.** ATTEND is a new way", (6,), 176, d_newmid, "A new middle between the same senses and the same tail."),
    ("**The implementation, written.**", (1, 6), 176, d_impl, "attend.py's parts and its tests."),
    ("**1. The same senses, regrouped.**", (5, 6), 160, d_gather, "The 71 inputs coloured by the token each feeds."),
    ("**2. The genes.** One flat array", (6,), 186, d_genes, "The genes of each form to one scale, by block."),
    ("**3. The forward pass, a thread's.**", (5, 6), 186, d_online, "The online softmax: tokens folded into three registers a head, none stored."),
    ("**4. Two shapes in one block.**", (3, 6), 186, d_twoshape, "One block, two kinds of opponent; the think function chosen by the kind."),
    ("So `play()` loads the learner's genes", (1, 2), 196, d_migrants, "The ATTEND island: other islands' champions arrive as opponents only; no migrants either way."),
    ("**5. The start: the matrix expanded.**", (6,), 186, d_expand, "M0083's genes laid into ATTEND-plus: copied, the heads' columns at zero."),
    ("The house's rule that an either/or", (3, 6), 156, d_scalar, "The heads' columns as a scalar weight from zero; lean ATTEND's fallback."),
    ("**6. Mutation and ranges.**", (3,), 176, d_mutate, "A gene's way through breeding and scoring; what Paul's ranges bound."),
    ("**7. The tests, written before the build.**", (1, 6), 186, d_ladder, "The acceptance tests as gates, in order; the first is passed."),
    ("**8. orrery.**", (1,), 186, d_orrery, "What orrery gains for the ATTEND home."),
    ("**9. The game, after the trial.**", (0, 6), 186, d_tcnet, "TCNET2 spec 2, byte by byte, and the game's side."),
    ("**10. What does not change.**", (0, 1, 2), 186, d_unchanged, "What the build changes, and what it leaves alone."),
    ("**11. What could go wrong.**", (1, 2), 186, d_risks, "Each risk and the test that catches it."),
    ("**In plain words.** This is the order of work", (1,), 186, d_road, "The plan as a road: decide, lock, measure, trial, the gate."),
    ("**How the chart is made.**", (1,), 186, d_sched, "The scheduler's rule on the first two weeks: a task waits for its needs and its worker."),
    ("**What the chart says.**", (1,), 156, d_path, "The path to the gate, as scheduled."),
    ("The second and third editions were made", (1,), 170, d_versions, "The editions of 4 December, in order."),
]


def strip_old(lines):
    out, skip = [], 0
    for i, ln in enumerate(lines):
        if skip:
            skip -= 1
            continue
        if ln.startswith("!html(attention/d-"):
            # the include, a blank line, the caption, and the blank line after it
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].startswith("*Diagram "):
                skip = j - i
                if j + 1 < len(lines) and not lines[j + 1].strip():
                    skip += 1
            continue
        out.append(ln)
    return out


def place(lines, anchor):
    """The index after the paragraph opening with `anchor`, past the list or table it introduces."""
    hits = [i for i, ln in enumerate(lines) if ln.startswith(anchor)]
    if len(hits) != 1:
        raise SystemExit("anchor %r found %d times" % (anchor, len(hits)))
    i = hits[0] + 1
    j = i
    while j < len(lines) and not lines[j].strip():
        j += 1
    block = r"^(- |\d+\. |\||   )"
    if j < len(lines) and lines[j].startswith("```"):
        j += 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        i = j = j + 1
    elif j < len(lines) and re.match(r"^(- |\d+\. |\|)", lines[j]):
        while j < len(lines):
            if re.match(block, lines[j]) or (not lines[j].strip() and j + 1 < len(lines) and re.match(block, lines[j + 1])):
                j += 1
                continue
            break
        i = j
    else:
        return i
    # A note that belongs to the block (a table's caption, a listing's note) stays with it.
    k = i
    while k < len(lines) and not lines[k].strip():
        k += 1
    if k < len(lines) and lines[k].startswith("*") and not lines[k].startswith("**"):
        i = k + 1
    return i


def main(a):
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    out, md = a
    global DEFS
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    DEFS = hm.DEFS
    D = json.load(open(os.path.join(out, "data.json")))
    A = json.load(open(os.path.join(out, "attend.json")))
    lines = strip_old(open(md).read().split("\n"))
    spots = []
    for n, (anchor, on, H, fn, cap) in enumerate(R):
        spots.append((place(lines, anchor), n))
    spots.sort()
    for f in os.listdir(out):
        if re.match(r"d-\d{3}\.html$", f):
            os.remove(os.path.join(out, f))
    inserts = {}
    for num, (pos, n) in enumerate(spots, 1):
        anchor, on, H, fn, cap = R[n]
        cv = C(H)
        fn(cv, D, A)
        name = "d-%03d.html" % num
        open(os.path.join(out, name), "w").write(hm.frame(pf, svg_of(cv, on, cap)))
        inserts.setdefault(pos, []).append("!html(attention/%s)\n\n*Diagram %d. %s*\n" % (name, num, cap))
    res = []
    for i, ln in enumerate(lines + [""]):
        if i in inserts:
            if res and res[-1].strip():
                res.append("")
            for blk in inserts[i]:
                res.extend(blk.split("\n"))
        if i < len(lines):
            res.append(ln)
    text = "\n".join(res)
    text = re.sub(r"\n{3,}", "\n\n", text)
    open(md, "w").write(text)
    print("%d diagrams" % len(spots))


if __name__ == "__main__":
    main(sys.argv[1:])
