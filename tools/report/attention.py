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

The second edition (Paul, the same day: "more details. more graphs. describe the raining [training] ... add high
level overviews ... Describe how we can add implimentation. Start a plan about its implmentation gantt chart") adds:

    fig-goal.html     the whole picture: the game, the brain, the trainer, the judges; lock, look, worlds
    fig-loop.html     one generation as a loop, and the hall of fame, the segment and the election round it
    fig-growth.html   five weeks of training from every home's growth.tsv: pay, yardstick, pillboxes, seconds
    fig-ladder.html   the world ladder, a step a milestone, by island
    fig-elect.html    every election by its head-to-head margin; why the candidates since M0083 were refused
    fig-switch.html   trial 0028's twelve generations through their own weights: units at +-1, the sums' spread
    fig-look.html     a sketch of four heads over 31 tokens (not a measurement: ATTEND is not built)
    fig-perm.html     E3 in a picture: the ray slots turned, mirrored, shuffled
    fig-code.html     where ATTEND is built, file by file
    fig-smem.html     the shared memory of each pairing of learner and opponent, against 48 KB
    fig-gantt.html    the plan (PLAN, scheduled by `schedule`), which also prints Table XIII (--plan-table)

The figures that are diagrams or arithmetic are drawn from the numbers in this file; the ones that are data read
the queue (the milestones, growth.tsv, elect.tsv, events.jsonl, trial 0028), so a new reading redraws them. A
redraw keeps the queue's data and takes this file's plan and costs afresh.

    python3 tools/report/attention.py ~/code/treadcore/build/queue/grove docs/attention
    python3 tools/report/attention.py --redraw docs/attention
    python3 tools/report/attention.py --plan-table docs/attention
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
        mv = c.get("moved") or {}
        moved = {g: round(mv[g] / math.sqrt((b - a) * NH), 3) for g, a, b in GROUPS if b <= nin and g in mv}
        D["milestones"].append({"id": c["id"][:5], "made": c["made"], "nin": nin, "weights": c["shape"]["weights"],
                                "carried": bool(c.get("carried")), "per": per, "island": c.get("island"),
                                "generation": c.get("generation"), "moved": moved})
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


# ---- the second edition: the training, read from the queue's own tables ---------------------------------------------
# Paul, 4 December, after the first edition: "more details. more graphs. describe the raining [training]. the last
# report was not enough. add high level overviews. add more ELI5 description and overall goal. Describe how we can
# add implimentation. Start a plan about its implmentation gantt chart." What follows reads five weeks of training
# from the files the planner already keeps (each home's growth.tsv and elect.tsv, the queue's events), recomputes
# the hidden layers of trial 0028's twelve generations, and draws the plan from one list, so the chart and the
# table cannot disagree.

HOMES = [("crucible", "duel"), ("crucible-hybrid", "hybrid"), ("crucible-world-hybrid", "world"),
         ("crucible-world-hybrid-forest", "forest"), ("crucible-world-hybrid-forest-nav", "maze"), (HOME, "NEAR")]
ISLANDS = ("boburner-cuda", "calber-cuda", "whitewolf-cuda")       # slots 1 to 3, in this order, in every figure
ISLE_COL = {"boburner-cuda": "var(--s1)", "calber-cuda": "var(--s2)", "whitewolf-cuda": "var(--s3)"}
TRIAL = "0028"                                                     # the maze home's twelve generations on P4


def num(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def tsv_rows(p):
    with open(p) as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            v = line.rstrip("\n").split("\t")
            if len(v) == len(head):
                yield dict(zip(head, v))


def epoch(s):
    import datetime as dt
    return dt.datetime.fromisoformat(s[:19]).timestamp()


def iso(t):
    import datetime as dt
    return dt.datetime.fromtimestamp(t).isoformat(timespec="minutes")


def gather_training(q):
    """Each home's segments, one point an island a day (the median of its segments that day, at their mean time);
    each segment's seconds a generation from the queue's events (its wall time over its generations, so the
    yardstick and the gauntlet it plays at the end are in it); the generations each island played in each home;
    every election of the forest, maze and NEAR homes, with the floors each refused candidate fell under."""
    import re
    import statistics as st
    secs = {}
    with open(os.path.join(q, "events.jsonl")) as f:
        for line in f:
            if '"done"' in line and "-cuda-" in line:
                ev = json.loads(line)
                if ev.get("event") == "done" and ev.get("seconds"):
                    secs[ev["job"]] = float(ev["seconds"])
    days, homes, gens = {}, [], {}
    for hi, (h, short) in enumerate(HOMES):
        p = os.path.join(q, h, "growth.tsv")
        if not os.path.exists(p):
            continue
        ts = []
        for r in tsv_rows(p):
            isl = r["island"]
            if isl not in ISLANDS:
                continue
            t = epoch(r["time"])
            ts.append(t)
            g = num(r.get("gens")) or 100.0
            gens.setdefault(short, {}).setdefault(isl, 0)
            gens[short][isl] += g
            d = days.setdefault((hi, isl, r["time"][:10]), {"t": [], "mean": [], "yard": [], "pill": [], "spg": []})
            d["t"].append(t)
            for key, col in (("mean", "mean"), ("yard", "yard"), ("pill", "pill_taken")):
                v = num(r.get(col))
                if v is not None:
                    d[key].append(v)
            s = secs.get(r["job"])
            if s and g:
                d["spg"].append(s / g)
        homes.append({"home": h, "short": short, "from": iso(min(ts)), "to": iso(max(ts)), "segments": len(ts)})
    med = lambda v: round(st.median(v), 4) if v else None
    pts = [{"home": hi, "island": isl, "t": iso(sum(d["t"]) / len(d["t"])), "segments": len(d["t"]),
            "mean": med(d["mean"]), "yard": med(d["yard"]), "pill": med(d["pill"]), "spg": med(d["spg"])}
           for (hi, isl, _), d in sorted(days.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2]))]
    floor_re = re.compile(r"\b([A-Z]\d) [^;]*? ([0-9.]+) < ([0-9.]+)")
    el = []
    for hi, (h, short) in enumerate(HOMES):
        p = os.path.join(q, h, "elect.tsv")
        if not os.path.exists(p) or hi < 3:
            continue
        for r in tsv_rows(p):
            if r["island"] not in ISLANDS:
                continue
            res = r["result"]
            fl = floor_re.findall(res.split("under its floors:", 1)[1]) if "under its floors:" in res else []
            el.append({"t": r["time"][:16], "island": r["island"], "home": short, "gen": int(r["gen"]),
                       "zg": num(r["zg"]), "zy": num(r["zy"]), "bar": num(r["bar"]), "se": num(r["margin_se"]),
                       "made": res.startswith("milestone"), "floors": [f[0] for f in fl],
                       "against": r["against"][:5], "share": num(r.get("champion_share"))})
    return {"homes": homes, "points": pts, "gens": gens, "elections": el}


def trace_stats(q):
    """Trial 0028's twelve generations on P4 (the siege, 8 runs each), recomputed through each net's own weights at
    every fifth step: the share of each hidden layer's units beyond +-0.99, the sums before the first tanh in bins,
    how often the gate is open; and on M0083's first run, every step, how many first-layer units change sign."""
    import statistics as st
    mt = load_mod("montage", os.path.join(HERE, "..", "montage.py"))
    w = os.path.join(q, "archive", "trials", TRIAL)
    info = json.load(open(os.path.join(w, "trial.json")))
    tr = mt.Trace(os.path.join(w, "t-p4-the-siege.bin"))
    edges = [0, 1, math.atanh(0.99), 5, 10, 20, 50, 100, 200, float("inf")]
    out = {"trial": TRIAL, "map": "p4-the-siege", "runs": tr.nd, "edges": [round(x, 2) for x in edges[:-1]], "gens": []}
    for c, g in enumerate(info["gens"]):
        net = mt.Net(g["bin"], tr.nin, NH, tr.nout)
        n = s1 = s2 = gate = 0
        hist = [0] * (len(edges) - 1)
        us = []
        for d in range(tr.nd):
            for t in range(0, tr.champs[c]["lasted"][d], 5):
                x, _ = tr.mind(c, d, t)
                u1 = [b + sum(a * v for a, v in zip(r, x)) for r, b in zip(net.w1, net.b1)]
                h1 = [math.tanh(v) for v in u1]
                h2 = [math.tanh(b + sum(a * v for a, v in zip(r, h1))) for r, b in zip(net.w2, net.b2)]
                y = math.tanh(net.b3[3] + sum(a * v for a, v in zip(net.w3[3], h2)))
                n += 1
                s1 += sum(abs(v) > 0.99 for v in h1)
                s2 += sum(abs(v) > 0.99 for v in h2)
                gate += y > 0
                for v in u1:
                    a = abs(v)
                    us.append(a)
                    hist[next(k for k in range(len(edges) - 1) if a < edges[k + 1])] += 1
        out["gens"].append({"id": g["id"][:5], "made": g["made"], "steps": n, "sat1": round(s1 / n / NH, 4),
                            "sat2": round(s2 / n / NH, 4), "median_u": round(st.median(us), 1),
                            "gate": round(gate / n, 3), "hist": [round(v / (n * NH), 4) for v in hist]})
    c = len(info["gens"]) - 1
    net = mt.Net(info["gens"][c]["bin"], tr.nin, NH, tr.nout)
    prev, flips, k = None, 0, 0
    for t in range(tr.champs[c]["lasted"][0]):
        x, _ = tr.mind(c, 0, t)
        sg = [b + sum(a * v for a, v in zip(r, x)) > 0 for r, b in zip(net.w1, net.b1)]
        if prev is not None:
            flips += sum(p != s for p, s in zip(prev, sg))
            k += 1
        prev = sg
    out["flips"] = round(flips / max(k, 1), 2)
    out["flip_steps"] = k
    # A raster for the diagrams: the first layer at every step of run 0, M0020's and M0083's first 120 steps; and
    # M0083's two memories' sign patterns over every step of every run.
    out["raster"] = {}
    for c in (0, len(info["gens"]) - 1):
        net = mt.Net(info["gens"][c]["bin"], tr.nin, NH, tr.nout)
        rows = []
        for t in range(min(120, tr.champs[c]["lasted"][0])):
            x, _ = tr.mind(c, 0, t)
            rows.append([round(math.tanh(b + sum(a * v for a, v in zip(r, x))), 2) for r, b in zip(net.w1, net.b1)])
        out["raster"][info["gens"][c]["id"][:5]] = rows
    c = len(info["gens"]) - 1
    pats, sat, n = {"--": 0, "-+": 0, "+-": 0, "++": 0}, 0, 0
    for d in range(tr.nd):
        for t in range(tr.champs[c]["lasted"][d]):
            x, _ = tr.mind(c, d, t)
            pats[("+" if x[62] > 0 else "-") + ("+" if x[63] > 0 else "-")] += 1
            sat += abs(x[62]) > 0.99 and abs(x[63]) > 0.99
            n += 1
    out["memory"] = {"patterns": pats, "saturated": round(sat / n, 4), "steps": n}
    return out


