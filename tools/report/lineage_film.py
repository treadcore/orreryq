#!/usr/bin/env python3
"""lineage_film: any project's generations as slides -- a slide a generation, and the slides as a film.

    python3 -I tools/report/lineage_film.py slideshow PROJECT [QUEUE] [--max N] [--hold S]
    python3 -I tools/report/lineage_film.py still PROJECT K OUT.png [QUEUE]        slide K alone, to look at

Paul, 26 November: "We want the generational videos, slideshow, montage, recordings of all these", of Parliament
Chess, Crucible and Treadcore alike.

ONE SHAPE, THREE PROJECTS. The three projects mean different things by a generation (a net elected by a gauntlet, a
milestone a GPU home elected, a promotion on the line), measure it differently, and change different things (blocks of
weights, parts of a net, dials). QUEUE/plan/lineage/PROJECT.json says each in the same words: its generations with
their verdicts, the parts that can change, and how far each generation moved each part. THIS FILE KNOWS NOTHING ELSE
about a project, and no key but `project` and each generation's `id` is required of it: a slide draws what is there
and leaves out what is not, rather than drawing a zero for a number nobody read.

A SLIDE is one generation three ways: its verdict in words, its place on the running timeline of every generation so
far (the ones after it are not yet drawn: the slides are the history in order), and its row of THE COLOUR CHART OF
CHANGES under the rows before it, a column a part. The chart's scale is a square root, because one large move would
otherwise leave every small one black; the legend's ticks are at the true values.

THE FILM is the slides, three seconds each, cross-faded: the stills are numbered in QUEUE/archive/PROJECT-slideshow/
and the film goes to output/PROJECT-slideshow.mp4 with its description beside it (Results, Videos lists it). Past
MAX_SLIDES generations it samples evenly, keeping the first and the last, and the title slide, the closing slide and
the description say so.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import film  # noqa: E402
from film import clamp, mix, esc  # noqa: E402

W, H = 1920, 1080
BG, INK, DIM, FAINT, PANEL = "#0e1013", "#ece9e1", "#9a978d", "#4a4944", "#15181d"
GREEN, CORAL, BLUE, YELLOW, RED = "#83c167", "#ff8c5a", "#58c4dd", "#f7d96f", "#fc6255"
SERIF = "Iowan Old Style, Palatino, Georgia, serif"
SANS, MONO = "Avenir Next, Helvetica Neue, Helvetica, Arial, sans-serif", "Menlo, Consolas, monospace"
MAX_SLIDES = 80          # four minutes of generations; past it the film samples
HOLD_S = 3.0
FADE_S = 0.5
ROWS = 22                # rows of the colour chart on a slide: this generation and the ones before it
CREDITS = ["Orrery · treadcore.org", "Paul Richeson: producer, animator, writer, coder, implementer, developer, founder",
           "Team pair: Claude Code (Fable 5.2)", "MIT License · Copyright (c) 2026 Paul Richeson"]
DEFAULT_QUEUE = os.path.expanduser("~/code/treadcore/build/queue/grove")


def T(x, y, s, size=30, fill=INK, anchor="start", weight=400, family=SANS, op=1.0, spacing=0, rot=None):
    if s is None or s == "":
        return ""
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%.1f" font-weight="%d" fill="%s" fill-opacity="%.3f" text-anchor="%s" xml:space="preserve"%s%s>%s</text>' % (
        x, y, family, size, weight, fill, op, anchor, ' letter-spacing="%.1f"' % spacing if spacing else "",
        ' transform="rotate(%d %.1f %.1f)"' % (rot, x, y) if rot else "", esc(s))


def wrap(s, size, width, k=0.50):
    words, lines, cur = str(s).split(), [], ""
    room = max(8, int(width / (size * k)))
    for w_ in words:
        if len(cur) + len(w_) + 1 > room and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    return lines + ([cur] if cur else [])


def para(x, y, s, size, width, fill=INK, family=SERIF, most=99, gap=1.36, k=0.47):
    """A wrapped paragraph; returns (svg, the y after it). A paragraph cut short ends in an ellipsis, and says so."""
    lines = wrap(s, size, width, k)
    if len(lines) > most:
        lines = lines[:most]
        lines[-1] = lines[-1][:-1].rstrip(" ,;:") + " …"
    return "".join(T(x, y + i * size * gap, ln, size, fill, family=family) for i, ln in enumerate(lines)), y + len(lines) * size * gap


def fit(x, y, s, size, width, fill=INK, family=MONO, k=0.61, least=15, **kw):
    """One line made to fit its width: smaller down to `least`, then cut, with an ellipsis that says it was."""
    s = str(s)
    while size > least and len(s) * size * k > width:
        size -= 1
    room = int(width / (size * k))
    if len(s) > room:
        s = s[:max(1, room - 1)].rstrip(" ·") + "…"
    return T(x, y, s, size, fill, family=family, **kw)


def plate(x, y, w, h, stroke=FAINT):
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="10" fill="%s" fill-opacity="0.94" stroke="%s" stroke-opacity="0.8" stroke-width="1.5"/>' % (x, y, w, h, PANEL, stroke)


def page(body):
    grid = "".join('<line x1="%d" y1="0" x2="%d" y2="%d" stroke="#ffffff" stroke-opacity="0.022"/>' % (x, x, H) for x in range(0, W, 120))
    grid += "".join('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="#ffffff" stroke-opacity="0.022"/>' % (y, W, y) for y in range(0, H, 120))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="%d" height="%d" fill="%s"/>%s%s</svg>' % (W, H, W, H, W, H, BG, grid, body)


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v


def fmt(v, signed=False):
    if not num(v):
        return ""
    a = abs(v)
    s = ("%+.3f" if signed else "%.3f") % v if a < 1 else ("%+.2f" if signed else "%.2f") % v if a < 100 else ("%+.0f" if signed else "%.0f") % v
    return s


def ago(s):
    if not num(s):
        return ""
    s = float(s)
    return "%.0f s" % s if s < 90 else "%.0f min" % (s / 60.0) if s < 5400 else "%.1f h" % (s / 3600.0) if s < 172800 else "%.1f days" % (s / 86400.0)


def clock(t):
    return "%d:%02d" % (t // 60, t % 60)


# ---- the colour chart of changes -----------------------------------------------------------------------------------

def colour(rel, full, signed):
    """A cell's colour. Square-root scale: a part that moved a sixteenth of the largest move is a quarter lit."""
    if not num(rel):
        return None
    k = math.sqrt(clamp(abs(rel) / full if full else 0.0))
    if signed:
        return mix(PANEL, CORAL if rel > 0 else BLUE, 0.12 + 0.88 * k) if rel else mix(PANEL, INK, 0.10)
    return mix("#1d2733", BLUE, k * 2) if k < 0.5 else mix(BLUE, YELLOW, (k - 0.5) * 2)


