#!/usr/bin/env python3
"""lineage_grove.py QUEUE [treadcore|crucible]  -- the lineage of grove's two older projects, as one document each.

Paul, 26 November: "We want to do all the analysis we do for generation of the grove to be also applied to
Parliament Chess, Crucible, and Treadcore ... Create more descriptive screens showing all types of
visualizations, charts, net graphs, neural net activations and improvements, showing a color chart of
changes." Orrery's Results, Lineage draws any project from ONE SHAPE of document; Parliament Chess writes its
own, and this writes the other two, QUEUE/plan/lineage/treadcore.json and crucible.json:

  gens      every generation, oldest first: what it claimed, the bar, whether it was kept, and why in a sentence
  series    up to six smaller measures, one number a generation (the Timeline's small charts)
  parts     the columns of the colour chart, and  changes  a row a generation: how far each part moved
  net       the layers, and for a generation its activations on one recorded moment, its strongest wires, its norms
  films     every film that tells the project's generations, with the generations each one tells
  open      what the document does not hold, and why

A GENERATION IS NOT THE SAME THING IN THE TWO PROJECTS, and the document says which it is rather than making
them look alike. In treadcore it is a promotion on the line: a trial's dials committed to orrery/accepted
after its held-out read; kept means main has it; an "orphaned" one stood on the line until the proof read the
line as worth less than a generation and the line came back. The brain is dials, so the colour chart is the
signed log2 of each dial's move and the "net" is the dials themselves, each as its distance from main before
the first generation. In crucible it is a milestone a home elected: a net file. The chart is how far each
part of the net moved from the milestone it had to beat, as a share of that part's own norm, and the
activations are a recorded step of that net's own play, taken from the montage that traced it.

NOTHING HERE IS MEASURED AGAIN. Every number is read from a record another tool keeps: the runs and their
states, events.jsonl, the planner's cache of job titles, treadcore's git, the ladders in plan/state.json,
elect.tsv and lineage.tsv, the net cards (netcard.py), the milestones' own bytes, the montages' mind.json,
the footage index. A number no record holds is left out, and `open` says so. Standard library only; both
documents in a few seconds; written to a temporary file and renamed, so the page never reads half of one.
"""
import array
import collections
import csv
import glob
import json
import math
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TC = os.environ.get("LINEAGE_TREADCORE") or os.path.expanduser("~/code/treadcore")
OUTPUT = os.environ.get("ORRERY_OUTPUT") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "output")
WEIGHTS_RS = "source/treadcore-brain/src/weights.rs"
HOMES = ("crucible-world-hybrid", "crucible-world-hybrid-forest", "crucible-world-hybrid-forest-nav")
ACT_MOST = 12          # treadcore: how many moves of main are drawn as a net


# ---- small things ------------------------------------------------------------------------------

def load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(path, doc):
    """Whole or not at all: the page reads this file while the next one is written."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    os.replace(tmp, path)


def ep(s):
    try:
        return time.mktime(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))
    except (TypeError, ValueError):
        return None


def minute(s):
    return s[:16] if s else None


def git(*a, tc=None):
    return subprocess.run(["git", "-C", tc or TC] + list(a), capture_output=True, text=True).stdout


def r3(x):
    return None if x is None else round(float(x), 3)


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def percentile(vals, p):
    v = sorted(vals)
    if not v:
        return None
    k = (len(v) - 1) * p
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def seconds_of(path, cache):
    """A film's length, asked of ffprobe once and remembered beside the documents by its size and time."""
    try:
        st = os.stat(path)
    except OSError:
        return None
    key = [int(st.st_mtime), st.st_size]
    had = cache.get(path)
    if had and had[:2] == key:
        return had[2]
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        secs = round(float(out), 2)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        secs = None
    cache[path] = key + [secs]
    return secs


def events(q):
    """Every job's start, end and seconds, from the keeper's own log: {job: [started, ended, seconds]}."""
    out = {}
    try:
        f = open(os.path.join(q, "events.jsonl"))
    except OSError:
        return out
    with f:
        for line in f:
            if '"started"' in line or '"done"' in line:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                rec = out.setdefault(e.get("job", ""), [None, None, 0.0])
                if e.get("event") == "started":
                    rec[0] = rec[0] or e["t"]
                elif e.get("event") == "done":
                    rec[1] = e["t"]
                    rec[2] += float(e.get("seconds") or 0)
    return out


# ---- treadcore: the line ------------------------------------------------------------------------

def chain_of(i, title=""):
    """Whose a job is: the planner's own rule (Plan.chain_of in tools/plans/treadcore.py), the three cases
    of it that make a trial's chain. A trial's read-ons, held-out reads and their pieces, its gauntlet read
    and its promotion are the trial's."""
    m = re.search(r"(?:read on \d+|held-out read \d+|held-out piece(?: ahead of time:)? \d+ of \d+ of read \d+) of (w\d+)", title)
    if m:
        return m.group(1)
    m = re.search(r"grove/(w\d+)", title) if re.match(r"(gx\d+|r\d+-promote|f\d+)$", i) else None
    if m:
        return m.group(1)
    if re.match(r"w\d+$", i):
        return i
    return None


def table_at(commit, tc=None):
    """The weights! table at a commit: {name: number}, its switches as caps:NAME 1 or 0, and for each name
    its family and whether it is a whole-number choice, both read from the sentence written beside it
    ("posture: worth of ...", "(choice: as_built | line | raid)")."""
    text = git("show", "%s:%s" % (commit, WEIGHTS_RS), tc=tc)
    vals, about = {}, collections.OrderedDict()
    for m in re.finditer(r'^\s*[A-Z][A-Za-z0-9]*\s+"([a-z_0-9]+)"\s+(-?[0-9][0-9.eE+-]*)\s*,\s*"([^"\n]*)', text, re.M):
        name, words = m.group(1), m.group(3)
        vals[name] = float(m.group(2))
        fam = re.sub(r"\s*\(.*$", "", words.split(":", 1)[0]).strip() if ":" in words[:24] else "other"
        about[name] = {"group": fam, "choice": "(choice:" in words, "words": words[:120]}
    for m in re.finditer(r'^\s*[A-Z][A-Z0-9_]*\s+[0-9]+\s+"([a-z_0-9]+)"\s+(true|false)\s*,', text, re.M):
        vals["caps:" + m.group(1)] = 1.0 if m.group(2) == "true" else 0.0
        about["caps:" + m.group(1)] = {"group": "switches", "choice": False, "switch": True, "words": ""}
    return vals, about