# ---- the plan (Section XIV) as data: the Gantt chart and the table are drawn from this one list ------------------
# A task starts when the last of what it needs is done and its worker is free. The builder (Claude, each change a
# pull request Paul merges) does one thing at a time; the bench (one island, between segments, never during one) does
# one thing at a time; the islands' homes run beside both. A decision of Paul's takes no time, and the chart shows it
# on the first day it can be made. Days are calendar days and estimates, written before any of it is built.
PLAN_START = "2026-12-07"
WHO = {"done": ("done: written and tested", "var(--same)"), "paul": ("Paul decides", "var(--ink)"), "build": ("built (a pull request)", "var(--s1)"),
       "bench": ("the bench: one island between segments", "var(--s3)"), "island": ("an island's home trains", "var(--s4)"),
       "after": ("only if ATTEND wins the trial", "var(--s2)")}
PLAN = [
    # id, phase, short (the chart), task (the table), who, days, needs, done when
    ('D1', 'Decide', 'anchor M0083, challenger calber 4348 (done)', 'M0083 the anchor and calber 4348 the challenger, or others', 'done', 0, (), 'Paul, 4 December: M0083 + calber 4348'),
    ('D2', 'Decide', 'the 71 senses locked; the compass (done)', "the 71 senses locked as they are, and whether inputs 27-29 (the enemy's compass, unseen) stay", 'done', 0, (), 'Paul, 4 December: lock as is; test the compass'),
    ('D3', 'Decide', 'brain-3: crucible.cu pinned (done)', 'brain-3: a version change that pins crucible.cu for the islands', 'done', 0, (), 'Paul, 4 December: pin it'),
    ('D4', 'Decide', 'ranges: E2, temperature, shrink (done)', "the ranges for E2's variations and the new genes (temperature, shrink)", 'done', 0, (), 'Paul, 4 December: temperatures 1 to 16 from 4; E2 moderate'),
    ('D5', 'Decide', 'one island for ATTEND (done)', 'one island for ATTEND for two weeks: a third of GPU training', 'done', 0, (), 'Paul, 4 December: boburner'),
    ('L1', 'Lock', 'register M0083 and 4348 (done)', 'register M0083 and calber 4348 as TCNET2 files: a hash, the card, an entry in tools/nets.py (which learns M00xx)', 'done', 0, ('D1',), 'done 4 December: the vault holds both, weights sha e51b1df9edd0 and be09dbdeca9a'),
    ("L2", "Lock", "SENSES-71 into SPEC-BRAIN-2", "the table of the 71 senses into treadcore's SPEC-BRAIN-2 as SENSES-71, in a pull request", "build", 1, ("D2",), "the PR merged"),
    ('L3', 'Lock', 'brain-3: a segment ships a pinned source (done)', 'brain-3: a segment ships the crucible.cu of its version, by hash, not the live file', 'done', 0, ('D3',), 'done 4 December: plan.json pins brain-3 (crucible.cu 80c8dfa6b2f8); the keeper took it at 12:34'),
    ('M1', 'Measure', 'input switches in crucible (done)', 'switches on the inputs in a census build: zero, hold, stale, noise, delay, turn, mirror, shuffle', 'done', 0, (), 'done 4 December (treadcore PR #7): no switch, 24 of 24 files as the training build, on boburner'),
    ('M2', 'Measure', 'E1, the sense census (done)', 'E1: each group, then each input, zeroed, held and stale, anchor and challenger', 'done', 0, ('M1', 'L1'), 'done 4 December: the anchor (Fig. 14) and the challenger (Fig. 16), each group +- se'),
    ("M3", "Measure", "E2, values within ranges (8 of 10 read)", "E2: noise, scale, offset, delay, sight and NEAR's range, within Paul's ranges (4 December: eight groups of ten read, Table VIIIb; e2-3, the shell and the rules, queued; sight and NEAR's range need E2b's build flag)", "bench", 3, ("M2", "D4"), "the range each sense may be wrong in"),
    ('M4', 'Measure', 'E3, turns, mirrors, shuffles (done)', 'E3: the ray slots turned, mirrored on mirrored maps, shuffled; the prediction written first', 'done', 0, ('M2',), 'done 4 December (first read): turned 30 deg 0.064, 90 deg 0.104, shuffled 0.075, mirrored 0.044 (B1 only)'),
    ("M5", "Measure", "selection's reliability (done)", "a population scored twice on two seeds; the rank correlation of the two", "done", 0, (), "done 4 December (rescore-1): today -0.05, the parents no better than chance; with common random numbers 0.45"),
    ("M6", "Measure", "common random numbers, A/B", "common random numbers behind a switch: one island a week against the others", "island", 7, ("M5",), "the rank correlation, and the gauntlet, with and without"),
    ('N1', "NEAR's floors", 'E1 on 4348: who costs C7, T3 (done)', "E1 on calber 4348: which of NEAR's seven senses cost C7 and T3", 'done', 0, ('M2',), "done 4 December: NEAR's senses are not what costs C7 (0.37) and T3 (0.79); whiskers away lose 29 more C7 runs"),
    ("N2", "NEAR's floors", "C7 and T3 won back", "C7 and T3 won back in the NEAR home: task weights or a curriculum from N1", "island", 14, ("N1",), "a NEAR candidate holds every floor"),
    ("A1", "Build ATTEND", "attend.py, the reference (done)", "tools/report/attend.py: tokens from the 71 inputs, the latent, the turn, absorbed queries, the online softmax, the cache of moments with their decisions, the expansion; its tests", "done", 0, (), "done 4 December: every test passed; ATTEND-plus is M0083 bit for bit on 14,299 steps"),
    ('A2', 'Build ATTEND', 'think_attend in crucible.cu (done)', "think_attend under ATTEND=1, ported from attend.py: online softmax, bearings by recurrence, the moments' latents with their decisions, the tail", 'done', 0, ('A1',), 'done 4 December (treadcore PR #8): built for sm_61 on boburner; the static_assert holds'),
    ('A3', 'Build ATTEND', 'play(): two shapes (done)', 'play() with two shapes: an ATTEND-plus learner in shared memory (33,192 bytes), an MLP opponent through the read-only cache', 'done', 0, ('A2',), "done 4 December: ATTEND learners against MLP opponents, two generations on boburner's card"),
    ('A4', 'Build ATTEND', 'parity with attend.py (done)', '--parity-net for ATTEND against attend.py', 'done', 0, ('A2',), 'done 4 December: the card within 1.92e-6 of attend.py over 60 recorded steps'),
    ('A5', 'Build ATTEND', 'the start: M0083 expanded (done)', "the start: M0083's matrix expanded into ATTEND-plus, the heads' columns at zero; the temperature genes in Paul's range", 'done', 0, ('A3', 'D4'), 'done 4 December: M0083 expanded, 24 of 24 files the same passes; the temperatures wait for D4 (T1)'),
    ('A6', 'Build ATTEND', 'timed, registers read (done)', 'a generation timed and the registers read (-Xptxas -v), between segments', 'done', 0, ('A3',), 'done 4 December: 85.4 s a generation against 62.4 s (1.37x); 128 registers, occupancy as before'),
    ('A7', 'Build ATTEND', 'orrery: the ATTEND home (done)', "orrery: the ATTEND home in the planner (built 4 December, off until crucible.attend is set; nets.py knows the shape); left: the netcard's groups and the films' forward pass", 'done', 0, ('A4',), 'done 4 December: crucible.attend set for boburner at 14:01; its segments follow six NEAR ones'),
    ('F1', 'Films', "every universe's pillboxes (done)", "the films draw every universe: a health bar a run under each pillbox; each run's crates", 'done', 0, (), 'done 4 December: a cell a world under each pillbox, in montage and the trial film'),
    ("F2", "Films", "where the tank looks", "where the tank looks: each head's weights drawn round the hull in the trial film", "build", 2, ("A7", "F1"), "a film of ATTEND's generation 0"),
    ('T1', 'Trial', 'ATTEND on one island', "ATTEND's home on one island, NEAR's on the other two", 'island', 14, ('A7', 'D4', 'D5'), 'two weeks of generations'),
    ("T2", "Trial", "the read at equal generations", "the read at equal generations: gauntlet, yardstick, E3, seconds a generation", "build", 1, ("T1", "M4"), "a table, each +- se"),
    ("G1", "Trial", "continue or stop", "continue or stop: Paul's, on T2", "paul", 0, ("T2",), "Paul's word"),
    ("R1", "Trial", "its lab report and film", "the trial's lab report and its film", "build", 2, ("T2",), "published"),
    ("W1", "If ATTEND wins", "AttendNet in treadcore-brain", "AttendNet in treadcore-brain (Rust), TCNET2 spec 2, parity with crucible", "after", 3, ("G1",), "cargo test equal to 1e-5"),
    ("W2", "If ATTEND wins", "new senses as tokens (E4)", "new senses as tokens (E4): crates, depots, ore", "after", 3, ("G1",), "each new kind's worth +- se"),
    ("W3", "If ATTEND wins", "E5: senses varied in training", "E5: E2's values and E3's turns drawn afresh in every run", "after", 7, ("W2",), "the gauntlet holds; E3 passes"),
    ("W4", "If ATTEND wins", "a recon drone in crucible's world", "a recon drone in crucible's world by treadcore's rules: 5 tiles/s, 150 s, 20 tiles of sight, a bay (U3's parity)", "after", 5, ("G1",), "its path within 0.1 tile of treadcore-sim's over 60 s"),
    ("W5", "If ATTEND wins", "send eyes up: output 7, recon tokens", "the seventh output (send eyes up) and the drone's sightings as tokens", "after", 3, ("W4",), "a generation that launches drones, and what they see is read"),
    ("W6", "If ATTEND wins", "prune ATTEND-plus to lean ATTEND", "E1 on ATTEND-plus; the slot columns attention made redundant set to zero; lean ATTEND when all 60 can go", "after", 7, ("G1", "M2"), "a lean net that holds every floor"),
]


