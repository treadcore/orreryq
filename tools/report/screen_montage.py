#!/usr/bin/env python3
"""screen_montage.py fetch [HOST] [STAMP]  -- a recording of the glass, from the machine that made it, to output/screen/
   screen_montage.py make BASE [BASE ...] [--moments N] [--before S] [--after S] [--title T] [--out OUT.mp4]
                                            -- its moments, cut, as a montage in orrery's look; several
                                               recordings are a reel, a chapter each
   screen_montage.py ff BASE [--speed N] [--moments N] [--title T] [--out OUT.mp4]
                                            -- the whole match, watched fast-forward: N times (8) between
                                               the moments, slowing to real time at each one

Paul, 5 December: "i want to see another auto battle world map ... i want a rigged team larger than the opponents
... record it. then transfer it here. then make a montoge. perhaps cut the recordings up for interesting moments.
this is part of orrery montage video effects."

THE RECORDING is not a trace but the screen itself: copal's lab kit reads bosporus's Matrox G200eW straight from its
video memory (copal tools/lab/bosporus/vramcap.c, 08-vramcap.sh treadcore), changed frames only, each frame stamped
with when it was read. It leaves three files a recording, all fetched here:
  vramcap-STAMP.mkv    the frames, lossless H.264 RGB, stamped by the wall clock as they arrived
  vramcap-STAMP.times  a line a frame: when its read began and ended, ms from the start (the exact clock)
  vramcap-STAMP.info   w, rows, step, x, y, fps, game="...", zoom= (key=value)

THE MOMENTS are found in the pictures, because the game writes no log of them. treadcore draws what is hostile
or violent in warm colours: a muzzle flash and its sparks and a hit's sparks in orange (battlefield.rs), a
longshot's line and the cross on its target, a strike drone's line, a foe's bearing arc and a hostile aircraft's
ring in red (render.rs). Every frame's count of such pixels -- red to amber, blue under 0.6 of red -- less its
running median over SETTLE seconds (the screen's steady warmth: a pillbox's range ring, the HUD's amber), is the
frame's FIRE; a count, not a place, so the camera scrolling does not raise it. The peaks of fire, the highest
first, no two closer than a clip and a gap, and none under FLOOR of the highest, are the moments. On the first
world recording (5 December) the peaks were the autopilot's longshots landing on two pillboxes. That finds
fights, not kills: a kill and a duel look alike in orange.

THE FILM is orrery's montage's grammar (tools/montage.py): 1280 x 720 at 30 frames a second; a card over the
battlefield behind a veil; each moment from BEFORE (1.0 s) to AFTER (0.5 s) of its peak, at the speed it was
recorded, a title holding the upper right for 0.25 s when the moment changes; the hottest moment again at half
speed and closer; a last card of every moment. Under the picture runs the whole recording's fire, the moments lit
in amber and the playhead in phosphor, so the eye can see why each was chosen. Each output frame shows the frame
that was on the glass at that instant (the latest read before it), so a recording of 8 frames a second plays at
its own pace, held, not smeared.

Written to orrery's output/ (ORRERY_OUTPUT) as treadcore-screen-montage-STAMP.mp4, with a .json of its moments.
Several recordings make a REEL, treadcore-screen-reel-LASTSTAMP.mp4: a chapter each, in the order given, opening on
its own card (its map, its sides, how fast it was read) and closing on its own replay; FIVE moments a chapter
unless --moments says otherwise; the last card every chapter's moments, a column each.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import montage as mt  # noqa: E402

W, H, FPS = mt.W, mt.H, mt.FPS
BG = (11, 16, 13)                      # montage.card's #0b100d
INK, SUB = (232, 232, 232), (159, 212, 255)
STRIP_H = 30                           # the fire under the picture
BEFORE, AFTER, TITLE_S = 1.0, 0.5, mt.TITLE_S
SETTLE = 6.0                           # seconds of running median: the screen's steady orange
GAP = 2.0                              # seconds between two moments, at least
FLOOR = 0.3                            # a moment's fire, at least this share of the highest's
SCREEN = os.path.join(mt.OUTPUT, "screen")
# A treadcore window's own furniture, in pixels, round the battlefield it shows: the tool column on the left,
# the panel on the right (shells, drones, kills), the title strip and the status lines. In a recording of
# several windows (08-vramcap.sh team) the fire is counted on the battlefields only: the panel's red shell
# squares change whenever a tank fires or reloads.
PANEL_L, PANEL_R, PANEL_T, PANEL_B = 54, 150, 20, 40
SSH_OPTS = ["-o", "ConnectTimeout=8", "-o", "ControlMaster=no", "-o", "ControlPath=none"]


def font(face, size):
    path, index = {"sans": ("/System/Library/Fonts/Helvetica.ttc", 0), "sans_b": ("/System/Library/Fonts/Helvetica.ttc", 1),
                   "mono": ("/System/Library/Fonts/Menlo.ttc", 0), "mono_b": ("/System/Library/Fonts/Menlo.ttc", 1)}[face]
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return ImageFont.load_default(size=size)


def clock(t):
    return "%d:%04.1f" % (int(t // 60), t % 60)


WORDS = "none one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen".split()


def sides(game, many):
    """The windows' sides from the game's --team-sizes, as the host seats them (the windows first, in team order):
    a short form for a title ("one team", "three teams") and a long one for a card."""
    sizes = []
    if "--team-sizes" in game:
        sizes = [int(x) for x in game.split("--team-sizes", 1)[1].split()[0].split(",") if x.strip().isdigit()]
    sizes = sizes or [many]
    left, wins, bots = many, [], 0
    for n in sizes:
        w = min(n, left)
        left -= w
        bots += n - w
        if w:
            wins.append(w)
    word = lambda k: WORDS[k] if k < len(WORDS) else str(k)
    if len(wins) == 1:
        short, long = "one team", "all on team 0"
    else:
        short = "%s teams" % word(len(wins))
        long = "teams of %s and %d" % (", ".join(str(w) for w in wins[:-1]), wins[-1])
    if bots:
        long += ", %d bot%s on the others" % (bots, "s" if bots > 1 else "")
    return short, long
MAPS = {"world": "the world", "europe": "Europe", "atlantic": "the Americas", "naval": "the naval map", "island": "the island",
        "industry": "the industrial island"}


def describe(game):
    """The game's flags in words: ('the world', 'ten tanks against three and three, at double speed')."""
    a = game.split()
    if not a:
        return "", ""
    val = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None  # noqa: E731
    where = MAPS.get(val("--map") or "naval", val("--map") or "")
    parts = []
    sizes = [int(n) for n in (val("--team-sizes") or "").split(",") if n.isdigit()]
    if sizes:
        w = [WORDS[n] if n < len(WORDS) else str(n) for n in sizes]
        parts.append("%s tanks against %s" % (w[0], " and ".join(w[1:]) if len(w) > 1 else "no one"))
    speed = val("--speed")
    if speed and speed.rstrip("x") not in ("1", "1.0"):
        parts.append({"2": "at double speed", "4": "at four times speed"}.get(speed.rstrip("x"), "at %sx" % speed))
    return where, ", ".join(parts)


