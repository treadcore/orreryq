#!/usr/bin/env python3
"""growth-pack-check.py [GROWTH] -- which game logs the nightly pack takes, proved on a scratch queue.

    python3 -I tools/growth-pack-check.py                 the growth.py beside this file
    python3 -I tools/growth-pack-check.py PATH/growth.py  another (the one of before fails four claims)

14 December 2026. A held-out read has been four jobs since 5 November (h0802-p1 .. -p4), made one
census under the read's own id. The pack took neither the pieces nor the read made of them, and
23.8 GB of logs past their day stood on the Mac. The queue built here holds one of every case, and
each claim says which logs go and which stay. Then the pack is done for real, on the scratch queue
only: what was listed is in the pack, read back whole, and gone; every reading stays.

The same day: the trade rule reads a candidate's building, road and kills from these logs, so a made
read's logs go only where its side read is kept beside it (sides.json, the planner's). And the proof's
reads, the yardstick's and the bridge censuses are packed too (Paul: "Pack all three"), all but the
proof reads the proof still pools.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
tool = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "growth.py")
spec = importlib.util.spec_from_file_location("growth_under_test", tool)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
# The archive's own tool stands beside the growth.py of the repository, wherever the one under test is.
if not os.path.exists(os.path.join(os.path.dirname(tool), "fleet-archive.py")):
    sys.exit("fleet-archive.py must stand beside %s" % tool)
g.machines = lambda q: []   # no machine is asked anything by this check

q = tempfile.mkdtemp(prefix="growth-pack-check-")
HOME = os.path.join("fleet", "q-check")
DAY = 86400
now = time.time()
n_done = [0]


def read(jid, age_days, done=True, host="boburner", pooled=True, logs=3, sides=True):
    """A census's results as the keeper fetches them: STAMP/ with logs, the reading, and run.env."""
    d = os.path.join(q, "results", jid, HOME, "out", jid, "20261201-000000")
    os.makedirs(d)
    for i in range(logs):
        with open(os.path.join(d, "g-%d.log" % (1000 + i)), "w") as f:
            f.write("seed %s-%d on naval: trial team 0, over false at 900 s, won by None\n" % (jid, i) * 200)
    for name, text in (("trial.weights", "ore_reach=20\n"), ("base.weights", "\n"), ("run.env", "SEEDS=100\nHOST=%s\n" % host)):
        with open(os.path.join(d, name), "w") as f:
            f.write(text)
    if pooled:
        with open(os.path.join(d, "pooled.txt"), "w") as f:
            f.write("margin +0.10 +- 0.20 over 100 seeds\n")
    if host == "pieces" and sides:
        with open(os.path.join(d, "sides.json"), "w") as f:
            json.dump({"built": [0.1, 0.4, 100], "built_of": 21.0}, f)
    t = now - age_days * DAY
    for root, ds, fs in os.walk(os.path.join(q, "results", jid), topdown=False):
        for x in fs + ds:
            os.utime(os.path.join(root, x), (t, t))
    os.utime(os.path.join(q, "results", jid), (t, t))
    if done:
        n_done[0] += 1
        os.makedirs(os.path.join(q, "done"), exist_ok=True)
        with open(os.path.join(q, "done", "%d-%s.json" % (1700000000000 + n_done[0], jid)), "w") as f:
            json.dump({"id": jid}, f)


os.makedirs(os.path.join(q, "plan"))
read("h0001", 5)                                              # a whole read, as before 5 November
read("w0001", 5)
read("e0001", 0.2)                                            # a read-on of this morning
for i in (1, 2, 3, 4):
    read("h0002-p%d" % i, 2.2)                                # a read made two days ago ...
read("h0002", 2, done=False, host="pieces")                   # ... and the read itself: no job of its own
read("h0002-p2r1", 2.1)                                       # a piece asked a second time
for i in (1, 2, 3, 4):
    read("h0003-p%d" % i, 3)                                  # pieces three days old, the read made an hour ago
read("h0003", 0.04, done=False, host="pieces")
read("h0004-p1", 9)                                           # read ahead of time; the trial dropped; never made
read("h0004-p2", 9)
for i in (1, 2, 3, 4):
    read("h0005-p%d" % i, 4)                                  # made once, and the planner waits on it again