def schedule():
    """Each task's start and end, as days from PLAN_START: a list scheduler in PLAN's order. A task's start is the
    last of its needs' ends, and, for the builder and the bench, the day its worker is free. `by` is what set the
    start, so the path to the gate can be read back."""
    import datetime as dt
    t0 = dt.date.fromisoformat(PLAN_START)
    free = {"build": 0, "bench": 0}
    last = {"build": None, "bench": None}
    worker = {"build": "build", "bench": "bench", "after": "build"}      # after the gate, the builder again
    S = {}
    for tid, phase, short, task, who, days, needs, done in PLAN:
        if who == "done":                                   # done before the plan begins: drawn on the day it was
            S[tid] = {"id": tid, "phase": phase, "short": short, "task": task, "who": who, "days": 1, "needs": [], "done": done,
                      "start": -3, "end": -2, "by": None, "from": (t0 + dt.timedelta(days=-3)).isoformat(), "to": (t0 + dt.timedelta(days=-2)).isoformat()}
            continue
        start, by = 0, None
        for n in needs:
            if (by is None or S[n]["end"] > start) and S[n]["who"] != "done":
                start, by = S[n]["end"], n
        wk = worker.get(who)
        if wk and free[wk] > start:
            start, by = free[wk], last[wk]
        end = start + days
        if wk:
            free[wk], last[wk] = end, tid
        S[tid] = {"id": tid, "phase": phase, "short": short, "task": task, "who": who, "days": days, "needs": list(needs),
                  "done": done, "start": start, "end": end, "by": by,
                  "from": (t0 + dt.timedelta(days=start)).isoformat(), "to": (t0 + dt.timedelta(days=end)).isoformat()}
    path, k = [], "G1"
    while k:
        path.append(k)
        k = S[k]["by"]
    for k in S:
        S[k]["path"] = k in path
    return {"start": PLAN_START, "tasks": [S[p[0]] for p in PLAN], "path": path[::-1]}


def plan_table(D):
    """The plan as the report's Markdown table (printed by --plan-table, pasted into Section XIV)."""
    import datetime as dt
    f = lambda s: dt.date.fromisoformat(s).strftime("%-d %b")
    o = ["| | Task | Who | Needs | Days | When | Done when |", "|---|---|---|---|---|---|---|"]
    for t in D["plan"]["tasks"]:
        when = "4 Dec" if t["who"] == "done" else f(t["from"]) if t["days"] == 0 else "%s to %s" % (f(t["from"]), f(t["to"]))
        who = {"done": "done", "paul": "Paul", "build": "a PR", "bench": "the bench", "island": "an island", "after": "a PR, after G1"}[t["who"]]
        o.append(("| %s | %s | %s | %s | %s | %s | %s |" % ("**%s**" % t["id"] if t["path"] else t["id"], t["task"], who,
                                                      ", ".join(t["needs"]) or "—", "—" if t["who"] == "done" else t["days"] or "—", when, t["done"])).replace("+-", "±"))
    return "\n".join(o)


# ---- the second edition's figures ---------------------------------------------------------------------------------

def time_axis(o, t0, t1, sx, y0, y1, labels=True, ylab=None):
    """Mondays as faint lines; their dates under the last panel."""
    import datetime as dt
    d = dt.date.fromtimestamp(t0)
    d += dt.timedelta(days=(7 - d.weekday()) % 7)
    while epoch(d.isoformat()) < t1:
        x = sx(epoch(d.isoformat()))
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="grid" style="stroke-dasharray:2 3"/>' % (x, y0, x, y1))
        if labels:
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (x, (ylab or y1) + 14, d.strftime("%-d %b")))
        d += dt.timedelta(days=7)


def fig_growth(D, pf, hm):
    """Five weeks of training, four panels on one time axis: the population's mean pay at each segment's end, the
    yardstick's win share, pillboxes taken a run, and seconds a generation. One point an island a day; the line
    breaks where the home changes, because a home changes what is paid and what is played."""
    T = D["training"]
    homes = T["homes"]
    t0 = epoch(homes[0]["from"]) - 3600 * 6
    t1 = epoch(homes[-1]["to"]) + 3600 * 12
    W, L, R = 900, 58, 16
    sx = lambda t: L + (W - L - R) * (t - t0) / (t1 - t0)
    panels = [("mean", "the population's mean pay at a segment's end (each home pays its own way)", -1.5, 4.0, (-1, 0, 1, 2, 3, 4)),
              ("yard", "the yardstick: share of duels won against the fixed scripted tank", 0.0, 1.0, (0, 0.25, 0.5, 0.75, 1.0)),
              ("pill", "pillboxes taken a run (the world's homes)", 0.0, 0.5, (0, 0.25, 0.5)),
              ("spg", "seconds a generation (a segment's hours over its generations)", 0.0, 240.0, (0, 60, 120, 180, 240))]
    PH, GAP, TOP = 120, 46, 74
    o = []
    # The homes: a band each, alternately shaded, named across the top.
    yb = TOP + len(panels) * (PH + GAP) - GAP
    for k, h in enumerate(homes):
        a, b = sx(epoch(h["from"])), sx(epoch(h["to"]))
        if k % 2 == 0:
            o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" style="fill:var(--line);opacity:.35"/>' % (a, TOP - 16, max(b - a, 2), yb - TOP + 16))
        if b - a > 30:
            o.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">%s</text>' % ((a + b) / 2, TOP - 24, e(h["short"])))
        else:
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="start">%s</text>' % ((a + b) / 2 + 4, TOP - 40, e(h["short"])))
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--dim);stroke-width:1"/>' % ((a + b) / 2, TOP - 44, (a + b) / 2, TOP - 18))
    o.append('<text x="%d" y="14" class="lab">the home (what is played and paid) above; one point an island a day, the median of its segments</text>' % L)
    for pi, (key, title, lo, hi, ticks) in enumerate(panels):
        y0 = TOP + pi * (PH + GAP)
        sy = lambda v, y0=y0, lo=lo, hi=hi: y0 + PH - PH * (min(max(v, lo), hi) - lo) / (hi - lo)
        o.append('<text x="%d" y="%d" class="lab">%s</text>' % (L, y0 - 4 if pi else y0 - 4, e(title)))
        for v in ticks:
            o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (L, sy(v), W - R, sy(v), "zero" if v == 0 else "grid"))
            o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%s</text>' % (L - 6, sy(v) + 4, ("%g" % v)))
        time_axis(o, t0, t1, sx, y0, y0 + PH, labels=(pi == len(panels) - 1))
        for isl in ISLANDS:
            for hi_ in range(len(homes)):
                pts = [p for p in T["points"] if p["island"] == isl and p["home"] == hi_ and p[key] is not None]
                if not pts:
                    continue
                if len(pts) > 1:
                    o.append('<polyline points="%s" class="ln" style="stroke:%s;stroke-width:1.6"/>' % (
                        " ".join("%.1f,%.1f" % (sx(epoch(p["t"])), sy(p[key])) for p in pts), ISLE_COL[isl]))
                for p in pts:
                    tip = "%s, %s (%s home): %s %s, the median of %d segment%s" % (
                        isl.split("-")[0], p["t"][:10], homes[hi_]["short"], key == "spg" and "%.0f s a generation" % p[key] or "%.3f" % p[key],
                        {"mean": "mean pay", "yard": "of yardstick duels won", "pill": "pillboxes a run", "spg": ""}[key], p["segments"], "" if p["segments"] == 1 else "s")
                    o.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="2.6" style="fill:%s"/><circle cx="%.1f" cy="%.1f" r="7" class="hit"/></g>' % (
                        e(tip), sx(epoch(p["t"])), sy(p[key]), ISLE_COL[isl], sx(epoch(p["t"])), sy(p[key])))
    # Pull request #5 on the seconds panel.
    y0 = TOP + 3 * (PH + GAP)
    xp = sx(epoch("2026-12-04T08:30"))
    o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.2;stroke-dasharray:4 3"/>' % (xp, y0, xp, y0 + PH))
    o.append('<text x="%.1f" y="%d" class="tick halo" text-anchor="end">PR #5 merged</text>' % (xp - 4, y0 + 12))
    H = yb + 22
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Five weeks of training across six homes: mean pay, yardstick wins, pillboxes taken, seconds a generation, per island">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([(ISLE_COL[i], i.split("-")[0]) for i in ISLANDS])
    return hm.frame(pf, svg, key)


