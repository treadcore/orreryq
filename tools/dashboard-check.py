#!/usr/bin/env python3
"""dashboard-check: the Dashboard's document says what the other tools' files say, and no more.

    python3 -I tools/dashboard-check.py          ends "N claims, all true", or says which failed

A scratch queue is made with a hold's record, a day of the Timeline and a keeper's status handed in;
no keeper runs and no machine is asked anything.
"""
import json, os, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dashboard as D  # noqa: E402

claims = []


def claim(text, ok, more=""):
    claims.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "FAIL", text, "" if ok else "   " + str(more)[:400]))


now = time.time()
stamp = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t))
q = tempfile.mkdtemp(prefix="dashboard-check-")
os.makedirs(os.path.join(q, "hearth"))
os.makedirs(os.path.join(q, "plan"))
json.dump({"hosts": [{"name": "boburner"}, {"name": "boburner-cuda", "lane_of": "boburner"}, {"name": "onega"}, {"name": "whitewolf"}], "bench": [{"name": "calber"}]},
          open(os.path.join(q, "config.json"), "w"))
t_off, t_on = int(now - 1500), int(now - 300)
json.dump({"auto": True, "beat": now - 60, "hands": {"whitewolf": {"what": "off", "t": t_off, "at": stamp(t_off), "w": 67, "text": "Please switch off whitewolf: it draws about 67 W"},
                                                     "calber": {"what": "on", "t": t_on, "at": stamp(t_on), "w": 300, "text": "Please switch on calber: the room wants about 250 W"}}},
          open(os.path.join(q, "hearth", "hold.json"), "w"))
# A day of five-minute bins: boburner at work all day and its card half of each hour; onega the first six hours, then off.
full = [[i, "first", 100] for i in range(288)]
half = [[i, "island", 100] for i in range(288) if i % 12 < 6]
onega = [[i, "read", 100] for i in range(72)] + [[i, "~off", 100] for i in range(72, 288)]
json.dump({"commit": "32556a2deadbeef", "line": {"promotions": 0, "commit": ""}, "proof": {},
           "timeline": {"zoom": [{"name": "day", "bin_min": 5.0, "from_min": -1440.0,
                                  "lanes": [{"host": "boburner", "bins": full}, {"host": "boburner-cuda", "bins": half}, {"host": "onega", "bins": onega},
                                            {"host": "orchestrator", "bins": [[0, "plan", 16]]}]}]}},
          open(os.path.join(q, "plan", "pipeline.json"), "w"))


def flag(i, kind, text, ago_s, key=None, progress=False):
    return {"id": "%d-%s" % (i, kind), "t": stamp(now - ago_s), "kind": kind, "text": text, "key": key or "%s:%d" % (kind, i), "ack": None, "progress": progress}


status = {"keeper_pid": 4242,
          "counts": {"weights": {"queue": 38, "running": 9, "done": 100}, "crucible": {"queue": 20, "running": 2}},
          "flags": [flag(1, "hands", "Please switch off whitewolf", 1500, key="hands:whitewolf:off:%d" % t_off),
                    flag(2, "hands", "Please switch on calber", 300, key="hands:calber:on:%d" % t_on),
                    flag(3, "power", "calber did not answer its wake packet: it wants its button", 4000),
                    flag(4, "stranded", "x-calber-cuda-4470 waits for calber-cuda, which is paused", 9000),
                    flag(5, "stranded", "x-calber-cuda-4471 waits for calber-cuda, which is paused", 9000),
                    flag(6, "stranded", "x-calber-cuda-4472 waits for calber-cuda, which is paused", 8990),
                    flag(7, "candidate", "w36600 passed both held-out reads", 600, progress=True)],
          "roster": [{"name": "boburner", "state": "running", "joined": True, "paused": False, "rest": ""},
                     {"name": "onega", "state": "idle", "joined": True, "paused": False, "rest": ""},
                     {"name": "whitewolf", "state": "paused", "joined": True, "paused": True, "rest": "hold"},
                     {"name": "columbia", "state": "paused", "joined": True, "paused": True, "rest": ""},
                     {"name": "bosporus", "state": "not in the queue", "joined": False, "bench": True, "rest": "hold"},
                     {"name": "calber", "state": "not in the queue", "joined": False, "bench": True, "rest": "deaf"},
                     {"name": "xinanjiang", "state": "not in the queue", "joined": False, "bench": True, "rest": ""}]}
d = D.build(q, status, now)
claim("the asks are the hold's own, the oldest first, each with its machine, what is asked, its watts and the hold's sentence",
      [(a["name"], a["what"], a["w"]) for a in d["asks"]] == [("whitewolf", "off", 67), ("calber", "on", 300)] and d["asks"][0]["text"].startswith("Please switch off whitewolf"), d["asks"])
