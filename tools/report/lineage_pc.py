#!/usr/bin/env python3
"""lineage_pc: Parliament Chess's generations as a lineage document, for Results, Lineage.

    python3 -I tools/report/lineage_pc.py QUEUE [--chess ~/code/chess] [--out FILE]

Paul, 26 November: "We want to do all the analysis we do for generation of the grove to be also applied to
Parliament Chess, Crucible, and Treadcore ... Create more descriptive screens showing all types of
visualizations, charts, net graphs, neural net activations and improvements, showing a color chart of
changes." The page draws any project from one shape of document (QUEUE/plan/lineage/PROJECT.json); this
writes Parliament Chess's. tools/report/lineage_grove.py writes treadcore's and crucible's.

WHAT A GENERATION IS HERE. The planner (the chess repository's bin/orrery-gen.php) labels positions on the
PHP lanes, trains one net on a CUDA lane, and plays it 200 games against the champion of the day. Its
verdict is in QUEUE/parliament/generations.json; its net is the train job's own result, kept whole in
QUEUE/results/pc-gNNN-train. Nothing here is asked of a machine: every number is read from those files.

THE COLOUR CHART OF CHANGES. A net is cut into the blocks a person can name: the first layer by what its
rows listen to (our pawns ... their King, the Pretenders, the attack maps, what hangs, the summaries), then
the second layer, the value head and the policy's three tables. A cell is ||w - w_from|| / ||w_from|| for
one block: the share of that block that moved. `from` is the net the generation was warm-started from where
its trainer recorded it (the champion of the day), and the generation before it where it did not (g003 to
g005: said in the row's note, never guessed silently). A net of another shape (g002 is 128 by 32) has no
row to compare and reads null.

THE NET, ON THE CLASSICS. The probe is the 113 positions of six famous short games (lineage_pc_probe.php
asks the game's own engine which switches each lights). Every generation's net is run over all of them:
how often each unit of both layers fires and how strongly, how many units never fire, and, on the 59 moves
the winners played, how often the net's favourite is history's move. That last number is the improvement a
person can check by eye, and it is in the secondary charts beside the trainer's own held-out figures.

A net's reading is kept beside the document (plan/lineage/.pc-cache), keyed by its file's size and time,
so a second run reads thirty nets in a second and only a new generation costs anything.
"""
import json
import math
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

# The 1,203 switches, in Sensors v2's order, as the blocks a person can name.
PIECES = ["pawns", "knights", "bishops", "rooks", "queens", "King"]
GROUPS = ([("our " + p, 64) for p in PIECES] + [("their " + p, 64) for p in PIECES] + [
    ("our Pretenders", 64), ("their Pretenders", 64), ("squares we attack", 64), ("squares they attack", 64),
    ("ours hanging", 64), ("theirs hanging", 64), ("pressure on the Kings", 10), ("in check", 1), ("mobility", 10),
    ("Writs in hand", 8), ("election: file, pending, Peace, Terms", 6), ("how a Writ would poll", 4),
    ("a pending count would crown", 2), ("worst piece hanging", 10)])
assert sum(n for _, n in GROUPS) == 1203


def spans():
    out, at = [], 0
    for name, n in GROUPS:
        out.append((name, at, at + n))
        at += n
    return out


def norm(rows):
    return math.sqrt(sum(x * x for r in rows for x in r))


def dist(a, b):
    return math.sqrt(sum((x - y) * (x - y) for r, s in zip(a, b) for x, y in zip(r, s)))


def blocks(net):
    """A net as its named blocks, each a list of rows of numbers."""
    out = [("layer 1: " + name, "layer 1", net["emb"][a:b]) for name, a, b in spans()]
    out += [("layer 1 bias", "layer 1", [net["b1"]]), ("layer 2", "layer 2", net["w2"]), ("layer 2 bias", "layer 2", [net["b2"]]),
            ("value head", "heads", [net["wv"], [net["bv"]]]), ("policy: from square", "heads", net["from"]),
            ("policy: to square", "heads", net["to"]), ("policy: Writ", "heads", net["writ"]), ("policy: move bias", "heads", [net["mbias"]])]
    return out


