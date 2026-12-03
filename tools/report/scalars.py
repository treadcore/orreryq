#!/usr/bin/env python3
"""scalars.py QUEUE OUTDIR | --redraw OUTDIR -- the figures and numbers of *Winning Scalars*
(docs/scalars-lab-report.md): which of the scripted brain's scalars win when they are moved on today's
brain, the one test that holds the one that does, and what the generations moved before it.

Everything is read from the queue and from git, nothing typed in. Every census the queue fetched is read
once more by treadcore's scripts/ledger.py, through forward.py's ledger_all (the planner's own census_dirs).
Each read's moves are measured against the defaults of ITS OWN commit (the planner's defaults_at), never
against today's: a trial of 0.525 read when the default was 0.05 is a raise, read today it is a cut.

MOST TRIALS MOVE FOUR DIALS AT ONCE, so a dial's raw pooled read credits whatever rode with it: on today's
brain forest_need, confirm_turret and ping_warn_reach each read +0.6 beside ore_reach and near zero
without it. The gain of a dial is therefore a fit, a weighted least squares of each read's gain on its
moves, with a separate term for halving and for doubling each scalar (log2 of the new value over the
default) so a scalar at its peak shows two losses rather than a slope of nothing. It is fitted twice and
the two pooled: over each trial's FIRST read, which is the search's even design, and over the read-ons and
held-out reads, which a first read chose but which are played on fresh seeds. A choice dial (a switch of
named settings) has a term for each setting. The fit is solved here by hand (Cholesky on the normal
equations, ridge RIDGE): the tools carry no numpy, as orrery's [dependencies] carry no crate.

The logs are the queue's own flags (candidate, guard, promote, line, rating) since main last moved, and the
guard's verdicts in plan/state.json. G17's geometry is read from its scenario file at main.

Writes OUTDIR/data.json and the figures, fig-NAME.html and table-NAME.html, each a fragment pasted into the
report by md.py's !html(...); the first carries the style sheet. --redraw OUTDIR draws them again from
data.json, in a second."""
import collections
import html
import json
import math
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RIDGE = 4.0          # the fit's ridge, in the units of 1/se^2: enough to keep a term read twice from flying off
SIGNAL_Z = 1.5       # a scalar is in the table when either way it was moved reads past this
MOVE_GAIN = 0.25    # "move it": the planner's MIN_GAIN, the gain a generation is worth, and past move_z below
PROBE_GAIN = 0.05    # under this a win is too small to spend a one-dial read on

# The stages of a tank's think, and which of weights.rs's families (the word before the colon in each
# scalar's description) steers each. The order is a reading aid; the colours are the dataviz skill's
# eight categorical slots in their fixed order, so the diagram, the chart and every table agree.
STAGES = [  # key, name, what, slot, families
    ("read", "Read the fight", "odds, who is coming", 1, ["odds", "memory", "front"]),
    ("decide", "Choose a posture", "posture, the ladder", 2, ["posture", "auto", "advance", "score", "intrusion"]),
    ("target", "Pick a target", "whom the turret wants", 3, ["target"]),
    ("move", "Drive", "smooth, kite, wingman", 4, ["smooth", "smooth, split", "stand", "kite", "column", "rotation", "wingman", "escort", "crossing", "landfall"]),
    ("survive", "Stay alive", "dodge, duck, go home", 5, ["dodge", "duck", "survival"]),
    ("fire", "Spend", "longshots, drones", 7, ["spending", "temper", "intuition", "skill"]),
    ("build", "Build and supply", "ore and oil runs, castle, roads, crews", 6,
     ["castle", "posts", "connect", "cycle", "improvement", "island", "bridge jobs", "ore", "oil", "city", "crew", "mines", "resupply"]),
    ("team", "Talk", "pings, roles, brains, patches", 8, ["pings", "team", "roles", "brain", "patch", "duel"]),
]
SLOT = {s[0]: s[3] for s in STAGES}
SNAME = {s[0]: s[1] for s in STAGES}
FAMILY = {f: s[0] for s in STAGES for f in s[4]}
SWITCH_STAGE = {"pings": "team", "bridges": "build", "cycle": "build", "escort": "move"}


