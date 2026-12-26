#!/usr/bin/env python3
"""rest-check.py [TOOLS] -- a machine rested by the heat hold strands nothing, nor does a paused machine's own build, nor a pause of two minutes; a person's pause still strands the rest.

    python3 -I tools/rest-check.py          the tools beside this file
    python3 -I tools/rest-check.py DIR      fleet-queue.py of another folder

14 December 2026: ten "stranded" flags for calber-cuda and whitewolf-cuda, every one raised by the
hold's own rest at the room's ceiling. The keeper's rehome() is called on a scratch queue; no
machine is asked anything.
"""
import glob, importlib.util, json, os, shutil, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
d = tempfile.mkdtemp(prefix="rest-check-")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


spec = importlib.util.spec_from_file_location("rest_fq", os.path.join(tools, "fleet-queue.py"))
fq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fq)


def w(rel, doc):
    os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
    json.dump(doc, open(os.path.join(d, rel), "w"))


CFG = {"hosts": [{"name": "here", "target": "u@here.invalid", "caps": ["cpu"]},
                 {"name": "warm-cuda", "target": "u@warm.invalid", "caps": ["cuda"], "lane_of": "warm", "paused": True},
                 {"name": "hand-cuda", "target": "u@hand.invalid", "caps": ["cuda"], "lane_of": "hand", "paused": True}],
       "bench": [{"name": "box", "target": "u@box.invalid", "caps": ["cpu"]},
                 {"name": "box-cuda", "target": "u@box.invalid", "caps": ["cuda"], "lane_of": "box"}],
       # The claims below are about what is flagged, so at once; the grace has its own claims at the end.
       "stranded_grace_s": 0}
w("config.json", CFG)
n = [0]


def job(jid, host, kind="crucible", **more):
    n[0] += 1
    w("queue/%d-%s.json" % (1700000000000 + n[0], jid), dict({"id": jid, "kind": kind, "needs": "host:" + host, "title": jid, "cmd": "true"}, **more))


def hold(held, offed, age=60, auto=True):
    w("hearth/hold.json", {"auto": auto, "beat": time.time() - age, "held": held, "offed": offed, "hand": []})


def flags():
    out = {}
    for f in glob.glob(os.path.join(d, "flags", "*.json")):
        j = json.load(open(f))
        if j.get("kind") == "stranded":
            out.setdefault(j["key"][len("stranded:"):], []).append(j)
    return out


def standing():
    return sorted(k for k, v in flags().items() if any(not f.get("ack") for f in v))


def pass_():
    q = fq.Queue(d)
    return fq.rehome(q, q.config())


job("x-warm-1", "warm-cuda")
job("x-warm-2", "warm-cuda")
job("x-box-1", "box-cuda")
job("x-hand-1", "hand-cuda")
job("m-warm-3", "warm-cuda", kind="census", **{"or": "cpu"})

# The morning as it was: no rule for the hold, every waiting segment flagged.
pass_()
first = standing()
moved = [json.load(open(f)) for f in glob.glob(os.path.join(d, "queue", "*m-warm-3.json"))][0]
claim("with no word from the hold, each segment that waits for a paused or absent machine is flagged, as before", first == ["x-box-1", "x-hand-1", "x-warm-1", "x-warm-2"])
claim("and a job that says where else it may run is moved there, as before", moved.get("needs") == "cpu" and moved.get("moved_from") == "warm-cuda")

# The hold says what it rests: a lane it paused, and a machine it switched off.
hold(["warm-cuda"], ["box"])
pass_()
fl = flags()
claim("the hold rests warm-cuda and has box switched off: their flags close, and the close says the hold brings the machine back",
      standing() == ["x-hand-1"] and all("rests by the heat hold" in fl[k][0]["ack"]["by"] for k in ("x-warm-1", "x-warm-2", "x-box-1")))
claim("the lane a person paused keeps its flag", "x-hand-1" in standing())
job("x-warm-4", "warm-cuda")
job("x-box-2", "box-cuda")
pass_()
claim("segments queued during the rest raise no flag at all", "x-warm-4" not in flags() and "x-box-2" not in flags())
still = sorted(os.path.basename(f).split("-", 1)[1][:-5] for f in glob.glob(os.path.join(d, "queue", "*.json")))
claim("and every one of them is still queued and still pinned: a rest moves nothing", all(j in still for j in ("x-warm-1", "x-warm-2", "x-warm-4", "x-box-1", "x-box-2"))
      and all(json.load(open(f))["needs"].startswith("host:") for f in glob.glob(os.path.join(d, "queue", "*x-*.json"))))

