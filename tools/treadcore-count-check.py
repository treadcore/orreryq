#!/usr/bin/env python3
"""treadcore-count-check.py [TOOLS] -- what the fleet played is the same number before and after the pack.

    python3 -I tools/treadcore-count-check.py          the tools beside this file
    python3 -I tools/treadcore-count-check.py DIR      growth.py, fleet-archive.py and plans/treadcore-count.py of another folder

14 December 2026. A scratch queue of reads is counted, packed by the nightly pack's own code, and
counted again; then the tally file is thrown away and made again by reading the packs back.
"""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
root = tempfile.mkdtemp(prefix="count-check-")
q = os.path.join(root, "queue")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


spec = importlib.util.spec_from_file_location("count_growth", os.path.join(tools, "growth.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
g.machines = lambda q_: []
g.refresh = lambda q_, measure=False: None
HOME = os.path.join("fleet", "q-check")
n_done = [0]


def log(seeds, tag):
    """A game log of so many seeds: three games a seed, one meter line."""
    out = "running 1 test\n"
    for s in range(seeds):
        for t in range(3):
            out += "seed %s%x on naval: trial team %d, over false at 900 s, won by None\n  team 0 (trial): score 45.29, kills 20\n" % (tag, s, t)
    out += "brain_census: trial 55.44, baseline 36.95 (mean score a seat, %d seeds, every team in the trial seat); meter: %d seat-ticks, %d thinks, %d moves, 1 routes\n" % (
        seeds, 1000 * seeds, 100 * seeds, 10 * seeds)
    out += "brain_census: difference +1.00 a seat, standard error 0.00 over %d seeds (inside the noise); a seed:%s\n" % (seeds, " +1.00" * seeds)
    return out


def read(jid, files, age_days=3, host="boburner", sides=False):
    d = os.path.join(q, "results", jid, HOME, "out", jid, "20261201-101500")
    os.makedirs(d)
    for name, text in files.items():
        open(os.path.join(d, name), "w").write(text)
    open(os.path.join(d, "pooled.txt"), "w").write("every map +0.00\n")
    open(os.path.join(d, "run.env"), "w").write("HOST=%s\n" % host)
    if sides:
        open(os.path.join(d, "sides.json"), "w").write('{"x": 1}')
    t = time.time() - age_days * 86400
    for r_, ds, fs in os.walk(os.path.join(q, "results", jid), topdown=False):
        for x in fs + ds:
            os.utime(os.path.join(r_, x), (t, t))
    os.utime(os.path.join(q, "results", jid), (t, t))
    n_done[0] += 1
    os.makedirs(os.path.join(q, "done"), exist_ok=True)
    json.dump({"id": jid}, open(os.path.join(q, "done", "%d-%s.json" % (1700000000000 + n_done[0], jid)), "w"))


def count():
    a = subprocess.run([sys.executable, "-I", os.path.join(tools, "plans", "treadcore-count.py"), q], capture_output=True, text=True)
    rows = {}
    for l in a.stdout.splitlines():
        m = re.match(r"^(.+?)\s+logs +(\d+)  games +(\d+)  seat-ticks +(\d+)  thinks +(\d+)  moves +(\d+)$", l)
        if m:
            rows.setdefault(m.group(1), []).append([int(x) for x in m.groups()[1:]])
    return a, rows


def pack():
    out = sys.stdout
    sys.stdout = open(os.devnull, "w")
    try:
        g.purge(q, 1, True, kinds={"logs"}, by="count-check")
    finally:
        sys.stdout = out


os.makedirs(os.path.join(q, "plan"))
open(os.path.join(q, "events.jsonl"), "w").write(json.dumps({"t": "2026-12-01T00:00:00", "event": "start"}) + "\n")
json.dump({"proof": {"jobs": [], "pooled": {"jobs": []}}}, open(os.path.join(q, "plan", "state.json"), "w"))
read("w0001", {"g-1.log": log(12, "a"), "g-2.log": log(1, "b")})                 # 13 seeds, 39 games
read("e0002", {"g-3.log": log(12, "c")})                                         # 36 games
p1, p2 = log(12, "d"), log(12, "e")
read("h0003-p1", {"g-4.log": p1})
read("h0003-p2", {"g-5.log": p2})
read("h0003", {"g-4.log": p1, "g-5.log": p2}, host="pieces", sides=True)         # the copy: 72 games, once
read("pv0004", {"g-6.log": log(2, "f")})                                         # 6 games
read("w0005", {"g-7.log": log(3, "g")}, age_days=0)                              # 9 games, too new to pack
ALL = [7, 162, 54000, 5400, 540]            # logs (the two copies not counted), games, seat-ticks, thinks, moves
a, before = count()
claim("before any pack, the count is of the disk alone: 7 logs, 162 games, and the read made of pieces counted once",
      before.get("ALL PLAYED") == [ALL] and "2 more logs here are copies" in a.stdout)
pack()
left = sum(len([f for f in fs if f.startswith("g-")]) for _, _, fs in os.walk(os.path.join(q, "results")))
a, after = count()
claim("the pack took every log but the day's (1 left on the disk), and the count is the same to the unit", left == 1 and after.get("ALL PLAYED") == [ALL])
claim("the count says where: 9 games on the disk, 153 in the archive, and 2 copies there that are not play",
      after.get("all on the disk") == [[1, 9, 3000, 300, 30]] and after.get("all in the archive") == [[6, 153, 51000, 5100, 510]] and "2 more logs there are copies" in a.stdout)
kinds = {k: v[-1][1] for k, v in after.items() if k in ("weight trial", "read on", "held-out read", "proof read")}
claim("and of what kind: weight trials 39 + 9 games, read on 36, held-out 72, proof 6",
      after.get("weight trial") == [[1, 9, 3000, 300, 30], [2, 39, 13000, 1300, 130]] and kinds.get("read on") == 36 and kinds.get("held-out read") == 72 and kinds.get("proof read") == 6)
cp = os.path.join(q, "archive", "packs", "COUNTS.tsv")
first = open(cp).read()
os.remove(cp)
a, none = count()
claim("with the tally gone the count does not pass the archive over: it says the pack is not counted, and how to count it",
      "NOT COUNTED: 1 packs" in a.stdout and "fleet-archive.py" in a.stdout and "ALL COUNTED SO FAR" in a.stdout and "ALL PLAYED" not in none)
b = subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "counts"], capture_output=True, text=True)
claim("`counts` reads the pack back and writes the same rows the pack wrote as it packed", b.returncode == 0 and open(cp).read() == first)
b = subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "counts"], capture_output=True, text=True)
claim("asked again it reads nothing: a pack is counted once", "0 packs counted" in b.stdout and open(cp).read() == first)
# A later pack holds a log an earlier pack had: a copy, not play.
read("e0006", {"g-3.log": log(12, "c"), "g-8.log": log(1, "h")})
pack()
a, later = count()
claim("a log packed later whose bytes an earlier pack holds is a copy: the count rises by the one new log's 3 games only",
      later.get("ALL PLAYED") == [[8, 165, 55000, 5500, 550]] and "3 more logs there are copies" in a.stdout)
os.remove(cp)
subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "counts"], capture_output=True, text=True)
a, again = count()
claim("and both packs read back give that same count", again.get("ALL PLAYED") == [[8, 165, 55000, 5500, 550]])
shutil.rmtree(root, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