def fig_ladder(D, pf, hm):
    """The world ladder: every milestone by the day it was made, a step each, coloured by the island that made it;
    the four days since M0083 marked with the elections they refused."""
    ms = [m for m in D["milestones"]]
    T = D["training"]
    t0 = epoch(ms[0]["made"]) - 86400
    t1 = epoch(T["homes"][-1]["to"]) + 3600 * 12
    W, L, R, TOP, PH = 900, 46, 16, 30, 250
    sx = lambda t: L + (W - L - R) * (t - t0) / (t1 - t0)
    sy = lambda v: TOP + PH - PH * v / 90.0
    o = []
    for v in (0, 20, 40, 60, 80):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (L, sy(v), W - R, sy(v), "zero" if v == 0 else "grid"))
        o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%d</text>' % (L - 6, sy(v) + 4, v))
    time_axis(o, t0, t1, sx, TOP, TOP + PH)
    pts = []
    for k, m in enumerate(ms):
        pts.append((sx(epoch(m["made"])), sy(k + 1)))
    path = "M%.1f,%.1f" % (sx(t0), sy(0))
    for x, y in pts:
        path += " H%.1f V%.1f" % (x, y)
    path += " H%.1f" % sx(t1)
    o.append('<path d="%s" style="fill:none;stroke:var(--dim);stroke-width:1.4"/>' % path)
    for (x, y), m in zip(pts, ms):
        tip = "%s, made %s by %s at generation %s%s" % (m["id"], m["made"][:16].replace("T", " "), (m["island"] or "?").split("-")[0],
                                                       format(m["generation"] or 0, ","), " (carried from an older home)" if m["carried"] else "")
        o.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="3.6" class="pt" style="fill:%s"/><circle cx="%.1f" cy="%.1f" r="8" class="hit"/></g>' % (
            e(tip), x, y, ISLE_COL.get(m["island"], "var(--dim)"), x, y))
    xm, ym = pts[-1]
    since = [x for x in T["elections"] if x["t"] > ms[-1]["made"][:16]]
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" style="fill:var(--s2);opacity:.10"/>' % (xm, TOP, sx(t1) - xm, PH))
    o.append('<text x="%.1f" y="%.1f" class="lab" text-anchor="end">M0083, 30 November: %d elections since, none won</text>' % (xm - 8, ym - 10, len(since)))
    o.append('<text x="%d" y="18" class="lab">milestones on the world ladder, one step each (M0001 to M0083)</text>' % L)
    H = TOP + PH + 24
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The world ladder: 83 milestones by date and island; none since 30 November">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([(ISLE_COL[i], "made on " + i.split("-")[0]) for i in ISLANDS])
    return hm.frame(pf, svg, key)


def fig_elect(D, pf, hm):
    """Left: every election since the forest home (6 November) by its head-to-head margin over the newest milestone,
    refused grey and elected blue, NEAR's ringed; the line a candidate must clear (+2 se). Right: why the candidates
    since M0083 were refused, one bar a floor (a candidate may fall under several), and the rest."""
    el = D["training"]["elections"]
    t0, t1 = epoch(el[0]["t"]) - 3600 * 12, epoch(el[-1]["t"]) + 3600 * 12
    W1, L, TOP, PH = 600, 46, 30, 260
    lo, hi = -10.0, 40.0
    sx = lambda t: L + (W1 - L - 10) * (t - t0) / (t1 - t0)
    sy = lambda v: TOP + PH - PH * (min(max(v, lo), hi) - lo) / (hi - lo)
    o = ['<text x="%d" y="18" class="lab">each election: head to head against the newest milestone (se); clipped at -10 and +40</text>' % L]
    for v in (-10, 0, 10, 20, 30, 40):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (L, sy(v), W1 - 10, sy(v), "zero" if v == 0 else "grid"))
        o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%+d</text>' % (L - 6, sy(v) + 4, v) if v else '<text x="%d" y="%.1f" class="tick" text-anchor="end">0</text>' % (L - 6, sy(v) + 4))
    time_axis(o, t0, t1, sx, TOP, TOP + PH)
    o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" style="stroke:var(--ink);stroke-width:1.2;stroke-dasharray:4 3"/>' % (L, sy(2), W1 - 10, sy(2)))
    for x in sorted(el, key=lambda x: x["made"]):
        if x["se"] is None:
            continue
        cx, cy = sx(epoch(x["t"])), sy(x["se"])
        why = "elected" if x["made"] else ("refused: under " + ", ".join(x["floors"]) if x["floors"] else "refused: margin or bar")
        tip = "%s, %s (%s home), generation %s: head to head %+.1f se against %s, yardstick %+.2f z; %s" % (
            x["t"].replace("T", " "), x["island"].split("-")[0], x["home"], format(x["gen"], ","), x["se"], x["against"], x["zy"] or 0, why)
        if x["made"]:
            mark = '<circle cx="%.1f" cy="%.1f" r="4" class="pt" style="fill:var(--s1)"/>' % (cx, cy)
        elif x["home"] == "NEAR":
            mark = '<circle cx="%.1f" cy="%.1f" r="5" style="fill:none;stroke:var(--s2);stroke-width:2"/>' % (cx, cy)
        else:
            mark = '<circle cx="%.1f" cy="%.1f" r="2.2" style="fill:var(--dim);opacity:.55"/>' % (cx, cy)
        o.append('<g class="mk"><title>%s</title>%s<circle cx="%.1f" cy="%.1f" r="6" class="hit"/></g>' % (e(tip), mark, cx, cy))
    near = [x for x in el if x["home"] == "NEAR"]
    if near:
        o.append('<text x="%.1f" y="%.1f" class="tick halo" text-anchor="end">the NEAR home: +27 to +33 se, refused</text>' % (sx(epoch(near[0]["t"])) - 10, sy(31) + 4))
    # Right: the floors since M0083.
    m83 = D["milestones"][-1]["made"][:16]
    since = [x for x in el if x["t"] > m83]
    cnt = {}
    for x in since:
        for f in set(x["floors"]):
            cnt[f] = cnt.get(f, 0) + 1
    rest = sum(1 for x in since if not x["floors"])
    names = {"C7": "C7 a pillbox from outside its ring", "T3": "T3 build a base", "M0": "M0 round the corner", "T1": "T1 take ground",
             "M3": "M3 a maze", "N0": "N0 the narrows", "T2": "T2 hold ground", "M1": "M1 the S maze", "K3": "K3 the unravelling"}
    bars = sorted(cnt.items(), key=lambda kv: -kv[1])[:8] + [("—", rest)]
    X0, BW, RH = W1 + 30, 150, 26
    o.append('<text x="%d" y="18" class="lab">the %d refused since M0083: why</text>' % (X0, len(since)))
    top = max(v for _, v in bars)
    for i, (f, v) in enumerate(bars):
        y = TOP + 6 + i * RH
        lab = names.get(f, f) if f != "—" else "beat no milestone by 2 se, or the bar"
        o.append('<text x="%d" y="%d" class="tick">%s</text>' % (X0, y + 2, e(lab)))
        o.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%.1f" height="9" rx="2" style="fill:%s"/><rect x="%d" y="%d" width="%d" height="%d" class="hit"/></g>' % (
            e("%s: %d of the %d" % (lab, v, len(since))), X0, y + 6, max(BW * v / top, 1.5), "var(--s2)" if f != "—" else "var(--same)", X0, y - 10, BW + 60, RH))
        o.append('<text x="%.1f" y="%d" class="tick">%d</text>' % (X0 + BW * v / top + 5, y + 15, v))
    H = TOP + PH + 24
    W = X0 + BW + 80
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Every election by head-to-head margin; why the candidates since M0083 were refused">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s1)", "elected: a milestone"), ("var(--dim)", "refused"), ("var(--s2)", "the NEAR home's candidates (ringed), and the floors"),
                     ("var(--ink)", "dashed: +2 se ahead, one of the two ways to step forward")])
    return hm.frame(pf, svg, key)