def moves_of(lines):
    """A promotion's "changed" lines as moves: [(name, old, new)]. `name 1.0 -> 2.0` is a dial or a choice,
    `caps NAME on -> off` a switch (1 and 0); the indented Tactics::default() echoes say the same again and
    are left out, as the planner's ticker leaves them."""
    out = []
    for l in lines or []:
        if l.startswith(" "):
            continue
        m = re.match(r"^([a-z_][a-z0-9_]*) ([-+0-9.eE]+) -> ([-+0-9.eE]+)$", l.strip())
        if m:
            out.append((m.group(1), float(m.group(2)), float(m.group(3))))
            continue
        m = re.match(r"^caps ([a-z_0-9]+) (on|off) -> (on|off)$", l.strip())
        if m:
            out.append(("caps:" + m.group(1), float(m.group(2) == "on"), float(m.group(3) == "on")))
    return out


def rel_of(old, new, kind):
    """How far a part moved, signed: a dial's log2(new/old), so a doubling is +1 and a halving -1; a switch
    +1 turned on and -1 off; a whole-number choice its step. A dial that leaves or reaches zero has no
    ratio, and is drawn as a switch would be."""
    if kind == "switch":
        return float(new > old) - float(new < old)
    if kind == "choice":
        return new - old
    if old > 0 and new > 0:
        return math.log2(new / old)
    if old == new:
        return 0.0
    if old == 0 or new == 0:
        return 1.0 if new > old else -1.0
    return None