def run(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


# ---- the numbers -------------------------------------------------------------------------------

def weights_info(text):
    """{name: {now, fam, stage, desc, choices}} from weights.rs's table."""
    info = {}
    for m in re.finditer(r'^\s*[A-Z][A-Za-z0-9]*\s+"([a-z_0-9]+)"\s+(-?[0-9][0-9.eE+-]*)\s*,\s*"((?:[^"\\]|\\.)*)"', text, re.M):
        desc = m.group(3)
        fam = desc.split(":")[0].split(" (")[0].strip()
        ch = [c.strip() for c in desc.split("(choice:")[1].split(")")[0].split("|")] if "(choice:" in desc else []
        info[m.group(1)] = {"now": float(m.group(2)), "fam": fam, "stage": FAMILY.get(fam, "team"), "desc": desc, "choices": ch}
    return info


def parse_trial(trial):
    """{dial: value} of a census's trial, or None for a switch or net trial (caps=..., net=...)."""
    out = {}
    for part in trial.split(";"):
        if "=" not in part or part.startswith(("caps=", "net=")):
            return None
        k, v = part.split("=", 1)
        try:
            out[k.strip()] = float(v)
        except ValueError:
            return None
    return out


def term(info, k, v, d0):
    """The fit's term for one move and its size: a choice's setting, else halving or doubling in log2 steps."""
    if info.get(k, {}).get("choices"):
        return "%s=%g" % (k, v), 1.0
    if d0 <= 0 or v <= 0:
        return (k + (":up" if v > d0 else ":down")), 1.0
    r = math.log2(v / d0)
    return (k + (":up" if r > 0 else ":down")), abs(r)


def wls(rows, info, lam=RIDGE):
    """{term: {b, se, z, trials}} and the fit's own numbers: each row's gain d (se) on its moves' terms,
    weighted 1/se^2, with an intercept and a ridge, solved by Cholesky on the normal equations."""
    cols, idx, X = [], {}, []
    for x in rows:
        f = {}
        for k, (v, d0) in x["moved"].items():
            t, s = term(info, k, v, d0)
            if t not in idx:
                idx[t] = len(cols)
                cols.append(t)
            f[idx[t]] = s
        X.append(f)
    k = len(cols) + 1
    G = [[0.0] * k for _ in range(k)]
    r = [0.0] * k
    for f, x in zip(X, rows):
        w = 1 / x["se"] ** 2
        it = list(f.items()) + [(k - 1, 1.0)]
        for a, xa in it:
            r[a] += w * xa * x["d"]
            Ga = G[a]
            for b, xb in it:
                Ga[b] += w * xa * xb
    for j in range(k - 1):
        G[j][j] += lam
    L = [[0.0] * k for _ in range(k)]
    for i in range(k):
        Li = L[i]
        for j in range(i + 1):
            Lj = L[j]
            s = G[i][j] - sum(Li[t] * Lj[t] for t in range(j))
            Li[j] = math.sqrt(s) if i == j else s / Lj[j]
    y = [0.0] * k
    for i in range(k):
        y[i] = (r[i] - sum(L[i][t] * y[t] for t in range(i))) / L[i][i]
    b = [0.0] * k
    for i in reversed(range(k)):
        b[i] = (y[i] - sum(L[t][i] * b[t] for t in range(i + 1, k))) / L[i][i]
    ss = sum((x["d"] - b[k - 1] - sum(b[j] * s for j, s in f.items())) ** 2 / x["se"] ** 2 for f, x in zip(X, rows))
    s2 = ss / max(1, len(rows) - k)
    # (L L^T)^-1 = L^-T L^-1, so its j-th diagonal is the squared length of the j-th COLUMN of L^-1, the
    # solution of L z = e_j. (Summing the rows instead gives diag(L^-1 L^-T), a different matrix: it
    # shrank some errors tenfold, and a first draft of this report nearly said so.)
    inv = [0.0] * k
    for j in range(k):
        z = [0.0] * k
        z[j] = 1 / L[j][j]
        for i in range(j + 1, k):
            z[i] = -sum(L[i][t] * z[t] for t in range(j, i)) / L[i][i]
        inv[j] = sum(z[i] ** 2 for i in range(j, k))
    n = collections.Counter(j for f in X for j in f)
    out = {}
    for j, c in enumerate(cols):
        se = math.sqrt(inv[j] * s2)
        out[c] = {"b": round(b[j], 3), "se": round(se, 3), "z": round(b[j] / se, 2), "trials": n[j]}
    return out, {"intercept": round(b[k - 1], 3), "s2": round(s2, 2), "rows": len(rows), "terms": len(cols)}


def move_z(terms, alpha=0.05):
    """The z a term must pass to be called a winner among `terms` tried at once: Bonferroni, two-sided, so
    that a fit of 252 terms names a false winner one time in twenty, not one term in twenty. Never under 3."""
    p, lo, hi = alpha / (2 * terms), 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if 0.5 * math.erfc(mid / math.sqrt(2)) > p else (lo, mid)
    return max(3.0, round(lo, 2))


def pooled(xs):
    w = [1 / x["se"] ** 2 for x in xs]
    d = sum(a * x["d"] for a, x in zip(w, xs)) / sum(w)
    se = 1 / math.sqrt(sum(w))
    return {"d": round(d, 3), "se": round(se, 3), "reads": len(xs), "seeds": sum(x["n"] for x in xs)}


def g17_geometry(text):
    """The pieces of a gauntlet scenario that matter here, from its TOML: the tank, the depots, the smelter,
    the deposit, the water and the road, as tile offsets from the centre."""
    tables, cur = [], None
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        m = re.match(r"^\[\[(\w+)\]\]$", line)
        if m:
            cur = {"kind": m.group(1)}
            tables.append(cur)
            continue
        m = re.match(r'^(\w+)\s*=\s*(.+)$', line)
        if m and cur is not None:
            v = m.group(2).strip()
            if v.startswith("["):
                v = [float(t) for t in v.strip("[]").split(",")]
            elif v.startswith('"'):
                v = v.strip('"')
            cur[m.group(1)] = v
    pieces = []
    for t in tables:
        off = t.get("offset", [0.0, 0.0])
        if t["kind"] == "terrain":
            pieces.append({"what": t.get("kind") if False else t.get("kind", ""), "terrain": t.get("kind"), "x": t.get("x"), "y": t.get("y")})
        else:
            pieces.append({"what": t["kind"] if t["kind"] != "structure" else t.get("kind", "structure"), "at": off, "seat": t.get("seat"), "skind": t.get("kind")})
    # terrain tables carry their own "kind" (grass, water, road): the parser above wrote it over the table's name
    out = {"depots": [], "deposit": None, "smelter": None, "tank": [0.0, 0.0], "water": None, "road": None}
    for t in tables:
        off = t.get("offset", [0.0, 0.0])
        if t["kind"] == "depot":
            out["depots"].append(off)
        elif t["kind"] == "deposit":
            out["deposit"] = off
        elif t["kind"] == "smelter":
            out["smelter"] = off
        elif t["kind"] == "tank" and float(t.get("seat", 0)) == 0:
            out["tank"] = off
        elif t["kind"] == "water":
            out["water"] = [t.get("x"), t.get("y")]
        elif t["kind"] == "road":
            out["road"] = [t.get("x"), t.get("y")]
        elif t["kind"] == "floor":
            pass
    m = re.search(r"^floor\s*=\s*([0-9.]+)", text, re.M)
    out["floor"] = float(m.group(1)) if m else None
    dist = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
    out["base"] = min(out["depots"], key=lambda d: dist(d, out["tank"])) if out["depots"] else None
    out["reach_needed"] = round(dist(out["deposit"], out["base"]), 1) if out["deposit"] and out["base"] else None
    return out


def flags_since(q, t0):
    out = []
    d = os.path.join(q, "flags")
    for f in os.listdir(d):
        if not f.endswith(".json"):
            continue
        try:
            x = json.load(open(os.path.join(d, f)))
        except (OSError, ValueError):
            continue
        if x.get("t", "") >= t0:
            out.append(x)
    return sorted(out, key=lambda x: x["t"])


GPU_HOME = "crucible-world-hybrid-forest-nav"
GPU_SINCE = "2026-11-12"
JUMP = 300.0         # a champion's step past this is a sweep: a normal step is 35 to 57 (L2, all 5,766 weights)
C7 = "C7 a pillbox from outside its ring"


def champ_weights(q, home_dir, j):
    import glob
    import struct
    p = glob.glob(os.path.join(q, "results", j, home_dir, "out", j, "champ.bin"))
    if not p:
        return None
    b = open(p[0], "rb").read()
    return struct.unpack("<%df" % (len(b) // 4), b[:4 * (len(b) // 4)])


def l2(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))) if a and b and len(a) == len(b) else None


def gather_gpu(q, p):
    """The islands of the live home since GPU_SINCE: each segment's C7 from its own gauntlet read, each sweep (a
    champion's step past JUMP, and the other island's champion it landed nearest), each island's files under their
    floors now, and what the planner's migrants_for sends each island now (read, not saved)."""
    home = GPU_HOME
    lad = p.ladder_state(home)
    floors = lad.get("floors") or {}
    rows = [l.split("\t") for l in open(p.crucible_dir("lineage.tsv", home=home)).read().splitlines()[1:]]
    rows = [r for r in rows if len(r) > 3 and r[0] >= GPU_SINCE]
    islands = sorted({r[2] for r in rows})
    segs = {i: [] for i in islands}
    w = {}
    for r in rows:
        t, j, isl = r[0], r[1], r[2]
        g = p.gauntlet_read(os.path.join(q, "results", j, p.home, "out", j, "gauntlet.tsv"))
        ch = ((g or {}).get("share") or {}).get("champion") or {}
        w[j] = champ_weights(q, p.home, j)
        segs[isl].append({"t": t, "job": j, "c7": ch.get(C7)})
    sweeps = []
    for isl in islands:
        prev = None
        for s_ in segs[isl]:
            if prev and w.get(prev["job"]) and w.get(s_["job"]):
                d = l2(w[prev["job"]], w[s_["job"]])
                s_["step"] = round(d, 1)
                if d > JUMP:
                    best = None
                    for o in islands:
                        if o == isl:
                            continue
                        for c in segs[o]:
                            if c["t"] <= s_["t"] and c["t"] >= prev["t"][:10] and w.get(c["job"]):
                                dd = l2(w[s_["job"]], w[c["job"]])
                                if dd is not None and (best is None or dd < best[0]):
                                    best = (dd, o, c["job"], c["c7"])
                    sweeps.append({"island": isl, "t": s_["t"], "job": s_["job"], "step": round(d), "before_c7": prev["c7"], "after_c7": s_["c7"],
                                   "nearest": best and {"d": round(best[0], 1), "island": best[1], "job": best[2], "c7": best[3]}})
            prev = s_
    now = {}
    for isl in islands:
        sh = p.champion_shares(isl, home) if hasattr(p, "champion_shares") else {}
        last = segs[isl][-1] if segs[isl] else {}
        mins = []
        for a, b in zip(segs[isl][-13:-1], segs[isl][-12:]):
            mins.append((time.mktime(time.strptime(b["t"][:19], "%Y-%m-%dT%H:%M:%S")) - time.mktime(time.strptime(a["t"][:19], "%Y-%m-%dT%H:%M:%S"))) / 60)
        now[isl] = {"c7": sh.get(C7), "lost": [k for k, f in sorted(floors.items()) if f > 0 and k in sh and sh[k] < f],
                    "shares": {k: round(v, 3) for k, v in sh.items()}, "last": last.get("t"), "seg_min": round(sorted(mins)[len(mins) // 2]) if mins else None,
                    "since_lean": sum(1 for x in segs[isl] if x["t"] >= "2026-11-19T20:46")}
    mig = {}
    if hasattr(p, "carried_loss"):
        for r_ in islands:
            mig[r_] = {}
            for o in islands:
                if o == r_:
                    continue
                # An island the game has refused (its last milestones) is sent to no one, as opponent or migrant.
                if p.island_refused(o, home):
                    mig[r_][o] = {"refused": True, "held": [], "brings": [], "copies": 0}
                    continue
                a, b = p.champion_shares(r_, home), p.champion_shares(o, home)
                loss, br = p.carried_loss(a, b, floors), p.brought(a, b, floors)
                mig[r_][o] = {"held": loss, "brings": br, "copies": 0 if loss else (p.MIGRANT_COPIES if br else 1)}
    sweeps.sort(key=lambda x: x["t"])
    return {"home": home, "floors": floors, "top": lad.get("floors_from"), "top_c7": 0.277, "islands": islands,
            "segs": {i: [{"t": x["t"], "c7": x["c7"], "step": x.get("step")} for x in segs[i]] for i in islands},
            "sweeps": sweeps, "now": now, "migrants": mig, "since": GPU_SINCE}


def gather(q):
    import forward
    import outgrowing as og
    t = time.time()
    m, p = og.planner(q)
    tc = p.tc
    main = run("git", "-C", tc, "rev-parse", "--short=7", "origin/main").strip()
    info = weights_info(run("git", "-C", tc, "show", "origin/main:source/treadcore-brain/src/weights.rs"))
    rows = forward.ledger_all(p)
    defs = {}
    for r in rows:
        if r["commit"] not in defs:
            defs[r["commit"]] = p.defaults_at(r["commit"]) or {}
    today = defs.get(main) or p.defaults_at(main)
    reads = []
    for r in rows:
        if r["kind"] not in ("w", "e", "h", "r"):
            continue
        tr = parse_trial(r["trial"])
        if not tr:
            continue
        dflt = defs.get(r["commit"], {})
        moved = {k: (v, dflt[k]) for k, v in tr.items() if k in dflt and abs(v - dflt[k]) > 1e-6 * max(1, abs(dflt[k]))}
        if moved:
            reads.append({"d": r["dd"], "se": r["ss"], "n": r["n"], "kind": r["kind"], "jid": r["jid"], "moved": moved, "cur": dflt == today, "day": r["stamp"][:8]})
    cur = [x for x in reads if x["cur"]]
    first_fit, first_meta = wls([x for x in cur if x["kind"] == "w"], info)
    re_fit, re_meta = wls([x for x in cur if x["kind"] in ("e", "h")], info)

    def comb(c):
        xs = [v for v in (first_fit.get(c), re_fit.get(c)) if v and v["se"] > 0]
        if not xs:
            return None
        w = [1 / v["se"] ** 2 for v in xs]
        d = sum(a * v["b"] for a, v in zip(w, xs)) / sum(w)
        se = 1 / math.sqrt(sum(w))
        return {"b": round(d, 3), "se": round(se, 3), "z": round(d / se, 2), "first": first_fit.get(c), "re": re_fit.get(c)}

    def tried(dial, up):
        vs = collections.defaultdict(list)
        for x in cur:
            if dial in x["moved"]:
                v, d0 = x["moved"][dial]
                if (v > d0) == up:
                    vs[round(v, 3)].append(x)
        if not vs:
            return None
        v, xs = max(vs.items(), key=lambda kv: sum(x["n"] for x in kv[1]))
        o = pooled(xs)
        o["v"] = v
        return o

    mz = move_z(first_meta["terms"] + re_meta["terms"])
    dials = []
    for k in sorted({c.split(":")[0] for c in set(first_fit) | set(re_fit) if ":" in c}):
        dn, up = comb(k + ":down"), comb(k + ":up")
        if max(abs(v["z"]) for v in (dn, up) if v) < SIGNAL_Z:
            continue
        best = max((v for v in (dn, up) if v), key=lambda v: v["b"])
        good = [v for v in (dn, up) if v and v["b"] > 0 and v["z"] >= SIGNAL_Z]
        if best["z"] >= mz and best["b"] >= MOVE_GAIN:
            verdict = "move"
        elif good and max(v["b"] for v in good) >= PROBE_GAIN:
            verdict = "probe"
        elif good:
            verdict = "small"
        elif dn and up and dn["b"] < 0 and up["b"] < 0:
            verdict = "peak"
        else:
            verdict = "lower" if (dn and (not up or dn["b"] < up["b"])) else "raise"
        i = info.get(k, {})
        dials.append({"dial": k, "stage": i.get("stage", "team"), "now": i.get("now"), "desc": i.get("desc", ""), "down": dn, "up": up,
                      "verdict": verdict, "try_down": tried(k, False), "try_up": tried(k, True), "best": best["b"]})
    order = {"move": 0, "probe": 1, "small": 2, "peak": 3, "lower": 4, "raise": 4}
    dials.sort(key=lambda d: (order[d["verdict"]], -d["best"] if d["verdict"] in ("move", "probe", "small") else d["best"]))

    switches = []
    for c in sorted(set(first_fit) | set(re_fit)):
        if "=" not in c:
            continue
        k, v = c.split("=")
        mm = comb(c)
        if not mm or abs(mm["z"]) < SIGNAL_Z:
            continue
        ch = info.get(k, {}).get("choices", [])
        name = lambda x: ch[int(x)] if ch and 0 <= int(x) < len(ch) else num(x)
        switches.append({"dial": k, "set": name(float(v)), "now": name(info[k]["now"]), "stage": info[k]["stage"], "b": mm["b"], "se": mm["se"], "z": mm["z"], "desc": info[k]["desc"]})
    switches.sort(key=lambda s: s["z"])

    # the generations: each scalar's path and its share of each generation's held-out read
    G = json.load(open(os.path.join(q, "plan", "generations.json")))
    path = collections.OrderedDict()
    for g in G["gens"]:
        ch = [c for c in g["changed"] if not c.startswith(" ")]
        held = g.get("held")
        for c in ch:
            w = c.split()
            if w[0] == "caps" and len(w) >= 5:
                name, a, b = "caps:" + w[1], w[2], w[4]
            elif len(w) >= 4 and w[2] == "->":
                name, a, b = w[0], w[1], w[3]
            else:
                continue
            rec = path.setdefault(name, {"dial": name, "path": [a], "gens": []})
            rec["path"].append(b)
            rec["gens"].append({"run": g["run"], "held": held[0] if held else None, "se": held[1] if held else None, "with": len(ch), "main": (g.get("main") or "")[:16]})
    gens = []
    for name, rec in path.items():
        k = name.split(":")[-1]
        st = SWITCH_STAGE.get(k, "team") if name.startswith("caps:") else info.get(k, {}).get("stage", "team")
        credit = sum(x["held"] / x["with"] for x in rec["gens"] if x["held"] is not None)
        gens.append({"dial": name, "stage": st, "path": rec["path"], "moves": len(rec["gens"]), "credit": round(credit, 2), "desc": info.get(k, {}).get("desc", ""),
                     "alone": [x for x in rec["gens"] if x["with"] == 1 and x["held"] is not None]})
    gens.sort(key=lambda r: -r["credit"])
    moved_at = G["moves"][-1]["at"] if G.get("moves") else ""

    # ore_reach by value band on today's brain, and the seeds spent on it
    bands = []
    for lo, hi, lab in [(0, 14.95, "10 to 15"), (14.95, 19.95, "15 to 20"), (19.95, 20.05, "20"), (20.05, 30, "20 to 30"), (40.05, 1e9, "over 40")]:
        xs = [x for x in cur if "ore_reach" in x["moved"] and lo <= x["moved"]["ore_reach"][0] < hi]
        if xs:
            o = pooled(xs)
            o["band"] = lab
            bands.append(o)
    alone = [x for x in cur if "ore_reach" not in x["moved"]]
    hitch = {}
    for k in ("forest_need", "confirm_turret", "ping_warn_reach"):
        w_ = [x for x in cur if k in x["moved"] and "ore_reach" in x["moved"] and x["moved"]["ore_reach"][0] < 40]
        wo = [x for x in cur if k in x["moved"] and "ore_reach" not in x["moved"]]
        if w_ and wo:
            hitch[k] = {"with": pooled(w_), "without": pooled(wo)}

    # the logs: candidates since main moved, the guard's verdicts at main, the other flags
    fl = flags_since(q, moved_at[:13])
    st = json.load(open(os.path.join(q, "plan", "state.json")))
    guard = {k.split("/")[-1]: v for k, v in (st.get("guard") or {}).get("reads", {}).items() if v.get("commit") == main}
    firsts = {x["jid"]: x for x in reads if x["kind"] == "w"}
    cands = []
    for f in fl:
        mm = re.match(r"^(w\d+) passed both held-out reads \(([^)]*)\)", f.get("text", ""))
        if f["kind"] != "candidate" or not mm:
            continue
        j = mm.group(1)
        gv = guard.get(j, {})
        fam = next((x["text"] for x in fl if x["kind"] == "families" and j in x["text"]), "")
        noise = next((x["text"] for x in fl if x["kind"] == "noise" and j in x["text"]), "")
        cands.append({"trial": j, "t": f["t"], "held": [float(h) for h in mm.group(2).split(",") if h.strip()],
                      "moves": {k: v[0] for k, v in firsts[j]["moved"].items()} if j in firsts else {},
                      "guard": gv.get("verdict") or ("refused by its families" if fam else ("waits: under 0.25 a seat" if noise else "not read")), "under": gv.get("under", [])})
    logs = [{"t": f["t"], "kind": f["kind"], "text": f["text"]} for f in fl if f["kind"] in ("promote", "line", "rating", "far", "families", "noise", "resolve")]

    g17_path = "scenarios/gauntlet/g17-the-chain-to-the-city.toml"
    g17 = g17_geometry(run("git", "-C", tc, "show", "origin/main:" + g17_path))
    g17["file"] = g17_path

    n = {"censuses": len(rows), "moved_reads": len(reads), "cur_reads": len(cur), "cur_seeds": sum(x["n"] for x in cur),
         "ore_seeds": sum(x["n"] for x in cur if "ore_reach" in x["moved"]), "first": first_meta, "re": re_meta,
         "single_cur": sum(1 for x in cur if len(x["moved"]) == 1), "four_cur": sum(1 for x in cur if len(x["moved"]) >= 4),
         "alone_pool": pooled(alone), "move_z": mz, "days": [min(x["day"] for x in cur), max(x["day"] for x in cur)], "gens": len(G["gens"])}
    gpu = gather_gpu(q, p)
    print("read %d censuses, %d on today's brain, fitted, and %d island segments, in %.0f s" % (len(rows), len(cur), sum(len(v) for v in gpu["segs"].values()), time.time() - t), file=sys.stderr)
    return {"at": time.strftime("%Y-%m-%dT%H:%M"), "main": main, "moved_at": moved_at, "n": n, "dials": dials, "switches": switches,
            "gens": gens, "bands": bands, "hitch": hitch, "rating": G.get("rating", [])[-3:], "cands": cands, "logs": logs, "g17": g17, "gpu": gpu,
            "stages": [{"key": s[0], "name": s[1], "what": s[2], "slot": s[3], "families": s[4]} for s in STAGES]}


# ---- the drawing --------------------------------------------------------------------------------

def e(s):
    return html.escape(str(s), quote=True)


def num(v):
    if v is None:
        return "–"
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    a = abs(v)
    s = "%.0f" % v if a >= 100 else "%.1f" % v if a >= 10 else "%.2f" % v if a >= 1 else "%.3f" % v if a >= 0.1 else "0" if a == 0 else "%.4f" % v
    return s.rstrip("0").rstrip(".") if "." in s else s


def sg(v, p=2):
    return ("%+." + str(p) + "f") % v if v is not None else "–"


STYLE = """<style>
.wsc { --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100; --s5: #e87ba4; --s6: #008300; --s7: #6250d6; --s8: #e34948;
  --pos: #2a78d6; --neg: #e34948; --good: #0ca30c; --good-ink: #006300; --warn: #9a5b00; --water: #b9d3ea; --grass: #eef0dc; --road: #a89f8c;
  margin: 1.2em 0 .5em; font-family: var(--cond); }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .wsc { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #d55181; --s6: #0ca30c; --s7: #9085e9; --s8: #e66767;
  --pos: #3987e5; --neg: #e66767; --good-ink: #7ad67a; --warn: #f0a640; --water: #1c3247; --grass: #1d241a; --road: #5d5749; } }
:root[data-theme="dark"] .wsc { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #d55181; --s6: #0ca30c; --s7: #9085e9; --s8: #e66767;
  --pos: #3987e5; --neg: #e66767; --good-ink: #7ad67a; --warn: #f0a640; --water: #1c3247; --grass: #1d241a; --road: #5d5749; }
.wsc .scroll { overflow-x: auto; max-width: 100%; }
.wsc svg { display: block; width: 100%; height: auto; }
.wsc svg.wide { min-width: 860px; }
.wsc svg.dots { min-width: 720px; }
.wsc text { font-family: var(--cond); fill: var(--ink); font-size: 12px; }
.wsc .mono, .wsc text.mono, .wsc tspan.mono { font-family: var(--mono); }
.wsc .nb { fill: var(--tile); stroke-width: 1.5; }
.wsc .nb.census { stroke: var(--line); }
.wsc .hi .nb { stroke-width: 3; }
.wsc .nt { font-weight: 700; font-size: 13px; letter-spacing: .08em; }
.wsc .nw, .wsc .lab, .wsc .tick, .wsc .rs, .wsc .dim { fill: var(--dim); }
.wsc .nw { font-size: 11.5px; } .wsc .lab { font-size: 11.5px; } .wsc .tick { font-size: 11px; } .wsc .rs { font-size: 11px; font-family: var(--mono); }
.wsc .nl { font-size: 12.5px; } .wsc .nl tspan.mono { font-size: 12px; } .wsc .warnl { fill: var(--warn); font-weight: 600; }
.wsc .gv { font-family: var(--mono); font-weight: 600; }
.wsc .arr, .wsc .loop { stroke: var(--dim); stroke-width: 1.5; fill: none; } .wsc .loop { stroke-dasharray: 4 4; }
.wsc .ahm { fill: var(--dim); }
.wsc .grid { stroke: var(--line); stroke-width: 1; } .wsc .zero { stroke: var(--dim); stroke-width: 1.5; } .wsc .sep { stroke: var(--line); stroke-dasharray: 3 3; }
.wsc .rl { font-family: var(--mono); font-size: 12px; }
.wsc .whisk { stroke-width: 2; stroke-linecap: round; opacity: .55; }
.wsc .ringed { stroke: var(--tile); stroke-width: 2; } .wsc .hollow { fill: var(--tile); stroke-width: 2.5; }
.wsc .hit { fill: transparent; } .wsc .mk:hover .whisk { opacity: 1; }
.wsc .legend { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: var(--step--1); margin: 0 0 8px; }
.wsc .chip { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.wsc .sw { width: 11px; height: 11px; border-radius: 3px; display: inline-block; flex: none; }
.wsc .c1 { background: var(--s1); } .wsc .c2 { background: var(--s2); } .wsc .c3 { background: var(--s3); } .wsc .c4 { background: var(--s4); }
.wsc .c5 { background: var(--s5); } .wsc .c6 { background: var(--s6); } .wsc .c7 { background: var(--s7); } .wsc .c8 { background: var(--s8); }
.wsc table { border-collapse: separate; border-spacing: 0; width: 100%; font-size: var(--step--1); line-height: 1.4; min-width: 640px; }
.wsc table.w { min-width: 860px; }
.wsc th { font-family: var(--cond); font-weight: 600; text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: bottom; }
.wsc td { padding: 7px 10px; border-bottom: 1px solid var(--rule); vertical-align: top; font-variant-numeric: tabular-nums; }
.wsc td:first-child { font-weight: 400; }
.wsc td.r, .wsc th.r { text-align: right; }
.wsc td.g { font-family: var(--mono); white-space: nowrap; border-left: 2px solid var(--base); }
.wsc .pm, .wsc .sub { color: var(--dim); }
.wsc .sub { display: block; font-family: var(--cond); font-size: .92em; }
.wsc .name { font-family: var(--mono); font-weight: 600; }
.wsc .p3 { background: color-mix(in srgb, var(--pos) 52%, var(--tile)); } .wsc .p2 { background: color-mix(in srgb, var(--pos) 28%, var(--tile)); }
.wsc .p1 { background: color-mix(in srgb, var(--pos) 13%, var(--tile)); } .wsc .t0 { background: var(--tile); }
.wsc .n1 { background: color-mix(in srgb, var(--neg) 13%, var(--tile)); } .wsc .n2 { background: color-mix(in srgb, var(--neg) 28%, var(--tile)); }
.wsc .n3 { background: color-mix(in srgb, var(--neg) 52%, var(--tile)); }
.wsc .p3 .pm, .wsc .p3 .sub, .wsc .n3 .pm, .wsc .n3 .sub { color: var(--ink); opacity: .75; }
.wsc tr.v-move td:not(.g) { background: color-mix(in srgb, var(--good) 12%, var(--tile)); }
.wsc .pill { display: inline-flex; align-items: center; gap: 5px; padding: 1px 9px; border-radius: 999px; font-size: .92em; font-weight: 600; white-space: nowrap; border: 1px solid var(--line); background: var(--tile); }
.wsc .pill svg { width: 11px; height: 11px; stroke: var(--good); stroke-width: 2.2; fill: none; display: inline; }
.wsc .pill.good { border-color: var(--good); color: var(--good-ink); }
.wsc .pill.probe { border-style: dashed; }
.wsc .pill.quiet { color: var(--dim); border-color: transparent; background: color-mix(in srgb, var(--line) 35%, var(--tile)); }
.wsc .path { font-family: var(--mono); font-size: .95em; } .wsc .arrow { color: var(--dim); padding: 0 3px; }
.wsc .grass { fill: var(--grass); } .wsc .water { fill: var(--water); } .wsc .road { stroke: var(--road); stroke-width: 7; stroke-linecap: round; }
.wsc .reach40 { fill: none; stroke: var(--dim); stroke-width: 1.5; stroke-dasharray: 6 5; }
.wsc .reach20 { fill: color-mix(in srgb, var(--s6) 12%, transparent); stroke: var(--s6); stroke-width: 2; }
.wsc .depot { fill: var(--tile); stroke: var(--ink); stroke-width: 1.5; } .wsc .smelter { fill: var(--dim); }
.wsc .deposit { fill: var(--s4); stroke: var(--ink); stroke-width: 1; } .wsc .tank { fill: var(--ink); }
.wsc .glab { font-size: 11.5px; } .wsc .strong { font-weight: 600; } .wsc .dim2 { stroke: var(--ink); stroke-width: 1.2; }
.wsc .key { display: flex; flex-wrap: wrap; gap: 4px 18px; font-size: var(--step--1); color: var(--dim); margin: 0 0 6px; }
.wsc .key svg { display: inline; width: 16px; height: 12px; vertical-align: middle; }
@media (prefers-reduced-motion: no-preference) { .wsc .mk circle { transition: r .12s; } .wsc .mk:hover circle { r: 6.5; } }
</style>"""


def tint(b, z):
    if b is None or abs(z) < 1.0:
        return "t0"
    if b >= 0.25:
        return "p3"
    if b >= 0.08:
        return "p2"
    if b > 0:
        return "p1"
    if b <= -0.5:
        return "n3"
    if b <= -0.15:
        return "n2"
    return "n1"


def chip(stage):
    return '<span class="chip"><i class="sw c%d"></i>%s</span>' % (SLOT[stage], e(SNAME[stage]))


def legend():
    return '<div class="legend">%s</div>' % "".join(chip(s[0]) for s in STAGES)


def stage_best(D, stage):
    good = []
    for d in D["dials"]:
        if d["stage"] != stage:
            continue
        for way, m in (("÷2", d["down"]), ("×2", d["up"])):
            if m and m["b"] > 0 and m["z"] >= SIGNAL_Z:
                good.append((m["b"], d["dial"], way, m))
    good.sort(reverse=True)
    return good, sum(1 for d in D["dials"] if d["stage"] == stage and d["verdict"] in ("peak", "lower", "raise"))


ARROW = '<defs><marker id="%s" viewBox="0 0 10 10" refX="%d" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ahm"/></marker></defs>'


def fig_stages(D):
    W, H, NW = 1040, 372, 152
    xs = [16 + i * (NW + 18) for i in range(6)]
    y0, h0, y1, h1 = 54, 112, 226, 128
    b = []

    def node(x, y, w, h, key, name, what, lines, hi=False):
        o = ['<g class="%s">' % ("hi" if hi else "")]
        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" class="nb" style="stroke:var(--s%d)"/>' % (x, y, w, h, SLOT[key]))
        o.append('<rect x="%d" y="%d" width="%d" height="6" rx="3" style="fill:var(--s%d)"/>' % (x, y, w, SLOT[key]))
        o.append('<text x="%d" y="%d" class="nt">%s</text><text x="%d" y="%d" class="nw">%s</text>' % (x + 12, y + 26, e(name.upper()), x + 12, y + 43, e(what)))
        for i, (t, cls) in enumerate(lines):
            o.append('<text x="%d" y="%d" class="%s">%s</text>' % (x + 12, y + 66 + 17 * i, cls, t))
        return "".join(o) + "</g>"

    def top_lines(key):
        good, bad = stage_best(D, key)
        out = []
        if good:
            gb, dial, way, m = good[0]
            out = [('<tspan class="mono">%s %s</tspan>' % (e(dial), way), "nl"), ('<tspan class="gv">%s</tspan> a seat, z %.1f' % (sg(gb), m["z"]), "nl")]
        else:
            out = [("none wins when moved", "nl dim")]
        if bad:
            out.append(("%d lose when moved" % bad, "nl dim"))
        return out

    b.append('<path d="M %d %d C %d 6, %d 6, %d %d" class="loop" marker-end="url(#wa)"/>' % (xs[5] + 76, y0, xs[5] + 40, xs[0] + 110, xs[0] + 76, y0))
    b.append('<text x="%d" y="42" class="lab" text-anchor="middle">each think, each tank</text>' % (W // 2))
    for i, s in enumerate([s for s in STAGES if s[0] not in ("build", "team")]):
        b.append(node(xs[i], y0, NW, h0, s[0], s[1], s[2], top_lines(s[0])))
        if i < 5:
            b.append('<line x1="%d" y1="%d" x2="%d" y2="%d" class="arr" marker-end="url(#wa)"/>' % (xs[i] + NW + 1, y0 + h0 // 2, xs[i + 1] - 3, y0 + h0 // 2))
    good, bad = stage_best(D, "team")
    tl = [('<tspan class="mono">%s %s</tspan> <tspan class="gv">%s</tspan>' % (e(x[1]), x[2], sg(x[0])), "nl") for x in good[:3]] or [("none wins when moved", "nl dim")]
    b.append(node(16, y1, 300, h1, "team", "Talk", "pings, roles, brains, patches", tl))
    good, bad = stage_best(D, "build")
    ore = next((x for x in good if x[1] == "ore_reach"), None)
    bl = [('<tspan class="mono">ore_reach ÷2</tspan> <tspan class="gv">%s a seat, z %.0f</tspan>' % (sg(ore[0]), ore[3]["z"]), "nl")] if ore else []
    bl += [('<tspan class="mono">%s %s</tspan> <tspan class="gv">%s</tspan>' % (e(x[1]), x[2], sg(x[0])), "nl") for x in good if x[1] != "ore_reach"][:1]
    if ore:
        bl.append(("held by gauntlet G17 since 16 November", "nl warnl"))
    b.append(node(332, y1, 340, h1, "build", "Build and supply", "ore and oil runs, castle, roads, crews", bl, hi=bool(ore)))
    b.append('<rect x="688" y="%d" width="336" height="%d" rx="6" class="nb census"/>' % (y1, h1))
    b.append('<text x="700" y="%d" class="nt">THE CENSUS</text><text x="700" y="%d" class="nw">what every gain here is</text>' % (y1 + 26, y1 + 43))
    for i, t in enumerate(["13 maps, 150 seeds a first read, 900 s games", "the trial team's score a seat", "less the same seeds on today's defaults"]):
        b.append('<text x="700" y="%d" class="nl">%s</text>' % (y1 + 66 + 17 * i, e(t)))
    b.append('<path d="M 86 %d V %d" class="arr" marker-end="url(#wa)"/><text x="94" y="%d" class="lab">pings: calls, warnings</text>' % (y1, y0 + h0 + 3, y0 + h0 + 34))
    b.append('<path d="M %d %d V %d H 500 V %d" class="arr" marker-end="url(#wa)"/>' % (xs[1] + 76, y0 + h0, y0 + h0 + 22, y1 - 3))
    b.append('<text x="%d" y="%d" class="lab">Economy, Fortify, Connect send the crews</text>' % (xs[1] + 86, y0 + h0 + 17))
    b.append('<path d="M %d %d V %d" class="arr" marker-end="url(#wa)"/>' % (xs[5] + 76, y0 + h0, y1 - 3))
    b.append('<text x="%d" y="%d" class="lab" text-anchor="end">the score at the end</text>' % (xs[5] + 68, y0 + h0 + 40))
    b.append('<line x1="673" y1="%d" x2="685" y2="%d" class="arr" marker-end="url(#wa)"/>' % (y1 + h1 // 2, y1 + h1 // 2))
    svg = '<svg class="wide" viewBox="0 0 %d %d" role="img" aria-label="The scripted brain\'s scalars in eight stages of a tank\'s think, each with its best move on today\'s brain">%s%s</svg>' % (W, H, ARROW % ("wa", 9), "".join(b))
    return STYLE + '<div class="wsc">%s<div class="scroll">%s</div></div>' % (legend(), svg)


def fig_dots(D):
    rows = [d for d in D["dials"] if d["verdict"] != "small"]
    lo = math.floor(min(min(m["b"] - 2 * m["se"] for m in (d["down"], d["up"]) if m) for d in rows) * 4) / 4
    hi = math.ceil(max(max(m["b"] + 2 * m["se"] for m in (d["down"], d["up"]) if m) for d in rows) * 4) / 4
    L, R, T, RH, W = 186, 24, 34, 24, 880
    H = T + RH * len(rows) + 40
    pw = W - L - R
    sx = lambda v: L + (v - lo) / (hi - lo) * pw
    b = ['<text x="18" y="18" class="lab">scalar</text><text x="%d" y="18" class="lab" text-anchor="end">today</text>' % (L - 10)]
    t = lo
    while t <= hi + 1e-9:
        b.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="%s"/>' % (sx(t), T - 6, sx(t), H - 34, "zero" if abs(t) < 1e-9 else "grid"))
        b.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (sx(t), H - 18, "0" if abs(t) < 1e-9 else "%+.2f" % t))
        t += 0.25
    b.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">gain a seat for one step, halved or doubled, on today\'s brain</text>' % (L + pw / 2, H - 2))
    b.append('<text x="%.1f" y="18" class="lab" text-anchor="end">← losing</text><text x="%.1f" y="18" class="lab">winning →</text>' % (sx(0) - 8, sx(0) + 8))
    prev = None
    for i, d in enumerate(rows):
        y = T + RH * i + RH / 2
        if prev in ("move", "probe") and d["verdict"] not in ("move", "probe"):
            b.append('<line x1="8" y1="%.1f" x2="%d" y2="%.1f" class="sep"/>' % (y - RH / 2, W - R, y - RH / 2))
        prev = d["verdict"]
        s = SLOT[d["stage"]]
        b.append('<rect x="8" y="%.1f" width="4" height="14" rx="2" style="fill:var(--s%d)"/><text x="18" y="%.1f" class="rl">%s</text>' % (y - 7, s, y + 4, e(d["dial"])))
        b.append('<text x="%d" y="%.1f" class="rs" text-anchor="end">%s</text>' % (L - 10, y + 4, e(num(d["now"]))))
        for way, m, dot in (("halved", d["down"], True), ("doubled", d["up"], False)):
            if not m:
                continue
            x, x1, x2, yy = sx(m["b"]), sx(m["b"] - 2 * m["se"]), sx(m["b"] + 2 * m["se"]), y + (-3.5 if dot else 3.5)
            tip = "%s %s (today %s): %s ± %.2f a seat, z %+.1f · %s" % (d["dial"], way, num(d["now"]), sg(m["b"]), m["se"], m["z"], SNAME[d["stage"]])
            b.append('<g class="mk"><title>%s</title><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="whisk" style="stroke:var(--s%d)"/>' % (e(tip), x1, yy, x2, yy, s))
            b.append(('<circle cx="%.1f" cy="%.1f" r="5" class="ringed" style="fill:var(--s%d)"/>' if dot else '<circle cx="%.1f" cy="%.1f" r="4.2" class="hollow" style="stroke:var(--s%d)"/>') % (x, yy, s))
            b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="12" class="hit"/></g>' % (min(x1, x - 8), yy - 6, max(16, x2 - x1)))
    key = ('<div class="key"><span><svg viewBox="0 0 16 12" aria-hidden="true"><circle cx="8" cy="6" r="5" style="fill:var(--dim)"/></svg> halved</span>'
           '<span><svg viewBox="0 0 16 12" aria-hidden="true"><circle cx="8" cy="6" r="4.2" style="fill:var(--tile);stroke:var(--dim);stroke-width:2.5"/></svg> doubled</span>'
           '<span>the line: ± two standard errors</span><span>hover a mark for its numbers</span></div>')
    svg = '<svg class="dots" viewBox="0 0 %d %d" role="img" aria-label="Gain a seat for halving and doubling each scalar with a signal">%s</svg>' % (W, H, "".join(b))
    return '<div class="wsc">%s%s<div class="scroll">%s</div></div>' % (legend(), key, svg)


def gain_cell(m):
    if not m:
        return '<td class="g t0"><span class="pm">not read</span></td>'
    n = (m["first"] or {}).get("trials", 0) + (m["re"] or {}).get("trials", 0)
    tip = "first reads %s; re-reads %s" % (("%+.2f ± %.2f on %d" % (m["first"]["b"], m["first"]["se"], m["first"]["trials"])) if m["first"] else "none",
                                          ("%+.2f ± %.2f on %d" % (m["re"]["b"], m["re"]["se"], m["re"]["trials"])) if m["re"] else "none")
    return '<td class="g %s" title="%s"><b>%s</b> <span class="pm">± %.2f</span><span class="sub">z %+.1f · %d reads</span></td>' % (tint(m["b"], m["z"]), e(tip), sg(m["b"]), m["se"], m["z"], n)


def verdict(d):
    v = d["verdict"]
    if v == "move":
        return '<span class="pill good"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 6.5l2.5 2.5L10 3.5"/></svg>Move it</span>'
    return {"probe": '<span class="pill probe">Read it alone</span>', "small": '<span class="pill quiet">Too small to matter</span>',
            "peak": '<span class="pill quiet">At its best: both ways lose</span>', "lower": '<span class="pill quiet">Don\'t lower it</span>',
            "raise": '<span class="pill quiet">Don\'t raise it</span>'}[v]


def table_scalars(D):
    o = []
    for d in D["dials"]:
        best = max((x for x in ((d["down"], d["try_down"]), (d["up"], d["try_up"])) if x[0]), key=lambda x: x[0]["b"])
        t = best[1]
        tried = ('<td class="mono">%s <span class="pm">→</span> <b>%s</b><span class="sub">%s ± %.2f over %s seeds</span></td>' % (num(d["now"]), num(t["v"]), sg(t["d"]), t["se"], "{:,}".format(t["seeds"]))
                 if t and d["verdict"] in ("move", "probe", "small") else '<td class="pm">–</td>')
        o.append('<tr class="v-%s"><td>%s</td><td><span class="name" title="%s">%s</span></td><td class="r mono">%s</td>%s%s%s<td>%s</td></tr>' % (
            d["verdict"], chip(d["stage"]), e(d["desc"]), e(d["dial"]), num(d["now"]), gain_cell(d["down"]), gain_cell(d["up"]), tried, verdict(d)))
    head = '<tr><th>Stage</th><th>Scalar</th><th class="r">Today</th><th>Halve it</th><th>Double it</th><th>Most-read value, raw</th><th>Verdict</th></tr>'
    return '<div class="wsc"><div class="scroll"><table class="w"><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (head, "".join(o))


def table_switches(D):
    o = ['<tr><td>%s</td><td><span class="name" title="%s">%s</span></td><td class="mono">%s</td><td class="mono">%s</td><td class="g %s"><b>%s</b> <span class="pm">± %.2f</span><span class="sub">z %+.1f</span></td></tr>' % (
        chip(s["stage"]), e(s["desc"]), e(s["dial"]), e(s["now"]), e(s["set"]), tint(s["b"], s["z"]), sg(s["b"]), s["se"], s["z"]) for s in D["switches"]]
    head = "<tr><th>Stage</th><th>Switch</th><th>Today</th><th>Set to</th><th>Gain a seat</th></tr>"
    return '<div class="wsc"><div class="scroll"><table><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (head, "".join(o))


def table_cands(D):
    o = []
    for c in D["cands"]:
        mv = ", ".join("%s %s" % (k, num(v)) for k, v in sorted(c["moves"].items(), key=lambda kv: kv[0] != "ore_reach"))
        held = ", ".join(sg(h) for h in c["held"])
        if c["guard"] == "under":
            g = '<td class="n2">held: %s</td>' % e("; ".join(c["under"]))
        elif c["guard"] == "holds":
            g = '<td class="p1">passed</td>'
        else:
            g = '<td class="t0">%s</td>' % e(c["guard"])
        o.append('<tr><td class="mono">%s</td><td class="mono">%s</td><td class="mono">%s</td><td class="mono">%s</td>%s</tr>' % (
            e(c["trial"]), e(c["t"][5:16].replace("T", " ")), e(mv), held, g))
    head = "<tr><th>Trial</th><th>Passed</th><th>Its dials</th><th>Held-out reads</th><th>The guard</th></tr>"
    return '<div class="wsc"><div class="scroll"><table class="w"><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (head, "".join(o))


def table_reach(D):
    o = []
    for x in D["bands"]:
        z = x["d"] / x["se"] if x["se"] else 0
        o.append('<tr><td class="mono">%s</td><td class="g %s"><b>%s</b> <span class="pm">± %.2f</span></td><td class="r mono">%d</td><td class="r mono">%s</td></tr>' % (
            e(x["band"]), tint(x["d"], z), sg(x["d"]), x["se"], x["reads"], "{:,}".format(x["seeds"])))
    head = '<tr><th>ore_reach</th><th>Gain a seat, raw</th><th class="r">Reads</th><th class="r">Seeds</th></tr>'
    return '<div class="wsc"><div class="scroll"><table><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (head, "".join(o))


def table_gens(D, top=20):
    o = []
    for r in D["gens"][:top]:
        path = '<span class="arrow">→</span>'.join('<span>%s</span>' % e(num(v) if v not in ("on", "off") else v) for v in r["path"])
        alone = "; ".join("%s %s ± %.2f" % (x["run"], sg(x["held"]), x["se"]) for x in r["alone"]) or '<span class="pm">always with others</span>'
        o.append('<tr><td>%s</td><td><span class="name" title="%s">%s</span></td><td class="path">%s</td><td class="r mono">%d</td><td class="g %s"><b>%s</b></td><td class="mono">%s</td></tr>' % (
            chip(r["stage"]), e(r["desc"] or r["dial"]), e(r["dial"].replace("caps:", "switch ")), path, r["moves"], tint(r["credit"] / 4, 9), sg(r["credit"]), alone))
    head = '<tr><th>Stage</th><th>Scalar</th><th>Path through the generations</th><th class="r">Moves</th><th>Credited</th><th>Moved alone: held read</th></tr>'
    return '<div class="wsc"><div class="scroll"><table class="w"><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (head, "".join(o))


def fig_g17(D):
    g = D["g17"]
    S, ox, oy, W, H = 5.2, 250, 190, 470, 300
    X = lambda t: ox + t * S
    Y = lambda t: oy + t * S
    base, dep, sm, tank = g["base"], g["deposit"], g["smelter"], g["tank"]
    b = ['<clipPath id="g17c"><rect x="0" y="0" width="%d" height="%d"/></clipPath><g clip-path="url(#g17c)">' % (W, H), '<rect width="%d" height="%d" class="grass"/>' % (W, H)]
    if g.get("water"):
        (x0, x1), _ = g["water"]
        b.append('<rect x="%.1f" y="0" width="%.1f" height="%d" class="water"/>' % (X(x0), (x1 - x0) * S, H))
    if g.get("road"):
        (rx, _), (ry0, ry1) = g["road"]
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="road"/>' % (X(rx), Y(ry0), X(rx), Y(ry1)))
    b.append('<circle cx="%.1f" cy="%.1f" r="%.1f" class="reach40"/><circle cx="%.1f" cy="%.1f" r="%.1f" class="reach20"/></g>' % (X(base[0]), Y(base[1]), 40 * S, X(base[0]), Y(base[1]), 20 * S))
    b.append('<text x="%.1f" y="%.1f" class="glab strong" text-anchor="middle">ore_reach 20</text>' % (X(base[0] + 8), Y(base[1] + 16)))
    b.append('<text x="%d" y="%.1f" class="glab" text-anchor="end">ore_reach 40, today</text>' % (W - 8, Y(base[1]) + 48))
    b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="dim2" marker-start="url(#wb)" marker-end="url(#wb)"/>' % (X(base[0]), Y(9), X(dep[0]), Y(9)))
    b.append('<text x="%.1f" y="%.1f" class="glab strong" text-anchor="middle">%s tiles</text>' % (X((base[0] + dep[0]) / 2), Y(9) + 16, num(g["reach_needed"])))
    for d in g["depots"]:
        lab, anchor, dy, dx = ("port: the tank's base", "middle", -12, 0) if d == base else ("city depot", "start", 4, 10)
        b.append('<rect x="%.1f" y="%.1f" width="12" height="12" rx="2" class="depot"/><text x="%.1f" y="%.1f" class="glab" text-anchor="%s">%s</text>' % (X(d[0]) - 6, Y(d[1]) - 6, X(d[0]) + dx, Y(d[1]) + dy, anchor, lab))
    if sm:
        b.append('<rect x="%.1f" y="%.1f" width="12" height="12" rx="2" class="smelter"/><text x="%.1f" y="%.1f" class="glab" text-anchor="middle">smelter</text>' % (X(sm[0]) - 6, Y(sm[1]) - 6, X(sm[0]) + 8, Y(sm[1]) - 12))
    b.append('<path d="M %.1f %.1f l 8 8 l -8 8 l -8 -8 z" class="deposit"/><text x="%.1f" y="%.1f" class="glab strong" text-anchor="middle">ore deposit</text>' % (X(dep[0]), Y(dep[1]) - 8, X(dep[0]), Y(dep[1]) - 14))
    b.append('<circle cx="%.1f" cy="%.1f" r="4" class="tank"/><text x="%.1f" y="%.1f" class="glab" text-anchor="middle">tank</text>' % (X(tank[0]), Y(tank[1]), X(tank[0]), Y(tank[1]) + 18))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Gauntlet G17: the ore deposit lies %s tiles from the tank\'s base, outside a reach of 20">%s%s</svg>' % (W, H, num(g["reach_needed"]), ARROW % ("wb", 5), "".join(b))
    return '<div class="wsc"><div class="scroll" style="max-width:560px">%s</div></div>' % svg


ISLAND_SLOT = {"boburner-cuda": 2, "calber-cuda": 1, "whitewolf-cuda": 3}


def fig_islands(D):
    g = D["gpu"]
    ep = lambda t: time.mktime(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S"))
    pts = [(ep(x["t"]), x["c7"]) for i in g["islands"] for x in g["segs"][i] if x["c7"] is not None]
    t0, t1 = min(p_[0] for p_ in pts), max(p_[0] for p_ in pts)
    W, H, L, R, T, B = 900, 330, 56, 120, 20, 40
    sx = lambda t: L + (t - t0) / (t1 - t0) * (W - L - R)
    sy = lambda v: T + (1 - v / 0.35) * (H - T - B)
    b = []
    for v in (0, 0.1, 0.2, 0.3):
        b.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="grid"/><text x="%d" y="%.1f" class="tick" text-anchor="end">%.1f</text>' % (L, sy(v), W - R, sy(v), L - 8, sy(v) + 4, v))
    day = t0 - (t0 % 86400) + 86400 + time.timezone
    while day < t1:
        b.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="grid"/><text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (
            sx(day), T, sx(day), H - B, sx(day), H - B + 16, time.strftime("%-d %b", time.localtime(day))))
        day += 86400
    fl = g["floors"].get(C7, 0)
    b.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="sep" style="stroke:var(--ink)"/><text x="%d" y="%.1f" class="lab">C7 floor now %.3f</text>' % (L, sy(fl), W - R, sy(fl), W - R + 6, sy(fl) + 4, fl))
    b.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="sep"/><text x="%d" y="%.1f" class="lab">the standing top %.3f</text>' % (L, sy(g["top_c7"]), W - R, sy(g["top_c7"]), W - R + 6, sy(g["top_c7"]) + 4, g["top_c7"]))
    for i in g["islands"]:
        segs = [x for x in g["segs"][i] if x["c7"] is not None]
        xs = [(sx(ep(x["t"])), sy(x["c7"])) for x in segs]
        s_ = ISLAND_SLOT.get(i, 4)
        # A gap of three hours or more (a machine off, a home moved) is left a gap, not drawn as a ramp.
        runs, cur = [], []
        for k, x in enumerate(segs):
            if cur and ep(x["t"]) - ep(segs[k - 1]["t"]) > 3 * 3600:
                runs.append(cur)
                cur = []
            cur.append(xs[k])
        runs.append(cur)
        for r in runs:
            b.append('<polyline points="%s" fill="none" style="stroke:var(--s%d);stroke-width:2"/>' % (" ".join("%.1f,%.1f" % p_ for p_ in r), s_))
        b.append('<text x="%d" y="%.1f" class="glab strong" style="fill:var(--s%d)">%s</text>' % (W - R + 6, xs[-1][1] + 4 + (12 if i == "whitewolf-cuda" else 0), s_, e(i.split("-")[0])))
    for k, sw in enumerate(g["sweeps"]):
        x = sx(ep(sw["t"]))
        s_ = ISLAND_SLOT.get(sw["island"], 4)
        tip = "%s %s: the champion stepped %d (a step is 35 to 57), landing %.0f from %s's %s; C7 %.2f before, %.2f after" % (
            sw["island"], sw["t"][:16].replace("T", " "), sw["step"], sw["nearest"]["d"] if sw["nearest"] else -1, (sw["nearest"] or {}).get("island", "?"),
            (sw["nearest"] or {}).get("job", "?"), sw["before_c7"] or 0, sw["after_c7"] or 0)
        b.append('<g><title>%s</title><line x1="%.1f" y1="%d" x2="%.1f" y2="%d" style="stroke:var(--s%d);stroke-width:1.5;stroke-dasharray:2 3"/>' % (e(tip), x, T, x, H - B, s_))
        b.append('<circle cx="%.1f" cy="%d" r="6" style="fill:var(--s%d)" class="ringed"/><text x="%.1f" y="%d" class="glab strong" text-anchor="middle">%d</text></g>' % (x, T + 8, s_, x, T + 30, k + 1))
    b.append('<text x="%d" y="%d" class="tick" text-anchor="middle">each segment\'s champion, its own gauntlet read: the share of C7 runs it passes</text>' % ((L + W - R) // 2, H - 4))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="C7 share of each island\'s champion by segment, with the sweeps marked">%s</svg>' % (W, H, "".join(b))
    return '<div class="wsc"><div class="scroll">%s</div></div>' % svg


def table_islands(D):
    g = D["gpu"]
    o = []
    for i in g["islands"]:
        n = g["now"][i]
        sw = "; ".join("%s ← %s" % (x["t"][5:16].replace("T", " "), (x["nearest"] or {}).get("island", "?").split("-")[0]) for x in g["sweeps"] if x["island"] == i) or "none"
        mig = g["migrants"].get(i, {})
        m = "; ".join(("%s not sent (the game refused its milestones)" % k.split("-")[0]) if v.get("refused") else ("%s ×%d" % (k.split("-")[0], v["copies"])) if v["copies"]
                      else "%s opponent only (%s)" % (k.split("-")[0], ", ".join(x.split(" ")[0] for x in v["held"])) for k, v in sorted(mig.items()))
        c7 = n["c7"] if n["c7"] is not None else 0
        o.append('<tr><td><span class="chip"><i class="sw c%d"></i>%s</span></td><td class="r mono">%s</td><td class="r mono">%d</td><td class="g %s"><b>%.3f</b></td><td class="mono">%s</td><td class="mono">%s</td><td class="mono">%s</td></tr>' % (
            ISLAND_SLOT.get(i, 4), e(i), n["seg_min"] or "–", n["since_lean"], "n3" if c7 < 0.05 else "n1" if c7 < g["floors"].get(C7, 0) else "p2", c7,
            e(", ".join(x.split(" ")[0] for x in n["lost"]) or "none"), e(sw), e(m)))
    head = '<tr><th>Island</th><th class="r">Min a segment</th><th class="r">Since the lean</th><th>C7 now</th><th>Under a floor</th><th>Swept (when ← by)</th><th>Migrants now</th></tr>'
    return '<div class="wsc"><div class="scroll"><table class="w"><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (head, "".join(o))


FIGS = {"fig-stages.html": fig_stages, "fig-dots.html": fig_dots, "fig-g17.html": fig_g17, "table-scalars.html": table_scalars, "table-switches.html": table_switches,
        "table-cands.html": table_cands, "table-reach.html": table_reach, "table-gens.html": table_gens, "fig-islands.html": fig_islands, "table-islands.html": table_islands}


def draw(D, out):
    for name, f in FIGS.items():
        open(os.path.join(out, name), "w").write(f(D))


def main(a):
    if len(a) == 2 and a[0] == "--redraw":
        draw(json.load(open(os.path.join(a[1], "data.json"))), a[1])
        return
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    os.makedirs(a[1], exist_ok=True)
    D = gather(os.path.expanduser(a[0]))
    json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
    draw(D, a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
