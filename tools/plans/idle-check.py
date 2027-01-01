#!/usr/bin/env python3
"""idle-check.py: the claims of multi.py's idle flag (the plan's Q20), on a queue made in a scratch folder.

    python3 -I tools/plans/idle-check.py

A planner that gives no job for IDLE_S is flagged once, with when it last gave one (read from the log the
first time); the flag closes when it gives work again; a later stretch is a flag of its own."""
import glob
import importlib.util
import json
import os
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("multi", os.path.join(here, "multi.py"))
multi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(multi)

failed = 0
claims = 0


def claim(ok, text):
    global failed, claims
    claims += 1
    print("%s  %s" % ("ok  " if ok else "FAIL", text))
    failed += 0 if ok else 1


def flags(q):
    return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(q, "flags", "*.json")))]


def log_line(q, t, name, n):
    os.makedirs(os.path.join(q, "plan"), exist_ok=True)
    with open(multi.said_path(q), "a") as f:
        f.write("%s  plan %s: it said nothing; %d job(s) in 2.0 s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t)), name, n))


with tempfile.TemporaryDirectory() as q:
    now = time.time()
    log_line(q, now - 9 * 3600, "chess", 3)
    log_line(q, now - 8 * 3600, "chess", 0)
    multi.watch_idle(q, "chess", 0, now)
    fl = flags(q)
    claim(len(fl) == 1 and fl[0]["kind"] == "idle" and not fl[0]["progress"], "idle 9 h by the log: one flag, for a person")
    claim(len(fl) == 1 and "9 hours" in fl[0]["text"] and "chess" in fl[0]["text"], "the flag says who, and for how long")
    multi.watch_idle(q, "chess", 0, now + 300)
    claim(len(flags(q)) == 1, "the next idle pass raises no second flag")
    multi.watch_idle(q, "chess", 2, now + 600)
    fl = flags(q)
    claim(len(fl) == 1 and fl[0]["ack"] and "asked for work again" in fl[0]["ack"]["by"], "work again closes it")
    st = json.load(open(os.path.join(q, "plan", "planners-asked.json")))
    claim("flag" not in st["chess"] and abs(st["chess"]["last"] - (now + 600)) < 1, "and the last job is now")
    multi.watch_idle(q, "chess", 0, now + 600 + multi.IDLE_S - 60)
    claim(len(flags(q)) == 1, "idle under IDLE_S again: no flag")
    multi.watch_idle(q, "chess", 0, now + 600 + multi.IDLE_S + 60)
    fl = flags(q)
    claim(len(fl) == 2 and fl[0]["key"] != fl[1]["key"], "a second stretch is a flag of its own key")

with tempfile.TemporaryDirectory() as q:
    now = time.time()
    log_line(q, now - 3600, "chess", 1)
    multi.watch_idle(q, "chess", 0, now)
    claim(flags(q) == [], "a job an hour ago: no flag")
    multi.watch_idle(q, "treadcore", 0, now)
    st = json.load(open(os.path.join(q, "plan", "planners-asked.json")))
    claim(flags(q) == [] and abs(st["treadcore"]["last"] - now) < 1, "a planner the log never shows begins its clock now")

# Parliament Chess, 28 to 31 December: every pass failed, and a failed pass is a pass without a job.
with tempfile.TemporaryDirectory() as q:
    now = time.time()
    log_line(q, now - 7 * 3600, "chess", 2)
    multi.watch_idle(q, "chess", 0, now, why="FAILED (exit 255): PHP Fatal error:  Allowed memory size of 134217728 bytes exhausted")
    fl = flags(q)
    claim(len(fl) == 1 and fl[0]["kind"] == "idle" and "Allowed memory size" in fl[0]["text"], "a planner that fails every pass is flagged, with what it said")
    multi.watch_idle(q, "chess", 1, now + 300)
    claim(flags(q)[0]["ack"], "and its flag closes when it gives work again")

with tempfile.TemporaryDirectory() as q:
    open(os.path.join(q, "flags"), "w").close()  # a file where the folder should be
    try:
        multi.watch_idle(q, "chess", 0, time.time() + 10 * multi.IDLE_S)
        claim(True, "a flag that cannot be written never fails the pass")
    except Exception as e:
        claim(False, "a flag that cannot be written never fails the pass (%s)" % e)

print("%d claims, %d failed" % (claims, failed))
sys.exit(1 if failed else 0)
