#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""forecast-check.py: the Timeline's forecast, Plan.deal, against the queue of 26 November, when
the hold had paused whitewolf and columbia and the forecast dealt them the queue's first jobs.
No queue is touched:  python3 -I tools/plans/forecast-check.py   Exits 1 on the first claim false."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("treadcore_plan", os.path.join(HERE, "treadcore.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

claims = 0


def claim(ok, what, got=None):
    global claims
    claims += 1
    print("%s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        print("      got: %r" % (got,))
        sys.exit(1)


class Plan(m.Plan):
    def __init__(self, hosts):
        self.qcfg = {"hosts": hosts}


# The lanes as config.json held them at 21:24 on 26 November, with the two the hold had paused.
hosts = [{"name": "columbia", "caps": ["cpu", "php"], "paused": True},
         {"name": "macmini", "caps": ["cpu", "fast"]},
         {"name": "whitewolf", "caps": ["cpu", "gpu", "php"], "paused": True},
         {"name": "whitewolf-cuda", "caps": ["cuda"]},
         {"name": "saskatchewan", "caps": ["cpu", "fast", "php"]},
         {"name": "calber-cuda", "caps": ["cuda"], "paused": True},
         {"name": "bare"}]
dur = lambda k: 10.0


def deal(jobs, free):
    future = {}
    dealt, at = Plan(hosts).deal(jobs, dict(free), dur, future)
    return dealt, at, future


# Every lane idle but saskatchewan, eight minutes into its job; whitewolf finishing the one in hand.
free = {"columbia": 0.0, "macmini": 4.0, "whitewolf": 3.0, "whitewolf-cuda": 0.0, "saskatchewan": 8.0, "calber-cuda": 0.0, "bare": 6.0}
jobs = [{"id": "w1"}, {"id": "e2", "needs": "cpu"}, {"id": "p3", "needs": "php"}, {"id": "w4", "needs": "fast"},
        {"id": "x-whitewolf-cuda-1", "needs": "host:whitewolf-cuda"}, {"id": "x-calber-cuda-1", "needs": "host:calber-cuda"},
        {"id": "x-gone-1", "needs": "host:bosporus"}]
dealt, at, future = deal(jobs, free)

claim(not {"columbia", "whitewolf"} & set(dealt.values()), "a paused lane is dealt nothing, free or not", dealt)
claim(dealt["w1"] == "macmini" and at["w1"] == [4.0, 14.0], "the first job goes to the lane that will really take it first", (dealt.get("w1"), at.get("w1")))
claim(dealt["e2"] == "bare" and at["e2"] == [6.0, 16.0], "a lane that names no caps is a CPU lane, as the keeper reads it", (dealt.get("e2"), at.get("e2")))
claim(dealt["p3"] == "saskatchewan", "a php job skips both paused php lanes for the one that is not", dealt.get("p3"))
claim(dealt["w4"] == "macmini" and at["w4"] == [14.0, 24.0], "a fast job waits its turn behind the job dealt before it", (dealt.get("w4"), at.get("w4")))
claim(dealt["x-whitewolf-cuda-1"] == "whitewolf-cuda", "a segment pinned to a lane that is not paused is dealt there", dealt)
claim("x-calber-cuda-1" not in dealt and "x-calber-cuda-1" not in at, "a segment pinned to a paused lane is dealt nowhere: it waits for Resume", dealt)
claim("x-gone-1" not in dealt, "nor one pinned to a machine the queue no longer has", dealt)
claim(not future.get("columbia") and not future.get("whitewolf"), "and the paused rows carry no forecast", future)

# The job in hand is the caller's to draw, before the deal; the deal leaves it where it is.
future = {"whitewolf": [[0.0, 3.0, "read"]]}
Plan(hosts).deal(jobs, dict(free), dur, future)
claim(future["whitewolf"] == [[0.0, 3.0, "read"]], "the job a paused lane is finishing stays on its row, with nothing after it", future["whitewolf"])

# Resume: the same lanes, nothing paused, and the forecast deals them work as before.
for h in hosts:
    h.pop("paused", None)
dealt, at, future = deal(jobs, free)
claim(dealt["w1"] == "columbia" and dealt["e2"] == "whitewolf" and dealt["x-calber-cuda-1"] == "calber-cuda",
      "resumed, the freest lane is dealt first again, and the pinned segment is dealt its own lane", dealt)

print("the forecast: %d claims hold" % claims)