def chart(doc, upto, x, y, w, h):
    """The rows up to generation `upto`, the newest at the bottom and framed; a column a part, the groups apart."""
    parts = doc.get("parts") or []
    changes = {c.get("id"): c for c in (doc.get("changes") or []) if isinstance(c, dict)}
    gens = doc.get("gens") or []
    ch = doc.get("change") or {}
    signed, full = bool(ch.get("signed")), ch.get("full")
    o = [plate(x, y, w, h)]
    o.append(T(x + 22, y + 34, "WHAT CHANGED: A ROW A GENERATION, A COLUMN A PART", 16, DIM, weight=700, spacing=2.5))
    if not parts or not changes:
        o.append(T(x + 22, y + 90, "No record of what each generation changed.", 26, DIM, family=SERIF))
        return "".join(o)
    if not num(full) or full <= 0:
        full = max([abs(v) for c in changes.values() for v in (c.get("rel") or []) if num(v)] or [1.0])
    np_ = len(parts)
    groups = []
    for i, p in enumerate(parts):
        g = p.get("group", "")
        if not groups or groups[-1][0] != g:
            groups.append([g, i, i])
        groups[-1][2] = i
    label_w = 150
    gap = 6
    named = np_ <= 36
    top = y + (168 if named else 150)
    gx = x + label_w
    right = 62                       # a slanted label leans this far past its column
    cw = (w - label_w - right - gap * (len(groups) - 1)) / float(np_)
    legend_h = 196
    rows = gens[max(0, upto - ROWS + 1):upto + 1]
    rh = min(30.0, (h - (top - y) - legend_h - (26 if named else 0)) / float(ROWS))
    colx = {}
    for gi, (g, a, b) in enumerate(groups):
        for i in range(a, b + 1):
            colx[i] = gx + i * cw + gi * gap
        x0, x1 = colx[a], colx[b] + cw
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2"/>' % (x0, top - 8, x1 - 2, top - 8, DIM))
        if named:
            # few parts: each is named above its column, and its group under the grid
            o.append(T((x0 + x1) / 2.0, top + ROWS * rh + 20, g if len(g) * 8.0 < (x1 - x0) + 30 else g[:max(3, int((x1 - x0 + 30) / 8.0))], 14, DIM, "middle", 700))
        else:
            o.append(T(x0 + 4, top - 16, g[:16], 12, DIM, weight=600, rot=-60))
    if named:
        for i, p in enumerate(parts):
            nm = p.get("name", "")
            g = p.get("group", "")
            nm = nm[len(g) + 2:] if g and nm.startswith(g + ": ") else nm
            o.append(T(colx[i] + cw / 2.0 + 3, top - 16, nm[:15], 12, DIM, rot=-60))
    span = (colx[np_ - 1] + cw) - gx
    for r, g in enumerate(rows):
        yy = top + (ROWS - len(rows) + r) * rh       # the newest row is always the bottom one: it does not move from slide to slide
        cur = r == len(rows) - 1
        gid = str(g.get("id", ""))
        o.append(T(gx - 10, yy + rh * 0.68, gid if len(gid) <= 14 else gid[:13] + "…", 14, YELLOW if cur else DIM, "end", 600 if cur else 400, MONO))
        c = changes.get(g.get("id")) or {}
        rel = c.get("rel")
        if not isinstance(rel, list):
            o.append(T(gx + 6, yy + rh * 0.68, "nothing to read it against" if cur else "", 14, DIM, family=SERIF))
            continue
        for i in range(min(np_, len(rel))):
            col = colour(rel[i], full, signed)
            if col:
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (colx[i], yy + 1, max(1.0, cw - 1), rh - 2, col))
            else:
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="1" fill="%s"/>' % (colx[i] + cw * 0.3, yy + rh / 2.0, max(1.0, cw * 0.4), FAINT))
        if cur:
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="2.5"/>' % (gx - 3, yy - 1, span + 6, rh + 1, YELLOW))
    # the legend, with its ticks at the true values, and what moved most in this generation by name
    ly = y + h - legend_h + 30
    lx, lw = x + 22, 300
    n = 60
    for i in range(n):
        v = (i / float(n - 1)) * (2 if signed else 1) - (1 if signed else 0)
        col = colour(v * abs(v) * full if True else 0, full, signed)        # v is on the square-root scale: its value is v*|v|*full
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="16" fill="%s"/>' % (lx + lw * i / float(n), ly, lw / float(n) + 0.6, col or PANEL))
    ticks = [(-1, -full), (-0.5, -full / 4.0), (0, 0), (0.5, full / 4.0), (1, full)] if signed else [(0, 0), (0.25, full / 16.0), (0.5, full / 4.0), (1, full)]
    for k, v in ticks:
        px = lx + lw * ((k + 1) / 2.0 if signed else k)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.5"/>' % (px, ly + 16, px, ly + 22, DIM))
        o.append(T(px, ly + 38, (("%+.2g" % v) if signed and v else "%.2g" % v), 13, DIM, "middle", family=MONO))
    o.append('<rect x="%.1f" y="%.1f" width="10" height="1" fill="%s"/>' % (lx, ly + 58, FAINT))
    o.append(T(lx + 18, ly + 63, "a short line: not touched, or no such part", 14, DIM))
    what, _ = para(lx, ly + 90, ch.get("what", ""), 15, 340, DIM, SANS, most=4, gap=1.3, k=0.5)
    o.append(what)
    c = changes.get(gens[upto].get("id")) or {}
    rel = c.get("rel")
    if isinstance(rel, list):
        top3 = sorted([(abs(v), i) for i, v in enumerate(rel[:np_]) if num(v) and v], reverse=True)[:5]
        if top3:
            o.append(T(x + 400, ly + 10, "MOVED MOST IN THIS GENERATION", 14, YELLOW, weight=700, spacing=2))
            for j, (_, i) in enumerate(top3):
                o.append(T(x + 400, ly + 34 + j * 21, "%s  %s" % (fmt(rel[i], signed), parts[i].get("name", "")[:44]), 15, INK, family=MONO))
    return "".join(o)