def treadcore(q, tc=None):
    tc = tc or TC
    view = load(os.path.join(q, "plan", "generations.json"), {}) or {}
    ev = events(q)
    titles = load(os.path.join(q, "plan", "done-titles.json"), {}) or {}
    chain = collections.defaultdict(list)
    for rec in titles.values():
        try:
            jid, title = rec[0], rec[1]
        except (IndexError, TypeError, KeyError):
            continue
        c = chain_of(jid, title or "")
        if c:
            chain[c].append(jid)
    arch = {}
    for d in glob.glob(os.path.join(q, "archive", "generations", "*-r*", "generation.json")):
        g = load(d, {}) or {}
        if g.get("run") and g.get("approved"):
            arch.setdefault(g["run"], g["approved"])
    view_gen = {g.get("run"): g for g in view.get("gens") or []}

    # Every promotion: a generation if it stood on the line, an attempt if it never did.
    rows, failed = [], []
    for f in sorted(glob.glob(os.path.join(q, "runs", "*.json"))):
        r = load(f, {}) or {}
        if r.get("kind") != "promote":
            continue
        rid = os.path.basename(f)[:-5]
        st = load(os.path.join(q, "plan", "runs", rid, "state.json"), {}) or {}
        status = st.get("status")
        cand = st.get("candidate") or (r.get("params") or {}).get("candidate") or ""
        trial = cand.split("/")[-1] if re.search(r"w\d+$", cand) else None
        if status not in ("approved", "self-modified", "orphaned"):
            if status == "failed":
                failed.append((r.get("asked") or "", rid, trial or cand, st.get("why", "")))
            continue
        done = (ev.get(rid + "-promote") or [None, None])[1]
        t = arch.get(rid) or (st.get("approved") if not st.get("orphaned") else None) or done or st.get("approved") or r.get("asked")
        rows.append({"id": rid, "t": t, "trial": trial, "cand": cand, "by": r.get("by") or "a person", "status": status, "st": st, "asked": r.get("asked")})
    rows.sort(key=lambda x: (x["t"] or "", x["id"]))

    # The table today tells each dial's family; a dial retired since keeps the family it had when it moved.
    head = git("rev-parse", "--verify", "-q", "origin/main", tc=tc).strip() or "HEAD"
    _, about = table_at(head, tc)
    first_commit = next((x["st"].get("commit") for x in rows if x["st"].get("commit")), None)
    base_commit = git("rev-parse", first_commit + "^", tc=tc).strip() if first_commit else ""
    base_vals, base_about = table_at(base_commit, tc) if base_commit else ({}, {})
    for k, v in base_about.items():
        about.setdefault(k, dict(v, retired=True))

    gens, changes, moved_by, first_old = [], [], collections.OrderedDict(), {}
    line = []       # the generations standing on the line, as the next one found it
    series = collections.OrderedDict((k, []) for k in ("turnaround", "wait for main", "machine time", "jobs", "dials moved", "census claim"))
    fi = 0
    failed.sort()
    for x in rows:
        st, rid, trial = x["st"], x["id"], x["trial"]
        # A generation orphaned before this one was committed is off the line this one read against.
        line = [g for g in line if not (g["st"].get("orphaned") and (g["st"]["orphaned"] or "") <= (x["t"] or ""))]
        evd = st.get("evidence") or {}
        helds = [h for h in (evd.get("held") or []) if isinstance(h, list) and len(h) == 2]
        held = helds[-1] if helds else None
        mv = moves_of(st.get("changed"))
        silent = None
        own = st.get("self_modified_at") or st.get("tested")
        if not mv and own:
            # The record says nothing moved. The table at its own commit is the better witness.
            now_, _ = table_at(own, tc)
            was, _ = table_at(own + "^", tc)
            silent = [(n, was[n], now_[n]) for n in now_ if n in was and was[n] != now_[n]]
            mv = silent
        for name, old, new in mv:
            moved_by.setdefault(name, []).append(rid)
            first_old.setdefault(name, old)
        kept = x["status"] == "approved"
        vg = view_gen.get(rid) or {}
        main_at = vg.get("main") if kept else None
        jobs = [j for j in set(chain.get(trial, []) + [rid + "-promote"]) if j in ev] if trial else [j for j in [rid + "-promote"] if j in ev]
        cost = sum(ev[j][2] for j in jobs)
        starts = [ev[j][0] for j in jobs if ev[j][0]]
        t0 = min(starts) if starts else None
        wall = ep(x["t"]) - ep(t0) if t0 and ep(x["t"]) and ep(t0) and ep(x["t"]) >= ep(t0) else None
        if kept:
            why = st.get("detail") or "on main"
            if main_at:
                why = "on main since %s: %s" % (minute(main_at).replace("T", " "), why)
        elif x["status"] == "orphaned":
            why = "not kept. " + (st.get("detail") or "orphaned: the line came back to main")
        else:
            why = "on the line, not yet on main: the proof between the line and main has not passed"
        notes = []
        if len(helds) > 1:
            notes.append("held-out reads, in order: " + ", ".join("%+.2f ± %.2f" % (h[0], h[1]) for h in helds) + "; the last is its claim")
        if not held:
            notes.append("put on the line by hand (%s): no held-out read was asked" % x["cand"])
        if evd.get("census"):
            notes.append("its first census read %+.2f ± %.2f a seat" % (evd["census"][0], evd["census"][1]))
        if evd.get("families"):
            notes.append("families: %s" % evd["families"])
        if silent:
            notes.append("its record and its commit say \"no change\", and the weights table at its commit (%s) differs from the one before in %d place%s: %s. The table is what is drawn" % (
                own[:7], len(silent), "" if len(silent) == 1 else "s", ", ".join("%s %g -> %g" % (n.replace("caps:", "switch "), o, w) for n, o, w in silent)))
        elif not mv:
            notes.append("no dial moved: its record's \"changed\" is empty, and its own commit is not on record to read the table at")
        tries = []
        while fi < len(failed) and failed[fi][0] <= (x["asked"] or x["t"] or ""):
            tries.append(failed[fi])
            fi += 1
        if tries:
            mine = [a for a in tries if a[2] and a[2] == (trial or x["cand"])]
            notes.append("%d promotion%s failed before it%s: %s" % (
                len(tries), "" if len(tries) == 1 else "s", (", %d of them its own trial" % len(mine)) if mine else "",
                "; ".join("%s %s" % (a[1], a[3].split(": see ")[0][:90]) for a in tries[-3:])))
        g = {"id": rid, "t": minute(x["t"]), "kept": kept, "why": why, "from": line[-1]["id"] if line else "main before the first generation (%s)" % (base_commit[:7] or "28 October")}
        if held:
            g.update(value=held[0], se=held[1], z=round(held[0] / held[1], 2) if held[1] else None)
        if trial:
            g["trial"] = trial
        if cost:
            g["cost_s"] = round(cost)
        if wall is not None:
            g["wall_s"] = round(wall)
        g["notes"] = notes
        gens.append(g)
        x["moves"], x["g"] = mv, g
        line.append(x)
        series["turnaround"].append(round(wall / 60, 1) if wall is not None else None)
        series["wait for main"].append(round(max(0.0, ep(main_at) - ep(x["t"])) / 3600, 2) if main_at and ep(main_at) and ep(x["t"]) and ep(main_at) >= ep(x["t"]) - 600 else None)
        series["machine time"].append(round(cost / 3600, 2) if cost else None)
        series["jobs"].append(len(jobs) if jobs else None)
        series["dials moved"].append(len(mv))
        series["census claim"].append(evd["census"][0] if evd.get("census") else None)
    if fi < len(failed) and gens:
        gens[-1]["notes"].append("%d promotion%s failed since it" % (len(failed) - fi, "" if len(failed) - fi == 1 else "s"))

    # Main later undid it: a kept generation's dial set back, by a later kept one, to exactly what it was.
    kept_rows = [x for x in rows if x["status"] == "approved"]
    for i, x in enumerate(kept_rows):
        for name, old, new in x["moves"]:
            for y in kept_rows[i + 1:]:
                hit = next((m for m in y["moves"] if m[0] == name), None)
                if hit:
                    if hit[2] == old and hit[1] == new:
                        x["g"]["notes"].append("main later undid its %s (%s set it back to %g)" % (name.replace("caps:", "switch "), y["id"], old))
                    break

    # The yardstick and the proofs, on the generations they speak of.
    by_id = {g["id"]: g for g in gens}
    by_commit = {(x["st"].get("commit") or "")[:7]: x["g"] for x in rows if x["st"].get("commit")}
    newest = {}
    for r in view.get("rating") or []:
        newest[(r.get("today"), r.get("label"))] = r
    for (today, label), r in newest.items():
        g = by_commit.get(today)
        if g and r.get("lead") is not None:
            g["notes"].append("the yardstick: main at %s reads %+.2f ± %.2f a seat over %s's main in %s seeds" % (today, r["lead"], r.get("se") or 0, label, r.get("seeds")))
    moved_heads = {p if isinstance(p, str) else (p or {}).get("head") for p in view.get("moved_by") or []}
    for p in [p for p in view.get("pairs") or [] if p.get("head") in moved_heads]:
        for rid in p.get("gens") or []:
            if rid in by_id:
                by_id[rid]["notes"].append("main moved on the proof of the line at %s: %+.2f ± %.2f over main, z %.2f, in %s seeds; its %d generations had claimed %+.2f together" % (
                    p.get("head"), p.get("lead") or 0, p.get("se") or 0, p.get("z") or 0, p.get("seeds"), len(p.get("gens") or []), p.get("claimed") or 0))

    # The colour chart: a column for every dial and switch any generation moved, by family, in the table's order.
    order = {n: i for i, n in enumerate(about)}
    fam_order = []
    for n in about:
        if about[n]["group"] not in fam_order:
            fam_order.append(about[n]["group"])
    def fam(n):
        return (about.get(n) or {}).get("group") or "retired"
    names = sorted(moved_by, key=lambda n: (fam_order.index(fam(n)) if fam(n) in fam_order else 99, order.get(n, 1e6), n))
    def kind(n):
        a = about.get(n) or {}
        return "switch" if n.startswith("caps:") else "choice" if a.get("choice") else "dial"
    parts = [{"name": n.replace("caps:", ""), "group": fam(n), "n": 1, "kind": kind(n), "moved": len(moved_by[n])} for n in names]
    at = {n: i for i, n in enumerate(names)}
    mags = []
    for x in rows:
        rel = [None] * len(names)
        for name, old, new in x["moves"]:
            v = rel_of(old, new, kind(name))
            rel[at[name]] = None if v is None else round(v, 4)
            if v is not None and kind(name) == "dial":
                mags.append(abs(v))
        changes.append({"id": x["id"], "from": x["g"]["from"], "rel": rel})
    full = round(max(1.0, percentile(mags, 0.95) or 1.0), 2)

    # The "net": the dials themselves, each as its distance from main before the first generation.
    fams = []
    for n in names:
        if fam(n) not in fams:
            fams.append(fam(n))
    def act_of(n, vals):
        b = base_vals.get(n, first_old.get(n))
        v = vals.get(n)
        if b is None or v is None:
            return None
        k = kind(n)
        if k == "switch":
            return v - b
        if k == "choice":
            return round(math.tanh(v - b), 3)
        if b > 0 and v > 0:
            return round(math.tanh(math.log2(v / b)), 3)
        return 0.0 if v == b else (1.0 if v > b else -1.0)
    drawn = collections.OrderedDict()
    for x in kept_rows:
        c = (x["st"].get("commit") or "")
        if c:
            drawn[c] = x          # the last generation of each move of main
    picks = list(drawn.items())[-ACT_MOST:]
    if rows and rows[-1]["st"].get("commit") and rows[-1]["st"]["commit"] not in dict(picks):
        picks.append((rows[-1]["st"]["commit"], rows[-1]))
    of = {}
    for commit, x in picks:
        vals, _ = table_at(commit, tc)
        if not vals:
            continue
        acts = [act_of(n, vals) for n in names]
        fam_act = []
        for f_ in fams:
            mine = [a for n, a in zip(names, acts) if fam(n) == f_ and a is not None]
            fam_act.append(round(sum(mine) / len(mine), 3) if mine else None)
        wires = [[0, fams.index(fam(n)), j, a] for j, (n, a) in enumerate(zip(names, acts)) if a is not None and abs(a) >= 0.005]
        of[x["id"]] = {"act": [fam_act, acts], "wires": wires, "norm": [round(math.sqrt(sum(a * a for a in acts if a is not None)), 3)],
                       "probe": "the table at %s" % commit[:7]}
    net = {"probe": "No recorded play: treadcore's brain is dials, not a net. Each dial is drawn as its distance from main before the first generation (%s, 28 October): tanh(log2(value / then)), so a doubling is +0.76 and a halving -0.76; a switch is +1 turned on and -1 off; a whole-number choice tanh of its step. A family is the mean of its dials; the one norm is the length of the whole vector. Drawn for the last generation of each of main's last %d moves, each read from the weights! table at its commit." % (base_commit[:7] or "?", len(of)),
           "layers": [{"name": "dial families", "n": len(fams), "labels": fams, "groups": [{"name": f_, "n": 1} for f_ in fams]},
                      {"name": "dials", "n": len(names), "labels": [n.replace("caps:", "") for n in names],
                       "groups": [{"name": f_, "n": sum(1 for n in names if fam(n) == f_)} for f_ in fams]}],
           "of": of}

    # Films: the trailers tell the line's generations; a montage since 6 November has a line act.
    cache_p = os.path.join(q, "plan", "lineage", ".grove-durations.json")
    cache = load(cache_p, {}) or {}
    films = []
    for e in (load(os.path.join(q, "archive", "trailers", "index.json"), {}) or {}).get("trailers") or []:
        p = os.path.join(q, e.get("mp4") or "")
        if os.path.isfile(p):
            runs = [r for r in e.get("runs") or [] if r in by_id]
            films.append({"kind": "trailer", "title": "Trailer %d: %s" % (e.get("n") or 0, ", ".join(runs) or "the line"), "path": p,
                          "seconds": e.get("seconds") or seconds_of(p, cache), "bytes": os.path.getsize(p), "gens": runs, "made": minute(e.get("at"))})
    for e in (load(os.path.join(q, "archive", "montages", "index.json"), {}) or {}).get("montages") or []:
        p = os.path.join(q, e.get("mp4") or "")
        s = load(os.path.join(os.path.dirname(p), "summary.json"), {}) or {}
        runs = [g.get("run") for g in ((s.get("line") or {}).get("gens") or []) if g.get("run") in by_id]
        if os.path.isfile(p) and runs:
            films.append({"kind": "montage", "title": "Montage %d, the line's act: %s" % (e.get("n") or 0, ", ".join(runs)), "path": p,
                          "seconds": e.get("seconds") or seconds_of(p, cache), "bytes": os.path.getsize(p), "gens": runs, "made": minute(e.get("at"))})
    films.sort(key=lambda f_: f_["made"] or "")
    save(cache_p, cache)

    told = {r for f_ in films for r in f_["gens"]}
    ships = view.get("ships") or []
    open_ = [
        "The bar each generation met is not in its record: the held-out bar eases and tightens (the ratchet) and a run keeps only its reads, so no generation carries \"bar\".",
        "A generation's seeds are not counted here: the run's state keeps each read's score and error, not its seeds.",
        "cost_s is the seconds of the trial's own jobs that finished (its reads, its gauntlet read, its promotion), by the planner's cache of job titles; the builds every machine made for it, and jobs that failed, are not in it.",
        "%d of %d generations have a film (a trailer or a montage's line act); the films before 6 November told only the cards." % (len(told), len(gens)),
        "The dials are drawn as a net for %d of main's moves, the newest; the table at an older commit can be read the same way and is not." % len(of),
    ]
    by_hand = [g["id"] for g in gens if "value" not in g]
    if by_hand:
        open_.append("%s went on the line by hand with no held-out read: no value, se or z." % ", ".join(by_hand))
    retired = [n for n in names if (about.get(n) or {}).get("retired") or n not in about]
    if retired:
        open_.append("%s moved once and %s in today's table: the family is the one written beside it when it moved, or \"retired\"." % (", ".join(retired), "is not" if len(retired) == 1 else "are not"))
    if ships:
        open_.append("The game also carries a net this page does not draw: nets/gladiator.bin, crucible's champion as style 17, last changed on main at %s (%s). It is crucible's, and drawn there." % (ships[0].get("sha"), minute(ships[0].get("at") or "").replace("T", " ")))
    if not view:
        open_.append("plan/generations.json was not there: when main moved, the yardstick and the proofs are left out (tools/report/outgrowing.py QUEUE --view writes it).")
    return {"project": "treadcore", "at": time.strftime("%Y-%m-%dT%H:%M"),
            "title": "A generation is a promotion on the line: a trial's dials committed after its held-out read; kept means main has it.",
            "measure": {"name": "the held-out claim: its last held-out read, a seat's score over the line it was read against", "unit": "score a seat", "zero": 0.0,
                        "bar": "A trial goes on the line when its held-out read clears the eased bar (the ratchet: harder after each generation, easier when dry) with families, gauntlet and tests at their floors; main takes the line when the proof reads the line past main by z 3, and the line comes back (orphaned) when a proof reads it under the 0.25 a generation is worth."},
            "gens": gens, "series": [{"name": k, "unit": u, "values": series[k]} for k, u in (
                ("turnaround", "minutes from its first job to the line"), ("wait for main", "hours on the line before main took it"),
                ("machine time", "machine-hours of its own jobs"), ("jobs", "jobs of its own that finished"),
                ("dials moved", "dials and switches"), ("census claim", "score a seat, its first census"))],
            "change": {"what": "How far a generation moved one dial: log2(new / old), so +1 is a doubling and -1 a halving; a switch is +1 on and -1 off; a whole-number choice its step. Empty where it did not touch the dial.",
                       "signed": True, "full": full},
            "parts": parts, "changes": changes, "net": net, "films": films, "open": open_}


