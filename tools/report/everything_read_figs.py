#!/usr/bin/env python3
"""everything_read_figs.py OUT_DIR [sim PAGE.html]

The animated diagrams of *Everything Read* (docs/everything-read-lab-report.md): two for each paragraph of the three
passes, from the five-year-old to the engineer, in UML, OUTSIDE IN (Paul, 6 December: "two diagrams per paragraph,
animated and multi-pass, starting with ELI5 ... to the technical engineer with formulas ... UML showing outside in:
the big picture, then drill down"). Each is a short silent loop (dN.mp4) with its last frame as its poster (dN.png),
so the page shows the finished diagram and plays it, and the read-along zooms to it and plays it full screen.

A MAP OF THE LEVELS stands in every diagram's top right: four nested frames, context, flow, parts, time, the one this
diagram draws lit, so each shows where it sits in the whole as it drills down.

`sim PAGE.html` also draws sim.png: a read-along's timeline as the voice lengthens it, computed before a frame is
drawn (the same functions teleprompt.py renders from), so the simulation is the film's own plan.

Frames are SVG through film.py (rsvg-convert a core each, FFmpeg). Plain Python.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film as F  # noqa: E402
from film import clamp, seg, lerp, esc  # noqa: E402

W, H, FPS, LEN = 1280, 720, 24, 9.0
BG, PLATE, INK, DIM, FAINT = "#111318", "#1a1d24", "#ece9e1", "#8f8c84", "#3a3d45"
BLUE, GREEN, YEL, RED, LAV = "#58c4dd", "#83c167", "#f4d35e", "#fc6255", "#b9a8e8"
PAGE, PAGEINK = "#f3ead6", "#9b927f"
SANS, MONO = "Helvetica Neue, Helvetica, Arial, sans-serif", "Menlo, monospace"
LEVELS = ("context", "flow", "parts", "time")

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
        '<marker id="ahy" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>') % (DIM, YEL)


def text(x, y, s, size=20, fill=INK, op=1.0, anchor="start", weight=400, font=SANS, italic=False):
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%.1f" fill="%s" fill-opacity="%.3f" text-anchor="%s" font-weight="%d"%s>%s</text>' % (
        x, y, font, size, fill, clamp(op), anchor, weight, ' font-style="italic"' if italic else "", esc(s))


def drawn(path_len, p):
    """stroke-dasharray for a line drawn from nothing to whole as p goes 0 to 1."""
    p = clamp(p)
    return 'stroke-dasharray="%.1f %.1f" stroke-dashoffset="%.1f"' % (path_len, path_len, path_len * (1 - p))


def box(x, y, w, h, label, t, a, color=BLUE, sub="", size=19, lit=0.0, rx=10, fill=PLATE):
    op = seg(t, a, a + 0.5)
    if op <= 0:
        return ""
    s = '<g opacity="%.3f">' % op
    s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (
        x, y, w, h, rx, fill, color if lit <= 0 else YEL, 2 + 2 * clamp(lit))
    if lit > 0:
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" fill-opacity="%.3f"/>' % (x, y, w, h, rx, YEL, 0.12 * clamp(lit))
    lines = label.split("\n")
    y0 = y + h / 2 - (len(lines) - 1) * size * 0.62 + size * 0.35 - (size * 0.55 if sub else 0)
    for i, l in enumerate(lines):
        s += text(x + w / 2, y0 + i * size * 1.24, l, size, INK, 1, "middle", 600)
    if sub:
        s += text(x + w / 2, y0 + len(lines) * size * 1.24 - 2, sub, size * 0.72, DIM, 1, "middle", 400, MONO)
    return s + "</g>"


def arrow(x1, y1, x2, y2, t, a, b=None, color=DIM, label="", lx=0, ly=-8, dashed=False):
    b = b if b is not None else a + 0.6
    p = seg(t, a, b)
    if p <= 0:
        return ""
    L = math.hypot(x2 - x1, y2 - y1)
    s = '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.2" %s%s/>' % (
        x1, y1, x1 + (x2 - x1) * p, y1 + (y2 - y1) * p, color, 'marker-end="url(#ah)"' if p > 0.98 else "",
        ' stroke-dasharray="7 6"' if dashed else "")
    if label:
        s += text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, 14, DIM, seg(t, b - 0.2, b + 0.3), "middle", 400, MONO)
    return s


def frame(title, kicker, level, body, t, caption=""):
    """The plate every diagram stands on: its pass and title top left, the map of levels top right, a caption."""
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s' % (W, H, W, H, DEFS)
    s += '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)
    s += text(56, 62, kicker.upper(), 15, YEL, seg(t, 0, 0.4), "start", 700)
    s += text(56, 98, title, 30, INK, seg(t, 0.1, 0.6), "start", 600)
    # The map of the levels: four nested frames, the big picture outermost; this diagram's level lit.
    mx, my, mw, mh = W - 310, 34, 200, 104
    for i, name in enumerate(LEVELS):
        on = (i + 1) == level
        ins = i * 11
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="none" stroke="%s" stroke-width="%.1f" stroke-opacity="%.2f"/>' % (
            mx + ins, my + ins, mw - 2 * ins, mh - 2 * ins, YEL if on else FAINT, 2.4 if on else 1.2, 1 if on else 0.9)
        s += text(mx + mw + 8, my + 14 + i * 26, name, 13, YEL if on else DIM, 1, "start", 700 if on else 400)
    s += body
    if caption:
        s += '<rect x="40" y="%d" width="%d" height="46" rx="8" fill="%s" opacity="%.3f"/>' % (H - 72, W - 80, PLATE, seg(t, 0.4, 0.9))
        s += text(W / 2, H - 42, caption, 19, INK, seg(t, 0.5, 1.0), "middle")
    return s + "</svg>"


# ---- pass 1, ELI5 -------------------------------------------------------------------------------------------------

D1_WORDS = "The page moves up as the voice reads it.".split()


def d1(t):
    """A screen with a page in it, a yellow reading line, the page sliding up as the lines it reaches light; a voice."""
    sx, sy, sw, sh = 110, 160, 600, 380
    off = t * 34
    b = '<rect x="%d" y="%d" width="%d" height="%d" rx="18" fill="#0a0b0e" stroke="%s" stroke-width="3"/>' % (sx - 14, sy - 14, sw + 28, sh + 28, FAINT)
    b += '<clipPath id="scr"><rect x="%d" y="%d" width="%d" height="%d" rx="8"/></clipPath><g clip-path="url(#scr)">' % (sx, sy, sw, sh)
    b += '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (sx, sy, sw, sh, PAGE)
    line_y = sy + sh / 3
    for i in range(22):
        y = sy + 40 + i * 30 - off
        if y < sy - 20 or y > sy + sh + 20:
            continue
        wv = 380 + 140 * ((i * 37) % 5) / 4.0 if i % 6 else 260
        near = clamp(1 - abs(y - line_y) / 22)
        past = y < line_y - 10
        col = YEL if near > 0.3 else (PAGEINK if not past else "#c9bfa6")
        b += '<rect x="%d" y="%.1f" width="%.1f" height="11" rx="5" fill="%s"/>' % (sx + 40, y, wv if i % 6 else 200, col)
        if i % 6 == 0:
            b += '<rect x="%d" y="%.1f" width="120" height="14" rx="5" fill="%s"/>' % (sx + 40, y - 2, "#6d6453" if not near else YEL)
    b += '</g><line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="3" opacity="0.9"/>' % (sx - 30, line_y + 5, sx + sw + 30, line_y + 5, YEL)
    b += text(sx - 34, line_y + 10, "read", 15, YEL, 1, "end", 700)
    # The voice: a speaker, its waves, and the words as they are said.
    vx, vy = 900, 330
    b += '<path d="M%d,%d h28 l40,-34 v108 l-40,-34 h-28 z" fill="%s"/>' % (vx - 60, vy - 20, INK)
    for k in range(3):
        ph = (t * 2.2 - k * 0.33) % 1.0
        b += '<path d="M%d,%d a%d,%d 0 0,1 0,%d" fill="none" stroke="%s" stroke-width="4" opacity="%.2f"/>' % (
            vx + 26 + k * 26, vy - 26 - k * 14, 30 + k * 14, 30 + k * 14, 52 + k * 28, BLUE, 0.25 + 0.75 * (1 - ph))
    n = int(clamp((t - 0.6) / 5.6) * len(D1_WORDS) + 0.999)
    words = " ".join(D1_WORDS[:n])
    b += '<rect x="780" y="430" width="420" height="86" rx="14" fill="%s" stroke="%s" stroke-width="2"/>' % (PLATE, BLUE)
    b += text(990, 470, words[:24] if len(words) > 24 else words, 22, INK, 1, "middle", 600)
    if len(words) > 24:
        b += text(990, 500, words[24:].strip(), 22, INK, 1, "middle", 600)
    return frame("The page reads itself to you", "Pass 1 · like you are five · the big picture", 1, b, t,
                 "The voice reads one line at a time, and the page waits for it before it moves on.")


def d2(t):
    """A page with a small dark film; the film grows to fill the screen, plays, and goes back."""
    sx, sy, sw, sh = 260, 140, 760, 428
    fx, fy, fw, fh = sx + 430, sy + 150, 240, 135
    z = min(seg(t, 1.4, 2.4), 1 - seg(t, 6.3, 7.3))
    x, y, w, h = lerp(fx, sx, z), lerp(fy, sy, z), lerp(fw, sw, z), lerp(fh, sh, z)
    b = '<rect x="%d" y="%d" width="%d" height="%d" rx="18" fill="#0a0b0e" stroke="%s" stroke-width="3"/>' % (sx - 14, sy - 14, sw + 28, sh + 28, FAINT)
    b += '<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="%s"/>' % (sx, sy, sw, sh, PAGE)
    for i in range(11):
        yy = sy + 36 + i * 34
        if fy - 20 < yy < fy + fh + 14:
            b += '<rect x="%d" y="%d" width="%d" height="11" rx="5" fill="%s"/>' % (sx + 40, yy, 340, PAGEINK)
        else:
            b += '<rect x="%d" y="%d" width="%d" height="11" rx="5" fill="%s"/>' % (sx + 40, yy, 600 - (i * 53) % 160, PAGEINK)
    b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#0e1013" stroke="%s" stroke-width="2"/>' % (x, y, w, h, 6 * (1 - z) + 2, BLUE)
    play = seg(t, 2.4, 6.3, ease=lambda p: p)
    if 0 < play < 1 or z > 0.02:
        # The little film: a tank crossing a field to a yellow flag.
        k = w / sw
        gx = x + (60 + 560 * play) * k
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (gx, y + 250 * k, 70 * k, 40 * k, 6 * k, GREEN)
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (gx + 50 * k, y + 262 * k, 50 * k, 10 * k, GREEN)
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f"/>' % (x + 680 * k, y + 180 * k, x + 680 * k, y + 300 * k, INK, 3 * k)
        b += '<path d="M%.1f,%.1f l%.1f,%.1f l%.1f,%.1f z" fill="%s"/>' % (x + 680 * k, y + 180 * k, 60 * k, 20 * k, -60 * k, 20 * k, YEL)
    if z < 0.05:
        b += '<path d="M%.1f,%.1f l24,14 l-24,14 z" fill="%s"/>' % (x + w / 2 - 10, y + h / 2 - 14, INK)
    for i, (word, a, c) in enumerate((("it grows", 1.4, 2.4), ("it plays", 2.4, 6.3), ("it goes back", 6.3, 7.3))):
        on = 1.0 if a <= t < c + 0.4 else 0.35
        b += text(400 + i * 240, 620, word, 24, YEL if on == 1.0 else DIM, seg(t, a - 0.6, a), "middle", 700)
    return frame("A movie on the page grows to fill the screen", "Pass 1 · like you are five · the big picture", 1, b, t, "")


# ---- pass 2, the layperson: UML use cases (the big picture), then the activity (the flow) ------------------------

def actor(x, y, label, op, color=INK):
    s = '<g opacity="%.3f" stroke="%s" stroke-width="3" fill="none">' % (op, color)
    s += '<circle cx="%d" cy="%d" r="14"/><line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x, y, x, y + 14, x, y + 58)
    s += '<line x1="%d" y1="%d" x2="%d" y2="%d"/><line x1="%d" y1="%d" x2="%d" y2="%d"/><line x1="%d" y1="%d" x2="%d" y2="%d"/></g>' % (
        x - 26, y + 30, x + 26, y + 30, x, y + 58, x - 20, y + 90, x, y + 58, x + 20, y + 90)
    return s + text(x, y + 118, label, 17, color, op, "middle", 600)


USES = [("Write the report", 455, 205), ("Read it aloud", 640, 290), ("Zoom to each film", 825, 205),
        ("Hear it back", 455, 410), ("Take it to YouTube", 825, 410)]


def d3(t):
    """UML use cases: who uses the read-along, for what. The outermost level."""
    bx, by, bw, bh = 320, 150, 640, 360
    b = '<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="none" stroke="%s" stroke-width="2.4" %s/>' % (
        bx, by, bw, bh, INK, drawn(2 * (bw + bh), seg(t, 0.2, 1.2)))
    b += text(bx + bw - 16, by + bh - 14, "«system» the read-along", 16, DIM, seg(t, 0.8, 1.3), "end", 600, MONO)
    hi = int((t - 5.4) / 0.7) if t >= 5.4 else -1
    for i, (name, x, y) in enumerate(USES):
        op = seg(t, 1.2 + i * 0.4, 1.7 + i * 0.4)
        lit = 1.0 if i == hi else 0.0
        b += '<ellipse cx="%d" cy="%d" rx="112" ry="38" fill="%s" stroke="%s" stroke-width="%.1f" opacity="%.3f"/>' % (
            x, y, PLATE if not lit else "#2b2a1f", YEL if lit else BLUE, 3.5 if lit else 2.2, op)
        b += text(x, y + 7, name, 18, INK, op, "middle", 600)
    b += actor(170, 200, "Paul, who writes", seg(t, 0.6, 1.2))
    b += actor(1110, 260, "the viewer", seg(t, 0.8, 1.4))
    b += actor(170, 400, "the narrator", seg(t, 1.0, 1.6), BLUE)
    links = [((196, 236), USES[0]), ((196, 236), USES[4]), ((196, 436), USES[1]), ((196, 436), USES[3]),
             ((1084, 296), USES[1]), ((1084, 296), USES[2])]
    for k, ((x1, y1), (_, x2, y2)) in enumerate(links):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ex, ey = x2 - dx / L * 114, y2 - dy / L * 40
        b += '<line x1="%d" y1="%d" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.8" %s/>' % (
            x1, y1, ex, ey, DIM, drawn(math.hypot(ex - x1, ey - y1), seg(t, 3.4 + k * 0.3, 4.2 + k * 0.3)))
    return frame("Who uses it, and for what", "Pass 2 · for everyone · UML use cases: the outside", 1, b, t,
                 "Paul writes; the narrator reads it aloud and hears it back; the viewer watches every film up close.")


ACT = {"start": (110, 330), "next": (270, 330), "dec": (470, 330),
       "say": (720, 170), "fig": (720, 290), "film": (720, 420), "end": (720, 560), "stop": (960, 560)}
FLOW = [  # the token's road: words, then a figure, then a film, then the end
    [(110, 330), (205, 330), (420, 330), (470, 290), (470, 170), (620, 170), (840, 170), (900, 170), (900, 96), (270, 96), (270, 300)],
    [(270, 330), (420, 330), (470, 290), (620, 290), (840, 290), (900, 290), (900, 96), (270, 96), (270, 300)],
    [(270, 330), (420, 330), (470, 380), (470, 420), (560, 420), (1180, 420), (1180, 96), (270, 96), (270, 300)],
    [(270, 330), (420, 330), (470, 380), (470, 560), (620, 560), (930, 560)],
]


def along(pts, p):
    d = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    goal, acc = clamp(p) * sum(d), 0.0
    for i, L in enumerate(d):
        if acc + L >= goal:
            q = (goal - acc) / max(L, 1e-6)
            return lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)
        acc += L
    return pts[-1]


def d4(t):
    """UML activity: what happens to each block of the page, in order. One level in."""
    b = '<circle cx="110" cy="330" r="16" fill="%s" opacity="%.3f"/>' % (INK, seg(t, 0.2, 0.6))
    b += arrow(128, 330, 205, 330, t, 0.4)
    b += box(205, 300, 130, 60, "Next block", t, 0.5, BLUE, size=18)
    b += arrow(335, 330, 420, 330, t, 0.9)
    op = seg(t, 1.0, 1.5)
    b += '<path d="M470,282 L518,330 L470,378 L422,330 z" fill="%s" stroke="%s" stroke-width="2.2" opacity="%.3f"/>' % (PLATE, LAV, op)
    b += text(470, 336, "what is it?", 13, LAV, op, "middle", 600)
    for (lab, y, name, sub), a in zip((("[words]", 170, "Say it; the page waits", "d = max(d_page, s + 0.75)"),
                                       ("[figure]", 290, "Hold it; say its caption", "a look: 3 s + words"),
                                       ("[film]", 420, "Caption, zoom in, play\nin its own voice, zoom out", "Z = 0.9 s each way"),
                                       ("[end]", 560, "Hold 3 s", "then stop")), (1.4, 1.9, 2.4, 2.9)):
        b += '<path d="M470,%d L470,%d L612,%d" fill="none" stroke="%s" stroke-width="2" %s/>' % (
            282 if y < 330 else 378, y, y, DIM, drawn(abs(y - 330) + 150, seg(t, a, a + 0.5)))
        b += text(482, y - 10 if y != 330 else y - 10, lab, 14, LAV, seg(t, a + 0.2, a + 0.6), "start", 600, MONO)
        b += box(612, y - 34 if "\n" not in name else y - 46, 300 if y != 560 else 160, 68 if "\n" not in name else 92, name, t, a + 0.3, GREEN if y != 420 else YEL, sub, 17)
    b += '<path d="M912,170 H930 V96 H270 V300" fill="none" stroke="%s" stroke-width="1.8" %s/>' % (DIM, drawn(1300, seg(t, 3.2, 4.0)))
    b += '<path d="M912,290 H930" fill="none" stroke="%s" stroke-width="1.8" opacity="%.3f"/>' % (DIM, seg(t, 3.2, 3.6))
    b += '<path d="M912,420 H1180 V96 H930" fill="none" stroke="%s" stroke-width="1.8" %s/>' % (DIM, drawn(900, seg(t, 3.2, 4.0)))
    b += text(600, 90, "back for the next block", 13, DIM, seg(t, 3.8, 4.2), "middle", 400, MONO)
    b += arrow(772, 560, 920, 560, t, 3.0)
    b += '<circle cx="940" cy="560" r="18" fill="none" stroke="%s" stroke-width="3" opacity="%.3f"/><circle cx="940" cy="560" r="10" fill="%s" opacity="%.3f"/>' % (
        INK, seg(t, 3.3, 3.7), INK, seg(t, 3.3, 3.7))
    # A token walks the four roads in turn.
    if t >= 4.2:
        k = min(3, int((t - 4.2) / 1.15))
        x, y = along(FLOW[k], (t - 4.2 - k * 1.15) / 1.15)
        b += '<circle cx="%.1f" cy="%.1f" r="10" fill="%s"/>' % (x, y, YEL)
    return frame("What happens to each block of the page", "Pass 2 · for everyone · UML activity: one level in", 2,
                 '<g transform="translate(0,52)">' + b + "</g>", t, "")


# ---- pass 3, the engineer: UML components (the parts), then timing with the formulas (time) ------------------------

def d5(t):
    """UML components: the programs and engines, what each hands the next. Two levels in."""
    z = seg(t, 0.2, 1.4)
    b = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="14" fill="none" stroke="%s" stroke-width="2.4"/>' % (
        lerp(470, 60, z), lerp(260, 140, z), lerp(340, 1160, z), lerp(160, 500, z), INK)
    b += text(lerp(640, 80, z), lerp(350, 168, z), "«system» read-along · this Mac", lerp(26, 16, z), DIM, 1, "middle" if z < 0.5 else "start", 600, MONO)
    C = [("page.html", "timeline()", 100, 200, BLUE), ("Chrome, headless", "timeline · photograph", 100, 330, BLUE),
         ("teleprompt.py", "said() · spoken_timeline() · film()", 430, 260, YEL),
         ("voice.py", "clip · track · mux · hear", 860, 200, GREEN),
         ("Kokoro 82M", "MLX · GPU", 860, 320, GREEN), ("tiny-voca", "ONNX · CPU", 1030, 320, GREEN),
         ("FFmpeg", "crop · perspective · overlay · loudnorm", 430, 430, LAV),
         ("NAME-read-along.mp4", ".narration.wav · .json · .txt", 860, 470, INK)]
    for i, (name, sub, x, y, col) in enumerate(C):
        w = 150 if name in ("Kokoro 82M", "tiny-voca") else (330 if name in ("teleprompt.py", "FFmpeg", "NAME-read-along.mp4") else 280)
        b += box(x, y, w, 74, name, t, 1.4 + i * 0.25, col, sub, 18)
        if seg(t, 1.4 + i * 0.25, 1.9 + i * 0.25) > 0 and name != "NAME-read-along.mp4" and w > 200:
            b += '<g opacity="%.3f" stroke="%s" fill="%s" stroke-width="1.5"><rect x="%d" y="%d" width="18" height="22"/><rect x="%d" y="%d" width="10" height="5"/><rect x="%d" y="%d" width="10" height="5"/></g>' % (
                seg(t, 1.4 + i * 0.25, 1.9 + i * 0.25), DIM, PLATE, x + w - 28, y + 8, x + w - 33, y + 12, x + w - 33, y + 21)
    links = [((240, 274), (240, 330), "timeline + words, JSON"), ((380, 367), (430, 297), ""),
             ((760, 280), (860, 237), ""), ((860, 260), (760, 300), ""),
             ((1000, 274), (935, 320), ""), ((1000, 274), (1105, 320), ""),
             ((595, 334), (595, 430), "timeline, frames"), ((760, 467), (860, 500), "film"),
             ((1020, 274), (1020, 470), "")]
    for k, ((x1, y1), (x2, y2), lab) in enumerate(links):
        b += arrow(x1, y1, x2, y2, t, 3.6 + k * 0.2, 4.1 + k * 0.2, DIM, lab, 0, -8 if y1 == y2 else -4)
    b += text(806, 226, "lines →", 13, DIM, seg(t, 4.0, 4.4), "middle", 400, MONO)
    b += text(806, 318, "← seconds", 13, DIM, seg(t, 4.2, 4.6), "middle", 400, MONO)
    # Data in flight once all is drawn.
    if t > 5.6:
        for k, ((x1, y1), (x2, y2), _) in enumerate(links):
            q = ((t - 5.6) * 0.8 + k * 0.17) % 1.0
            b += '<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (lerp(x1, x2, q), lerp(y1, y2, q), YEL)
    return frame("The parts, and what each hands the next", "Pass 3 · for the engineer · UML components: two levels in", 3, b, t, "")


def d6(t):
    """UML timing for one film on the page, with the formulas that draw it. The innermost level."""
    x0, x1 = 230, 1180
    T = 12.0
    tin, Z, play, hold = 1.5, 0.9, 6.0, 0.4
    land, tout = tin + Z, tin + Z + play + hold
    X = lambda s: x0 + (x1 - x0) * s / T  # noqa: E731
    lanes = [("voice", 170), ("view e(t)", 260), ("film, page", 350), ("film, full", 410)]
    b = ""
    for name, y in lanes:
        b += text(x0 - 18, y + 6, name, 16, DIM, seg(t, 0.3, 0.8), "end", 600, MONO)
        b += '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="%.3f"/>' % (x0, y + 24, x1, y + 24, FAINT, seg(t, 0.3, 0.8))
    sweep = seg(t, 0.8, 6.4, ease=lambda p: p) * T
    # voice: the caption, then the film's own narration
    b += '<rect x="%.1f" y="152" width="%.1f" height="20" rx="4" fill="%s" opacity="0.9"/>' % (X(0.2), X(min(sweep, 1.2)) - X(0.2), BLUE) if sweep > 0.2 else ""
    b += '<rect x="%.1f" y="152" width="%.1f" height="20" rx="4" fill="%s" opacity="0.9"/>' % (X(land), max(0, X(min(sweep, land + play)) - X(land)), GREEN) if sweep > land else ""
    b += text(X(0.2), 146, "caption", 12, BLUE, seg(t, 1.0, 1.4), "start", 400, MONO)
    b += text(X(land), 146, "the film's own voice", 12, GREEN, seg(t, 2.4, 2.8), "start", 400, MONO)
    # e(t): the eased zoom
    pts = []
    for i in range(0, 241):
        s = T * i / 240
        if s > sweep:
            break
        u = min(clamp((s - tin) / Z), clamp((tout + Z - s) / Z))
        e = u * u * (3 - 2 * u)
        pts.append("%.1f,%.1f" % (X(s), 284 - 64 * e))
    if len(pts) > 1:
        b += '<polyline points="%s" fill="none" stroke="%s" stroke-width="3"/>' % (" ".join(pts), YEL)
    # the film on the page plays from land to land+play and holds; the full-size one fades in after landing, out before opening
    if sweep > land:
        b += '<rect x="%.1f" y="338" width="%.1f" height="20" rx="4" fill="%s" opacity="0.55"/>' % (X(land), X(min(sweep, tout + Z)) - X(land), LAV)
        a_end = min(sweep, tout)
        b += '<path d="M%.1f,418 L%.1f,398 L%.1f,398 L%.1f,418 z" fill="%s" opacity="0.85"/>' % (
            X(land), X(min(a_end, land + 0.3)), X(max(min(a_end, tout - 0.3), land + 0.3 if a_end > land + 0.3 else min(a_end, land + 0.3))), X(a_end), LAV)
    for s, lab in ((tin, "t_in"), (land, "lands"), (tout, "t_out"), (tout + Z, "open")):
        op = seg(t, 0.8 + 5.6 * s / T, 1.1 + 5.6 * s / T)
        b += '<line x1="%.1f" y1="140" x2="%.1f" y2="440" stroke="%s" stroke-width="1" stroke-dasharray="4 5" opacity="%.3f"/>' % (X(s), X(s), DIM, op)
        b += text(X(s), 462, lab, 13, DIM, op, "middle", 600, MONO)
    b += '<line x1="%.1f" y1="134" x2="%.1f" y2="446" stroke="%s" stroke-width="2"/>' % (X(sweep), X(sweep), INK) if 0 < sweep < T else ""
    # the formulas, on their plate
    F_ = [("u(t) = min( clip((t - t_in)/Z), clip((t_out + Z - t)/Z) )", "how far the view has closed, 0 to 1"),
          ("e(t) = u² (3 - 2u)", "eased: no jolt at either end"),
          ("C(t) = (1 - e) F + e R", "the source corners: F the frame, R the film"),
          ("d = max(d_page, 0.25 + s + 0.5)", "a block lasts as long as its words")]
    b += '<rect x="80" y="486" width="1120" height="150" rx="10" fill="%s" opacity="%.3f"/>' % (PLATE, seg(t, 5.8, 6.3))
    for i, (f, why) in enumerate(F_):
        op = seg(t, 6.0 + i * 0.4, 6.4 + i * 0.4)
        b += text(104, 522 + i * 33, f, 17, YEL, op, "start", 600, MONO)
        b += text(850, 522 + i * 33, why, 15, DIM, op, "start", 400)
    return frame("One film, in time: the zoom, the fades and the voices", "Pass 3 · for the engineer · UML timing: the innermost level", 4, b, t, "")


FIGS = [("d1", d1, "The page reads itself to you: the voice reads a line, the page waits, then moves on."),
        ("d2", d2, "A movie on the page grows to fill the screen, plays, and goes back to its place."),
        ("d3", d3, "UML use cases, the outermost level: Paul writes; the narrator reads aloud and hears it back; the viewer watches."),
        ("d4", d4, "UML activity, one level in: every block of the page, by what it is: words, a figure, a film, the end."),
        ("d5", d5, "UML components, two levels in: the programs and engines of the read-along, and what each hands the next."),
        ("d6", d6, "UML timing, the innermost level: one film, the zoom and its formulas, the fades, and whose voice is heard.")]


def fragment(out, name, pair, first):
    """The page's HTML for one paragraph's two diagrams, side by side, each a silent loop with its poster."""
    s = '<div class="plf" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin:1em 0">\n'
    for i, (fid, _, cap) in enumerate(pair):
        s += ('<figure style="margin:0"><video autoplay muted loop playsinline preload="metadata" poster="everything-read/%s.png" '
              'style="width:100%%;border-radius:6px;background:#000" src="everything-read/%s.mp4"></video>\n'
              '<figcaption style="font:13px var(--cond);color:var(--dim);margin-top:6px">Fig. %d. %s</figcaption></figure>\n') % (fid, fid, first + i, cap)
    open(os.path.join(out, name), "w").write(s + "</div>\n")


def sim(page, out):
    """The read-along of PAGE as the voice lengthens it, before a frame is drawn: where the page stands at every
    second, colored by what is happening, with each line the voice says as a tick."""
    import teleprompt as T
    tl = T.timeline(page, 1280, 720, 180, False, reads=True)
    reads = T.aligned(tl)
    import tempfile
    vid = T.voicing.voices(T.page_name(page))[0]
    tl, rows = T.spoken_timeline(tl, reads, vid, tempfile.mkdtemp(), os.path.dirname(os.path.abspath(page)))
    w, h, l, r, top, bot = 1280, 540, 90, 30, 92, 460
    dur, pg = tl["duration"], max(1, tl["page"] - tl["height"])
    X = lambda s: l + (w - l - r) * s / dur  # noqa: E731
    Y = lambda y: top + (bot - top) * y / pg  # noqa: E731
    col = {"read": BLUE, "look": GREEN, "film": YEL, "move": FAINT}
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="%d" height="%d" fill="%s"/>' % (w, h, w, h, BG)
    for sg in tl["segments"]:
        s += '<rect x="%.1f" y="%d" width="%.2f" height="%d" fill="%s" opacity="%s"/>' % (
            X(sg["t0"]), top, max(0.6, X(sg["t1"]) - X(sg["t0"])), bot - top, col.get(sg["kind"], FAINT), "0.16" if sg["kind"] != "film" else "0.3")
        z = sg.get("zoom")
        if z:
            s += '<rect x="%.1f" y="%d" width="%.1f" height="8" fill="%s"/>' % (X(z["start"]), top - 12, X(z["out"]) - X(z["start"]), YEL)
    pts = " ".join("%.1f,%.1f" % (X(sg[k]), Y(min(pg, sg[y]))) for sg in tl["segments"] for k, y in (("t0", "y0"), ("t1", "y1")))
    s += '<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"/>' % (pts, INK)
    for rw in rows:
        s += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1"/>' % (X(rw["at"]), bot + 6, X(rw["at"]), bot + 18, GREEN if rw.get("wav") else BLUE)
    for m in range(0, int(dur // 60) + 1):
        s += text(X(m * 60), bot + 40, "%d:00" % m, 13, DIM, 1, "middle", 400, MONO)
    s += text(l, 36, "The read-along, simulated before a frame is drawn: where the page stands (down) at each second (across)", 17, INK, 1, "start", 600)
    s += text(l, 56, "blue read · green figure held · yellow film zoomed to (bar: at full screen) · ticks: each line the voice says", 13, DIM, 1, "start", 400, MONO)
    s += text(l - 12, top + 10, "top", 12, DIM, 1, "end", 400, MONO) + text(l - 12, bot, "end", 12, DIM, 1, "end", 400, MONO)
    s += "</svg>"
    F.render(s, out, w, h)
    return tl, rows


def main(a):
    if not a:
        print(__doc__)
        sys.exit(2)
    out = a[0]
    os.makedirs(out, exist_ok=True)
    if len(a) >= 3 and a[1] == "sim":
        tl, rows = sim(a[2], os.path.join(out, "sim.png"))
        print("sim.png: %d segments, %.0f s, %d lines" % (len(tl["segments"]), tl["duration"], len(rows)))
        return
    only = set(a[1:])
    for fid, fn, _ in FIGS:
        if only and fid not in only:
            continue
        mp4 = os.path.join(out, fid + ".mp4")
        F.render_film(fn, LEN, FPS, (W, H), mp4, crf=30)
        F.render(fn(LEN - 0.01), os.path.join(out, fid + ".png"), W, H)
        print("%s: %d KB" % (mp4, os.path.getsize(mp4) // 1024))
    for k, name in enumerate(("pass1.html", "pass2.html", "pass3.html")):
        fragment(out, name, FIGS[2 * k:2 * k + 2], 3 + 2 * k)


if __name__ == "__main__":
    main(sys.argv[1:])