# ---- the running timeline -------------------------------------------------------------------------------------------

def timeline(doc, upto, x, y, w, h):
    gens = doc.get("gens") or []
    m = doc.get("measure") or {}
    o = [plate(x, y, w, h)]
    name = (m.get("name") or "the generations, in order")
    o.append(fit(x + 22, y + 32, name.upper(), 14, w - 44, DIM, SANS, k=0.78, least=14, weight=700, spacing=2))
    vals = [g.get("value") for g in gens if num(g.get("value"))]
    gx, gy, gw, gh = x + 84, y + 52, w - 110, h - 104
    xx = lambda i: gx + gw * (i + 0.5) / float(max(1, len(gens)))
    if vals:
        sv = sorted(vals)
        lo, hi = sv[int(0.03 * (len(sv) - 1))], sv[int(math.ceil(0.97 * (len(sv) - 1)))]
        zero = m.get("zero")
        if num(zero):
            lo, hi = min(lo, zero), max(hi, zero)
        pad = (hi - lo) * 0.12 or 1.0
        lo, hi = lo - pad, hi + pad
        yy = lambda v: gy + gh - (clamp(v, lo, hi) - lo) / (hi - lo) * gh
        for v in (lo + (hi - lo) * k / 4.0 for k in range(5)):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1"/>' % (gx, yy(v), gx + gw, yy(v), FAINT))
            o.append(T(gx - 12, yy(v) + 6, fmt(v), 16, DIM, "end", family=MONO))
        if num(zero):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="2"/>' % (gx, yy(zero), gx + gw, yy(zero), DIM))
    for i, g in enumerate(gens[:upto + 1]):
        v, px = g.get("value"), xx(i)
        kept = g.get("kept")
        col = GREEN if kept else INK
        r = 4 if len(gens) > 60 else 6
        if num(v) and vals:
            py = yy(v)
            se = g.get("se")
            if num(se):
                o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.5" stroke-opacity="0.55"/>' % (px, yy(v - se), px, yy(v + se), col))
            if v < lo or v > hi:        # off the chart: an arrow at the edge, never a mark that lies about where it is
                d = -1 if v > hi else 1
                o.append('<path d="M%.1f %.1f l-6 %d h12 Z" fill="%s"/>' % (px, py, 10 * d, col))
            elif kept:
                o.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (px, py, r + 1, col))
            else:
                o.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="%s" stroke-width="2"/>' % (px, py, r, PANEL, col))
        else:
            py = gy + gh + 14
            o.append('<rect x="%.1f" y="%.1f" width="3" height="10" fill="%s"/>' % (px - 1.5, py - 5, col))
        if i == upto:
            o.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="3.5"/>' % (px, py, r + 9, YELLOW))
    n_no = sum(1 for g in gens if not num(g.get("value")))
    foot = "filled green: kept  ·  hollow: not kept" + ("  ·  a tick under the chart: no value was read (%d)" % n_no if n_no else "")
    o.append(T(x + 22, y + h - 14, foot, 15, DIM))
    unit = m.get("unit")
    if unit:
        o.append(T(x + w - 22, y + h - 14, str(unit)[:40], 15, DIM, "end"))
    return "".join(o)