read("h0005", 4, done=False, host="pieces")
read("h0006", 4, done=False, host="boburner")                 # a whole read whose job is not in done
read("h0007-p1", 4, done=False)                               # a piece whose job is not in done ...
read("h0007", 4, done=False, host="pieces")                   # ... of a read made all the same
read("h0008-p1", 4)                                           # a read made, its side read not kept
read("h0008", 4, done=False, host="pieces", sides=False)
read("pv0001", 20)                                            # a proof read of an old pool, the yardstick, a bridge
read("rt0001", 20)
read("bridge-001-c", 20)
read("bridge-001-s", 20)
read("pv0002", 3)                                             # proof reads the proof still pools, three days on
read("pv0003", 2)
read("pv0004", 0.1)                                           # a proof read of this morning, of no pool
read("rt0002", 5, done=False)                                 # a yardstick read whose job is not in done
read("r0001", 40)                                             # a run: its reports read its logs
with open(os.path.join(q, "plan", "state.json"), "w") as f:
    json.dump({"held_split": {"h0005": {"trial": "w0009"}}, "held_merged": {"h0002": "x", "h0003": "x"},
               "proof": {"jobs": ["pv0003"], "pooled": {"jobs": ["pv0002", "pv0003"]}}}, f)

plan = g.plan_purge(q, 1, {"logs"})
item = [i for i in plan["items"] if i["kind"] == "logs"]
listed = sorted({p.split(os.sep)[1] for p in item[0]["paths"]}) if item else []
claims = []


def claim(text, ok):
    claims.append(ok)
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


claim("a whole read and a first read past the day are packed, as before", "h0001" in listed and "w0001" in listed)
claim("a read of this morning keeps its logs", "e0001" not in listed)
claim("the four pieces of a read made two days ago are packed", all("h0002-p%d" % i in listed for i in (1, 2, 3, 4)))
claim("a piece asked a second time is packed with them", "h0002-p2r1" in listed)
claim("the read made of them is packed, though no job of its own is in done", "h0002" in listed)
claim("a read made an hour ago keeps its logs, and so do its pieces, three days old", not any(j.startswith("h0003") for j in listed))
claim("a piece whose read was never made keeps its logs, however old", not any(j.startswith("h0004") for j in listed))
claim("a read the planner waits on keeps its logs, and its pieces theirs", not any(j.startswith("h0005") for j in listed))
claim("a whole read whose job is not in done is not taken for one made of pieces", "h0006" not in listed)
claim("a piece whose own job is not in done keeps its logs", "h0007-p1" not in listed)
claim("a made read whose side read is not kept beside it keeps its logs, and its pieces theirs", not any(j.startswith("h0008") for j in listed))
claim("a proof read of an old pool, a yardstick read and both bridge censuses are packed, past the day", all(j in listed for j in ("pv0001", "rt0001", "bridge-001-c", "bridge-001-s")))
claim("a proof read the proof still pools keeps its logs, three days old", "pv0002" not in listed and "pv0003" not in listed)
claim("a proof read of this morning keeps its logs", "pv0004" not in listed)
claim("a yardstick read whose job is not in done keeps its logs", "rt0002" not in listed)
claim("a run keeps its logs: its reports read them", "r0001" not in listed)
claim("only game logs are listed", bool(item) and all(os.path.basename(p).startswith("g-") and p.endswith(".log") for p in item[0]["paths"]))

# The pack done, on the scratch queue: what was listed is held, read back, and gone; the readings stay.
want = set(item[0]["paths"]) if item else set()
with open(os.path.join(q, "events.jsonl"), "w"):
    pass
g.refresh = lambda q_, measure=False: None   # the page's document is not this check's business
out = sys.stdout
sys.stdout = open(os.devnull, "w")
try:
    g.purge(q, 1, True, kinds={"logs"}, by="growth-pack-check")
finally:
    sys.stdout = out
rows = {}
mp = os.path.join(q, "archive", "packs", "MANIFEST.tsv")
if os.path.exists(mp):
    for l in open(mp):
        c = l.rstrip("\n").split("\t")
        if len(c) == 4:
            rows[c[3]] = c
claim("every log listed is in the pack's manifest, and nothing else is", set(rows) == want and bool(want))
claim("every log listed is gone from the queue", bool(want) and not any(os.path.exists(os.path.join(q, p)) for p in want))
kept = [os.path.join(q, "results", j, HOME, "out", j, "20261201-000000", f) for j in listed for f in ("pooled.txt", "trial.weights", "base.weights", "run.env")]
claim("every reading stays: pooled.txt, the weights and run.env of each read packed", bool(kept) and all(os.path.exists(p) for p in kept))
left = [j for j in ("e0001", "h0003", "h0003-p1", "h0004-p1", "h0005", "h0005-p1", "h0006", "h0007-p1", "pv0002", "pv0003", "pv0004", "rt0002", "r0001", "h0008", "h0008-p1")
        if len([f for f in os.listdir(os.path.join(q, "results", j, HOME, "out", j, "20261201-000000")) if f.startswith("g-")]) == 3]
