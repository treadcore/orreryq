#!/usr/bin/env python3
"""gen_trial.py -- the generations side by side: one timed trial a map, and head to head against the yardstick.

    python3 tools/report/gen_trial.py QUEUE trace [--old N] [--new N] [--maps a,b] [--runs R] [--duels D] [--secs S]
    python3 tools/report/gen_trial.py QUEUE film [WORK] [--speed X] [--title T]

    trace also takes --no-yardstick, --crucible DIR (a worktree's crucible/, for a feature not yet on main; since
    crucible-pac was merged on 3 December P2 and P3 need none) and
    --flags "R_CLEARANCE=0 R_NEAR=1" (make variables added to the build) and --host NAME (that island only) and
    --home NAME (that home's generations and build, not the planner's home of the day: after a version change the
    new home has none of its own yet; e.g. crucible-world-hybrid-forest-nav).

Paul, 3 December: "create a video sequence. of the different generations going through the gauntlets. Keeps the
decision matrix net showing. But do the overlay where old generations are blue, and new generations are red. And
good new generations are Green. We want to show a 30 second timed trial of these maps. More like a Player Vs
Environment, as well as head to head, but we need something more consistent to compare against, a big reason we
had the yardstick."

WHY A TIMED TRIAL. Since M0024 nearly every generation of the maze home passes every footage test 8 runs in 8:
pass or fail no longer tells one generation from the next. A trial of SECS seconds (30) on the same map, from
the same start, for every generation at once, does: how far each got (the camp's stages, its pay) and how fast.

TRACE. The home's generations (the planner's ladder, its own milestones): OLD spread evenly over the older ones,
NEW the newest. On a GPU island, as footage.py does, crucible is built with the home's flags and plays:
  * each map (`--trace-scen`, crucible's gauntlet files and orrery's own tools/report/trial/*.toml, among them
    P1 the pac-maze) for every generation, RUNS runs, the same seed, so run k is the same start for all;
  * head to head, DUELS duels against the yardstick for every generation, the same seed and spread, so duel k
    is the same start and the same opponent for all. The yardstick is crucible's fixed scripted tank (Skill
    0.12, 8 under WORLD), the opponent the elections already read every champion against.
crucible's own --trace draws each duel's opponent at random; the yardstick for every duel takes a flag crucible
does not have, so the trace is built from a COPY of crucible.cu with `--trace-yardstick` added (yard_patch).
treadcore's checkout, which the planner ships to the islands for training, is never written.

Everything goes to QUEUE/archive/trials/NNNN/: the traces, trial.json (who, what, the numbers).
"""
import importlib.util
import json
import math
import os
import shlex
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TRIAL_MAPS = os.path.join(HERE, "trial")
MAPS = ["p1-the-pac-maze", "m3-the-at-maze", "b1-breach-the-walled-base", "k3-the-unravelling"]
SECS, RUNS, DUELS, OLD, NEW = 30, 8, 16, 6, 6
SEED = 20261203


def load_mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def mods():
    mt = load_mod("montage", os.path.join(os.path.dirname(HERE), "montage.py"))
    ft = load_mod("footage", os.path.join(HERE, "footage.py"))
    return mt, ft


# ---- the yardstick for every duel: a patch to a copy of crucible.cu ----------------------------------------
# Four places, each found by its exact text; a crucible that already has the flag is left as it is, and one
# whose text has moved stops the trace with the place that did not match.
YARD = [
    ("    float trace_spread = 0.0f;\n",
     "    float trace_spread = 0.0f;\n    bool trace_yard = false;          // gen_trial.py: every trace duel against the yardstick\n"),
    ('        else if (a == "--trace-spread") o.trace_spread = (float)atof(val());\n',
     '        else if (a == "--trace-yardstick") o.trace_yard = true;\n'
     '        else if (a == "--trace-spread") o.trace_spread = (float)atof(val());\n'),
    ("trace_play<<<1, nd>>>(d_ch + c * NW, d_op, (int)os.size(),",
     "trace_play<<<1, nd>>>(d_ch + c * NW, d_op, o.trace_yard ? -1 : (int)os.size(),"),
    ("    if (dice.u() >= 0.5f && n_opps > 0) { oi = min((int)(dice.u() * n_opps), n_opps - 1); opp = opps + (size_t)oi * NW; }\n    else {",
     "    if (n_opps < 0) { oi = -1; }     // gen_trial.py: the yardstick (skill as set above, style 0, the script)\n"
     "    else if (dice.u() >= 0.5f && n_opps > 0) { oi = min((int)(dice.u() * n_opps), n_opps - 1); opp = opps + (size_t)oi * NW; }\n    else {"),
]


# And the camp's progress in each step of a map's trace: the stage reached and the pay so far, in the one float a
# step that crucible leaves zero (o[21]): stage + pay / 1000. The film's scoreboard reads it.
STAGE = [
    ("o[20] = (float)((code >> 4) & 3); o[21] = 0.0f;",
     "o[20] = (float)((code >> 4) & 3); o[21] = (float)run.stage + 0.001f * fminf(run.camp, 999.0f);   // gen_trial.py"),
]


def yard_patch(src):
    """crucible.cu with the trial's two patches; each skipped where crucible already has it (both are on treadcore's
    main since crucible-pac was merged, 3 December: the patch is kept for an older crucible, as a trial of an old
    commit would build)."""
    have_yard = '"--trace-yardstick"' in src
    have_stage = "o[21] = (float)run.stage" in src
    for old, new in YARD + STAGE:
        if new in src or (have_yard and (old, new) in YARD) or (have_stage and (old, new) in STAGE):
            continue
        if src.count(old) != 1:
            raise SystemExit("gen_trial: crucible.cu has moved; the trial's patch did not find: %r" % old[:80])
        src = src.replace(old, new)
    return src


def map_path(mt, name, cdir=None):
    for d in (TRIAL_MAPS, os.path.join(cdir or mt.CRUCIBLE, "gauntlet")):
        p = os.path.join(d, name + ".toml")
        if os.path.exists(p):
            return p
    raise SystemExit("gen_trial: no map %s in %s or crucible's gauntlet" % (name, TRIAL_MAPS))


def choose(gens, old, new):
    """(old, new): the newest NEW, and OLD spread evenly over the ones before them, oldest first."""
    newest = gens[-new:] if new else []
    rest = gens[:len(gens) - len(newest)]
    if old >= len(rest):
        return rest, newest
    step = (len(rest) - 1) / float(max(1, old - 1))
    return [rest[int(round(i * step))] for i in range(old)], newest