def run(net, probe):
    """One net over every probe position: mean activations, wires, and how it ranks history's move."""
    emb, b1, w2, b2, wv, bv = net["emb"], net["b1"], net["w2"], net["b2"], net["wv"], net["bv"]
    h1, h2 = net["h1"], net["h2"]
    cols2 = list(zip(*w2))   # h2 columns of h1 weights
    s1, f1, s2, f2 = [0.0] * h1, [0] * h1, [0.0] * h2, [0] * h2
    top1 = rank_sum = p_sum = n_win = 0
    sign_ok = 0
    raws = []
    for pos in probe:
        rows = [emb[i] for i in pos["features"]]
        a1 = [min(1.0, v + b) if v + b > 0 else 0.0 for v, b in zip(map(sum, zip(*rows)), b1)]
        a2 = [min(1.0, v) if v > 0 else 0.0 for v in (sum(a * w for a, w in zip(a1, col)) + b for col, b in zip(cols2, b2))]
        for j, a in enumerate(a1):
            if a > 0:
                s1[j] += a
                f1[j] += 1
        for k, a in enumerate(a2):
            if a > 0:
                s2[k] += a
                f2[k] += 1
        raw = bv + sum(a * w for a, w in zip(a2, wv))
        raws.append(raw)
        # The value is the side to move's: its sign should be the winner's when the winner is to move.
        sign_ok += (raw > 0) == pos["winner"]
        if pos["winner"] and pos["played"] >= 0:
            logits = []
            for idx, _ in pos["legal"]:
                vec = net["writ"][idx - 4096] if idx >= 4096 else [f + t for f, t in zip(net["from"][idx >> 6], net["to"][idx & 63])]
                logits.append(net["mbias"][idx] + sum(a * v for a, v in zip(a2, vec)))
            mine = logits[pos["played"]]
            mx = max(logits)
            z = sum(math.exp(x - mx) for x in logits)
            rank = 1 + sum(1 for x in logits if x > mine)
            top1 += rank == 1
            rank_sum += rank
            p_sum += math.exp(mine - mx) / z
            n_win += 1
    n = len(probe)
    m1, m2 = [x / n for x in s1], [x / n for x in s2]
    # Wires: what carried the signal on average. Layer 1 to 2 by mean activation times weight; a first-layer
    # unit's loudest input group by the mean of its rows there (the inputs are 0 or 1).
    wires = []
    sp = spans()
    lit = [0.0] * len(sp)
    for pos in probe:
        for i in pos["features"]:
            for g, (_, a, b) in enumerate(sp):
                if a <= i < b:
                    lit[g] += 1
                    break
    lit = [x / n for x in lit]
    cand = []
    for g, (_, a, b) in enumerate(sp):
        colsum = [sum(c) / (b - a) for c in zip(*emb[a:b])]
        for j, v in enumerate(colsum):
            cand.append((abs(v * lit[g] * (m1[j] > 0)), 0, g, j, v * lit[g]))
    cand.sort(reverse=True)
    wires += [[c[1], c[2], c[3], round(c[4], 4)] for c in cand[:48]]
    cand = [(abs(m1[j] * w2[j][k]), 1, j, k, m1[j] * w2[j][k]) for j in range(h1) for k in range(h2) if m1[j] > 0 and m2[k] > 0]
    cand.sort(reverse=True)
    wires += [[c[1], c[2], c[3], round(c[4], 4)] for c in cand[:60]]
    wires += [[2, k, 0, round(m2[k] * wv[k], 4)] for k in range(h2) if m2[k] > 0]
    share = top1 / n_win if n_win else None
    return {"h1": h1, "h2": h2, "a1": [round(x, 4) for x in m1], "a2": [round(x, 4) for x in m2], "lit": [round(x, 3) for x in lit],
            "dead1": sum(1 for c in f1 if c == 0), "dead2": sum(1 for c in f2 if c == 0),
            "top1": share, "rank": rank_sum / n_win if n_win else None, "p": p_sum / n_win if n_win else None,
            "sign": sign_ok / n, "raw_abs": sum(abs(r) for r in raws) / n, "wires": wires,
            "norm": [round(norm(net["emb"]), 3), round(norm(net["w2"]), 3), round(norm([net["wv"]]), 3),
                     round(norm(net["from"]), 3), round(norm(net["to"]), 3), round(norm(net["writ"]), 3)]}


def net_path(q, name):
    return os.path.join(q, "results", "pc-%s-train" % name, "pc-out", "pc-%s-train" % name, "net2.json")


