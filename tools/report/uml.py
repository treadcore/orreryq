#!/usr/bin/env python3
"""uml.py SPEC.json OUT_DIR [--still] [ID ...] -- a report's animated UML diagrams, drawn from words, not by hand.

Paul, 6 December 2026: "Every time we make YouTube, it should include our lab reports written IEEE style, with two
diagrams per paragraph, animated and multi-pass ... I want it a bit animated, with UML showing outside in: the big
picture, then drill down." *Everything Read* drew its six by hand (everything_read_figs.py). There are a hundred
reports, so this file draws them from a description: a report says WHAT its diagram holds (its actors and use cases,
its steps, its parts, its messages, its states, its numbers) and this file decides WHERE each thing stands and HOW it
moves, the same way every time, in the house's look.

THE KINDS, outside in, and the level each sits at (the map of four nested frames in every diagram's top right):
  story      1 context  panels in a row, an icon and a few words each: the picture for a five-year-old
  usecase    1 context  UML use cases: the actors, the system's border, what each actor uses it for
  activity   2 flow     UML activity: start, actions, decisions, end; a token walks the road
  component  3 parts    UML components: the programs and machines, what each hands the next; packets in flight
  sequence   4 time     UML sequence: lifelines across, messages down, in order
  state      4 time     UML state machine: states, the transitions between them, the current state moving
  bars       data       measured numbers as bars that grow; an optional reference line
  line       data       measured series drawn left to right
 and five more, of software architecture (Paul, 14 December 2026: "Keep the diagrams, and increase variety of UML and
 software architecture"):
  swimlane   2 flow     UML activity in lanes: the same road, with who walks each step
  layers     3 parts    a layered architecture: bands from the outside in, a call going down and its answer coming up
  deployment 3 parts    UML deployment: the machines as nodes, what runs on each, the wires between them
  class      3 parts    UML classes: what a thing holds and does, and how it stands to the others
  timing     4 time     UML timing: each lifeline's state along one clock, a cursor crossing it

A SPEC is one diagram, or {"diagrams": [...]} for several; every diagram has "id", "kind", "title", "caption" and
optionally "kicker", "level", "note" (one line on a plate at the foot) and "formulas" ([[formula, what it means], ...],
on a plate at the foot: the engineer's pass writes its formulas into its diagram). The rest by kind:
  story:     {"panels": [{"icon": "tank", "label": "..."}]}                                  2 to 5 panels
  usecase:   {"system": "...", "actors": [{"id", "label", "side": "left"|"right"}], "cases": [{"id", "label"}],
              "links": [["actor id", "case id"], ...]}                                       up to 6 cases
  activity:  {"steps": [{"id", "label", "kind": "start"|"action"|"decision"|"end", "sub"?}],
              "edges": [{"from", "to", "label"?}]}                                          up to 9 steps
  component: {"system"?: "...", "parts": [{"id", "label", "sub"?}], "links": [{"from", "to", "label"?}]}   up to 8
  sequence:  {"lifelines": [{"id", "label"}], "messages": [{"from", "to", "label", "reply"?: true}]}       up to 5, 9
  state:     {"states": [{"id", "label", "initial"?: true, "final"?: true}], "transitions": [{"from", "to", "label"?}]}
  bars:      {"unit": "s", "bars": [{"label", "value", "note"?}], "ref"?: {"value", "label"}}          up to 8
  line:      {"x_label", "y_label", "series": [{"label", "points": [[x, y], ...]}]}                     up to 3
  swimlane:  {"lanes": [{"id", "label"}], "steps": [{"id", "lane", "label", "kind"?: "start"|"decision"|"end"}],
              "edges": [{"from", "to", "label"?}]}                              up to 4 lanes, 8 steps, left to right
  layers:    {"layers": [{"label", "sub"?, "parts": ["...", ...]}]}                        up to 5 layers of 5 parts
  deployment:{"nodes": [{"id", "label", "sub"?, "stereo"?: "device", "holds": ["an artifact", ...]}],
              "links": [{"from", "to", "label"?}]}                              up to 5 nodes of 4 artifacts
  class:     {"classes": [{"id", "label", "stereo"?, "attrs": ["..."], "ops": ["..."]}],
              "relations": [{"from", "to", "kind": "inherits"|"has"|"owns"|"uses"|"calls", "label"?}]}   up to 6
  timing:    {"lanes": [{"label", "spans": [{"from": x, "to": x, "state": "...", "tone": "good"|"bad"|"warn"|"idle"|"info"}]}],
              "ticks": [{"at": x, "label"}], "marks"?: [{"at": x, "label"}]}     up to 5 lanes; x in any one unit

THE RULES OF ITS MOTION (film.py's method): every frame is a function of its time; things appear one at a time in
the order the spec gives them; a line is drawn, not shown; once all is drawn, the diagram LIVES for its last seconds
(a token walks the activity, packets cross the components, the lit use case moves from one to the next, the current
state follows its transitions, messages are sent again in order); in its last half second everything comes to rest,
so the last frame, the poster, is the whole diagram, still.

Each diagram is written as ID.mp4 (a short silent loop) and ID.png (its last frame). --still writes only the PNG,
to look at before rendering. Frames are SVG through film.py (rsvg-convert a core each, FFmpeg). Plain Python.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film as F  # noqa: E402
from film import clamp, seg, lerp, esc  # noqa: E402

W, H, FPS, LEN = 1280, 720, 15, 8.0
BG, PLATE, INK, DIM, FAINT = "#111318", "#1a1d24", "#ece9e1", "#8f8c84", "#3a3d45"
BLUE, GREEN, YEL, RED, LAV = "#58c4dd", "#83c167", "#f4d35e", "#fc6255", "#b9a8e8"
SANS, MONO = "Helvetica Neue, Helvetica, Arial, sans-serif", "Menlo, monospace"
LEVELS = ("context", "flow", "parts", "time")
KIND_LEVEL = {"story": 1, "usecase": 1, "activity": 2, "component": 3, "sequence": 4, "state": 4, "bars": 0, "line": 0,
              "swimlane": 2, "layers": 3, "deployment": 3, "class": 3, "timing": 4}
KIND_NAME = {"story": "the big picture", "usecase": "UML use cases: the outside", "activity": "UML activity: one level in",
             "component": "UML components: two levels in", "sequence": "UML sequence: the innermost level",
             "state": "UML states: the innermost level", "bars": "test data", "line": "test data",
             "swimlane": "UML activity in lanes: who does each step", "layers": "Architecture in layers: two levels in",
             "deployment": "UML deployment: where it runs", "class": "UML classes: what each thing holds",
             "timing": "UML timing: states along one clock"}
PASS_NAME = {1: "Pass 1 · like you are five", 2: "Pass 2 · for everyone", 3: "Pass 3 · for the engineer"}
PALETTE = [BLUE, GREEN, LAV, YEL, RED]
REST = 0.5    # the last half second: everything comes to rest, so the poster is still

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
        '<marker id="ahy" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
        '<marker id="aho" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10" fill="none" stroke="%s" stroke-width="1.6"/></marker></defs>') % (DIM, YEL, DIM)


# ---- words and how wide they are -----------------------------------------------------------------------------------

def width_of(s, size, bold=False):
    """A text's width in Helvetica, near enough to place it: lower case about half the size, capitals and digits more."""
    w = 0.0
    for ch in s:
        if ch in "il.,:;'|!·":
            w += 0.27
        elif ch in "mwMW@":
            w += 0.86
        elif ch.isupper() or ch.isdigit():
            w += 0.66
        elif ch == " ":
            w += 0.28
        else:
            w += 0.53
    return w * size * (1.06 if bold else 1.0)


def wrap(s, size, maxw, bold=False, max_lines=4):
    """Words in lines no wider than maxw; an explicit newline is kept."""
    out = []
    for para in str(s).split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if cur and width_of(trial, size, bold) > maxw:
                out.append(cur)
                cur = word
            else:
                cur = trial
        out.append(cur)
    return out[:max_lines] if len(out) > max_lines else out


def fit(s, maxw, size=19, min_size=12, max_lines=3, bold=True):
    """The largest size at which s wraps into max_lines within maxw: (size, lines)."""
    while size > min_size:
        lines = wrap(s, size, maxw, bold, 99)
        if len(lines) <= max_lines and all(width_of(l, size, bold) <= maxw for l in lines):
            return size, lines
        size -= 1
    return min_size, wrap(s, min_size, maxw, bold, max_lines)


def text(x, y, s, size=20, fill=INK, op=1.0, anchor="start", weight=400, font=SANS, italic=False):
    if op <= 0.001:
        return ""
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%.1f" fill="%s" fill-opacity="%.3f" text-anchor="%s" font-weight="%d"%s>%s</text>' % (
        x, y, font, size, fill, clamp(op), anchor, weight, ' font-style="italic"' if italic else "", esc(s))


def lines_at(cx, cy, lines, size, fill=INK, op=1.0, weight=600, font=SANS):
    """Lines of text centered on (cx, cy)."""
    lh = size * 1.22
    y0 = cy - (len(lines) - 1) * lh / 2 + size * 0.35
    return "".join(text(cx, y0 + i * lh, l, size, fill, op, "middle", weight, font) for i, l in enumerate(lines))


def drawn(path_len, p):
    """stroke-dasharray for a line drawn from nothing to whole as p goes 0 to 1."""
    p = clamp(p)
    return 'stroke-dasharray="%.1f %.1f" stroke-dashoffset="%.1f"' % (path_len, path_len, path_len * (1 - p))


# ---- the icons a five-year-old's picture is made of: plain strokes on a 100 x 100 box ------------------------------

def icon(name, cx, cy, s, color, op=1.0):
    """An icon centered at (cx, cy), s pixels across."""
    k = s / 100.0
    g = '<g transform="translate(%.1f,%.1f) scale(%.4f)" opacity="%.3f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round">' % (
        cx - s / 2, cy - s / 2, k, op, color, 5.0)
    P = ICONS.get(name) or ICONS["box"]
    return g + P.replace("FILL", color) + "</g>"


