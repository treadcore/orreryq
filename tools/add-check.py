#!/usr/bin/env python3
"""add-check.py [TOOLS] -- `machine NAME add` on a scratch queue: a name that has never answered is refused.

    python3 -I tools/add-check.py          the tools beside this file
    python3 -I tools/add-check.py DIR      fleet-queue.py of another folder

14 December 2026: xianjiang, added on 5 December with its probe already failed. No real machine is
asked anything: every address here ends in .invalid, which no resolver answers.
"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
q = tempfile.mkdtemp(prefix="add-check-")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def w(rel, doc):
    json.dump(doc, open(os.path.join(q, rel), "w"))


def hosts():
    return [h["name"] for h in json.load(open(os.path.join(q, "config.json")))["hosts"]]


def verb(*a):
    return subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-queue.py"), q] + list(a), capture_output=True, text=True)


w("config.json", {"hosts": [{"name": "here", "target": "u@here.invalid", "caps": ["cpu"]}],
                  "bench": [{"name": "typo2", "target": "u@typo2.invalid", "caps": ["cpu"]},
                            {"name": "off", "target": "u@off.invalid", "caps": ["cpu"], "paused": True},
                            {"name": "off-cuda", "target": "u@off.invalid", "caps": ["cuda"], "lane_of": "off"}]})
w("machines.json", {"typo": {"target": "u@typo.invalid", "probe_error": "ssh: Could not resolve hostname typo"},
                    "typo2": {"target": "u@typo2.invalid", "probe_error": "ssh: Could not resolve hostname typo2"},
                    "off": {"target": "u@off.invalid", "facts": {"cpus": 8}, "probed": "2026-12-01"},
                    "off-cuda": {"target": "u@off.invalid"}})

a = verb("machine", "typo", "add")
claim("a name whose probe never answered, and that does not answer now, is not added", a.returncode != 0 and "typo" not in hosts())
claim("the refusal says why, how to forget the name, and how to add it all the same", "NOT added" in a.stderr and "forget typo" in a.stderr and "machine typo add anyway" in a.stderr)
a = verb("machine", "typo2", "add")
claim("the same from the bench: a name that came in before the rule is not added again", a.returncode != 0 and "typo2" not in hosts())
a = verb("machine", "off", "add")
claim("a machine that has answered a probe is added though it is switched off, its card's lane with it", a.returncode == 0 and "off" in hosts() and "off-cuda" in hosts())
a = verb("machine", "off", "add")
claim("a machine already in the queue is said to be", a.returncode != 0 and "already in the queue" in a.stderr)
a = verb("machine", "typo", "add", "anyway")
claim("add anyway adds the name all the same", a.returncode == 0 and "typo" in hosts())
ev = [json.loads(l) for l in open(os.path.join(q, "events.jsonl"))]
claim("each refusal is an event with its reason, and the override is marked", len([e for e in ev if e.get("event") == "machine not added" and "ever answered a probe" in e.get("why", "")]) == 2
      and any(e.get("event") == "machine added" and e.get("anyway") for e in ev))
shutil.rmtree(q, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