# ---- the slides -----------------------------------------------------------------------------------------------------

def head(doc, right=""):
    o = T(110, 70, ("%s  ·  THE GENERATIONS" % str(doc.get("project", "")).upper()), 22, DIM, weight=700, spacing=6)
    return o + T(W - 110, 70, right, 20, DIM, "end", 600, MONO)


def gen_slide(doc, i, k, of):
    gens = doc["gens"]
    g = gens[i]
    m = doc.get("measure") or {}
    gid = str(g.get("id", ""))
    o = head(doc, "generation %d of %d   ·   slide %d of %d" % (i + 1, len(gens), k, of))
    size = min(96, 1500.0 / max(8, len(gid)) )
    o += T(106, 180, gid, size, INK, weight=600, family=SERIF)
    kept = g.get("kept")
    y = 214
    if kept is not None:
        wd = 150 if kept else 250
        o += '<rect x="110" y="%d" width="%d" height="50" rx="7" fill="%s"/>' % (y, wd, GREEN if kept else FAINT)
        o += T(126, y + 36, "KEPT" if kept else "NOT KEPT", 30, BG if kept else INK, weight=700, spacing=3)
        fx = 110 + wd + 28
    else:
        fx = 110
    facts = []
    if num(g.get("value")):
        zero = m.get("zero")
        facts.append("%s%s" % (fmt(g["value"], signed=num(zero) and zero == 0), (" ± " + fmt(g["se"])) if num(g.get("se")) else ""))
    if num(g.get("z")):
        facts.append("z %+.2f%s" % (g["z"], (" against a bar of %g" % g["bar"]) if num(g.get("bar")) else ""))
    o += fit(fx, y + 36, "   ·   ".join(facts), 28, 910 - fx, YELLOW if kept else INK)
    why, y2 = para(110, 314, g.get("why", ""), 25, 800, GREEN if kept else DIM, SERIF, most=3)
    o += why
    line = [str(g["t"]).replace("T", " ")] if g.get("t") else []
    if g.get("from"):
        line.append("from %s" % str(g["from"])[:48])
    if num(g.get("cost_s")):
        line.append("lane time %s" % ago(g["cost_s"]))
    if num(g.get("wall_s")):
        line.append("%s on the wall" % ago(g["wall_s"]))
    o += fit(110, max(y2, 348) + 8, "   ·   ".join(line), 19, 800, DIM)
    o += timeline(doc, i, 110, 470, 800, 300)
    notes = [n for n in (g.get("notes") or []) if n][:5]
    yy = 812
    for n in notes:
        if yy > 1030:
            break
        s, yy = para(110, yy, n, 21, 800, INK, SERIF, most=2, gap=1.32)
        o += s
        yy += 8
    o += chart(doc, i, 960, 110, 850, 920)
    return page(o)


