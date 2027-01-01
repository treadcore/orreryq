#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""flags.py QUEUE [sweep [--do] | list]: each open flag, over or standing.

Paul, 24 November: "look at all the flags. Address them one at a time. with suggestions forward.
Should We acknoeldge all our flags?", then "impliment a solution to addressing the flags. Do I need
to routinly address the flags, or promote manually?" (docs/navigation-lab-report.md, Section VII).

THERE WERE 111, AND EIGHT THINGS. A flag is raised once a key, and the keys carry the hour: a lane
that could not be reached for a night raised a flag an hour, a machine that ran hot one a heat
episode. Of the 111 open on 24 November, 63 said a lane could not be reached on 17 to 20 November,
every one of those machines answering or removed since; 29 said a machine had run hot, every one
since cooled or removed. Acknowledge all would have cleared them and the five that still wait on a
decision with them, which is why nobody pressed it and why the column's red count stopped meaning
anything.

THE RULE: A FLAG WHOSE CONDITION HAS ENDED IS OVER; ONE THAT WAITS ON A PERSON STANDS. Each kind is
asked its own question of the files the keeper keeps (lanes/, temps.json, plan/crucible.json,
plan/growth.json, plan/boots.json, keeper.json, queue/):

  host H      over when H's lane says anything but "unreachable" now, or H left the queue;
  heat H      over when H reads under its limit and is not cooling, or H left the queue;
  crucible I  over when island I has no failures now and has run segments past the flagged one;
  size WHERE  over when growth.py no longer warns of WHERE; an older flag of a place still over
              is over too, superseded by the newest (which stands: purge or raise the limit);
  boot H      over when boots.json reads H since a later boot and nothing back different, or H
              left the queue; or when the record of the flagged boot itself, read again, holds
              nothing flagged and SAYS WHY (boots.py's `explained`: a removable device come into or
              gone from the firmware's boot list, as calber's card reader did three boots running);
  power H     (the hold's, tools/hearth.py: H was powered off and did not answer its wake packet)
              over when H answers again: a lane of it in the queue written since, in any state but
              "unreachable", or a later packet answered. Out of the queue is NOT over here: a
              machine powered off has left the queue, and that is the flag's own condition;
  tomain RID  ("To main" failed, with the planner's reason) over when that run is on main; else it
              stands with the reason
  proof       over when a proof of that line has been asked or read since, the line no longer stands, or
              auto mode is off; else it stands with what holds the proof
  propagated  (a promotion's values not on every machine, tools/plans/treadcore.py) over when the
              planner's record of that promotion, plan/runs/RID/state.json, says it is confirmed, or
              names no machine that differs or whose build failed. On 14 December 36 of the 40 open
              flags were this one, of four promotions, and no rule here could close them;
  watch       over when the keeper asked the planner within the last ten minutes;
  stranded J  STANDS: Resume or Add its machine, cancel it, or acknowledge it on the Flags page
              (which unpins it, Queue.unpin, unless it can run nowhere else: fleet-queue.py's
              stays(), an island segment, a machine's build, a card's lane's job, which keep
              their pin and wait for Resume). The sweep never acknowledges one: an ack here would
              not unpin it, and the keeper already closes one whose job is no longer stranded;
  restart     a failure after a restart (key auto-restart-failed:) stands until `auto-restart on` is
              given again, a person's word (fleet-queue.py), and is then over, its decision made; a
              machine still asking for a boot after one (key auto-restart:) always stands: a person
              reads its update log;
  breaker     over when the breaker's stop is down: STOP_ADDING gone, or a person's own (17 December:
              two flags of the 13:26 trip stood four days after it reset itself at 13:56); one that
              says it stays off stands while the stop is up;
  push        (the planner's dry-run push failed) over when a later check, plan/push.json, passed; else
              it stands with what the last check said;
  version pin:NAME  (the brain's source pinned) over when the pin has moved to another name, or when
              the version change to NAME is done (plan/version-change.json); Results keeps the pin;
  any other   stands.

An over flag is acknowledged as a person's Ack would be, `ack: {t, by}`, with `by` saying why --
"sweep: boburner answers (running)" -- so the record keeps what closed it. Nothing is deleted.
plan/flags.json is the sweep's account: each flag, over or standing, and for each standing one
what deciding it means. Without --do nothing is written but that account.

The keeper's housekeeping runs `sweep --do` every five minutes (tools/plans/treadcore.py, chores),
so flags close themselves as their conditions end, and what stays on the Flags page is what needs
a person.
"""

import glob
import importlib.util
import json
import os
import sys
import time


def boot_flagged():
    """Which of a boot's facts are flagged when they change: boots.py's own list, read from the file
    beside this one (the keeper runs this with -I, so it is not on the path)."""
    try:
        spec = importlib.util.spec_from_file_location("boots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "boots.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return tuple(mod.FLAGGED)
    except Exception:
        return None


BOOT_FLAGGED = boot_flagged()


def load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


class Fleet:
    """What the keeper's files say now."""

    def __init__(self, qdir, now=None):
        self.q = qdir
        self.now = now if now is not None else time.time()
        cfg = load(os.path.join(qdir, "config.json"), {}) or {}
        self.hosts = {h.get("name") for h in cfg.get("hosts", []) if h.get("name")}
        self.auto_restart = bool(cfg.get("auto_restart"))
        self.lanes = {}
        for f in glob.glob(os.path.join(qdir, "lanes", "*.json")):
            j = load(f)
            if j and j.get("host"):
                j["_age"] = self.now - os.path.getmtime(f)
                self.lanes[j["host"]] = j
        self.temps = load(os.path.join(qdir, "temps.json"), {}) or {}
        self.crucible = load(os.path.join(qdir, "plan", "crucible.json"), {}) or {}
        growth = load(os.path.join(qdir, "plan", "growth.json"), {}) or {}
        self.size_warnings = ((growth.get("sizes") or {}).get("warnings")) or []
        self.boots = load(os.path.join(qdir, "plan", "boots.json"), {}) or {}
        self.keeper = load(os.path.join(qdir, "keeper.json"), {}) or {}
        try:
            with open(os.path.join(qdir, "STOP_ADDING")) as f:
                self.stop = "breaker" if f.read().startswith("breaker") else "person"
        except OSError:
            self.stop = None
        self.pin = ((load(os.path.join(qdir, "plan.json"), {}) or {}).get("crucible") or {}).get("pin")
        self.change = load(os.path.join(qdir, "plan", "version-change.json"), {}) or {}
        self.power = load(os.path.join(qdir, "hearth", "power.json"), {}) or {}
        # The keeper's heartbeat: its files are the present only while it beats.
        beat = os.path.join(qdir, "keeper.beat")
        self.beating = os.path.exists(beat) and self.now - os.path.getmtime(beat) < 300
        self.queued = set()
        for f in glob.glob(os.path.join(qdir, "queue", "*.json")):
            j = load(f)
            if j and j.get("id"):
                self.queued.add(j["id"])

    def in_queue(self, host):
        # A machine is in the queue while any lane of it is: calber-cuda is calber's.
        return host in self.hosts or any(h.split("-")[0] == host for h in self.hosts)

    def stamp_age(self, s):
        try:
            return self.now - time.mktime(time.strptime(s, "%Y-%m-%dT%H:%M:%S"))
        except (TypeError, ValueError):
            return None


def judge(flag, fleet, newest_size):
    """(over, why, decide): why it is over, or what deciding it means."""
    kind = flag.get("kind", "")
    key = flag.get("key", "")
    parts = key.split(":")
    subject = parts[1] if len(parts) > 1 else ""

    if kind == "host":
        lane = fleet.lanes.get(subject)
        if not fleet.in_queue(subject):
            return True, "%s is no longer in the queue" % subject, ""
        # The keeper writes "unreachable" for a lane it cannot reach and one of a dozen other words for
        # one it can (running, idle, fetching, delivering, reporting, cooling, paused, off ...), and a
        # lane's file is written when its state changes, not while a forty-minute segment runs: the
        # state is the answer. The first sweep, of 10:45:57 on 24 November, asked for running, idle or
        # paused, and held saskatchewan-2's flags for the nineteen seconds it was delivering a job.
        if lane and lane.get("state") and lane.get("state") != "unreachable":
            return True, "%s answers (%s)" % (subject, lane["state"]), ""
        return False, "", "%s still cannot be reached: look at the machine (power, address), or Remove it on the Queue's Fleet page" % subject

    if kind == "heat":
        if not fleet.in_queue(subject):
            return True, "%s is no longer in the queue" % subject, ""
        t = fleet.temps.get(subject) or {}
        cpu, hot = t.get("cpu"), t.get("cpu_hot")
        fresh = t.get("t") and fleet.now - t["t"] < 1800
        if fresh and not t.get("cooling") and (cpu is None or hot is None or cpu < hot):
            return True, "%s reads %s C, under its %s" % (subject, cpu if cpu is not None else "no", hot), ""
        return False, "", "%s is still hot or cooling: its lanes wait by themselves; look at its fans if it keeps on" % subject

    if kind == "crucible":
        isl = fleet.crucible.get(subject) or {}
        try:
            seg = int(parts[2])
        except (IndexError, ValueError):
            seg = None
        if not isl:
            return True, "island %s is no longer in the planner's record" % subject, ""
        if isl.get("failures", 0) == 0 and (seg is None or isl.get("segments", 0) > seg):
            return True, "island %s has run %s segments since, none failing now" % (subject, isl.get("segments", 0) - (seg or 0)), ""
        return False, "", "island %s is still failing: read its segment logs (logs/x-%s-*.log)" % (subject, subject)

    if kind == "size":
        # A PLACE AND ITS WHERE (14 December). The Mac's queue is two places with a limit each, the
        # working store and the archive (growth.py): judged by the machine's name alone, the newer of
        # the two flags closed the other as "superseded", and one warning answered for both.
        where = "%s: %s" % (subject, parts[2]) if len(parts) > 2 else subject
        still = [w for w in fleet.size_warnings if w.startswith(where + " ")] if len(parts) > 2 else [w for w in fleet.size_warnings if w.startswith(where + ":")]
        if not still:
            return True, "%s is back under its limit" % where, ""
        if newest_size.get(where) != flag.get("id"):
            return True, "superseded by the newer flag for %s" % where, ""
        if " burn PACK-" in still[0]:
            return False, "", "%s (it removes nothing)" % still[0]
        return False, "", "%s -- purge on Results, Growth (two presses), or raise the limit" % still[0]

    if kind == "boot":
        if not fleet.in_queue(subject):
            return True, "%s is no longer in the queue" % subject, ""
        m = (fleet.boots.get("machines") or {}).get(subject) or {}
        now_id = (m.get("boot") or {}).get("id")
        flagged = parts[2] if len(parts) > 2 else None
        health = fleet.boots.get("health") or []
        quiet = len(health) > 1 and health[0] == "ok"
        if now_id and flagged and now_id != flagged and quiet:
            return True, "%s has booted since, nothing back different" % subject, ""
        # The same boot, read again by a boots.py that knows more: over only when its record holds
        # nothing flagged AND gives the sentence why, which goes into the ack. No sentence, no close.
        this = m.get("boot") or {}
        said = this.get("explained") or []
        if now_id and now_id == flagged and said and BOOT_FLAGGED is not None \
                and not [c for c in this.get("changed") or [] if c and c[0] in BOOT_FLAGGED]:
            return True, "%s's boot is explained: %s" % (subject, "; ".join(said)), ""
        return False, "", "%s came back different: read Settings, After a cut, and say whether the change was meant" % subject

    if kind == "scram" and parts[0] in ("scram-near", "scram-blind"):
        # The heat controller's two warnings (tools/hearth.py, `watch`): each stands while its state does.
        st = load(os.path.join(fleet.q, "hearth", "state.json"), None)
        near = parts[0] == "scram-near"
        if st is not None and str(int(st.get("near_from" if near else "blind_from") or 0)) != subject:
            return True, "the room is cooler again" if near else "a room probe is fresh again", ""
        return False, "", "cool the room: at 90 F every machine is powered off" if near else "look at the room's probes (hearth.py QUEUE probes) and the machine that carries them"

    if kind == "drill":
        # ONE DRILL HOLDING CANDIDATE AFTER CANDIDATE (20 December). The planner closes it (watch_drills) when a candidate passes.
        return False, "", ("look at the drill %s: if it pins a distance or a number the search is tuning, fix the drill, not its floor; if what it asks is "
                           "wanted, leave it, and a candidate that passes closes this" % (parts[2] if len(parts) > 2 else "named"))

    if kind == "power":
        raised = fleet.stamp_age(flag.get("t"))
        for h in sorted(fleet.hosts):
            lane = fleet.lanes.get(h)
            if (h == subject or h.startswith(subject + "-")) and lane and lane.get("state") and lane["state"] != "unreachable" \
                    and raised is not None and lane.get("_age", 1e12) < raised:
                return True, "%s answers again (%s is %s)" % (subject, h, lane["state"]), ""
        o = fleet.power.get(subject) or {}
        if o.get("what") == "on" and o.get("ok") is True and raised is not None and fleet.now - (o.get("done") or 0) < raised:
            return True, "%s answered a later packet" % subject, ""
        return False, "", ("%s was powered off and has not answered since: look at it. A screen standing at the power-off line is a machine that never went down: "
                           "hold its button until it does, then press it (docs/calber-poweroff.md)" % subject)

    if kind == "hands":
        # AN ASK OF THE HEAT HOLD'S TO A PERSON (14 December; tools/hearth_regulator.py, "what only a hand
        # can do"): switch a machine off, or on, that the queue is not allowed to switch. It stands while
        # the hold still asks, and the hold ends it: the machine seen off, or answering again, or the
        # room no longer wanting it. Its last word is the hold's own.
        hold = load(os.path.join(fleet.q, "hearth", "hold.json"), {}) or {}
        what, when = (parts + ["", ""])[2:4]
        a = (hold.get("hands") or {}).get(subject) or {}
        if a.get("what") == what and str(a.get("t")) == when:
            return False, "", ("switch %s %s by hand: the heat hold asks, and closes this itself when it sees the machine %s. To stop being asked about it: "
                               "hearth.py QUEUE machine %s switch never" % (subject, what, "gone" if what == "off" else "answer", subject))
        d = (hold.get("hands_done") or {}).get(subject) or {}
        if d.get("what") == what and str(d.get("t")) == when and d.get("how"):
            return True, "the heat hold: %s" % d["how"], ""
        return True, "the heat hold no longer asks for it", ""

    if kind == "propagated":
        st = load(os.path.join(fleet.q, "plan", "runs", subject, "state.json"), None) if subject else None
        if st is None:
            return False, "", "promotion %s has no record to read: look at Queue, Runs" % (subject or "?")
        if st.get("confirmed"):
            return True, "%s's values were confirmed on every machine that answers, %s" % (subject, st["confirmed"]), ""
        bad = sorted(n for n, v in (st.get("hosts") or {}).items() if str(v).startswith("differs") or "failed" in str(v))
        if st.get("hosts") and not bad:
            return True, "no machine differs from %s now, and no build of it has failed" % subject, ""
        return False, "", "%s: %s -- a machine that differs has built something else: read its build log (logs/prep-MACHINE-*.log)" % (
            subject, ", ".join(bad) or "not read yet")

    if kind == "tomain" and subject == "line":
        # The planner's own "proved past main and did NOT go to main" (14 December): over once that head
        # is no longer the line's -- it went to main, or the line moved on and waits for its own proof.
        line = (load(os.path.join(fleet.q, "plan", "state.json"), {}) or {}).get("local_line") or {}
        head = parts[2] if len(parts) > 2 else ""
        if not line.get("promotions") or not str(line.get("commit", "")).startswith(head):
            return True, "the line %s no longer stands: it went to main or was replaced" % head[:7], ""
        return False, "", "%s -- mend what it names; the planner tries again at the next proof (or: fleet-queue.py QUEUE resolve)" % flag.get("text", "")

    if kind == "line" and parts[0] in ("map-held", "line-under"):
        # "HELD OFF MAIN by a map" and "reads under main" (24 December): the flag of 2b1da4b held by industry
        # and island stood four days after 2b1da4b went to main, because nothing closed a line flag. Over once
        # that head is no longer the line's: it went to main, or the line was undone or replaced.
        line = (load(os.path.join(fleet.q, "plan", "state.json"), {}) or {}).get("local_line") or {}
        head = subject
        if not line.get("promotions") or not str(line.get("commit", "")).startswith(head):
            return True, "the line %s no longer stands: it went to main or was replaced" % head[:7], ""
        return False, "", "%s -- a person's call: acknowledge it to keep the line off main, or send it (fleet-queue.py QUEUE resolve)" % flag.get("text", "")

    if kind == "tomain":
        # "To main for RID failed: WHY" (fleet-queue.py approve, 14 December): over once that run is on main.
        st = load(os.path.join(fleet.q, "plan", "runs", subject, "state.json"), {}) or {}
        if st.get("status") == "approved":
            return True, "%s is on main now" % subject, ""
        return False, "", "%s -- mend what it names, then press To main again (or: fleet-queue.py QUEUE approve %s)" % (flag.get("text", ""), subject)

    if kind == "proof":
        # The planner's "no proof has been asked" (14 December): over once a proof is asked or read after the
        # flag, the line it names has gone to main or been replaced, or auto mode is off (a person's choice).
        st = load(os.path.join(fleet.q, "plan", "state.json"), {}) or {}
        pf, line = st.get("proof") or {}, st.get("local_line") or {}
        age = fleet.stamp_age(flag.get("t"))
        newest = max(pf.get("last_at") or 0, pf.get("asked_at") or 0)
        if not (load(os.path.join(fleet.q, "config.json"), {}) or {}).get("auto"):
            return True, "auto mode is off: no proof is asked until a person turns it on", ""
        if not line.get("promotions") or (subject and not str(line.get("commit", "")).startswith(subject)):
            return True, "the line %s no longer stands: it went to main or was replaced" % (subject[:7] or "?"), ""
        if age is not None and newest and fleet.now - newest < age:
            return True, "a proof of the line %s has been asked since" % subject[:7], ""
        return False, "", "%s" % flag.get("text", "").split(": ", 1)[-1]

    if kind == "watch":
        age = fleet.stamp_age(fleet.keeper.get("last_plan"))
        if age is not None and age < 600:
            return True, "the planner was asked %d s ago" % age, ""
        return False, "", "the planner has not been asked for %s: read Settings, Keeper" % ("ever" if age is None else "%d min" % (age / 60))

    if kind == "stranded":
        jid = key.split(":", 1)[1] if ":" in key else ""
        if jid and jid not in fleet.queued:
            # The keeper closes these itself (rehome); a job gone from the queue is gone.
            return True, "%s is no longer queued" % jid, ""
        return False, "", "%s waits for its machine: Resume or Add it, cancel the job, or Acknowledge it on the Flags page to let any machine take it" % (jid or "a job")

    if kind == "restart":
        # Two flags share the kind (24 November, 11:28: the second was raised a minute after restarts
        # came back on, and the first version of this rule would have closed it). Only the failure's
        # decision is `auto-restart on`.
        if key.startswith("auto-restart-failed:"):
            if fleet.auto_restart:
                return True, "automatic restarts are on again", ""
            return False, "", "automatic restarts are off until a person says `auto-restart on`; read why the job failed first"
        return False, "", "%s still asks for a boot after one: read /var/log/fleet-update.log there" % (subject or "a machine")

    if kind == "breaker":
        if fleet.stop != "breaker":
            return True, "the breaker has reset: the queue adds again" if fleet.stop is None else "the breaker's stop is gone (a person's stop is up)", ""
        return False, "", "the breaker holds the queue: read logs/ for the failures, then Resume adding on the Queue page"

    if kind == "version" and key.startswith("pin:"):
        name = key[4:]
        if fleet.pin and fleet.pin != name:
            return True, "the pin has moved to %s" % fleet.pin, ""
        if fleet.change.get("name") == name and fleet.change.get("stage") == "done":
            return True, "version %s is done: %s" % (name, fleet.change.get("now", "built")), ""
        return False, "", "version %s is under way: it closes when every island has built it" % name

    if kind == "push":
        # "no push permission to URL BRANCH" (the planner's push_check, a dry run each pass): over when a
        # later check passed. The flag of 30 December was raised 79 seconds after the Mac's boot, before the
        # network answered, and stood two days beside a push.json that said ok at every pass since.
        st = load(os.path.join(fleet.q, "plan", "push.json"), {}) or {}
        if st.get("ok") and str(st.get("checked", "")) > str(flag.get("t", "")):
            return True, "a later check could push (%s)" % st.get("checked"), ""
        return False, "", ("%s -- the last check (%s) says: %s. From this Mac: ssh -T -p 443 git@ssh.github.com must greet an account with "
                           "write access to the repository; until then promotions stay on the line") % (
                               flag.get("text", ""), st.get("checked", "never"), st.get("detail", "nothing"))

    return False, "", "a person's to read"


def sweep(qdir, do=False, now=None):
    fleet = Fleet(qdir, now)
    files = sorted(glob.glob(os.path.join(qdir, "flags", "*.json")))
    open_flags = []
    for f in files:
        j = load(f)
        if j is None or j.get("ack") or j.get("progress"):
            continue
        j["_file"] = f
        open_flags.append(j)
    # The newest open flag of each place over its size limit: the one that may stand.
    newest_size = {}
    for j in open_flags:
        if j.get("kind") == "size":
            kp = j.get("key", "").split(":")
            newest_size["%s: %s" % (kp[1], kp[2]) if len(kp) > 2 else (kp[1] if len(kp) > 1 else "")] = j.get("id")
    over, standing = [], []
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(fleet.now))
    for j in open_flags:
        # A SWEEP WITH NO KEEPER CLOSES NOTHING: without its heartbeat, its files are not the present.
        if fleet.beating:
            is_over, why, decide = judge(j, fleet, newest_size)
        else:
            is_over, why, decide = False, "", "the keeper is not beating, so nothing it wrote is current: Start it (the header's switch)"
        row = {"id": j.get("id"), "t": j.get("t"), "kind": j.get("kind"), "text": j.get("text")}
        if is_over:
            row["why"] = why
            over.append(row)
            if do:
                f = j.pop("_file")
                j["ack"] = {"t": stamp, "by": "sweep: " + why}
                with open(f + ".tmp", "w") as out:
                    json.dump(j, out)
                os.replace(f + ".tmp", f)
        else:
            row["decide"] = decide
            standing.append(row)
    doc = {"at": stamp, "done": do, "over": over, "standing": standing}
    pd = os.path.join(qdir, "plan")
    if os.path.isdir(pd):
        with open(os.path.join(pd, "flags.json.tmp"), "w") as f:
            json.dump(doc, f, indent=1)
        os.replace(os.path.join(pd, "flags.json.tmp"), os.path.join(pd, "flags.json"))
    if do and over:
        with open(os.path.join(qdir, "events.jsonl"), "a") as f:
            f.write(json.dumps({"t": stamp, "event": "flags swept", "over": len(over), "standing": len(standing)}) + "\n")
    return doc


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[0], file=sys.stderr)
        return 2
    qdir, verb = argv[1], (argv[2] if len(argv) > 2 else "list")
    if verb not in ("sweep", "list"):
        print("flags.py QUEUE [sweep [--do] | list]", file=sys.stderr)
        return 2
    doc = sweep(qdir, do=(verb == "sweep" and "--do" in argv))
    by = {}
    for r in doc["over"]:
        by.setdefault(r["kind"], []).append(r)
    print("%d open flags: %d over%s, %d standing" % (len(doc["over"]) + len(doc["standing"]), len(doc["over"]),
                                                     " (acknowledged)" if doc["done"] else " (nothing written: sweep --do acknowledges them)",
                                                     len(doc["standing"])))
    for kind, rows in sorted(by.items(), key=lambda kv: -len(kv[1])):
        print("  over  %-9s %3d  e.g. %s" % (kind, len(rows), rows[-1]["why"]))
    for r in doc["standing"]:
        print("  STANDS %-8s %s  %s\n           -> %s" % (r["kind"], r["t"], r["text"][:110], r["decide"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
