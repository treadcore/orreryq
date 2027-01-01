#!/usr/bin/env python3
"""multi.py: several projects' planners behind the keeper's one planner command.

    python3 -I tools/plans/multi.py DIR VERB [ARGS ...]

The keeper knows one planner (config.json "planner"). A queue that several projects share names
them in config.json "planners", in order, the first being the primary:

    "planners": [
      {"name": "treadcore",        "cmd": "python3 -I /…/orrery/tools/plans/treadcore.py /…/grove"},
      {"name": "parliament-chess", "cmd": "php /…/chess/bin/orrery-gen.php /…/grove"}
    ]

and "planner" becomes this file. Each verb then goes where it belongs:

    plan N          every planner is asked for up to N jobs; the primary's come first. The primary is
                    asked exactly as the keeper would have asked it alone, so its flow is unchanged;
                    another project throttles itself (Parliament keeps at most a few jobs queued).
                    A failing primary fails the pass, as it would have alone; a failing other planner
                    is reported on stderr and leaves its jobs out, so it can never stop the primary's.
    collect, sync [HOST], chores
                    every planner in order; the output joined; the exit status is the primary's.
    said [N]        the last N lines (40) of what the planners said, from QUEUE/plan/planner.log.
    anything else   (now, resolve, runs, approve, push-check, new, cancel ...) the primary only:
                    those are its verbs.

WHAT A PLANNER SAYS IS KEPT (Paul, 14 December 2026: "Keep the planner's own words"). The keeper reads a
pass's stderr only when the pass fails. A pass that ends well may still have said why something did
not happen: on 13 and 14 December the planner printed "the line does not replay" at every proof, ended
well each time, and for a day nobody could read why a line proved over 4,000 seeds was not on main.
So every shared verb's stderr goes to QUEUE/plan/planner.log as well as to the keeper, a line a line,
each with its time, verb and planner; and every `plan` leaves one line of its own, with its seconds
and how many jobs it gave, so a silent pass is on the record as silent. The log is cut to its newer
half when it passes two megabytes. Writing it can never fail a pass.

A PLANNER THAT ASKS FOR NOTHING IS A FLAG (the plan's Q20; Parliament Chess stood at the end of its list
from 27 November to 14 December, and again from 17 December 19:14, saying "0 job(s)" at every pass and
nothing else). A planner that has given no job for IDLE_S is flagged once (kind "idle", for a person),
with when it last gave one; the flag is closed here when it gives work again. The time of each
planner's last job is kept in QUEUE/plan/planners-asked.json, first read from the log.

With no "planners" in config.json it is a pass-through to "planner_primary" (or fails loudly).
"""
import json
import os
import subprocess
import sys
import time

FAN_OUT = {"plan", "collect", "sync", "chores"}
SAID_MAX = 2 * 1024 * 1024
IDLE_S = 6 * 3600


def said_path(qdir):
    return os.path.join(qdir, "plan", "planner.log")


def keep(qdir, verb, name, text, tail=""):
    """What a planner said on stderr, into the log: a line a line, and `tail` as a line of the pass's own."""
    lines = [l.rstrip() for l in (text or "").splitlines() if l.strip()]
    if tail:
        lines.append(tail)
    if not lines:
        return
    try:
        path = said_path(qdir)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
        with open(path, "a") as f:
            for l in lines:
                f.write("%s  %s %s: %s\n" % (stamp, verb, name, l))
        if os.path.getsize(path) > SAID_MAX:
            with open(path, "rb") as f:
                f.seek(-SAID_MAX // 2, os.SEEK_END)
                newer = f.read()
            newer = newer[newer.find(b"\n") + 1:]
            tmp = "%s.%d.tmp" % (path, os.getpid())
            with open(tmp, "wb") as f:
                f.write(newer)
            os.rename(tmp, path)
    except OSError:
        pass          # the log is for reading; the pass goes on


def last_jobs_in_log(qdir, name):
    """When the log last has NAME's plan giving a job, in seconds, or None."""
    try:
        with open(said_path(qdir)) as f:
            for l in reversed(f.readlines()):
                if (" plan %s: " % name) in l and " job(s) in " in l and "; 0 job(s)" not in l:
                    return time.mktime(time.strptime(l[:19], "%Y-%m-%dT%H:%M:%S"))
    except (OSError, ValueError):
        pass
    return None


def watch_idle(qdir, name, jobs, now=None, why=""):
    """The idle flag for planner NAME, after a pass that gave JOBS jobs: raised once after IDLE_S without
    one, closed when it gives work again. Never fails a pass. WHY is what a pass that failed said: a
    failed pass is a pass without a job (31 December: Parliament Chess's planner ran out of PHP's memory
    at every pass from 28 December 17:14, 1,642 passes, and no flag said so, because only a pass that
    ended well was counted here)."""
    now = time.time() if now is None else now
    try:
        path = os.path.join(qdir, "plan", "planners-asked.json")
        try:
            with open(path) as f:
                st = json.load(f)
        except (OSError, ValueError):
            st = {}
        me = st.setdefault(name, {})
        if "last" not in me:
            me["last"] = last_jobs_in_log(qdir, name) or now
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now))
        if jobs > 0:
            me["last"] = now
            f = me.pop("flag", None)
            if f and os.path.exists(f):
                with open(f) as fh:
                    j = json.load(fh)
                if not j.get("ack"):
                    j["ack"] = {"t": stamp, "by": "multi.py: %s asked for work again" % name}
                    with open(f + ".tmp", "w") as out:
                        json.dump(j, out)
                    os.replace(f + ".tmp", f)
        elif now - me["last"] > IDLE_S and not me.get("flag"):
            d = os.path.join(qdir, "flags")
            os.makedirs(d, exist_ok=True)
            fid = "%d-idle" % int(now * 1000)
            f = os.path.join(d, fid + ".json")
            last = time.strftime("%Y-%m-%d %H:%M", time.localtime(me["last"]))
            text = ("%s has asked for no work since %s (%.0f hours): a planner at the end of its list, or one that "
                    "cannot plan, says only \"0 job(s)\" at every pass. `multi.py QUEUE said` has its passes" % (
                        name, last, (now - me["last"]) / 3600))
            if why:
                text += ". Its last pass: %s" % why
            with open(f + ".tmp", "w") as out:
                json.dump({"id": fid, "t": stamp, "kind": "idle", "text": text, "key": "idle:%s:%s" % (name, last),
                           "ack": None, "progress": False}, out)
            os.replace(f + ".tmp", f)
            me["flag"] = f
        tmp = path + ".%d.tmp" % os.getpid()
        with open(tmp, "w") as out:
            json.dump(st, out, indent=1)
        os.replace(tmp, path)
    except (OSError, ValueError):
        pass          # the flag is for reading; the pass goes on