# ---- crucible: the homes' milestones --------------------------------------------------------------

GROUPS = [("rays", 0, 24), ("body", 24, 32), ("rules", 32, 35), ("world", 35, 55), ("route", 55, 59), ("arcs", 59, 62), ("memory", 62, 64)]   # netcard.py's
HEADS = ["turn", "speed", "fire", "gate", "memory 1", "memory 2"]                                                                              # montage.py's, and the NAV build's two


def shape_of(n):
    """(inputs, hidden, outputs) of a net of n weights, found as crucible's read_champion finds it: among
    its six kinds of net, the width that makes the count come out."""
    for nin, nout in ((64, 6), (55, 4), (35, 4), (61, 5), (52, 3), (32, 3)):
        for h in range(1, 513):
            k = nin * h + h + h * h + h + h * nout + nout
            if k == n:
                return nin, h, nout
            if k > n:
                break
    return None


def read_net(path):
    """A milestone's bytes as its matrices. The layout is crucible's NW: W1 (hidden rows of inputs), b1, W2,
    b2, W3 (output rows of hidden), b3, little-endian floats and nothing else."""
    w = array.array("f")
    with open(path, "rb") as f:
        w.frombytes(f.read())
    if sys.byteorder != "little":
        w.byteswap()
    sh = shape_of(len(w))
    if not sh:
        return None
    nin, h, nout = sh
    k = 0
    net = {"shape": sh, "n": len(w)}
    net["w1"] = w[k:k + nin * h]; k += nin * h
    net["b1"] = w[k:k + h]; k += h
    net["w2"] = w[k:k + h * h]; k += h * h
    net["b2"] = w[k:k + h]; k += h
    net["w3"] = w[k:k + h * nout]; k += h * nout
    net["b3"] = w[k:k + nout]
    return net


