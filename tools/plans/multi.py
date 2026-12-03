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
    anything else   (now, resolve, runs, approve, push-check, new, cancel ...) the primary only:
                    those are its verbs.

With no "planners" in config.json it is a pass-through to "planner_primary" (or fails loudly).
"""
import json
import os
import subprocess
import sys

FAN_OUT = {"plan", "collect", "sync", "chores"}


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
    ps = planners(qdir)
    primary = ps[0]
    if verb not in FAN_OUT:
        # Not a shared verb: the primary's, with its own output and exit status, as before.
        r = subprocess.run(["bash", "-c", primary["cmd"] + " " + " ".join(args)])
        sys.exit(r.returncode)
    if verb == "plan":
        jobs = []
        for i, p in enumerate(ps):
            try:
                r = run(p["cmd"], args, timeout=p.get("timeout_s", 1800))
            except subprocess.TimeoutExpired:
                if i == 0:
                    sys.exit("multi.py: %s's plan timed out" % p["name"])
                sys.stderr.write("multi.py: %s's plan timed out; its jobs are left out\n" % p["name"])
                continue
            if r.returncode != 0:
                if i == 0:
                    sys.stderr.write(r.stderr or r.stdout)
                    sys.exit(r.returncode)
                sys.stderr.write("multi.py: %s's plan failed (%d): %s\n" % (p["name"], r.returncode, (r.stderr or r.stdout).strip()[-300:]))
                continue
            try:
                got = json.loads(r.stdout or "[]")
            except ValueError:
                if i == 0:
                    sys.stderr.write(r.stdout[-400:])
                    sys.exit(1)
                sys.stderr.write("multi.py: %s's plan printed no JSON list\n" % p["name"])
                continue
            if i == 0 and r.stderr:
                sys.stderr.write(r.stderr)
            jobs.extend(got)
        print(json.dumps(jobs, indent=1))
        return
    # collect, sync [HOST], chores: everyone, in order.
    status, said = 0, []
    for i, p in enumerate(ps):
        try:
            r = run(p["cmd"], args, timeout=p.get("timeout_s", 3600))
        except subprocess.TimeoutExpired:
            said.append("%s: timed out" % p["name"])
            if i == 0:
                status = 1
            continue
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