ICONS = {
    "person": '<circle cx="50" cy="24" r="14"/><path d="M22,92 v-22 a28,24 0 0,1 56,0 v22"/>',
    "people": '<circle cx="34" cy="28" r="12"/><circle cx="68" cy="28" r="12"/><path d="M10,90 v-18 a24,20 0 0,1 48,0 v18"/><path d="M44,90 v-18 a24,20 0 0,1 48,0 v18"/>',
    "computer": '<rect x="10" y="14" width="80" height="54" rx="5"/><path d="M38,86 h24 M50,68 v18"/>',
    "laptop": '<rect x="20" y="20" width="60" height="42" rx="4"/><path d="M8,76 h84 l-8,-12 h-68 z"/>',
    "server": '<rect x="18" y="8" width="64" height="24" rx="4"/><rect x="18" y="38" width="64" height="24" rx="4"/><rect x="18" y="68" width="64" height="24" rx="4"/><circle cx="70" cy="20" r="3" fill="FILL"/><circle cx="70" cy="50" r="3" fill="FILL"/><circle cx="70" cy="80" r="3" fill="FILL"/>',
    "gpu": '<rect x="8" y="26" width="84" height="44" rx="5"/><circle cx="36" cy="48" r="13"/><circle cx="66" cy="48" r="13"/><path d="M14,70 v12 M28,70 v12 M42,70 v12 M56,70 v12"/>',
    "cpu": '<rect x="24" y="24" width="52" height="52" rx="4"/><rect x="38" y="38" width="24" height="24"/><path d="M36,10 v14 M50,10 v14 M64,10 v14 M36,76 v14 M50,76 v14 M64,76 v14 M10,36 h14 M10,50 h14 M10,64 h14 M76,36 h14 M76,50 h14 M76,64 h14"/>',
    "tank": '<rect x="12" y="52" width="76" height="26" rx="13"/><rect x="28" y="34" width="40" height="20" rx="4"/><path d="M66,42 h28"/><circle cx="26" cy="65" r="5"/><circle cx="50" cy="65" r="5"/><circle cx="74" cy="65" r="5"/>',
    "brain": '<path d="M50,16 c-10,-10 -32,-4 -32,12 c-12,4 -12,22 -2,28 c-6,12 4,26 18,24 c4,8 16,8 16,0 z"/><path d="M50,16 c10,-10 32,-4 32,12 c12,4 12,22 2,28 c6,12 -4,26 -18,24 c-4,8 -16,8 -16,0"/><path d="M50,16 v64"/>',
    "net": '<circle cx="18" cy="26" r="7"/><circle cx="18" cy="74" r="7"/><circle cx="50" cy="16" r="7"/><circle cx="50" cy="50" r="7"/><circle cx="50" cy="84" r="7"/><circle cx="82" cy="50" r="7"/><path d="M25,26 L43,16 M25,26 L43,50 M25,26 L43,84 M25,74 L43,16 M25,74 L43,50 M25,74 L43,84 M57,16 L75,50 M57,50 L75,50 M57,84 L75,50"/>',
    "chart": '<path d="M12,10 v78 h80"/><rect x="24" y="54" width="12" height="34" fill="FILL" fill-opacity="0.35"/><rect x="44" y="36" width="12" height="52" fill="FILL" fill-opacity="0.35"/><rect x="64" y="20" width="12" height="68" fill="FILL" fill-opacity="0.35"/>',
    "graph": '<path d="M12,10 v78 h80"/><path d="M18,74 L36,56 L52,62 L70,30 L88,22"/>',
    "document": '<path d="M22,8 h40 l18,18 v66 h-58 z M62,8 v18 h18"/><path d="M32,44 h36 M32,58 h36 M32,72 h24"/>',
    "book": '<path d="M50,22 c-12,-8 -28,-8 -40,-4 v66 c12,-4 28,-4 40,4 c12,-8 28,-8 40,-4 v-66 c-12,-4 -28,-4 -40,4 z M50,22 v66"/>',
    "film": '<rect x="10" y="20" width="80" height="60" rx="5"/><path d="M42,36 l22,14 l-22,14 z" fill="FILL"/><path d="M10,32 h80 M10,68 h80"/>',
    "speaker": '<path d="M16,38 h16 l22,-18 v60 l-22,-18 h-16 z"/><path d="M66,34 a18,18 0 0,1 0,32 M76,24 a30,30 0 0,1 0,52"/>',
    "house": '<path d="M12,48 L50,14 L88,48 M22,40 v50 h56 v-50"/><rect x="42" y="62" width="16" height="28"/>',
    "flame": '<path d="M50,90 c-22,0 -32,-16 -28,-34 c4,-16 18,-20 18,-40 c14,10 30,24 32,44 c2,18 -6,30 -22,30 z"/><path d="M50,90 c-8,0 -12,-8 -10,-16 c2,-8 10,-10 10,-20 c8,8 14,16 12,24 c-1,8 -6,12 -12,12 z"/>',
    "thermometer": '<path d="M42,62 v-46 a8,8 0 0,1 16,0 v46 a16,16 0 1,1 -16,0 z"/><circle cx="50" cy="74" r="7" fill="FILL"/><path d="M50,70 v-30"/>',
    "clock": '<circle cx="50" cy="50" r="38"/><path d="M50,24 v26 l18,12"/>',
    "disk": '<ellipse cx="50" cy="22" rx="34" ry="12"/><path d="M16,22 v56 a34,12 0 0,0 68,0 v-56"/><path d="M16,50 a34,12 0 0,0 68,0"/>',
    "network": '<circle cx="50" cy="20" r="10"/><circle cx="18" cy="78" r="10"/><circle cx="82" cy="78" r="10"/><path d="M45,29 L23,69 M55,29 L77,69 M28,78 h44"/>',
    "chess": '<path d="M30,90 h40 M34,80 h32 l-4,-30 h-24 z M38,50 c-10,-6 -8,-22 4,-26 c-2,-6 2,-12 8,-12 c6,0 10,6 8,12 c12,4 14,20 4,26"/>',
    "crown": '<path d="M14,74 L18,30 L36,50 L50,22 L64,50 L82,30 L86,74 z"/><path d="M14,84 h72"/>',
    "gear": '<circle cx="50" cy="50" r="14"/><path d="M50,10 v12 M50,78 v12 M10,50 h12 M78,50 h12 M22,22 l9,9 M69,69 l9,9 M22,78 l9,-9 M69,31 l9,-9"/><circle cx="50" cy="50" r="28"/>',
    "check": '<path d="M16,52 L40,76 L86,24"/>',
    "cross": '<path d="M22,22 L78,78 M78,22 L22,78"/>',
    "queue": '<rect x="8" y="34" width="20" height="32" rx="3"/><rect x="34" y="34" width="20" height="32" rx="3"/><rect x="60" y="34" width="20" height="32" rx="3"/><path d="M84,50 h10"/>',
    "box": '<path d="M14,32 L50,14 L86,32 L86,72 L50,90 L14,72 z M14,32 L50,50 L86,32 M50,50 v40"/>',
    "plug": '<path d="M36,10 v22 M64,10 v22 M24,32 h52 v18 a26,26 0 0,1 -52,0 z M50,76 v16"/>',
    "lightning": '<path d="M58,8 L24,56 h24 L40,92 L78,40 h-24 z"/>',
    "bug": '<ellipse cx="50" cy="56" rx="20" ry="28"/><path d="M50,28 v56 M30,44 h-16 M70,44 h16 M30,62 h-18 M70,62 h18 M34,78 l-12,10 M66,78 l12,10 M40,30 l-8,-14 M60,30 l8,-14"/>',
    "wrench": '<path d="M62,12 a22,22 0 0,0 -22,28 L12,68 a8,8 0 0,0 20,20 L60,60 a22,22 0 0,0 28,-22 l-14,8 l-12,-12 l8,-14 z"/>',
    "globe": '<circle cx="50" cy="50" r="38"/><ellipse cx="50" cy="50" rx="16" ry="38"/><path d="M12,50 h76 M18,30 h64 M18,70 h64"/>',
    "eye": '<path d="M8,50 c16,-28 68,-28 84,0 c-16,28 -68,28 -84,0 z"/><circle cx="50" cy="50" r="13"/><circle cx="50" cy="50" r="5" fill="FILL"/>',
    "dice": '<rect x="16" y="16" width="68" height="68" rx="10"/><circle cx="34" cy="34" r="5" fill="FILL"/><circle cx="66" cy="66" r="5" fill="FILL"/><circle cx="50" cy="50" r="5" fill="FILL"/><circle cx="66" cy="34" r="5" fill="FILL"/><circle cx="34" cy="66" r="5" fill="FILL"/>',
    "flag": '<path d="M24,92 V10 M24,14 h48 l-10,14 l10,14 h-48"/>',
    "star": '<path d="M50,10 L61,38 L90,40 L67,59 L75,88 L50,72 L25,88 L33,59 L10,40 L39,38 z"/>',
    "lock": '<rect x="20" y="44" width="60" height="46" rx="6"/><path d="M32,44 v-12 a18,18 0 0,1 36,0 v12"/><circle cx="50" cy="66" r="6"/>',
    "key": '<circle cx="30" cy="50" r="16"/><path d="M46,50 h44 M78,50 v14 M66,50 v10"/>',
    "cloud": '<path d="M26,78 h52 a16,16 0 0,0 0,-32 a22,22 0 0,0 -42,-6 a18,18 0 0,0 -10,38 z"/>',
    "battery": '<rect x="10" y="30" width="72" height="40" rx="5"/><path d="M82,42 h8 v16 h-8"/><rect x="18" y="38" width="30" height="24" fill="FILL" fill-opacity="0.5"/>',
    "fan": '<circle cx="50" cy="50" r="40"/><circle cx="50" cy="50" r="6"/><path d="M50,44 c-4,-16 4,-26 14,-26 c0,10 -6,18 -14,26 M56,50 c16,-4 26,4 26,14 c-10,0 -18,-6 -26,-14 M50,56 c4,16 -4,26 -14,26 c0,-10 6,-18 14,-26 M44,50 c-16,4 -26,-4 -26,-14 c10,0 18,6 26,14"/>',
    "ram": '<rect x="8" y="30" width="84" height="34" rx="3"/><rect x="16" y="38" width="12" height="16"/><rect x="34" y="38" width="12" height="16"/><rect x="54" y="38" width="12" height="16"/><rect x="72" y="38" width="12" height="16"/><path d="M14,64 v10 M24,64 v10 M34,64 v10 M44,64 v10 M56,64 v10 M66,64 v10 M76,64 v10 M86,64 v10"/>',
    "terminal": '<rect x="8" y="16" width="84" height="68" rx="6"/><path d="M22,38 l14,12 l-14,12 M44,64 h24"/>',
    "code": '<path d="M36,26 L14,50 L36,74 M64,26 L86,50 L64,74 M56,18 L44,82"/>',
    "map": '<path d="M10,22 L36,12 L64,22 L90,12 V78 L64,88 L36,78 L10,88 z M36,12 V78 M64,22 V88"/>',
    "trophy": '<path d="M30,12 h40 v26 a20,20 0 0,1 -40,0 z M30,20 h-16 a12,12 0 0,0 16,18 M70,20 h16 a12,12 0 0,1 -16,18 M50,58 v16 M34,88 h32 v-14 h-32 z"/>',
    "seal": '<circle cx="50" cy="50" r="38"/><circle cx="50" cy="50" r="28"/><path d="M36,50 l10,10 l18,-22"/>',
    "wave": '<path d="M6,50 c11,-30 22,-30 33,0 c11,30 22,30 33,0 c11,-30 22,-30 22,-20"/>',
    "sun": '<circle cx="50" cy="50" r="18"/><path d="M50,8 v14 M50,78 v14 M8,50 h14 M78,50 h14 M20,20 l10,10 M70,70 l10,10 M20,80 l10,-10 M70,30 l10,-10"/>',
    "snow": '<path d="M50,8 v84 M14,29 l72,42 M14,71 l72,-42 M42,14 l8,8 l8,-8 M42,86 l8,-8 l8,8"/>',
    "camera": '<rect x="10" y="28" width="80" height="54" rx="6"/><circle cx="50" cy="55" r="16"/><path d="M34,28 l6,-10 h20 l6,10"/>',
    "mail": '<rect x="10" y="22" width="80" height="56" rx="5"/><path d="M10,26 L50,56 L90,26"/>',
    "arrow": '<path d="M10,50 h76 M62,26 l24,24 l-24,24"/>',
    "loop": '<path d="M78,50 a28,28 0 1,1 -8,-20 M70,14 v18 h-18"/>',
    "scale": '<path d="M50,14 v72 M28,86 h44 M16,30 h68 M16,30 l-10,28 h20 z M84,30 l-10,28 h20 z"/>',
    "dna": '<path d="M30,10 c0,26 40,26 40,40 c0,14 -40,14 -40,40 M70,10 c0,26 -40,26 -40,40 c0,14 40,14 40,40 M36,24 h28 M36,76 h28"/>',
    "shield": '<path d="M50,10 L84,22 v26 c0,22 -16,36 -34,42 c-18,-6 -34,-20 -34,-42 v-26 z"/>',
    "pin": '<path d="M50,92 c-20,-28 -30,-40 -30,-56 a30,30 0 0,1 60,0 c0,16 -10,28 -30,56 z"/><circle cx="50" cy="36" r="10"/>',
    "power": '<path d="M50,12 v36 M30,26 a32,32 0 1,0 40,0"/>',
    "search": '<circle cx="42" cy="42" r="26"/><path d="M60,60 L88,88"/>',
    "list": '<path d="M30,24 h58 M30,50 h58 M30,76 h58"/><circle cx="14" cy="24" r="4" fill="FILL"/><circle cx="14" cy="50" r="4" fill="FILL"/><circle cx="14" cy="76" r="4" fill="FILL"/>',
    "target": '<circle cx="50" cy="50" r="38"/><circle cx="50" cy="50" r="24"/><circle cx="50" cy="50" r="10" fill="FILL"/>',
    "robot": '<rect x="22" y="30" width="56" height="44" rx="8"/><circle cx="38" cy="50" r="6"/><circle cx="62" cy="50" r="6"/><path d="M50,30 v-14 M40,64 h20 M22,52 h-10 M78,52 h10"/><circle cx="50" cy="12" r="4"/>',
    "usb": '<rect x="34" y="8" width="32" height="26"/><rect x="26" y="34" width="48" height="58" rx="6"/><path d="M42,16 h4 M54,16 h4"/>',
}


