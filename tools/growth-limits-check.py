#!/usr/bin/env python3
"""growth-limits-check.py [TOOLS] -- the Mac's queue as two places with a limit each, proved on a scratch queue.

    python3 -I tools/growth-limits-check.py            the tools beside this file
    python3 -I tools/growth-limits-check.py DIR        growth.py, fleet-archive.py and flags.py of another folder

14 December 2026. One limit covered the working store and the archive together. Here a small queue
is filled a megabyte at a time, with the limits set in megabytes, and each claim says which place
warns, what its flag says, and what ends it. No machine is asked anything.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here


def mod(name):
    spec = importlib.util.spec_from_file_location("limits_" + name.replace("-", "_"), os.path.join(tools, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g, fa, fl = mod("growth"), mod("fleet-archive"), mod("flags")
g.machines = lambda q: []
# The Mac's own lane is this computer's ~/fleet, not the scratch queue's: left out of what is judged.
q = os.path.join(tempfile.mkdtemp(prefix="growth-limits-check-"), "queue")
MB = 1024 * 1024
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def fill(rel, mb):
    p = os.path.join(q, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(os.urandom(64) * (mb * MB // 64))


def tune(**kw):
    with open(os.path.join(q, "tuning.json"), "w") as f:
        json.dump(kw, f)


def measure():
    sz = g.sizes(q)
    mine = {p["where"]: p for p in sz["places"] if p["path"].startswith(q)}
    return sz, mine, [w for w in sz["warnings"] if w.startswith("mac: the queue's working store ") or w.startswith("mac: the archive ")]


def open_flags():
    out = []
    for f in sorted(os.listdir(os.path.join(q, "flags"))) if os.path.isdir(os.path.join(q, "flags")) else []:
        j = json.load(open(os.path.join(q, "flags", f)))
        if not j.get("ack"):
            out.append(j)
    return out


for d in ("plan", "lanes", "queue", "running", "done", "flags"):
    os.makedirs(os.path.join(q, d))
fill("results/w0001/g-1.log", 3)
for n in (1, 2, 3):
    fill("archive/packs/PACK-%03d.tar.xz" % n, 2)
with open(os.path.join(q, "archive", "packs", "MANIFEST.tsv"), "w") as f:
    f.write("PACK-001.tar.xz\tabc\t1\tresults/x\n")
fill("archive/trials/t.bin", 1)

# 1. Everything under its limit: the working store 3 MB of 20, three packs of 2 MB on a 10 MB disc.
tune(work_warn_gb=0.020, disc_gb=0.010, size_warn_gb=40)
sz, mine, warns = measure()
work, arch = mine.get("the queue's working store"), mine.get("the archive")
claim("the Mac's queue is two places: the working store and the archive", bool(work) and bool(arch))
claim("the working store does not count the archive (3 MB of results, not 10)", work and 2.5 * MB < work["bytes"] < 4.5 * MB)
claim("the archive counts its packs and all else it holds (7 MB)", arch and 6.5 * MB < arch["bytes"] < 8.5 * MB)
claim("under both limits nothing warns", not warns and not work["over"] and not arch["over"])

# 2. The pack stops working: the working store passes its limit, the archive is as it was.
fill("results/h0001/g-1.log", 20)
sz, mine, warns = measure()
claim("the working store over its limit warns, and names its own limit, not the machines'", len(warns) == 1 and warns[0].startswith("mac: the queue's working store holds") and "over the 0 GB limit" in warns[0] and mine["the queue's working store"].get("limit_gb") == 0.020)
claim("the archive does not warn for it", not mine["the archive"]["over"])
g.raise_flags(q, sz)
g.raise_flags(q, sz)
fs = open_flags()
claim("one flag goes up for the working store, once", len(fs) == 1 and fs[0]["key"].startswith("size:mac:the queue's working store:"))

# 3. The archive fills a disc: 3 packs of 2 MB fit 10 MB; three more do not.
for n in (4, 5, 6):
    fill("archive/packs/PACK-%03d.tar.xz" % n, 2)
d = fa.disc(q)
claim("six packs of 2 MB on a 10 MB disc: the first four are the disc, and it is full", d["full"] and d["take"] == ["PACK-%03d.tar.xz" % n for n in (1, 2, 3, 4)])
sz, mine, warns = measure()
aw = [w for w in warns if w.startswith("mac: the archive ")]
claim("the archive warns, and names the packs to burn and the words to say after", len(aw) == 1 and "burn PACK-001 to PACK-004" in aw[0] and "burned PACK-001 PACK-004" in aw[0])
g.raise_flags(q, sz)
g.raise_flags(q, sz)
fs = open_flags()
claim("one flag for the disc, beside the working store's: two open", len(fs) == 2 and any(f["key"] == "size:mac:the archive:PACK-004" for f in fs))

# 4. The sweep keeps both: neither is "superseded" by the other.
with open(os.path.join(q, "plan", "growth.json"), "w") as f:
    json.dump({"sizes": sz}, f)
with open(os.path.join(q, "keeper.beat"), "w") as f:
    f.write(str(time.time()))
with open(os.path.join(q, "keeper.json"), "w") as f:
    json.dump({"t": time.time(), "pid": os.getpid()}, f)
with open(os.path.join(q, "config.json"), "w") as f:
    json.dump({"hosts": []}, f)
fleet = fl.Fleet(q, None)
fleet.beating = True
newest = {}
for j in fs:
    kp = j["key"].split(":")
    newest["%s: %s" % (kp[1], kp[2])] = j["id"]
verdicts = {j["key"]: fl.judge(j, fleet, newest) for j in fs}
claim("the sweep lets both flags stand: two places, a flag each", all(not v[0] for v in verdicts.values()) and len(verdicts) == 2)
claim("what the archive's flag asks is the burning, and it says nothing is removed", any("burn PACK-001 to PACK-004" in v[2] and "removes nothing" in v[2] for v in verdicts.values()))

# 5. The disc burned and said so: the count begins again, the flag is over, no pack is gone.
r = subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "burned", "PACK-001", "PACK-004", "disc", "1"], capture_output=True, text=True)
rows = fa.burned_rows(q)
import hashlib
want = hashlib.sha256(open(os.path.join(q, "archive", "packs", "PACK-002.tar.xz"), "rb").read()).hexdigest()
claim("burned PACK-001 PACK-004 writes a row a pack, with the pack's own sha256 and the disc's label", len(rows) == 4 and rows["PACK-002.tar.xz"][0] == want and rows["PACK-002.tar.xz"][3] == "disc 1")
claim("it removes nothing: all six packs are still there", len([f for f in os.listdir(os.path.join(q, "archive", "packs")) if f.startswith("PACK-")]) == 6)
d = fa.disc(q)
claim("the count begins again at PACK-005: two packs waiting, not a disc", d["waiting"] == ["PACK-005.tar.xz", "PACK-006.tar.xz"] and not d["full"])
sz, mine, warns = measure()
claim("the archive no longer warns; the working store still does", not mine["the archive"]["over"] and len(warns) == 1 and warns[0].startswith("mac: the queue's working store"))
with open(os.path.join(q, "plan", "growth.json"), "w") as f:
    json.dump({"sizes": sz}, f)
fleet = fl.Fleet(q, None)
fleet.beating = True
verdicts = {j["key"]: fl.judge(j, fleet, newest) for j in fs}
claim("the sweep finds the disc's flag over and the working store's standing", verdicts["size:mac:the archive:PACK-004"][0] and not [v for k, v in verdicts.items() if "working store" in k][0][0])
r2 = subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "burned", "PACK-001", "PACK-004"], capture_output=True, text=True)
claim("said twice, burned writes nothing twice", len(open(os.path.join(q, "archive", "packs", "BURNED.tsv")).readlines()) == 4)

# 6. The pack works again: the working store falls under its limit and its flag is over.
os.remove(os.path.join(q, "results", "h0001", "g-1.log"))
sz, mine, warns = measure()
with open(os.path.join(q, "plan", "growth.json"), "w") as f:
    json.dump({"sizes": sz}, f)
fleet = fl.Fleet(q, None)
fleet.beating = True
verdicts = {j["key"]: fl.judge(j, fleet, newest) for j in fs}
claim("with the logs packed, nothing warns and both flags are over", not warns and all(v[0] for v in verdicts.values()))

shutil.rmtree(os.path.dirname(q), ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
