#!/usr/bin/env python3
"""placement_fleet.py QUEUE OUT -- every number and figure of *Read for Another Session* (2 December 2026).

Reads the grove queue: the fifteen `placement` runs of the evening (r0346 to r0360), the two censuses read for
the treadcore session (r0361, r0363), the families of the default commits, the jobs each machine finished and
nasser's heat holds since the three machines joined. Runs treadcore's own `scripts/fit-siting.py`, taken from
the commit each read was built on with `git show` (never by checking out ~/code/treadcore, which holds the
live queue), on the three files' site tables of each commit. Writes OUT/data.json and the figures beside it.

    python3 tools/report/placement_fleet.py ~/code/treadcore/build/queue/grove docs/placement-fleet
    python3 tools/report/placement_fleet.py --redraw docs/placement-fleet      the figures again from data.json
    python3 tools/report/placement_fleet.py --morning ~/code/treadcore/build/queue/grove docs/placement-fleet
                                                  the morning of 3 December: OUT/morning.json and fig-alarm.html

THE MORNING (3 December). treadcore's session pushed D1, D2 and D3a to main, each a new game version, and asked
for each commit's families, and for D3a a census. The queue's own families are the read: when main moves under
the line it holds (auto's promotion r0362, not pushed), the planner puts the line back on top of main, and the
families of `defaults@NEW_HEAD` queue themselves. NEW_HEAD and the head before it carry the same weights, so
the two families differ only by what main changed. `morning()` follows each head from main's commit to its
verdict. It is kept apart from `gather()` so the night's numbers (data.json, read at 21:47) stay as written.

A CENSUS'S SEEDS THAT CHANGED NOTHING (`same_seeds`). A census plays each seed three times, the trial's weights
on team 0, 1 and 2 in turn, the other two on the base. Where the trial's weights never change what a tank
does, the three games are one game: every team's line is the same once the "(trial)" mark is taken out. A
seed whose three games are one game read the trial as exactly nothing, and a margin of +0.00 over 55 seeds
of which 54 are that says "not played", not "no effect". The lines compared are only the ones kept per team
(rewards, base, score): the trial team's own lines, the waves and the meter's timings follow the rotation or
the clock, not the game.
"""
import csv
import glob
import html
import importlib.util
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout

TC = os.path.expanduser("~/code/treadcore")
RUNS = ["r%04d" % i for i in range(346, 361)]
CENSUSES = ["r0361", "r0363"]
JOINED = "2026-12-02T16:24"          # jaguaribe, nasser and bosporus added, 16:24 to 16:26
COMMITS = ["dd7bfc4", "7deb243", "f7e7fc6", "f16926d", "f2874f9"]
CHANGE = {"dd7bfc4": "fed; exposure", "7deb243": "guard", "f7e7fc6": "guard graded",
          "f16926d": "the pair planned together", "f2874f9": "greedy again; cover saturates"}
CASES = [("p1-one-gap", 0), ("p2-two-gaps", 0), ("p2-two-gaps", 1), ("p3-two-ways-in", 0)]
CASE_NAME = {("p1-one-gap", 0): "P1", ("p2-two-gaps", 0): "P2 first", ("p2-two-gaps", 1): "P2 second", ("p3-two-ways-in", 0): "P3"}


def load(p, d=None):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return d


def tsv(p):
    with open(p) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def job_of(q, jid):
    for where in ("done", "failed"):
        fs = glob.glob(os.path.join(q, where, "*-%s.json" % jid))
        if fs:
            d = load(fs[0], {})
            d["state"] = where
            return d
    return None


def out_dir(q, jid):
    return os.path.join(q, "results", jid, "fleet", "q-grove", "out", jid)