# ---- the plate every diagram stands on ---------------------------------------------------------------------------

def frame(d, body, t):
    """The kicker and title top left, the map of levels top right, the note or formulas at the foot."""
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s' % (W, H, W, H, DEFS)
    s += '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)
    tsize, tl = fit(d.get("title", ""), W - 460, 30, 20, 1)
    s += text(56, 62, d.get("kicker", "").upper(), 15, YEL, seg(t, 0, 0.4), "start", 700)
    s += text(56, 100, tl[0] if tl else "", tsize, INK, seg(t, 0.1, 0.6), "start", 600)
    level = d.get("level", 0)
    if level:
        mx, my, mw, mh = W - 310, 34, 200, 104
        for i, name in enumerate(LEVELS):
            on = (i + 1) == level
            ins = i * 11
            s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="none" stroke="%s" stroke-width="%.1f" stroke-opacity="%.2f"/>' % (
                mx + ins, my + ins, mw - 2 * ins, mh - 2 * ins, YEL if on else FAINT, 2.4 if on else 1.2, 1 if on else 0.9)
            s += text(mx + mw + 8, my + 14 + i * 26, name, 13, YEL if on else DIM, 1, "start", 700 if on else 400)
    s += body
    foot = d.get("formulas") or []
    if foot:
        n = min(4, len(foot))
        top = H - 40 - n * 33
        s += '<rect x="56" y="%d" width="%d" height="%d" rx="10" fill="%s" opacity="%.3f"/>' % (top - 18, W - 112, n * 33 + 26, PLATE, seg(t, 5.0, 5.4))
        for i, f in enumerate(foot[:4]):
            f = f if isinstance(f, (list, tuple)) else [f, ""]
            op = seg(t, 5.1 + i * 0.3, 5.5 + i * 0.3)
            fs, fl = fit(f[0], 640, 18, 12, 1, True)
            s += text(80, top + 8 + i * 33, fl[0], fs, YEL, op, "start", 600, MONO)
            ws, wl = fit(f[1] if len(f) > 1 else "", W - 112 - 700, 15, 11, 1, False)
            s += text(740, top + 8 + i * 33, wl[0] if wl else "", ws, DIM, op, "start", 400)
    elif d.get("note"):
        ns, nl = fit(d["note"], W - 140, 19, 13, 1, False)
        s += '<rect x="40" y="%d" width="%d" height="46" rx="8" fill="%s" opacity="%.3f"/>' % (H - 72, W - 80, PLATE, seg(t, 0.4, 0.9))
        s += text(W / 2, H - 42, nl[0], ns, INK, seg(t, 0.5, 1.0), "middle")
    return s + "</svg>"


def body_box(d):
    """The room the body has: below the title, above the foot."""
    top = 150
    n = min(4, len(d.get("formulas") or []))
    bottom = H - 60 - n * 33 - 26 if n else (H - 90 if d.get("note") else H - 40)
    return 60, top, W - 120, bottom - top


# ---- shapes ----------------------------------------------------------------------------------------------------------

def rbox(x, y, w, h, label, op, color, sub="", lit=0.0, rx=10, size=None, fill=PLATE, stereo=""):
    if op <= 0:
        return ""
    s = '<g opacity="%.3f">' % op
    s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (
        x, y, w, h, rx, fill, YEL if lit > 0.5 else color, 2.2 + 2 * clamp(lit))
    if lit > 0:
        s += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" fill-opacity="%.3f"/>' % (x, y, w, h, rx, YEL, 0.13 * clamp(lit))
    room = h - (18 if sub else 6) - (14 if stereo else 0)
    size, lines = fit(label, w - 22, size or 19, 11, max(1, min(3, int(room // 21))), True)
    cy = y + h / 2 - (9 if sub else 0) + (7 if stereo else 0)
    if stereo:
        s += text(x + w / 2, y + 17, stereo, 11.5, DIM, 1, "middle", 400, MONO)
    s += lines_at(x + w / 2, cy, lines, size)
    if sub:
        ss, sl = fit(sub, w - 18, 13, 9.5, 1, False)
        s += text(x + w / 2, cy + len(lines) * size * 0.61 + 14, sl[0], ss, DIM, 1, "middle", 400, MONO)
    return s + "</g>"


def clip_to_box(cx, cy, hw, hh, tx, ty, shape="rect"):
    """Where the line from a box's center toward (tx, ty) leaves the box."""
    dx, dy = tx - cx, ty - cy
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return cx, cy
    if shape == "circle":
        L = math.hypot(dx, dy)
        return cx + dx / L * hw, cy + dy / L * hw
    if shape == "diamond":
        k = 1.0 / (abs(dx) / hw + abs(dy) / hh)
        return cx + dx * k, cy + dy * k
    k = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
    return cx + dx * k, cy + dy * k


def edge_path(a, b, bend=0.0):
    """A straight line, or a quadratic bowed sideways by bend (pixels): (path d, length, point-at(p))."""
    (x1, y1), (x2, y2) = a, b
    if abs(bend) < 1:
        L = math.hypot(x2 - x1, y2 - y1)
        return "M%.1f,%.1f L%.1f,%.1f" % (x1, y1, x2, y2), L, (lambda p: (lerp(x1, x2, p), lerp(y1, y2, p)))
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L0 = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L0 * bend, my + dx / L0 * bend

    def at(p):
        q = 1 - p
        return q * q * x1 + 2 * q * p * cx + p * p * x2, q * q * y1 + 2 * q * p * cy + p * p * y2
    pts = [at(i / 24.0) for i in range(25)]
    L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(24))
    return "M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % (x1, y1, cx, cy, x2, y2), L, at


def draw_edge(path, L, p, color=DIM, dashed=False, head=True, width=2.2, open_head=False):
    if p <= 0:
        return ""
    mk = ('marker-end="url(#%s)"' % ("aho" if open_head else "ah")) if (head and p > 0.97) else ""
    dash = drawn(L, p) if p < 0.999 else (' stroke-dasharray="7 6"' if dashed else "")
    if dashed and p < 0.999:
        dash = drawn(L, p)
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" %s %s/>' % (path, color, width, dash, mk)


def label_plate(x, y, s, op, size=13.5, color=DIM):
    if not s or op <= 0:
        return ""
    fs, fl = fit(s, 220, size, 10, 2, False)
    w = max(width_of(l, fs) for l in fl) + 14
    h = len(fl) * fs * 1.22 + 8
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="%s" opacity="%.3f"/>' % (x - w / 2, y - h / 2, w, h, BG, 0.92 * op)
            + lines_at(x, y, fl, fs, color, op, 400, MONO))


def token(x, y, op=1.0, r=9, color=YEL):
    if op <= 0:
        return ""
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.3f"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="2" opacity="%.3f"/>' % (
        x, y, r, color, op, x, y, r + 6, color, 0.35 * op)


def live(t):
    """How awake the diagram's life is: 1 while it lives, falling to 0 in the last REST seconds (the poster is still)."""
    return 1 - seg(t, LEN - REST - 0.3, LEN - REST)


# ---- a layered layout for graphs: activity, component, state ----------------------------------------------------

def layered(ids, edges):
    """Layers left to right by the longest road from a start; edges that close a loop are kept aside as back edges.
    Returns ({id: layer}, {id: order in layer}, back edges as a set of indexes)."""
    out = {i: [] for i in ids}
    for k, (a, b) in enumerate(edges):
        if a in out and b in out:
            out[a].append((b, k))
    indeg = {i: 0 for i in ids}
    for a, b in edges:
        if b in indeg and a in out:
            indeg[b] += 1
    back, state = set(), {}

    def dfs(u):
        state[u] = 1
        for v, k in out[u]:
            if state.get(v) == 1:
                back.add(k)
            elif not state.get(v):
                dfs(v)
        state[u] = 2
    for i in sorted(ids, key=lambda i: (indeg[i] > 0, ids.index(i))):
        if not state.get(i):
            dfs(i)
    layer = {i: 0 for i in ids}
    for _ in range(len(ids) + 1):
        for k, (a, b) in enumerate(edges):
            if k not in back and a in layer and b in layer and layer[b] < layer[a] + 1:
                layer[b] = layer[a] + 1
    groups = {}
    for i in ids:
        groups.setdefault(layer[i], []).append(i)
    order = {}
    for L, g in groups.items():
        for j, i in enumerate(g):
            order[i] = j
    for _ in range(4):  # barycenter sweeps: a node sits near the ones it is joined to
        for L in sorted(groups):
            if L == 0:
                continue
            def bary(i):
                ns = [order[a] for k, (a, b) in enumerate(edges) if b == i and k not in back and layer.get(a) == L - 1]
                return sum(ns) / len(ns) if ns else order[i]
            groups[L].sort(key=bary)
            for j, i in enumerate(groups[L]):
                order[i] = j
    return layer, order, back, groups


def place_layers(ids, edges, box, node_size):
    """Positions for a layered graph in box (x, y, w, h). More than six layers wrap into two rows, the second read
    right to left, as a snake, so arrows stay short. node_size(id, max_w) -> (w, h)."""
    layer, order, back, groups = layered(ids, edges)
    nL = max(layer.values()) + 1 if layer else 1
    bx, by, bw, bh = box
    rows = 2 if nL > 6 else 1
    per = int(math.ceil(nL / float(rows)))
    pos, size = {}, {}
    colw = bw / float(per)
    rowh = bh / float(rows)
    for L, g in groups.items():
        row, col = divmod(L, per)
        if row == 1:
            col = per - 1 - col
        cx = bx + colw * (col + 0.5)
        n = len(g)
        for j, i in enumerate(g):
            w, h = node_size(i, min(250, colw - 34), min(110, rowh / max(1, n) - 22))
            size[i] = (w, h)
            cy = by + rowh * row + rowh * (j + 0.5) / n
            pos[i] = (cx, cy)
    return pos, size, back


# ---- story: a five-year-old's picture ------------------------------------------------------------------------------

def story(d, t):
    bx, by, bw, bh = body_box(d)
    P = d.get("panels", [])[:5]
    n = max(1, len(P))
    gap = 54
    pw = min(250, (bw - gap * (n - 1)) / n)
    total = pw * n + gap * (n - 1)
    x0 = bx + (bw - total) / 2
    ph = min(bh - 10, 330)
    y0 = by + (bh - ph) / 2
    b = ""
    step = 2.6 / n
    cycle = 2.4 / n if n else 1
    lifeT = t - 4.3
    cur = int(lifeT / cycle) % n if lifeT >= 0 else -1
    alive = live(t)
    for i, p in enumerate(P):
        x = x0 + i * (pw + gap)
        a = 0.5 + i * step
        op = seg(t, a, a + 0.5)
        lit = alive if i == cur else 0.0
        col = PALETTE[i % len(PALETTE)]
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="16" fill="%s" stroke="%s" stroke-width="%.1f" opacity="%.3f"/>' % (
            x, y0, pw, ph, PLATE, YEL if lit > 0.5 else col, 2.4 + 2 * lit, op)
        bob = math.sin((t - a) * 2.4) * 4 * alive if t > a + 0.5 else 0
        b += icon(p.get("icon", "box"), x + pw / 2, y0 + ph * 0.36 + bob, min(pw * 0.56, ph * 0.46), YEL if lit > 0.5 else col, op)
        size, lines = fit(p.get("label", ""), pw - 24, 21, 12, 3, True)
        b += lines_at(x + pw / 2, y0 + ph * 0.78, lines, size, INK, op)
        if i < n - 1:
            ax, ay = x + pw + 8, y0 + ph / 2
            b += draw_edge("M%.1f,%.1f L%.1f,%.1f" % (ax, ay, ax + gap - 16, ay), gap - 16, seg(t, a + 0.5, a + 0.5 + step * 0.8), DIM)
    if lifeT >= 0 and n > 1:
        q = (lifeT % (cycle * n)) / (cycle * n)
        tx = x0 + pw / 2 + q * (total - pw)
        b += token(tx, y0 + ph + 26, alive, 8)
    return b


