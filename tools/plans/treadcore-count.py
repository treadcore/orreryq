#!/usr/bin/env python3
"""How much a fleet queue has played and trained (LAB-REPORT-BRAIN.md 111).

    python3 -I tools/plans/treadcore-count.py ~/code/treadcore/build/queue/NAME

It reads what the queue has fetched back, never a host:

- every census log (results/JOB/**/g-*.log): a game is a line
  `seed S on MAP: trial team T, over ...`; the seat-ticks, thinks and moves
  are the job's own meter line (`brain_census: trial ... meter:`);
- every net round's trainer log (results/train-NNN/**/train.log): its
  training samples times its epochs;
- events.jsonl: the jobs done by host and kind, and the seconds each host
  was busy.

A job still running is not counted until its results are fetched.

THE ARCHIVE IS COUNTED TOO (14 December 2026). A game log is packed into QUEUE/archive/packs a day
after its read is done and leaves the disk, so from 6 November this counted about a day of play and
printed it as the whole. Each pack's count is kept as it is packed (archive/packs/COUNTS.tsv, written
by growth.py pack-logs; fleet-archive.py QUEUE counts for the packs made before that), and the table
here is the disk's, the archive's, and both. A pack with no count yet is said, not passed over.
"""
import collections
import glob
import hashlib
import json
import os
import re
import sys

q = sys.argv[1]
GAME = re.compile(r"^seed \S+ on \S+: trial team \d+, over")
METER = re.compile(r"^brain_census: trial .*meter: (\d+) seat-ticks, (\d+) thinks, (\d+) moves")
KIND = (("w", "weight trial"), ("e", "read on"), ("h", "held-out read"), ("f", "family read"), ("j", "net judge"))


def kind_of(job):
    """The kind of read a job is; the same words as the archive's count (fleet-archive.py count_kind)."""
    if job.startswith("pv") and job[2:3].isdigit():
        return "proof read"
    if job.startswith("rt") and job[2:3].isdigit():
        return "yardstick read"
    if job.startswith("bridge-"):
        return "bridge census"
    for letter, word in KIND:
        if job[:1] == letter and job[1:2].isdigit():
            return word
    return "other"


by = collections.defaultdict(lambda: [0, 0, 0, 0, 0])  # kind -> logs, games, seat-ticks, thinks, moves
seen, copies_here = set(), 0
for f in sorted(glob.glob(os.path.join(q, "results", "*", "**", "g-*.log"), recursive=True)):
    job = os.path.relpath(f, os.path.join(q, "results")).split(os.sep)[0]
    data = open(f, "rb").read()
    # A log is play once: a held-out read made of pieces before 14 December is a second copy of theirs.
    digest = hashlib.sha256(data).digest()
    if digest in seen:
        copies_here += 1
        continue
    seen.add(digest)
    b = by[kind_of(job)]
    b[0] += 1
    for line in data.decode("utf-8", "replace").splitlines():
        if GAME.match(line):
            b[1] += 1
        m = METER.match(line)
        if m:
            b[2] += int(m[1]); b[3] += int(m[2]); b[4] += int(m[3])
total = [sum(v[i] for v in by.values()) for i in range(5)]
ROW = "%-18s logs %8d  games %9d  seat-ticks %16d  thinks %14d  moves %13d"
print("on the disk (reads of the last day or so, and what is never packed%s):" % (
    "; %d more logs here are copies of these and are not play" % copies_here if copies_here else ""))
for k, v in sorted(by.items()) + [("all on the disk", total)]:
    print(ROW % (k, *v))

# The archive: a row a pack and a kind in COUNTS.tsv.
packs = os.path.join(q, "archive", "packs")
arch = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
counted, copies = set(), 0
try:
    for line in open(os.path.join(packs, "COUNTS.tsv")):
        c = line.rstrip("\n").split("\t")
        if len(c) == 8 and c[2].isdigit():
            counted.add(c[0])
            copies += int(c[7])
            for i in range(5):
                arch[c[1]][i] += int(c[2 + i])
except OSError:
    pass
here = sorted(f for f in (os.listdir(packs) if os.path.isdir(packs) else []) if f.startswith("PACK-") and f.endswith(".tar.xz"))
atotal = [sum(v[i] for v in arch.values()) for i in range(5)]
if counted:
    print("in the archive (%d packs%s):" % (len(counted), "; %d more logs there are copies of these and are not play" % copies if copies else ""))
    for k, v in sorted(arch.items()) + [("all in the archive", atotal)]:
        if any(v):
            print(ROW % (k, *v))
missing = [p for p in here if p not in counted]
if missing:
    print("NOT COUNTED: %d packs of the archive have no count yet (%s%s): python3 -I tools/fleet-archive.py %s counts" % (
        len(missing), missing[0][:8], " to " + missing[-1][:8] if len(missing) > 1 else "", q))
both = [a + b for a, b in zip(total, atotal)]
print(ROW % ("ALL PLAYED" if not missing else "ALL COUNTED SO FAR", *both))
print("game time %.0f hours (900 s a game)" % (both[1] * 900 / 3600))

for f in sorted(glob.glob(os.path.join(q, "results", "train-*", "**", "train.log"), recursive=True)):
    text = open(f, errors="replace").read()
    n = re.search(r"training on (\d+)", text)
    e = re.findall(r"^bc: epoch +(\d+):", text, re.M)
    if n and e:
        print("%s  %d samples x %d epochs = %d sample-steps" % (
            os.path.relpath(f, q).split(os.sep)[1], int(n[1]), int(e[-1]), int(n[1]) * int(e[-1])))

ev = [json.loads(line) for line in open(os.path.join(q, "events.jsonl"))]
done = [e for e in ev if e.get("event") == "done"]
if done:
    print("from %s to %s, %d jobs done" % (ev[0]["t"], done[-1]["t"], len(done)))
jobs = collections.Counter((e["host"], e["kind"]) for e in done)
busy = collections.Counter()
for e in done:
    busy[e["host"]] += e.get("seconds", 0)
for host in sorted(busy):
    kinds = ", ".join("%s %d" % (k, n) for (h, k), n in sorted(jobs.items()) if h == host)
    print("  %-10s busy %4.1f h  (%s)" % (host, busy[host] / 3600, kinds))