def local(iso):
    """A planner's UTC time as this machine's local minute."""
    try:
        t = time.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S")
        import calendar
        return time.strftime("%Y-%m-%dT%H:%M", time.localtime(calendar.timegm(t)))
    except (ValueError, TypeError):
        return None


def films_of(chess):
    """The demonstrations the chess repository already holds, so the register starts whole."""
    known = [("parliament_chess.mp4", "Parliament Chess: the idea and the evidence", "demonstration", []),
             ("players_guide.mp4", "The player's guide: a first game on the real client", "demonstration", []),
             ("net_mind.mp4", "How a neural net plays: the champion against Medium, its mind beside the board", "demonstration", ["g005"]),
             ("net_classics.mp4", "The net reads the classics: six famous short games through its mind", "demonstration", ["g015"])]
    out = []
    for name, title, kind, gens in known:
        p = os.path.join(chess, "docs", "media", name)
        if not os.path.exists(p):
            continue
        secs = None
        try:
            r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True, timeout=20)
            secs = round(float(r.stdout.strip()), 1)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
        out.append({"kind": kind, "title": title, "path": p, "seconds": secs, "bytes": os.path.getsize(p), "gens": gens,
                    "made": time.strftime("%Y-%m-%dT%H:%M", time.localtime(os.path.getmtime(p)))})
    return out


