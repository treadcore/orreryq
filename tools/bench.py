#!/usr/bin/env python3
"""bench.py QUEUE [census NAME [options] | list | show NAME [--json OUT]] -- a short job on one GPU island, between
segments: the plan's bench (*Where the Tank Looks*, Section XVI; Paul, 4 December: "lets impliment").

A request is a file, QUEUE/plan/bench/NAME.json; the planner (tools/plans/treadcore.py, `bench_jobs`) makes it one
job, pinned to its island and ahead of the island's standing work, so the island takes it when the segment in hand
ends. It runs in its own directory (~/fleet/q-grove/bench/NAME), never the island's home, under 30 minutes, one at a
time an island. Nothing here writes the queue itself, and nothing reaches an island but through the queue.

    census NAME [--island boburner-cuda] [--crucible DIR] [--net PATH] [--as FILE] [--switches A,B,...] [--runs N]
                [--seed S] [--why TEXT]
        The sense census (E1 to E3): crucible from DIR (a worktree's crucible/, for the census's switches not yet on
        main) built with the islands' flags twice, with R_CENSUS=1 and without; the net played through the 24
        gauntlet files by each (the acceptance test: with no switch the two builds give the same answers), then once
        for each set of switches, every one on the same seed and paired run for run against the net as it is.
        The default net is the anchor in the vault; the default switches each group of senses zeroed, the compass
        masked by sight, a sense held stale a second, and the ray slots turned, mirrored and shuffled.
    attend NAME [--island I] [--crucible DIR] [--runs N]
        ATTEND on the card (A4, A5, A6): the attend branch built with R_ATTEND=1 and without; the anchor through the
        gauntlet by each (expanded into ATTEND-plus it must pass as it did, file by file); attend.py's random fixture
        through --parity-attend (within 1e-5); two generations of each from a copy of the island's state, timed.
    rescore NAME [--island I] [--crucible DIR] [--seeds A,B]
        Selection's reliability (M5, M6): the island's population scored for one generation on two seeds, as training
        draws its dice and with --crn; the rank correlation of the two scorings, and how many of the parents both pick.
    compare NAME --crucible DIR [--base DIR] [--island I] [--runs N]
        A change that must answer as before (a speed change): the base (the pin's source, by default) and DIR's crucible
        built with the islands' flags; the anchor through the gauntlet by each (file for file the same passes); two
        generations of each from a copy of the island's state, timed.
    list                    every request and where it stands
    show NAME [--json OUT]  the acceptance test and each variant's loss, +- its standard error, from the results
"""
import json
import os
import re
import sys
import time

E1 = ["rays:zero", "prays:zero", "body:zero", "compass:zero", "compass:sight", "rules:zero", "slot:zero", "route:zero",
      "arcs:zero", "memory:zero", "whiskers:zero", "69-70:zero", "rays:stale=10", "route:stale=10"]
E3 = ["rays:turn=1", "rays:turn=3", "rays:mirror", "rays:shuffle=7"]


def anchor(q):
    v = json.load(open(os.path.join(q, "vault", "vault.json")))
    for n in v["nets"]:
        if n.get("role") == "anchor" and n.get("kept"):
            return n["kept"]
    sys.exit("bench: no anchor in the vault (tools/nets.py role NAME anchor)")