# ---- use cases ------------------------------------------------------------------------------------------------------

def actor(x, y, label, op, color=INK, lit=0.0):
    if op <= 0:
        return ""
    c = YEL if lit > 0.5 else color
    s = '<g opacity="%.3f" stroke="%s" stroke-width="3" fill="none">' % (op, c)
    s += '<circle cx="%.1f" cy="%.1f" r="13"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x, y, x, y + 13, x, y + 52)
    s += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/></g>' % (
        x - 24, y + 27, x + 24, y + 27, x, y + 52, x - 18, y + 82, x, y + 52, x + 18, y + 82)
    size, lines = fit(label, 170, 16, 11, 2, True)
    return s + lines_at(x, y + 104 + (len(lines) - 1) * size * 0.6, lines, size, c, op)


def usecase(d, t):
    bx, by, bw, bh = body_box(d)
    A = d.get("actors", [])[:4]
    C = d.get("cases", [])[:6]
    left = [a for a in A if a.get("side", "left") != "right"]
    right = [a for a in A if a.get("side") == "right"]
    sx0 = bx + (200 if left else 40)
    sx1 = bx + bw - (200 if right else 40)
    sy0, sy1 = by + 6, by + bh - 6
    b = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="12" fill="none" stroke="%s" stroke-width="2.4" %s/>' % (
        sx0, sy0, sx1 - sx0, sy1 - sy0, INK, drawn(2 * ((sx1 - sx0) + (sy1 - sy0)), seg(t, 0.2, 1.2)))
    b += text(sx1 - 14, sy1 - 12, "«system» " + d.get("system", ""), 14, DIM, seg(t, 0.8, 1.3), "end", 600, MONO)
    n = len(C)
    cols = 2 if n > 3 else 1
    per = int(math.ceil(n / float(cols))) if n else 1
    cw = (sx1 - sx0) / cols
    ew = min(cw - 40, 300) / 2
    eh = min(46, (sy1 - sy0 - 40) / max(1, per) / 2 - 8)
    cpos = {}
    for i, c in enumerate(C):
        col, row = divmod(i, per)
        cx = sx0 + cw * (col + 0.5)
        cy = sy0 + 16 + (sy1 - sy0 - 40) * (row + 0.5) / per
        cpos[c["id"]] = (cx, cy)
    apos = {}
    for side, group in (("left", left), ("right", right)):
        for j, a in enumerate(group):
            x = bx + 90 if side == "left" else bx + bw - 90
            y = by + (bh - 10) * (j + 0.5) / len(group) - 62
            apos[a["id"]] = (x, y)
    links = [l for l in d.get("links", []) if l[0] in apos and l[1] in cpos]
    lifeT = t - 4.6
    cyc = 3.0 / max(1, n)
    hi = int(lifeT / cyc) % max(1, n) if lifeT >= 0 else -1
    alive = live(t)
    hi_id = C[hi]["id"] if 0 <= hi < n else None
    for k, (aid, cid) in enumerate(links):
        (ax, ay), (cx, cy) = apos[aid], cpos[cid]
        x1, y1 = ax + (28 if cx > ax else -28), ay + 30
        ex, ey = clip_to_box(cx, cy, ew, eh, x1, y1, "rect")
        dx, dy = ex - cx, ey - cy
        L = math.hypot(dx, dy) or 1
        ex, ey = cx + dx / L * min(L, ew * 0.98), cy + dy / L * min(L, eh * 1.2)
        lit = alive if cid == hi_id else 0
        path = "M%.1f,%.1f L%.1f,%.1f" % (x1, y1, ex, ey)
        b += draw_edge(path, math.hypot(ex - x1, ey - y1), seg(t, 3.2 + k * 0.15, 3.8 + k * 0.15), YEL if lit > 0.5 else DIM, head=False, width=1.8 + lit)
    for i, c in enumerate(C):
        cx, cy = cpos[c["id"]]
        op = seg(t, 1.2 + i * 0.3, 1.7 + i * 0.3)
        lit = alive if c["id"] == hi_id else 0
        b += '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="%.1f" opacity="%.3f"/>' % (
            cx, cy, ew, eh, "#2b2a1f" if lit > 0.5 else PLATE, YEL if lit > 0.5 else BLUE, 3.4 if lit > 0.5 else 2.2, op)
        size, lines = fit(c.get("label", ""), ew * 1.62, 17, 11, 2, True)
        b += lines_at(cx, cy, lines, size, INK, op)
    for j, a in enumerate(A):
        x, y = apos[a["id"]]
        lit = alive if hi_id and [a["id"], hi_id] in [list(l) for l in links] else 0
        b += actor(x, y, a.get("label", ""), seg(t, 0.6 + j * 0.2, 1.1 + j * 0.2), BLUE if j % 2 else INK, lit)
    return b


# ---- graphs: activity, component, state ----------------------------------------------------------------------------