claim("every log not listed is still in its place", len(left) == 15)
plan2 = g.plan_purge(q, 1, {"logs"})
claim("a second pack finds nothing to do", not [i for i in plan2["items"] if i["kind"] == "logs"])

# The machines' outputs, taken the same night (28 December). A machine answers with three: one of a
# finished job the Mac holds, one of a job not finished, one the Mac never fetched.
class Said:
    returncode = 0
    stdout = "".join("O 1000 /home/user/fleet/q-check/out/%s\n" % j for j in ("w0001", "h0006", "never-fetched"))


g.machines = lambda q: [("box", "user@box")]
g.remote = lambda target, cmd, timeout, stdin=None: Said
outs = [i for i in g.plan_purge(q, 1, {"outs"})["items"] if i["kind"] == "outs" and i["place"] == "box"]
claim("of a machine's outputs past the keep, only a finished job's whose results the Mac holds is listed",
      len(outs) == 1 and outs[0]["paths"] == ["/home/user/fleet/q-check/out/w0001"])
asked = []
purge_real = g.purge
g.purge = lambda q, keep, do, kinds=None, by=None: asked.append((keep, do, kinds, by))
g.main([q, "pack-logs"])
claim("the nightly pack asks for the logs and the machines' outputs, past a day, and says so",
      asked[-1][:3] == (1, True, {"logs", "outs", "chess"}) and "fetched outputs" in asked[-1][3])
with open(os.path.join(q, "tuning.json"), "w") as f:
    json.dump({"pack_outs": 0}, f)
g.main([q, "pack-logs"])
claim("pack_outs 0 in tuning.json: no machine's outputs", asked[-1][2] == {"logs", "chess"} and "outputs" not in asked[-1][3])
with open(os.path.join(q, "tuning.json"), "w") as f:
    json.dump({"pack_outs": 0, "pack_chess": 0}, f)
g.main([q, "pack-logs"])
claim("and pack_chess 0 with it: the logs alone, as before", asked[-1][2] == {"logs"})
os.remove(os.path.join(q, "tuning.json"))

# Parliament Chess's label shards (28 December): forty generations decided, the window's reach kept.
os.makedirs(os.path.join(q, "parliament"))
with open(os.path.join(q, "parliament", "generations.json"), "w") as f:
    json.dump([{"name": "g%03d" % i} for i in range(1, 41)], f)


def chess(jid, files, done=True):
    d = os.path.join(q, "results", jid, "pc-out", jid)
    os.makedirs(d)
    for name in files:
        with open(os.path.join(d, name), "w") as f:
            f.write("x" * 500)
    if done:
        open(os.path.join(q, "done", "9-%s.json" % jid), "w").close()


chess("pc-g005-label-001", ["shard.jsonl.gz", "summary.json"])
chess("pc-g005-label-002", ["shard.jsonl.gz", "summary.json"], done=False)
chess("pc-g005-gauntlet-001", ["pc-g005-gauntlet-001-g01-s1.json", "summary.json"])
chess("pc-g005-train", ["net2.json"])
chess("pc-g008-label-001", ["shard.jsonl.gz", "summary.json"])
chess("pc-g009-label-001", ["shard.jsonl.gz", "summary.json"])
item = [i for i in g.plan_purge(q, 1, {"chess"})["items"] if i["kind"] == "chess"]
paths = item[0]["paths"] if item else []
claim("a finished label job's shard, more than 32 generations behind the newest decided, is listed: g005 and g008 of forty",
      sorted(paths) == [os.path.join("results", j, "pc-out", j, "shard.jsonl.gz") for j in ("pc-g005-label-001", "pc-g008-label-001")])
claim("a shard inside the window's reach, a job not finished, the games, the nets and the summaries are not",
      not any(x in p for p in paths for x in ("g009", "label-002", "gauntlet", "train", "summary")))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    purge_real(q, 1, True, kinds={"chess"}, by="growth-pack-check")
rows = {l.rstrip("\n").split("\t")[3] for l in open(os.path.join(q, "archive", "packs", "MANIFEST.tsv")) if "\t" in l}
claim("the shards listed are in a pack's manifest and gone from the queue, and what was not listed stands",
      all(p in rows and not os.path.exists(os.path.join(q, p)) for p in paths) and bool(paths)
      and all(os.path.exists(os.path.join(q, "results", j, "pc-out", j, n)) for j, n in (
          ("pc-g005-label-001", "summary.json"), ("pc-g005-label-002", "shard.jsonl.gz"), ("pc-g009-label-001", "shard.jsonl.gz"),
          ("pc-g005-gauntlet-001", "pc-g005-gauntlet-001-g01-s1.json"), ("pc-g005-train", "net2.json"))))

shutil.rmtree(q, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
