#!/usr/bin/env python3
"""families-share-check.py [PLANNER] -- the families read is asked for though the queue has no room.

    python3 -I tools/plans/families-share-check.py            the planner beside this file
    python3 -I tools/plans/families-share-check.py PLANNER    another planner

14 December 2026: 36 candidates had passed their held-out reads and none had its families read, for
four days, because the queue never showed room. The planner's own family_jobs is called with the
share its pass would give it; nothing is queued anywhere.
"""
import base64, importlib.util, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
planner = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "treadcore.py")
spec = importlib.util.spec_from_file_location("fam_planner", planner)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def plan(cands, queued=()):
    p = m.Plan.__new__(m.Plan)
    p.q, p.pd, p.home, p.cfg = "/nonexistent", "/nonexistent/plan", "fleet/q-check", {"families": {"queue": True, "batch": 8}}
    p.state = {"families_n": 550, "families_queued": list(queued), "families_retried": {}}
    p.family_candidates = lambda: [("grove/w%05d" % (36000 + i), "a = %d" % i) for i in range(cands)]
    p.cpu_ready = lambda: [{"name": "here"}]
    p.cdir = lambda: "~/fleet/q-check/c/abc1234"
    p.short = lambda sha=None: "abc1234"
    p.after_host = lambda: "prep-{host}-abc1234"
    return p


src = open(planner).read()
in_pass = re.search(r"jobs \+= self\.family_jobs\((.+)\)\n", src)
arg = in_pass.group(1) if in_pass else ""


def share(p, want, planned):
    """What the planner's pass hands family_jobs, by its own line of code."""
    return eval(arg, {"self": p, "want": want, "len": len, "jobs": [None] * planned, "max": max})


# The morning of 14 December: 36 candidates wait, and the queue shows no room (want 0).
p = plan(36)
jobs = p.family_jobs(share(p, 0, 0))
names = [l.split("\t")[0] for j in jobs for l in base64.b64decode(re.search(r"echo (\S+) \| base64 -d > \$O/candidates.tsv", j["cmd"]).group(1)).decode().splitlines()]
claim("a queue with no room: the pass still asks for families reads (2 jobs, 16 candidates)", len(jobs) == 2 and len(names) == 16)
claim("each is a families job at high priority for any CPU machine, as before", bool(jobs) and all(j["kind"] == "families" and j["priority"] == "high" and j["needs"] == "cpu" for j in jobs))
claim("what it asked for is marked queued, so the next pass asks for the next", len(p.state["families_queued"]) == 16 and p.state["families_n"] == 552)
more = p.family_jobs(share(p, 0, 5))
claim("the next pass, with other jobs planned ahead of it and still no room: the next 16", len(more) == 2 and len(p.state["families_queued"]) == 32)
last = p.family_jobs(share(p, 0, 0))
claim("the third pass takes the four left, and the fourth asks for nothing", len(last) == 1 and len(p.state["families_queued"]) == 36 and p.family_jobs(share(p, 0, 0)) == [])
# Room in the queue is still shared as it was.
p = plan(100)
claim("with room for 20 the share is half of it, as before", len(p.family_jobs(share(p, 20, 0))) == 10)
p = plan(0)
claim("with no candidate waiting nothing is asked for, whatever the room", p.family_jobs(share(p, 0, 0)) == [] and p.family_jobs(share(p, 20, 0)) == [])
p = plan(36)
p.cpu_ready = lambda: []
claim("and with no machine that has the build, nothing is asked for", p.family_jobs(share(p, 0, 0)) == [])
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