# ---- fetch ------------------------------------------------------------------------------------

def ssh_for(host):
    # bosporus.lan is known to ssh as bosporus (its key was taken under that name).
    return SSH_OPTS + ["-o", "HostKeyAlias=" + host.split(".")[0]]


def fetch(host="bosporus.lan", stamp=None):
    o = ssh_for(host)
    # The recorder keeps its logs in copal's lab (~/copal-lab) or in legacy-debug-utils (~/legacy-debug-utils).
    r = subprocess.run(["ssh"] + o + [host, "ls -t legacy-debug-utils/logs/vramcap-%s.mkv copal-lab/logs/vramcap-%s.mkv 2>/dev/null | head -1"
                                      % ((stamp or "*"), (stamp or "*"))], capture_output=True, text=True)
    mkv = r.stdout.strip()
    if not mkv:
        sys.exit("fetch: no recording%s in %s:legacy-debug-utils/logs/ or copal-lab/logs/" % (" " + stamp if stamp else "", host))
    stamp = stamp or os.path.basename(mkv)[len("vramcap-"):-len(".mkv")]
    os.makedirs(SCREEN, exist_ok=True)
    base = os.path.join(SCREEN, "vramcap-" + stamp)
    # .times and .info beside the .mkv (from 5 December 18:30), or in /tmp (before).
    for src in (mkv, mkv[:-4] + ".times", mkv[:-4] + ".info"):
        r = subprocess.run(["scp", "-q"] + o + ["%s:%s" % (host, src), SCREEN + "/"], stderr=subprocess.DEVNULL)
        if r.returncode != 0 and not src.endswith(".mkv"):
            src = "/tmp/" + os.path.basename(src)
            r = subprocess.run(["scp", "-q"] + o + ["%s:%s" % (host, src), SCREEN + "/"])
        if r.returncode != 0:
            sys.exit("fetch: could not copy %s:%s" % (host, src))
    print("fetched %s.{mkv,times,info} (%.1f MB)" % (base, os.path.getsize(base + ".mkv") / 1e6))
    return base


# ---- the recording ----------------------------------------------------------------------------

def info_of(base):
    d = {}
    if os.path.exists(base + ".info"):
        for line in open(base + ".info"):
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                d[k] = v.strip('"')
    return d


