#!/usr/bin/env python3
"""room-check.py [PLANNER] -- the queue's room is counted against what a working machine could take.

    python3 -I tools/plans/room-check.py            the planner beside this file
    python3 -I tools/plans/room-check.py PLANNER    another planner

14 December 2026: the planner read "no room" for four days with 15 jobs of work in a queue meant to
hold 22, because it counted the background job's pieces and builds for machines that do not exist.
The pass's own line of code for `want` is run over a queue made here; nothing is queued anywhere.
"""
import importlib.util, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
planner = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "treadcore.py")
spec = importlib.util.spec_from_file_location("room_planner", planner)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


src = open(planner).read()
line = re.search(r"\n(( +cpu_queued = .+\n)? +want = max\(0, self\.QUEUE_PER_MACHINE .+\n)", src)
code = "\n".join(l.strip() for l in line.group(1).strip("\n").split("\n")) if line else "want = None"


def job(i, needs="cpu", **more):
    return dict({"id": i, "needs": needs}, **more)


def want(hosts, jobs):
    """What the planner's pass reads as room, by its own lines of code."""
    p = m.Plan.__new__(m.Plan)
    p.hosts = hosts
    p.queue_jobs = lambda: list(jobs)
    p.ids = lambda *subs: [j["id"] for j in jobs]
    scope = {"self": p, "max": max, "len": len}
    exec(code, scope)
    return scope["want"]


plain = [{"name": n, "caps": ["cpu"]} for n in ("onega", "zambezi", "skagerrak", "ijssel", "pukaki")]
fast = [{"name": "macmini", "caps": ["cpu", "fast"]}]
per = m.Plan.QUEUE_PER_MACHINE
share = per * 6
# The morning of 14 December, in its proportions: 15 jobs of work, 19 background pieces, 3 builds for no machine.
work = [job("w%d" % i) for i in range(12)] + [job("e%d" % i, priority="high") for i in range(3)]
back = [job("h3139-p%d" % i, priority="low", background=True) for i in range(19)]
ghost = [job("prep-xianjiang-3055f51", "host:xianjiang"), job("prep-xianjiang-2dcff0b", "host:xianjiang"), job("prep-pukuki-3055f51", "host:pukuki")]
claim("an empty queue has room for %d a working machine (%d for six)" % (per, share), want(plain + fast, []) == share)
claim("15 jobs of work leave room for %d" % (share - 15), want(plain + fast, work) == share - 15)
claim("the background job's 19 pieces take none of the room", want(plain + fast, work + back) == share - 15)
claim("builds pinned to names no machine has take none of it", want(plain + fast, work + ghost) == share - 15)
claim("the morning's queue whole (15 of work, 19 background, 3 for no machine): room for %d, not 0" % (share - 15), want(plain + fast, work + back + ghost) == share - 15)
claim("a GPU lane's segments take none of it, as before", want(plain + fast, work + [job("x-boburner-cuda-%d" % i, "host:boburner-cuda") for i in range(6)]) == share - 15)
claim("a build for a working machine is work in hand", want(plain + fast, work + [job("prep-onega-32556a2", "host:onega")]) == share - 16)
claim("a job only a fast machine takes counts while one is at work", want(plain + fast, work + [job("pv0809", "fast")]) == share - 16)
claim("and not when none is (it waits for one, and the plain lanes are not full of it)", want(plain, work + [job("pv0809", "fast")]) == per * 5 - 15)
claim("a full queue is still full: %d jobs of work, room for 0" % share, want(plain + fast, [job("w%d" % i) for i in range(share)]) == 0)
claim("and never less than 0", want(plain + fast, [job("w%d" % i) for i in range(share + 9)]) == 0)
claim("no machine at work: no room, whatever is queued", want([], work) == 0)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