def next_dir(q):
    base = os.path.join(q, "archive", "trials")
    os.makedirs(base, exist_ok=True)
    n = 1 + max([int(x) for x in os.listdir(base) if x.isdigit()] or [0])
    d = os.path.join(base, "%04d" % n)
    os.makedirs(d)
    return d


def trace(q, old=OLD, new=NEW, maps=None, runs=RUNS, duels=DUELS, secs=SECS, yard=True, src_dir=None, extra="", host_only=None, home_as=None):
    mt, ft = mods()
    maps = maps or MAPS
    home, c = ft.gpu_home(q)
    if home_as:
        # Another home's: its name says its build (the planner's flags of the day otherwise).
        home, c = home_as, dict(c, near=home_as.endswith("-near"), nav="-nav" in home_as)
    gens = ft.new_generations(q, home)
    o_gens, n_gens = choose(gens, old, new)
    who = [(g, "old") for g in o_gens] + [(g, "new") for g in n_gens]
    work = next_dir(q)
    # The crucible to build: treadcore's own, or a worktree's (--crucible DIR, its crucible/ folder) for a feature
    # not yet on main; the trial's patches go on a copy either way.
    cdir = src_dir or mt.CRUCIBLE
    src = yard_patch(open(os.path.join(cdir, "src", "crucible.cu")).read())
    os.makedirs(os.path.join(work, "src"), exist_ok=True)
    open(os.path.join(work, "src", "crucible.cu"), "w").write(src)
    # The home's own build, as footage.py makes it, and the planner's rules of the day.
    flags = ("HYBRID=1 " if c.get("hybrid") else "") + ("WORLD=1 " if c.get("world") else "")
    flags += ("FOREST=1 " if c.get("forest") else "") + ("NAV=1 " if c.get("nav") else "") + ("R_NEAR=1 " if c.get("nav") and c.get("near") else "") + "H=%d" % int(c.get("h") or 48)
    rules = ((mt.load(os.path.join(q, "plan", "state.json"), {}) or {}).get("crucible_rules") or {}).get("flags") or ""
    flags = (flags.strip() + " " + rules + " " + (extra or "")).strip()
    steps = int(round(secs / 0.1))
    rdir = "fleet/q-%s/trial" % os.path.basename(q.rstrip("/"))
    names = ["g%02d.bin" % i for i in range(len(who))]
    champs = ",".join(names)
    loop = ["./crucible --trace t-%s.bin --trace-scen maps/%s.toml --champions %s --trace-duels %d --steps %d --trace-seed %d | grep '^# trace'"
            % (m, m, champs, runs, steps, SEED) for m in maps]
    if yard:
        loop.append("./crucible --trace t-yardstick.bin --champions %s --trace-duels %d --steps %d --trace-seed %d --trace-spread 3 --trace-yardstick | grep '^# trace'"
                    % (champs, duels, steps, SEED))
    cmd = ("set -e; cd ~/%(d)s; F='%(f)s'; S=$(cksum src/crucible.cu | cut -d' ' -f1); "
           "[ \"$(cat .flags 2>/dev/null)\" = \"$F $S\" ] || { rm -f crucible; echo \"$F $S\" > .flags; }; "
           "make -s %(f)s NVCC=${NVCC:-/usr/local/cuda/bin/nvcc} >/dev/null 2>&1 || make %(f)s NVCC=${NVCC:-/usr/local/cuda/bin/nvcc}; %(l)s") % {
        "d": rdir, "f": flags, "l": "; ".join(loop)}
    said, host = None, None
    for name, target in mt.gpu_hosts(q):
        if host_only and name != host_only:
            continue
        ssh = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", target]
        if mt.run(ssh + ["mkdir -p ~/%s/src ~/%s/maps && rm -f ~/%s/t-*.bin ~/%s/g*.bin" % (rdir, rdir, rdir, rdir)], 60).returncode != 0:
            continue
        scp = ["scp", "-q", "-o", "BatchMode=yes"]
        ok = mt.run(scp + [os.path.join(work, "src", "crucible.cu"), "%s:%s/src/" % (target, rdir)], 300).returncode == 0
        ok = ok and mt.run(scp + [os.path.join(cdir, "Makefile"), "%s:%s/" % (target, rdir)], 300).returncode == 0
        ok = ok and mt.run(scp + [map_path(mt, m) for m in maps] + ["%s:%s/maps/" % (target, rdir)], 300).returncode == 0
        for (g, _), nm in zip(who, names):
            ok = ok and mt.run(scp + [g[1], "%s:%s/%s" % (target, rdir, nm)], 300).returncode == 0
        if not ok:
            continue
        t0 = time.time()
        r = mt.run(ssh + ["sh -c %s" % shlex.quote(cmd)], 3600)
        if r.returncode != 0:
            print("gen_trial: the trace on %s failed: %s" % (name, (r.stderr or r.stdout).strip()[-400:]))
            continue
        said, host = r.stdout, name
        for m in maps + (["yardstick"] if yard else []):
            if mt.run(scp + ["%s:%s/t-%s.bin" % (target, rdir, m), os.path.join(work, "t-%s.bin" % m)], 900).returncode != 0:
                raise SystemExit("gen_trial: could not fetch t-%s.bin from %s" % (m, name))
        mt.run(ssh + ["rm -f ~/%s/t-*.bin ~/%s/g*.bin" % (rdir, rdir)], 60)
        print("gen_trial: traced on %s in %.0f s" % (name, time.time() - t0))
        break
    if host is None:
        raise SystemExit("gen_trial: no GPU island could trace the trial")
    info = {"made": time.strftime("%Y-%m-%dT%H:%M:%S"), "home": home, "host": host, "flags": flags, "secs": secs, "steps": steps,
            "yardstick": yard, "crucible": cdir,
            "runs": runs, "duels": duels, "seed": SEED, "maps": maps,
            "gens": [{"id": g[0], "made": g[2], "age": age, "bin": g[1]} for g, age in who],
            "said": [l for l in (said or "").splitlines() if l.startswith("# trace")]}
    json.dump(info, open(os.path.join(work, "trial.json"), "w"), indent=1)
    print("gen_trial: %s" % work)
    return work