def sampled(n, most):
    """Which generations get a slide: all of them, or `most` evenly spaced with the first and the last."""
    if n <= most:
        return list(range(n)), ""
    idx = sorted({int(round(k * (n - 1) / float(most - 1))) for k in range(most)})
    return idx, "%d of %d generations have a slide: evenly spaced, the first and the last kept" % (len(idx), n)


def title_slide(doc, how):
    gens = doc.get("gens") or []
    m = doc.get("measure") or {}
    o = head(doc, str(doc.get("at", "")).replace("T", " "))
    o += T(W / 2, 330, str(doc.get("project", "")), 130, INK, "middle", 600, SERIF)
    o += T(W / 2, 410, "its generations, one slide each", 40, YELLOW, "middle")
    s, y = para(260, 520, doc.get("title", ""), 34, 1400, INK, SERIF, most=3)
    o += s
    if m.get("name"):
        s, y = para(260, y + 26, "The measure: %s%s." % (m["name"], (", in %s" % m["unit"]) if m.get("unit") else ""), 26, 1400, DIM, SERIF, most=3)
        o += s
    if m.get("bar"):
        s, y = para(260, y + 14, "The bar: %s" % m["bar"], 22, 1400, DIM, SERIF, most=5)
        o += s
    kept = sum(1 for g in gens if g.get("kept"))
    ts = sorted(str(g["t"]) for g in gens if g.get("t"))
    span = ("  ·  %s to %s" % (ts[0][:10], ts[-1][:10])) if ts else ""
    o += T(W / 2, 1000, "%d generations, %d kept%s" % (len(gens), kept, span), 28, INK, "middle", family=MONO)
    if how:
        o += T(W / 2, 1040, how, 20, YELLOW, "middle")
    return page(o)


def close_slide(doc, how):
    o = head(doc, "what is open, and the films")
    y = 150
    opens = doc.get("open") or []
    if opens:
        o += T(110, y, "WHAT THESE SLIDES DO NOT SAY", 18, YELLOW, weight=700, spacing=4)
        y += 44
        for s_ in opens[:5]:
            s, y = para(110, y, s_, 23, 1700, INK, SERIF, most=3)
            o += s
            y += 10
    films = [f for f in (doc.get("films") or []) if isinstance(f, dict)]
    if films and y < 700:
        y += 16
        o += T(110, y, "ITS FILMS (%d)" % len(films), 18, YELLOW, weight=700, spacing=4)
        y += 36
        for f in films[-6:]:
            if y > 800:
                break
            o += T(110, y, "%-9s %6s   %s" % (f.get("kind", ""), clock(f["seconds"]) if num(f.get("seconds")) else "", str(f.get("title", ""))[:90]), 20, DIM, family=MONO)
            y += 30
    if how:
        o += T(W / 2, 850, how, 20, YELLOW, "middle")
    for i, ln in enumerate(CREDITS):
        o += T(W / 2, 900 + i * 40, ln, 28 if i == 0 else 24, INK if i < 3 else DIM, "middle", 600 if i == 0 else 400)
    return page(o)


def load(project, q):
    p = os.path.join(q, "plan", "lineage", project + ".json")
    doc = json.load(open(p))
    if not isinstance(doc.get("gens"), list):
        doc["gens"] = []
    doc["gens"] = [g for g in doc["gens"] if isinstance(g, dict) and g.get("id") is not None]
    doc.setdefault("project", project)
    return doc


def _png(job):
    svg, png = job
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", png], input=svg.encode(), check=True)
    return png