def fig_switch(D, pf, hm):
    """Left: trial 0028's twelve generations, the share of each layer's units beyond +-0.99 (one scale, 90 to 100%).
    Right: where M0020's and M0083's first-layer sums fall before the tanh; past 2.65 a unit reads +-0.99."""
    G = D["trace"]["gens"]
    W, L, TOP, PH, PW = 900, 50, 34, 220, 380
    sx = lambda i: L + 14 + (PW - 28) * i / (len(G) - 1)
    sy = lambda v: TOP + PH - PH * (max(v, 0.9) - 0.9) / 0.1
    o = ['<text x="%d" y="16" class="lab">units at +-1 (beyond 0.99), each generation of trial %s on P4</text>' % (L, D["trace"]["trial"])]
    for v in (0.9, 0.925, 0.95, 0.975, 1.0):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="grid"/>' % (L, sy(v), L + PW, sy(v)))
        o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%g%%</text>' % (L - 6, sy(v) + 4, round(v * 100, 1)))
    for key, col, name in (("sat1", "var(--s1)", "first layer"), ("sat2", "var(--s3)", "second layer")):
        o.append('<polyline points="%s" class="ln" style="stroke:%s"/>' % (" ".join("%.1f,%.1f" % (sx(i), sy(g[key])) for i, g in enumerate(G)), col))
        for i, g in enumerate(G):
            o.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="4" class="pt" style="fill:%s"/><circle cx="%.1f" cy="%.1f" r="9" class="hit"/></g>' % (
                e("%s (%s): %s %.1f%% at +-1; median sum before the tanh %.0f; the gate open %.0f%% of steps; %d steps read" % (
                    g["id"], g["made"][:10], name, 100 * g[key], g["median_u"], 100 * g["gate"], g["steps"])), sx(i), sy(g[key]), col, sx(i), sy(g[key])))
        o.append('<text x="%.1f" y="%.1f" class="tick halo" text-anchor="end">%s</text>' % (sx(len(G) - 1) + 4, sy(G[-1][key]) + (16 if key == "sat1" else -9), name))
    for i, g in enumerate(G):
        if i in (0, len(G) - 1) or i % 3 == 0:
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (sx(i), TOP + PH + 16, g["id"]))
    # Right: the histogram.
    X0 = L + PW + 70
    edges = D["trace"]["edges"]
    labs = ["0-1", "1-2.65", "2.65-5", "5-10", "10-20", "20-50", "50-100", "100-200", "200+"]
    a, b = G[0]["hist"], G[-1]["hist"]
    top = 0.4
    BW = (W - X0 - 10) / len(labs)
    syh = lambda v: TOP + PH - PH * min(v, top) / top
    o.append('<text x="%d" y="16" class="lab">|sum before the first tanh|, the share of unit-steps</text>' % X0)
    for v in (0, 0.1, 0.2, 0.3, 0.4):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (X0, syh(v), W - 10, syh(v), "zero" if v == 0 else "grid"))
        o.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%d%%</text>' % (X0 - 6, syh(v) + 4, v * 100))
    for k, lab in enumerate(labs):
        x = X0 + k * BW
        for j, (v, col, gid) in enumerate(((a[k], "var(--same)", G[0]["id"]), (b[k], "var(--s1)", G[-1]["id"]))):
            o.append('<g class="mk"><title>%s</title><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" style="fill:%s"/><rect x="%.1f" y="%d" width="%.1f" height="%d" class="hit"/></g>' % (
                e("%s: %.1f%% of its unit-steps had |sum| in %s" % (gid, 100 * v, lab)), x + 3 + j * (BW / 2 - 2), syh(v), BW / 2 - 4, max(syh(0) - syh(v), 0.5), col, x, TOP, BW, PH))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (x + BW / 2, TOP + PH + 16, lab))
    xs = X0 + 2 * BW
    o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.2;stroke-dasharray:4 3"/>' % (xs, TOP, xs, TOP + PH))
    o.append('<text x="%.1f" y="%d" class="tick halo">a switch past here</text>' % (xs + 4, TOP + 12))
    H = TOP + PH + 26
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="How switch-like each generation is: units at plus or minus one, and the sums before the tanh">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s1)", "first layer; M0083 (right)"), ("var(--s3)", "second layer"), ("var(--same)", "M0020, 6 November (right)")])
    return hm.frame(pf, svg, key)


