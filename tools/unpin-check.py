#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""unpin-check.py: what an acknowledged stranded job does, on a fake queue shaped like the one of
26 November, when Acknowledge all sent two islands' segments to CPU lanes that had no nvcc.
Exits 1 on the first claim false.

    python3 -I tools/unpin-check.py                      the keeper beside this file
    KEEPER=path/to/fleet-queue.py python3 -I tools/unpin-check.py   another (the code before, say)
"""

import glob
import importlib.util
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fleet_queue", os.environ.get("KEEPER") or os.path.join(HERE, "fleet-queue.py"))
fq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fq)

claims = 0


def claim(ok, what, got=None):
    global claims
    claims += 1
    print("%s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        print("      got: %r" % (got,))
        sys.exit(1)


d = tempfile.mkdtemp(prefix="unpin-check-")
cfg = {"hosts": [{"name": "whitewolf", "target": "-", "caps": ["cpu", "gpu", "php"], "paused": True},
                 {"name": "whitewolf-cuda", "target": "-", "caps": ["cuda"], "paused": True},
                 {"name": "saskatchewan-2", "target": "-", "caps": ["cpu", "fast", "php"]},
                 {"name": "macmini", "target": "-", "caps": ["cpu", "fast"]}],
       "poll_s": 1, "keep_awake": False, "sync_s": 0, "low_water": 0, "stranded_grace_s": 0}
with open(os.path.join(d, "config.json"), "w") as f:
    json.dump(cfg, f)
q = fq.Queue(d)
jobs = [
    # The segments of 26 November: pinned to the card's lane, with nowhere else they may run.
    {"id": "x-whitewolf-cuda-2959", "kind": "crucible", "needs": "host:whitewolf-cuda", "cmd": "true"},
    {"id": "x-whitewolf-cuda-2960", "kind": "crucible", "needs": "host:whitewolf-cuda", "after": ["x-whitewolf-cuda-2959"], "cmd": "true"},
    # A segment pinned to a CPU lane is still bound to its island: the rule is the kind, not the lane.
    {"id": "x-whitewolf-1", "kind": "crucible", "needs": "host:whitewolf", "cmd": "true"},
    # The shape watch: a net trained on that machine's card.
    {"id": "n-watch-1", "kind": "net", "needs": "host:whitewolf-cuda", "cmd": "true"},
    # That machine's build, which its other jobs wait on.
    {"id": "prep-whitewolf-c1", "kind": "prepare", "needs": "host:whitewolf", "cmd": "true"},
    # A census pinned to a CPU lane: Paul's rule of 3 November, acknowledged it goes to any CPU lane.
    {"id": "w100", "kind": "census", "needs": "host:whitewolf", "cmd": "true"},
    # A job that says where else it may run is moved by the keeper, unasked.
    {"id": "g1-promote", "kind": "promote", "needs": "host:whitewolf", "or": "cpu", "cmd": "true"},
]
for j in jobs:
    q.add(j)

moved = fq.rehome(q, cfg)
queued = lambda: {j["id"]: j for j in q.jobs_in("queue")}
flags = lambda: {(json.load(open(f)).get("key") or "")[len("stranded:"):]: json.load(open(f)) for f in glob.glob(os.path.join(d, "flags", "*-stranded.json"))}
events = lambda kind: [json.loads(l) for l in open(os.path.join(d, "events.jsonl")) if json.loads(l)["event"] == kind]

claim(moved == 1 and queued()["g1-promote"]["needs"] == "cpu" and queued()["g1-promote"]["moved_from"] == "whitewolf",
      "a job with an \"or\" is moved by the keeper itself, and raises no flag", (moved, queued()["g1-promote"]))
fl = flags()
# A paused machine's own build waits for its Resume, unflagged (16 December, rest-check.py).
claim(set(fl) == {"x-whitewolf-cuda-2959", "x-whitewolf-cuda-2960", "x-whitewolf-1", "n-watch-1", "w100"},
      "every pinned job with no \"or\" is flagged stranded, once; the machine's own build waits unflagged", sorted(fl))
for jid in ("x-whitewolf-cuda-2959", "x-whitewolf-1", "n-watch-1"):
    claim("let any machine take it" not in fl[jid]["text"] and "no other machine can run it" in fl[jid]["text"],
          "%s's flag does not offer to pass it on, and says why it cannot be" % jid, fl[jid]["text"])
claim("acknowledge this to let any machine take it" in fl["w100"]["text"],
      "the census's flag still offers what an acknowledgement does for it", fl["w100"]["text"])

n = q.ack("all", "operator")
claim(n == 5 and all(f.get("ack") for f in flags().values()), "Acknowledge all acknowledges all five", n)
qj = queued()
for jid, on in (("x-whitewolf-cuda-2959", "whitewolf-cuda"), ("x-whitewolf-cuda-2960", "whitewolf-cuda"), ("x-whitewolf-1", "whitewolf"),
                ("n-watch-1", "whitewolf-cuda"), ("prep-whitewolf-c1", "whitewolf")):
    claim(qj[jid]["needs"] == "host:" + on and "moved_from" not in qj[jid],
          "%s keeps its pin to %s: no CPU lane is given it" % (jid, on), qj[jid])
claim(qj["w100"]["needs"] == "cpu" and qj["w100"]["moved_from"] == "whitewolf",
      "the census is passed on to any CPU lane, as before", qj["w100"])
kept = {e["job"]: e for e in events("job kept")}
claim(set(kept) == {"x-whitewolf-cuda-2959", "x-whitewolf-cuda-2960", "x-whitewolf-1", "n-watch-1"}
      and all(e["by"] == "operator" and e["why"] for e in kept.values()),
      "each one kept says so in the event log, with who asked and why", kept)
claim([e["job"] for e in events("job unpinned")] == ["w100"], "and only the census is unpinned", [e["job"] for e in events("job unpinned")])

fq.rehome(q, cfg)
claim(len(flags()) == 5, "the keeper's next beat does not raise the acknowledged flags again", sorted(flags()))
claim(all(fq.fits(h, {"needs": "host:whitewolf-cuda"}) == (h["name"] == "whitewolf-cuda") for h in cfg["hosts"]),
      "and the segments are for whitewolf-cuda's lane alone, to run when it is resumed", [h["name"] for h in cfg["hosts"] if fq.fits(h, {"needs": "host:whitewolf-cuda"})])

shutil.rmtree(d)
print("an acknowledged stranded job: %d claims hold" % claims)