# ---- the film ------------------------------------------------------------------------------------------------
# One segment a map and one head to head, each SECS seconds of the game at its own speed, then a card of the
# numbers. On the right the whole arena, still; down the left the followed generation's net (montage.py's three
# panels: what it senses, the layers between, its decisions as a spectrogram), and a board of every generation:
# its colour, the camp's stages as it reaches them (or the pass, on a map with none), and the time it finished.
#
# THE COLOURS (Paul: "old generations are blue, and new generations are red. And good new generations are
# Green"): OLD blue; NEW red; a new generation GREEN on a map where its mean over the runs beat every old
# generation's. The colour is the map's: a generation can be green on one and red on the next. Every
# generation's foe -- the castle in the house, the yardstick -- is sand, so no foe reads as a generation.
FPS_IN = 15
OLD_C, NEW_C, GOOD_C, FOE_C = (70, 130, 235), (226, 66, 56), (56, 200, 92), (206, 176, 112)
S_PX = 9.0                       # pixels a tile: the 64-tile arena is 576 pixels
ARENA_AT = (680, 112)            # its top-left corner on the frame
BOARD = (262, 112, 402, 0)       # the generations' board (its height from their number)
ROW = 18                         # a generation's row on the board
KEY_AT = (690, 30)               # the colours' key, in the strip over the arena
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg", "-": "g", " ": ""}