def census(q, name, a):
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", name):
        sys.exit("bench: a name of letters, digits, . _ -")
    d = os.path.join(q, "plan", "bench")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".json")
    if os.path.exists(p):
        sys.exit("bench: %s is asked already (%s)" % (name, p))
    net = os.path.expanduser(opt("--net") or anchor(q))
    switches = opt("--switches")
    sw = [""] + (switches.split(",") if switches else E1 + E3)
    src = os.path.expanduser(opt("--crucible", "~/code/treadcore/crucible"))
    for f in ("src/crucible.cu", "Makefile"):
        if not os.path.exists(os.path.join(src, f)):
            sys.exit("bench: %s has no %s" % (src, f))
    r = {"name": name, "kind": "census", "island": opt("--island", "boburner-cuda"), "crucible": src,
         "nets": [{"file": net, "as": opt("--as", "net.bin"), "switches": sw}], "runs": int(opt("--runs", 256)),
         "seed": int(opt("--seed", 20261204)), "why": opt("--why", "the sense census"), "asked": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(p + ".tmp", "w") as f:
        json.dump(r, f, indent=1)
    os.replace(p + ".tmp", p)
    print("asked %s: %s on %s, %d variants of %s, %d runs a file; the planner queues it at its next pass" % (
        name, r["kind"], r["island"], len(sw) - 1, os.path.basename(net), r["runs"]))


def attend(q, name, a):
    """ATTEND on the card: the attend branch's crucible built with R_ATTEND=1 and without; the anchor through the
    gauntlet by each (expanded, it must pass as it did); attend.py's random fixture through --parity-attend; two
    generations of each from a copy of the island's state, timed."""
    import subprocess
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    d = os.path.join(q, "plan", "bench")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".json")
    if os.path.exists(p):
        sys.exit("bench: %s is asked already" % name)
    fx = os.path.join(d, name + ".fixture.bin")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "report", "attend.py"), "fixture", fx], check=True, capture_output=True)
    r = {"name": name, "kind": "attend", "island": opt("--island", "boburner-cuda"), "crucible": os.path.expanduser(opt("--crucible", "~/code/treadcore-attend/crucible")),
         "fixture": fx, "nets": [{"file": os.path.expanduser(opt("--net") or anchor(q)), "as": "anchor-M0083.bin"}], "runs": int(opt("--runs", 256)),
         "seed": int(opt("--seed", 20261204)), "why": opt("--why", "ATTEND on the card: A4, A5, A6"), "asked": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(p + ".tmp", "w") as f:
        json.dump(r, f, indent=1)
    os.replace(p + ".tmp", p)
    print("asked %s: ATTEND on %s (the gauntlet both ways, the parity, two generations timed)" % (name, r["island"]))


def rescore(q, name, a):
    """Selection's reliability (M5, M6): the island's population scored for one generation on two seeds, as training
    draws its dice and with common random numbers; the two rankings compared."""
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    d = os.path.join(q, "plan", "bench")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".json")
    if os.path.exists(p):
        sys.exit("bench: %s is asked already" % name)
    r = {"name": name, "kind": "rescore", "island": opt("--island", "boburner-cuda"), "crucible": os.path.expanduser(opt("--crucible", "~/code/treadcore-rescore/crucible")),
         "nets": [], "seeds": [int(x) for x in opt("--seeds", "11,12").split(",")], "why": opt("--why", "selection's reliability, with and without common random numbers"),
         "asked": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(p + ".tmp", "w") as f:
        json.dump(r, f, indent=1)
    os.replace(p + ".tmp", p)
    print("asked %s: the island's population scored on seeds %s, with and without --crn" % (name, r["seeds"]))


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    rk = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rk[order[k]] = (i + j) / 2.0 + 1
        i = j + 1
    return rk


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return cov / (va * vb) if va and vb else 0.0


def show_rescore(q, r, base):
    rowsf = [ln.split("\t") for ln in open(os.path.join(base, "fitness.tsv")).read().splitlines() if ln]
    by = {}
    for f in rowsf:
        by.setdefault(int(f[2]), []).append([float(x) for x in f[3:]])
    out = {}
    for crn, vs in sorted(by.items()):
        if len(vs) < 2:
            continue
        a, b = vs[0], vs[1]
        rho = spearman(a, b)
        top = len(a) // 4
        ta = set(sorted(range(len(a)), key=lambda i: -a[i])[:top])
        tb = set(sorted(range(len(b)), key=lambda i: -b[i])[:top])
        both = len(ta & tb)
        label = "with common random numbers" if crn else "as training draws its dice"
        print("%-30s rank correlation %.3f; of the %d parents each picks, %d are the same (%.0f%%; %.0f%% by chance)" % (
            label, rho, top, both, 100.0 * both / top, 100.0 * top / len(a)))
        out["crn" if crn else "today"] = {"spearman": rho, "parents": top, "same": both}
    return out


def compare(q, name, a):
    """A change that must answer as before (a speed change): the pin's source and a branch's, the anchor through the
    gauntlet by each (file for file the same passes), two generations of each timed."""
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    d = os.path.join(q, "plan", "bench")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".json")
    if os.path.exists(p):
        sys.exit("bench: %s is asked already" % name)
    if not opt("--crucible"):
        sys.exit("bench: compare needs --crucible DIR, the branch's crucible/")
    r = {"name": name, "kind": "compare", "island": opt("--island", "boburner-cuda"), "crucible": os.path.expanduser(opt("--crucible")),
         "base": os.path.expanduser(opt("--base")) if opt("--base") else None, "nets": [{"file": os.path.expanduser(opt("--net") or anchor(q)), "as": "anchor-M0083.bin"}],
         "runs": int(opt("--runs", 256)), "seed": int(opt("--seed", 20261204)), "why": opt("--why", "a change that must answer as before, timed"), "asked": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(p + ".tmp", "w") as f:
        json.dump(r, f, indent=1)
    os.replace(p + ".tmp", p)
    print("asked %s: %s against %s on %s" % (name, r["crucible"], r["base"] or "the pin", r["island"]))


def show_compare(q, r, base):
    sh = lambda p: {f[0]: f[2] for f in rows(p) if not f[0].startswith("PAIRED")} if os.path.exists(p) else {}
    old, new = sh(os.path.join(base, "old.tsv")), sh(os.path.join(base, "new.tsv"))
    same = [k for k in old if new.get(k) == old[k]]
    print("the same answers: %d of %d files pass alike%s" % (len(same), len(old), "" if len(same) == len(old) else " -- NOT THE SAME: the change changed the game"))
    out = {"files": len(old), "equal": len(same)}
    tm = {}
    for k in ("old", "new"):
        p = os.path.join(base, "gens-%s.tsv" % k)
        if os.path.exists(p):
            ls = [ln.split("\t") for ln in open(p).read().splitlines()[1:] if ln and not ln.startswith("#")]
            secs = [float(f[3]) for f in ls if len(f) > 3]
            if secs:
                tm[k] = sum(secs) / len(secs)
    if tm:
        print("a generation's play: %s" % ", ".join("%s %.1f s" % kv for kv in tm.items()) + (" (%+.0f%%)" % (100.0 * (tm["new"] / tm["old"] - 1)) if len(tm) == 2 else ""))
        out["timing"] = tm
    return out


def show_attend(q, r, base):
    import struct
    sh = lambda p: {f[0]: f[2] for f in rows(p) if not f[0].startswith("PAIRED")} if os.path.exists(p) else {}
    plain, att = sh(os.path.join(base, "plain.tsv")), sh(os.path.join(base, "attend.tsv"))
    same = [k for k in plain if att.get(k) == plain[k]]
    print("A5, the start: the anchor expanded into ATTEND-plus passes as it did on %d of %d files%s" % (len(same), len(plain), "" if len(same) == len(plain) else " -- NOT THE SAME"))
    out = {"start": {"files": len(plain), "equal": len(same)}}
    pb = os.path.join(base, "parity.bin")
    if os.path.exists(pb):
        b = open(r["fixture"], "rb").read()
        hd = struct.unpack_from("<6I", b, 8)
        ng, steps = hd[3], hd[4]
        at = 32 + 4 * ng + 4 * steps * 71
        ys = struct.unpack_from("<%df" % (steps * 6), b, at)
        gp = struct.unpack("<%df" % (steps * 6), open(pb, "rb").read())
        worst = max(abs(x - y) for x, y in zip(ys, gp))
        print("A4, the parity: the card's think_attend against attend.py, %d steps, worst %.2e%s" % (steps, worst, "" if worst < 1e-5 else " -- OVER 1e-5"))
        out["parity"] = {"steps": steps, "worst": worst}
    tm = {}
    for k in ("plain", "attend"):
        p = os.path.join(base, "gens-%s.tsv" % k)
        if os.path.exists(p):
            ls = [ln.split("\t") for ln in open(p).read().splitlines()[1:] if ln and not ln.startswith("#")]
            secs = [float(f[3]) for f in ls if len(f) > 3]
            if secs:
                tm[k] = sum(secs) / len(secs)
    if tm:
        print("A6, the cost: a generation's play %s" % ", ".join("%s %.1f s" % kv for kv in tm.items()) + (
            " (ATTEND %.2fx)" % (tm["attend"] / tm["plain"]) if len(tm) == 2 else ""))
        out["timing"] = tm
    return out


def rows(p):
    out = []
    for ln in open(p).read().splitlines()[1:]:
        f = ln.split("\t")
        if len(f) >= 6:
            out.append(f)
    return out


def show(q, name, js=None):
    r = json.load(open(os.path.join(q, "plan", "bench", name + ".json")))
    jid = r.get("job")
    base = os.path.join(q, "results", jid or "-", "fleet", "q-grove", "bench", name, "out")
    state = "refused: " + r["refused"] if r.get("refused") else "not yet queued" if not jid else \
        "done" if os.path.exists(os.path.join(base, "census.tsv")) else "queued or running (%s)" % jid
    if r.get("kind") == "compare":
        done = os.path.exists(os.path.join(base, "new.tsv"))
        print("%s: %s" % (name, state if not jid else "done" if done else "queued or running (%s)" % jid))
        if done:
            res = show_compare(q, r, base)
            if js:
                json.dump(res, open(js, "w"), indent=1)
            return res
        return None
    if r.get("kind") == "rescore":
        done = os.path.exists(os.path.join(base, "fitness.tsv"))
        print("%s: %s" % (name, state if not jid else "done" if done else "queued or running (%s)" % jid))
        if done:
            res = show_rescore(q, r, base)
            if js:
                json.dump(res, open(js, "w"), indent=1)
            return res
        return None
    if r.get("kind") == "attend":
        state = state if not jid else "done" if os.path.exists(os.path.join(base, "attend.tsv")) else "queued or running (%s)" % jid
        print("%s: %s" % (name, state))
        if os.path.exists(os.path.join(base, "plain.tsv")):
            res = show_attend(q, r, base)
            if js:
                json.dump(res, open(js, "w"), indent=1)
            return res
        return None
    print("%s: %s" % (name, state))
    if not os.path.exists(os.path.join(base, "census.tsv")):
        return None
    plain = {f[0]: f for f in rows(os.path.join(base, "plain.tsv")) if f[0] != "PAIRED"}
    cen = rows(os.path.join(base, "census.tsv"))
    first = [f for f in cen if f[0] != "PAIRED" and "@" not in f[1]]
    same = [f for f in first if f[0] in plain and f[2] == plain[f[0]][2]]
    acc = {"files": len(first), "equal": len(same)}
    print("acceptance: with no switch, %d of %d files the same passes in both builds%s" % (
        len(same), len(first), "" if len(same) == len(first) else " -- NOT THE SAME"))
    paired = [f for f in cen if f[0] == "PAIRED"]
    out = []
    for f in paired:
        variant = f[1].split("|")[1]
        diff, se = float(f[4]), float(f[5])
        out.append({"variant": variant.split("@", 1)[1] if "@" in variant else variant, "loss": diff, "se": se,
                    "only_net": int(f[2]), "only_variant": int(f[3])})
    # Each variant's files: where the loss is (the runs only the net passed, less those only the variant passed).
    items = {}
    for f in cen:
        if f[0] == "PAIRED-ITEM":
            v = f[1].split("|")[1]
            v = v.split("@", 1)[1] if "@" in v else v
            items.setdefault(v, []).append({"file": f[9], "only_net": int(f[2]), "only_variant": int(f[3]), "runs": int(f[7])})
    for x in out:
        x["files"] = sorted(items.get(x["variant"], []), key=lambda i: i["only_variant"] - i["only_net"])
    out.sort(key=lambda x: -x["loss"])
    print("%-28s %8s %7s %6s  %s" % ("variant", "loss", "se", "z", "where most"))
    for x in out:
        z = x["loss"] / x["se"] if x["se"] > 0 else 0.0
        worst = ", ".join("%s %+d" % (i["file"].split("-")[0].upper(), i["only_variant"] - i["only_net"]) for i in x["files"][:3] if i["only_net"] > i["only_variant"])
        print("%-28s %+8.4f %7.4f %+6.1f  %s" % (x["variant"], x["loss"], x["se"], z, worst))
    res = {"name": name, "acceptance": acc, "variants": out, "runs": r["runs"], "seed": r["seed"], "net": os.path.basename(r["nets"][0]["file"])}
    if js:
        with open(js, "w") as f:
            json.dump(res, f, indent=1)
    return res


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    q = os.path.abspath(os.path.expanduser(a[0]))
    if a[1] == "census" and len(a) > 2:
        census(q, a[2], a[3:])
    elif a[1] == "compare" and len(a) > 2:
        compare(q, a[2], a[3:])
    elif a[1] == "rescore" and len(a) > 2:
        rescore(q, a[2], a[3:])
    elif a[1] == "attend" and len(a) > 2:
        attend(q, a[2], a[3:])
    elif a[1] == "list":
        for p in sorted(os.listdir(os.path.join(q, "plan", "bench")) if os.path.isdir(os.path.join(q, "plan", "bench")) else []):
            if p.endswith(".json"):
                r = json.load(open(os.path.join(q, "plan", "bench", p)))
                print("%-24s %-8s %-16s %s" % (r["name"], r["kind"], r["island"], r.get("refused") or r.get("job") or "asked"))
    elif a[1] == "show" and len(a) > 2:
        show(q, a[2], a[a.index("--json") + 1] if "--json" in a else None)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