def build(q, chess):
    pdir = os.path.join(q, "parliament")
    with open(os.path.join(pdir, "generations.json")) as f:
        decided = json.load(f)
    php = next((p for p in ("/opt/homebrew/bin/php", "/usr/local/bin/php", "/usr/bin/php") if os.path.exists(p)), "php")
    r = subprocess.run([php, os.path.join(HERE, "lineage_pc_probe.php"), chess], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        sys.exit("lineage_pc: the probe failed: " + (r.stderr or r.stdout)[-300:])
    probe = json.loads(r.stdout)["positions"]
    cache_dir = os.path.join(q, "plan", "lineage", ".pc-cache")
    os.makedirs(cache_dir, exist_ok=True)

    names = [g["name"] for g in decided]
    nets, read = {}, {}

    def net(name):
        if name not in nets:
            p = net_path(q, name)
            nets[name] = json.load(open(p)) if os.path.exists(p) else None
        return nets[name]

    def reading(name):
        """A net's run over the probe and its blocks' norms, from the cache when the file is the same."""
        p = net_path(q, name)
        if not os.path.exists(p):
            return None
        key = "%d-%d-%d" % (os.path.getsize(p), int(os.path.getmtime(p)), len(probe))
        cp = os.path.join(cache_dir, name + ".json")
        try:
            c = json.load(open(cp))
            if c.get("key") == key:
                return c
        except (OSError, ValueError):
            pass
        n = net(name)
        c = run(n, probe)
        c["key"] = key
        c["meta"] = {k: n.get("meta", {}).get(k) for k in ("bestEpoch", "epochsRun", "stoppedEarly", "positions", "device", "trained")}
        c["init"] = (n.get("meta", {}).get("args") or {}).get("init")
        with open(cp + ".tmp", "w") as f:
            json.dump(c, f)
        os.replace(cp + ".tmp", cp)
        return c

    # The champion of the day: plain Medium until a generation is elected, then that generation.
    champion, champ_of = None, {}
    for g in decided:
        champ_of[g["name"]] = champion
        if g.get("elected"):
            champion = g["name"]

    parts = None
    gens, changes, of = [], [], {}
    series = {k: [] for k in ("top1v", "mse", "classics", "elections", "moved", "wall")}
    delta_cache = os.path.join(cache_dir, "deltas.json")
    try:
        deltas = json.load(open(delta_cache))
    except (OSError, ValueError):
        deltas = {}
    prev_same_shape = None
    for i, g in enumerate(decided):
        name = g["name"]
        rd = reading(name)
        champ = champ_of[name]
        # What it is read against: the champion it began from when the trainer wrote that down, else the
        # generation before it of the same shape.
        recorded = bool(rd and rd.get("init"))
        against = champ if recorded and champ else prev_same_shape
        notes = ["%d games against %s" % (g.get("games", 0), "champion " + champ if champ else "plain Medium")]
        # The planner's three honesty rules (chess bin/orrery-gen.php, 26 November): a net refused
        # unchanged has no score at all, a crown has two rounds, a tenth generation carries a control.
        if g.get("unchanged"):
            notes[0] = "not played: " + g.get("why", "unchanged")
        if g.get("confirm"):
            notes.append("two gauntlets: z %+.2f in the first %d games, %+.2f in the second %d; the row is the two pooled"
                         % (g["first"]["z"], g["first"]["games"], g["confirm"]["z"], g["confirm"]["games"]))
        if g.get("styles"):  # the Known Tree's seven opening rules, as the planner counts them in every gauntlet
            st = g["styles"]
            notes.append("its openings: " + ", ".join("%s %.0f%%" % (k, 100 * st[k]) for k in ("trades", "centre", "castle", "knights", "queen", "flank", "kingwalk") if k in st))
        if g.get("control"):
            c = g["control"]
            notes.append("control: %s against itself, %.1f%% over %d games, z %+.2f, the noise of one gauntlet" % (c["of"], 100 * c["score"], c["games"], c["z"]))
        pol = g.get("politics") or {}
        if pol:
            notes.append("%d Writs, %d elections, %d crown moves, %d coronations" % (pol.get("writs", 0), pol.get("elections", 0), pol.get("crownMoves", 0), pol.get("coronations", 0)))
        if g.get("labels"):
            notes.append("%s labelled positions; trained on %s" % (format(g["labels"], ","), g.get("device", "a card")))
        if rd:
            m = rd.get("meta") or {}
            if m.get("epochsRun") is not None:
                notes.append("exported epoch %s of %s run%s" % (m.get("bestEpoch"), m.get("epochsRun"), " (stopped early)" if m.get("stoppedEarly") else ""))
            if rd.get("top1") is not None:
                notes.append("on the classics: history's move is its favourite %.0f%% of the time, %d of %d first-layer units never fire" % (100 * rd["top1"], rd["dead1"], rd["h1"]))
        rel, moved = None, None
        if rd and against and reading(against) and reading(against)["h1"] == rd["h1"]:
            dk = name + "<" + against + ":" + rd["key"] + ":" + reading(against)["key"]
            if dk not in deltas:
                a, b = blocks(net(name)), blocks(net(against))
                whole_d = math.sqrt(sum(dist(x[2], y[2]) ** 2 for x, y in zip(a, b)))
                whole_n = math.sqrt(sum(norm(y[2]) ** 2 for y in b))
                deltas[dk] = {"rel": [round(dist(x[2], y[2]) / max(norm(y[2]), 1e-12), 5) for x, y in zip(a, b)], "moved": round(whole_d / max(whole_n, 1e-12), 5)}
            rel, moved = deltas[dk]["rel"], deltas[dk]["moved"]
            if not recorded:
                notes.append("its warm start was not recorded by the trainer: its changes are read against %s, the generation before" % against)
        elif rd and i > 0:
            notes.append("a net of another shape (%d by %d): nothing to compare its weights with" % (rd["h1"], rd["h2"]))
        if parts is None and rd and rd["h1"] == 160:
            parts = [{"name": nm, "group": gp, "n": sum(len(r) for r in rows)} for nm, gp, rows in blocks(net(name))]
        lane = g.get("laneSeconds") or {}
        gens.append({"id": name, "t": local(g.get("decided")), "value": g.get("score"), "se": g.get("se"), "z": g.get("z"), "bar": g.get("bar"),
                     "kept": bool(g.get("elected")), "why": g.get("why", ""), "from": against or (champ or "plain Medium"),
                     "against": "champion " + champ if champ else "plain Medium",
                     "cost_s": round(sum(lane.values())) if lane else None, "wall_s": g.get("wallSeconds"), "notes": notes})
        changes.append({"id": name, "from": against, "rel": rel})
        series["top1v"].append(g.get("valPolicyTop1"))
        series["mse"].append(g.get("valValueMSE"))
        series["classics"].append(round(rd["top1"], 4) if rd and rd.get("top1") is not None else None)
        series["elections"].append(pol.get("elections"))
        series["moved"].append(moved)
        series["wall"].append(round(g["wallSeconds"] / 60, 1) if g.get("wallSeconds") else None)
        if rd and rd["h1"] == 160:
            of[name] = {"act": [rd["lit"], rd["a1"], rd["a2"], [round(math.tanh(rd["raw_abs"]), 4), round(rd["top1"] or 0, 4), round(rd["p"] or 0, 4), round(rd["sign"], 4)]],
                        "wires": rd["wires"], "norm": rd["norm"], "dead": [rd["dead1"], rd["dead2"]]}
        if rd:
            prev_same_shape = name
        nets.pop(name, None) if name not in (champion, prev_same_shape) else None
    with open(delta_cache + ".tmp", "w") as f:
        json.dump(deltas, f)
    os.replace(delta_cache + ".tmp", delta_cache)

    flat = sorted(x for c in changes if c["rel"] for x in c["rel"])
    full = flat[int(0.95 * (len(flat) - 1))] if flat else 0.25
    kept = [g["id"] for g in gens if g["kept"]]
    doc = {
        "project": "parliament-chess", "at": time.strftime("%Y-%m-%dT%H:%M"),
        "title": "A generation is one net: labelled on the PHP lanes, trained on a card, then 200 games against the champion of the day.",
        "measure": {"name": "score against the champion of the day", "unit": "share of 200 games", "zero": 0.5,
                    "bar": "elected when z > 2 against the champion and its gauntlet held at least one election"},
        "gens": gens,
        "series": [
            {"name": "history's move is the net's favourite, on the classics' 59 winning moves", "unit": "share", "values": series["classics"]},
            {"name": "held-out policy: the teacher's move is the net's favourite", "unit": "share", "values": series["top1v"]},
            {"name": "held-out value error", "unit": "MSE", "values": series["mse"]},
            {"name": "share of the whole net that moved from what it is read against", "unit": "ratio of norms", "values": series["moved"]},
            {"name": "elections held in its 200 games", "unit": "elections", "values": series["elections"]},
            {"name": "ask to verdict", "unit": "minutes", "values": series["wall"]}],
        "change": {"what": "the share of a block of weights that moved: the norm of the difference over the norm of what it is read against", "signed": False, "full": round(full, 4)},
        "parts": parts or [], "changes": changes,
        "net": {"probe": "the 113 positions of six classic miniatures (Fool's and Scholar's Mate, Legal 1750, the Opera Game 1858, Reti-Tartakower 1910, Lasker-Thomas 1912): a cell is a unit's mean activation over all of them; an input cell is how many of that block's switches a position lights on average",
                "layers": [{"name": "inputs, 1,203 switches", "n": 1203, "groups": [{"name": nm, "n": n} for nm, n in GROUPS]},
                           {"name": "layer 1", "n": 160}, {"name": "layer 2", "n": 40},
                           {"name": "what comes out", "n": 4, "labels": ["size of the value's correction", "history's move is its favourite", "probability it gives history's move", "the value's sign is the winner's"]}],
                "of": of},
        "films": films_of(chess),
        "open": [
            "A cell of the change chart says how much a block moved, not whether the move helped: the verdict is the gauntlet's, on the Timeline.",
            "g003 to g005 were trained before the trainer wrote down its warm start, so their rows are read against the generation before and say so.",
            "The activations are means over 113 positions of six won games, all FIDE chess without a Writ: no unit's reading of an election is in them.",
            "Thirty generations decided between 20 and 22 November; the plan then ended at g031 and nothing has been planned since." if gens and gens[-1]["id"] == "g031" else "",
            "%d of %d generations were elected (%s)." % (len(kept), len(gens), ", ".join(kept))],
    }
    doc["open"] = [s for s in doc["open"] if s]
    return doc


def main(a):
    if not a or a[0].startswith("-"):
        sys.exit(__doc__.split("\n\n")[1])
    q = a[0].rstrip("/")
    chess = os.path.expanduser("~/code/chess")
    out = os.path.join(q, "plan", "lineage", "parliament-chess.json")
    i = 1
    while i < len(a):
        if a[i] == "--chess":
            chess = a[i + 1]
        elif a[i] == "--out":
            out = a[i + 1]
        i += 2
    t0 = time.time()
    doc = build(q, chess)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + ".tmp", "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    os.replace(out + ".tmp", out)
    print("parliament-chess: %d generations, %d kept, %d parts, %d nets drawn, %d films, in %.1f s" % (
        len(doc["gens"]), sum(g["kept"] for g in doc["gens"]), len(doc["parts"]), len(doc["net"]["of"]), len(doc["films"]), time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1:])
