#!/usr/bin/env python3
"""roster-rest-check.py [TOOLS] -- the roster says whose rest it is, how a machine is switched, and what is asked.

    python3 -I tools/roster-rest-check.py          the tools beside this file
    python3 -I tools/roster-rest-check.py DIR      fleet-queue.py of another folder

14 December 2026: a machine rested by the heat hold read "Paused: takes nothing until Resume" on the
Fleet page, and one the hold had switched off read "Removed", with Forget beside it. The keeper's
roster() is called on a scratch queue; no machine is asked anything.
"""
import importlib.util, json, os, shutil, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
d = tempfile.mkdtemp(prefix="roster-rest-check-")
claims = []


def claim(text, ok, more=""):
    claims.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "FAIL", text, "" if ok else "   " + str(more)[:300]))


spec = importlib.util.spec_from_file_location("roster_fq", os.path.join(tools, "fleet-queue.py"))
fq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fq)


def w(rel, doc):
    os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
    json.dump(doc, open(os.path.join(d, rel), "w"))


CFG = {"hosts": [{"name": "work", "target": "u@work.invalid", "caps": ["cpu"]},
                 {"name": "warm", "target": "u@warm.invalid", "caps": ["cpu"], "paused": True},
                 {"name": "warm-cuda", "target": "u@warm.invalid", "caps": ["cuda"], "lane_of": "warm", "paused": True},
                 {"name": "mine", "target": "u@mine.invalid", "caps": ["cpu"], "paused": True},
                 {"name": "half", "target": "u@half.invalid", "caps": ["cpu"], "paused": True},
                 {"name": "half-cuda", "target": "u@half.invalid", "caps": ["cuda"], "lane_of": "half", "paused": True},
                 {"name": "pi", "target": "u@pi.invalid", "caps": ["cpu"]}],
       "bench": [{"name": "slept", "target": "u@slept.invalid", "caps": ["cpu"]},
                 {"name": "deaf", "target": "u@deaf.invalid", "caps": ["cpu"]},
                 {"name": "aside", "target": "u@aside.invalid", "caps": ["cpu"]}]}
w("config.json", CFG)
w("machines.json", {})
t0 = int(time.time()) - 600


def hold(age=60, auto=True):
    w("hearth/hold.json", {"auto": auto, "beat": time.time() - age, "held": ["warm", "warm-cuda", "half-cuda"], "offed": ["slept", "deaf"],
                           "hands": {"warm": {"what": "off", "t": t0, "w": 67, "text": "Please switch off warm"}}})


hold()
w("hearth/power.json", {"deaf": {"what": "on", "ok": False, "t": time.time() - 3000, "done": time.time() - 1800}})
w("hearth/machines.json", {"warm": {"switch": "hand", "wol": True}, "pi": {"switch": "never"}, "work": {"mac": "02:00:00:00:00:01"}})
q = fq.Queue(d)
rows = {r["name"]: r for r in fq.roster(q, q.config(), None)}
have = all(k in rows.get("warm", {}) for k in ("rest", "rested", "switch", "ask"))
claim("every row says whose rest it is, which lanes, how it is switched and what is asked", have and all("rest" in r for r in rows.values()), rows.get("warm"))
g = lambda n, k: rows.get(n, {}).get(k)
claim("a machine whose every lane the hold rests: rest is the hold's, both lanes named", g("warm", "rest") == "hold" and g("warm", "rested") == ["warm", "warm-cuda"], rows.get("warm"))
claim("it is switched by hand, and the hold's ask is on its row", g("warm", "switch") == "hand" and g("warm", "ask") == "off", rows.get("warm"))
claim("a machine a person paused: no rest of the hold's", g("mine", "rest") == "" and g("mine", "rested") == [] and g("mine", "paused") is True, rows.get("mine"))
claim("one lane the hold's and one a person's: not the hold's rest, and the hold's lane is still named", g("half", "rest") == "" and g("half", "rested") == ["half-cuda"], rows.get("half"))
claim("a machine at work has no rest, and its mark is on its row", g("work", "rest") == "" and g("pi", "switch") == "never" and g("pi", "ask") == "", (rows.get("work"), rows.get("pi")))
claim("a machine the hold switched off, on the bench: the hold's rest", g("slept", "rest") == "hold" and g("slept", "bench") is True, rows.get("slept"))
claim("one it switched off that did not answer its packet: deaf, a person's to mend", g("deaf", "rest") == "deaf", rows.get("deaf"))
claim("one a person removed: no rest", g("aside", "rest") == "", rows.get("aside"))
hold(age=7200)
rows = {r["name"]: r for r in fq.roster(q, q.config(), None)}
claim("a hold that has not looked for two hours rests nothing and asks nothing: its record is the past", g("warm", "rest") == "" and g("warm", "ask") == "" and g("slept", "rest") == "", (rows.get("warm"), rows.get("slept")))
claim("and the mark, which is a person's setting, stays", g("warm", "switch") == "hand", rows.get("warm"))
shutil.rmtree(os.path.join(d, "hearth"))
rows = {r["name"]: r for r in fq.roster(q, q.config(), None)}
claim("a queue with no hearth at all has the same rows, with nothing of the hold's", len(rows) == 8 and all(r["rest"] == "" and r["switch"] == "" and r["ask"] == "" for r in rows.values()), [r["name"] for r in rows.values()])
shutil.rmtree(d)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