def planners(qdir):
    with open(os.path.join(qdir, "config.json")) as f:
        cfg = json.load(f)
    ps = cfg.get("planners") or []
    if not ps:
        sys.exit("multi.py: config.json has no \"planners\"")
    return ps


def run(cmd, args, timeout):
    return subprocess.run(["bash", "-c", cmd + " " + " ".join(args)], capture_output=True, text=True, timeout=timeout)


def main():
    if len(sys.argv) < 3:
        sys.exit("usage: multi.py DIR VERB [ARGS ...]")
    qdir, verb, args = sys.argv[1], sys.argv[2], sys.argv[2:]
    if verb == "said":
        try:
            n = int(args[1]) if len(args) > 1 else 40
            with open(said_path(qdir)) as f:
                sys.stdout.write("".join(f.readlines()[-n:]))
        except (OSError, ValueError):
            print("nothing kept yet (%s)" % said_path(qdir))
        return
    ps = planners(qdir)
    primary = ps[0]
    if verb not in FAN_OUT:
        # Not a shared verb: the primary's, with its own output and exit status, as before.
        r = subprocess.run(["bash", "-c", primary["cmd"] + " " + " ".join(args)])
        sys.exit(r.returncode)
    if verb == "plan":
        jobs = []
        for i, p in enumerate(ps):
            began = time.time()
            try:
                r = run(p["cmd"], args, timeout=p.get("timeout_s", 1800))
            except subprocess.TimeoutExpired:
                keep(qdir, verb, p["name"], "", "TIMED OUT after %.0f s" % (time.time() - began))
                if i == 0:
                    sys.exit("multi.py: %s's plan timed out" % p["name"])
                watch_idle(qdir, p["name"], 0, why="TIMED OUT after %.0f s" % (time.time() - began))
                sys.stderr.write("multi.py: %s's plan timed out; its jobs are left out\n" % p["name"])
                continue
            if r.returncode != 0:
                keep(qdir, verb, p["name"], r.stderr or r.stdout, "FAILED (exit %d) after %.1f s" % (r.returncode, time.time() - began))
                if i == 0:
                    sys.stderr.write(r.stderr or r.stdout)
                    sys.exit(r.returncode)
                sys.stderr.write("multi.py: %s's plan failed (%d): %s\n" % (p["name"], r.returncode, (r.stderr or r.stdout).strip()[-300:]))
                said = [l.strip() for l in (r.stderr or r.stdout).splitlines() if l.strip()]
                watch_idle(qdir, p["name"], 0, why="FAILED (exit %d): %s" % (r.returncode, (said or ["it said nothing"])[0][:240]))
                continue
            try:
                got = json.loads(r.stdout or "[]")
            except ValueError:
                keep(qdir, verb, p["name"], r.stderr, "printed no JSON list after %.1f s" % (time.time() - began))
                if i == 0:
                    sys.stderr.write(r.stdout[-400:])
                    sys.exit(1)
                sys.stderr.write("multi.py: %s's plan printed no JSON list\n" % p["name"])
                watch_idle(qdir, p["name"], 0, why="it printed no JSON list")
                continue
            keep(qdir, verb, p["name"], r.stderr, "%s; %d job(s) in %.1f s" % ("it said the above" if (r.stderr or "").strip() else "it said nothing", len(got), time.time() - began))
            if i == 0 and r.stderr:
                sys.stderr.write(r.stderr)
            watch_idle(qdir, p["name"], len(got))
            jobs.extend(got)
        print(json.dumps(jobs, indent=1))
        return
    # collect, sync [HOST], chores: everyone, in order.
    status, said = 0, []
    for i, p in enumerate(ps):
        try:
            r = run(p["cmd"], args, timeout=p.get("timeout_s", 3600))
        except subprocess.TimeoutExpired:
            keep(qdir, verb, p["name"], "", "TIMED OUT")
            said.append("%s: timed out" % p["name"])
            if i == 0:
                status = 1
            continue
        keep(qdir, verb, p["name"], r.stderr, "FAILED (exit %d)" % r.returncode if r.returncode else "")
        text = (r.stdout or "").strip()
        if i == 0:
            status = r.returncode
            if text:
                said.append(text)
            if r.stderr:
                sys.stderr.write(r.stderr)
        else:
            if r.returncode != 0:
                said.append("%s: %s failed: %s" % (p["name"], verb, (r.stderr or r.stdout).strip()[-200:]))
            elif text:
                said.append("%s: %s" % (p["name"], text))
    if said:
        print("\n".join(said))
    sys.exit(status)


if __name__ == "__main__":
    main()