# The hold asks box to wake and it does not answer: now it is a person's.
w("hearth/power.json", {"box": {"what": "on", "t": time.time() - 1300, "ok": False, "state": "it did not answer in 20 min"}})
pass_()
claim("the hold woke box and it did not answer: its segments are flagged, the one closed before flagged again", "x-box-1" in standing() and "x-box-2" in standing() and len(flags()["x-box-1"]) == 2)
claim("warm-cuda, still resting, stays quiet", "x-warm-1" not in standing() and "x-warm-4" not in flags())
w("hearth/power.json", {"box": {"what": "on", "t": time.time() - 60, "ok": True, "state": "it answers"}})
hold(["warm-cuda"], [])
cfg2 = json.loads(json.dumps(CFG))
cfg2["hosts"] += cfg2.pop("bench")
cfg2["bench"] = []
w("config.json", cfg2)
pass_()
claim("box is back in the queue: its flags close as no longer stranded", "x-box-1" not in standing() and "no longer stranded" in flags()["x-box-2"][0]["ack"]["by"])

# A person acknowledged x-hand-1: the keeper does not raise it again, pass after pass.
q = fq.Queue(d)
q.ack(flags()["x-hand-1"][0]["id"], "Paul")
pass_()
pass_()
claim("a flag a person acknowledged is not raised again while the job waits", len(flags()["x-hand-1"]) == 1 and "x-hand-1" not in standing())

# The hold's record goes stale, or the hold is switched off: its word no longer covers a rest.
hold(["warm-cuda"], [], age=3 * 3600)
pass_()
claim("a hold that has not beaten for three hours rests nothing: warm-cuda's segments are flagged", {"x-warm-1", "x-warm-2", "x-warm-4"} <= set(standing()))
hold(["warm-cuda"], [])
pass_()
claim("the hold beats again and they close", not {"x-warm-1", "x-warm-2", "x-warm-4"} & set(standing()))
hold(["warm-cuda"], [], auto=False)
pass_()
claim("a hold that is not acting rests nothing either", {"x-warm-1", "x-warm-4"} <= set(standing()))

# 16 December: a machine a person paused, and its own build waiting for it (prep-xinanjiang-e118b97).
cfg3 = json.loads(json.dumps(cfg2))
cfg3["hosts"].append({"name": "nap", "target": "u@nap.invalid", "caps": ["cpu"], "paused": True})
w("config.json", cfg3)
q = fq.Queue(d)
q.notice("stranded", "prep-nap-1 waits for nap, which is paused", key="stranded:prep-nap-1", again=True)
job("prep-nap-1", "nap", kind="prepare")
job("prep-gone-1", "gone", kind="prepare")
pass_()
claim("a paused machine's own build raises no flag, and one standing before is closed with the reason",
      "prep-nap-1" not in standing() and "own build waits for its Resume" in flags()["prep-nap-1"][0]["ack"]["by"])
claim("it stays queued and pinned to its machine", any(json.load(open(f))["needs"] == "host:nap" for f in glob.glob(os.path.join(d, "queue", "*prep-nap-1.json"))))
claim("a build for a machine that is not in the queue at all is still flagged", "prep-gone-1" in standing())
# 25 December: a job is stranded after two minutes, not at once. The hold's pause of a machine's first lane pauses
# its card's lane for two seconds, and the hold writes its `held` after it pauses: forty flags in four days, each
# closed by the keeper within seconds.
cfg4 = json.loads(json.dumps(cfg3))
cfg4.pop("stranded_grace_s")
cfg4["hosts"].append({"name": "blip-cuda", "target": "u@blip.invalid", "caps": ["cuda"], "lane_of": "blip", "paused": True})
w("config.json", cfg4)
job("x-blip-1", "blip-cuda")


def seen_now():
    try:
        return json.load(open(os.path.join(d, "stranded-seen.json")))
    except (OSError, ValueError):
        return {}


pass_()
seen = seen_now()
claim("a segment whose lane has just been paused is not flagged, and when it was first seen so is kept",
      "x-blip-1" not in flags() and abs(seen.get("x-blip-1", 0) - time.time()) < 60)
pass_()
claim("nor at the next beat, inside the two minutes", "x-blip-1" not in flags())
cfg4["hosts"][-1].pop("paused")
w("config.json", cfg4)
pass_()
claim("the lane is back within them: no flag was ever raised, and the job is forgotten",
      "x-blip-1" not in flags() and "x-blip-1" not in seen_now())
cfg4["hosts"][-1]["paused"] = True
w("config.json", cfg4)
pass_()
w("stranded-seen.json", dict(seen_now(), **{"x-blip-1": time.time() - 121}))
pass_()
claim("paused again and still waiting past two minutes: it is flagged, as a person's pause always was", "x-blip-1" in standing())
claim("and the jobs flagged before the grace was set are not flagged twice", len(flags()["x-hand-1"]) == 1)
shutil.rmtree(d, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