def slideshow(project, q, most=MAX_SLIDES, hold=HOLD_S):
    doc = load(project, q)
    gens = doc["gens"]
    idx, how = sampled(len(gens), most)
    home = os.path.join(q, "archive", project + "-slideshow")
    if os.path.isdir(home):
        for f in os.listdir(home):
            if f.endswith(".png"):
                os.remove(os.path.join(home, f))
    os.makedirs(home, exist_ok=True)
    of = len(idx) + 2
    jobs = [(title_slide(doc, how), os.path.join(home, "0000.png"))]
    for k, i in enumerate(idx):
        jobs.append((gen_slide(doc, i, k + 2, of), os.path.join(home, "%04d.png" % (k + 1))))
    jobs.append((close_slide(doc, how), os.path.join(home, "%04d.png" % (len(idx) + 1))))
    import multiprocessing
    with multiprocessing.get_context("fork").Pool(4) as pool:
        pngs = pool.map(_png, jobs)
    # The film: every slide held `hold` seconds, the last FADE_S of it a cross-fade into the next. The stills go in at
    # 1/FADE_S a second, each repeated, and FFmpeg's framerate filter blends only where two neighbours differ.
    rate = 1.0 / FADE_S
    reps = [int(round((6.0 if k == 0 else 12.0 if k == len(pngs) - 1 else hold) * rate)) for k in range(len(pngs))]
    tmp = tempfile.mkdtemp(prefix="slides-")
    marks, n = [], 0
    try:
        for k, png in enumerate(pngs):
            marks.append((n / rate, "Title" if k == 0 else "What is open, and the credits" if k == len(pngs) - 1 else str(gens[idx[k - 1]]["id"])))
            for _ in range(reps[k]):
                os.symlink(png, os.path.join(tmp, "s%05d.png" % n))
                n += 1
        out_dir = os.environ.get("ORRERY_OUTPUT") or os.path.join(ROOT, "output")
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, project + "-slideshow.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "%g" % rate, "-i", os.path.join(tmp, "s%05d.png"),
                        "-vf", "framerate=fps=24:interp_start=0:interp_end=255:scene=100,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "slow",
                        "-tune", "stillimage", "-movflags", "+faststart", out + ".part.mp4"], check=True)
        os.replace(out + ".part.mp4", out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    kept = sum(1 for g in gens if g.get("kept"))
    with open(out[:-4] + ".txt", "w") as f:
        f.write("%s: its generations as slides (%d, %d kept)\n\n%s One slide a generation: its verdict, its place on the running timeline, and its row of the colour chart of what it changed "
                "(a column a part; the scale is a square root). %s\n\n%s\n\nMIT licensed: https://treadcore.org  Made by orrery (tools/report/lineage_film.py) on %s.\n" % (
                    doc.get("project"), len(gens), kept, doc.get("title", ""), (how + ".") if how else "Every generation has a slide.",
                    "\n".join("%s %s" % (clock(t), nm) for t, nm in marks), time.strftime("%Y-%m-%d")))
    json.dump({"project": doc.get("project"), "made": time.strftime("%Y-%m-%dT%H:%M"), "from": doc.get("at"), "slides": len(pngs), "generations": len(gens), "shown": len(idx),
               "sampling": how or "every generation", "seconds": n / rate, "film": out, "marks": ["%s %s" % (clock(t), nm) for t, nm in marks]},
              open(os.path.join(home, "summary.json"), "w"), indent=1)
    print("%s: %d slides (%s), %s, %s; stills in %s" % (project, len(pngs), how or "every generation", clock(n / rate), out, home))
    return out


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    cmd = a[0]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    pos = [x for i, x in enumerate(a[1:]) if not x.startswith("--") and a[i] not in ("--max", "--hold")]
    if cmd == "slideshow":
        slideshow(pos[0], pos[1] if len(pos) > 1 else os.environ.get("ORRERY_QUEUE", DEFAULT_QUEUE), int(opt("--max", MAX_SLIDES)), float(opt("--hold", HOLD_S)))
    elif cmd == "still":
        q = pos[3] if len(pos) > 3 else os.environ.get("ORRERY_QUEUE", DEFAULT_QUEUE)
        doc = load(pos[0], q)
        k = pos[1]
        svg = title_slide(doc, "") if k == "title" else close_slide(doc, "") if k == "close" else gen_slide(doc, int(k), int(k) + 2, len(doc["gens"]) + 2)
        _png((svg, pos[2]))
        print(pos[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