def graph(d, t, kind):
    bx, by, bw, bh = body_box(d)
    if kind == "activity":
        N = d.get("steps", [])[:9]
        E = d.get("edges", [])
    elif kind == "component":
        N = d.get("parts", [])[:8]
        E = d.get("links", [])
    else:
        N = d.get("states", [])[:8]
        E = d.get("transitions", [])
    if kind == "component" and d.get("system"):
        bx, by, bw, bh = bx + 14, by + 26, bw - 28, bh - 34
    if kind == "state":
        # the initial pseudo-state and the final one are drawn beside their states, not as nodes of their own
        pass
    ids = [n["id"] for n in N]
    nodes = {n["id"]: n for n in N}
    E = [e for e in E if e.get("from") in nodes and e.get("to") in nodes]
    pairs = [(e["from"], e["to"]) for e in E]
    is_init = lambda i: kind == "activity" and nodes[i].get("kind") == "start"  # noqa: E731
    is_end = lambda i: kind == "activity" and nodes[i].get("kind") == "end"  # noqa: E731
    is_dec = lambda i: kind == "activity" and nodes[i].get("kind") == "decision"  # noqa: E731

    def node_size(i, maxw, maxh):
        if is_init(i) or is_end(i):
            return (36, 36)
        lab = nodes[i].get("label", "")
        if is_dec(i):
            s, ls = fit(lab, 120, 15, 10, 2, True)
            return (min(maxw, 170), min(maxh, 96))
        s, ls = fit(lab, maxw - 24, 19, 12, 3, True)
        w = min(maxw, max(150 if kind == "component" else 130, max(width_of(l, s, True) for l in ls) + 40))
        h = min(maxh, max(70 if kind == "component" else 58, len(ls) * s * 1.22 + (30 if nodes[i].get("sub") else 18) + (16 if kind == "component" else 0)))
        return (w, h)
    pos, size, back = place_layers(ids, pairs, (bx, by, bw, bh), node_size)
    b = ""
    if kind == "component" and d.get("system"):
        ox, oy, ow, oh = bx - 14, by - 26, bw + 28, bh + 34
        z = seg(t, 0.2, 1.1)
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="14" fill="none" stroke="%s" stroke-width="2.2" opacity="%.3f"/>' % (
            lerp(ox + ow * 0.3, ox, z), lerp(oy + oh * 0.3, oy, z), lerp(ow * 0.4, ow, z), lerp(oh * 0.4, oh, z), INK, 0.4 + 0.6 * z)
        b += text(ox + 16, oy + 20, "«system» " + d["system"], 14, DIM, seg(t, 0.8, 1.2), "start", 600, MONO)
    n = len(ids)
    step = 2.6 / max(1, n)
    appear_at = {i: 0.6 + k * step for k, i in enumerate(ids)}
    # edges, drawn after both ends are there
    epaths = []
    for k, (e, (a, c)) in enumerate(zip(E, pairs)):
        (x1, y1), (x2, y2) = pos[a], pos[c]
        sa, sc = size[a], size[c]
        shape = lambda i: "circle" if (is_init(i) or is_end(i)) else ("diamond" if is_dec(i) else "rect")  # noqa: E731
        if a == c:
            # a self-loop: a small arc over the box
            w2, h2 = sa[0] / 2, sa[1] / 2
            path = "M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (x1 - 18, y1 - h2, x1 - 30, y1 - h2 - 60, x1 + 30, y1 - h2 - 60, x1 + 18, y1 - h2)
            L = 150
            at = (lambda X, Y, hh: (lambda p: (X - 18 + 36 * p, Y - hh - 45 * math.sin(math.pi * p))))(x1, y1, h2)
            lab_xy = (x1, y1 - h2 - 58)
        else:
            bend = 0.0
            if k in back:
                bend = 70.0 if (x2 <= x1) else -70.0
            elif any((pc, pa) == (a, c) for pa, pc in pairs):
                bend = 26.0          # two ways between the same pair: bow them apart
            # aim from box edge to box edge; for a bend, aim the clipping at the control side
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            L0 = math.hypot(dx, dy) or 1
            ctl = (mx - dy / L0 * bend, my + dx / L0 * bend)
            p1 = clip_to_box(x1, y1, sa[0] / 2 + 3, sa[1] / 2 + 3, *(ctl if abs(bend) >= 1 else (x2, y2)), shape=shape(a))
            p2 = clip_to_box(x2, y2, sc[0] / 2 + 5, sc[1] / 2 + 5, *(ctl if abs(bend) >= 1 else (x1, y1)), shape=shape(c))
            path, L, at = edge_path(p1, p2, bend)
            lab_xy = at(0.5)
        a0 = max(appear_at[a], appear_at[c]) + 0.4
        a0 = max(a0, 3.0 + k * 0.12)
        epaths.append((path, L, at, a0, e, lab_xy))
    alive = live(t)
    lifeT = t - 4.4
    # the life: activity and state walk a road (edges in order); components send packets on every link
    cur_edge, cur_p = -1, 0.0
    if E and lifeT >= 0 and kind in ("activity", "state"):
        per = max(0.45, min(1.0, 3.1 / len(E)))
        k = int(lifeT / per)
        cur_edge, cur_p = k % len(E), (lifeT - k * per) / per
    for k, (path, L, at, a0, e, (lx, ly)) in enumerate(epaths):
        p = seg(t, a0, a0 + 0.6)
        lit = alive if k == cur_edge else 0
        b += draw_edge(path, L, p, YEL if lit > 0.5 else DIM, dashed=bool(e.get("dashed")), width=2.2 + lit)
        b += label_plate(lx, ly, e.get("label", ""), seg(t, a0 + 0.4, a0 + 0.8), 13, YEL if lit > 0.5 else DIM)
    lit_node = None
    if cur_edge >= 0:
        lit_node = pairs[cur_edge][1] if cur_p > 0.85 else pairs[cur_edge][0]
    for i in ids:
        x, y = pos[i]
        w, h = size[i]
        op = seg(t, appear_at[i], appear_at[i] + 0.5)
        nd = nodes[i]
        lit = alive if i == lit_node else 0
        if is_init(i):
            b += '<circle cx="%.1f" cy="%.1f" r="16" fill="%s" opacity="%.3f"/>' % (x, y, YEL if lit > 0.5 else INK, op)
            if nd.get("label"):
                b += text(x, y + 38, nd["label"], 13, DIM, op, "middle", 400, MONO)
        elif is_end(i):
            b += '<circle cx="%.1f" cy="%.1f" r="18" fill="none" stroke="%s" stroke-width="3" opacity="%.3f"/><circle cx="%.1f" cy="%.1f" r="10" fill="%s" opacity="%.3f"/>' % (
                x, y, INK, op, x, y, YEL if lit > 0.5 else INK, op)
            if nd.get("label"):
                b += text(x, y + 40, nd["label"], 13, DIM, op, "middle", 400, MONO)
        elif is_dec(i):
            c = YEL if lit > 0.5 else LAV
            b += '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f z" fill="%s" stroke="%s" stroke-width="2.2" opacity="%.3f"/>' % (
                x, y - h / 2, x + w / 2, y, x, y + h / 2, x - w / 2, y, PLATE, c, op)
            s, ls = fit(nd.get("label", ""), w * 0.62, 15, 10, 2, True)
            b += lines_at(x, y, ls, s, c, op)
        else:
            col = {"component": BLUE, "state": GREEN}.get(kind, GREEN)
            if nd.get("color") in ("blue", "green", "yellow", "lavender", "red"):
                col = {"blue": BLUE, "green": GREEN, "yellow": YEL, "lavender": LAV, "red": RED}[nd["color"]]
            b += rbox(x - w / 2, y - h / 2, w, h, nd.get("label", ""), op, col, nd.get("sub", ""), lit,
                      rx=22 if kind == "state" else (14 if kind == "activity" else 8),
                      stereo="«component»" if kind == "component" else "")
            if kind == "component" and op > 0:
                b += ('<g opacity="%.3f" stroke="%s" fill="%s" stroke-width="1.4"><rect x="%.1f" y="%.1f" width="15" height="19"/>'
                      '<rect x="%.1f" y="%.1f" width="9" height="4"/><rect x="%.1f" y="%.1f" width="9" height="4"/></g>') % (
                    op, DIM, PLATE, x + w / 2 - 24, y - h / 2 + 7, x + w / 2 - 28.5, y - h / 2 + 10.5, x + w / 2 - 28.5, y - h / 2 + 17.5)
            if kind == "state" and nd.get("initial") and op > 0:
                b += '<circle cx="%.1f" cy="%.1f" r="9" fill="%s" opacity="%.3f"/>' % (x - w / 2 - 38, y, INK, op)
                b += draw_edge("M%.1f,%.1f L%.1f,%.1f" % (x - w / 2 - 28, y, x - w / 2 - 4, y), 24, op, DIM)
            if kind == "state" and nd.get("final") and op > 0:
                b += '<circle cx="%.1f" cy="%.1f" r="11" fill="none" stroke="%s" stroke-width="2.4" opacity="%.3f"/><circle cx="%.1f" cy="%.1f" r="6" fill="%s" opacity="%.3f"/>' % (
                    x + w / 2 + 38, y, INK, op, x + w / 2 + 38, y, INK, op)
                b += draw_edge("M%.1f,%.1f L%.1f,%.1f" % (x + w / 2 + 4, y, x + w / 2 + 25, y), 21, op, DIM)
    if cur_edge >= 0:
        x, y = epaths[cur_edge][2](clamp(cur_p))
        b += token(x, y, alive)
    if kind == "component" and lifeT >= 0:
        for k, (path, L, at, a0, e, _) in enumerate(epaths):
            q = (lifeT * 0.7 + k * 0.23) % 1.0
            x, y = at(q)
            b += '<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s" opacity="%.3f"/>' % (x, y, YEL, alive)
    return b


# ---- sequence ---------------------------------------------------------------------------------------------------------

def sequence(d, t):
    bx, by, bw, bh = body_box(d)
    Ls = d.get("lifelines", [])[:5]
    M = [m for m in d.get("messages", [])[:9] if m.get("from") in {l["id"] for l in Ls} and m.get("to") in {l["id"] for l in Ls}]
    n = max(1, len(Ls))
    colw = bw / n
    xs = {l["id"]: bx + colw * (i + 0.5) for i, l in enumerate(Ls)}
    hw = min(colw - 30, 230)
    b = ""
    for i, l in enumerate(Ls):
        x = xs[l["id"]]
        op = seg(t, 0.4 + i * 0.25, 0.9 + i * 0.25)
        b += rbox(x - hw / 2, by, hw, 56, l.get("label", ""), op, BLUE if i % 2 == 0 else GREEN, size=17)
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.6" stroke-dasharray="6 6" %s/>' % (
            x, by + 58, x, by + bh, FAINT, "" if op >= 1 else 'opacity="%.3f"' % op)
    nm = max(1, len(M))
    gap = (bh - 86) / nm
    step = min(0.42, 3.4 / nm)
    alive = live(t)
    lifeT = t - 5.2
    resend = int(lifeT / 0.36) % nm if lifeT >= 0 else -1
    for k, m in enumerate(M):
        x1, x2 = xs[m["from"]], xs[m["to"]]
        y = by + 84 + gap * (k + 0.5)
        a0 = 1.6 + k * step
        p = seg(t, a0, a0 + 0.45)
        lit = alive if k == resend else 0
        col = YEL if lit > 0.5 else (DIM if m.get("reply") else INK)
        if x1 == x2:
            path, L = "M%.1f,%.1f h46 v%.1f h-42" % (x1 + 6, y - 10, 22), 110
        else:
            off = 6 if x2 > x1 else -6
            path, L = "M%.1f,%.1f L%.1f,%.1f" % (x1 + off, y, x2 - off, y), abs(x2 - x1) - 12
        b += draw_edge(path, L, p, col, dashed=bool(m.get("reply")), width=2.0 + lit, open_head=bool(m.get("reply")))
        if p > 0:
            b += '<rect x="%.1f" y="%.1f" width="10" height="%.1f" fill="%s" stroke="%s" stroke-width="1.2" opacity="%.3f"/>' % (
                x2 - 5, y - 4, max(10, gap * 0.6), PLATE, DIM, p)
        mx = (x1 + x2) / 2 if x1 != x2 else x1 + 80
        fs, fl = fit(m.get("label", ""), max(120, abs(x2 - x1) - 24), 14, 10, 1, False)
        b += text(mx, y - 9, fl[0] if fl else "", fs, YEL if lit > 0.5 else DIM, seg(t, a0 + 0.3, a0 + 0.6), "middle", 400, MONO)
        if lit > 0 and x1 != x2:
            q = clamp(((lifeT % 0.36) / 0.36) * 1.2)
            b += token(lerp(x1, x2, q), y, lit, 6)
    return b


# ---- data: bars and lines -------------------------------------------------------------------------------------------