def fitter(commit):
    """treadcore's fit-siting.py as it stood at COMMIT, loaded as a module from a temporary file."""
    src = subprocess.run(["git", "-C", TC, "show", "%s:scripts/fit-siting.py" % commit], capture_output=True, text=True, check=True).stdout
    d = tempfile.mkdtemp(prefix="fit-siting-")
    p = os.path.join(d, "fit_siting.py")
    open(p, "w").write(src)
    spec = importlib.util.spec_from_file_location("fit_siting_%s" % commit, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, d


def fit_commit(q, commit, jobs):
    """The fit on one commit's three site tables, with the two checks a fit must pass before it is read:
    (a) each row's planner value is the fit's formula at today's weights on the row's own terms, and
    (b) the fit's pick at today's weights is the row the oracle marked planned."""
    m, d = fitter(commit)
    rows = []
    for j in jobs:
        rows += tsv(os.path.join(out_dir(q, j), "placement-sites.tsv"))
    cols = list(rows[0].keys())
    path = os.path.join(d, "sites.tsv")
    with open(path, "w") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    cases = m.read(path)
    keys = sorted(cases)
    fitted, fr = m.fit(cases, keys)
    out = {"commit": commit, "rows": len(rows), "has_guard": "guard" in cols, "cases": {}, "fitted": fitted,
           "fitted_mean": round(fr, 4), "today_mean": round(sum(m.regret(cases[c], m.TODAY) for c in keys) / len(keys), 4), "left_out": {}}
    worst_a = 0.0
    for c in keys:
        sites = cases[c]
        pick = max(range(len(sites)), key=lambda i: (m.value(sites[i][0], m.TODAY), -i))
        planned = [i for i, s in enumerate(sites) if s[2]]
        out["cases"]["%s/%d" % c] = {"today": round(m.regret(sites, m.TODAY), 4), "fitted": round(m.regret(sites, fitted), 4),
                                     "pick_is_planned": bool(planned) and pick == planned[0]}
    for r in rows:
        t = [float(r.get(k) or 0.0) for k in ("cover", "support", "sight", "feed", "exposure", "guard")]
        worst_a = max(worst_a, abs(m.value(t, m.TODAY) - float(r["value"])))
    out["value_check_worst"] = round(worst_a, 5)
    for f in sorted({c[0] for c in keys}):
        train = [c for c in keys if c[0] != f]
        test = [c for c in keys if c[0] == f]
        wf, _ = m.fit(cases, train)
        out["left_out"][f] = {"regret": round(sum(m.regret(cases[c], wf) for c in test) / len(test), 4), "weights": wf}
    return out


def p2_sites(q, jid):
    """P2's sites on one read: each pillbox's planned row, its best measured row, and every site's
    planner value and worth, for the figure."""
    rows = [r for r in tsv(os.path.join(out_dir(q, jid), "placement-sites.tsv")) if r["file"] == "p2-two-gaps"]
    res = {}
    for pb in ("0", "1"):
        rs = [r for r in rows if r["pillbox"] == pb]
        keep = lambda r: {k: (float(r[k]) if k not in ("file", "pillbox", "planned") else r[k]) for k in r if r[k] != ""}
        planned = [keep(r) for r in rs if r["planned"] == "1"][0]
        best = keep(max(rs, key=lambda r: float(r["worth"])))
        res[pb] = {"planned": planned, "best": best, "sites": [[float(r["value"]), float(r["worth"]), float(r["se"]), r["planned"] == "1"] for r in rs]}
    return res


def same_seeds(d):
    seeds = {}
    for f in sorted(glob.glob(os.path.join(d, "g-*.log"))):
        cur = None
        for line in open(f, errors="replace"):
            m = re.match(r"^seed (\S+) on (\S+): trial team \d+(.*)$", line)
            if m:
                cur = [m.group(3)]
                seeds.setdefault((m.group(1), m.group(2)), []).append(cur)
                continue
            if cur is None:
                continue
            if re.match(r"^  (rewards of team \d|base of team \d|team \d)", line):
                cur.append(line.replace(" (trial)", ""))
            elif not line.startswith("  "):
                cur = None
    by_map = {}
    for (seed, mp), games in seeds.items():
        b = by_map.setdefault(mp, {"seeds": 0, "differ": [], "score_differ": []})
        b["seeds"] += 1
        texts = ["".join(g) for g in games]
        if not all(t == texts[0] for t in texts):
            b["differ"].append(seed)
        scores = ["".join(l for l in g[1:] if l.startswith("  team ")) for g in games]
        if not all(s == scores[0] for s in scores):
            b["score_differ"].append(seed)
    return by_map


def census(q, rid):
    jid = rid + "-00"
    j = job_of(q, jid) or {}
    ds = glob.glob(os.path.join(out_dir(q, jid), "*", "pooled.txt"))
    if not ds:
        return {"run": rid, "state": "not back"}
    d = os.path.dirname(ds[0])
    lines = open(ds[0]).read().splitlines()
    maps = []
    every = None
    for l in lines:
        m = re.match(r"^(\S+)\s+([-+][\d.]+) \+/- ([\d.]+) over\s+(\d+) seeds \((.*)\)", l)
        if not m:
            continue
        row = {"map": m.group(1), "d": float(m.group(2)), "se": float(m.group(3)), "seeds": int(m.group(4)), "verdict": m.group(5)}
        if m.group(1) == "every":
            every = row
        else:
            maps.append(row)
    if every is None:
        m = re.match(r"^every map\s+([-+][\d.]+) \+/- ([\d.]+) over\s+(\d+) seeds \((.*)\)", lines[0])
        every = {"map": "every map", "d": float(m.group(1)), "se": float(m.group(2)), "seeds": int(m.group(3)), "verdict": m.group(4)}
    env = {}
    for l in open(os.path.join(d, "run.env")):
        if "=" in l:
            k, v = l.rstrip("\n").split("=", 1)
            env[k] = v.replace("\\,", ",").strip("'")
    run = load(os.path.join(q, "runs", rid + ".json"), {})
    return {"run": rid, "params": run.get("params"), "asked": run.get("asked"), "host": j.get("host"), "seconds": j.get("seconds"),
            "rc": j.get("rc"), "commit": env.get("COMMIT"), "secs": env.get("SECS"), "seeds": env.get("SEEDS"), "map": env.get("MAP"),
            "every": every, "maps": maps, "same": same_seeds(d),
            "trial": open(os.path.join(d, "trial.weights")).read(), "base": open(os.path.join(d, "base.weights")).read()}


# The heads the line took on 2 and 3 December, in order: main's commit under it, and what that commit was.
HEADS = [("57829c9", "D4b: the castle's road pillboxes by the planner", 9),
         ("4ab3f8b", "D1: metal, the forge and the pillbox's mods", 10),
         ("b36cdce", "LR 162's notes (D1 confirmed)", 10),
         ("9a94ee2", "D2: a pillbox's kills, veterancy and the bounty", 11),
         ("9a4cee1", "LR 163's notes (D2 confirmed)", 11),
         ("7b9007a", "D3a: the base calls, the alarm and its answer", 12)]
MORNING_CENSUS = "r0364"


def git(*a):
    return subprocess.run(["git", "-C", TC] + list(a), capture_output=True, text=True).stdout.strip()


def morning(q):
    """The heads the line took on main's commits, each one's prepare jobs and families, and D3a's census."""
    ev = [json.loads(l) for l in open(os.path.join(q, "events.jsonl")) if l.startswith('{"t": "2026-12-02T2') or l.startswith('{"t": "2026-12-03')]
    fam = load(os.path.join(q, "plan", "families.json"), {})
    st = load(os.path.join(q, "plan", "state.json"), {}) or {}
    M = {"read": ev[-1]["t"], "heads": [], "line": (st.get("local_line") or {}), "census": None, "gauntlet": None}
    for head, what, game in HEADS:
        main = git("log", "-1", "--format=%h", head + "^")
        h = {"head": head, "main": main, "what": what, "game": game, "main_at": git("log", "-1", "--format=%cI", main)[:19],
             "subject": git("log", "-1", "--format=%s", main)}
        preps = [x for x in ev if x["event"] == "done" and x.get("job", "").startswith("prep-") and x["job"].endswith("-" + head)]
        h["prep"] = {"n": len(preps), "first": preps[0]["t"] if preps else None, "last": preps[-1]["t"] if preps else None,
                     "seconds": [round(x.get("seconds") or 0, 1) for x in preps]}
        v = fam.get("defaults@" + head) or {}
        jid = v.get("job")
        if not jid:
            for where in ("queue", "running/*"):
                for f in glob.glob(os.path.join(q, where, "*-f[0-9]*.json")):
                    if ("defaults@" + head) in (load(f, {}) or {}).get("title", ""):
                        jid = os.path.basename(f).split("-", 1)[1][:-5]
        h["families"] = {"job": jid, "verdict": v.get("verdict"), "families": v.get("families"),
                         "started": next((x["t"] for x in ev if x["event"] == "started" and x.get("job") == jid), None),
                         "done": next((x["t"] for x in ev if x["event"] == "done" and x.get("job") == jid), None),
                         "host": next((x["host"] for x in ev if x["event"] == "done" and x.get("job") == jid), None),
                         "seconds": next((x.get("seconds") for x in ev if x["event"] == "done" and x.get("job") == jid), None)}
        M["heads"].append(h)
    c = census(q, MORNING_CENSUS)
    c["started"] = next((x["t"] for x in ev if x["event"] == "started" and x.get("job") == MORNING_CENSUS + "-00"), None)
    c["done"] = next((x["t"] for x in ev if x["event"] == "done" and x.get("job") == MORNING_CENSUS + "-00"), None)
    M["census"] = c
    g = (st.get("gauntlet") or {})
    gj = g.get("job")
    if gj:
        f = (glob.glob(os.path.join(q, "queue", "*-%s.json" % gj)) + glob.glob(os.path.join(q, "running", "*", "*-%s.json" % gj)) +
             glob.glob(os.path.join(q, "done", "*-%s.json" % gj)))
        cmd = (load(f[0], {}) or {}).get("cmd", "") if f else ""
        m = re.search(r"C=\S+/c/([0-9a-f]+)", cmd)
        M["gauntlet"] = {"job": gj, "commit": m.group(1) if m else None,
                         "state": "queued" if f and "/queue/" in f[0] else "running" if f and "/running/" in f[0] else "done" if f else "?"}
    return M


def gather(q):
    D = {"queue": q, "read": None, "runs": [], "fits": [], "censuses": [], "families": {}, "machines": {}}
    ev = []
    for l in open(os.path.join(q, "events.jsonl")):
        if l.startswith('{"t": "2026-12-02'):
            ev.append(json.loads(l))
    started = {e["job"]: e["t"] for e in ev if e["event"] == "started"}
    for rid in RUNS:
        run = load(os.path.join(q, "runs", rid + ".json"), {})
        st = load(os.path.join(q, "plan", "runs", rid, "state.json"), {})
        jid = st.get("job", rid + "-placement")
        j = job_of(q, jid) or {}
        res = tsv(os.path.join(out_dir(q, jid), "placement.tsv"))
        D["runs"].append({"run": rid, "job": jid, "asked": run.get("asked"), "params": run.get("params"), "commit": st.get("commit"),
                          "host": j.get("host"), "seconds": j.get("seconds"), "rc": j.get("rc"), "started": started.get(jid),
                          "done": next((e["t"] for e in ev if e["event"] == "done" and e.get("job") == jid), None),
                          "rows": [{k: r[k] for k in ("file", "pillbox", "planned", "planned_se", "best", "best_se", "regret", "planned_rank", "best_in_top3", "sites")} for r in res]})
    for c in COMMITS:
        jobs = [r["job"] for r in D["runs"] if r["commit"] == c]
        if len(jobs) == 3:
            D["fits"].append(fit_commit(q, c, jobs))
    D["p2"] = {"f7e7fc6": p2_sites(q, "r0353-placement")}
    for rid in CENSUSES:
        D["censuses"].append(census(q, rid))
    fam = load(os.path.join(q, "plan", "families.json"), {})
    for c in ("5ce3d54", "70561c4", "57829c9"):
        v = fam.get("defaults@" + c)
        if v:
            D["families"][c] = {"verdict": v.get("verdict"), "job": v.get("job"), "families": v.get("families")}
    done, secs, cool = {}, {}, []
    for e in ev:
        if e["t"] < JOINED:
            continue
        if e["event"] == "done":
            done[e["host"]] = done.get(e["host"], 0) + 1
            secs[e["host"]] = secs.get(e["host"], 0) + (e.get("seconds") or 0)
        if e["event"] == "cooled" and e.get("host") == "nasser":
            cool.append(e["minutes"])
    D["machines"] = {"since": JOINED, "until": ev[-1]["t"], "done": done, "hours": {h: round(s / 3600, 2) for h, s in secs.items()},
                     "added": [{"host": e["host"], "t": e["t"]} for e in ev if e["event"] == "machine added"],
                     "nasser_holds": len(cool), "nasser_held_min": round(sum(cool), 1)}
    r362 = load(os.path.join(q, "plan", "runs", "r0362", "state.json"), {})
    D["r0362"] = {k: r362.get(k) for k in ("status", "candidate", "changed", "evidence", "commit", "approved")}
    D["read"] = ev[-1]["t"]
    return D


# ---------------------------------------------------------------------------------------------------------
# The figures. The house's chart palette, slots 1 to 4 in their fixed order (checked for colour-blind
# separation in both themes); every series is named beside its mark, and every figure has its table.

def e(s):
    return html.escape(str(s), quote=True)


STYLE = """<style>
.plf { --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100; --same: #c9c4b8; --pos: #2a78d6;
  margin: 1.2em 0 .5em; font-family: var(--cond); }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .plf { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --same: #4a463e; } }
:root[data-theme="dark"] .plf { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --same: #4a463e; }
.plf .scroll { overflow-x: auto; max-width: 100%; }
.plf svg { display: block; width: 100%; height: auto; min-width: 640px; }
.plf text { font-family: var(--cond); fill: var(--ink); font-size: 12px; }
.plf .mono { font-family: var(--mono); }
.plf .lab, .plf .tick { fill: var(--dim); } .plf .tick { font-size: 11px; }
.plf .grid { stroke: var(--line); stroke-width: 1; } .plf .zero { stroke: var(--dim); stroke-width: 1.5; }
.plf .ln { fill: none; stroke-width: 2; }
.plf .pt { stroke: var(--tile); stroke-width: 2; }
.plf .bar-same { fill: var(--same); } .plf .bar-diff { fill: var(--s2); }
.plf .site { fill: var(--dim); opacity: .45; } .plf .planned { fill: var(--s1); stroke: var(--tile); stroke-width: 2; }
.plf .best { fill: none; stroke: var(--s2); stroke-width: 2.5; }
.plf .legend { display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: var(--step--1); margin: 0 0 8px; color: var(--dim); }
.plf .chip { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.plf .sw { width: 11px; height: 11px; border-radius: 3px; display: inline-block; }
.plf .hit { fill: transparent; }
.plf .halo { paint-order: stroke; stroke: var(--base); stroke-width: 4px; stroke-linejoin: round; }
.plf g.mk:hover .pt, .plf g.mk:hover .planned { stroke: var(--ink); }
</style>"""


def legend(items):
    return '<div class="legend">%s</div>' % "".join('<span class="chip"><i class="sw" style="background:%s"></i>%s</span>' % (c, e(t)) for c, t in items)


def fig_regret(D):
    """Regret by case across the five commits: one line a case, named at its right end."""
    by = {}
    for r in D["runs"]:
        for row in r["rows"]:
            by[(r["commit"], row["file"], int(row["pillbox"]))] = (float(row["regret"]), r["host"], r["run"])
    L, R, T, B, W, H = 56, 150, 24, 58, 860, 330
    pw, ph = W - L - R, H - T - B
    sx = lambda i: L + pw * i / (len(COMMITS) - 1)
    sy = lambda v: T + ph * (1 - v / 0.4)
    b = []
    for v in (0, 0.1, 0.2, 0.3, 0.4):
        b.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" class="%s"/>' % (L, sy(v), L + pw, sy(v), "zero" if v == 0 else "grid"))
        b.append('<text x="%d" y="%.1f" class="tick" text-anchor="end">%.1f</text>' % (L - 8, sy(v) + 4, v))
    b.append('<text x="%d" y="14" class="lab">regret: (best measured − the planner\'s) / best</text>' % L)
    for i, c in enumerate(COMMITS):
        b.append('<text x="%.1f" y="%d" class="tick mono" text-anchor="middle">%s</text>' % (sx(i), H - B + 20, c))
        b.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%s</text>' % (sx(i), H - B + 36, e(CHANGE[c])))
    ends = []
    for k, case in enumerate(CASES):
        pts = [(i, by[(c,) + case]) for i, c in enumerate(COMMITS) if (c,) + case in by]
        col = "var(--s%d)" % (k + 1)
        b.append('<path class="ln" style="stroke:%s" d="%s"/>' % (col, " ".join(("M" if n == 0 else "L") + "%.1f %.1f" % (sx(i), sy(v[0])) for n, (i, v) in enumerate(pts))))
        for i, (v, host, rid) in pts:
            tip = "%s on %s: regret %.3f (%s, %s)" % (CASE_NAME[case], COMMITS[i], v, rid, host)
            b.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="5" class="pt" style="fill:%s"/><rect x="%.1f" y="%.1f" width="18" height="18" class="hit"/></g>'
                     % (e(tip), sx(i), sy(v), col, sx(i) - 9, sy(v) - 9))
        ends.append([sy(pts[-1][1][0]), CASE_NAME[case], pts[-1][1][0]])
    ends.sort()
    for n in range(1, len(ends)):
        ends[n][0] = max(ends[n][0], ends[n - 1][0] + 15)
    for y, name, v in ends:
        b.append('<text x="%.1f" y="%.1f">%s <tspan class="mono">%.3f</tspan></text>' % (L + pw + 14, y + 4, e(name), v))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Placement regret of each case across the five commits">%s</svg>' % (W, H, "".join(b))
    return '<div class="plf">%s%s<div class="scroll">%s</div></div>' % (STYLE, legend([("var(--s%d)" % (k + 1), CASE_NAME[c]) for k, c in enumerate(CASES)]), svg)


