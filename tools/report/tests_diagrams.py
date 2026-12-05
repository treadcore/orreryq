#!/usr/bin/env python3
"""tests_diagrams.py DIR -- the diagrams of *Every Test, and What It Says About the Nets* (docs/tests-lab-report.md).

Paul, 4 December 2026, watching copal-tm on saskatchewan: "clcc is running a lot. is it a compiler. and now ptxas is
running tell me what these programs do. why so long. its part of alpine cuda. right. describe the tests. and the
improvements to the nets. create diagrams each test. writeup with neural nets described and animations."

One diagram for each test, and for the compilers, the net, its training and its improvements, in the attention report's
manner (attention_diagrams.py's canvas, the outward-in panel on the left, the mechanism on the right) so the two reports
read as one. Two are animated: the net's forward pass (a step's senses through the two layers to the six outputs, the
gate and the memory) and a census switch (a group of senses dimmed, its loss counted). The motion is CSS inside the
figure, and stops for a reader who asks for reduced motion.

Every number is the report's own, from the benches' tables and the logs in docs/alpine-cuda/logs/; a diagram that is
a sketch and not a measurement says so in its caption (the captions are in the report, under each include).

    python3 tools/report/tests_diagrams.py docs/tests
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


AD = load_mod("attention_diagrams", os.path.join(HERE, "attention_diagrams.py"))
C, flow, hbars, X0, X1 = AD.C, AD.flow, AD.hbars, AD.X0, AD.X1

# THE MOTION: a class on an element starts its animation; --d sets its delay. Reduced motion shows the last frame.
MOTION = """<style>
@keyframes tdl-wave { 0%, 100% { opacity: .25; } 12% { opacity: 1; } 40% { opacity: .25; } }
@keyframes tdl-flow { 0% { stroke-dashoffset: 24; } 100% { stroke-dashoffset: 0; } }
@keyframes tdl-dim { 0%, 30% { opacity: 1; } 45%, 85% { opacity: .12; } 100% { opacity: 1; } }
@keyframes tdl-grow { 0%, 100% { opacity: 1; } 50% { opacity: .55; } }
.plf .tdl-wave { animation: tdl-wave 4s ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .tdl-flow { stroke-dasharray: 4 8; animation: tdl-flow 1s linear infinite; }
.plf .tdl-dim { animation: tdl-dim 6s ease-in-out infinite; }
.plf .tdl-grow { animation: tdl-grow 3s ease-in-out infinite; animation-delay: var(--d, 0s); }
@media (prefers-reduced-motion: reduce) { .plf .tdl-wave, .plf .tdl-flow, .plf .tdl-dim, .plf .tdl-grow { animation: none; opacity: 1; transform: none; } }
</style>"""


def raw(c, s):
    c.o.append(s)


# ---- the tests, on one map ----------------------------------------------------------------------------------------

def d_map(c):
    cols = (("The card", "Alpine CUDA mode", ("hello: a CUDA program", "memfill: the whole card", "SK2: two cards, one answer")),
            ("The census tools", "what the net reads", ("acceptance: two builds", "E1: a group taken away", "E2: a group made wrong",
                                                        "E3: the rays moved", "N1: the challenger", "memnoise: again, by hand")),
            ("The training", "how the nets change", ("M5: selection's reliability", "A4-A6: ATTEND on the card", "compare: route-1, attend-off-1")))
    w = (X1 - X0 - 40) / 3
    for i, (head, sub, items) in enumerate(cols):
        x = X0 + i * (w + 20)
        c.box(x, 14, w, 34 + 26 * len(items), head, (sub,), "on" if i == 1 else None)
        for k, it in enumerate(items):
            c.r(x + 10, 58 + 26 * k, w - 20, 20, "tile", "line", 1, rx=4)
            c.t(x + 18, 72 + 26 * k, it, 11.5, "ink")
    c.t(X0, 236, "Twelve tests in three groups; each section of the report below takes one.", 11, "dim")


# ---- the compilers ------------------------------------------------------------------------------------------------

T = {}  # the build's stages, seconds (nvcc --time, filled from docs/alpine-cuda/logs/nvtime-1.txt by main)


def d_nvcc(c):
    st = (("crucible.cu", "%s lines" % T.get("lines", "4,064"), "8 kernels"),
          ("cudafe++", "host | device", "1.2 s"),
          ("cicc", "C++ to PTX", "%s s" % T.get("cicc", "?")),
          ("ptxas", "PTX to sm_89", "%s s" % T.get("ptxas", "?")),
          ("g++ 13", "the host's code", "%s s" % T.get("host", "?")),
          ("crucible", "linked: 6.4 MB", "one program"))
    n = len(st)
    w = (X1 - X0 - 16 * (n - 1)) / n
    for i, (h, a, b) in enumerate(st):
        x = X0 + i * (w + 16)
        tone = "warn" if h in ("cicc", "ptxas") else ("on" if h in ("crucible.cu", "crucible") else None)
        c.box(x, 40, w, 70, h, (a, b), tone, 10.5)
        if i:
            c.a(x - 15, 75, x - 1, 75)
    c.t(X0, 26, "nvcc, NVIDIA's compiler driver, runs these in turn, all inside /opt/cuda-root through cuda-run:", 11.5, "ink")
    tot = float(T.get("total", "173"))
    x = X0
    for lab, v, cc in (("cicc", float(T.get("cicc", 0)), "s2"), ("ptxas", float(T.get("ptxas", 0)), "s4"), ("the rest", tot - float(T.get("cicc", 0)) - float(T.get("ptxas", 0)), "same")):
        ww = (X1 - X0) * v / tot
        c.r(x, 126, ww, 22, cc, "line", 1, rx=2, title="%s: %.1f s" % (lab, v))
        if ww > 60:
            c.t(x + 8, 141, "%s %.0f s" % (lab, v), 11, "ink")
        x += ww
    c.t(X0, 164, "the build's %s s, by stage: cicc %.0f%%, ptxas %.0f%%" % (T.get("total", "173"), 100 * float(T.get("cicc", 0)) / tot, 100 * float(T.get("ptxas", 0)) / tot), 10.5, "dim")
    c.box(X0, 176, X1 - X0, 40, None, ("cicc is one thread for two minutes: the play kernel inlines a whole world (senses, route, rules, two nets) at -O3.",), None, 10.5)


# ---- the net -------------------------------------------------------------------------------------------------------

GROUPS = (("rays", 24, "s1"), ("body", 8, "s3"), ("rules", 3, "s4"), ("pillbox rays", 12, "s1"), ("slot", 8, "s3"),
          ("route", 4, "s2"), ("arcs", 3, "s2"), ("memory", 2, "s4"), ("NEAR", 7, "s2"))
OUTS = ("turn", "speed", "fire", "gate", "memory 1", "memory 2")


def d_net(c):
    xi, xa, xb, xo = X0 + 100, X0 + 225, X0 + 335, X0 + 445
    y0 = 24
    # the inputs, by group, each a column of small cells with its name
    yy = y0
    centers = []
    for gi, (name, n, cc) in enumerate(GROUPS):
        h = max(n * 2.6, 8)
        raw(c, '<rect class="tdl-wave" style="--d:%.2fs;fill:var(--%s)" x="%d" y="%.1f" width="14" height="%.1f" rx="2"/>' % (gi * 0.06, cc, xi - 7, yy, h))
        c.t(xi - 14, yy + h / 2 + 4, "%s %d" % (name, n), 10.5, "dim", "e")
        centers.append(yy + h / 2)
        yy += h + 5
    c.t(xi, y0 - 8, "71 senses", 11.5, "ink", "m")
    # the two hidden layers
    for li, xx in enumerate((xa, xb)):
        c.t(xx, y0 - 8, "48 units, tanh", 11.5, "ink", "m")
        for k in range(24):
            raw(c, '<circle class="tdl-wave" style="--d:%.2fs;fill:var(--s1)" cx="%d" cy="%.1f" r="3"/>' % (0.7 + li * 0.7 + k * 0.01, xx, y0 + 4 + k * 8.6))
    # the outputs
    c.t(xo, y0 - 8, "6 outputs", 11.5, "ink", "m")
    for k, lab in enumerate(OUTS):
        y = y0 + 22 + k * 30
        raw(c, '<circle class="tdl-wave" style="--d:2.10s;fill:var(--%s)" cx="%d" cy="%d" r="6"/>' % ("s4" if k >= 4 else "s2" if k == 3 else "s1", xo, y))
        c.t(xo + 12, y + 4, lab, 11, "ink")
    # the flow between layers
    for a, b in ((xi + 9, xa - 6), (xa + 6, xb - 6), (xb + 6, xo - 9)):
        for yy2 in (60, 110, 160):
            raw(c, '<path class="tdl-flow" d="M%d,%d L%d,%d" style="stroke:var(--dim);stroke-width:1.2;fill:none;opacity:.6"/>' % (a, yy2, b, yy2))
    # the gate and the memory loop
    gx = xo + 80
    c.box(gx, 40, X1 - gx, 92, "The gate (output 4)", ("open: the rules plus", "the net, each clamped", "shut: the rules alone"), "warn", 10.5)
    c.a(xo + 8, y0 + 22 + 3 * 30, gx - 2, 100)
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (xo, y0 + 22 + 5 * 30 + 8, xo - 80, 262, xi + 60, 262, xi + 10, centers[7]), "s4", 1.6, marker=True)
    c.t((xi + xo) / 2, 258, "the two memory outputs are the next step's inputs 62 and 63", 10.5, "dim", "m")
    c.t(X1, 258, "6,102 weights", 11, "ink", "e")


def d_train(c):
    xs, w = flow(c, 20, 78, (
        ("2,048 members", ("one island",)),
        ("256 duels each", ("its own dice,", "one opponent")),
        ("fitness", ("the mean of its", "256 duels")),
        ("the top quarter", ("512 parents;", "16 kept as they are")),
        ("mutation", ("Gaussian, σ 0.03,", "no crossover"))), labels=("play", "score", "rank", "copy"))
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (xs[-1] + w / 2, 100, xs[-1] + w / 2, 140, xs[0] + w / 2, 140, xs[0] + w / 2, 102), "s1", 1.6, marker=True)
    c.t((X0 + X1) / 2, 136, "the next generation: about a minute on a card", 10.5, "dim", "m")
    c.box(X0, 158, (X1 - X0) / 2 - 10, 70, "The election (orrery's planner)", ("a milestone joins the ladder if it holds every", "gauntlet floor and steps forward on the yardstick"), "on", 10.5)
    c.box(X0 + (X1 - X0) / 2 + 10, 158, (X1 - X0) / 2 - 10, 70, "Where it stands", ("M0083 since 30 November; 282 refused", "since: NEAR's fail C7 and T3"), "warn", 10.5)


# ---- the card's tests ----------------------------------------------------------------------------------------------

def d_hello(c):
    flow(c, 30, 88, (
        ("the host", ("1,048,576 pairs:", "a[i] = i, b[i] = 2i")),
        ("the card's memory", ("cudaMallocManaged:", "one address space")),
        ("add, on 34 SMs", ("4,096 blocks", "of 256 threads")),
        ("the host checks", ("c[i] == 3i,", "every one"))), labels=("copy", "launch", "back"))
    c.chip(X0, 146, 200, 64, "0 wrong", "of 1,048,576 sums", "ok")
    c.chip(X0 + 220, 146, 200, 64, "sm_89", "compiled for the card", "on")
    c.chip(X0 + 440, 146, 232, 64, "13.2 / 12.9", "driver CUDA / runtime", None)


def d_memfill(c):
    tot = 16380.0
    bw = X1 - X0
    parts = (("driver and GSP", 16380 - 15694, "same"), ("memfill: 15.18 GiB in 16 pieces", 15694 - 256 - 22, "s1"), ("kept back", 256, "s4"), ("", 22, "same"))
    x = X0
    c.t(X0, 20, "The card's 16,380 MiB, as memfill held them for a minute", 11.5, "ink")
    for lab, v, cc in parts:
        ww = bw * v / tot
        c.r(x, 30, ww, 30, cc, "line", 1, rx=2, title="%s: %d MiB" % (lab, v))
        if ww > 120:
            c.t(x + 8, 50, lab, 11, "ink")
        x += ww
    c.t(X0, 76, "driver and firmware 686 MiB at the left; 256 MiB kept back at the right", 10.5, "dim")
    xs, w = flow(c, 92, 70, (
        ("write", ("word i = pattern(i, pass)", "4.07 billion words")),
        ("read and compare", ("each word against", "its pattern")),
        ("count", ("the words that", "differ: 0"))), labels=("0.066 s", "0.061 s"))
    c.path("M%d,%d C%d,%d %d,%d %d,%d" % (xs[-1] + w / 2, 164, xs[-1] + w / 2, 196, xs[0] + w / 2, 196, xs[0] + w / 2, 166), "s1", 1.5, marker=True)
    c.t((X0 + X1) / 2, 192, "a new pattern each pass: 473 passes in 60 s", 10.5, "dim", "m")
    c.t(X0, 222, "245 GB/s written, 269 GB/s read (288 rated) · 15.4 TB moved · 1.93 trillion words checked, 0 wrong · 117 W, 66 °C", 11, "ink")


def d_twocards(c):
    c.box(X0, 20, 170, 72, "The same inputs", ("the bench's commands,", "files, net and seed"), "on", 10.5)
    c.box(X0 + 230, 8, 220, 62, "GTX 1070 Ti (boburner)", ("sm_61 · Ubuntu",), None, 10.5)
    c.box(X0 + 230, 82, 220, 62, "RTX 4060 Ti (saskatchewan)", ("sm_89 · Alpine CUDA mode",), None, 10.5)
    c.a(X0 + 172, 56, X0 + 228, 40)
    c.a(X0 + 172, 56, X0 + 228, 112)
    c.box(X0 + 510, 14, X1 - X0 - 510, 120, "Row by row", ("training build:", "24 of 24 identical", "census build:", "324 of 336; the rest", "a run or two apart"), "ok", 10.5)
    c.a(X0 + 452, 40, X0 + 508, 60)
    c.a(X0 + 452, 112, X0 + 508, 90)
    hbars(c, X0, 162, (("body, 1070 Ti", 0.3372, "s3", ""), ("body, 4060 Ti", 0.3374, "s1", ""),
                       ("memory, 1070 Ti", 0.1833, "s3", ""), ("memory, 4060 Ti", 0.1831, "s1", "")), 0.4, 420, rh=20, lw=150, fmt="{:.4f}")


# ---- the census tools ----------------------------------------------------------------------------------------------

def d_accept(c):
    c.box(X0, 30, 220, 70, "The training build", ("what the islands run",), None, 10.5)
    c.box(X0, 120, 220, 70, "The census build", ("R_CENSUS=1, no switch set",), "on", 10.5)
    c.box(X0 + 300, 70, 190, 70, "The anchor, M0083", ("24 files, 256 runs,", "seed 20261204"), None, 10.5)
    c.a(X0 + 298, 92, X0 + 222, 64)
    c.a(X0 + 298, 118, X0 + 222, 150)
    c.chip(X0 + 540, 64, X1 - X0 - 540, 80, "24 of 24", "files alike, every bench", "ok")
    c.t(X0, 220, "A switch can be trusted only if the build that carries it plays as training does when it is off.", 11, "dim")


def d_census(c):
    rows = (("body 24-31", 0.337, "s3"), ("memory 62-63", 0.183, "s4"), ("rays 0-23", 0.153, "s1"), ("arcs 59-61", 0.102, "s2"),
            ("rules 32-34", 0.100, "s4"), ("route 55-58", 0.098, "s2"), ("compass 27-29", 0.093, "s3"), ("slot 47-54", 0.088, "s3"),
            ("pillbox rays", 0.026, "s1"), ("whiskers", 0.0, "same"))
    c.t(X0, 18, "The anchor's loss with one group zeroed, paired run for run", 11, "ink")
    for i, (lab, v, cc) in enumerate(rows):
        y = 30 + i * 19
        c.t(X0 + 140, y + 12, lab, 11, "ink", "e")
        raw(c, '<rect class="tdl-grow" x="%d" y="%d" width="%.1f" height="12" rx="2" style="--d:%.2fs;fill:var(--%s)"/>' % (X0 + 150, y + 2, max(v * 900, 1.5), i * 0.15, cc))
        c.t(X0 + 156 + v * 900, y + 12, "%.3f" % v, 10.5, "dim")
    gx = X0 + 512
    c.t(gx, 40, "the switch, in one step:", 11, "ink")
    for k in range(8):
        cls = ' class="tdl-dim"' if k in (2, 3, 4) else ""
        raw(c, '<rect%s x="%d" y="%d" width="16" height="12" rx="2" style="fill:var(--s1)"/>' % (cls, gx + k * 20, 52))
    c.t(gx, 82, "the senses, one group dimmed", 10.5, "dim")
    c.a(gx + 90, 90, gx + 90, 112)
    c.box(gx, 116, X1 - gx, 60, "the same dice", ("each run won or lost:", "the pair +1, 0 or -1"), None, 10.5)


def d_e2(c):
    W, H = 120, 60
    kinds = ("noise", "scale", "offset", "stale")
    for i, kind in enumerate(kinds):
        x = X0 + i * (W + 48)
        y = 22
        c.r(x, y, W, H, "tile", "line", 1, rx=4)
        c.t(x + W / 2, y + H + 16, kind, 11.5, "ink", "m")
        pts, alt = [], []
        import math
        for k in range(25):
            t = k / 24.0
            v = 0.5 + 0.3 * math.sin(t * 6.3)
            if kind == "noise":
                a = v + 0.08 * math.sin(k * 7.7)
            elif kind == "scale":
                a = 0.5 + (v - 0.5) * 1.5 + 0.1
            elif kind == "offset":
                a = v + 0.15
            else:
                a = 0.5 + 0.3 * math.sin(max(t - 0.12, 0) * 6.3)
            pts.append("%.1f,%.1f" % (x + 6 + t * (W - 12), y + H - 6 - v * (H - 12)))
            alt.append("%.1f,%.1f" % (x + 6 + t * (W - 12), y + H - 6 - min(max(a, 0), 1) * (H - 12)))
        c.path("M" + " L".join(pts), "dim", 1.4)
        c.path("M" + " L".join(alt), "s2", 1.6)
    c.t(X0, 116, "grey: the true sense;", 10.5, "dim")
    c.t(X0 + 128, 116, "orange: the sense as the net was given it", 10.5, "s2")
    c.chip(X0, 128, 200, 64, "84 of 100", "errors cost the anchor", "warn")
    c.chip(X0 + 220, 128, 200, 64, "15", "within 2 se: tolerated", "ok")
    c.chip(X0 + 440, 128, 232, 64, "78 of 84", "lose most on T3 or C7", None)
    c.t(X0, 220, "Calibration (scale, offset) costs most; the rules' three tolerate nothing; ten groups, ten errors each.", 11, "dim")


def d_e3(c):
    import math
    cx, cy, r = X0 + 110, 112, 70
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6
        c.l(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), "s1" if k == 0 else "line", 2 if k == 0 else 1.2)
        c.t(cx + (r + 12) * math.cos(a), cy + (r + 12) * math.sin(a) + 4, str(k), 9.5, "dim", "m")
    AD.tank(c, cx, cy)
    c.t(cx, 214, "twelve rays, each with its own 48 weights", 10.5, "dim", "m")
    rows = (("turned 30°", 0.064, "the next slot"), ("turned 90°", 0.104, "three slots"),
            ("shuffled", 0.075, "random order"), ("mirrored", 0.044, "all on B1"))
    for i, (lab, v, note) in enumerate(rows):
        y = 36 + i * 42
        c.t(X0 + 330, y + 12, lab, 12, "ink", "e")
        c.r(X0 + 340, y + 2, v * 1800, 14, "s2", None, rx=2)
        c.t(X0 + 346 + v * 1800, y + 13, "%.3f · %s" % (v, note), 10.5, "dim")
    c.t(X0 + 250, 210, "Predicted before the test: the MLP fails a turn and a shuffle. It did.", 11, "ink")


def d_n1(c):
    rows = (("C7, anchor M0083", 0.93, "s3"), ("C7, challenger 4348", 0.37, "s2"), ("T3, anchor M0083", 1.00, "s3"), ("T3, challenger 4348", 0.79, "s2"))
    hbars(c, X0, 24, [(a, b, cc, "") for a, b, cc in rows], 1.0, 360, rh=26, lw=170, fmt="{:.2f}")
    c.box(X0, 134, X1 - X0, 40, None, ("NEAR's whiskers taken away: the challenger loses 29 more C7 runs. Its new senses are not what costs it.",), "warn", 10.5)
    c.t(X0, 196, "The share of each file's 256 runs held. The NEAR home's nets beat M0083 head to head and fail these two floors.", 11, "dim")


def d_m5(c):
    import random
    rnd = random.Random(7)
    n = 14
    for j, (title, rho, x) in enumerate((("as training draws its dice", -0.05, X0 + 30), ("with common random numbers", 0.45, X0 + 400))):
        c.t(x + 120, 18, title, 11.5, "ink", "m")
        c.t(x, 36, "seed 11", 10.5, "dim")
        c.t(x + 240, 36, "seed 12", 10.5, "dim", "e")
        order = list(range(n))
        if rho < 0.2:
            rnd.shuffle(order)
        else:
            order = sorted(range(n), key=lambda k: k + rnd.uniform(-4, 4))
        for k in range(n):
            y1 = 48 + k * 11
            y2 = 48 + order.index(k) * 11
            top = k < n // 4
            c.dot(x + 8, y1, 3, "s1" if top else "dim")
            c.dot(x + 232, y2, 3, "s1" if order.index(k) < n // 4 else "dim")
            c.l(x + 11, y1, x + 229, y2, "s1" if top else "line", 1.4 if top else 1, op=0.9 if top else 0.6)
        c.t(x + 120, 222, "rank correlation %+.2f" % rho, 12, "ink", "m", 700)
    c.t(X0, 248, "Parents picked by both scorings: 117 of 512 today (128 by chance), 198 of 512 with common dice. Sketched with 14 members.", 10.5, "dim")


def d_attend(c):
    c.box(X0, 20, 170, 70, "M0083, the MLP", ("71-48-48-6", "6,102 genes"), None, 10.5)
    c.box(X0 + 220, 20, 200, 70, "ATTEND-plus", ("M0083's matrix, expanded;", "the heads' columns zero"), "on", 10.5)
    c.a(X0 + 172, 55, X0 + 218, 55, "expand")
    c.box(X0 + 470, 10, X1 - X0 - 470, 92, "What attention adds", ("23 sense tokens, 8 memory", "4 heads, each choosing", "which senses to read"), None, 10.5)
    c.a(X0 + 422, 55, X0 + 468, 55)
    c.chip(X0, 128, 200, 72, "24 of 24", "A5: files as M0083 played them", "ok")
    c.chip(X0 + 220, 128, 200, 72, "1.92e-6", "A4: the card against attend.py", "ok")
    c.chip(X0 + 440, 128, 232, 72, "1.36x", "A6: 85.2 s a generation, 62.4", "warn")


def d_compare(c):
    c.box(X0, 20, (X1 - X0) / 2 - 10, 110, "route-1: route-sight (best-first)", ("60% fewer hull tests, on the Mac", "the same answers, 24 of 24 files",
                                                                          "62.5 s a generation to 71.3 s: +14%", "dropped"), "warn", 10.5)
    c.box(X0 + (X1 - X0) / 2 + 10, 20, (X1 - X0) / 2 - 10, 110, "attend-off-1: the attend branch, off", ("built without ATTEND, against the pin",
                                                                                                   "the same answers, 24 of 24 files", "62.4 s and 62.4 s", "safe to merge"), "ok", 10.5)
    c.t(X0, 160, "A compare bench builds two sources, plays the anchor through the gauntlet with each, and times two generations.", 11, "dim")
    c.t(X0, 178, "A change that is only for speed must answer exactly as before; then the clock decides.", 11, "dim")


def d_memnoise(c):
    c.t(X0, 18, "Noise on the memory cells, 1,024 runs a file, seed 20261205, saskatchewan's card", 11, "ink")
    for i, (sd, t2, t3, tot) in enumerate(((0.02, 8, 0, "+0.0001"), (0.05, 14, 0, "−0.0009"), (0.1, 14, -645, "+0.0265"))):
        x = X0 + i * 172
        c.box(x, 30, 160, 150, "sd %.2f" % sd, ("loss %s" % tot,), "ok" if sd == 0.05 else ("warn" if sd == 0.1 else None), 10.5)
        c.t(x + 12, 90, "T2", 11, "ink")
        c.r(x + 36, 80, t2 * 4, 12, "s3", None, rx=2)
        c.t(x + 42 + t2 * 4, 90, "+%d runs" % t2, 10.5, "dim")
        c.t(x + 12, 120, "T3", 11, "ink")
        if t3:
            c.r(x + 36, 110, 110, 12, "s2", None, rx=2)
            c.t(x + 91, 140, "%d runs" % t3, 10.5, "s2", "m")
        else:
            c.t(x + 36, 120, "unchanged", 10.5, "dim")
    c.box(X0 + 520, 30, X1 - X0 - 520, 150, "Read", ("a little shaking", "frees T2, and", "T3 sets the limit:", "a case for noise", "in training (E5)"), None, 10.5)


def d_improve(c):
    done = (("the route's cost", "-44% GPU time a generation"), ("READY", "home to mend before a fight"), ("NEAR's 7 senses", "whiskers and the bend"),
            ("the lock and the pin", "M0083, brain-3, SENSES-71"), ("the census tools", "switches, the bench, two cards"), ("ATTEND-plus", "built and proved on a card"))
    nxt = (("E5: noise in training", "E2 and memnoise: brittle, T2"), ("M6: common dice", "M5: selection is a coin today"),
           ("N2: C7 and T3", "N1: not NEAR's senses"), ("T1: the ATTEND trial", "A4-A6: it plays as itself"))
    c.t(X0, 18, "Done since 3 December", 11.5, "ink")
    for i, (h, s) in enumerate(done):
        y = 28 + i * 30
        c.r(X0, y, 330, 24, "tile", "s3", 1.5, rx=4)
        c.t(X0 + 10, y + 16, h, 11.5, "ink", w=600)
        c.t(X0 + 150, y + 16, s, 10.5, "dim")
    c.t(X0 + 400, 18, "Next, and the test that asks for it", 11.5, "ink")
    for i, (h, s) in enumerate(nxt):
        y = 28 + i * 45
        c.r(X0 + 400, y, X1 - X0 - 400, 36, "tile", "s1", 1.5, rx=4)
        c.t(X0 + 410, y + 15, h, 11.5, "ink", w=600)
        c.t(X0 + 410, y + 30, s, 10.5, "dim")
    c.a(X0 + 332, 100, X0 + 398, 100)


# The register, in reading order: (function, levels lit in the outward-in panel, height, aria label).
R = [
    (d_map, (1, 2), 246, "The twelve tests in three groups: the card, the census tools, the training."),
    (d_nvcc, (1,), 226, "nvcc's stages: cudafe++ splits the file, cicc compiles the device code to PTX, ptxas to the card's code, g++ the host's; cicc and ptxas take the time."),
    (d_net, (5, 6), 272, "The net, animated: 71 senses in nine groups, two layers of 48, six outputs; the gate mixes the rules with the net; the memory comes back."),
    (d_train, (2, 3), 238, "How a net is trained on an island: 2,048 members, 256 duels each, the top quarter kept and mutated; the election and the floors."),
    (d_hello, (1,), 220, "The first test: a million pairs added on the card and checked on the host, none wrong."),
    (d_memfill, (1,), 232, "memfill: the card's memory as it held it, the pass's three stages, and the numbers."),
    (d_twocards, (1,), 250, "The same census on two cards, compared row by row: the anchor identical, the census within the noise."),
    (d_accept, (2, 4), 232, "The census build's acceptance: with no switch it plays as the training build on every file."),
    (d_census, (4, 5, 6), 228, "E1, animated: a group of senses dimmed, the same dice, and the anchor's loss for each group."),
    (d_e2, (5, 6), 232, "E2: the four kinds of wrong, drawn on one sense, and what they cost the anchor."),
    (d_e3, (5, 6), 226, "E3: the twelve rays and what turning, shuffling and mirroring them cost."),
    (d_n1, (3, 4), 206, "N1: the anchor and the challenger on C7 and T3, and NEAR's whiskers taken away."),
    (d_m5, (3,), 258, "M5, sketched: two scorings of one population, ranked; today the lines cross at random, with common dice they mostly agree."),
    (d_attend, (3, 6), 212, "ATTEND on the card: M0083 expanded into ATTEND-plus plays as itself, matches the reference, and costs 1.36 times a generation."),
    (d_compare, (3,), 190, "The two compare benches: route-sight answers the same but slower, and is dropped; the attend branch off costs nothing."),
    (d_memnoise, (4, 6), 192, "The memory's noise, by hand: sd 0.05 helps T2; sd 0.1 breaks T3."),
    (d_improve, (0, 2), 214, "The improvements: what was done since 3 December, and what each test asks for next."),
]


def main(a):
    if len(a) != 1:
        raise SystemExit(__doc__.split("\n\n")[0])
    out = a[0]
    os.makedirs(out, exist_ok=True)
    nt = os.path.join(HERE, "..", "..", "docs", "alpine-cuda", "logs", "nvtime-1.json")
    if os.path.exists(nt):
        import json
        T.update(json.load(open(nt)))
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    AD.DEFS = hm.DEFS
    for f in os.listdir(out):
        if f.startswith("d-") and f.endswith(".html"):
            os.remove(os.path.join(out, f))
    for num, (fn, on, H, aria) in enumerate(R, 1):
        cv = C(H)
        fn(cv)
        svg = AD.svg_of(cv, on, aria)
        open(os.path.join(out, "d-%03d.html" % num), "w").write(hm.frame(pf, svg, MOTION))
    print("%d diagrams" % len(R))


if __name__ == "__main__":
    main(sys.argv[1:])
