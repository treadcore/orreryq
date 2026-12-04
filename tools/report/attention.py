#!/usr/bin/env python3
"""attention.py QUEUE OUT -- the numbers and figures of *Where the Tank Looks* (docs/attention-lab-report.md).

Reads every milestone of the NEAR home (QUEUE/crucible-world-hybrid-forest-nav-near/milestones: the net cards
netcard.py wrote beside each .bin, and the .bin itself) and writes OUT/data.json and the figures:

    fig-senses.html   M0083's first layer, one bar an input: the norm of the 48 weights that read it, grouped as
                      netcard.py groups the 64 senses; M0025's beside it, the first net with all 64
    fig-drift.html    each group's norm per input, every milestone M0001 to M0083: all seven rise together
    fig-today.html    the net as it runs today: the rules, the 64 senses, 48 and 48, the gate, the two memories
    fig-attend.html   the same step with attention: the senses as tokens, one query from the tank, the latent
    fig-cost.html     multiply-adds a step and floats kept a tank, for each design (computed, not measured)
    fig-worlds.html   one world an episode: 2048 members x 256 episodes, each its own pillboxes and their health

The figures that are diagrams or arithmetic are drawn from the numbers in this file; the two that are data read
the milestones, so a new milestone redraws them.

    python3 tools/report/attention.py ~/code/treadcore/build/queue/grove docs/attention
    python3 tools/report/attention.py --redraw docs/attention
"""
import glob
import html
import importlib.util
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = "crucible-world-hybrid-forest-nav-near"
# netcard.py's groups of the 64 senses: (name, first input, past the last).
GROUPS = [("rays", 0, 24), ("body", 24, 32), ("rules", 32, 35), ("world", 35, 55), ("route", 55, 59), ("arcs", 59, 62), ("memory", 62, 64)]
NH = 48


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def e(s):
    return html.escape(str(s), quote=True)


def columns(path, nin, nh=NH):
    """Each input's first-layer column norm: sqrt of the sum over the 48 hidden units of its weight squared."""
    raw = open(path, "rb").read()
    w = struct.unpack("<%df" % (len(raw) // 4), raw)
    return [math.sqrt(sum(w[j * nin + i] ** 2 for j in range(nh))) for i in range(nin)]


def gather(q):
    d = os.path.join(q, HOME, "milestones")
    D = {"home": HOME, "milestones": []}
    for p in sorted(glob.glob(os.path.join(d, "M*.card.json"))):
        c = json.load(open(p))
        nin = c["shape"]["inputs"]
        per = {}
        for g, a, b in GROUPS:
            if b <= nin and g in (c.get("senses") or {}):
                per[g] = round(c["senses"][g] / math.sqrt(b - a), 2)      # the group's norm per input
        D["milestones"].append({"id": c["id"][:5], "made": c["made"], "nin": nin, "weights": c["shape"]["weights"],
                                "carried": bool(c.get("carried")), "per": per})
    for mid in ("M0025", "M0083"):
        b = glob.glob(os.path.join(d, mid + "-*.bin"))[0]
        nin = next(m["nin"] for m in D["milestones"] if m["id"] == mid)
        D[mid] = [round(v, 2) for v in columns(b, nin)]
    return D


# ---- the figures -------------------------------------------------------------------------------------------------
# The house's chart style (placement_fleet.STYLE, house.DIAG): slots 1 to 4 in their fixed order. Seven groups are
# more than four hues, so a group is named by its place and its label, never by a colour of its own.

def fig_senses(D, pf, hm):
    """64 bars, one an input: M0083's column norm (blue), M0025's as a grey bar behind it; the groups bracketed."""
    W, L, R, T, PH = 900, 48, 12, 30, 230
    a, b = D["M0083"], D["M0025"]
    top = 150.0
    gap = 10
    n = len(a)
    bw = (W - L - R - gap * (len(GROUPS) - 1)) / n
    sy = lambda v: T + PH - PH * min(v, top) / top
    o = []
    for v in (0, 50, 100, 150):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (L, sy(v), W - R, sy(v), "zero" if v == 0 else "grid"))
        o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%d</text>' % (L - 8, sy(v) + 4, v))
    x = L
    for gi, (g, lo, hi) in enumerate(GROUPS):
        x0 = x
        for i in range(lo, hi):
            tip = "input %d, %s %d: %.0f at M0083, %.0f at M0025" % (i, g, i - lo, a[i], b[i])
            o.append('<g class="mk"><title>%s</title>' % e(tip))
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" class="bar-same"/>' % (x + 1, sy(b[i]), bw - 2, max(sy(0) - sy(b[i]), 0.5)))
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" style="fill:var(--s1)"/>' % (x + bw * 0.25, sy(a[i]), bw * 0.5, max(sy(0) - sy(a[i]), 0.5)))
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" class="hit"/></g>' % (x, T, bw, PH))
            x += bw
        o.append('<path d="M%.1f,%d L%.1f,%d L%.1f,%d L%.1f,%d" style="fill:none;stroke:var(--dim);stroke-width:1"/>' % (x0 + 1, T + PH + 8, x0 + 1, T + PH + 13, x - 1, T + PH + 13, x - 1, T + PH + 8))
        o.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">%s</text>' % ((x0 + x) / 2, T + PH + 30, e(g)))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d</text>' % ((x0 + x) / 2, T + PH + 45, hi - lo))
        x += gap
    o.append('<text x="%d" y="16" class="lab">the norm of the 48 first-layer weights that read each input</text>' % L)
    H = T + PH + 52
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Each of the 64 inputs: the norm of the first-layer weights that read it, M0083 and M0025">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s1)", "M0083, 30 November (the newest milestone)"), ("var(--same)", "M0025, 7 November (the first with all 64)")])
    return hm.frame(pf, svg, key)