def nice(v):
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 100:
        s = "{:,.0f}".format(v)
    elif a >= 10:
        s = "%.1f" % v
    elif a >= 1:
        s = "%.2f" % v
    else:
        s = "%.3f" % v
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def bars(d, t):
    bx, by, bw, bh = body_box(d)
    B = d.get("bars", [])[:8]
    if not B:
        return ""
    vals = [float(x.get("value", 0)) for x in B]
    ref = d.get("ref")
    hi = max(vals + ([float(ref["value"])] if ref else []) + [0])
    lo = min(vals + [0])
    span = (hi - lo) or 1.0
    lab_w = 300
    x0 = bx + lab_w + 20
    xw = bw - lab_w - 150
    X = lambda v: x0 + xw * (v - lo) / span  # noqa: E731
    n = len(B)
    rowh = min(64, bh / n)
    y0 = by + (bh - rowh * n) / 2
    b = ""
    unit = d.get("unit", "")
    b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.4" opacity="%.3f"/>' % (X(0), y0 - 8, X(0), y0 + rowh * n + 4, FAINT, seg(t, 0.3, 0.8))
    for i, bar in enumerate(B):
        y = y0 + rowh * i
        a0 = 0.8 + i * (2.6 / n)
        g = seg(t, a0, a0 + 1.0)
        v = vals[i] * g
        col = PALETTE[i % 4] if not bar.get("color") else {"blue": BLUE, "green": GREEN, "yellow": YEL, "lavender": LAV, "red": RED}.get(bar["color"], BLUE)
        fs, fl = fit(bar.get("label", ""), lab_w - 10, 17, 11, 2, True)
        b += lines_at(bx + lab_w - 6 - max(width_of(l, fs, True) for l in fl) / 2, y + rowh / 2, fl, fs, INK, seg(t, a0 - 0.4, a0))
        xa, xb = sorted((X(0), X(v)))
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s" opacity="%.3f"/>' % (xa, y + rowh * 0.2, max(0.5, xb - xa), rowh * 0.6, col, 0.85 * seg(t, a0, a0 + 0.2))
        if g > 0.05:
            b += text(xb + 10 if v >= 0 else xa - 10, y + rowh / 2 + 6, nice(v) + ((" " + unit) if unit else ""), 16, INK, seg(t, a0 + 0.2, a0 + 0.5), "start" if v >= 0 else "end", 600, MONO)
        if bar.get("note"):
            ns, nl = fit(bar["note"], 260, 12.5, 10, 1, False)
            b += text(xb + 10 if v >= 0 else xa - 10, y + rowh / 2 + 22, nl[0], ns, DIM, seg(t, a0 + 0.8, a0 + 1.2), "start" if v >= 0 else "end", 400)
    if ref:
        rx = X(float(ref["value"]))
        op = seg(t, 3.8, 4.3)
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" stroke-dasharray="6 5" opacity="%.3f"/>' % (rx, y0 - 14, rx, y0 + rowh * n + 6, YEL, op)
        b += text(rx, y0 - 20, ref.get("label", ""), 14, YEL, op, "middle", 600, MONO)
    # the life: a light sweeps down the bars, one at a time
    lifeT = t - 4.6
    if lifeT >= 0:
        k = int(lifeT / 0.5) % n
        y = y0 + rowh * k
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" fill="none" stroke="%s" stroke-width="2" opacity="%.3f"/>' % (bx + 6, y + 2, bw - 12, rowh - 4, YEL, 0.7 * live(t))
    return b


def line(d, t):
    bx, by, bw, bh = body_box(d)
    S = d.get("series", [])[:3]
    pts = [p for s in S for p in s.get("points", [])]
    if not pts:
        return ""
    xs, ys = [float(p[0]) for p in pts], [float(p[1]) for p in pts]
    xlo, xhi = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    ylo = 0.0 if 0 <= ymin < 0.3 * ymax else ymin       # an axis from zero when the data start near it
    yhi = ymax
    if xhi == xlo:
        xhi = xlo + 1
    if yhi == ylo:
        yhi = ylo + 1
    pad = (yhi - ylo) * 0.08
    ylo, yhi = (ylo - pad if ylo != 0 else 0.0), yhi + pad
    if ymin >= 0:
        ylo = max(0.0, ylo)                                # never a tick below zero for numbers that are not
    # Ticks on round numbers (1, 2, 2.5 or 5 times a power of ten), the smallest step that covers the data in at most
    # five, the axis widened to whole steps: numbers a reader says, not 2.46 and 0.803 (7 December).
    steps = sorted(m * 10.0 ** e for e in range(-6, 12) for m in (1, 2, 2.5, 5))
    for step in steps:
        a, z = math.floor(ylo / step + 1e-9), math.ceil(yhi / step - 1e-9)
        if z - a <= 5:
            break
    ny = max(1, z - a)
    ylo, yhi = a * step, z * step
    l, r, top, bot = bx + 90, bx + bw - 110, by + 24, by + bh - 50
    X = lambda v: l + (r - l) * (v - xlo) / (xhi - xlo)  # noqa: E731
    Y = lambda v: bot - (bot - top) * (v - ylo) / (yhi - ylo)  # noqa: E731
    op = seg(t, 0.3, 0.8)
    b = '<path d="M%.1f,%.1f V%.1f H%.1f" fill="none" stroke="%s" stroke-width="1.6" opacity="%.3f"/>' % (l, top, bot, r, DIM, op)
    for k in range(ny + 1):
        v = ylo + (yhi - ylo) * k / ny
        b += text(l - 10, Y(v) + 5, nice(v), 13, DIM, op, "end", 400, MONO)
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity="%.3f"/>' % (l, Y(v), r, Y(v), FAINT, 0.5 * op)
    for k in range(5):
        u = xlo + (xhi - xlo) * k / 4
        b += text(X(u), bot + 22, nice(u), 13, DIM, op, "middle", 400, MONO)
    b += text((l + r) / 2, bot + 46, d.get("x_label", ""), 15, DIM, op, "middle", 600)
    b += text(l - 80, top - 18, d.get("y_label", ""), 15, DIM, op, "start", 600)
    for i, s in enumerate(S):
        P = sorted((float(p[0]), float(p[1])) for p in s.get("points", []))
        col = PALETTE[i % 4]
        g = seg(t, 1.0 + i * 0.5, 4.2 + i * 0.5, ease=lambda p: p)
        upto = xlo + (xhi - xlo) * g
        path = [(X(x), Y(y)) for x, y in P if x <= upto]
        if path and g < 1:
            nxt = next(((x, y) for x, y in P if x > upto), None)
            prv = [(x, y) for x, y in P if x <= upto][-1]
            if nxt:
                q = (upto - prv[0]) / ((nxt[0] - prv[0]) or 1)
                path.append((X(upto), Y(lerp(prv[1], nxt[1], q))))
        if len(path) > 1:
            b += '<polyline points="%s" fill="none" stroke="%s" stroke-width="3"/>' % (" ".join("%.1f,%.1f" % p for p in path), col)
        for x, y in P:
            if x <= upto and len(P) <= 40:
                b += '<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (X(x), Y(y), col)
    # The key in one row above the plot, at its right, a swatch before each name (7 December: a name at the line's
    # end was drawn across the line itself).
    kx = r
    for i in reversed(range(len(S))):
        lab, col = S[i].get("label", ""), PALETTE[i % 4]
        if not lab:
            continue
        kop = seg(t, 1.0 + i * 0.5, 1.5 + i * 0.5)
        b += text(kx, top - 18, lab, 14, col, kop, "end", 600)
        kx -= width_of(lab, 14) + 8
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3" opacity="%.3f"/>' % (kx - 22, top - 23, kx, top - 23, col, kop)
        kx -= 40
    lifeT = t - 5.0
    if lifeT >= 0 and S:
        P = sorted((float(p[0]), float(p[1])) for p in S[0].get("points", []))
        k = int(lifeT / 0.3) % len(P)
        b += token(X(P[k][0]), Y(P[k][1]), live(t), 6)
    return b



# ---- five more kinds, of software architecture (14 December 2026) -------------------------------------------------
# Paul, 14 December 2026: "Keep the diagrams, and increase variety of UML and software architecture." A report of a
# fleet's faults wants to say WHERE a program runs (deployment), WHO walks each step (lanes), WHAT a record holds
# (classes), how the programs stand on one another (layers), and what each part was doing on each day (timing).
# They are drawn by the rules of the eight before them: things appear in the spec's order, lines are drawn, the
# diagram lives, and it rests in its last half second.

TONES = {"good": GREEN, "bad": RED, "warn": YEL, "idle": DIM, "info": BLUE, "other": LAV}


def place_columns(ids, edges, box, want):
    """Columns left to right as place_layers makes them, for boxes taller than a node: want(id, max_w) -> (w, h).
    A column too tall for the box has its boxes shortened alike."""
    layer, order, back, groups = layered(ids, edges)
    nL = (max(layer.values()) + 1) if layer else 1
    bx, by, bw, bh = box
    colw = bw / float(nL)
    pos, size = {}, {}
    for L, g in groups.items():
        cx = bx + colw * (L + 0.5)
        sizes = [want(i, min(310, colw - 44)) for i in g]
        total = sum(h for _, h in sizes)
        gap = (bh - total) / (len(g) + 1.0)
        if gap < 14:
            k = (bh - 14.0 * (len(g) + 1)) / total
            sizes, gap = [(w, h * k) for w, h in sizes], 14.0
        y = by + gap
        for i, (w, h) in zip(g, sizes):
            size[i], pos[i] = (w, h), (cx, y + h / 2)
            y += h + gap
    return pos, size, back