def fig_goal(D, pf, hm):
    """The whole picture for a reader new to it: the game wants a brain, crucible breeds it on the islands, the
    judges pick, the game gets it back; and the three questions of this report on that loop."""
    W, H = 900, 500
    o = [hm.DEFS]
    o.append(hm.box(20, 20, 200, 120, "1. The game", ["treadcore: tanks, pillboxes,", "bases, ore, a city to win.", "It needs a driver for", "every tank it does not have"]))
    o.append(hm.box(250, 20, 200, 120, "2. The brain", ["a small net beside", "hand-written rules: it reads", "71 senses, corrects the rules,", "10 times a game-second"]))
    o.append(hm.box(480, 20, 200, 120, "3. The trainer", ["crucible on three GPUs:", "2,048 brains a generation,", "each in 256 worlds of its own;", "the best breed the next"], "box-on"))
    o.append(hm.box(710, 20, 170, 120, "4. The judges", ["gauntlet: 24 tests", "yardstick: a fixed bot", "head to head: the", "newest milestone"]))
    o.append('<path d="M220,80 L248,80" class="arr"/><path d="M450,80 L478,80" class="arr"/><path d="M680,80 L708,80" class="arr"/>')
    o.append('<path d="M795,140 C795,190 120,190 120,142" class="arr-on"/>')
    o.append('<text x="458" y="186" class="t-s" text-anchor="middle">a milestone: the brain the game gets back, and the bar the next one must clear</text>')
    o.append('<text x="20" y="226" class="t-h">This report\'s three questions, on that loop</text>')
    o.append(hm.box(20, 240, 270, 150, "Lock", ["Can we fix one generation and one", "set of senses, and improve from", "there? Yes: M0083 has held since", "30 November and the 71 senses", "fill the GPU's 48 KB already."], "box-ok"))
    o.append(hm.box(315, 240, 270, 150, "Look (attention)", ["Let the brain choose, each tenth", "of a second, which senses matter", "now. DeepSeek's compressed form", "fits: 5,370 weights against 6,144.", "How to build it is planned below."], "box-on"))
    o.append(hm.box(610, 240, 270, 150, "Worlds", ["One world per tank? Already:", "524,288 a generation, none shared.", "The films drew one set of", "pillboxes; they will draw each.", "Fairer dice speed selection."], "box-ok"))
    o.append(hm.box(20, 410, 860, 72, "The goal", [
        "a tank that plays treadcore as a good player does: finds its way, takes a pillbox, builds a base, wins a duel;",
        "learned by the fleet rather than written by hand, and measured at every step against the one before it"], "box-warn"))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The whole picture: the game, the brain, the trainer, the judges; lock, look and worlds">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_loop(D, pf, hm):
    """One generation as a loop, and the slower loops round it: the hall of fame, the segment, the election."""
    W, H = 900, 520
    o = [hm.DEFS]
    cx, cy, r = 265, 262, 180
    steps = [("2,048 brains", ["one CUDA block each"]),
             ("each plays 256 runs", ["128 duels, 128 tasks;", "each run its own world"]),
             ("a score each", ["the mean pay of", "its 256 runs"]),
             ("the best quarter", ["512 parents; the best", "16 kept unchanged"]),
             ("2,032 children", ["a parent's copy plus", "noise on every weight"])]
    pos = []
    for k in range(5):
        a = -math.pi / 2 + 2 * math.pi * k / 5
        pos.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for k in range(5):
        (x1, y1), (x2, y2) = pos[k], pos[(k + 1) % 5]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        bx, by = mx + (mx - cx) * 0.18, my + (my - cy) * 0.18
        f = 0.36
        o.append('<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" class="arr-on"/>' % (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f, bx, by, x2 - (x2 - x1) * f, y2 - (y2 - y1) * f))
    for k, (x, y) in enumerate(pos):
        head, lines = steps[k]
        o.append(hm.box(int(x - 80), int(y - 34), 160, 68, head, lines, "box-on" if k == 3 else "box"))
    o.append('<text x="%d" y="%d" class="t-h" text-anchor="middle">a generation</text>' % (cx, cy - 6))
    o.append('<text x="%d" y="%d" class="t-s" text-anchor="middle">98 to 144 s on one card</text>' % (cx, cy + 12))
    o.append('<text x="%d" y="%d" class="t-s" text-anchor="middle">(NEAR, before PR #5)</text>' % (cx, cy + 28))
    o.append(hm.box(540, 20, 340, 110, "Every 5 generations", ["the champion joins the hall of fame (4,096 kept);", "a member's opponent: 50% a scripted bot,", "20% a ladder milestone, 30% the hall"]))
    o.append(hm.box(540, 150, 340, 110, "Every 100 generations: a segment", ["3 to 4 hours; it ends with the champion played", "on the gauntlet (24 tests), the yardstick and", "head to head; islands swap their best (migrants)"]))
    o.append(hm.box(540, 280, 340, 130, "An election: a milestone, or kept", ["hold every gauntlet floor (no skill lost), the", "yardstick -2 z or better, and step forward: the", "gauntlet over the bar, or +2 se head to head.", "3 hours dry: the best that held and stepped", "forward is made one (33 of the 83 so far)"], "box-warn"))
    o.append(hm.box(540, 430, 340, 72, "The clocks", ["a step 0.1 s of game; a run up to 120 s of game;", "a generation 2 min; a segment 3-4 h; a milestone 9 h"]))
    o.append('<path d="M538,75 C500,75 480,120 470,166" class="arr"/>')
    o.append('<path d="M710,130 L710,148" class="arr"/><path d="M710,260 L710,278" class="arr"/>')
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="One generation as a loop of five steps, and the hall of fame, segment and election round it">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_look(D, pf, hm):
    """Attention, as a picture: one scene round a tank and the 31 tokens it would make; four heads' weights over them.
    A sketch: ATTEND is not built, so no head has learned anything; the weights are drawn to show the idea."""
    W, H = 900, 450
    o = [hm.DEFS]
    cx, cy, R = 200, 225, 150
    o.append('<text x="20" y="20" class="lab">a scene round the tank (a sketch, not a measurement)</text>')
    o.append('<circle cx="%d" cy="%d" r="%d" style="fill:none;stroke:var(--line);stroke-width:1"/>' % (cx, cy, R))
    walls = [0.95, 0.55, 0.35, 0.3, 0.6, 1.0, 1.0, 0.8, 0.45, 0.4, 0.7, 1.0]          # the ray's free share, slot r at r x 30 deg
    for k, f in enumerate(walls):
        a = -math.pi / 2 + k * math.pi / 6
        x, y = cx + R * f * math.cos(a), cy + R * f * math.sin(a)
        o.append('<line x1="%d" y1="%d" x2="%.1f" y2="%.1f" style="stroke:var(--dim);stroke-width:1.2"/>' % (cx, cy, x, y))
        o.append('<circle cx="%.1f" cy="%.1f" r="2.5" style="fill:var(--dim)"/>' % (x, y))
        o.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="middle">%d</text>' % (cx + (R + 12) * math.cos(a), cy + (R + 12) * math.sin(a) + 4, k))
    o.append('<rect x="%d" y="%d" width="16" height="22" rx="3" style="fill:var(--s1)"/>' % (cx - 8, cy - 11))
    things = [("enemy", 55, 0.75, "var(--s2)"), ("pillbox", 200, 0.62, "var(--ink)"), ("waypoint", -35, 0.45, "var(--s3)")]
    for name, deg, f, col in things:
        a = math.radians(deg - 90)
        x, y = cx + R * f * math.cos(a), cy + R * f * math.sin(a)
        o.append('<circle cx="%.1f" cy="%.1f" r="7" style="fill:%s"/>' % (x, y, col))
        o.append('<text x="%.1f" y="%.1f" class="tick halo">%s</text>' % (x + 10, y + 4, name))
    # Right: the heads' weights over the tokens.
    toks = ["r%d" % k for k in range(12)] + ["w%d" % k for k in range(5)] + ["aL", "aS", "aR", "E", "P", "W"] + ["m%d" % k for k in range(8)]
    sketch = {"threat": {"E": .55, "r2": .12, "P": .2, "r1": .05},
              "the way": {"W": .4, "w1": .12, "w2": .14, "aS": .12, "aL": .08, "r11": .06},
              "resupply": {"P": .35, "r6": .15, "m2": .2, "m5": .15},
              "the past": {"m0": .3, "m1": .25, "m3": .15, "E": .1}}
    X0, Y0, CW, RH = 410, 76, 15, 64
    o.append('<text x="%d" y="20" class="lab">four heads; a cell a token, darker = more weight (each row sums to 1)</text>' % X0)
    for j, t in enumerate(toks):
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle" style="font-size:9px">%s</text>' % (X0 + j * CW + CW / 2, Y0 - 8, t))
    for i, (head, wts) in enumerate(sketch.items()):
        y = Y0 + i * RH + 18
        o.append('<text x="%d" y="%d" class="t-s">head %d, "%s"?</text>' % (X0, y - 5, i + 1, head))
        rest = (1 - sum(wts.values())) / (len(toks) - len(wts))
        for j, t in enumerate(toks):
            v = wts.get(t, rest)
            o.append('<g class="mk"><title>%s</title><rect x="%.1f" y="%d" width="%d" height="26" rx="2" style="fill:var(--s1);fill-opacity:%.2f;stroke:var(--line);stroke-width:.5"/></g>' % (
                e("head '%s' on %s: %.2f (a sketch)" % (head, t, v)), X0 + j * CW, y, CW - 2, min(0.06 + 1.6 * v, 1)))
    for k, l in enumerate(("r rays 0-11, w whiskers, a arcs (left, straight, right), E the enemy,",
                           "P the pillbox, W the waypoint, m memories (m0 the newest)",
                           "The names are guesses of what a head might learn: the crucible decides;",
                           "E3 and the films would show what each head does.")):
        o.append('<text x="%d" y="%d" class="t-s">%s</text>' % (X0, Y0 + 4 * RH + 30 + 17 * k, e(l)))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="A sketch of attention: a scene round the tank and four heads\' weights over its 31 tokens">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_perm(D, pf, hm):
    """E3 in a picture: the twelve ray slots as the net reads them, as they are, turned by 30 degrees, mirrored and
    shuffled. The MLP reads slot i with weights of its own; ATTEND reads each ray with its bearing, as a set."""
    W, H = 900, 300
    o = [hm.DEFS]
    vals = [0.95, 0.55, 0.35, 0.3, 0.6, 1.0, 1.0, 0.8, 0.45, 0.4, 0.7, 1.0]
    rows = [("as it is", list(range(12))), ("turned 30 degrees", [(k - 1) % 12 for k in range(12)]),
            ("mirrored", [(12 - k) % 12 for k in range(12)]), ("shuffled", [3, 9, 0, 7, 11, 1, 5, 10, 2, 8, 6, 4])]
    X0, Y0, CW, RH = 150, 40, 30, 52
    o.append('<text x="20" y="20" class="lab">the twelve ray slots (wall nearness); the number in a cell is the ray it holds</text>')
    for i, (name, perm) in enumerate(rows):
        y = Y0 + i * RH
        o.append('<text x="20" y="%d" class="t-s">%s</text>' % (y + 20, e(name)))
        for k in range(12):
            r = perm[k]
            v = vals[r]
            o.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%d" height="30" rx="3" style="fill:var(--s1);fill-opacity:%.2f;stroke:var(--line)"/>' % (
                e("slot %d holds ray %d (bearing %d deg), free share %.2f" % (k, r, r * 30, v)), X0 + k * CW, y, CW - 3, 0.15 + 0.8 * (1 - v)))
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d</text></g>' % (X0 + k * CW + (CW - 3) / 2, y + 19, r))
    o.append(hm.box(530, 34, 350, 100, "Today's MLP", ["slot k has 48 weights of its own;", "a turn or a shuffle feeds each slot's weights", "another ray: the answer changes (predicted)"], "box-warn"))
    o.append(hm.box(530, 150, 350, 120, "ATTEND", ["each ray is a token with its own bearing;", "one shared reader, a sum over tokens:", "a shuffle changes nothing; a turn turns", "the answer with it (tested, E3)"], "box-ok"))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The ray slots as they are, turned, mirrored and shuffled; what each net makes of them">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_code(D, pf, hm):
    """Where ATTEND is built: the files in each repository and what changes in each; the reference model's fixtures
    tie the three together."""
    W, H = 900, 560
    o = [hm.DEFS]
    o.append(hm.box(20, 20, 420, 300, "treadcore: crucible/src/crucible.cu (CUDA)", [
        "ATTEND=1      a build flag; needs NAV and NEAR (71 in)",
        "NW_ATT        5,370 genes; static_assert: ATT + MLP",
        "              fit 48 KB (45,888 bytes)",
        "tokens        23 gathered from in[71]; no new sense",
        "think_attend  latent, bearing turn, 4 heads,",
        "              online softmax, memory ring, tail",
        "play()        the learner in shared memory; an MLP",
        "              opponent by __ldg (ATTEND-plus)",
        "breed()       unchanged: every gene sigma 0.03",
        "seed          M0083 expanded; heads' columns 0",
        "parity_think  ATTEND's fixture (TCNET2 spec 2)",
        "trace_play    each head's weights, followed run"], mono=tuple(range(12))))
    o.append(hm.box(460, 20, 420, 160, "orrery (Python)", [
        "tools/report/attend.py  the reference: written, tested",
        "tools/plans/treadcore.py  the ATTEND home, its flags",
        "tools/report/netcard.py  groups: kinds, heads, tail",
        "tools/nets.py  M00xx and ATTEND shapes registered",
        "montage.py, gen_trial.py  head maps round the hull",
        "                   and every universe's pillboxes"], mono=tuple(range(6))))
    o.append(hm.box(460, 200, 420, 120, "treadcore-brain (Rust), after the trial", [
        "onenet.rs     TCNET2 spec 2: ATTEND's layout",
        "attend.rs     AttendNet::think, the same sums",
        "onenet_brain  plays either kind by the file",
        "cargo test    parity with crucible, 1e-5"], "box-warn", mono=(0, 1, 2, 3)))
    o.append(hm.box(20, 350, 860, 90, "One reference, three targets", [
        "attend.py writes fixtures (weights, 1,000 inputs, the outputs it computes); crucible's --parity-net and cargo test",
        "each compute their own and must agree to 1e-5. The films use attend.py itself, so a film shows the net that played."], "box-on"))
    o.append('<path d="M230,348 L230,322" class="arr-on"/><path d="M670,348 L670,322" class="arr-on"/>')
    o.append(hm.box(20, 460, 860, 80, "What does not change", [
        "the senses, the rules, the gate, the worlds, the pay, selection and mutation, the gauntlet and the elections;",
        "GAME_VERSION (no rule of the game changes); the MLP homes, which go on training on the other islands"], "box-ok"))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Where ATTEND is built: crucible.cu, orrery and treadcore-brain, tied by one reference">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_smem(D, pf, hm):
    """The 48 KB a block may use: the learner's genes and its opponent's, for each pairing, against 49,152 bytes."""
    ds = {d["key"]: d for d in D["costs"]["designs"]}
    at = load_mod("attend", os.path.join(HERE, "attend.py"))
    lean, plus = at.Form(plus=False).n, at.Form(plus=True).n
    pairs = [("today: MLP against MLP", ds["mlp"]["weights"], ds["mlp"]["weights"]),
             ("ATTEND against the hall (ATTEND)", lean, lean),
             ("ATTEND against a milestone (MLP)", lean, ds["mlp"]["weights"]),
             ("ATTEND-plus against a milestone", plus, ds["mlp"]["weights"]),
             ("ATTEND-plus, opponent from global", plus, 0),
             ("multi-head against itself", ds["mha"]["weights"], ds["mha"]["weights"])]
    W, L, TOP, RH = 900, 230, 30, 40
    top = 64000.0
    sx = lambda b: L + (W - L - 90) * b / top
    o = ['<text x="%d" y="18" class="lab">bytes of shared memory a block holds: the learner, then its opponent</text>' % L]
    for v in (0, 16384, 32768, 49152, 65536):
        if v <= top:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="grid"/>' % (sx(v), TOP - 4, sx(v), TOP + RH * len(pairs)))
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%d KB</text>' % (sx(v), TOP + RH * len(pairs) + 14, v // 1024))
    for i, (name, a, b) in enumerate(pairs):
        y = TOP + i * RH + 6
        o.append('<text x="%d" y="%d" text-anchor="end">%s</text>' % (L - 10, y + 14, e(name)))
        ab, bb = 4 * a, 4 * b
        over = ab + bb > 49152
        o.append('<g class="mk"><title>%s</title>' % e("%s: %s + %s bytes = %s of 49,152%s" % (name, format(ab, ","), format(bb, ","), format(ab + bb, ","), " (does not fit)" if over else "")))
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="18" rx="3" style="fill:%s"/>' % (sx(0), y, sx(ab) - sx(0) - 1, "var(--s1)" if not over else "var(--s2)"))
        o.append('<rect x="%.1f" y="%d" width="%.1f" height="18" rx="3" style="fill:var(--same)"/>' % (sx(ab) + 1, y, sx(ab + bb) - sx(ab) - 1))
        o.append('<rect x="%d" y="%d" width="%d" height="%d" class="hit"/></g>' % (L, y - 8, W - L, RH))
        o.append('<text x="%.1f" y="%d" class="tick">%s</text>' % (max(sx(ab + bb), sx(49152)) + 6, y + 14, format(ab + bb, ",")))
    o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.5;stroke-dasharray:4 3"/>' % (sx(49152), TOP - 8, sx(49152), TOP + RH * len(pairs)))
    o.append('<text x="%.1f" y="%d" class="tick halo" text-anchor="middle">48 KB</text>' % (sx(49152), TOP - 10))
    H = TOP + RH * len(pairs) + 24
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Shared memory a block holds for each pairing of learner and opponent, against 48 KB">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([("var(--s1)", "the learner, fits"), ("var(--s2)", "the learner, does not fit"), ("var(--same)", "its opponent"), ("var(--ink)", "48 KB, a Pascal card's limit")])
    return hm.frame(pf, svg, key)