def net_parts():
    """The chart's columns, for the widest net (64-48-48-6): the first layer cut by what it listens to, the
    middle whole, the last cut by head; each bias a column of its own."""
    ps = [{"name": g, "group": "layer 1, by sense", "n": (z - a)} for g, a, z in GROUPS]
    ps.append({"name": "bias 1", "group": "layer 1, by sense", "n": 1})
    ps.append({"name": "layer 1 to 2", "group": "layer 2", "n": 1})
    ps.append({"name": "bias 2", "group": "layer 2", "n": 1})
    ps += [{"name": hd, "group": "outputs, by head", "n": 1} for hd in HEADS]
    ps.append({"name": "bias 3", "group": "outputs, by head", "n": 1})
    return ps


def slices(net):
    """The same columns as lists of (array, indices) for one net; None where this net has no such part."""
    nin, h, nout = net["shape"]
    out = []
    for g, a, z in GROUPS:
        out.append((net["w1"], [j * nin + i for j in range(h) for i in range(a, z)]) if z <= nin and nin in (35, 55, 64) else None)
    out.append((net["b1"], range(h)))
    out.append((net["w2"], range(h * h)))
    out.append((net["b2"], range(h)))
    for k in range(len(HEADS)):
        out.append((net["w3"], range(k * h, (k + 1) * h)) if k < nout else None)
    out.append((net["b3"], range(nout)))
    return out


def moved_rel(new, old):
    """For each column, ||new - old|| / ||old||; None where either net has no such part or the old one is
    all zero there. Both nets are of one shape: a widened net is not compared (its new weights were zero)."""
    rel = []
    for a, b in zip(slices(new), slices(old)):
        if a is None or b is None:
            rel.append(None)
            continue
        d = math.sqrt(sum((a[0][i] - b[0][i]) ** 2 for i in a[1]))
        n0 = math.sqrt(sum(b[0][i] ** 2 for i in b[1]))
        rel.append(round(d / n0, 4) if n0 > 0 else None)
    return rel