def fig_p2(D):
    """P2 on f7e7fc6, each pillbox a panel: every site the oracle measured, the planner's value across,
    the measured worth up; the planner's pick filled, the best measured ringed."""
    P = D["p2"]["f7e7fc6"]
    W, H, gap = 860, 350, 40
    pw = (W - 60 - gap - 20) / 2
    T, B = 30, 50
    ph = H - T - B
    allv = [s[0] for p in P.values() for s in p["sites"]]
    vmin, vmax = min(allv), max(allv)
    vmin, vmax = vmin - 0.03 * (vmax - vmin), vmax + 0.03 * (vmax - vmin)
    wmax = 4.0
    b = []
    for k, pb in enumerate(("0", "1")):
        x0 = 60 + k * (pw + gap)
        sx = lambda v: x0 + pw * (v - vmin) / (vmax - vmin)
        sy = lambda w: T + ph * (1 - w / wmax)
        for w in (0, 1, 2, 3, 4):
            b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="%s"/>' % (x0, sy(w), x0 + pw, sy(w), "zero" if w == 0 else "grid"))
            if k == 0:
                b.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="end">%d</text>' % (x0 - 8, sy(w) + 4, w))
        b.append('<text x="%.1f" y="%d" class="lab">P2, the %s pillbox</text>' % (x0, T - 12, "first" if pb == "0" else "second"))
        t = math.ceil(vmin * 4) / 4
        while t <= vmax:
            b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="grid"/>' % (sx(t), sy(0), sx(t), sy(0) + 5))
            b.append('<text x="%.1f" y="%.1f" class="tick" text-anchor="middle">%.2f</text>' % (sx(t), sy(0) + 18, t))
            t += 0.25
        b.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">the planner\'s value at today\'s weights →</text>' % (x0 + pw / 2, H - 6))
        for v, w, se, planned in P[pb]["sites"]:
            if not planned:
                b.append('<circle cx="%.1f" cy="%.1f" r="3.2" class="site"/>' % (sx(v), sy(w)))
        pl, be = P[pb]["planned"], P[pb]["best"]
        for row, cls, name in ((pl, "planned", "the planner's pick"), (be, "best", "the best measured")):
            tip = "%s (%g, %g): value %.3f, worth %.3f ± %.3f; cover %.3f, exposure %.3f, guard %s" % (
                name, row["x"], row["y"], row["value"], row["worth"], row["se"], row["cover"], row["exposure"], row.get("guard", "–"))
            b.append('<g class="mk"><title>%s</title><circle cx="%.1f" cy="%.1f" r="%s" class="%s"/><rect x="%.1f" y="%.1f" width="20" height="20" class="hit"/></g>'
                     % (e(tip), sx(row["value"]), sy(row["worth"]), "6" if cls == "planned" else "8", cls, sx(row["value"]) - 10, sy(row["worth"]) - 10))
        b.append('<text x="%.1f" y="%.1f" class="tick halo" text-anchor="end">pick %.2f</text>' % (sx(pl["value"]) - 2, sy(pl["worth"]) + 20, pl["worth"]))
        b.append('<text x="%.1f" y="%.1f" class="tick halo">best %.2f</text>' % (sx(be["value"]) + 12, sy(be["worth"]) + 4, be["worth"]))
    b.append('<text x="10" y="%d" class="lab" transform="rotate(-90 14 %d)">measured worth, kill-equivalents</text>' % (T + ph / 2 + 70, T + ph / 2 + 70))
    key = legend([("var(--s1)", "the planner's pick (filled)"), ("var(--s2)", "the best measured (ring)"), ("var(--dim)", "every other site measured")])
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="P2 sites: planner value against measured worth">%s</svg>' % (W, H, "".join(b))
    return '<div class="plf">%s%s<div class="scroll">%s</div></div>' % (STYLE, key, svg)