class Recording:
    """The frames (a memory map of the decoded video, every row restored) and the instant each appeared."""

    def __init__(self, base, work):
        self.base, self.info = base, info_of(base)
        video = base + ".mkv" if os.path.exists(base + ".mkv") else base + ".mp4"
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", video], capture_output=True, text=True, check=True)
        self.w, self.rows = (int(v) for v in p.stdout.strip().split(",")[:2])
        self.step = int(self.info.get("step", 1))
        raw = os.path.join(work, "frames.rgb")
        subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-y", raw], check=True)
        n = os.path.getsize(raw) // (self.w * self.rows * 3)
        self.frames = np.memmap(raw, dtype=np.uint8, mode="r", shape=(n, self.rows, self.w, 3))
        # The exact clock when there is one for every frame: the end of each read, when the picture existed.
        times = []
        if os.path.exists(base + ".times"):
            times = [float(line.split()[1]) / 1000 for line in open(base + ".times") if line.strip()]
        if len(times) == n:
            self.t, self.clock = np.array(times), "vramcap's own"
        else:
            p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "frame=pts_time",
                                "-of", "csv=p=0", video], capture_output=True, text=True, check=True)
            self.t = np.array([float(v.strip(",")) for v in p.stdout.split()])[:n]
            self.clock = "the video's"
        self.t = self.t - self.t[0]
        self.n, self.length = n, float(self.t[-1]) + (float(self.t[-1] - self.t[-2]) if n > 1 else 0.1)
        self.h = self.rows * self.step
        # Several windows tiled (08-vramcap.sh team): each one's place, and its battlefield's.
        self.cells, self.region = [], None
        if "grid" in self.info and ("gridcols" in self.info or "cols" in self.info):
            # The grid is in Hyprland's logical pixels; the screen's are those times its scale (0.5:
            # pixel halving, the windows' own panels drawn at half size as well).
            sc = float(self.info.get("scale", 1) or 1)
            gx, gy, cw, ch = (int(round(float(v) * sc)) for v in self.info["grid"].split())
            pl, pr, pt, pb = (int(round(v * sc)) for v in (PANEL_L, PANEL_R, PANEL_T, PANEL_B))
            ox, oy = int(self.info.get("x", 0)), int(self.info.get("y", 0))
            cols, n = int(self.info.get("gridcols", self.info.get("cols"))), int(self.info.get("screens", 0))
            self.region = np.zeros((self.rows, self.w), bool)
            for k in range(n):
                x0, y0 = gx - ox + (k % cols) * cw, gy - oy + (k // cols) * ch
                clip = lambda r: (max(0, r[0]), max(0, r[1]), min(self.w, r[2]), min(self.h, r[3]))  # noqa: E731
                rect = clip((x0, y0, x0 + cw, y0 + ch))
                field = clip((x0 + pl, y0 + pt, x0 + cw - pr, y0 + ch - pb))
                self.cells.append({"rect": rect, "map": field})
                self.region[field[1] // self.step:field[3] // self.step, field[0]:field[2]] = True

    def at(self, t):
        """The index of the frame on the glass at t: the latest one read by then."""
        return max(0, int(np.searchsorted(self.t, t, side="right")) - 1)

    def image(self, i):
        f = np.asarray(self.frames[i])
        if self.step > 1:
            f = np.repeat(f, self.step, axis=0)
        return Image.fromarray(f)


# ---- the moments ------------------------------------------------------------------------------

def fire_mask(f):
    """treadcore's warm colours, red to amber: flashes, sparks, hits, a longshot's line and cross, a foe's
    arc. Not sand (its blue is over 0.6 of its red), not the pale yellows (green over 0.88 of red)."""
    r, g, b = (f[..., k].astype(np.int16) for k in range(3))
    return (r >= 160) & (b * 100 <= r * 60) & (g * 100 <= r * 88)


def fire(rec):
    if rec.region is not None:
        raw = np.array([(fire_mask(rec.frames[i]) & rec.region).sum() for i in range(rec.n)], dtype=float)
    else:
        raw = np.array([fire_mask(rec.frames[i]).sum() for i in range(rec.n)], dtype=float)
    base = np.empty_like(raw)
    for i, t in enumerate(rec.t):
        a, b = np.searchsorted(rec.t, [t - SETTLE / 2, t + SETTLE / 2])
        base[i] = np.median(raw[a:max(b, a + 1)])
    return raw, np.clip(raw - base, 0, None)


def moments(rec, score, most, before, after):
    """The peaks of fire, highest first, no two clips overlapping or closer than GAP; in time order."""
    order = np.argsort(-score)
    chosen = []
    for i in order:
        if score[i] <= 0 or score[i] < FLOOR * score[order[0]] or len(chosen) >= most:
            break
        t = float(rec.t[i])
        if any(abs(t - c) < before + after + GAP for c in chosen):
            continue
        chosen.append(t)
    out = []
    for t in sorted(chosen):
        i = rec.at(t)
        a, b = max(0.0, t - before), min(rec.length, t + after)
        # Where the fire was: the centre of the orange in the peak frame, for the closer replay.
        m = fire_mask(np.asarray(rec.frames[i]))
        if rec.region is not None:
            m &= rec.region
        ys, xs = np.nonzero(m)
        cx, cy = (float(xs.mean()), float(ys.mean() * rec.step)) if len(xs) else (rec.w / 2, rec.h / 2)
        # Of several windows, the one with the most fire: outlined in the clip, and the replay's.
        cell = None
        if rec.cells:
            cell = int(np.argmax([m[f[1] // rec.step:f[3] // rec.step, f[0]:f[2]].sum() for f in (c["map"] for c in rec.cells)]))
        out.append({"at": round(t, 3), "from": round(a, 3), "to": round(b, 3), "fire": int(score[i]), "frame": i,
                    "centre": [round(cx), round(cy)], "cell": cell})
    return out


# ---- the drawing ------------------------------------------------------------------------------

class Stage:
    def __init__(self, rec, raw, score, ms, title, sub):
        self.rec, self.score, self.ms, self.title, self.sub = rec, score, ms, title, sub
        # The picture fits above the strip, its aspect kept.
        room_w, room_h = W - 2 * 40, H - STRIP_H - 3 * 8
        k = min(room_w / rec.w, room_h / rec.h)
        self.vw, self.vh = int(rec.w * k) // 2 * 2, int(rec.h * k) // 2 * 2
        self.vx, self.vy = (W - self.vw) // 2, 8
        self.sx, self.sy, self.sw = self.vx, self.vy + self.vh + 8, self.vw
        self.f_t1, self.f_t2 = font("mono_b", 30), font("mono", 16)
        self.f_c = font("mono", 14)
        self.strip = self.strip_image()

    def strip_image(self):
        """The whole recording's fire, a column a pixel, the moments' spans in amber under it."""
        im = Image.new("RGB", (self.sw, STRIP_H), mt.SCR)
        d = ImageDraw.Draw(im)
        top = max(1.0, float(self.score.max()))
        for m in self.ms:
            x0, x1 = (int(m[k] / self.rec.length * (self.sw - 1)) for k in ("from", "to"))
            d.rectangle([x0, 0, max(x1, x0 + 1), STRIP_H - 1], fill=(60, 45, 18))
        cols = np.zeros(self.sw)
        for i, t in enumerate(self.rec.t):
            x = int(t / self.rec.length * (self.sw - 1))
            cols[x] = max(cols[x], self.score[i])
        for x, v in enumerate(cols):
            if v > 0:
                hgt = max(1, int(v / top * (STRIP_H - 4)))
                d.line([x, STRIP_H - 2, x, STRIP_H - 2 - hgt], fill=mt.AMBER if any(m["from"] <= x / (self.sw - 1) * self.rec.length <= m["to"] for m in self.ms) else mt.PHOS_DIM)
        d.rectangle([0, 0, self.sw - 1, STRIP_H - 1], outline=mt.SCR_RIM)
        return im

    def canvas(self):
        return Image.new("RGB", (W, H), BG)

    def frame(self, t, picture, title=None, corner="", box=None):
        """A frame of a clip: the picture as large as fits, its aspect kept; BOX (in the picture's pixels)
        outlined in amber; the strip and its playhead; the corner; the title."""
        cv = self.canvas()
        k = min(self.vw / picture.width, self.vh / picture.height)
        pw, ph = int(picture.width * k), int(picture.height * k)
        px, py = self.vx + (self.vw - pw) // 2, self.vy + (self.vh - ph) // 2
        cv.paste(picture.resize((pw, ph), Image.LANCZOS), (px, py))
        d = ImageDraw.Draw(cv, "RGBA")
        if box:
            d.rectangle([px + box[0] * k, py + box[1] * k, px + box[2] * k - 1, py + box[3] * k - 1], outline=mt.AMBER, width=3)
        cv.paste(self.strip, (self.sx, self.sy))
        x = self.sx + int(t / self.rec.length * (self.sw - 1))
        d.line([x, self.sy - 3, x, self.sy + STRIP_H + 2], fill=mt.PHOS, width=2)
        if corner:
            tw = d.textlength(corner, font=self.f_c)
            d.rectangle([self.vx + 8, self.vy + self.vh - 30, self.vx + 24 + tw, self.vy + self.vh - 8], fill=mt.SCR + (200,), outline=mt.SCR_RIM)
            d.text((self.vx + 16, self.vy + self.vh - 27), corner, font=self.f_c, fill=mt.PHOS)
        if title:
            a, b = title
            w = max(d.textlength(a, font=self.f_t1), d.textlength(b, font=self.f_t2)) + 32
            x0, y0 = self.vx + self.vw - 16 - w, self.vy + 16
            d.rectangle([x0, y0, x0 + w, y0 + 78], fill=mt.SCR + (225,), outline=mt.SCR_RIM)
            d.text((x0 + 16, y0 + 8), a, font=self.f_t1, fill=mt.PHOS)
            d.text((x0 + 16, y0 + 50), b, font=self.f_t2, fill=mt.AMBER)
        return cv

    def card(self, picture, title, sub, facts, pt=24):
        """A slide in montage.card's grammar: 48 point title, 32 point sub, the facts below; the battlefield
        behind a veil."""
        cv = self.canvas()
        if picture is not None:
            bg = picture.resize((W, int(picture.height * W / picture.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
            cv.paste(bg, (0, (H - bg.height) // 2))
            cv = Image.blend(cv, Image.new("RGB", (W, H), BG), 0.72)
        d = ImageDraw.Draw(cv)
        d.text((40, 40), title, font=font("sans_b", 48), fill=(255, 255, 255))
        if sub:
            d.text((40, 108), sub, font=font("sans", 32), fill=SUB)
        y = 190
        f = font("mono", pt)
        for line in facts:
            d.text((60, y), line, font=f, fill=INK)
            y += int(pt * 1.6)
        return cv


def crop_around(img, cx, cy, frac):
    w, h = int(img.width * frac), int(img.height * frac)
    x0 = min(max(0, int(cx - w / 2)), img.width - w)
    y0 = min(max(0, int(cy - h / 2)), img.height - h)
    return img.crop((x0, y0, x0 + w, y0 + h))


def chapter_of(base, work, most, before, after):
    """One recording: its frames, its fire, its moments, its stage."""
    base = base[:-4] if base.endswith((".mkv", ".mp4", ".info")) else base
    os.makedirs(work, exist_ok=True)
    rec = Recording(base, work)
    raw, score = fire(rec)
    ms = moments(rec, score, most, before, after)
    game = rec.info.get("game", "")
    where, how = describe(game)
    c = {"base": base, "stamp": os.path.basename(base).replace("vramcap-", ""), "rec": rec, "score": score, "ms": ms,
         "game": game, "where": where, "how": how, "flags": game.replace("--solo ", "").replace("--autopilot ", ""),
         "hot": max(ms, key=lambda m: m["fire"]) if ms else None}
    print("%s: %d frames over %.1f s (%.1f a second, %s clock), %dx%d; %d moments" % (
        os.path.basename(base), rec.n, rec.length, rec.n / rec.length, rec.clock, rec.w, rec.h, len(ms)))
    for k, m in enumerate(ms):
        print("  %d  %s  fire %5d  frame %d" % (k + 1, clock(m["at"]), m["fire"], m["frame"]))
    c["stage"] = Stage(rec, raw, score, ms, where, how) if ms else None
    return c


def rates(rec):
    return ("read %s times a second; the picture changed %d times" % (rec.info["read_fps"][:4], rec.n)) if "read_fps" in rec.info \
        else "%d frames, %.1f a second" % (rec.n, rec.n / rec.length)


def make(bases, most=None, before=BEFORE, after=AFTER, title=None, out=None):
    """One recording: its moments and the hottest replayed. Several: a chapter each, in the order given, each
    opening on its own card and closing on its own replay, as montage.py's chapters do; the last card is every
    chapter's moments in a column."""
    if isinstance(bases, str):
        bases = [bases]
    single = len(bases) == 1
    most = most or (8 if single else 5)
    work = tempfile.mkdtemp(prefix="screen-montage-")
    try:
        chs = [chapter_of(b, os.path.join(work, str(k)), most, before, after) for k, b in enumerate(bases)]
        chs = [c for c in chs if c["ms"]]
        if not chs:
            sys.exit("no moments: no fire above the screen's steady warmth")
        last = chs[-1]["stamp"]
        out = out or os.path.join(mt.OUTPUT, ("treadcore-screen-montage-%s.mp4" if single else "treadcore-screen-reel-%s.mp4") % last)
        hows = {c["how"] for c in chs}
        if single:
            c = chs[0]
            many = len(c["rec"].cells)
            if many and not title:
                title = "%s screens, %s: %s" % (WORDS[many].capitalize() if many < len(WORDS) else many, sides(c["game"], many)[0], c["where"] or "treadcore")
            title = title or ("treadcore on autopilot: %s" % c["where"] if c["where"] else "treadcore on autopilot" if c["game"] else "The glass, recorded")
        else:
            names = [c["where"] or c["stamp"] for c in chs]
            title = title or "treadcore on autopilot: %s" % (", ".join(names[:-1]) + " and " + names[-1])
        sub = hows.pop() if len(hows) == 1 else ""
        sub = sub or ("a recording of the glass" if single else "")
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                                "-r", str(FPS), "-i", "-"] + mt.X264 + ["-movflags", "+faststart", "-y", out],
                               stdin=subprocess.PIPE)
        frames = 0

        def put(img, seconds=None):
            nonlocal frames
            b = img.tobytes()
            for _ in range(max(1, int(round((seconds or 1 / FPS) * FPS)))):
                enc.stdin.write(b)
                frames += 1

        first = chs[0]
        stamp0 = first["stamp"]
        when = "5 December 2026" if stamp0.startswith("20261205") else stamp0[:8]
        top = max(chs, key=lambda c: c["hot"]["fire"])
        facts = ["read from the Matrox G200eW's own video memory, on bosporus", ""]
        if single:
            rec = first["rec"]
            facts[1:] = ["%s  ·  %.0f s  ·  %dx%d  ·  camera zoom %s" % (when, rec.length, rec.w, rec.h, rec.info.get("zoom", "-")),
                         rates(rec), "treadcore %s" % first["flags"] if first["flags"] else ""]
            if rec.cells:
                facts.insert(1, "%d windows on one machine, networked: a LAN lobby, a host elected, %s" % (len(rec.cells), sides(first["game"], len(rec.cells))[1]))
        else:
            facts[1:] = [when + "  ·  %d recordings, one a chapter" % len(chs)]
            for c in chs:
                facts.append("  %-14s %4.0f s  ·  changed %4d times  ·  %d moments" % ((c["where"] or c["stamp"])[:14], c["rec"].length, c["rec"].n, len(c["ms"])))
        facts += ["", "the moments: the bursts of warm colour (fire, shells, foes),",
                  "each from %.1f s before its peak to %.1f s after" % (before, after)]
        put(first["stage"].card(top["rec"].image(top["hot"]["frame"]), title, sub, facts), 3.5 if single else 4.5)
        for ci, c in enumerate(chs):
            rec, ms, st, hot = c["rec"], c["ms"], c["stage"], c["hot"]
            here = c["where"] or c["stamp"]
            if not single:
                put(st.card(rec.image(hot["frame"]), "Chapter %d: %s" % (ci + 1, here), c["how"],
                            ["%.0f s  ·  %dx%d  ·  camera zoom %s" % (rec.length, rec.w, rec.h, rec.info.get("zoom", "-")), rates(rec),
                             "treadcore %s" % c["flags"], "", "%d moments, and the hottest again" % len(ms)]), 2.5)
            for k, m in enumerate(ms):
                ticks = int(round((m["to"] - m["from"]) * FPS))
                for j in range(ticks):
                    t = m["from"] + j / FPS
                    ttl = ("MOMENT %d OF %d" % (k + 1, len(ms)), ("%s into the match" % clock(m["at"]) if single else "%s  ·  %s" % (here, clock(m["at"])))
                           + "  ·  fire %d" % m["fire"]) if j < TITLE_S * FPS else None
                    cell = m.get("cell")
                    put(st.frame(t, rec.image(rec.at(t)), ttl, "VRAM  ·  bosporus  ·  %s" % clock(t) + ("  ·  screen %d" % (cell + 1) if cell is not None else ""),
                                 rec.cells[cell]["rect"] if cell is not None else None))
            # The hottest again, at half speed and closer.
            ticks = int(round((hot["to"] - hot["from"]) * FPS * 2))
            for j in range(ticks):
                t = hot["from"] + j / FPS / 2
                if hot.get("cell") is not None:          # the busiest window, whole
                    pic = rec.image(rec.at(t)).crop(rec.cells[hot["cell"]]["rect"])
                else:
                    pic = crop_around(rec.image(rec.at(t)), hot["centre"][0], hot["centre"][1], 0.6)
                ttl = ("REPLAY  ·  HALF SPEED", "moment %d, %s, closer" % (ms.index(hot) + 1, clock(hot["at"]))) if j < TITLE_S * FPS else None
                put(st.frame(t, pic, ttl, "REPLAY  ·  1/2 SPEED  ·  %s" % clock(t)))
        foot = "fire: red-to-amber pixels above the running median of %.0f s" % SETTLE
        if single:
            ms, hot = first["ms"], first["hot"]
            put(first["stage"].card(None, "The moments", sub, ["%2d   %s   fire %5d   %s" % (k + 1, clock(m["at"]), m["fire"], "<- the replay" if m is hot else "")
                                                             for k, m in enumerate(ms)] + ["", foot], pt=22), 4.0)
        else:
            cols = [[(c["where"] or c["stamp"])] + ["%d  %s  %5d%s" % (k + 1, clock(m["at"]), m["fire"], " *" if m is c["hot"] else "")
                                                     for k, m in enumerate(c["ms"])] for c in chs]
            put(columns_card("The moments", sub, cols, foot + "  ·  * replayed"), 5.0)
        enc.stdin.close()
        enc.wait()
        with open(out[:-4] + ".json", "w") as f:
            json.dump({"chapters": [{"recording": os.path.basename(c["base"]), "frames": c["rec"].n, "seconds": round(c["rec"].length, 3),
                                     "clock": c["rec"].clock, "size": [c["rec"].w, c["rec"].h], "game": c["game"], "moments": c["ms"]} for c in chs],
                       "before": before, "after": after, "film_frames": frames}, f, indent=1)
        print("%s: %d frames, %.1f s, %.1f MB" % (out, frames, frames / FPS, os.path.getsize(out) / 1e6))
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ---- fast-forward -----------------------------------------------------------------------------

FF_SPEED = 8.0                         # between the moments, this many times real time
FF_RAMP = 1.2                          # seconds of the match over which it slows to real time, and speeds up again


def speeds(rec, ms, fast, ramp):
    """The playing speed at each instant of the match: FAST away from the moments, 1 inside one, and between the
    two a geometric ramp over RAMP seconds, so the slowing reads as a slowing, not a cut."""
    dt = 1.0 / 240
    ts = np.arange(0.0, rec.length, dt)
    d = np.full(len(ts), np.inf)
    for m in ms:
        a, b = m["from"], m["to"]
        d = np.minimum(d, np.where(ts < a, a - ts, np.where(ts > b, ts - b, 0.0)))
    v = np.where(d >= ramp, fast, fast ** np.clip(d / ramp, 0, 1))
    u = np.concatenate([[0.0], np.cumsum(dt / v)[:-1]])   # the film's clock at each instant of the match
    return ts, v, u


def badge(cv, speed, x, y):
    """The deck's speed in the upper left: two amber arrows and the factor fast-forward, one phosphor arrow at
    real time."""
    d = ImageDraw.Draw(cv, "RGBA")
    ff = speed > 1.05
    col = mt.AMBER if ff else mt.PHOS
    label = ("%.0f×" % speed if speed >= 1.95 else "%.1f×" % speed) if ff else "1×  REAL TIME"
    f = font("mono_b", 24)
    w = 56 + d.textlength(label, font=f)
    d.rectangle([x, y, x + w, y + 40], fill=mt.SCR + (225,), outline=mt.SCR_RIM)
    for k in range(2 if ff else 1):
        ax = x + 12 + k * 16
        d.polygon([(ax, y + 10), (ax, y + 30), (ax + 15, y + 20)], fill=col)
    d.text((x + (46 if ff else 32), y + 7), label, font=f, fill=col)


def fast_forward(base, fast=FF_SPEED, most=8, title=None, out=None, ramp=FF_RAMP):
    """The whole recording, start to end, watched at FAST times real time, slowing to real time over each moment
    (as make finds them, a little wider) and speeding up after it. The speed and the match clock always on screen;
    in a recording of several windows, the busiest window outlined while a moment plays."""
    work = tempfile.mkdtemp(prefix="screen-ff-")
    try:
        c = chapter_of(base, work, most, 1.5, 1.0)
        rec, ms, score = c["rec"], c["ms"], c["score"]
        st = c["stage"] or Stage(rec, None, score, ms, c["where"], c["how"])
        ts, v, u = speeds(rec, ms, fast, ramp)
        total = float(u[-1] + (ts[1] - ts[0]) / v[-1])
        many = len(rec.cells)
        title = title or ("%s screens, %s: %s" % (WORDS[many].capitalize() if many < len(WORDS) else many, sides(c["game"], many)[0], c["where"] or "treadcore")
                          if many else "treadcore on autopilot: %s" % c["where"] if c["where"] else "The glass, recorded")
        out = out or os.path.join(mt.OUTPUT, "treadcore-screen-ff-%s.mp4" % c["stamp"])
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                                "-r", str(FPS), "-i", "-"] + mt.X264 + ["-movflags", "+faststart", "-y", out], stdin=subprocess.PIPE)
        frames = 0

        def put(img, seconds=None):
            nonlocal frames
            b = img.tobytes()
            for _ in range(max(1, int(round((seconds or 1 / FPS) * FPS)))):
                enc.stdin.write(b)
                frames += 1

        hot = c["hot"]
        pic = rec.image(hot["frame"] if hot else rec.n - 1)
        facts = ["read from the Matrox G200eW's own video memory, on bosporus",
                 "%.0f s of the match in %.0f s: %g× between the moments, real time at them" % (rec.length, total, fast),
                 rates(rec)]
        if many:
            facts.insert(1, "%d windows on one machine, networked: a LAN lobby, a host elected, %s" % (many, sides(c["game"], many)[1]))
        if c["flags"]:
            facts.append("treadcore %s" % c["flags"])
        put(st.card(pic, title, "fast-forward" + ("  ·  " + c["how"] if c["how"] else ""), facts), 3.5)
        n = int(total * FPS)
        entered = {}
        for k in range(n):
            t = float(np.interp(k / FPS, u, ts))
            sp = float(np.interp(t, ts, v))
            inside = [j for j, m in enumerate(ms) if m["from"] <= t <= m["to"]]
            ttl, box, label = None, None, ""
            if inside:
                j = inside[0]
                m = ms[j]
                first = entered.setdefault(j, k)
                if k - first < max(TITLE_S, 0.6) * FPS:
                    ttl = ("MOMENT %d OF %d" % (j + 1, len(ms)), "%s into the match  ·  fire %d" % (clock(m["at"]), m["fire"]))
                if m.get("cell") is not None:
                    box = rec.cells[m["cell"]]["rect"]
                    label = "  ·  screen %d" % (m["cell"] + 1)
            img = st.frame(t, rec.image(rec.at(t)), ttl, "VRAM  ·  bosporus  ·  %s" % clock(t) + label, box)
            badge(img, sp, st.vx + 12, st.vy + 12)
            put(img)
        put(st.card(None, "The moments", "where it slowed to real time",
                    ["%2d   %s   fire %5d%s" % (j + 1, clock(m["at"]), m["fire"], "   screen %d" % (m["cell"] + 1) if m.get("cell") is not None else "")
                     for j, m in enumerate(ms)] + ["", "%g× elsewhere; the speed eases over %.1f s of the match either side" % (fast, ramp)], pt=22), 4.0)
        enc.stdin.close()
        enc.wait()
        with open(out[:-4] + ".json", "w") as f:
            json.dump({"recording": os.path.basename(c["base"]), "seconds": round(rec.length, 3), "speed": fast, "ramp": ramp,
                       "film_seconds": round(frames / FPS, 2), "moments": ms}, f, indent=1)
        print("%s: %d frames, %.1f s, %.1f MB" % (out, frames, frames / FPS, os.path.getsize(out) / 1e6))
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)


def columns_card(title, sub, cols, foot):
    """The last card of a reel: a column a chapter, its name in sky blue, its moments in mono."""
    cv = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(cv)
    d.text((40, 40), title, font=font("sans_b", 48), fill=(255, 255, 255))
    if sub:
        d.text((40, 108), sub, font=font("sans", 32), fill=SUB)
    cw = (W - 80) // max(1, len(cols))
    fh, fm = font("sans_b", 26), font("mono", 20)
    for k, col in enumerate(cols):
        x, y = 40 + k * cw, 180
        d.text((x, y), col[0], font=fh, fill=SUB)
        y += 50
        for line in col[1:]:
            d.text((x, y), line, font=fm, fill=INK)
            y += 32
    d.text((40, H - 60), foot, font=font("mono", 18), fill=(150, 150, 150))
    return cv


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("fetch", "make", "ff"):
        print(__doc__)
        sys.exit(2)
    if a[0] == "fetch":
        fetch(*(a[1:3]))
        return
    if len(a) < 2:
        sys.exit("%s wants BASE: output/screen/vramcap-STAMP" % a[0])
    if a[0] == "ff":
        kw, rest = {}, a[2:]
        while rest:
            k = rest.pop(0)
            if k == "--speed":
                kw["fast"] = float(rest.pop(0).rstrip("x"))
            elif k == "--moments":
                kw["most"] = int(rest.pop(0))
            elif k == "--title":
                kw["title"] = rest.pop(0)
            elif k == "--out":
                kw["out"] = rest.pop(0)
            else:
                sys.exit("ff: what is %s?" % k)
        b = a[1][:-4] if a[1].endswith((".mkv", ".mp4", ".info")) else a[1]
        fast_forward(b, **kw)
        return
    bases, kw, rest = [], {}, a[1:]
    while rest:
        k = rest.pop(0)
        if not k.startswith("--"):
            bases.append(k)
        elif k == "--moments":
            kw["most"] = int(rest.pop(0))
        elif k == "--before":
            kw["before"] = float(rest.pop(0))
        elif k == "--after":
            kw["after"] = float(rest.pop(0))
        elif k == "--title":
            kw["title"] = rest.pop(0)
        elif k == "--out":
            kw["out"] = rest.pop(0)
        else:
            sys.exit("make: what is %s?" % k)
    make(bases, **kw)


if __name__ == "__main__":
    main()
