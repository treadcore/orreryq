#!/usr/bin/env python3
"""approve-check.py [TOOLS] -- `fleet-queue.py QUEUE approve RID` keeps why the planner refused.

    python3 -I tools/approve-check.py          the tools beside this file
    python3 -I tools/approve-check.py DIR      fleet-queue.py and flags.py of another folder

14 December 2026: six failed "To main" presses of 13 December, each recorded as "approve failed" and
nothing more. The planner here is a four-line script that refuses one run, crashes on another and
approves a third; nothing real is approved or pushed.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
q = tempfile.mkdtemp(prefix="approve-check-")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


fake = os.path.join(q, "planner.py")
open(fake, "w").write('''import sys
rid = sys.argv[3] if len(sys.argv) > 3 else ""
if sys.argv[2] != "approve": sys.exit(0)
if rid == "r0001": print("fetching"); sys.exit("no push permission (Permission denied (publickey)): push orrery/accepted from a machine that can")
if rid == "r0002": raise KeyError("local_line")
if rid == "r0004": sys.exit(3)
print("%s approved: main is abc1234; the fleet builds it at its next top-up" % rid)
''')
json.dump({"hosts": [], "auto": True, "planner": "%s -I %s %s" % (sys.executable, fake, q)}, open(os.path.join(q, "config.json"), "w"))


def approve(rid):
    return subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-queue.py"), q, "approve", rid], capture_output=True, text=True)


def events():
    return [json.loads(l) for l in open(os.path.join(q, "events.jsonl"))] if os.path.exists(os.path.join(q, "events.jsonl")) else []


def flags():
    d = os.path.join(q, "flags")
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d))] if os.path.isdir(d) else []


a = approve("r0001")
e = [x for x in events() if x.get("run") == "r0001"]
claim("a refusal is still a failure, and the planner's words still reach the person", a.returncode != 0 and "no push permission" in a.stderr and "fetching" in a.stdout)
claim("the event keeps the planner's last line", len(e) == 1 and e[0]["event"] == "approve failed" and e[0].get("why", "").startswith("no push permission (Permission denied (publickey))"))
f = [x for x in flags() if x.get("kind") == "tomain"]
claim("one flag says which run and why", len(f) == 1 and f[0]["text"].startswith("To main for r0001 failed: no push permission") and not f[0].get("progress"))
approve("r0001")
claim("pressed again for the same reason: a second event, not a second flag", len([x for x in events() if x.get("run") == "r0001"]) == 2 and len([x for x in flags() if x.get("kind") == "tomain"]) == 1)
a = approve("r0002")
e = [x for x in events() if x.get("run") == "r0002"]
claim("a crash keeps its last line, the error itself", a.returncode != 0 and e and e[0].get("why") == "KeyError: 'local_line'")
a = approve("r0004")
e = [x for x in events() if x.get("run") == "r0004"]
claim("a planner that fails and says nothing is recorded as saying nothing, with its status", e and "status 3 and said nothing" in e[0].get("why", "") and e[0].get("status") == 3)
a = approve("r0003")
e = [x for x in events() if x.get("run") == "r0003"]
claim("an approval is recorded as before, with no flag", a.returncode == 0 and e and e[0]["event"] == "approved" and "why" not in e[0] and "r0003 approved" in a.stdout
      and not [x for x in flags() if "r0003" in x.get("text", "")])

# The sweep: the flag stands until that run is on main.
spec = importlib.util.spec_from_file_location("flags_tomain", os.path.join(tools, "flags.py"))
fl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fl)
open(os.path.join(q, "keeper.beat"), "w").close()
flag = [x for x in flags() if x.get("kind") == "tomain" and "r0001" in x["text"]][0]
os.makedirs(os.path.join(q, "plan", "runs", "r0001"))
json.dump({"status": "self-modified"}, open(os.path.join(q, "plan", "runs", "r0001", "state.json"), "w"))
v = fl.judge(flag, fl.Fleet(q, None), {})
claim("the sweep lets the flag stand while the run is not on main, and repeats the reason", not v[0] and "no push permission" in v[2])
json.dump({"status": "approved"}, open(os.path.join(q, "plan", "runs", "r0001", "state.json"), "w"))
v = fl.judge(flag, fl.Fleet(q, None), {})
claim("once the run is on main the flag is over", v[0] and "on main" in v[1])
shutil.rmtree(q, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