def box_links(pos, size, E, back, appear_at, t0=3.0):
    """Every link between two placed boxes, edge of box to edge of box: (path, length, at, when, the link, its middle)."""
    pairs = [(e["from"], e["to"]) for e in E]
    out = []
    for k, (e, (a, c)) in enumerate(zip(E, pairs)):
        (x1, y1), (x2, y2) = pos[a], pos[c]
        bend = 0.0
        if k in back:
            bend = 70.0 if x2 <= x1 else -70.0
        elif any((pc, pa) == (a, c) for pa, pc in pairs):
            bend = 26.0
        mx, my, dx, dy = (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1
        L0 = math.hypot(dx, dy) or 1
        ctl = (mx - dy / L0 * bend, my + dx / L0 * bend)
        p1 = clip_to_box(x1, y1, size[a][0] / 2 + 3, size[a][1] / 2 + 3, *(ctl if abs(bend) >= 1 else (x2, y2)))
        p2 = clip_to_box(x2, y2, size[c][0] / 2 + 5, size[c][1] / 2 + 5, *(ctl if abs(bend) >= 1 else (x1, y1)))
        path, L, at = edge_path(p1, p2, bend)
        out.append((path, L, at, max(max(appear_at[a], appear_at[c]) + 0.4, t0 + k * 0.12), e, at(0.5)))
    return out


def end_shape(kind, at, end, op, color):
    """A UML relation's end, drawn over the line: a hollow triangle (inherits), a diamond hollow (has) or filled (owns)."""
    if op <= 0:
        return ""
    (x, y), (x0, y0) = at(1.0 if end else 0.0), at(0.94 if end else 0.06)
    L = math.hypot(x - x0, y - y0) or 1
    ux, uy = (x - x0) / L, (y - y0) / L
    px, py = -uy, ux
    if kind == "triangle":
        pts, fill = [(x, y), (x - ux * 17 + px * 9.5, y - uy * 17 + py * 9.5), (x - ux * 17 - px * 9.5, y - uy * 17 - py * 9.5)], BG
    else:
        pts = [(x, y), (x - ux * 11 + px * 7, y - uy * 11 + py * 7), (x - ux * 22, y - uy * 22), (x - ux * 11 - px * 7, y - uy * 11 - py * 7)]
        fill = BG if kind == "diamond" else color
    return '<path d="M%s z" fill="%s" stroke="%s" stroke-width="1.8" opacity="%.3f"/>' % (" L".join("%.1f,%.1f" % q for q in pts), fill, color, op)


def swimlane(d, t):
    """UML activity in lanes: the steps left to right in the order given, each in the lane of who does it."""
    bx, by, bw, bh = body_box(d)
    Ls = d.get("lanes", [])[:4]
    lane_of = {l["id"]: k for k, l in enumerate(Ls)}
    N = [n for n in d.get("steps", [])[:8] if n.get("lane") in lane_of]
    nodes = {n["id"]: n for n in N}
    E = [e for e in d.get("edges", []) if e.get("from") in nodes and e.get("to") in nodes]
    head = 172
    laneh = bh / float(max(1, len(Ls)))
    colw = (bw - head - 10) / float(max(1, len(N)))
    b = ""
    for k, l in enumerate(Ls):
        op = seg(t, 0.3 + k * 0.2, 0.8 + k * 0.2)
        col = PALETTE[k % len(PALETTE)]
        y = by + laneh * k
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="8" fill="%s" fill-opacity="0.45" stroke="%s" stroke-width="1.3" opacity="%.3f"/>' % (
            bx, y + 3, bw, laneh - 6, PLATE, FAINT, op)
        b += '<rect x="%.1f" y="%.1f" width="6" height="%.1f" rx="3" fill="%s" opacity="%.3f"/>' % (bx, y + 3, laneh - 6, col, op)
        fs, fl = fit(l.get("label", ""), head - 30, 18, 12, 3, True)
        b += lines_at(bx + 14 + (head - 20) / 2, y + laneh / 2, fl, fs, col, op)
    pos, size, shape = {}, {}, {}
    for k, n in enumerate(N):
        kind = n.get("kind", "action")
        shape[n["id"]] = "circle" if kind in ("start", "end") else ("diamond" if kind == "decision" else "rect")
        pos[n["id"]] = (bx + head + colw * (k + 0.5), by + laneh * (lane_of[n["lane"]] + 0.5))
        size[n["id"]] = (34, 34) if kind in ("start", "end") else (min(colw - 12, 176), min(laneh - 22, 84 if kind == "decision" else 70))
    appear = {n["id"]: 1.0 + k * (2.4 / max(1, len(N))) for k, n in enumerate(N)}
    paths = []
    for k, e in enumerate(E):
        a, c = e["from"], e["to"]
        (x1, y1), (x2, y2) = pos[a], pos[c]
        p1 = clip_to_box(x1, y1, size[a][0] / 2 + 3, size[a][1] / 2 + 3, x2, y2, shape=shape[a])
        p2 = clip_to_box(x2, y2, size[c][0] / 2 + 5, size[c][1] / 2 + 5, x1, y1, shape=shape[c])
        path, L, at = edge_path(p1, p2, 0.0)
        paths.append((path, L, at, max(appear[a], appear[c]) + 0.35, e))
    alive, lifeT = live(t), t - 4.4
    cur, cur_p = -1, 0.0
    if paths and lifeT >= 0:
        per = max(0.4, min(0.9, 3.1 / len(paths)))
        k = int(lifeT / per)
        cur, cur_p = k % len(paths), (lifeT - k * per) / per
    for k, (path, L, at, a0, e) in enumerate(paths):
        lit = alive if k == cur else 0
        b += draw_edge(path, L, seg(t, a0, a0 + 0.5), YEL if lit > 0.5 else DIM, width=2.2 + lit)
    lit_node = None
    if cur >= 0:
        lit_node = E[cur]["to"] if cur_p > 0.85 else E[cur]["from"]
    for n in N:
        i = n["id"]
        (x, y), (w, h) = pos[i], size[i]
        op = seg(t, appear[i], appear[i] + 0.45)
        lit = alive if i == lit_node else 0
        col = PALETTE[lane_of[n["lane"]] % len(PALETTE)]
        if n.get("kind") == "start":
            b += '<circle cx="%.1f" cy="%.1f" r="15" fill="%s" opacity="%.3f"/>' % (x, y, YEL if lit > 0.5 else INK, op)
        elif n.get("kind") == "end":
            b += '<circle cx="%.1f" cy="%.1f" r="17" fill="none" stroke="%s" stroke-width="3" opacity="%.3f"/><circle cx="%.1f" cy="%.1f" r="9" fill="%s" opacity="%.3f"/>' % (
                x, y, INK, op, x, y, YEL if lit > 0.5 else INK, op)
        elif n.get("kind") == "decision":
            c = YEL if lit > 0.5 else col
            b += '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f z" fill="%s" stroke="%s" stroke-width="2.2" opacity="%.3f"/>' % (
                x, y - h / 2, x + w / 2, y, x, y + h / 2, x - w / 2, y, PLATE, c, op)
            fs, fl = fit(n.get("label", ""), w * 0.6, 14, 9.5, 2, True)
            b += lines_at(x, y, fl, fs, c, op)
        else:
            b += rbox(x - w / 2, y - h / 2, w, h, n.get("label", ""), op, col, n.get("sub", ""), lit, rx=14, size=16)
    for k, (path, L, at, a0, e) in enumerate(paths):      # a road's word, over the boxes: a short road is all box
        if e.get("label"):
            lx, ly = at(0.5)
            b += label_plate(lx, ly - 15, e["label"], seg(t, a0 + 0.3, a0 + 0.7), 12.5, YEL if (alive and k == cur) else DIM)
    if cur >= 0:
        x, y = paths[cur][2](clamp(cur_p))
        b += token(x, y, alive)
    return b


def layers(d, t):
    """An architecture in layers, the outermost on top: a call goes down through them and its answer comes back up."""
    bx, by, bw, bh = body_box(d)
    Ls = d.get("layers", [])[:5]
    n = max(1, len(Ls))
    gap = 12.0
    h = (bh - gap * (n - 1)) / n
    head = 250
    alive, lifeT = live(t), t - 4.4
    road = list(range(n)) + list(range(n - 2, -1, -1)) if n > 1 else [0]
    per = max(0.35, min(0.7, 3.1 / len(road)))
    cur = road[int(lifeT / per) % len(road)] if lifeT >= 0 else -1
    b = ""
    for k, l in enumerate(Ls):
        y = by + (h + gap) * k
        op = seg(t, 0.4 + k * 0.45, 1.0 + k * 0.45)
        col = PALETTE[k % len(PALETTE)]
        lit = alive if k == cur else 0
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="10" fill="%s" stroke="%s" stroke-width="%.1f" opacity="%.3f"/>' % (
            bx, y, bw, h, PLATE, YEL if lit > 0.5 else col, 2.0 + 2 * lit, op)
        if lit > 0:
            b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="10" fill="%s" fill-opacity="%.3f"/>' % (bx, y, bw, h, YEL, 0.08 * lit)
        fs, fl = fit(l.get("label", ""), head - 36, 19, 12, 2, True)
        b += lines_at(bx + 18 + (head - 36) / 2, y + h / 2 - (9 if l.get("sub") else 0), fl, fs, col, op)
        if l.get("sub"):
            ss, sl = fit(l["sub"], head - 30, 13, 9.5, 1, False)
            b += text(bx + 18 + (head - 36) / 2, y + h / 2 + len(fl) * fs * 0.61 + 6, sl[0], ss, DIM, op, "middle", 400, MONO)
        parts = l.get("parts", [])[:5]
        pw = (bw - head - 16) / float(max(1, len(parts)))
        for j, part in enumerate(parts):
            pop = seg(t, 1.2 + k * 0.45 + j * 0.12, 1.6 + k * 0.45 + j * 0.12)
            b += rbox(bx + head + pw * j + 6, y + 9, pw - 12, h - 18, part, pop, FAINT, rx=7, size=16, fill=BG)
        if k < n - 1:
            ax = bx + head - 12
            b += draw_edge("M%.1f,%.1f L%.1f,%.1f" % (ax, y + h - 1, ax, y + h + gap + 1), gap + 2, seg(t, 1.3 + k * 0.45, 1.7 + k * 0.45), DIM, head=False)
    if cur >= 0 and n > 1:
        step = int(lifeT / per) % len(road)
        q = (lifeT - int(lifeT / per) * per) / per
        nxt = road[(step + 1) % len(road)]
        ya, yb = by + (h + gap) * cur + h / 2, by + (h + gap) * nxt + h / 2
        b += token(bx + head - 12, lerp(ya, yb, smooth_step(q)), alive, 7)
    return b


def smooth_step(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)


def deployment(d, t):
    """UML deployment: each machine a node (a box with depth), what it holds inside it, the wires between the nodes."""
    bx, by, bw, bh = body_box(d)
    N = d.get("nodes", [])[:5]
    nodes = {n["id"]: n for n in N}
    ids = [n["id"] for n in N]
    E = [e for e in d.get("links", []) if e.get("from") in nodes and e.get("to") in nodes]

    def want(i, maxw):
        holds = nodes[i].get("holds", [])[:4]
        widest = max([width_of(nodes[i].get("label", ""), 18, True) + 44] + [width_of(a, 13.5) + 64 for a in holds])
        return (min(maxw, max(200, widest)), 66 + (16 if nodes[i].get("sub") else 0) + 34 * len(holds) + (8 if holds else 0))
    pos, size, back = place_columns(ids, [(e["from"], e["to"]) for e in E], (bx, by + 10, bw, bh - 10), want)
    appear = {i: 0.5 + k * (2.2 / max(1, len(ids))) for k, i in enumerate(ids)}
    links = box_links(pos, size, E, back, appear)
    alive, lifeT = live(t), t - 4.4
    b = ""
    for path, L, at, a0, e, (lx, ly) in links:
        b += draw_edge(path, L, seg(t, a0, a0 + 0.6), DIM, head=bool(e.get("arrow", True)))
        b += label_plate(lx, ly, e.get("label", ""), seg(t, a0 + 0.4, a0 + 0.8), 13)
    for k, i in enumerate(ids):
        (cx, cy), (w, h) = pos[i], size[i]
        x, y, dp = cx - w / 2, cy - h / 2, 11
        op = seg(t, appear[i], appear[i] + 0.5)
        if op <= 0:
            continue
        col = PALETTE[k % len(PALETTE)]
        nd = nodes[i]
        b += '<g opacity="%.3f">' % op
        b += '<path d="M%.1f,%.1f l%d,-%d h%.1f l-%d,%d z" fill="%s" stroke="%s" stroke-width="1.8"/>' % (x, y, dp, dp, w, dp, dp, BG, col)
        b += '<path d="M%.1f,%.1f l%d,-%d v%.1f l-%d,%d z" fill="%s" stroke="%s" stroke-width="1.8"/>' % (x + w, y, dp, dp, h, dp, dp, BG, col)
        b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="2.2"/>' % (x, y, w, h, PLATE, col)
        b += text(cx, y + 18, "«%s»" % nd.get("stereo", "device"), 11.5, DIM, 1, "middle", 400, MONO)
        fs, fl = fit(nd.get("label", ""), w - 20, 18, 12, 1, True)
        b += text(cx, y + 41, fl[0] if fl else "", fs, INK, 1, "middle", 600)
        top = y + 54
        if nd.get("sub"):
            ss, sl = fit(nd["sub"], w - 18, 12.5, 9.5, 1, False)
            b += text(cx, y + 58, sl[0], ss, DIM, 1, "middle", 400, MONO)
            top += 16
        b += "</g>"
        for j, art in enumerate(nd.get("holds", [])[:4]):
            aop = seg(t, appear[i] + 0.5 + j * 0.15, appear[i] + 0.9 + j * 0.15)
            if aop <= 0:
                continue
            ay = top + j * (h - (top - y) - 8) / max(1, len(nd.get("holds", [])[:4]))
            ah = min(28.0, (h - (top - y) - 8) / max(1, len(nd.get("holds", [])[:4])) - 5)
            b += '<g opacity="%.3f"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s" stroke="%s" stroke-width="1.3"/>' % (aop, x + 10, ay, w - 20, ah, BG, FAINT)
            b += '<path d="M%.1f,%.1f h8 l4,4 v10 h-12 z" fill="none" stroke="%s" stroke-width="1.2"/>' % (x + 17, ay + ah / 2 - 7, DIM)
            fs, fl = fit(art, w - 62, 13.5, 9.5, 1, False)
            b += text(x + 38, ay + ah / 2 + fs * 0.35, fl[0] if fl else "", fs, INK, 1, "start", 400, MONO) + "</g>"
    if lifeT >= 0:
        for k, (path, L, at, a0, e, _) in enumerate(links):
            x, y = at((lifeT * 0.6 + k * 0.27) % 1.0)
            b += '<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s" opacity="%.3f"/>' % (x, y, YEL, alive)
    return b