def fig_census(D):
    """Each census's seeds by map: those whose three games are one game, and those the trial changed."""
    rows = []
    for c in D["censuses"]:
        if "same" not in c:
            continue
        for mp, s in sorted(c["same"].items()):
            rows.append((c["run"], mp, s["seeds"], len(s["differ"]), len(s["score_differ"])))
    L, R, T, RH, W = 230, 120, 20, 22, 860
    H = T + RH * len(rows) + 50
    mx = max(r[2] for r in rows)
    pw = W - L - R
    sx = lambda n: pw * n / mx
    b = []
    prev = None
    for i, (rid, mp, n, nd, ns) in enumerate(rows):
        y = T + RH * i + 20
        if rid != prev:
            b.append('<text x="10" y="%.1f" class="lab mono">%s</text>' % (y + 12, rid))
            if prev:
                b.append('<line x1="8" y1="%.1f" x2="%d" y2="%.1f" class="grid"/>' % (y - 2, W - 8, y - 2))
            prev = rid
        b.append('<text x="%d" y="%.1f" text-anchor="end">%s</text>' % (L - 10, y + 12, e(mp)))
        tip = "%s, %s: %d seeds, %d whose games differ (%d in the scores)" % (rid, mp, n, nd, ns)
        b.append('<g class="mk"><title>%s</title>' % e(tip))
        b.append('<rect x="%d" y="%.1f" width="%.1f" height="15" rx="3" class="bar-same"/>' % (L, y, max(0, sx(n - nd) - (2 if nd else 0))))
        if nd:
            b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="15" rx="3" class="bar-diff"/>' % (L + sx(n - nd), y, sx(nd)))
        word = "" if not nd else " differ" if ns == nd else " differ, %d in the score" % ns
        b.append('</g><text x="%.1f" y="%.1f" class="tick">%d of %d%s</text>' % (L + sx(n) + 8, y + 12, nd, n, word))
    b.append('<text x="%d" y="%d" class="tick">seeds of each map; a seed is three games, the trial on each team in turn</text>' % (L, H - 10))
    key = legend([("var(--same)", "the three games one game: the trial changed nothing"), ("var(--s2)", "the trial changed the game")])
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Census seeds whose games the trial changed, by map">%s</svg>' % (W, H, "".join(b))
    return '<div class="plf">%s%s<div class="scroll">%s</div></div>' % (STYLE, key, svg)