def fig_drift(D, pf, hm):
    """Seven small panels, one scale: each group's norm per input at every milestone, against the day it was made."""
    ms = D["milestones"]
    import datetime as dt
    day = lambda s: dt.datetime.fromisoformat(s[:19])
    t0, t1 = min(day(m["made"]) for m in ms), max(day(m["made"]) for m in ms)
    span = (t1 - t0).total_seconds()
    PW, PH, L, T, GX, GY, COLS = 200, 110, 34, 28, 26, 46, 4
    top = 130.0
    o = []
    for k, (g, lo, hi) in enumerate(GROUPS):
        cx, cy = (k % COLS) * (PW + GX), (k // COLS) * (PH + GY)
        sx = lambda t, cx=cx: cx + L + (PW - L - 6) * (day(t) - t0).total_seconds() / span
        sy = lambda v, cy=cy: cy + T + PH - PH * v / top
        o.append('<text x="%d" y="%d" class="lab">%s, %d input%s</text>' % (cx + L, cy + 16, e(g), hi - lo, "" if hi - lo == 1 else "s"))
        for v in (0, 50, 100):
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (cx + L, sy(v), cx + PW - 6, sy(v), "zero" if v == 0 else "grid"))
            o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%d</text>' % (cx + L - 6, sy(v) + 4, v))
        first, last = min(m["made"] for m in ms), max(m["made"] for m in ms)
        for lab, t in (("30 Oct", first), ("30 Nov", last)):
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="%s">%s</text>' % (sx(t), cy + T + PH + 15, "start" if lab == "30 Oct" else "end", lab))
        pts = sorted(((m, m["per"][g]) for m in ms if g in m["per"]), key=lambda p: p[0]["made"])
        if pts:
            o.append('<polyline points="%s" class="ln" style="stroke:var(--s1)"/>' % " ".join("%.1f,%.1f" % (sx(m["made"]), sy(v)) for m, v in pts))
            for m, v in pts:
                o.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="7" class="hit"/></g>' % (
                    e("%s (%s): %s %.0f a input" % (m["id"], m["made"][:10], g, v)), sx(m["made"]), sy(v)))
            m, v = pts[-1]
            o.append('<circle cx="%.1f" cy="%.1f" r="4" class="pt" style="fill:var(--s1)"/>' % (sx(m["made"]), sy(v)))
            o.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="end">%.0f</text>' % (sx(m["made"]) - 6, sy(v) - 6, v))
    W = COLS * (PW + GX)
    H = 2 * (PH + GY) + 4
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Each sense group\'s first-layer norm per input over every milestone">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_worlds(D, pf, hm):
    """Left, the generation as crucible plays it: a block a member, a thread a duel, each its own Arena. Right, the
    film: one set of pillboxes, the followed run's, under every ghost; and the film as it should be drawn."""
    W, H = 900, 380
    o = [hm.DEFS]
    o.append('<text x="20" y="22" class="lab">as crucible plays a generation: play&lt;&lt;&lt;2048, 256&gt;&gt;&gt;</text>')
    # Eight members, eight duels each, each a small world with its own pillboxes; the health of each differs.
    import random
    rnd = random.Random(7)
    cw, chh, gx, gy, x0, y0 = 40, 30, 6, 6, 20, 40
    for m in range(6):
        for d in range(8):
            x, y = x0 + d * (cw + gx), y0 + m * (chh + gy)
            o.append('<g class="mk"><title>%s</title>' % e("member %d, duel %d: its own Arena, its own four pillboxes and their health" % (m, d)))
            o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="4" class="box"/>' % (x, y, cw, chh))
            for k in range(4):
                hp = rnd.random()
                px, py = x + 7 + (k % 2) * 20, y + 8 + (k // 2) * 13
                o.append('<rect x="%d" y="%d" width="6" height="6" rx="1" style="fill:var(--dim)"/>' % (px, py - 3))
                o.append('<rect x="%d" y="%d" width="12" height="3" rx="1" style="fill:var(--same)"/>' % (px - 3, py + 5))
                o.append('<rect x="%d" y="%d" width="%.1f" height="3" rx="1" style="fill:var(--s1)"/>' % (px - 3, py + 5, 12 * hp))
            o.append('</g>')
    for i, l in enumerate(("a row a member (one block), a box a run (one thread):",
                           "256 runs a member, each its own world (crucible.cu 2433)",
                           "2,048 members: 524,288 worlds a generation, none sharing",
                           "a pillbox, a crate or a health",
                           "inside a world, by design: the learner and its foe or",
                           "guard contest the same pillboxes")):
        o.append('<text x="20" y="%d" class="t-s">%s</text>' % (264 + 17 * i, e(l)))
    # The film: one pillbox set, the followed run's, under the ghosts.
    bx = 470
    o.append('<text x="%d" y="22" class="lab">as the films draw it (montage.py, gen_trial.py)</text>' % bx)
    o.append(hm.box(bx, 40, 200, 150, "Today", []))
    o.append(hm.box(bx + 220, 40, 200, 150, "Each its own", [], "box-on"))
    for k, (dx, dy) in enumerate(((60, 95), (140, 95), (60, 150), (140, 150))):
        o.append('<rect x="%d" y="%d" width="12" height="12" rx="2" style="fill:var(--dim)"/>' % (bx + dx - 6, 40 + dy - 30 - 6))
        o.append('<rect x="%d" y="%d" width="30" height="4" rx="1" style="fill:var(--s1)"/>' % (bx + dx - 15, 40 + dy - 30 + 10))
        o.append('<rect x="%d" y="%d" width="12" height="12" rx="2" style="fill:var(--dim)"/>' % (bx + 220 + dx - 6, 40 + dy - 30 - 6))
        for r in range(4):
            hp = rnd.random()
            o.append('<rect x="%d" y="%d" width="30" height="3" rx="1" style="fill:var(--same)"/>' % (bx + 220 + dx - 15, 40 + dy - 30 + 9 + 4 * r))
            o.append('<rect x="%d" y="%d" width="%.1f" height="3" rx="1" style="fill:var(--s1)"/>' % (bx + 220 + dx - 15, 40 + dy - 30 + 9 + 4 * r, 30 * hp))
    o.append('<text x="%d" y="210" class="t-s">one health bar a pillbox: the followed</text>' % bx)
    o.append('<text x="%d" y="226" class="t-s">run\'s; a ghost\'s shells change nothing</text>' % bx)
    o.append('<text x="%d" y="210" class="t-s">a bar a universe under each pillbox,</text>' % (bx + 220))
    o.append('<text x="%d" y="226" class="t-s">or a grid of small worlds, one a run</text>' % (bx + 220))
    o.append(hm.box(bx, 250, 420, 92, "Why it looks shared", [
        "montage.py 31: \"The pillboxes are the followed duel's.\"",
        "gen_trial.py: a crate or a pellet goes when the followed",
        "generation takes it, from under every ghost at once"], "box-warn"))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Each duel its own world in crucible; one pillbox set in the films">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


# ---- the arithmetic of each design -------------------------------------------------------------------------------
# Counted from the shapes, not timed. A multiply-add is one; the softmax's exponentials and the rotations are
# counted as multiply-adds too (a rotation of a pair is four), which flatters none of them.
#
# The tokens, from crucible's 71 inputs (NEAR build, crucible.cu 918-1001, 1219-1288):
TOKENS = [("ray", 12, 3),        # in[2r] the wall's nearness, in[2r+1] the enemy on that ray, in[35+r] a pillbox on it
          ("whisker", 5, 1),     # in[64..68]: the clear share of 4 tiles at -90, -45, 0, +45, +90 degrees
          ("arc", 3, 1),         # in[59..61]: the share of 1.5 s it can drive left, straight, right
          ("enemy", 1, 4),       # in[27..30]: its health, sin and cos of its bearing, its shell's nearness
          ("pillbox", 1, 6),     # in[47..52]: sin, cos, nearness, its reload, its health, "it has you"
          ("waypoint", 1, 6)]    # in[55..58, 69, 70]: sin, cos, the route's length, walled off, the bend, its distance
SELF = 11                        # in[24..26, 31..34, 53, 54, 62, 63]: speed, armour, ready, 1, the rules' three, shells,
                                 # reload, the two memories: the query's source
NIN, NH, NOUT, DC, HEADS, MEM = 71, 48, 6, 8, 4, 8
BUDGET = 6144                    # two nets in 48 KB of shared memory (crucible.cu 173): 6,144 floats each


def costs():
    n_tok = sum(n for _, n, _ in TOKENS)
    feats = sum(n * f for _, n, f in TOKENS)               # the features of every token, a step
    ftypes = sum(f for _, _, f in TOKENS)                  # one projection a type, shared by its tokens
    mlp_w = NIN * NH + NH + NH * NH + NH + NH * NOUT + NOUT
    mlp_m = NIN * NH + NH * NH + NH * NOUT
    tail_w = (SELF + HEADS * DC) * NH + NH + NH * NH + NH + NH * NOUT + NOUT
    tail_m = (SELF + HEADS * DC) * NH + NH * NH + NH * NOUT
    att = HEADS * (n_tok + MEM) * (DC * 2 + 1)             # scores, reads and exponentials over the senses and the past
    out = []
    out.append({"key": "mlp", "name": "today: the MLP, 71 senses in fixed slots", "weights": mlp_w, "madds": mlp_m, "cache": 2,
                "note": "the two memories, 2 floats"})
    # Multi-head: a key and a value projection a head and a type; an output matrix over the heads.
    w = 2 * HEADS * ftypes * DC + HEADS * SELF * DC + (HEADS * DC) ** 2 + tail_w
    m = 2 * HEADS * feats * DC + HEADS * SELF * DC + att + (HEADS * DC) ** 2 + tail_m
    out.append({"key": "mha", "name": "multi-head attention", "weights": w, "madds": m, "cache": 2 * HEADS * DC * MEM,
                "note": "keys and values a head, 8 past summaries"})
    # Multi-query: one key and one value projection for all heads.
    w = 2 * ftypes * DC + HEADS * SELF * DC + (HEADS * DC) ** 2 + tail_w
    m = 2 * feats * DC + HEADS * SELF * DC + att + (HEADS * DC) ** 2 + tail_m
    out.append({"key": "mqa", "name": "multi-query attention", "weights": w, "madds": m, "cache": 2 * DC * MEM,
                "note": "one key and one value for all heads"})
    # Latent, absorbed (DeepSeek's MLA as a tank needs it): one latent a token, the keys' up-projection folded into
    # each head's query and the values' into the first layer's columns; a rotation by each token's bearing.
    # Its normalised keys and queries (a length a token and a head) and the memory's own kind are counted in.
    w = ftypes * DC + (len(TOKENS) + 1) * DC + HEADS * (SELF * DC + DC) + HEADS + tail_w
    m = feats * DC + n_tok * DC * 2 + HEADS * SELF * DC + att + (n_tok + MEM + HEADS) * DC + tail_m
    out.append({"key": "mla", "name": "latent attention, absorbed (proposed)", "weights": w, "madds": m, "cache": DC * MEM,
                "note": "one 8-float latent a past summary"})
    for r in out:
        r["fits"] = r["weights"] <= BUDGET
    return {"tokens": n_tok, "features": feats, "budget": BUDGET, "designs": out}


def fig_today(D, pf, hm):
    """The net as crucible runs it each step of 0.1 s (NEAR build): the senses, two layers, the gate and the loops."""
    W, H = 900, 470
    o = [hm.DEFS]
    o.append(hm.box(20, 20, 250, 250, "71 senses, fixed slots", [
        "0-23    12 rays: wall, enemy",
        "24-31   own state, the enemy",
        "32-34   the rules' turn,",
        "        throttle, fire",
        "35-46   12 pillbox rays",
        "47-54   the nearest pillbox,",
        "        own shells, reload",
        "55-61   route, three arcs",
        "62-63   the two memories",
        "64-70   NEAR: whiskers, bend"], mono=tuple(range(10))))
    o.append(hm.box(330, 70, 150, 92, "48, tanh", ["71 x 48 + 48 weights", "97.5% at +-1 (M0083)"]))
    o.append(hm.box(330, 190, 150, 92, "48, tanh", ["48 x 48 + 48", "98.5% at +-1"]))
    o.append(hm.box(540, 20, 340, 120, "6 out, tanh", [
        "0-2  corrections to the rules' turn,",
        "     throttle and fire",
        "3    the gate: open when > 0",
        "4-5  memory, read back next step"], mono=(0, 1, 2, 3)))
    o.append(hm.box(540, 170, 340, 100, "The action", ["gate open: clamp(rules + correction)", "gate shut: the rules alone", "(open 42% of P4's steps, M0083)"], "box-on"))
    o.append('<path d="M270,116 L328,116" class="arr"/>')
    o.append('<path d="M405,162 L405,188" class="arr"/>')
    o.append('<path d="M480,236 C510,236 510,80 538,80" class="arr"/>')
    o.append('<path d="M710,140 L710,168" class="arr-on"/>')
    o.append(hm.box(20, 310, 860, 140, "The loops around it, each step", [
        "memory     out[4..5] -> in[62..63] next step: two floats, at +-1 in 98.6% of steps, so 2 bits, 4 states",
        "rules      the errand steers along the route to its goal; they answer first, the net corrects (in[32..34])",
        "watchdog   ANTI_SPIN: 1.5 s of a net-made spin on the spot shuts the gate 2 s",
        "READY      low before a standing pillbox and out of a fight: the route's goal becomes the depot",
        "route      breadth-first on a 32x32 grid, every 3 steps (arcs, whiskers); the waypoint every step"],
        "box-warn", mono=(0, 1, 2, 3, 4)))
    o.append('<path d="M140,308 L140,272" class="arr"/>')
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Today\'s net: 71 senses, two layers of 48, six outputs, the gate, and the loops around it">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_attend(D, pf, hm):
    """The proposed net: the senses as 23 tokens and an 8-float latent each, one query a head from the tank itself."""
    W, H = 900, 520
    o = [hm.DEFS]
    o.append(hm.box(20, 20, 240, 230, "31 tokens a step", [
        "12  rays: wall, enemy, pillbox",
        " 5  whiskers (NEAR)",
        " 3  arcs: left, straight, right",
        " 1  the enemy",
        " 1  the nearest pillbox",
        " 1  the waypoint",
        " 8  past summaries (memory)",
        "each with its bearing theta"], mono=tuple(range(7))))
    o.append(hm.box(320, 20, 250, 110, "A latent a token", ["c_j = P_type x_j + e_type  (8 floats)", "one projection a kind, shared", "by every token of that kind", "then turned by its bearing: R(theta_j) c_j"], mono=(0,)))
    o.append(hm.box(320, 160, 250, 90, "The tank's own query", ["s: 11 values (armour, shells,", "the rules, the memories)", "q_h = A_h s, a head (4 heads)"], mono=(2,)))
    o.append(hm.box(630, 20, 250, 230, "Each head looks", [
        "a_hj = softmax_j(t_h cos(q_h, c_j))",
        "z_h  = sum_j a_hj c_j",
        "",
        "the keys' up-projection is in A_h,",
        "the values' in the first layer:",
        "DeepSeek's absorption; nothing is",
        "multiplied twice a step",
        "t_h: a temperature gene a head"], "box-on", mono=(0, 1)))
    o.append('<path d="M260,75 L318,75" class="arr"/>')
    o.append('<path d="M570,75 L628,75" class="arr"/>')
    o.append('<path d="M570,205 L628,205" class="arr"/>')
    o.append(hm.box(320, 290, 250, 92, "The same tail as today", ["[s, z_1..z_4]: 43 -> 48 -> 48 -> 6", "turn, throttle, fire, the gate,", "two memories"]))
    o.append('<path d="M680,250 C680,300 620,336 572,336" class="arr"/>')
    o.append('<path d="M800,250 L800,288" class="arr"/>')
    o.append('<text x="808" y="274" class="t-s">push</text>')
    o.append('<text x="600" y="284" class="t-s" text-anchor="middle">z_1..z_4</text>')
    o.append(hm.box(630, 290, 250, 92, "The cache (memory)", ["every 0.5 s, the mean of z_h", "pushed into 8 slots: 4 s of past,", "64 floats a tank"]))
    o.append('<path d="M755,382 L755,398 L140,398 L140,252" class="arr"/>')
    o.append('<text x="150" y="392" class="t-s">read back as 8 tokens, each turned by its age</text>')
    o.append(hm.box(20, 410, 860, 92, "What changes", [
        "a ray's lesson is every ray's: one projection reads all twelve; the order of the tokens does not matter",
        "where it looks moves each step with what it sees (the weights a_hj come from the data, not the genes)",
        "a new sense is a new token kind: 4 features cost 40 weights, not 4 x 48 = 192"], "box-ok"))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The proposed net: tokens, one latent each, a query from the tank, four heads, the same tail">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_cost(D, pf, hm):
    """Three panels, each its own scale: weights against the 48 KB budget, multiply-adds a step, floats kept a tank."""
    ds = D["costs"]["designs"]
    budget = D["costs"]["budget"]
    names = {"mlp": "today: the MLP", "mha": "multi-head", "mqa": "multi-query", "mla": "latent, absorbed"}
    panels = [("weights", "weights (two nets must fit 6,144 each)", 9000, budget),
              ("madds", "multiply-adds a step", 12000, None),
              ("cache", "floats kept a tank", 600, None)]
    PW, L, RH, T = 290, 112, 30, 34
    o = []
    for k, (key, title, top, line) in enumerate(panels):
        x0 = k * (PW + 16)
        sx = lambda v, x0=x0: x0 + L + (PW - L - 44) * v / top
        o.append('<text x="%d" y="16" class="lab">%s</text>' % (x0, e(title)))
        for i, d in enumerate(ds):
            y = T + RH * i
            o.append('<text x="%d" y="%d" text-anchor="end">%s</text>' % (x0 + L - 8, y + 13, e(names[d["key"]])))
            v = d[key]
            # A design keeps its colour in every panel: the one that does not fit is marked so in all three.
            col = "var(--s2)" if not d["fits"] else ("var(--same)" if d["key"] == "mlp" else "var(--s1)")
            o.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%.1f" height="16" rx="3" style="fill:%s"/>' % (
                e("%s: %s %s" % (d["name"], format(v, ","), title.split(" (")[0])), x0 + L, y + 1, max(sx(v) - x0 - L, 1.5), col))
            o.append('<rect x="%d" y="%d" width="%d" height="%d" class="hit"/></g>' % (x0 + L, y - 3, PW - L - 10, RH))
            o.append('<text x="%.1f" y="%d" class="tick">%s</text>' % (max(sx(v), sx(line) if line else 0) + 5, y + 13, format(v, ",")))
        if line:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.5;stroke-dasharray:4 3"/>' % (sx(line), T - 6, sx(line), T + RH * len(ds) - 6))
    W = 3 * PW + 32
    H = T + RH * len(ds) + 6
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Each design: weights, multiply-adds a step, floats kept a tank">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--same)", "today"), ("var(--s1)", "fits two nets in 48 KB"), ("var(--s2)", "does not fit"), ("var(--ink)", "the budget, 6,144 weights")])
    return hm.frame(pf, svg, key)


FIGS = (("fig-senses", fig_senses), ("fig-drift", fig_drift), ("fig-today", fig_today), ("fig-attend", fig_attend),
        ("fig-cost", fig_cost), ("fig-worlds", fig_worlds))


def draw(D, out):
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    for name, f in FIGS:
        open(os.path.join(out, name + ".html"), "w").write(f(D, pf, hm))


def main(a):
    if len(a) == 2 and a[0] == "--redraw":
        draw(json.load(open(os.path.join(a[1], "data.json"))), a[1])
        return
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    os.makedirs(a[1], exist_ok=True)
    D = gather(os.path.expanduser(a[0]))
    D["costs"] = costs()
    json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
    draw(D, a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
