#!/usr/bin/env python3
"""read_watch.py -- read-only watches of the grove queue for a read asked on another session's behalf
(*Read for Another Session*, Section X). Each polls the queue's files every 30 seconds, prints a line only
when what it sees changes, and exits when the read is in. Neither writes anything.

    python3 -I tools/report/read_watch.py census JOB              a census job: made, queued, running, done
    python3 -I tools/report/read_watch.py families OLD_HEAD MAIN  the families of the line's next head on MAIN

`census` follows one job (r0364-00) from the run's plan to its end: the commit it was built on, the
machine, rc and seconds. `families` waits for the planner to put its line above MAIN (a head that is not
OLD_HEAD and whose parent is MAIN, read with git from the treadcore checkout), counts that head's prepare
jobs, then follows the families job of exactly `defaults@HEAD` and prints its verdict from
plan/families.json. Matching the head's name exactly matters: a watch that took any `defaults@` title once
reported an old job (f0262) as the new one. Both give up after 12 hours.

Run as a script, not as a one-line `python3 -c`: a long inline program is refused by the session's safety
check. macOS has no `timeout`, so the deadline is the script's own.
"""
import glob
import json
import os
import subprocess
import sys
import time

TC = os.path.expanduser("~/code/treadcore")
Q = os.path.join(TC, "build", "queue", "grove")
END = time.time() + 12 * 3600
seen = {}


def load(p, d=None):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return d


def say(key, text):
    if seen.get(key) != text:
        seen[key] = text
        print("%s %s" % (time.strftime("%H:%M:%S"), text), flush=True)


def where(jid):
    """(state, file) of a job: done, failed, stopped, running on LANE, queued, or not made yet."""
    for w, word in (("done", "done"), ("failed", "failed"), ("stopped", "stopped"), ("running/*", "running"), ("queue", "queued")):
        fs = glob.glob(os.path.join(Q, w, "*-%s.json" % jid))
        if fs:
            return (word if word != "running" else "running on " + os.path.basename(os.path.dirname(fs[0]))), fs[0]
    return "not made yet", None


def census(jid):
    while time.time() < END:
        st, f = where(jid)
        extra = ""
        d = load(f, {}) if f else {}
        if d:
            extra = " (built on %s)" % (d.get("after_host") or "?").rsplit("-", 1)[-1]
            if st in ("done", "failed", "stopped"):
                extra += " host %s rc %s %ss" % (d.get("host"), d.get("rc"), d.get("seconds"))
        say("job", "%s %s%s" % (jid, st, extra))
        if st in ("done", "failed", "stopped"):
            return 0 if st == "done" else 1
        time.sleep(30)
    print("not done within 12 hours", flush=True)
    return 1


def families(old_head, main):
    old_head, main = old_head[:7], main[:7]
    while time.time() < END:
        st = load(os.path.join(Q, "plan", "state.json"), {}) or {}
        head = ((st.get("local_line") or {}).get("commit") or "")[:7]
        if not head or head == old_head:
            say("line", "local line head %s (waiting for the replay onto %s)" % (head or "none", main))
            time.sleep(30)
            continue
        parent = subprocess.run(["git", "-C", TC, "log", "-1", "--format=%h", head + "^"], capture_output=True, text=True).stdout.strip()[:7]
        say("line", "local line head %s on %s" % (head, parent or "?"))
        if parent != main:
            time.sleep(30)
            continue
        preps = [f for w in ("queue", "running/*", "done") for f in glob.glob(os.path.join(Q, w, "*prep-*-%s.json" % head))]
        say("prep", "prepare jobs for %s: %d" % (head, len(preps)))
        name = "defaults@" + head
        found = None
        for w in ("queue", "running/*", "done", "failed"):
            for f in glob.glob(os.path.join(Q, w, "*-f[0-9]*.json")):
                j = load(f, {}) or {}
                if j.get("title", "").endswith(name):
                    found = (w.split("/")[0], j.get("id"), j.get("host"), j.get("seconds"), os.path.basename(os.path.dirname(f)))
        if found:
            w, jid, host, secs, lane = found
            say("job", "%s %s for %s%s" % (jid, "running on " + lane if w == "running" else w, name,
                                          " host %s %ss" % (host, secs) if w in ("done", "failed") else ""))
            v = (load(os.path.join(Q, "plan", "families.json"), {}) or {}).get(name)
            if v and v.get("job") == jid:
                say("verdict", "%s %s (job %s): %s" % (name, v.get("verdict"), jid, "; ".join(
                    "%s %d/%d" % (x["family"], x["held"], x["runs"]) for x in v.get("families", []))))
                return 0
            if w == "failed":
                return 1
        time.sleep(30)
    print("no verdict within 12 hours", flush=True)
    return 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["census"] and len(a) == 2:
        sys.exit(census(a[1]))
    if a[:1] == ["families"] and len(a) == 3:
        sys.exit(families(a[1], a[2]))
    raise SystemExit(__doc__.split("\n\n")[1])
