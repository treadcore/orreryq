#!/usr/bin/env python3
"""dashboard.py: the Queue's Dashboard as a document. What wants a hand, and the day in a strip a machine.

    python3 -I tools/dashboard.py QUEUE           the document, as JSON (the keeper's status is asked)
    python3 -I tools/dashboard.py QUEUE --say     the same in sentences, for a terminal

Paul, 14 December 2026: "The Raspberry Pis, a series of computers, don't support power off and on and
wake-on-LAN. Add a way to disallow wake-on-LAN and powering off; instead show an icon asking the user
to please turn off or on certain devices. Perhaps a dashboard that shows a summary of the timeline,
and these types of user confirmations."

IT MEASURES NOTHING AND DECIDES NOTHING. Every figure here is another tool's, read from the file that
tool keeps: the asks are the heat hold's (QUEUE/hearth/hold.json, `hands`: tools/hearth_regulator.py
raises and ends them), the flags are the keeper's (its status), the strips are the Timeline's own
day (QUEUE/plan/pipeline.json, the planner's bins of the event log), the line and its proof are the
planner's. A dashboard that worked a figure out again would be a second opinion of it, and on the day
the two differed nobody would know which to believe.

WHAT IS IN IT:
  asks     what only a hand can do, oldest first: the machine, `off` or `on`, the watts, the hold's
           own sentence, how long it has stood, and its flag's id
  wants    the other flags not acknowledged that are not news of progress, newest first; flags
           that say the same thing of different jobs (five segments stranded on one lane) are one
           row with their number and their ids
  news     how many flags are news of progress (candidates, promotions): the Flags page has them
  strips   a machine: its last 24 hours as 24 figures, the share of each hour it worked (its lanes'
           mean) and the share it was switched off; and the day's share at work
  counts   the roster in six numbers: at work, idle, rested by the hold, off by the hold, paused by a
           person, not answering
  say      the day in a few sentences: the fleet, the queue, the line and main

treadcore-view.py puts it in the app's answer as "dashboard"; src/dashboard.rs draws it.
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HOURS = 24


def load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def ago(s):
    s = int(max(0, s))
    return "%d s" % s if s < 120 else "%d min" % (s // 60) if s < 7200 else "%.1f h" % (s / 3600) if s < 172800 else "%d days" % (s // 86400)


def stamp_s(s):
    try:
        return time.mktime(time.strptime(s, "%Y-%m-%dT%H:%M:%S"))
    except (TypeError, ValueError):
        return None


def strips(qdir, cfg, day):
    """Each machine's last 24 hours from the Timeline's day: (worked, off) a share of each hour, 0 to 100."""
    of = {}
    for h in (cfg.get("hosts") or []) + (cfg.get("bench") or []):
        name = h.get("name", "")
        of[name] = h.get("lane_of") or (name[:-5] if name.endswith("-cuda") else name)
    width = float(day.get("bin_min") or 5.0)
    per = max(1, int(round(60.0 / width)))
    lanes = {}
    for l in day.get("lanes") or []:
        busy, off = [0.0] * HOURS, [0.0] * HOURS
        for b in l.get("bins") or []:
            hour = int(b[0]) // per
            if not 0 <= hour < HOURS:
                continue
            for stage, pct in zip(b[1::2], b[2::2]):
                if stage == "~off":
                    off[hour] += pct / per
                elif not str(stage).startswith("~"):
                    busy[hour] += pct / per
        lanes[l.get("host", "")] = (busy, off)
    out = {}
    for lane, (busy, off) in lanes.items():
        m = out.setdefault(of.get(lane, lane), {"busy": [0.0] * HOURS, "off": [0.0] * HOURS, "lanes": 0})
        m["lanes"] += 1
        for i in range(HOURS):
            m["busy"][i] += busy[i]
            m["off"][i] = max(m["off"][i], off[i])
    # A SECOND LANE WITH A ROW OF ITS OWN HAS A STRIP OF ITS OWN. The roster gives saskatchewan-2 a
    # row (it is registered as a machine), and the first picture of this page said "nothing on record
    # for the day" beside it while its day was in saskatchewan's mean. Its machine's strip still
    # counts it; its own row shows its own.
    for lane, (busy, off) in lanes.items():
        if lane not in out:
            out[lane] = {"busy": list(busy), "off": list(off), "lanes": 1}
    for m in out.values():
        m["busy"] = [min(100, int(round(v / m["lanes"]))) for v in m["busy"]]
        m["off"] = [min(100, int(round(v))) for v in m["off"]]
        m["busy_pct"] = int(round(sum(m["busy"]) / float(HOURS)))
    return out


def build(qdir, status, now=None):
    now = time.time() if now is None else now
    status = status or {}
    cfg = load(os.path.join(qdir, "config.json"), {}) or {}
    hold = load(os.path.join(qdir, "hearth", "hold.json"), {}) or {}
    pipe = load(os.path.join(qdir, "plan", "pipeline.json"), {}) or {}
    flags = [f for f in status.get("flags") or [] if isinstance(f, dict)]
    by_key = {f.get("key"): f.get("id") for f in flags}
    hold_fresh = bool(hold.get("auto")) and now - (hold.get("beat") or 0) <= 1800
    asks = []
    for name, a in sorted(((hold.get("hands") or {}) if hold_fresh else {}).items(), key=lambda x: x[1].get("t", 0)):
        asks.append({"name": name, "what": a.get("what"), "at": a.get("at"), "age_s": int(now - a.get("t", now)), "w": a.get("w"), "text": a.get("text", ""),
                     "flag": by_key.get("hands:%s:%s:%s" % (name, a.get("what"), a.get("t")))})
    wants, like = [], {}
    for f in sorted((f for f in flags if f.get("kind") != "hands" and not f.get("progress")), key=lambda f: f.get("t") or "", reverse=True):
        same = (f.get("kind"), re.sub(r"\d+", "#", f.get("text", "")))
        if same in like:
            like[same]["n"] += 1
            like[same]["ids"].append(f.get("id"))
            continue
        like[same] = {"id": f.get("id"), "kind": f.get("kind"), "at": f.get("t"), "text": f.get("text", ""),
                      "age_s": int(now - (stamp_s(f.get("t")) or now)), "n": 1, "ids": [f.get("id")]}
        wants.append(like[same])
    roster = [r for r in status.get("roster") or [] if isinstance(r, dict)]
    c = {"work": 0, "idle": 0, "rested": 0, "off": 0, "paused": 0, "away": 0}
    for r in roster:
        if r.get("rest") == "hold":
            c["rested" if r.get("joined") else "off"] += 1
        elif r.get("rest") == "deaf" or r.get("state") == "cannot be reached":
            c["away"] += 1
        elif not r.get("joined"):
            continue                      # set aside by a person, or only registered: not the day's fleet
        elif r.get("paused"):
            c["paused"] += 1
        elif r.get("state") in ("running", "stopping", "leaving", "restarting after its job"):
            c["work"] += 1
        else:
            c["idle"] += 1
    zoom = next((z for z in ((pipe.get("timeline") or {}).get("zoom") or []) if z.get("name") == "day"), {})
    st = strips(qdir, cfg, zoom)
    queued = sum(int((v or {}).get("queue", 0)) for v in (status.get("counts") or {}).values())
    running = sum(int((v or {}).get("running", 0)) for v in (status.get("counts") or {}).values())
    line, proof = pipe.get("line") or {}, pipe.get("proof") or {}
    say = []
    parts = ["%d at work" % c["work"]]
    for k, words in (("idle", "%d idle"), ("rested", "%d rested by the heat hold"), ("off", "%d switched off by the heat hold"), ("paused", "%d paused by a person"), ("away", "%d not answering")):
        if c[k]:
            parts.append(words % c[k])
    say.append("The fleet: " + ", ".join(parts) + ".")
    say.append("The queue: %d job%s running, %d waiting.%s" % (running, "" if running == 1 else "s", queued, "" if status.get("keeper_pid") else " NO KEEPER IS RUNNING: nothing is started."))
    if line.get("promotions"):
        p = " Its proof so far: %+.2f +/- %.2f a seat over %d seeds." % (proof["d"], proof["se"], proof["seeds"]) if proof.get("seeds") and str(proof.get("head", ""))[:7] == str(line.get("commit", ""))[:7] else " Its proof is not read yet."
        say.append("The line is %d generation%s past main, at %s.%s" % (line["promotions"], "" if line["promotions"] == 1 else "s", str(line.get("commit", ""))[:7], p))
    elif pipe.get("commit"):
        say.append("Main has every generation (%s)." % str(pipe["commit"])[:7])
    return {"at": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now)), "asks": asks, "wants": wants,
            "news": sum(1 for f in flags if f.get("progress")), "strips": st, "strip_from_min": zoom.get("from_min"), "counts": c, "say": say,
            "hold": {"acting": hold_fresh, "last": (hold.get("beat") and time.strftime("%H:%M", time.localtime(hold["beat"]))) or ""}}


def said(doc):
    """The document in sentences."""
    out = list(doc["say"])
    if not doc["asks"] and not doc["wants"]:
        out.append("Nothing wants a hand.")
    for a in doc["asks"]:
        out.append("SWITCH %s %s (asked %s ago): %s" % (str(a["what"]).upper(), a["name"], ago(a["age_s"]), a["text"]))
    for w in doc["wants"]:
        out.append("%s, %s ago%s: %s" % (w["kind"], ago(w["age_s"]), " (%d like it)" % w["n"] if w["n"] > 1 else "", w["text"]))
    if doc["news"]:
        out.append("%d flag(s) of news (candidates, promotions) are on Results, Flags." % doc["news"])
    for name, s in sorted(doc["strips"].items()):
        out.append("%-14s %3d%% at work  %s" % (name, s["busy_pct"], "".join("#" if b >= 50 else "o" if o >= 50 else "+" if b > 0 else "." for b, o in zip(s["busy"], s["off"]))))
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    qdir = os.path.abspath(argv[1])
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "fleet-queue.py"), qdir, "status", "--json"], capture_output=True, text=True, timeout=120)
        status = json.loads(r.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        status = {}
    doc = build(qdir, status)
    if "--say" in argv[2:]:
        if not status:
            print("(the keeper's status did not answer: the roster and the flags are not in this)")
        print("\n".join(said(doc)))
    else:
        print(json.dumps(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