def classes(d, t):
    """UML classes: a name, what it holds, what it does; a relation's end says how two stand (inherits, has, owns, uses)."""
    bx, by, bw, bh = body_box(d)
    N = d.get("classes", [])[:6]
    nodes = {n["id"]: n for n in N}
    ids = [n["id"] for n in N]
    E = [e for e in d.get("relations", []) if e.get("from") in nodes and e.get("to") in nodes]
    rowh = 20.0

    def want(i, maxw):
        nd = nodes[i]
        rows = nd.get("attrs", [])[:5] + nd.get("ops", [])[:4]
        widest = max([width_of(nd.get("label", ""), 18, True) + 36] + [width_of(r, 13) * 1.12 + 30 for r in rows])
        return (min(maxw, max(180, widest)), 40 + (15 if nd.get("stereo") else 0) + 10 + rowh * len(nd.get("attrs", [])[:5]) + 10 + rowh * len(nd.get("ops", [])[:4]) + 4)
    pos, size, back = place_columns(ids, [(e["from"], e["to"]) for e in E], (bx, by, bw, bh), want)
    appear = {i: 0.5 + k * (2.3 / max(1, len(ids))) for k, i in enumerate(ids)}
    links = box_links(pos, size, E, back, appear)
    alive, lifeT = live(t), t - 4.4
    cur = int(lifeT / 0.6) % len(links) if (links and lifeT >= 0) else -1
    b = ""
    for k, (path, L, at, a0, e, (lx, ly)) in enumerate(links):
        kind = e.get("kind", "calls")
        p = seg(t, a0, a0 + 0.6)
        lit = alive if k == cur else 0
        col = YEL if lit > 0.5 else DIM
        b += draw_edge(path, L, p, col, dashed=kind == "uses", head=kind in ("uses", "calls"), width=2.0 + lit, open_head=kind == "uses")
        if kind == "inherits":
            b += end_shape("triangle", at, True, seg(t, a0 + 0.5, a0 + 0.7), col)
        elif kind in ("has", "owns"):
            b += end_shape("diamond" if kind == "has" else "filled", at, False, seg(t, a0 + 0.1, a0 + 0.3), col)
        b += label_plate(lx, ly, e.get("label", kind if kind in ("inherits", "has", "owns", "uses") else ""), seg(t, a0 + 0.4, a0 + 0.8), 12.5, col)
    lit_nodes = (E[cur]["from"], E[cur]["to"]) if cur >= 0 else ()
    for k, i in enumerate(ids):
        (cx, cy), (w, h) = pos[i], size[i]
        x, y = cx - w / 2, cy - h / 2
        op = seg(t, appear[i], appear[i] + 0.5)
        if op <= 0:
            continue
        nd = nodes[i]
        attrs, ops = nd.get("attrs", [])[:5], nd.get("ops", [])[:4]
        lit = alive if i in lit_nodes else 0
        col = YEL if lit > 0.5 else PALETTE[k % len(PALETTE)]
        k_h = h / float(40 + (15 if nd.get("stereo") else 0) + 10 + rowh * len(attrs) + 10 + rowh * len(ops) + 4)   # a shortened column
        rh = rowh * k_h
        b += '<g opacity="%.3f"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (op, x, y, w, h, PLATE, col, 2.2 + lit)
        ty = y + 8
        if nd.get("stereo"):
            b += text(cx, ty + 10, "«%s»" % nd["stereo"], 11.5, DIM, 1, "middle", 400, MONO)
            ty += 15 * k_h
        fs, fl = fit(nd.get("label", ""), w - 18, 18, 12, 1, True)
        b += text(cx, ty + 20 * k_h, fl[0] if fl else "", fs, INK, 1, "middle", 600)
        ty += 32 * k_h
        for rows, pop0 in ((attrs, 0.5), (ops, 0.8)):
            b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.4"/>' % (x, ty, x + w, ty, col)
            ty += 5 * k_h
            for j, r in enumerate(rows):
                rs, rl = fit(r, w - 22, 13, 9, 1, False)
                rop = seg(t, appear[i] + pop0 + j * 0.1, appear[i] + pop0 + 0.3 + j * 0.1)
                b += text(x + 11, ty + rh * (j + 0.72), rl[0] if rl else "", rs, INK if rows is attrs else BLUE, rop, "start", 400, MONO)
            ty += rh * len(rows) + 5 * k_h
        b += "</g>"
    return b


def timing(d, t):
    """UML timing: each lane's state along one clock, drawn as a cursor crosses it; marks are the moments named."""
    bx, by, bw, bh = body_box(d)
    Ls = d.get("lanes", [])[:5]
    xs = [v for l in Ls for sp in l.get("spans", []) for v in (sp["from"], sp["to"])] + [k["at"] for k in d.get("ticks", [])]
    x0, x1 = (min(xs), max(xs)) if xs else (0.0, 1.0)
    head, foot, top = 200, 34, 30 if d.get("marks") else 6
    px = lambda v: bx + head + (bw - head - 14) * (v - x0) / float((x1 - x0) or 1)   # noqa: E731
    n = max(1, len(Ls))
    laneh = (bh - foot - top) / float(n)
    sweep = seg(t, 1.0, 4.3, ease=lambda p: clamp(p))
    alive, lifeT = live(t), t - 4.6
    span_len = LEN - REST - 0.3 - 4.6
    cursor = px(x1) if lifeT < 0 else lerp(px(x0), px(x1), clamp(lifeT / span_len))
    edge = lerp(px(x0), px(x1), sweep)
    b = ""
    for k in d.get("ticks", []):
        op = seg(t, 0.4, 0.9)
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity="%.3f"/>' % (px(k["at"]), by + top, px(k["at"]), by + bh - foot + 6, FAINT, op)
        b += text(px(k["at"]), by + bh - 8, k.get("label", ""), 13.5, DIM, op, "middle", 400, MONO)
    for i, l in enumerate(Ls):
        y = by + top + laneh * i
        op = seg(t, 0.3 + i * 0.15, 0.8 + i * 0.15)
        fs, fl = fit(l.get("label", ""), head - 20, 17, 11, 2, True)
        b += lines_at(bx + (head - 10) / 2, y + laneh / 2, fl, fs, INK, op)
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity="%.3f"/>' % (bx + head, y + laneh - 1, bx + bw - 14, y + laneh - 1, FAINT, op)
        for sp in l.get("spans", []):
            a, c = px(sp["from"]), min(px(sp["to"]), edge)
            if c <= a + 0.5:
                continue
            col = TONES.get(sp.get("tone", "info"), BLUE)
            full = px(sp["to"]) - a
            now = alive if (lifeT >= 0 and a <= cursor <= px(sp["to"])) else 0
            b += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="%.1f"/>' % (
                a + 1.5, y + 8, c - a - 3, laneh - 18, col, 0.22 + 0.2 * now, col, 1.8 + 1.4 * now)
            if c - a > full * 0.6 and sp.get("state"):
                ss, sl = fit(sp["state"], full - 14, 15, 9.5, 2, False)
                if sl and max(width_of(x, ss) for x in sl) <= full - 8:
                    b += lines_at(a + full / 2, y + laneh / 2 - 1, sl, ss, INK, seg(c - a, full * 0.6, full), 600 if now > 0.5 else 400)
    for m in d.get("marks", []):
        x = px(m["at"])
        op = seg(edge, x - 2, x + 30)
        if op > 0:
            b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.6" stroke-dasharray="5 5" opacity="%.3f"/>' % (x, by + 22, x, by + bh - foot, YEL, op)
            anchor = "end" if x > bx + bw - 180 else ("start" if x < bx + head + 120 else "middle")
            b += text(x + (-4 if anchor == "end" else 4 if anchor == "start" else 0), by + 14, m.get("label", ""), 13.5, YEL, op, anchor, 600)
    if 0 < sweep < 1 or (lifeT >= 0 and alive > 0):
        cx = edge if sweep < 1 else cursor
        b += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.4" opacity="%.3f"/>' % (cx, by + top - 4, cx, by + bh - foot + 4, YEL, 1 if sweep < 1 else alive)
    return b


DRAW = {"story": story, "usecase": usecase, "activity": lambda d, t: graph(d, t, "activity"),
        "component": lambda d, t: graph(d, t, "component"), "state": lambda d, t: graph(d, t, "state"),
        "sequence": sequence, "bars": bars, "line": line,
        "swimlane": swimlane, "layers": layers, "deployment": deployment, "class": classes, "timing": timing}


def normalized(d, pass_no=0):
    """The diagram with its level and kicker filled in from its kind and the pass it belongs to."""
    d = dict(d)
    kind = d.get("kind", "story")
    if kind not in DRAW:
        raise SystemExit("uml: %s: kind %r is not one of %s" % (d.get("id"), kind, ", ".join(sorted(DRAW))))
    d.setdefault("level", KIND_LEVEL[kind])
    if not d.get("kicker"):
        head = PASS_NAME.get(pass_no, "Test data" if kind in ("bars", "line") else "")
        d["kicker"] = " · ".join(x for x in (head, KIND_NAME[kind]) if x and not (kind in ("bars", "line") and x == "test data" and head == "Test data"))
    return d


def picture(d, t):
    return frame(d, DRAW[d["kind"]](d, t), t)


def render_one(d, out_dir, still=False, size=None):
    """ID.png, the last frame; and ID.mp4, the loop, unless still. `size` (w, h) draws the same picture smaller: a
    paragraph's diagram, shown at half the column, is drawn at 640 by 360 (a quarter of the pixels, the same words)."""
    os.makedirs(out_dir, exist_ok=True)
    w, h = size or (W, H)
    png = os.path.join(out_dir, d["id"] + ".png")
    F.render(picture(d, LEN - 0.01), png, w, h)
    if still:
        return png, None
    mp4 = os.path.join(out_dir, d["id"] + ".mp4")
    F.render_film(lambda t: picture(d, t), LEN, FPS, (w, h), mp4, crf=30)
    return png, mp4


def main(a):
    if len(a) < 2:
        print(__doc__)
        sys.exit(2)
    spec = json.load(open(a[0]))
    out, still = a[1], "--still" in a
    only = [x for x in a[2:] if not x.startswith("--")]
    ds = spec.get("diagrams", [spec]) if isinstance(spec, dict) else spec
    for d in ds:
        if only and d.get("id") not in only:
            continue
        png, mp4 = render_one(normalized(d, d.get("pass", 0)), out, still)
        print(png if still else "%s: %d KB" % (mp4, os.path.getsize(mp4) // 1024))


if __name__ == "__main__":
    main(sys.argv[1:])