def fig_gantt(D, pf, hm):
    """The plan as a Gantt chart: a row a task, grouped by phase, a bar from its start to its end coloured by who does
    it, Paul's decisions as diamonds; the path to the gate outlined and joined; today marked."""
    import datetime as dt
    P = D["plan"]
    t0 = dt.date.fromisoformat(P["start"])
    tasks = P["tasks"]
    span = max(t["end"] for t in tasks) + 3
    d_from = -3                                         # from Friday 4 December, the day the plan was written
    W, L, R, TOP, RH, PHH = 900, 290, 14, 46, 19, 22
    sx = lambda d: L + (W - L - R) * (d - d_from) / (span - d_from)
    o = []
    rows, phase = [], None
    for t in tasks:
        if t["phase"] != phase:
            phase = t["phase"]
            rows.append(("phase", phase))
        rows.append(("task", t))
    yb = TOP + sum(PHH if k == "phase" else RH for k, _ in rows)
    # Weeks: a line each Monday, its date at the top; today.
    d = d_from
    while d <= span:
        day = t0 + dt.timedelta(days=d)
        if day.weekday() == 0:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="grid"/>' % (sx(d), TOP - 8, sx(d), yb))
            o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (sx(d), TOP - 14, day.strftime("%-d %b")))
        d += 1
    o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.5;stroke-dasharray:2 2"/>' % (sx(-3), TOP - 8, sx(-3), yb))
    o.append('<text x="%.1f" y="%d" class="tick halo" style="fill:var(--ink)">today</text>' % (sx(-3) + 3, yb + 14))
    o.append('<text x="%d" y="16" class="lab">from Monday %s; a day is a calendar day, every length an estimate</text>' % (L, t0.strftime("%-d %B")))
    y = TOP
    pos = {}
    for kind, v in rows:
        if kind == "phase":
            o.append('<text x="10" y="%d" class="t-h" style="font-size:13px">%s</text>' % (y + 15, e(v)))
            o.append('<line x1="10" y1="%d" x2="%d" y2="%d" style="stroke:var(--line);stroke-width:1"/>' % (y + PHH - 1, W - R, y + PHH - 1))
            y += PHH
            continue
        t = v
        name, col = WHO[t["who"]]
        when = t["from"] if not t["days"] else "%s to %s" % (t["from"], t["to"])
        tip = "%s %s. %s; %s; %s%s. Done when: %s" % (t["id"], t["task"], name, when, "%d day%s" % (t["days"], "" if t["days"] == 1 else "s") if t["days"] else "a decision",
                                                     "; needs " + ", ".join(t["needs"]) if t["needs"] else "", t["done"])
        o.append('<g class="mk"><title>%s</title>' % e(tip))
        o.append('<text x="18" y="%d" class="tick" style="fill:var(--ink)%s">%s</text>' % (y + 13, ";font-weight:600" if t["path"] else "", e("%s  %s" % (t["id"], t["short"]))))
        yc = y + RH / 2
        if t["days"] == 0:
            x = sx(t["start"])
            o.append('<path d="M%.1f,%.1f l6,6 l-6,6 l-6,-6 z" style="fill:%s"/>' % (x, yc - 6, col))
            pos[t["id"]] = (x + 6, x - 6, yc)
        else:
            a, b = sx(t["start"]), sx(t["end"])
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="11" rx="3" style="fill:%s%s"/>' % (a + 1, yc - 5.5, max(b - a - 2, 2), col,
                                                                                               ";stroke:var(--ink);stroke-width:1.6" if t["path"] else ""))
            pos[t["id"]] = (b - 1, a + 1, yc)
        o.append('<rect x="0" y="%d" width="%d" height="%d" class="hit"/></g>' % (y, W, RH))
        y += RH
    # The path to the gate, joined.
    path = P["path"]
    for a, b in zip(path, path[1:]):
        xa, _, ya = pos[a]
        _, xb, yb2 = pos[b]
        o.append('<path d="M%.1f,%.1f H%.1f V%.1f H%.1f" style="fill:none;stroke:var(--ink);stroke-width:1;stroke-dasharray:3 2;opacity:.7"/>' % (xa, ya, xa + 3, yb2, xb))
    H = yb + 22
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The plan as a Gantt chart: lock, measure, NEAR\'s floors, build ATTEND, the trial, the films, and after">%s</svg>' % (W, H, "".join(o))
    key = pf.legend([(c, n) for n, c in WHO.values()] + [("var(--ink)", "outlined and joined: the path to the gate G1")])
    return hm.frame(pf, svg, key)


GROUP_IDX = {"body": "24-31", "memory": "62-63", "rays": "0-23", "arcs": "59-61", "rules": "32-34", "route": "55-58",
             "compass": "27-29", "slot": "47-54", "prays": "35-46", "whiskers": "64-68", "near": "64-70"}


def census_rows(name):
    return json.load(open(os.path.join(HERE, "..", "..", "docs", "attention", name + ".json")))


def variant_name(v):
    g, op = v.split(":", 1)
    words = {"zero": "zeroed", "sight": "by sight", "mirror": "mirrored"}
    if op in words:
        w = words[op]
    elif op.startswith("turn="):
        w = "turned %d deg" % (30 * int(op[5:]))
    elif op.startswith("shuffle="):
        w = "shuffled"
    elif op.startswith("stale="):
        k = int(op[6:])
        w = "%.1f s late" % (0.1 * k)
    else:
        w = op
    return "%s %s" % (g, w)


