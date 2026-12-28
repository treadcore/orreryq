#!/usr/bin/env python3
"""proof-held-check.py [PLANNER] -- a line's proof held back for hours is flagged, with what holds it.

    python3 -I tools/plans/proof-held-check.py                the planner beside this file, flags.py above it
    python3 -I tools/plans/proof-held-check.py PLANNER FLAGS  another planner and another flags.py

14 December 2026. Six generations stood on the line for nine days and no proof was asked; nothing
said so. Each case here is a scratch queue and a planner built over it without its queue's files.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
planner = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "treadcore.py")
flags_py = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(here), "flags.py")


def mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


tc, fl = mod(planner, "planner_held"), mod(flags_py, "flags_held")
root = tempfile.mkdtemp(prefix="proof-held-check-")
HEAD = "3055f51949974cfa09cf0934de7c296b49c06320"
SHORT = HEAD[:7]
H = 3600
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def stamp(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t))


def case(name, hosts, built, proof=None, stood_h=240, auto=True, unreachable=(), failed=(), queued=(), promotions=6):
    q = os.path.join(root, name)
    os.makedirs(os.path.join(q, "lanes"))
    os.makedirs(os.path.join(q, "plan"))
    p = tc.Plan.__new__(tc.Plan)
    p.q, p.pd, p.home, p.name = q, os.path.join(q, "plan"), "fleet/q-check", "check"
    p.hosts = [{"name": n, "caps": ["cpu"]} for n in hosts]
    p.cfg = {"auto": auto, "weights": {"held_seeds": 400}}
    p.raised = []
    p.state = {"local_line": {"commit": HEAD, "promotions": ["r%04d" % i for i in range(promotions)], "since": stamp(time.time() - stood_h * H)}}
    if proof is not None:
        p.state["proof"] = proof
    sets = {"done": {"prep-%s-%s" % (m, SHORT) for m in built}, "failed": set(failed), "stopped": set(), "queue": set(queued), "running": set()}
    p.ids = lambda *dirs: set().union(*[sets[d] for d in dirs])
    p.short = lambda sha=None: SHORT
    p.prep_id = lambda host: "prep-%s-%s" % (host, SHORT)
    p.flag = lambda kind, text, key=None, progress=False: p.raised.append({"kind": kind, "text": text, "key": key, "progress": progress})
    for n in hosts:
        f = os.path.join(q, "lanes", n + ".json")
        json.dump({"host": n, "state": "unreachable" if n in unreachable else "running"}, open(f, "w"))
        if n in unreachable:
            os.utime(f, (time.time() - 2 * 86400,) * 2)
    return p


now = time.time()
# 1. The fault of 4 to 14 December, as the planner of 13 December would have met it with this flag:
#    a machine in the queue that answers and has no build (its build failed), ten days on.
p = case("nobuild", ["mac", "boburner", "slow"], built=["mac", "boburner"], proof={"last_at": now - 220 * H}, failed=["prep-slow-" + SHORT])
why = p.proof_held()
f = p.raised[0] if p.raised else {}
claim("six generations, no proof for 220 hours, one machine without the build: a flag for a person", len(p.raised) == 1 and f["kind"] == "proof" and not f["progress"])
claim("it says how many stand, since when, and names the machine and its log", "6 generations stand on the line " + SHORT in f.get("text", "") and "(220 hours)" in f.get("text", "")
      and "slow has no build of the line" in f.get("text", "") and "prep-MACHINE-" + SHORT in f.get("text", ""))
p.proof_held()
claim("its key is the line and the reason, so a second pass asks for the same flag, not a new one", len({x["key"] for x in p.raised}) == 1 and f["key"] == "proof-held:%s:build:slow" % HEAD[:12])

# 2. Under the hours: nothing.
p = case("fresh", ["mac", "slow"], built=["mac"], proof={"last_at": now - 5 * H})
claim("five hours since the last proof: not yet", p.proof_held() is None and not p.raised)

# 3. A machine that cannot be reached holds nothing (the gate passes over it), so nothing is flagged for it.
p = case("unreached", ["mac", "boburner", "typo"], built=["mac", "boburner"], proof={"last_at": now - 30 * H}, unreachable=["typo"])
claim("a machine that cannot be reached is not what holds the proof, and is not named", p.proof_held() is None and not p.raised)

# 4. No CPU machine has the build at all.
p = case("none", ["mac", "boburner"], built=[], proof={"last_at": now - 8 * H})
p.proof_held()
claim("no machine with the build: said as that, not as a list of every machine", len(p.raised) == 1 and "no CPU machine in the queue has the build" in p.raised[0]["text"] and p.raised[0]["key"].endswith(":no-build"))

# 5. Reads asked and never back.
p = case("stuck", ["mac"], built=["mac"], proof={"last_at": now - 30 * H, "asked_at": now - 7 * H, "jobs": ["pv0900", "pv0901"]}, queued=["pv0900", "pv0901"])
p.proof_held()
claim("reads asked seven hours ago and not back: the flag names them", len(p.raised) == 1 and "pv0900, pv0901" in p.raised[0]["text"] and p.raised[0]["key"].endswith(":reads"))
p = case("inflight", ["mac"], built=["mac"], proof={"last_at": now - 30 * H, "asked_at": now - 0.3 * H, "jobs": ["pv0900"]}, queued=["pv0900"])
claim("reads asked twenty minutes ago, after thirty idle hours: the clock is the asking, and nothing is flagged", p.proof_held() is None and not p.raised)

# 6. Not this flag's business.
p = case("manual", ["mac", "slow"], built=["mac"], proof={"last_at": now - 99 * H}, auto=False)
claim("auto mode off: a person's choice, no flag", p.proof_held() is None and not p.raised)
p = case("noline", ["mac", "slow"], built=["mac"], proof={"last_at": now - 99 * H}, promotions=0)
claim("no generation on the line: nothing to prove, no flag", p.proof_held() is None and not p.raised)
p = case("ready", ["mac", "boburner"], built=["mac", "boburner"], proof={"last_at": now - 9 * H})
claim("every machine built and nothing out: this pass asks the proof, and no flag is needed", p.proof_held() is None and not p.raised)
p = case("never", ["mac", "slow"], built=["mac"], proof=None, stood_h=7)
p.proof_held()
claim("a line that has stood seven hours with no proof ever asked: the clock is when it began to stand", len(p.raised) == 1 and "(7 hours)" in p.raised[0]["text"])
p = case("newline", ["mac", "slow"], built=["mac"], proof={"last_at": now - 56 * H}, stood_h=1.5, promotions=1)
claim("a line ninety minutes old, the last proof (of the line before it) 56 hours back: the clock is the line's, and nothing is flagged", p.proof_held() is None and not p.raised)
p = case("newline-held", ["mac", "slow"], built=["mac"], proof={"last_at": now - 56 * H}, stood_h=7, promotions=1)
p.proof_held()
claim("the same line seven hours on and still not built: flagged, and as 7 hours, not 56", len(p.raised) == 1 and "(7 hours)" in p.raised[0]["text"])

# 7. The sweep: the flag stands while held, and is over once a proof is asked, the line goes, or auto is off.
def sweep(state, auto=True, flag_age_h=2.0):
    q = os.path.join(root, "sweep")
    shutil.rmtree(q, ignore_errors=True)
    os.makedirs(os.path.join(q, "plan"))
    json.dump({"hosts": [], "auto": auto}, open(os.path.join(q, "config.json"), "w"))
    json.dump(state, open(os.path.join(q, "plan", "state.json"), "w"))
    open(os.path.join(q, "keeper.beat"), "w").close()
    fleet = fl.Fleet(q, None)
    flag = {"id": "1-proof", "t": stamp(time.time() - flag_age_h * H), "kind": "proof", "key": "proof-held:%s:build:slow" % HEAD[:12],
            "text": "6 generations stand on the line %s and no proof has been asked since 4 December, 20:32 (220 hours): slow has no build of the line" % SHORT}
    return fl.judge(flag, fleet, {})


line = {"commit": HEAD, "promotions": ["r1"]}
v = sweep({"local_line": line, "proof": {"last_at": now - 220 * H}})
claim("the sweep lets it stand while nothing has been asked, and repeats what holds it", not v[0] and "slow has no build" in v[2])
v = sweep({"local_line": line, "proof": {"last_at": now - 220 * H, "asked_at": now - 0.5 * H}})
claim("a proof asked after the flag: over", v[0] and "asked since" in v[1])
v = sweep({"local_line": {"commit": "a" * 40, "promotions": ["r9"]}, "proof": {"last_at": now - 220 * H}})
claim("another line stands now: over", v[0] and "no longer stands" in v[1])
v = sweep({"proof": {"last_at": now - 220 * H}})
claim("the line went to main: over", v[0])
v = sweep({"local_line": line, "proof": {"last_at": now - 220 * H}}, auto=False)
claim("auto mode turned off: over, and it says why", v[0] and "auto mode is off" in v[1])

shutil.rmtree(root, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