def wires_of(net, most=(24, 24, 12)):
    """The strongest weights of each matrix: [from_layer, from_i, to_j, weight]."""
    nin, h, nout = net["shape"]
    out = []
    for layer, (w, cols, k) in enumerate(((net["w1"], nin, most[0]), (net["w2"], h, most[1]), (net["w3"], h, most[2]))):
        top = sorted(range(len(w)), key=lambda i: -abs(w[i]))[:k]
        out += [[layer, i % cols, i // cols, round(w[i], 3)] for i in top]
    return out


def norms_of(net):
    return [round(math.sqrt(sum(v * v for v in net[k])), 2) for k in ("w1", "w2", "w3")]


def tsv(path):
    try:
        with open(path, newline="") as f:
            return list(csv.DictReader(f, delimiter="\t"))
    except OSError:
        return []


def minds(q):
    """{milestone: (montage n, clip, step)}: the recorded step each traced milestone is drawn at -- the first
    step of its newest montage whose shell hit, as the Montage page rests on; its first step if none did."""
    out = {}
    for d in sorted(glob.glob(os.path.join(q, "archive", "montages", "[0-9]*"))):
        m = load(os.path.join(d, "mind.json"))
        if not m:
            continue
        for ch in m.get("chapters") or []:
            label, pick = ch.get("label"), None
            for cl in ch.get("clips") or []:
                for s in cl.get("steps") or []:
                    if s.get("s") == "hit":
                        pick = (cl, s)
                        break
                if pick:
                    break
            if not pick:
                cl = next((c for c in ch.get("clips") or [] if c.get("steps")), None)
                if not cl:
                    continue
                pick = (cl, cl["steps"][0])
            if label:
                out[label] = (m.get("n") or int(os.path.basename(d)), pick[0], pick[1], (m.get("inputs"), m.get("hidden"), m.get("outputs")))
    return out


def crucible(q):
    state = load(os.path.join(q, "plan", "state.json"), {}) or {}
    view = load(os.path.join(q, "plan", "generations.json"), {}) or {}
    ev = events(q)
    flag_why = {}
    for f in glob.glob(os.path.join(q, "flags", "*-crucible.json")):
        fl = load(f, {}) or {}
        key = fl.get("key") or ""
        if key.startswith("milestone:"):
            flag_why[key[10:]] = fl.get("text", "")
    mind = minds(q)
    parts = net_parts()
    gens, changes, of, rows = [], [], {}, []
    widest = (0, 0, 0)
    for home in HOMES:
        lad = state.get("crucible_ladder:" + home) or {}
        mdir = os.path.join(q, home, "milestones")
        elect = tsv(os.path.join(q, home, "elect.tsv"))
        lineage = tsv(os.path.join(q, home, "lineage.tsv"))
        exam = lineage or elect           # one row a segment examined: lineage.tsv has every one, elect.tsv those the gauntlet read
        by_job = {}
        for r in elect:
            by_job[(r.get("job"), str(r.get("gen")))] = r
        lin_job = {(r.get("job"), str(r.get("gen"))): r for r in lineage}
        vm = {m.get("id"): m for m in ((view.get("homes") or {}).get(home) or {}).get("milestones") or []}
        foot = {g.get("id"): g for g in (load(os.path.join(q, "archive", "footage", home, "index.json"), {}) or {}).get("generations") or []}
        prev_t = lad.get("began") or ""
        for m in lad.get("milestones") or []:
            if m.get("carried"):
                if not lad.get("began"):          # the world home has no beginning on record: its own start at the last carried one
                    prev_t = m.get("made") or prev_t
                continue
            rows.append((m.get("made") or "", home, m, mdir, by_job, lin_job, vm, foot, exam, prev_t))
            prev_t = m.get("made") or prev_t
    rows.sort(key=lambda r: (r[0], r[1]))
    ids = collections.Counter(r[2].get("id") for r in rows)
    series = collections.OrderedDict((k, []) for k in ("head to head", "yardstick", "segments refused before it", "footage passed", "gauntlet mean share", "in the game"))
    shapes_seen, untraced, unread, all_rel = collections.Counter(), [], [], []
    for made, home, m, mdir, by_job, lin_job, vm, foot, exam, prev_t in rows:
        mid = m.get("id")
        gid = mid if ids[mid] == 1 else "%s (%s)" % (mid, home.replace("crucible-", ""))
        card = load(os.path.join(mdir, mid + ".card.json"), {}) or {}
        after = m.get("after") or card.get("parent")
        row = by_job.get((m.get("job"), str(m.get("gen"))))
        lrow = lin_job.get((m.get("job"), str(m.get("gen"))))
        el = card.get("election") or {}
        zg = fnum(m.get("zg")) if m.get("zg") is not None else fnum((row or {}).get("zg")) if row else fnum(el.get("zg"))
        zy = fnum(m.get("zy")) if m.get("zy") is not None else fnum((row or {}).get("zy")) if row else fnum(el.get("zy"))
        bar = fnum((row or {}).get("bar")) if row else fnum(el.get("bar"))
        margin = fnum(m.get("margin_se"))
        forced = bool(m.get("elected"))
        if mid in flag_why and "elected (" in flag_why[mid]:
            why = flag_why[mid].split(", ", 1)[-1] if ", elected (" in flag_why[mid] else flag_why[mid]
            if bar is not None:
                why += "; the bar it had been read against was %.2f, and it was under it" % bar
        elif forced:
            why = "elected with no generation for three hours, or at a person's ask: the window's best candidate, the gauntlet %s z weighed, the yardstick %s z, every floor held%s" % (
                "%+.2f" % zg if zg is not None else "?", "%+.2f" % zy if zy is not None else "?", "; under the bar of %.2f it was read against" % bar if bar is not None else "")
        elif row and row.get("result", "").startswith("milestone"):
            why = row["result"].split(": ", 1)[-1]
        elif lrow and lrow.get("result", "").startswith("milestone"):
            why = lrow["result"].split(": ", 1)[-1] + " (this home elected head to head: two errors over the newest, and the ladder's mean no lower)"
        else:
            why = "a milestone of this home's ladder; the row that elected it is not in elect.tsv or lineage.tsv"
        refused = sum(1 for r in exam if prev_t < (r.get("time") or "") < made and not (r.get("result") or "").startswith("milestone"))
        seg = ev.get(m.get("job") or "") or [None, None, 0.0]
        cost = sum(ev[r["job"]][2] for r in exam if prev_t < (r.get("time") or "") <= made and r.get("job") in ev)
        game = (vm.get(mid) or {}).get("game") or card.get("game") or m.get("game")
        fg = foot.get(mid) or ({"passed": card["footage"]["passed"], "runs": card["footage"]["runs"]} if card.get("footage") else None)
        shares = [v for v in (card.get("gauntlet") or {}).values() if isinstance(v, (int, float))]
        notes = []
        if refused:
            notes.append("%d segment%s examined and not elected before it, since the generation before" % (refused, "" if refused == 1 else "s"))
        if forced:
            notes.append("a forced election: no candidate had met the bar")
        if zg is not None and abs(zg) >= 50:
            notes.append("a z of this size is the plug-in variance's, as the planner computed the step that morning: every discordant run of a file went one way. It has used McNemar's since (tools/plans/treadcore.py), under which such a step reads far smaller; the number is kept as it was written")
        if row and "traded:" in (row.get("result") or ""):
            notes.append("traded: " + row["result"].split("traded: ", 1)[1][:160])
        if margin is not None:
            notes.append("head to head against %s: %+.1f se" % ((after or "the one before")[:5], margin))
        if game and game.get("diff") is not None:
            notes.append("in the game, as the Gladiator: %+.2f ± %.2f a seat over the shipped one, %s%s" % (
                game["diff"], game.get("se") or 0, "credited" if game.get("credited") or game.get("holds") else "refused" if game.get("refused") else "not confirmed",
                ("; against the rules %+.2f ± %.2f" % (game["vs_rules"][0], game["vs_rules"][1])) if game.get("vs_rules") else ""))
        else:
            unread.append(gid)
        if fg and fg.get("runs"):
            notes.append("footage: %d of %d runs passed" % (fg["passed"], fg["runs"]))
        tr = card.get("training") or {}
        if tr.get("net"):
            notes.append("net " + tr["net"].split(":")[0])
        g = {"id": gid, "t": minute(made), "kept": True, "why": why, "from": after, "home": home, "notes": notes}
        if zg is not None:
            g.update(value=zg, z=zg)
        if bar is not None:
            g["bar"] = bar
        if cost:
            g["cost_s"] = round(cost)
        if seg[0] and ep(made) and ep(seg[0]) and ep(made) >= ep(seg[0]):
            g["wall_s"] = round(ep(made) - ep(seg[0]))
        gens.append(g)
        series["head to head"].append(r3(margin))
        series["yardstick"].append(zy)
        series["segments refused before it"].append(refused)
        series["footage passed"].append(round(fg["passed"] / fg["runs"], 3) if fg and fg.get("runs") else None)
        series["gauntlet mean share"].append(round(sum(shares) / len(shares), 4) if shares else None)
        series["in the game"].append(game.get("diff") if game else None)

        # The chart's row, and the net.
        net = read_net(os.path.join(mdir, mid + ".bin")) if os.path.isfile(os.path.join(mdir, mid + ".bin")) else None
        old = read_net(os.path.join(mdir, after + ".bin")) if after and os.path.isfile(os.path.join(mdir, after + ".bin")) else None
        rel = [None] * len(parts)
        if net and old:
            if net["shape"] == old["shape"]:
                rel = moved_rel(net, old)
                all_rel += [v for v in rel if v is not None]
            else:
                g["notes"].append("its net is %d-%d-%d-%d and the one it had to beat %d-%d-%d-%d: the chart has no row for a change of shape" % (
                    net["shape"][0], net["shape"][1], net["shape"][1], net["shape"][2], old["shape"][0], old["shape"][1], old["shape"][1], old["shape"][2]))
        changes.append({"id": gid, "from": after, "rel": rel})
        if net:
            shapes_seen[net["shape"]] += 1
            widest = max(widest, net["shape"])
            rec = {"wires": wires_of(net), "norm": norms_of(net), "shape": list(net["shape"])}
            hit = mind.get(mid)
            if hit:
                n, cl, s, msh = hit
                rec["act"] = [s.get("x"), s.get("h1"), s.get("h2"), s.get("y")]
                rec["probe"] = "montage %d, duel %s, step %s: %s%s" % (n, cl.get("duel"), s.get("t"), "its shell hit" if s.get("s") == "hit" else "the clip's first step (%s)" % (cl.get("what") or "no hit recorded"),
                                                                  "" if msh[0] == net["shape"][0] else "; played widened to %s inputs, as crucible widens an older net" % msh[0])
            else:
                untraced.append(gid)
            of[gid] = rec

    # One set of layers, the widest net's; a narrower net's missing units are null, not zero.
    nin, h, nout = widest if widest[0] else (64, 48, 6)
    for rec in of.values():
        if rec.get("act"):
            a = rec["act"]
            a[0] = list(a[0] or []) + [None] * (nin - len(a[0] or []))
            a[3] = list(a[3] or []) + [None] * (nout - len(a[3] or []))
    layers = [{"name": "inputs", "n": nin, "groups": [{"name": g, "n": z - a} for g, a, z in GROUPS if z <= nin]},
              {"name": "layer 1", "n": h}, {"name": "layer 2", "n": h},
              {"name": "outputs", "n": nout, "labels": HEADS[:nout]}]
    net_doc = {"probe": "One recorded step of the generation's own play: from the newest montage that traced it (128 duels against the same opponents), the first step whose shell hit, as the Montage page rests on. Inputs are what the net read; the two layers are recomputed from its weights (tanh); outputs are the net's own, before the hybrid's gate. A net narrower than %d inputs or %d outputs has null where it has no unit. Wires are the strongest weights of each matrix, whatever the step." % (nin, nout),
               "layers": layers, "of": of}

    # Films: the montages (a chapter a milestone), each home's reel, and a sheet a generation.
    cache_p = os.path.join(q, "plan", "lineage", ".grove-durations.json")
    cache = load(cache_p, {}) or {}
    gid_of = {}
    for g in gens:
        gid_of.setdefault(g["id"].split(" (")[0], g["id"])
    films = []
    for e in (load(os.path.join(q, "archive", "montages", "index.json"), {}) or {}).get("montages") or []:
        p = os.path.join(q, e.get("mp4") or "")
        if not os.path.isfile(p):
            continue
        s = load(os.path.join(os.path.dirname(p), "summary.json"), {}) or {}
        told = [gid_of[c["label"]] for c in s.get("chapters") or [] if c.get("label") in gid_of]
        films.append({"kind": "montage", "title": "Montage %d: %s" % (e.get("n") or 0, ("%s to %s" % (told[0][:5], told[-1][:5]) if len(told) > 1 else told[0][:5] if told else "the ladder as it stood")),
                      "path": p, "seconds": e.get("seconds") or seconds_of(p, cache), "bytes": os.path.getsize(p), "gens": told, "made": minute(e.get("at"))})
    for home in HOMES:
        fd = os.path.join(q, "archive", "footage", home)
        idx = (load(os.path.join(fd, "index.json"), {}) or {}).get("generations") or []
        reel = os.path.join(fd, "reel.mp4")
        filmed = [gid_of[g["id"]] for g in idx if g.get("id") in gid_of and os.path.isdir(os.path.join(fd, g["id"]))]
        if os.path.isfile(reel):
            films.append({"kind": "reel", "title": "The reel of %s: every generation's sheet in turn" % home.replace("crucible-", ""), "path": reel,
                          "seconds": seconds_of(reel, cache), "bytes": os.path.getsize(reel), "gens": filmed,
                          "made": minute(time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(os.path.getmtime(reel))))})
        for g in idx:
            sheet = os.path.join(fd, g.get("id") or "-", "sheet.mp4")
            if g.get("id") in gid_of and os.path.isfile(sheet):
                films.append({"kind": "sheet", "title": "%s at its tests: %s of %s runs passed" % (g["id"][:5], g.get("passed"), g.get("runs")), "path": sheet,
                              "seconds": seconds_of(sheet, cache), "bytes": os.path.getsize(sheet), "gens": [gid_of[g["id"]]], "made": minute(g.get("filmed"))})
    films.sort(key=lambda f_: (f_["made"] or "", f_["kind"]))
    save(cache_p, cache)

    full = round(percentile(all_rel, 0.95) or 1.0, 3)
    open_ = [
        "kept is true for every generation: a milestone is by definition what a home elected. Whether the game credited it is in its notes and in the series \"in the game\".",
        "The %d generations of the world home (before 6 November) were elected head to head, before the CUDA gauntlet: they have no gauntlet z, so no value and no bar; their margin is in the series \"head to head\"." % sum(1 for g in gens if g["home"] == HOMES[0]),
        "A forced election met no bar: \"bar\" on it is the bar its segment was read against and fell under.",
        "The chart compares a generation with the milestone it had to beat (the ladder's \"after\"), which is not always its forebear: an island's population may come down another line, and then it reads as a long move.",
        "cost_s is the card-seconds of every segment the home examined since the generation before, its own among them; wall_s is its own segment, from its start to the election.",
    ]
    if untraced:
        open_.append("%d of %d generations were never traced by a montage, so they have wires and norms and no activations: its play was not recorded (%s)." % (
            len(untraced), len(gens), ", ".join(u[:5] for u in untraced[:14]) + (" ..." if len(untraced) > 14 else "")))
    if len(shapes_seen) > 1:
        open_.append("The nets are of %d shapes (%s); the layers drawn are the widest, and a change of shape has an empty row in the chart." % (
            len(shapes_seen), ", ".join("%d-%d-%d-%d x%d" % (s[0], s[1], s[1], s[2], c) for s, c in sorted(shapes_seen.items()))))
    if unread:
        open_.append("%d generations have no read in the game: the bridge reads the forest and maze homes' generations oldest first, and never read the world home's." % len(unread))
    open_.append("Each filmed generation's single-test films (nine to twelve, with three stills each) sit beside its sheet and are not listed one by one; the footage does not carry activations.")
    open_.append("The two homes before the world (crucible, crucible-hybrid: four milestones of the old arena) are not in this document.")
    return {"project": "crucible", "at": time.strftime("%Y-%m-%dT%H:%M"),
            "title": "A generation is a milestone a home elected: a net file a segment's champion became. Three homes, each numbering its own.",
            "measure": {"name": "the weighed gauntlet step it was elected at (zg): its gain on the CUDA gauntlet's files over the milestone before, each file weighed by how hard it is", "unit": "z", "zero": 0.0,
                        "bar": "A segment's champion is elected when its weighed gauntlet z meets the bar (2.0 at the start, +0.25 after each generation up to 3.0, -0.25 for every hour dry down to 1.0), every file holds its floor (a small trade is allowed two errors over the bar) and the yardstick is no worse than -2 z; after three hours with no generation the window's best candidate is elected. The world home, before 6 November, elected on two errors head to head."},
            "gens": gens, "series": [{"name": k, "unit": u, "values": series[k]} for k, u in (
                ("head to head", "se over the milestone before"), ("yardstick", "z on the yardstick"), ("segments refused before it", "segments"),
                ("footage passed", "share of filmed runs"), ("gauntlet mean share", "mean share over the gauntlet's files"), ("in the game", "score a seat over the shipped Gladiator"))],
            "change": {"what": "How far one part of the net moved from the milestone it had to beat: the norm of the difference over the norm it had, so 1.0 is a part moved by as much as its own size. Empty where the net has no such part or its shape changed.",
                       "signed": False, "full": full},
            "parts": parts, "changes": changes, "net": net_doc, "films": films, "open": open_}


# ---- the command --------------------------------------------------------------------------------

def said(doc):
    return "%s: %d generations, %d kept, %d parts, %d nets drawn (%d with activations), %d films" % (
        doc["project"], len(doc["gens"]), sum(1 for g in doc["gens"] if g["kept"]), len(doc["parts"]), len(doc["net"]["of"]),
        sum(1 for v in doc["net"]["of"].values() if v.get("act")), len(doc["films"]))


def main(a):
    if not a or a[0] in ("-h", "--help") or (len(a) > 1 and a[1] not in ("treadcore", "crucible")):
        sys.exit(__doc__.split("\n\n")[0])
    q = os.path.abspath(a[0])
    if not os.path.isdir(q):
        sys.exit("%s is not a queue's folder" % q)
    for name, make in (("treadcore", treadcore), ("crucible", crucible)):
        if len(a) > 1 and a[1] != name:
            continue
        doc = make(q)
        save(os.path.join(q, "plan", "lineage", name + ".json"), doc)
        print(said(doc))


if __name__ == "__main__":
    main(sys.argv[1:])
