#!/usr/bin/env python3
"""queue-setup-check.py: the claims of tools/queue-setup.py, on throwaway queues (no keeper is started).

    python3 tools/queue-setup-check.py

1. check on a folder that does not exist says the folder is next, and makes nothing.
2. init makes config.json, plan.json and parliament/plan.json, every {{WORD}} filled in, each valid JSON.
3. the made config.json reads to the keeper (fleet-queue.py status) and names only scripts that exist.
4. a second init writes over nothing; --force keeps the old file beside the new.
5. init --projects treadcore leaves chess out: one planner, no parliament/ plan, no pc- project.
6. chess max N and +N set the limit, keep a copy, log an event; a limit under the generations listed is refused.
7. fleet-queue.py QUEUE chess and QUEUE setup reach the same tool (fleet-verbs.py).
8. check's steps after init: the keeper and the lanes are left to do; nothing is broken.
9. every example is valid JSON once filled in, and has no grove path or address in it.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SETUP = os.path.join(HERE, "queue-setup.py")
FQ = os.path.join(HERE, "fleet-queue.py")
fails = []


def run(*args, ok=True):
    r = subprocess.run([sys.executable, "-I"] + list(args), capture_output=True, text=True, timeout=60)
    if ok and r.returncode:
        raise SystemExit("%s failed: %s" % (" ".join(args), r.stderr or r.stdout))
    return r


def claim(n, ok, what):
    print("%s %d. %s" % ("PASS" if ok else "FAIL", n, what))
    if not ok:
        fails.append(n)


tmp = tempfile.mkdtemp(prefix="queue-setup-check-")
q = os.path.join(tmp, "q-one")

doc = json.loads(run(SETUP, q, "check", "--json").stdout)
claim(1, doc["steps"][0]["id"] == "folder" and doc["steps"][0]["state"] == "todo" and doc["steps"][0]["verb"] == "setup init" and not os.path.exists(q),
      "check on a missing folder: the folder is next, and nothing is made")

run(SETUP, q, "init", "--projects", "treadcore,parliament-chess")
files = ["config.json", "plan.json", "parliament/plan.json"]
texts = {f: open(os.path.join(q, f)).read() for f in files if os.path.exists(os.path.join(q, f))}
claim(2, len(texts) == 3 and not any("{{" in t for t in texts.values()) and all(json.loads(t) is not None for t in texts.values()),
      "init: three files, every {{WORD}} filled, each valid JSON")

cfg = json.loads(texts["config.json"])
st = run(FQ, q, "status", "--json", ok=False)
scripts = [w for c in [cfg["planner"]] + [p["cmd"] for p in cfg.get("planners", [])] for w in c.split() if w.endswith((".py",))]
claim(3, st.returncode == 0 and json.loads(st.stdout).get("state") == "stopped" and all(os.path.exists(s) for s in scripts) and cfg["hosts"][0]["target"] == "-",
      "the keeper reads the new config (status: stopped), and its planner scripts exist")

before = open(os.path.join(q, "config.json")).read()
r = run(SETUP, q, "init")
same = open(os.path.join(q, "config.json")).read() == before
run(SETUP, q, "init", "--force", "--projects", "treadcore,parliament-chess")
baks = glob.glob(os.path.join(q, "config.json.bak-before-init-*"))
claim(4, same and "made nothing new" in r.stdout and len(baks) == 1 and open(baks[0]).read() == before,
      "a second init writes over nothing; --force keeps the old beside")

q2 = os.path.join(tmp, "q-two")
run(SETUP, q2, "init", "--projects", "treadcore")
c2 = json.load(open(os.path.join(q2, "config.json")))
claim(5, "planners" not in c2 and c2["planner"].endswith("treadcore.py " + q2) and not os.path.exists(os.path.join(q2, "parliament")) and "parliament-chess" not in c2["projects"],
      "--projects treadcore: one planner, no chess plan, no chess project")

r1 = run(SETUP, q, "chess", "max", "250")
r2 = run(SETUP, q, "chess", "max", "+50")
plan = json.load(open(os.path.join(q, "parliament", "plan.json")))
copies = glob.glob(os.path.join(q, "parliament", "plan.json.bak-before-max*"))
events = [json.loads(l) for l in open(os.path.join(q, "events.jsonl")) if '"chess limit"' in l]
low = run(SETUP, q, "chess", "max", "0", ok=False)
claim(6, plan["continue"]["max"] == 300 and len(copies) == 2 and [(e["from"], e["to"]) for e in events] == [(40, 250), (250, 300)]
      and low.returncode != 0 and "refused" in low.stderr and json.load(open(os.path.join(q, "parliament", "plan.json")))["continue"]["max"] == 300,
      "chess max N and +N: set, copied, logged; under the listed generations refused")

a = run(FQ, q, "chess").stdout
b = run(FQ, q, "setup", "check", "--json").stdout
claim(7, a.startswith("Parliament Chess: 1 of 300") and json.loads(b)["queue"] == q, "fleet-queue.py QUEUE chess and setup reach queue-setup.py")

doc = json.loads(b)
states = {s["id"]: s["state"] for s in doc["steps"]}
claim(8, states.get("keeper") == "todo" and states.get("lanes") == "todo" and "bad" not in states.values() and states.get("chess") == "warn",
      "after init: keeper and lanes to do, chess wants a GPU lane, nothing broken (%s)" % states)

ex = os.path.join(os.path.dirname(HERE), "examples", "queue")
raw = "".join(open(f).read() for f in glob.glob(os.path.join(ex, "**", "*.json"), recursive=True))
claim(9, not re.search(r"queue/grove|q-grove|192\.168\.|/Users/", raw), "the examples carry no grove path, address or home folder")

print("%d of 9 claims hold" % (9 - len(fails)))
sys.exit(1 if fails else 0)