def fig_census_e3(D, pf, hm):
    """E3's first read and the body group split: M0083 with its rays turned, shuffled, mirrored or late, and the
    body's own three senses and the shell's nearness taken away (the bench's census-anchor-2)."""
    R = census_rows("census-anchor-2")
    V = sorted(R["variants"], key=lambda v: -v["loss"])
    W, RH, T, L, BW = 900, 30, 52, 230, 330
    H = T + RH * len(V) + 58
    vmax = 0.25
    o = [hm.DEFS]
    o.append('<text x="20" y="22" class="t-h">M0083 with its rays turned, shuffled, mirrored or late: the share it loses</text>')
    o.append('<text x="20" y="40" class="lab">the same paired design as Fig. 14; 24 files x 256 runs; the whisker two standard errors</text>')
    sx = lambda v: L + BW * v / vmax
    for k in range(6):
        v = 0.05 * k
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--line);stroke-width:1"/>' % (sx(v), T - 4, sx(v), T + RH * len(V)))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%.2f</text>' % (sx(v), T + RH * len(V) + 16, v))
    o.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">loss in mean share</text>' % (sx(0.125), T + RH * len(V) + 34))
    for i, v in enumerate(V):
        y = T + i * RH
        g = v["variant"].split(":")[0]
        col = "var(--dim)" if v["loss"] == 0 else "var(--s2)" if g == "rays" or g == "route" else "var(--s1)"
        name = variant_name(v["variant"]).replace("24-26 zeroed", "speed, armour, gun zeroed").replace("30 zeroed", "shell's nearness zeroed")
        o.append('<text x="%d" y="%d" class="t-s" text-anchor="end">%s</text>' % (L - 10, y + 15, e(name)))
        files = ", ".join("%s %d" % (f["file"].split()[0], f["only_net"] - f["only_variant"]) for f in v["files"][:3] if f["only_net"] > f["only_variant"])
        o.append('<g class="mk"><title>%s: loss %.4f, se %.4f; %s</title><rect x="%d" y="%d" width="%.1f" height="%d" rx="3" style="fill:%s"/></g>' % (
            e(name), v["loss"], v["se"], e(files or "no run changed"), L, y + 5, max(sx(v["loss"]) - L, 1.5), RH - 12, col))
        if v["se"] > 0:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.5"/>' % (
                sx(v["loss"] - 2 * v["se"]), y + RH / 2 - 1, sx(v["loss"] + 2 * v["se"]), y + RH / 2 - 1))
        o.append('<text x="%.1f" y="%d" class="tick">%s</text>' % (sx(max(v["loss"] + 2 * v["se"], 0)) + 8, y + 15,
                 e("%.3f" % v["loss"] + (" \u00b7 runs lost most: " + files if files else " \u00b7 no run changed"))))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="E3 on M0083: rays turned 90 degrees cost 0.10, shuffled 0.075, turned 30 degrees 0.064, mirrored 0.044, a second late 0.038; its own speed, armour and gun 0.22; the shell nearness nothing">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_census_n1(D, pf, hm):
    """N1: the same groups taken away from the anchor (M0083) and from the challenger (calber 4348, the NEAR home's),
    side by side; and the two nets' own shares on C7 and T3, the floors NEAR fails."""
    A = {v["variant"]: v for v in census_rows("census-anchor-1")["variants"] + census_rows("census-anchor-2")["variants"]}
    C = {v["variant"]: v for v in census_rows("census-challenger-1")["variants"]}
    keys = [k for k in ("24-26:zero", "rays:zero", "memory:zero", "arcs:zero", "rules:zero", "route:zero", "compass:zero", "slot:zero",
                        "compass:sight", "prays:zero", "whiskers:zero", "69-70:zero") if k in A and k in C]
    W, RH, T, L, BW = 900, 34, 64, 200, 300
    H = T + RH * len(keys) + 60
    vmax = 0.25
    o = [hm.DEFS]
    o.append('<text x="20" y="22" class="t-h">The anchor and the challenger, each with one group taken away</text>')
    o.append('<rect x="20" y="34" width="12" height="10" rx="2" style="fill:var(--s1)"/><text x="38" y="43" class="lab">M0083, the anchor (64 senses, widened)</text>')
    o.append('<rect x="290" y="34" width="12" height="10" rx="2" style="fill:var(--s3)"/><text x="308" y="43" class="lab">calber 4348, the challenger (the NEAR home)</text>')
    sx = lambda v: L + BW * v / vmax
    for k in range(6):
        v = 0.05 * k
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--line);stroke-width:1"/>' % (sx(v), T - 4, sx(v), T + RH * len(keys)))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%.2f</text>' % (sx(v), T + RH * len(keys) + 16, v))
    o.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">loss in mean share</text>' % (sx(0.125), T + RH * len(keys) + 34))
    for i, k in enumerate(keys):
        y = T + i * RH
        name = variant_name(k).replace("24-26 zeroed", "speed, armour, gun zeroed")
        o.append('<text x="%d" y="%d" class="t-s" text-anchor="end">%s</text>' % (L - 10, y + 19, e(name)))
        for j, (src, col) in enumerate(((A, "var(--s1)"), (C, "var(--s3)"))):
            v = src[k]
            yy = y + 4 + j * 13
            ww = min(sx(v["loss"]), sx(vmax)) - L
            o.append('<g class="mk"><title>%s, %s: loss %.4f, se %.4f</title><rect x="%d" y="%d" width="%.1f" height="11" rx="2" style="fill:%s"/></g>' % (
                "the anchor" if j == 0 else "the challenger", e(name), v["loss"], v["se"], L, yy, max(ww, 1.5), col))
            o.append('<text x="%.1f" y="%d" class="tick">%.3f</text>' % (L + max(ww, 1.5) + 6, yy + 10, v["loss"]))
    # The floors the NEAR home fails: each net's own share
    bx = 640
    o.append('<text x="%d" y="%d" class="t-h">Their own shares</text>' % (bx, T + 4))
    sh = {"anchor": {"C7": 0.9336, "T3": 0.9961}, "challenger": {"C7": 0.3711, "T3": 0.7891}}
    try:
        for who, nm in (("anchor", "census-anchor-1"), ("challenger", "census-challenger-1")):
            f = os.path.join(os.path.expanduser("~/code/treadcore/build/queue/grove"), "results", "b-" + nm, "fleet", "q-grove", "bench", nm, "out", "plain.tsv")
            for ln in open(f).read().splitlines()[1:]:
                r = ln.split("\t")
                if r[0][:2] in ("C7", "T3") and r[0][2] == " ":
                    sh[who][r[0][:2]] = float(r[4])
    except OSError:
        pass
    for i, fl in enumerate(("C7", "T3")):
        y = T + 24 + i * 70
        o.append('<text x="%d" y="%d" class="t-s">%s</text>' % (bx, y + 12, "C7 a pillbox from outside its ring" if fl == "C7" else "T3 build a base"))
        for j, (who, col) in enumerate((("anchor", "var(--s1)"), ("challenger", "var(--s3)"))):
            v = sh[who][fl]
            o.append('<rect x="%d" y="%d" width="%.1f" height="12" rx="2" style="fill:%s"/>' % (bx, y + 20 + j * 16, 170 * v, col))
            o.append('<text x="%.1f" y="%d" class="tick">%.2f</text>' % (bx + 170 * v + 6, y + 30 + j * 16, v))
    o.append('<text x="%d" y="%d" class="lab">taking NEAR&#8217;s whiskers away</text>' % (bx, T + 186))
    o.append('<text x="%d" y="%d" class="lab">loses the challenger 29 more C7 runs:</text>' % (bx, T + 202))
    o.append('<text x="%d" y="%d" class="lab">its new senses are not what costs it</text>' % (bx, T + 218))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="N1: the challenger leans on its arcs (0.12) and far less on its memory than the anchor; NEAR&#8217;s whiskers and bend carry almost nothing; its C7 is 0.37 and T3 0.79 against the anchor&#8217;s 0.93 and 1.00">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


def fig_census(D, pf, hm):
    """E1's first read: each group of M0083's senses taken away in turn, the mean share it costs on the gauntlet,
    paired run for run (the bench's census-anchor-1, read by tools/bench.py show). Bars with two standard errors; the
    files each loses most; the control rows (senses M0083 was widened with) grey."""
    path = os.path.join(HERE, "..", "..", "docs", "attention", "census-anchor-1.json")
    R = json.load(open(path))
    V = R["variants"]
    W, RH, T, L, BW = 900, 30, 52, 230, 330
    H = T + RH * len(V) + 58
    vmax = 0.4
    o = [hm.DEFS]
    o.append('<text x="20" y="22" class="t-h">M0083 with one group of senses taken away: the share of the gauntlet it loses</text>')
    o.append('<text x="20" y="40" class="lab">%d files x %d runs, each variant on the anchor&#8217;s own runs; the bar is the loss, the whisker two standard errors</text>' % (24, R.get("runs", 256)))
    sx = lambda v: L + BW * v / vmax
    for k in range(5):
        v = 0.1 * k
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--line);stroke-width:1"/>' % (sx(v), T - 4, sx(v), T + RH * len(V)))
        o.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%.1f</text>' % (sx(v), T + RH * len(V) + 16, v))
    o.append('<text x="%.1f" y="%d" class="lab" text-anchor="middle">loss in mean share (0.1 = a tenth of every run on every file)</text>' % (sx(0.2), T + RH * len(V) + 34))
    for i, v in enumerate(V):
        y = T + i * RH
        g, op = v["variant"].split(":", 1)
        name = ("%s %s" % (g, "by sight" if op == "sight" else "zeroed")) if not g[0].isdigit() else "%s zeroed" % g
        idx = GROUP_IDX.get(g, g)
        ctrl = v["loss"] == 0
        col = "var(--dim)" if ctrl else "var(--s3)" if g == "compass" else "var(--s1)"
        o.append('<text x="%d" y="%d" class="t-s" text-anchor="end">%s</text>' % (L - 64, y + 15, e(name)))
        o.append('<text x="%d" y="%d" class="tick" text-anchor="end">%s</text>' % (L - 8, y + 15, e(idx)))
        tip = "%s (inputs %s): loss %.4f, se %.4f; lost most on %s" % (name, idx, v["loss"], v["se"],
              ", ".join("%s (%d runs)" % (f["file"], f["only_net"] - f["only_variant"]) for f in v["files"][:3] if f["only_net"] > f["only_variant"]) or "nothing")
        o.append('<g class="mk"><title>%s</title><rect x="%d" y="%d" width="%.1f" height="%d" rx="3" style="fill:%s"/></g>' % (
            e(tip), L, y + 5, max(sx(v["loss"]) - L, 1.5), RH - 12, col))
        if v["se"] > 0:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--ink);stroke-width:1.5"/>' % (
                sx(v["loss"] - 2 * v["se"]), y + RH / 2 - 1, sx(v["loss"] + 2 * v["se"]), y + RH / 2 - 1))
        files = ", ".join("%s %d" % (f["file"].split()[0], f["only_net"] - f["only_variant"]) for f in v["files"][:3] if f["only_net"] > f["only_variant"])
        o.append('<text x="%.1f" y="%d" class="tick">%s</text>' % (sx(max(v["loss"] + 2 * v["se"], 0)) + 8, y + 15,
                 e(("%.3f" % v["loss"]) + (" \u00b7 runs lost most: " + files if files else " \u00b7 the control: widened with zeros"))))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="E1, M0083 census: the body group costs 0.34 of the mean share, the memories 0.18, the rays 0.15; the compass 0.09, and masked by sight 0.08; whiskers nothing">%s</svg>' % (W, H, "".join(o))
    return hm.frame(pf, svg)


FIGS = (("fig-senses", fig_senses), ("fig-drift", fig_drift), ("fig-today", fig_today), ("fig-attend", fig_attend),
        ("fig-cost", fig_cost), ("fig-worlds", fig_worlds),
        ("fig-goal", fig_goal), ("fig-loop", fig_loop), ("fig-growth", fig_growth), ("fig-ladder", fig_ladder),
        ("fig-elect", fig_elect), ("fig-switch", fig_switch), ("fig-look", fig_look), ("fig-perm", fig_perm),
        ("fig-code", fig_code), ("fig-smem", fig_smem), ("fig-gantt", fig_gantt), ("fig-census", fig_census),
        ("fig-census-e3", fig_census_e3), ("fig-census-n1", fig_census_n1))


def draw(D, out):
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    for name, f in FIGS:
        open(os.path.join(out, name + ".html"), "w").write(f(D, pf, hm))


def main(a):
    if len(a) == 2 and a[0] == "--redraw":
        D = json.load(open(os.path.join(a[1], "data.json")))
        D["plan"] = schedule()                  # the plan is this file's, not the queue's: a redraw takes its edits
        D["costs"] = costs()
        json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
        draw(D, a[1])
        return
    if len(a) == 2 and a[0] == "--plan-table":
        print(plan_table(json.load(open(os.path.join(a[1], "data.json")))))
        return
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    os.makedirs(a[1], exist_ok=True)
    q = os.path.expanduser(a[0])
    D = gather(q)
    D["costs"] = costs()
    D["training"] = gather_training(q)
    D["trace"] = trace_stats(q)
    D["plan"] = schedule()
    json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
    draw(D, a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
