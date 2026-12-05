#!/usr/bin/env python3
"""shim_diagrams.py DIR -- the drawings of *Two Worlds on One Kernel* (docs/cuda-shim-lab-report.md).

Paul, 4 December 2026, once saskatchewan's RTX 4060 Ti trained beside its CPUs: "document. create visualizations.
describe the importantance. Write IEEE of this amazing feat of getting Cuda starting from 12.9 converted on Alpine Linux
using an Ubuntu Shim of libc. Describe in a outside in. eli5, tripple pass explanation IEEE style. List the equipment and
the goal of getting a trained net, adding new features of attention and matrix math of nets. Be very visual. draw
conceptual, and animate."

Conceptual drawings, full width (no outward-in panel: the first drawing IS the outward-in zoom), on the attention
report's canvas so the house's colours, boxes and arrows read the same in light and dark. Five are animated with CSS
inside the figure: the zoom from the fleet to one multiply, a call travelling from crucible down to the card, a matrix
times a vector, attention's weights moving between the tank's senses, and a generation's 2,048 members ranked. A reader
who asks for reduced motion sees each one still. Every number is the report's own; a sketch says so in its caption.

    python3 tools/report/shim_diagrams.py docs/cuda-shim
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


AD = load_mod("attention_diagrams", os.path.join(HERE, "attention_diagrams.py"))
C = AD.C
L, R = 20, 880          # the drawing's left and right edges: full width

MOTION = """<style>
@keyframes shm-in { 0%, 100% { stroke: var(--line); stroke-width: 1.3; } 6%, 16% { stroke: var(--s1); stroke-width: 3; } 24% { stroke: var(--line); stroke-width: 1.3; } }
@keyframes shm-lab { 0%, 100% { opacity: .45; } 6%, 16% { opacity: 1; } 24% { opacity: .45; } }
@keyframes shm-drop { 0% { transform: translateY(0); opacity: 0; } 5% { opacity: 1; } 90% { opacity: 1; } 100% { transform: translateY(var(--dy, 300px)); opacity: 0; } }
@keyframes shm-row { 0%, 100% { transform: translateY(0); } 92% { transform: translateY(var(--dy, 100px)); } }
@keyframes shm-cell { 0%, 100% { opacity: .2; } 8%, 20% { opacity: 1; } 30% { opacity: .2; } }
@keyframes shm-head { 0%, 100% { opacity: .12; } 10%, 28% { opacity: 1; } 38% { opacity: .12; } }
@keyframes shm-pulse { 0%, 100% { opacity: .35; } 50% { opacity: 1; } }
.plf .shm-in { animation: shm-in 9s ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .shm-lab { animation: shm-lab 9s ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .shm-drop { animation: shm-drop 4s ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .shm-row { animation: shm-row 6s steps(8, end) infinite; }
.plf .shm-cell { animation: shm-cell 6s linear infinite; animation-delay: var(--d, 0s); }
.plf .shm-head { animation: shm-head 6s ease-in-out infinite; animation-delay: var(--d, 0s); }
.plf .shm-pulse { animation: shm-pulse 2.4s ease-in-out infinite; animation-delay: var(--d, 0s); }
@media (prefers-reduced-motion: reduce) { .plf .shm-in, .plf .shm-lab, .plf .shm-drop, .plf .shm-row, .plf .shm-cell, .plf .shm-head, .plf .shm-pulse { animation: none; opacity: 1; transform: none; } }
</style>"""


def raw(c, s):
    c.o.append(s)


def svg_of(cv, aria):
    return '<svg viewBox="0 0 900 %d" role="img" aria-label="%s">%s%s</svg>' % (cv.H, AD.e(aria), AD.DEFS, "".join(cv.o))


# ---- 1. outside in: the fleet to one multiply (animated) ----------------------------------------------------------

LEVELS = (("the fleet", "nine machines, one Mac directing"), ("saskatchewan", "i7-13700F, 63 GB, Alpine 3.24"),
          ("two worlds, one kernel", "musl outside, glibc in /opt/cuda-root"), ("the card", "RTX 4060 Ti, 16 GB, 34 SMs"),
          ("one SM", "two blocks of 256 threads"), ("one thread", "one duel: two tanks, 1,200 steps"),
          ("one step of the net", "71 senses in, 6 answers out"), ("one multiply-add", "a weight times a sense, 6,102 a step"))


def d_zoom(c):
    n = len(LEVELS)
    for k, (name, sub) in enumerate(LEVELS):
        x, y = L + 22 * k, 10 + 26 * k
        w, h = (R - L) - 44 * k, c.H - 20 - 52 * k
        raw(c, '<rect class="shm-in" style="--d:%.2fs;fill:%s;stroke:var(--line);stroke-width:1.3" x="%d" y="%d" width="%d" height="%d" rx="8"/>' % (
            k * 1.0, "var(--tile)" if k == 0 else "none", x, y, w, h))
        raw(c, '<text class="shm-lab" style="--d:%.2fs;font-size:12.5px;font-weight:650;fill:var(--ink)" x="%d" y="%d">%s</text>' % (k * 1.0, x + 10, y + 16, AD.e(name)))
        raw(c, '<text class="shm-lab" style="--d:%.2fs;font-size:11px;fill:var(--dim)" x="%d" y="%d" text-anchor="end">%s</text>' % (k * 1.0, x + w - 10, y + 16, AD.e(sub)))
    yi = 10 + 26 * (n - 1)
    hi = c.H - 20 - 52 * (n - 1)
    c.t((L + R) / 2, yi + hi / 2 + 14, "y = tanh(W · x + b)", 20, "ink", "m", 700, mono=True)


# ---- 2. two worlds on one kernel ------------------------------------------------------------------------------------

def house(c, x, y, w, h, roof, title, lines, tone):
    c.path("M%d,%d L%d,%d L%d,%d Z" % (x - 8, y, x + w / 2, y - 46, x + w + 8, y), "s1" if tone == "on" else "s3", 1.6, fill="var(--tile)")
    c.t(x + w / 2, y - 14, roof, 12, "ink", "m", 650)
    c.box(x, y, w, h, title, lines, tone, 11)


def d_worlds(c):
    house(c, L + 30, 70, 360, 150, "Alpine (musl, apk)", "the machine's own world", (
        "BusyBox, OpenRC, Copal's desktop", "the kernel and its modules:", "NVIDIA's open module, built here", "glibc programs cannot start here"), None)
    house(c, R - 390, 70, 360, 150, "Ubuntu 24.04.5 (glibc, apt)", "/opt/cuda-root: a world in a folder", (
        "glibc 2.39, g++ 13, CUDA 12.9", "libcuda and nvidia-smi 595.45.04", "crucible's build and its runs", "entered through cuda-run"), "on")
    c.r(L, 236, R - L, 34, "s4", None, rx=6, op=0.25)
    c.t((L + R) / 2, 258, "ONE KERNEL: linux-lts 6.18.66, Alpine's, shared by both worlds", 12.5, "ink", "m", 700)
    c.a(L + 396, 140, R - 396, 140, on=True)
    c.t((L + R) / 2, 128, "bubblewrap", 11, "s1", "m", 650)
    c.t((L + R) / 2, 160, "/ becomes", 10, "dim", "m")
    c.t((L + R) / 2, 173, "the folder", 10, "dim", "m")
    c.t((L + R) / 2, 296, "the card is reached from both through /dev/nvidia0: the ioctl crosses no world, only the kernel", 11, "dim", "m")


# ---- 3. the kernel's half -----------------------------------------------------------------------------------------

def d_kernel(c):
    rows = (("nvidia-src@testing 595.45.04", "NVIDIA's open kernel module source, Alpine's package", None),
            ("akms 0.3.0 + gcc 15.2", "compiled on the machine for linux-lts 6.18.66 (the boot service rebuilds for a new kernel)", None),
            ("nvidia.ko, nvidia-uvm, -modeset, -drm", "loaded at boot by the alpine-cuda service; nouveau blocked", "on"),
            ("GSP firmware: gsp_ga10x.bin", "cut from NVIDIA's .run; the card's own processor runs it", "warn"),
            ("/dev/nvidiactl, /dev/nvidia0, /dev/nvidia-uvm", "made by mknod at boot (195,255; 195,0; the uvm major)", "ok"))
    for i, (h, s, tone) in enumerate(rows):
        y = 14 + i * 52
        c.box(L + 60, y, R - L - 120, 42, h, (s,), tone, 10.5)
        if i:
            c.a((L + R) / 2, y - 9, (L + R) / 2, y - 1)
    c.t(L + 30, 150, "kernel", 11, "dim", "m")
    c.t(L + 30, 164, "space", 11, "dim", "m")


# ---- 4. a call, travelling down (animated) ------------------------------------------------------------------------

STACK = (("crucible (a glibc program)", "inside the shim: cudaMalloc, a kernel launch", "on"),
         ("libcuda.so.595.45.04", "/opt/cuda-root/opt/nvidia/595.45.04/lib: the user's half of the driver", "on"),
         ("ioctl() on /dev/nvidia0", "the one door between the worlds: a system call", None),
         ("nvidia.ko 595.45.04", "Alpine's kernel, the open module", "ok"),
         ("GSP firmware on the card", "the card's own processor takes the work", "ok"),
         ("34 SMs, 4,352 cores", "the kernel runs: 524,288 duels a generation", "warn"))


def d_call(c):
    x0, w = L + 210, 440
    for i, (h, s, tone) in enumerate(STACK):
        y = 12 + i * 48
        c.box(x0, y, w, 38, h, (s,), tone, 10.5)
    c.t(L + 100, 40, "glibc world", 11.5, "s1", "m", 650)
    c.t(L + 100, 56, "(the shim)", 10.5, "dim", "m")
    c.t(L + 100, 136, "the border", 11.5, "s2", "m", 650)
    c.t(L + 100, 200, "Alpine's kernel", 11.5, "s3", "m", 650)
    c.t(L + 100, 260, "the card", 11.5, "s4", "m", 650)
    c.l(L + 190, 107, R - 20, 107, "s2", 1.4, dash="5 5")
    for k in range(3):
        raw(c, '<circle class="shm-drop" style="--d:%.2fs;--dy:250px;fill:var(--s4)" cx="%d" cy="20" r="7"/>' % (k * 1.33, x0 + w + 40))
    c.t(x0 + w + 40, 292, "a call", 10.5, "dim", "m")


# ---- 5. four runs, two bugs, one boot -----------------------------------------------------------------------------

def d_timeline(c):
    ev = (("18:55", "run 1", "apt: not signed", "warn", "/tmp: --perms 1777"),
          ("18:58", "run 3", "68 packages in", None, "the cuda link: -L"),
          ("19:01", "run 4", "CUDA mode installed", "ok", ""),
          ("19:06", "the boot", "nvidia 595.45.04 loaded", "ok", ""),
          ("19:07", "the test", "0 of 1,048,576 sums wrong", "ok", ""),
          ("19:15", "memfill", "15.18 GiB, 0 wrong", "ok", ""),
          ("19:22", "two cards", "the anchor identical on 24 files", "ok", ""),
          ("20:08", "full tilt", "CPU and card both work", "on", ""))
    n = len(ev)
    y = 70
    c.l(L + 70, y, R - 70, y, "line", 2)
    step = (R - L - 140) / (n - 1)
    for i, (t, name, what, tone, fix) in enumerate(ev):
        x = L + 70 + i * step
        c.dot(x, y, 7, {"warn": "s2", "ok": "s3", "on": "s1", None: "s4"}[tone])
        c.t(x, y - 18, t, 11, "ink", "m", 650)
        c.t(x, y - 34, name, 11, "dim", "m")
        yy = y + 26 + (i % 2) * 52
        c.l(x, y + 8, x, yy - 12, "line", 1)
        c.t(x, yy, what, 10.5, "ink", "m")
        if fix:
            c.t(x, yy + 15, "fixed: " + fix, 10, "s2", "m")
    c.t(L, c.H - 8, "4 December 2026, local time; the full logs are in docs/alpine-cuda/logs/ (an archive, never edited)", 10.5, "dim")


# ---- 6. what the card does: a generation's time on each card ------------------------------------------------------

def d_speed(c):
    rows = (("GTX 1070 Ti · boburner · 19 SMs", 63.2, "s3"), ("GTX 1080 · whitewolf · 20 SMs", 52.6, "s3"),
            ("GTX 1080 Ti · calber · 28 SMs", 37.7, "s3"), ("RTX 4060 Ti · saskatchewan · 34 SMs", 21.9, "s1"))
    c.t(L, 18, "Seconds a generation's play takes, the NEAR home (2,048 members × 256 duels); medians of 100 or 10 generations", 11, "ink")
    for i, (lab, v, col) in enumerate(rows):
        y = 34 + i * 40
        c.t(L + 250, y + 18, lab, 12, "ink", "e")
        raw(c, '<rect class="shm-pulse" style="--d:%.1fs;fill:var(--%s)" x="%d" y="%d" width="%.1f" height="24" rx="3"/>' % (i * 0.3, col, L + 262, y + 2, v * 8.5))
        c.t(L + 270 + v * 8.5, y + 19, "%.1f s" % v, 12, "ink", w=650)
    c.t(L, 214, "The 4060 Ti, from whitewolf's own population (generation 276,000): 2.4 times the 1080's pace, 2.9 times the 1070 Ti's.", 11, "dim")


# ---- 7. the memory, filled -------------------------------------------------------------------------------------------

def d_memory(c):
    tot = 16380.0
    x = L
    for lab, v, col in (("driver and GSP", 686, "same"), ("memfill: 15.18 GiB in 16 pieces of 1 GiB", 15416, "s1"), ("", 278, "s4")):
        w = (R - L) * v / tot
        c.r(x, 24, w, 40, col, "line", 1, rx=3)
        if w > 200:
            c.t(x + 12, 49, lab, 12, "ink", w=650)
        x += w
    c.t(L, 86, "16,380 MiB on the card; 15,694 in use for a minute (96%); 473 passes write and read every word", 11, "dim")
    for i, (big, small) in enumerate((("1.93 T", "words checked"), ("0", "wrong"), ("245 GB/s", "written"), ("269 GB/s", "read; 288 rated"))):
        c.chip(L + i * 218, 104, 206, 64, big, small, "ok" if big == "0" else None)


# ---- 8. the matrix times the vector (animated) --------------------------------------------------------------------

def d_matrix(c):
    rows, cols = 8, 12
    cx, cy, s = L + 300, 40, 18
    c.t(L + 40, 26, "x: the senses", 11.5, "ink", "m")
    for j in range(cols):
        c.r(L + 30, cy + j * 13, 20, 10, "s3", None, rx=2, op=0.85)
    c.t(L + 40, cy + cols * 13 + 14, "71 of them", 10.5, "dim", "m")
    c.t(cx + cols * s / 2, 26, "W: 48 × 71 weights (8 × 12 drawn)", 11.5, "ink", "m")
    for i in range(rows):
        for j in range(cols):
            v = math.sin(i * 1.7 + j * 0.9) * math.cos(i * 0.4 - j * 0.3)
            c.r(cx + j * s, cy + i * s, s - 3, s - 3, "s1" if v > 0 else "s2", None, rx=2, op=0.25 + 0.6 * abs(v))
    raw(c, '<rect class="shm-row" style="--dy:%dpx;fill:none;stroke:var(--s4);stroke-width:2.5" x="%d" y="%d" width="%d" height="%d" rx="3"/>' % (
        rows * s, cx - 3, cy - 3, cols * s + 3, s + 3))
    c.t(cx + cols * s + 40, cy + rows * s / 2 + 4, "×  x  +  b  →  tanh  →", 14, "ink", "s", 650, mono=True)
    ox = cx + cols * s + 260
    c.t(ox + 10, 26, "y: 48 units", 11.5, "ink", "m")
    for i in range(rows):
        raw(c, '<rect class="shm-cell" style="--d:%.2fs;fill:var(--s4)" x="%d" y="%d" width="20" height="%d" rx="2"/>' % (i * 0.75, ox, cy + i * s, s - 3))
    c.t(L, c.H - 34, "Each row of W meets every sense once: 71 multiply-adds make one unit, 48 units make a layer. Two layers of 48 and the", 11, "dim")
    c.t(L, c.H - 18, "six outputs make 71×48 + 48×48 + 48×6 = 6,000 multiply-adds a step; the card does 23 million steps a second.", 11, "dim")


# ---- 9. attention: where the tank looks (animated) ----------------------------------------------------------------

def d_attention(c):
    cx, cy = L + 190, 150
    AD.tank(c, cx, cy, 1.4)
    toks = [(-90, "enemy"), (-45, "pillbox"), (0, "wall ahead"), (45, "route"), (90, "shell"), (135, "crate"), (180, "depot"), (225, "memory")]
    heads = ((0, 2, 4), (1, 3), (5, 6, 7), (0, 1))
    for i, (deg, name) in enumerate(toks):
        a = math.radians(deg)
        x, y = cx + 120 * math.cos(a), cy + 110 * math.sin(a)
        for h, picks in enumerate(heads):
            if i in picks:
                raw(c, '<line class="shm-head" style="--d:%.2fs;stroke:var(--%s);stroke-width:%d" x1="%d" y1="%d" x2="%.1f" y2="%.1f"/>' % (
                    h * 1.5, ("s1", "s2", "s3", "s4")[h], 3 + (i % 2), cx, cy, x, y))
        c.dot(x, y, 9, "tile", stroke="line")
        c.t(x, y + (24 if math.sin(a) >= 0 else -16), name, 10.5, "ink", "m")
    bx = L + 420
    c.box(bx, 14, R - bx, 120, "Four heads, four questions", ("each head scores every sense token,", "softmax turns the scores into shares,",
                                                              "and the shares weigh what is read:", "the tank chooses where to look"), "on", 10.5)
    c.box(bx, 150, R - bx, 120, "In numbers (ATTEND-plus)", ("23 sense tokens + 8 remembered moments", "4 heads, latent 8, a temperature gene",
                                                           "8,298 genes against the MLP's 6,102", "1.36 times a generation's time"), None, 10.5)


# ---- 10. a generation's members, ranked (animated) ----------------------------------------------------------------

def d_generation(c):
    import random
    rnd = random.Random(3)
    cols, rows, s = 64, 16, 8.2
    c.t(L, 18, "One generation: 2,048 members (drawn 1,024), each the mean of 256 duels; the top quarter become the parents", 11, "ink")
    for k in range(cols * rows):
        x, y = L + (k % cols) * s * 1.6, 30 + (k // cols) * s * 1.25
        top = rnd.random() < 0.25
        if top:
            raw(c, '<circle class="shm-pulse" style="--d:%.2fs;fill:var(--s1)" cx="%.1f" cy="%.1f" r="3.2"/>' % (rnd.random() * 2.4, x + 4, y + 4))
        else:
            c.dot(x + 4, y + 4, 3.2, "dim", op=0.5)
    c.t(L, c.H - 8, "524,288 duels a generation, all at once on the card: one thread a duel, 2 blocks of 256 on each SM", 10.5, "dim")


# ---- 11. the goal: a trained net ----------------------------------------------------------------------------------

def d_goal(c):
    xs, w = AD.flow(c, 20, 84, (
        ("the game", ("treadcore's tanks,", "pillboxes, bases")),
        ("the fleet", ("islands train nets", "on four cards")),
        ("the election", ("floors held, a step", "on the yardstick")),
        ("a trained net", ("plays treadcore", "as a champion"))), labels=("train", "judge", "elect"), x0=L, x1=R)
    c.box(L, 128, (R - L) / 3 - 10, 112, "Now: the MLP", ("71-48-48-6, 6,102 weights", "M0083, the anchor since", "30 November"), None, 10.5)
    c.box(L + (R - L) / 3 + 5, 128, (R - L) / 3 - 10, 112, "On trial: attention", ("ATTEND-plus, 8,298 genes", "on boburner since 19:54,", "4 December"), "on", 10.5)
    c.box(L + 2 * (R - L) / 3 + 10, 128, (R - L) / 3 - 10, 112, "This card's part", ("the lab card: M6 by hand", "2.4x a 1080's pace;", "the same answers"), "ok", 10.5)


# ---- 12. why it matters ----------------------------------------------------------------------------------------------

def d_matters(c):
    pts = (("a fourth card, and the fastest", "21.9 s a generation against 37.7 to 63.2", "s1"),
           ("nothing reinstalled", "Copal stays Alpine; `revert` gives the desktop back", "s3"),
           ("the same answers", "the anchor's 24 files identical to a Pascal card's", "s3"),
           ("a lab beside the line", "M6's two runs, without touching the queue", "s4"),
           ("CPU and GPU together", "24 threads in the queue and the card in the lab", "s1"),
           ("a pattern for the fleet", "any musl machine, any glibc program, one shim", "s2"))
    for i, (h, s, col) in enumerate(pts):
        x = L + (i % 3) * ((R - L) / 3)
        y = 14 + (i // 3) * 104
        c.r(x + 4, y, (R - L) / 3 - 12, 92, "tile", col, 2, rx=6)
        c.t(x + 18, y + 30, h, 13, "ink", w=650)
        words = s.split(" ")
        line, yy = "", y + 54
        for wd in words:
            if len(line) + len(wd) > 34:
                c.t(x + 18, yy, line.strip(), 11, "dim")
                line, yy = "", yy + 16
            line += wd + " "
        c.t(x + 18, yy, line.strip(), 11, "dim")


R_ = [
    (d_zoom, 470, "Outside in, animated: the fleet, saskatchewan, its two worlds on one kernel, the card, one SM, one thread, one step of the net, one multiply-add; each lit in turn."),
    (d_worlds, 312, "Two worlds on one kernel: Alpine's musl world and Ubuntu's glibc world in a folder, joined by bubblewrap, sharing linux-lts 6.18.66."),
    (d_kernel, 276, "The kernel's half: NVIDIA's open module compiled on the machine, its firmware, and the device files made at boot."),
    (d_call, 312, "A call travelling down, animated: from crucible in the glibc world through libcuda and one ioctl into Alpine's kernel and onto the card."),
    (d_timeline, 196, "The evening, as a timeline: four install runs and their two bugs, the boot, the test, the full card, two cards agreeing, full tilt."),
    (d_speed, 226, "A generation's play on each of the fleet's four cards: the 4060 Ti at 21.9 seconds."),
    (d_memory, 182, "The card's memory as memfill held it, and the minute's numbers."),
    (d_matrix, 300, "The matrix times the vector, animated: one row of weights meets the senses, a unit lights, and the band moves down."),
    (d_attention, 290, "Attention, animated (a sketch): four heads each weigh the tank's sense tokens differently; the numbers are ATTEND-plus's."),
    (d_generation, 226, "A generation's members, animated (a sketch): the top quarter pulse as the parents."),
    (d_goal, 252, "The goal: from the game through the fleet and the election to a trained net; the MLP now, attention on trial, and this card's part."),
    (d_matters, 222, "Why it matters, in six parts."),
]


def main(a):
    if len(a) != 1:
        raise SystemExit(__doc__.split("\n\n")[0])
    out = a[0]
    os.makedirs(out, exist_ok=True)
    pf = load_mod("placement_fleet", os.path.join(HERE, "placement_fleet.py"))
    hm = load_mod("house", os.path.join(HERE, "house.py"))
    AD.DEFS = hm.DEFS
    for f in os.listdir(out):
        if f.startswith("d-") and f.endswith(".html"):
            os.remove(os.path.join(out, f))
    for num, (fn, H, aria) in enumerate(R_, 1):
        cv = C(H)
        fn(cv)
        open(os.path.join(out, "d-%03d.html" % num), "w").write(hm.frame(pf, svg_of(cv, aria), MOTION))
    print("%d drawings" % len(R_))


if __name__ == "__main__":
    main(sys.argv[1:])
