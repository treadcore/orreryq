#!/usr/bin/env python3
"""forget-check.py [TOOLS] -- `fleet-queue.py QUEUE forget NAME` on a scratch queue: a machine leaves every
record, its own queued jobs go with it, and nothing else is touched.

    python3 -I tools/forget-check.py          the tools beside this file
    python3 -I tools/forget-check.py DIR      fleet-queue.py and fleet-verbs.py of another folder

14 December 2026: xianjiang and pukuki, two misspellings of real machines, each with a build queued
for it that no machine could take.
"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
q = tempfile.mkdtemp(prefix="forget-check-")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def w(rel, doc):
    p = os.path.join(q, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(doc, open(p, "w"))


def r(rel):
    return json.load(open(os.path.join(q, rel)))


def verb(*a):
    return subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-queue.py"), q] + list(a), capture_output=True, text=True)


w("config.json", {"hosts": [{"name": "pukaki", "target": "u@pukaki", "caps": ["cpu"]}, {"name": "typo", "target": "u@typo", "caps": ["cpu"]}],
                  "bench": [{"name": "pukuki", "target": "u@pukuki", "caps": ["cpu"]}, {"name": "calber", "target": "u@calber", "caps": ["cpu"]},
                            {"name": "calber-cuda", "target": "u@calber", "caps": ["cuda"], "lane_of": "calber"}]})
w("machines.json", {"pukaki": {"target": "u@pukaki"}, "pukuki": {"target": "u@pukuki"}, "typo": {"target": "u@typo"}, "calber": {"target": "u@calber"}})
w("storage.json", {"pukuki": {}, "pukaki": {}})
w("orchestrate.json", {"machines": [{"name": "pukuki"}, {"name": "pukaki"}]})
w("queue/100-prep-pukuki-abc1234.json", {"id": "prep-pukuki-abc1234", "kind": "prepare", "needs": "host:pukuki"})
w("queue/101-prep-pukaki-abc1234.json", {"id": "prep-pukaki-abc1234", "kind": "prepare", "needs": "host:pukaki"})
w("queue/102-w0001.json", {"id": "w0001", "kind": "weights", "needs": "cpu"})
w("queue/103-x-calber-cuda-0001.json", {"id": "x-calber-cuda-0001", "kind": "island", "needs": "host:calber-cuda"})

a = verb("forget", "typo")
claim("a machine still in the queue is not forgotten: it is removed first", a.returncode != 0 and "remove it first" in a.stdout and any(h["name"] == "typo" for h in r("config.json")["hosts"]))
a = verb("forget", "pukuki")
cfg = r("config.json")
claim("forget pukuki: gone from the bench, the Machines record, storage and the Fleet chapter", a.returncode == 0 and not any(h["name"] == "pukuki" for h in cfg["bench"])
      and "pukuki" not in r("machines.json") and "pukuki" not in r("storage.json") and not any(m["name"] == "pukuki" for m in r("orchestrate.json")["machines"]))
claim("the build queued for it alone is stopped, and the answer says so", not os.path.exists(os.path.join(q, "queue", "100-prep-pukuki-abc1234.json"))
      and os.path.exists(os.path.join(q, "stopped", "100-prep-pukuki-abc1234.json")) and "prep-pukuki-abc1234" in a.stdout)
claim("pukaki, one letter away, keeps every record and its own build", any(h["name"] == "pukaki" for h in cfg["hosts"]) and "pukaki" in r("machines.json")
      and "pukaki" in r("storage.json") and os.path.exists(os.path.join(q, "queue", "101-prep-pukaki-abc1234.json")))
claim("a job any machine may take stays in the queue", os.path.exists(os.path.join(q, "queue", "102-w0001.json")))
a = verb("forget", "calber")
cfg = r("config.json")
claim("forget calber takes its card's lane from the bench too, and the segment queued for that lane", a.returncode == 0 and not cfg["bench"]
      and os.path.exists(os.path.join(q, "stopped", "103-x-calber-cuda-0001.json")))
a = verb("forget", "pukuki")
claim("forgotten twice, it says the name is in no record, and changes nothing", a.returncode != 0 and "none of the fleet's records" in a.stdout)
ev = [json.loads(l) for l in open(os.path.join(q, "events.jsonl"))] if os.path.exists(os.path.join(q, "events.jsonl")) else []
claim("each forgetting is an event, with what it stopped", [e.get("stopped") for e in ev if e.get("event") == "machine forgotten"] == [["prep-pukuki-abc1234"], ["x-calber-cuda-0001"]])
shutil.rmtree(q, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