claim("each says how long it has stood, and carries its flag's id", 1490 <= d["asks"][0]["age_s"] <= 1510 and d["asks"][0]["flag"] == "1-hands" and d["asks"][1]["flag"] == "2-hands", d["asks"])
claim("the other flags a person must read follow, newest first, and an ask is not listed twice", [w["kind"] for w in d["wants"]] == ["power", "stranded"], d["wants"])
claim("three flags saying the same of three jobs are one row with their number and their ids",
      d["wants"][1]["n"] == 3 and sorted(d["wants"][1]["ids"]) == ["4-stranded", "5-stranded", "6-stranded"] and d["wants"][0]["n"] == 1, d["wants"])
claim("news of progress is counted and left to the Flags page", d["news"] == 1 and not any(w["kind"] == "candidate" for w in d["wants"]), d["news"])
s = d["strips"]
claim("a machine's strip is its lanes' mean: boburner at work all day with its card at work half of each hour reads 75 in every hour",
      s["boburner"]["busy"] == [75] * 24 and s["boburner"]["busy_pct"] == 75 and s["boburner"]["lanes"] == 2, s.get("boburner"))
claim("onega worked six hours and was off eighteen: its strip says both, and 25% of the day at work",
      s["onega"]["busy"] == [100] * 6 + [0] * 18 and s["onega"]["off"] == [0] * 6 + [100] * 18 and s["onega"]["busy_pct"] == 25, s.get("onega"))
claim("a machine with no bins in the day has no strip (nothing is made up for it)", "calber" not in s and "whitewolf" not in s, list(s))
claim("a second lane has a strip of its own as well as its share of its machine's: boburner-cuda reads 50 in every hour",
      s.get("boburner-cuda", {}).get("busy") == [50] * 24 and s["boburner-cuda"]["lanes"] == 1, s.get("boburner-cuda"))
c = d["counts"]
claim("the roster in six numbers: 1 at work, 1 idle, 1 rested by the hold, 1 off by the hold, 1 paused by a person, 1 not answering",
      c == {"work": 1, "idle": 1, "rested": 1, "off": 1, "paused": 1, "away": 1}, c)
claim("a machine a person set aside is not counted in the day's fleet", sum(c.values()) == 6, c)
claim("the day in sentences: the fleet, the queue, and main", d["say"][0].startswith("The fleet: 1 at work, 1 idle, 1 rested by the heat hold, 1 switched off by the heat hold, 1 paused by a person, 1 not answering.")
      and d["say"][1] == "The queue: 11 jobs running, 58 waiting." and d["say"][2] == "Main has every generation (32556a2).", d["say"])
said = D.said(d)
claim("the same for a terminal: SWITCH OFF whitewolf, SWITCH ON calber, and three like it for the stranded segments",
      any(l.startswith("SWITCH OFF whitewolf (asked 25 min ago)") for l in said) and any(l.startswith("SWITCH ON calber (asked 5 min ago)") for l in said)
      and any("(3 like it)" in l for l in said), said[:8])
# The line ahead of main, with its proof.
p = json.load(open(os.path.join(q, "plan", "pipeline.json")))
p["line"], p["proof"] = {"promotions": 6, "commit": "3055f51abc"}, {"head": "3055f51", "d": 1.1, "se": 0.2, "seeds": 4000}
json.dump(p, open(os.path.join(q, "plan", "pipeline.json"), "w"))
d2 = D.build(q, status, now)
claim("a line past main is said with its proof: 6 generations, +1.10 +/- 0.20 over 4000 seeds",
      d2["say"][2] == "The line is 6 generations past main, at 3055f51. Its proof so far: +1.10 +/- 0.20 a seat over 4000 seeds.", d2["say"])
# A hold that stopped beating asks nothing: its record is the past.
h = json.load(open(os.path.join(q, "hearth", "hold.json")))
h["beat"] = now - 7200
json.dump(h, open(os.path.join(q, "hearth", "hold.json"), "w"))
d3 = D.build(q, status, now)
claim("a hold that has not looked for two hours asks nothing here, and the document says it is not acting", d3["asks"] == [] and d3["hold"]["acting"] is False, (d3["asks"], d3["hold"]))
# No keeper and no files: a document all the same.
d4 = D.build(tempfile.mkdtemp(prefix="dashboard-check-empty-"), {}, now)
claim("with no keeper's status and no files it is still a document: nothing asked, nothing wanted, and it says no keeper is running",
      d4["asks"] == [] and d4["wants"] == [] and d4["strips"] == {} and "NO KEEPER IS RUNNING" in d4["say"][1], d4["say"])
claim("and it changes nothing: the scratch queue's files are as they were", sorted(os.listdir(q)) == ["config.json", "hearth", "plan"] and sorted(os.listdir(os.path.join(q, "hearth"))) == ["hold.json"], os.listdir(q))
shutil.rmtree(q)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