def seg7(cv, x, y, h, text, col):
    """Digits as a clock's segments, h pixels tall: the frame's only moving numbers (this ffmpeg has no drawtext)."""
    w, th = int(h * 0.55), max(2, h // 9)
    for ch in text:
        if ch == ".":
            cv.rect(x, y + h - th, th, th, col)
            x += th * 3
            continue
        on = SEG.get(ch, "")
        half = h // 2
        boxes = {"a": (x, y, w, th), "g": (x, y + half - th // 2, w, th), "d": (x, y + h - th, w, th),
                 "f": (x, y, th, half), "b": (x + w - th, y, th, half), "e": (x, y + half, th, h - half), "c": (x + w - th, y + half, th, h - half)}
        for s_ in on:
            cv.rect(*boxes[s_], col)
        x += w + th * 2
    return x


def camp_stages(path):
    """A map's [[stage]]s in order: ("reach", (x, y) from the centre, within) or ("take"|"destroy", pillbox)."""
    out, cur = [], None
    for line in open(path):
        s = line.split("#")[0].strip()
        if s.startswith("[["):
            cur = {} if s == "[[stage]]" else None
            if cur is not None:
                out.append(cur)
            continue
        if cur is not None and "=" in s:
            k, v = (x.strip() for x in s.split("=", 1))
            cur[k] = v.strip('"')
    st = []
    for c in out:
        if c.get("goal") == "reach":
            off = [float(v) for v in c.get("offset", "[0, 0]").strip("[]").split(",")]
            st.append(("reach", (32.0 + off[0], 32.0 + off[1]), float(c.get("within", 2))))
        elif c.get("goal") in ("deliver", "arm"):
            st.append((c["goal"], float(c.get("ore", c.get("shells", 1))), 0.0))
        else:
            st.append((c.get("goal"), int(c.get("pillbox", 0)), 0.0))
    return st


def econ(path):
    """A map's economy, as crucible-pac reads it: depots [(x, y, owner)], deposits [(x, y, stock)], pellets [(x, y)]
    (a row expanded as crucible expands it)."""
    blocks, cur = [], None
    for line in open(path):
        s_ = line.split("#")[0].strip()
        if s_.startswith("[["):
            cur = {"kind": s_.strip("[]")}
            blocks.append(cur)
        elif cur is not None and "=" in s_:
            k, v = (x.strip() for x in s_.split("=", 1))
            cur[k] = v.strip('"')
    pair = lambda v: [float(x) for x in v.strip("[]").split(",")]
    dep, ore, pel, ammo = [], [], [], []
    for b in blocks:
        off = pair(b.get("offset", "[0, 0]"))
        if b["kind"] == "depot":
            dep.append((32.0 + off[0], 32.0 + off[1], int(b.get("owner", 0))))
        elif b["kind"] == "ore":
            ore.append((32.0 + off[0], 32.0 + off[1], float(b.get("stock", 24))))
        elif b["kind"] == "ammo":
            ammo.append((32.0 + off[0], 32.0 + off[1], float(b.get("shells", 6))))
        elif b["kind"] == "pellet":
            pel.append((32.0 + off[0], 32.0 + off[1]))
        elif b["kind"] == "pellets":
            a, z, every = pair(b["from"]), pair(b["to"]), float(b.get("every", 3))
            ln = math.hypot(z[0] - a[0], z[1] - a[1])
            n = int(ln / every + 0.5) + 1 if every > 0.1 else 1
            for k in range(n):
                f = k / float(n - 1) if n > 1 else 0.0
                pel.append((32.0 + a[0] + f * (z[0] - a[0]), 32.0 + a[1] + f * (z[1] - a[1])))
    return {"depots": dep, "ores": ore, "pellets": pel[:32], "ammo": ammo[:8]}


def scores(tr):
    """Each generation's runs: mean fitness, passes, the finish step of each pass, the stage each run ended on."""
    out = []
    for c in range(tr.nc):
        ch = tr.champs[c]
        fits = list(ch["fit"])
        stage = [int(tr.at(c, d, ch["lasted"][d] - 1)[21]) for d in range(tr.nd)]
        out.append({"mean": sum(fits) / len(fits), "fits": fits, "passed": sum(1 for v in ch["outcome"] if v == 1),
                    "finish": [ch["lasted"][d] if ch["outcome"][d] == 1 else None for d in range(tr.nd)], "stage": stage})
    return out


def walls_of(tr):
    """Each generation's seconds a run pressed on a wall (within 1.15 tiles of one, under 1 tile a second) and
    its mean speed while turning past the driver's brake angle: how a hull meets the maze's corners."""
    def wall_d(x, y):
        best = min(x, y, 64.0 - x, 64.0 - y)
        for (x0, y0, x1, y1) in tr.walls:
            cx, cy = min(max(x, x0), x1), min(max(y, y0), y1)
            best = min(best, math.hypot(x - cx, y - cy))
        return best
    out = []
    for c in range(tr.nc):
        stuck, tsp = 0, []
        for d in range(tr.nd):
            for t in range(1, tr.champs[c]["lasted"][d]):
                a, b = tr.at(c, d, t - 1), tr.at(c, d, t)
                if b[3] <= 0:
                    continue
                v = math.hypot(b[0] - a[0], b[1] - a[1]) / tr.dt
                if wall_d(b[0], b[1]) < 1.15 and v < 1.0:
                    stuck += 1
                m = tr.mind(c, d, t)
                if m is not None and abs(m[1][0]) > 0.19:
                    tsp.append(v)
        out.append({"stuck_s": stuck * tr.dt / tr.nd, "turn_v": sum(tsp) / len(tsp) if tsp else 0.0})
    return out


def colours(ages, sc):
    """Each generation's colour on this map: old blue, new red, new and better than every old one green."""
    best_old = max([s["mean"] for s, a in zip(sc, ages) if a == "old"] or [-1e9])
    return [OLD_C if a == "old" else GOOD_C if s["mean"] > best_old else NEW_C for s, a in zip(sc, ages)]


def pick_run(tr):
    """The run to show: the one where the generations' fitness differs most (the race with a story)."""
    def spread(d):
        v = [tr.champs[c]["fit"][d] for c in range(tr.nc)]
        m = sum(v) / len(v)
        return sum((x - m) ** 2 for x in v)
    return max(range(tr.nd), key=lambda d: (spread(d), -d))


def make_film_class(mt):
    class TrialFilm(mt.Film):
        """montage.py's Film with the crowd and the lavender ghosts replaced by the generations in colour."""

        def setup(self, cols, stages, board, eco=None):
            self.cols, self.stages, self.board = cols, stages, board
            self.eco = eco or {"depots": [], "ores": [], "pellets": [], "ammo": []}
            self.eco.setdefault("ammo", [])
            # The step each generation ate each pellet (as crucible-pac does: alive, within a tile), or never.
            self.ate = []
            for c in range(self.tr.nc):
                when = [None] * len(self.eco["pellets"])
                for t in range(self.tr.champs[c]["lasted"][self.d]):
                    r_ = self.tr.at(c, self.d, t)
                    if r_[3] <= 0:
                        continue
                    for k, (px, py) in enumerate(self.eco["pellets"]):
                        if when[k] is None and (r_[0] - px) ** 2 + (r_[1] - py) ** 2 <= 1.0:
                            when[k] = t
                self.ate.append(when)
            # Where each generation began each stage (the step), so the board can say how far toward the
            # stage's goal it has closed: on a map nobody finishes in time, the race is still told.
            self.began = []
            for c in range(self.tr.nc):
                b, prev = {0: 0}, 0
                for t in range(self.tr.champs[c]["lasted"][self.d]):
                    k = int(self.tr.at(c, self.d, t)[21])
                    if k != prev:
                        b[k], prev = t, k
                self.began.append(b)
            cx = 32.0 - (ARENA_AT[0] + 32.0 * S_PX - mt.W / 2.0) / S_PX
            cy = 32.0 - (ARENA_AT[1] + 32.0 * S_PX - mt.H / 2.0) / S_PX
            self.fixed = (cx, cy)

        def draw_crowd(self, cv, t, f):
            S = self.scale
            # The economy under everything: the depots, square and pale; the deposits, amber; the pellets the
            # followed generation has not eaten yet, small and bright.
            for (x, y, own) in self.eco["depots"]:
                sx, sy = self.to_px(x, y)
                h_ = int(1.0 * S)
                cv.rect(sx - h_ - 2, sy - h_ - 2, 2 * h_ + 4, 2 * h_ + 4, (20, 26, 22))
                cv.rect(sx - h_, sy - h_, 2 * h_, 2 * h_, (214, 222, 210) if own == 0 else FOE_C)
                cv.ring(sx, sy, int(2.0 * S), mt.mix(mt.GRASS, (214, 222, 210), 0.35), 1)
            for (x, y, stock) in self.eco["ores"]:
                sx, sy = self.to_px(x, y)
                r_ = int(0.9 * S)
                for k in range(r_, 0, -1):
                    cv.hspan(sx - (r_ - k), sx + (r_ - k), sy - k, (236, 150, 40))
                    cv.hspan(sx - (r_ - k), sx + (r_ - k), sy + k, (236, 150, 40))
                cv.hspan(sx - r_, sx + r_, sy, (236, 150, 40))
            # The crates, orange, until the followed tank has driven over one (within 1.2 tiles) with room in its gun.
            for (x, y, n) in self.eco["ammo"]:
                taken = any((r_[0] - x) ** 2 + (r_[1] - y) ** 2 <= 1.44 and r_[3] > 0
                            for r_ in (self.tr.at(self.c, self.d, u) for u in range(0, min(t, self.tr.champs[self.c]["lasted"][self.d] - 1) + 1, 2)))
                if taken:
                    continue
                sx, sy = self.to_px(x, y)
                h_ = int(0.7 * S)
                cv.rect(sx - h_ - 1, sy - h_ - 1, 2 * h_ + 2, 2 * h_ + 2, (60, 30, 10))
                cv.rect(sx - h_, sy - h_, 2 * h_, 2 * h_, (240, 140, 40))
            ate = self.ate[self.c] if self.ate else []
            for k, (x, y) in enumerate(self.eco["pellets"]):
                if ate and ate[k] is not None and ate[k] <= t:
                    continue
                sx, sy = self.to_px(x, y)
                cv.disc(sx, sy, 3, (255, 236, 160))
            # The goals of a camp: a ring at each reach point, a square ring round each pillbox to take; the
            # followed generation's current stage bright, the rest dim.
            if self.stages:
                now = int(self.tr.at(self.c, self.d, t)[21])
                for k, st in enumerate(self.stages):
                    if st[0] == "reach":
                        x, y = st[1]
                    elif st[0] == "arm" and self.eco["depots"]:
                        x, y = self.eco["depots"][0][:2]
                    elif st[0] == "deliver" and self.eco["ores"]:
                        x, y = self.eco["ores"][0][:2]
                    elif st[0] in ("arm", "deliver"):
                        continue
                    elif st[1] < len(self.tr.boxes):
                        x, y = self.tr.boxes_at(self.tr.at(self.c, self.d, t))[st[1]]
                    else:
                        continue
                    sx, sy = self.to_px(x, y)
                    col = (250, 236, 150) if k == now else mt.mix(mt.GRASS, (250, 236, 150), 0.35 if k > now else 0.18)
                    cv.ring(sx, sy, int((st[2] if st[0] == "reach" else 2.0 if st[0] in ("arm", "deliver") else 1.2) * S), col, 2)
                    seg7(cv, sx - 3, sy - 6, 12, str(k + 1), col)

        def universes(self, t):
            """The other generations' worlds: each generation's run from this same start, its own pillboxes and their
            health, in that generation's colour (montage's strip draws them under each pillbox)."""
            tr, d = self.tr, self.d
            return [(tr.at(c, d, min(t, tr.champs[c]["lasted"][d] - 1)), self.cols[c]) for c in range(tr.nc) if c != self.c]

        def draw_ghosts(self, cv, t, f):
            tr, d, S = self.tr, self.d, self.scale
            r = max(4, int(0.7 * S))
            for c in range(tr.nc):
                if c == self.c:
                    continue
                last = tr.champs[c]["lasted"][d]
                te = min(t, last - 1)
                g0 = tr.at(c, d, te)
                g1 = tr.at(c, d, te + 1) if t < last - 1 else g0
                col = self.cols[c]
                # Its foe faint, so the eye stays on the generations.
                if g0[10] > 0:
                    fx, fy = self.to_px(mt.lerp(g0[7], g1[7], f), mt.lerp(g0[8], g1[8], f))
                    cv.disc(fx, fy, r - 1, mt.mix(mt.GRASS, FOE_C, 0.28))
                x, y = mt.lerp(g0[0], g1[0], f), mt.lerp(g0[1], g1[1], f)
                sx, sy = self.to_px(x, y)
                for k in range(1, 13):
                    p0 = tr.at(c, d, max(0, te - 2 * k))
                    px_, py_ = self.to_px(p0[0], p0[1])
                    cv.disc(px_, py_, 1, mt.mix(mt.GRASS, col, 0.75 * (1.0 - k / 14.0)))
                if g0[3] <= 0:
                    cv.disc(sx, sy, r, (34, 34, 34))
                    cv.ring(sx, sy, r, col, 2)
                    continue
                done = tr.champs[c]["outcome"][d] == 1 and t >= last - 1
                cv.disc(sx, sy, r + 2, (12, 16, 14))
                cv.disc(sx, sy, r, col if not done else mt.mix(col, (255, 255, 255), 0.35))
                hx, hy = self.to_px(x + math.cos(g0[2]) * 1.2, y + math.sin(g0[2]) * 1.2)
                cv.line(sx, sy, hx, hy, (14, 18, 16), w=2)

        def draw_inputs(self, cv, t, x):
            """THE SENSOR PROJECTION (Paul, 3 December: "we had a sensor projection, update the orientation and
            sensor grid"): the followed tank's senses laid round it as it has them, turned to the map's own
            orientation so a ray lines up with the wall it sees in the arena beside. The twelve rays every 30
            degrees from the heading, each drawn to the free distance it reads (of RANGE, 40 tiles; the outer
            ring), with the enemy (red) and a pillbox (amber) where they stand on it; the route's waypoint, a
            white arrow, its length the route's; the three arcs ahead (left, straight, right), cyan, each the share
            of 1.5 s the hull could drive along it; with NEAR, the five front whiskers on the inner ring (4 tiles) and the
            route's bend, a turned tick at the arrow's head. Under it the scalars: speed, armour, gun ready, shells,
            reload, the enemy's armour, the pillbox that has you, and the two memory cells."""
            bx, by, bw, bh = mt.P_IN
            mt.panel(cv, mt.P_IN)
            cx, cy, R = bx + bw // 2, by + 26 + (bh - 70) // 2, (min(bw, bh - 70) - 20) // 2
            r0 = self.tr.at(self.c, self.d, t)
            head = r0[2]
            dim, ink = (40, 70, 48), (158, 255, 168)
            # The rings: RANGE outside, NEAR_RANGE (4 tiles) inside.
            for k in range(0, 360, 3):
                a = math.radians(k)
                cv.put(int(cx + math.cos(a) * R), int(cy + math.sin(a) * R), bytes(dim))
                cv.put(int(cx + math.cos(a) * R * 0.3), int(cy + math.sin(a) * R * 0.3), bytes(dim))
            aw = at_world(len(x))
            for r in range(12):
                a = head + r * math.pi / 6.0
                ux, uy = math.cos(a), math.sin(a)
                free = 1.0 - x[2 * r]
                ex, ey = int(cx + ux * R * free), int(cy + uy * R * free)
                cv.line(cx, cy, ex, ey, mt.mix((12, 16, 12), ink, 0.35 + 0.4 * (1.0 - free)), w=1)
                cv.disc(ex, ey, 2, ink if free < 0.999 else dim)
                if x[2 * r + 1] > 0:
                    e = 1.0 - x[2 * r + 1]
                    cv.disc(int(cx + ux * R * e), int(cy + uy * R * e), 4, (240, 84, 70))
                if len(x) > aw + 11 and x[aw + r] > 0:
                    e = 1.0 - x[aw + r]
                    cv.disc(int(cx + ux * R * e), int(cy + uy * R * e), 4, (240, 170, 50))
            an = aw + 20
            if len(x) >= an + 9:
                # The route's waypoint: its bearing from the heading (sin, cos), its length of RANGE.
                rb = math.atan2(x[an], x[an + 1])
                ln = max(0.15, min(1.0, x[an + 2]))
                wa = head + rb
                wx, wy = cx + math.cos(wa) * R * ln, cy + math.sin(wa) * R * ln
                cv.line(cx, cy, int(wx), int(wy), (250, 250, 240), w=2)
                for side in (-0.5, 0.5):
                    cv.line(int(wx), int(wy), int(wx - math.cos(wa + side) * 7), int(wy - math.sin(wa + side) * 7), (250, 250, 240), w=2)
                # The three arcs ahead: left, straight, right, each its free share of 1.5 s.
                for k, off in ((4, -0.45), (5, 0.0), (6, 0.45)):
                    a = head + off
                    L = R * 0.55 * max(0.0, min(1.0, x[an + k]))
                    cv.line(cx, cy, int(cx + math.cos(a) * L), int(cy + math.sin(a) * L), (70, 210, 230), w=2)
                if len(x) >= an + 9 + 7:
                    nr = an + 9
                    for k in range(5):
                        a = head + (k - 2) * math.pi / 4.0
                        L = R * 0.3 * max(0.0, min(1.0, x[nr + k]))
                        cv.line(cx, cy, int(cx + math.cos(a) * L), int(cy + math.sin(a) * L), (226, 120, 230), w=2)
                    # The bend at the waypoint: the next leg's turn, drawn from the arrow's head.
                    ba = wa + x[nr + 5] * math.pi
                    cv.line(int(wx), int(wy), int(wx + math.cos(ba) * 14), int(wy + math.sin(ba) * 14), (226, 120, 230), w=2)
            # The hull, its heading.
            cv.disc(cx, cy, 5, (230, 236, 230))
            cv.line(cx, cy, int(cx + math.cos(head) * 12), int(cy + math.sin(head) * 12), (230, 236, 230), w=2)
            # The scalars, a cell each, along the bottom.
            vals = [x[24], x[25], x[26]]
            if len(x) > aw + 19:
                vals += [x[aw + 18], 1.0 - x[aw + 19], x[27], x[aw + 17]]
            if len(x) >= an + 9:
                vals += [x[an + 7], x[an + 8]]
            sy = by + bh - 34
            for i, v in enumerate(vals):
                cv.rect(bx + 12 + i * 23, sy, 19, 19, mt.shade(v))

        def draw_followed(self, cv, s0, s1, f, flash):
            me, foe = mt.ME, mt.FOE
            mt.ME, mt.FOE = self.cols[self.c], FOE_C
            try:
                super().draw_followed(cv, s0, s1, f, flash)
            finally:
                mt.ME, mt.FOE = me, foe

        def draw_rest(self, cv, t):
            mt.hud_of(self, cv, t)
            draw_board(mt, cv, self, t)
            key_swatches(cv)
            secs = max(0.0, (self.limit - t) * self.tr.dt)
            mt.panel(cv, (ARENA_AT[0] + 576 - 150, 20, 150, 72))
            seg7(cv, ARENA_AT[0] + 576 - 136, 34, 44, "%04.1f" % secs, (255, 214, 92) if secs > 5 else (255, 110, 90))
            return cv.b
        def goal_of(self, k):
            st = self.stages[k]
            if st[0] == "reach":
                return st[1]
            if st[0] == "arm":
                return self.eco["depots"][0][:2] if self.eco["depots"] else None
            if st[0] == "deliver":
                return None
            return self.tr.boxes[st[1]] if st[1] < len(self.tr.boxes) else None

        def closed(self, c, t):
            """How far generation c has closed on its stage's goal since the stage began, 0 to 1 (straight line)."""
            if not self.stages:
                return None
            last = self.tr.champs[c]["lasted"][self.d]
            te = min(t, last - 1)
            k = int(self.tr.at(c, self.d, te)[21])
            if k >= len(self.stages):
                return None
            g = self.goal_of(k)
            if g is None:
                return None
            s0 = self.tr.at(c, self.d, self.began[c].get(k, 0))
            now = self.tr.at(c, self.d, te)
            d0 = math.hypot(s0[0] - g[0], s0[1] - g[1])
            d1 = math.hypot(now[0] - g[0], now[1] - g[1])
            return max(0.0, min(1.0, 1.0 - d1 / d0)) if d0 > 1e-3 else 1.0
    return TrialFilm


def at_world(nin):
    """Where crucible's world senses begin: after the 32, and after a hybrid's three rules."""
    return 35 if nin in (35, 55, 64, 71) else 32


def draw_board(mt, cv, film, t):
    """The generations' board: a row each, its colour, its stages (or its pass), and its finish time."""
    tr, d = film.tr, film.d
    x, y, w, h = film.board
    mt.panel(cv, film.board)
    n_st = max(1, len(film.stages))
    for c in range(tr.nc):
        ry = y + 30 + c * ROW
        col = film.cols[c]
        if c == film.c:
            cv.rect(x + 2, ry - 1, w - 4, ROW - 1, (30, 40, 34))
        cv.rect(x + 8, ry + 2, 10, 12, col)
        last = tr.champs[c]["lasted"][d]
        te = min(t, last - 1)
        now = tr.at(c, d, te)
        stage = int(now[21]) if film.stages else (1 if tr.champs[c]["outcome"][d] == 1 and t >= last - 1 else 0)
        for k in range(n_st):
            cx = x + 150 + k * 34
            cv.rect(cx, ry + 2, 30, 12, col if k < stage else (24, 30, 26))
            if k == stage and film.stages:
                cl = film.closed(c, t)
                if cl:
                    cv.rect(cx, ry + 2, int(30 * cl), 12, mt.mix((24, 30, 26), col, 0.45))
        if film.eco["pellets"]:
            n_ate = sum(1 for w_ in film.ate[c] if w_ is not None and w_ <= t)
            seg7(cv, x + 296, ry + 1, 14, "%02d" % n_ate, (255, 236, 160))
        if film.eco["depots"]:
            m_ = tr.mind(c, d, te)
            if m_ is not None:
                # The gun's shells / 24: the world's 19th sense (crucible's x[18] from AT_WORLD, 35 in a hybrid).
                sh = max(0.0, min(1.0, m_[0][at_world(tr.nin) + 18]))
                cv.rect(x + 326, ry + 4, 24, 8, (24, 30, 26))
                cv.rect(x + 326, ry + 4, int(24 * sh), 8, (150, 90, 40) if sh > 0 else (24, 30, 26))
        alive = now[3] > 0
        if t >= last - 1:
            if tr.champs[c]["outcome"][d] == 1:
                seg7(cv, x + w - 70, ry + 1, 14, "%04.1f" % (last * tr.dt), col)
            elif not alive:
                cv.rect(x + w - 70, ry + 6, 50, 4, (110, 40, 36))


KEY = ((OLD_C, "old generations"), (NEW_C, "new generations"), (GOOD_C, "new, beat every old one"), (FOE_C, "the foe"))


def key_swatches(cv):
    for i, (col, _) in enumerate(KEY):
        cv.rect(KEY_AT[0] + (i % 2) * 190, KEY_AT[1] + 2 + (i // 2) * 24, 12, 12, col)


def labels_png(mt, path, title, sub, gens, cols, film, stages, nin, nh, nout):
    """The frame's still words, laid over it by ffmpeg: the title, the panels' names, the board's names."""
    W, H = mt.W, mt.H
    a = ["-size", "%dx%d" % (W, H), "xc:none", "-font", mt.FONT_B, "-pointsize", "24", "-fill", "white",
         "-annotate", "+16+42", title, "-font", mt.FONT, "-pointsize", "15", "-fill", "#c8d2cc", "-annotate", "+16+66", sub,
         "-font", mt.MONO, "-pointsize", "13", "-fill", "#9effa8"]
    a += ["-annotate", "+%d+%d" % (mt.P_IN[0] + 12, mt.P_IN[1] + 20), "SENSES  %d, round the hull" % nin]
    a += ["-font", mt.MONO, "-pointsize", "10", "-annotate", "+%d+%d" % (mt.P_IN[0] + 12, mt.P_IN[1] + mt.P_IN[3] - 40),
          "spd arm rdy gun rld foe has mem mem", "-font", mt.MONO, "-pointsize", "13"]
    a += ["-annotate", "+%d+%d" % (mt.P_TX[0] + 12, mt.P_TX[1] + 20), "TRANSFORM  %d > %d > %d > %d" % (nin, nh, nh, nout)]
    a += ["-annotate", "+%d+%d" % (mt.P_DE[0] + 12, mt.P_DE[1] + 20), "DECISIONS  the last 8 s"]
    bx, by = mt.P_TX[0] + 12, mt.P_TX[1] + 34
    for k, word in enumerate((("turn", "speed", "fire", "gate") + ("memory",) * 8)[:nout]):
        a += ["-annotate", "+%d+%d" % (bx + 548, by + k * 28 + 15), word]
    for r, word in enumerate(mt.DE_ROWS):
        a += ["-annotate", "+%d+%d" % (mt.P_DE[0] + 12, mt.P_DE[1] + 32 + r * 16 + 11), word]
    x, y, w, h = film.board
    a += ["-annotate", "+%d+%d" % (x + 10, y + 20), "GENERATION" + " " * 9 + ("STAGES" if stages else "WON" if title.startswith("Head to head") else "PASSED")]
    a += ["-annotate", "+%d+%d" % (x + w - 74, y + 20), "DONE AT"]
    if film.eco["pellets"]:
        a += ["-fill", "#ffeca0", "-annotate", "+%d+%d" % (x + 280, y + 20), "DOTS", "-fill", "#9effa8"]
    if film.eco["depots"]:
        a += ["-fill", "#c88c50", "-annotate", "+%d+%d" % (x + 326, y + 20), "GUN", "-fill", "#9effa8"]
    for c, g in enumerate(gens):
        a += ["-fill", "#%02x%02x%02x" % cols[c], "-annotate", "+%d+%d" % (x + 24, y + 30 + c * ROW + 12), g["id"][:5] + " " + g["age"]]
    # The key, in the strip over the arena; its swatches are drawn on the frame (key_swatches).
    a += ["-font", mt.FONT, "-pointsize", "14"]
    for i, (col, word) in enumerate(KEY):
        a += ["-fill", "#%02x%02x%02x" % col, "-annotate", "+%d+%d" % (KEY_AT[0] + 18 + (i % 2) * 190, KEY_AT[1] + 13 + (i // 2) * 24), word]
    mt.magick(a + [path])


def render(mt, tr, gens, cols, follow, d, stages, net, title, sub, out, work, speed=1.0, eco=None):
    TrialFilm = make_film_class(mt)
    film = TrialFilm(tr, follow, d, net, mt.W / S_PX, 3.0)
    board_h = 36 + ROW * tr.nc
    film.setup(cols, stages, (BOARD[0], BOARD[1], BOARD[2], board_h), eco)
    film.limit = min(tr.steps, max(tr.champs[c]["lasted"][d] for c in range(tr.nc)))
    film.limit = tr.steps
    # The net's panels down the left, under the inputs: placed for this film, read by montage's hud_of.
    mt.P_IN = (16, 112, 230, 250)
    mt.P_TX = (16, max(BOARD[1] + board_h, mt.P_IN[1] + mt.P_IN[3]) + 12, 624, max(154, 34 + tr.nout * 28 + 4))
    mt.P_DE = (16, mt.P_TX[1] + mt.P_TX[3] + 10, 436, 122)
    if mt.P_DE[1] + mt.P_DE[3] > mt.H:
        raise SystemExit("gen_trial: the panels do not fit (%d generations, %d outputs)" % (tr.nc, tr.nout))
    lab = os.path.join(work, os.path.basename(out)[:-4] + "-labels.png")
    labels_png(mt, lab, title, sub, gens, cols, film, stages, tr.nin, tr.nh, tr.nout)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (mt.W, mt.H),
                          "-r", str(FPS_IN), "-i", "-", "-i", lab, "-filter_complex", "[0][1]overlay=0:0"] + mt.X264 + [out],
                         stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    frames = int(round(tr.steps * tr.dt * FPS_IN / speed))
    for k in range(frames):
        u = k * speed / float(FPS_IN) / tr.dt
        t, f = int(u), u - int(u)
        p.stdin.write(film.frame(t, f, mt.flashes(tr, follow, d, t, f)))
    p.stdin.close()
    err = p.stderr.read().decode(errors="replace")
    if p.wait() != 0:
        raise SystemExit("ffmpeg: %s" % err[-300:])
    os.remove(lab)


def card(mt, path, title, lines, seconds, out):
    a = ["-size", "%dx%d" % (mt.W, mt.H), "xc:#0b0f0c", "-font", mt.FONT_B, "-pointsize", "40", "-fill", "white", "-annotate", "+80+150", title,
         "-font", mt.MONO, "-pointsize", "20"]
    for i, (text, col) in enumerate(lines):
        a += ["-fill", col, "-annotate", "+80+%d" % (220 + i * 32), text]
    mt.magick(a + [path])
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "%.1f" % seconds, "-i", path] + mt.X264 + [out], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg card: %s" % r.stderr[-300:])


def hexc(c):
    return "#%02x%02x%02x" % c


SHORT = {"p1-the-pac-maze": "P1 pac-maze", "m3-the-at-maze": "M3 @ maze", "b1-breach-the-walled-base": "B1 base",
         "k3-the-unravelling": "K3 unravel", "yardstick": "yardstick"}


def numbers_card(mt, path, gens, table, info, out, seconds=12.0):
    """Every generation's number on every map, each cell in that map's colour for it: blue old, red new, green
    a new one that beat every old one there."""
    x0, y0, cw, lh = 80, 200, 172, 27
    a = ["-size", "%dx%d" % (mt.W, mt.H), "xc:#0b0f0c", "-font", mt.FONT_B, "-pointsize", "40", "-fill", "white", "-annotate", "+80+130", "The numbers",
         "-font", mt.MONO, "-pointsize", "18", "-fill", "#c8d2cc", "-annotate", "+%d+%d" % (x0, y0), "generation"]
    for k, (n, _, _) in enumerate(table):
        a += ["-annotate", "+%d+%d" % (x0 + 150 + k * cw, y0), SHORT.get(n, n[:11])]
    for c, g in enumerate(gens):
        y = y0 + (c + 1) * lh
        a += ["-fill", hexc(OLD_C if g["age"] == "old" else NEW_C), "-annotate", "+%d+%d" % (x0, y), "%s %s" % (g["id"][:5], g["age"])]
        for k, (n, sc, cl) in enumerate(table):
            txt = "%d, %.1f s" % (sc[c]["won"], sc[c]["win_s"] or 0) if n == "yardstick" else "%.2f %d/%d" % (sc[c]["mean"], sc[c]["passed"], len(sc[c]["fits"]))
            if "stuck_s" in sc[c]:
                txt += " %ds" % round(sc[c]["stuck_s"])
            a += ["-fill", hexc(cl[c]), "-annotate", "+%d+%d" % (x0 + 150 + k * cw, y), txt]
    y = y0 + (len(gens) + 2) * lh
    for line in ("Maps: the mean over %d runs of what the camp paid (P1, K3) or of the fitness (M3, B1)," % info["runs"],
                 "and the runs finished inside %d s; then the seconds a run spent pressed on a wall." % info["secs"],
                 "Yardstick: duels won of %d, and the mean time a win took." % info["duels"]):
        a += ["-fill", "#c8d2cc", "-font", mt.FONT, "-pointsize", "17", "-annotate", "+%d+%d" % (x0, y), line]
        y += 24
    mt.magick(a + [path])
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "%.1f" % seconds, "-i", path] + mt.X264 + [out], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg card: %s" % r.stderr[-300:])


def film(q, work=None, speed=1.0, title="The generations, timed"):
    mt, ft = mods()
    base = os.path.join(q, "archive", "trials")
    work = work or os.path.join(base, sorted(x for x in os.listdir(base) if x.isdigit())[-1])
    info = json.load(open(os.path.join(work, "trial.json")))
    gens, ages = info["gens"], [g["age"] for g in info["gens"]]
    segs, table = [], []
    for name in info["maps"] + (["yardstick"] if info.get("yardstick", True) else []):
        tr = mt.Trace(os.path.join(work, "t-%s.bin" % name))
        sc = scores(tr)
        d = pick_run(tr)
        if name == "yardstick":
            # Head to head: the score is the duels won (a draw half), the same duels for every generation.
            # Since M0043 every generation wins all 16, so the count alone is a tie: the faster win breaks it
            # (a thousandth of a point a second, never enough to outweigh one duel).
            for c, s in enumerate(sc):
                o, la = tr.champs[c]["outcome"], tr.champs[c]["lasted"]
                wins = [la[d] * tr.dt for d in range(tr.nd) if o[d] == 1]
                s["won"], s["lost"] = len(wins), sum(1 for v in o if v == -1)
                s["win_s"] = sum(wins) / len(wins) if wins else None
                s["mean"] = (len(wins) + 0.5 * sum(1 for v in o if v == 0)) / float(tr.nd) - 0.001 * (s["win_s"] or 60.0)
            stages, eco = [], None
            title = "Head to head: every generation against the yardstick"
            sub = "%d duels each: the same starts, the same fixed foe" % tr.nd
        else:
            stages = camp_stages(map_path(mt, name, info.get("crucible")))
            eco = econ(map_path(mt, name, info.get("crucible")))
            if stages:
                # A camp's score is what the camp paid (its stages, quicker paying more): the reward itself.
                for c, s_ in enumerate(sc):
                    pays = [(v - int(v)) * 1000.0 for v in (tr.at(c, d_, tr.champs[c]["lasted"][d_] - 1)[21] for d_ in range(tr.nd))]
                    s_["mean"], s_["pay"] = sum(pays) / len(pays), pays
            title = name.split("-", 1)[0].upper() + "  " + name.split("-", 1)[1].replace("-", " ")
            sub = "%d s, %d generations from one start, run %d of %d" % (info["secs"], tr.nc, d + 1, tr.nd)
        cols = colours(ages, sc)
        new = [c for c in range(tr.nc) if ages[c] == "new"]
        good = [c for c in new if cols[c] == GOOD_C]
        follow = max(good or new or range(tr.nc), key=lambda c: sc[c]["mean"])
        net = mt.Net(gens[follow]["bin"], tr.nin, tr.nh, tr.nout)
        out = os.path.join(work, "seg-%s.mp4" % name)
        render(mt, tr, gens, cols, follow, d, stages, net, title, sub + "; following %s" % gens[follow]["id"][:5] + (", %g× speed" % speed if speed != 1 else ""), out, work, speed, eco)
        segs.append((name, title, out))
        if name != "yardstick" and tr.walls:
            for s_, wl in zip(sc, walls_of(tr)):
                s_.update(wl)
        table.append((name, sc, cols))
        print("gen_trial: %s filmed (run %d, following %s)" % (name, d + 1, gens[follow]["id"][:5]))
    # The cards: the key first, the numbers last.
    parts = []
    key = [("Every generation plays the same map from the same start, at once, for %d seconds." % info["secs"], "#c8d2cc"),
           ("", "#c8d2cc"),
           ("■ old generations  %s" % ", ".join(g["id"][:5] for g in gens if g["age"] == "old"), hexc(OLD_C)),
           ("■ new generations  %s" % ", ".join(g["id"][:5] for g in gens if g["age"] == "new"), hexc(NEW_C)),
           ("■ green: a new generation whose mean on that map beat every old one's", hexc(GOOD_C)),
           ("■ sand: the foe (the house's castle, or the yardstick)", hexc(FOE_C)),
           ("", "#c8d2cc"),
           ("Left: the followed generation's net. Inputs, the layers between, its decisions.", "#c8d2cc"),
           ("The board: each generation's stages as it reaches them, and when it finished.", "#c8d2cc")]
    card(mt, os.path.join(work, "card-key.png"), title, key, 8.0, os.path.join(work, "c-key.mp4"))
    parts.append(os.path.join(work, "c-key.mp4"))
    parts += [s[2] for s in segs]
    numbers_card(mt, os.path.join(work, "card-numbers.png"), gens, table, info, os.path.join(work, "c-numbers.mp4"))
    parts.append(os.path.join(work, "c-numbers.mp4"))
    lst = os.path.join(work, "parts.txt")
    open(lst, "w").write("".join("file '%s'\n" % p for p in parts))
    out = os.path.join(work, "trial.mp4")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst] + mt.X264 + ["-movflags", "+faststart", out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg concat: %s" % r.stderr[-300:])
    info["filmed"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    info["table"] = [{"map": n, "gens": [{"id": gens[c]["id"], "mean": round(s["mean"], 4), "passed": s["passed"],
                                         "stuck_s": round(s.get("stuck_s", 0), 1), "turn_v": round(s.get("turn_v", 0), 2),
                                         "colour": "green" if cl[c] == GOOD_C else "blue" if cl[c] == OLD_C else "red"}
                                        for c, s in enumerate(sc)]} for n, sc, cl in table]
    json.dump(info, open(os.path.join(work, "trial.json"), "w"), indent=1)
    os.makedirs(mt.OUTPUT, exist_ok=True)
    dst = os.path.join(mt.OUTPUT, "treadcore-trial-%s.mp4" % os.path.basename(work))
    subprocess.run(["cp", out, dst], check=True)
    print("gen_trial: %s (and %s)" % (out, dst))
    return out


def main(a):
    if len(a) < 2:
        raise SystemExit(__doc__.split("\n\n")[1])
    q = os.path.expanduser(a[0])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    if a[1] == "trace":
        trace(q, int(opt("--old", OLD)), int(opt("--new", NEW)), opt("--maps", ",".join(MAPS)).split(","),
              int(opt("--runs", RUNS)), int(opt("--duels", DUELS)), float(opt("--secs", SECS)),
              "--no-yardstick" not in a, opt("--crucible", None), opt("--flags", ""), opt("--host", None), opt("--home", None))
    elif a[1] == "film":
        film(q, a[2] if len(a) > 2 and not a[2].startswith("--") else None, float(opt("--speed", 1.0)), opt("--title", "The generations, timed"))
    else:
        raise SystemExit(__doc__.split("\n\n")[1])


if __name__ == "__main__":
    main(sys.argv[1:])