def fig_alarm(M):
    """D3a's census by map: the margin of answer_base = 0 less the defaults, a dot, and two standard errors
    each side, a line; every map at the top. Beside each, the seeds the alarm changed."""
    c = M["census"]
    same = c.get("same") or {}
    rows = [("every map", c["every"]["d"], c["every"]["se"], c["every"]["seeds"], sum(len(v["score_differ"]) for v in same.values()))]
    rows += [(m["map"], m["d"], m["se"], m["seeds"], len((same.get(m["map"]) or {}).get("score_differ", [])))
             for m in sorted(c["maps"], key=lambda m: -m["d"])]
    L, R, T, RH, W = 150, 250, 54, 24, 860
    H = T + RH * len(rows) + 46
    lo, hi = -20, 25
    pw = W - L - R
    sx = lambda v: L + pw * (v - lo) / (hi - lo)
    b = []
    for v in range(lo, hi + 1, 5):
        b.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" class="%s"/>' % (sx(v), T - 6, sx(v), T + RH * len(rows) + 4, "zero" if v == 0 else "grid"))
        b.append('<text x="%.1f" y="%d" class="tick" text-anchor="middle">%+d</text>' % (sx(v), T + RH * len(rows) + 20, v) if v else
                 '<text x="%.1f" y="%d" class="tick" text-anchor="middle">0</text>' % (sx(v), T + RH * len(rows) + 20))
    b.append('<text x="%d" y="14" class="lab">answer_base = 0 less the defaults, points a game; the line is two standard errors each side</text>' % L)
    b.append('<text x="%.1f" y="%d" class="tick" text-anchor="end">the alarm helps ←</text>' % (sx(0) - 6, T - 16))
    b.append('<text x="%.1f" y="%d" class="tick">→ the alarm hurts</text>' % (sx(0) + 6, T - 16))
    for i, (mp, d, se, n, nd) in enumerate(rows):
        y = T + RH * i + 12
        top = i == 0
        if i == 1:
            b.append('<line x1="8" y1="%.1f" x2="%d" y2="%.1f" class="grid"/>' % (y - 12, W - 8, y - 12))
        b.append('<text x="%d" y="%.1f" text-anchor="end"%s>%s</text>' % (L - 10, y + 4, ' font-weight="600"' if top else "", e(mp)))
        z = d / se if se else 0
        tip = "%s: %+.2f ± %.2f over %d seeds (%+.2f se); %d of %d seeds changed in the scores" % (mp, d, se, n, z, nd, n)
        x0, x1 = max(lo, d - 2 * se), min(hi, d + 2 * se)
        b.append('<g class="mk"><title>%s</title><rect x="%d" y="%.1f" width="%d" height="%d" class="hit"/>' % (e(tip), L, y - 10, pw, RH))
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" class="ln" style="stroke: var(--s1); stroke-linecap: round"/>' % (sx(x0), y, sx(x1), y))
        b.append('<circle cx="%.1f" cy="%.1f" r="%d" class="pt" style="fill: var(--s1)"/></g>' % (sx(d), y, 6 if top else 5))
        b.append('<text x="%d" y="%.1f" class="tick mono">%+6.2f ± %.2f  %+.1f se</text>' % (W - R + 12, y + 4, d, se, z))
        b.append('<text x="%d" y="%.1f" class="tick">%d of %d</text>' % (W - 54, y + 4, nd, n))
    b.append('<text x="%d" y="%d" class="tick" text-anchor="end">seeds changed</text>' % (W - 8, T - 16))
    b.append('<text x="%d" y="%d" class="tick">%s at %s: 55 seeds of 900 seconds, every map, each seed three games</text>' % (
        L, H - 8, c["run"], c.get("commit")))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Census margin of answer_base = 0 by map, with two standard errors">%s</svg>' % (W, H, "".join(b))
    return '<div class="plf">%s<div class="scroll">%s</div></div>' % (STYLE, svg)


FIGS = {"fig-regret.html": fig_regret, "fig-p2.html": fig_p2, "fig-census.html": fig_census}


def draw(D, out):
    for name, f in FIGS.items():
        open(os.path.join(out, name), "w").write(f(D))


def main(a):
    if len(a) == 2 and a[0] == "--redraw":
        draw(json.load(open(os.path.join(a[1], "data.json"))), a[1])
        mp = os.path.join(a[1], "morning.json")
        if os.path.exists(mp):
            open(os.path.join(a[1], "fig-alarm.html"), "w").write(fig_alarm(json.load(open(mp))))
        return
    if len(a) == 3 and a[0] == "--morning":
        M = morning(os.path.expanduser(a[1]))
        json.dump(M, open(os.path.join(a[2], "morning.json"), "w"), indent=1)
        open(os.path.join(a[2], "fig-alarm.html"), "w").write(fig_alarm(M))
        return
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    os.makedirs(a[1], exist_ok=True)
    with redirect_stdout(io.StringIO()):
        D = gather(os.path.expanduser(a[0]))
    json.dump(D, open(os.path.join(a[1], "data.json"), "w"), indent=1)
    draw(D, a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
