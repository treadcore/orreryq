#!/usr/bin/env python3
"""fleet-verbs.py -- the console's verbs that run one of the queue's tools: nets, growth, recordings, bridge,
montage, videos, and every verb added after them. fleet-queue.py hands it any verb it does not know itself:

    fleet-queue.py QUEUE VERB ...   ->   VERBS[VERB](queue, argv)

WHY A FILE OF ITS OWN (Paul, 4 November: "look into making blockages minimized"). The keeper restarts when
fleet-queue.py changes on disk, and a restart sends every running job back to the queue: in two days seven
restarts threw away 71 jobs, 6.7 machine-hours, and most of them were for a new button's verb, which the
keeper never runs. A verb here is read fresh each time a page asks for it; changing one restarts nothing.
A verb that changes what the keeper does (start, stop, machine, project, add) stays in fleet-queue.py.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def delegate(q, tool, args):
    """Run a tool of the queue's with the queue first, and pass on what it says and its exit."""
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, tool), q.d] + args, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    sys.exit(r.returncode)


def background(argv, **kw):
    subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, **kw)


def nets(q, argv):
    # The register of the learned nets and its vault (tools/nets.py): refresh, capture, promote, demote,
    # expire, note, forget. Delegated whole, so the Nets page's buttons are one verb each.
    delegate(q, "nets.py", argv[2:])


def growth(q, argv):
    # crucible's generations sampled, the sizes the fleet's generations fill, and the purge
    # (tools/growth.py): refresh, sizes, purge [--do].
    delegate(q, "growth.py", argv[2:])


def recordings(q, argv):
    # The behaviour-cloning recordings (tools/recordings.py): list, recipe, prove, drop [--do], sweep [--do],
    # keep, unkeep, rerecord, read. The verbs that take minutes go to the background, and the page sees their
    # result when the list is written again.
    tool = os.path.join(HERE, "recordings.py")
    if argv[2:3] and argv[2] in ("sweep", "rerecord", "prove", "read", "recipe"):
        background(["sh", "-c", '"$0" -I "$@"; "$0" -I "$1" "$2" list >/dev/null 2>&1', sys.executable, tool, q.d] + argv[2:])
        print("recordings %s: begun in the background" % argv[2])
        sys.exit(0)
    delegate(q, "recordings.py", argv[2:])


def bridge(q, argv):
    # A world milestone shipped as the game's Gladiator, or a clone as the Scholar (tools/bridge.py). Ship
    # tests, commits and pushes on a worktree of origin/main, minutes: in the background, logged.
    if argv[2:3] in (["ship"], ["ship-clone"]) and argv[3:4]:
        log = os.path.join(q.d, "plan", "bridge-ship.log" if argv[2] == "ship" else "clone-ship.log")
        subprocess.Popen(["sh", "-c", '"$0" -I "$@" > "$LOG" 2>&1', sys.executable, os.path.join(HERE, "bridge.py"), q.d] + argv[2:4],
                         env=dict(os.environ, LOG=log), stdin=subprocess.DEVNULL, start_new_session=True)
        print("bridge %s %s: begun; plan/%s says how it went" % (argv[2], argv[3], os.path.basename(log)))
        sys.exit(0)
    delegate(q, "bridge.py", argv[2:])


def montage(q, argv):
    # The generations since the last film, as a film (tools/montage.py). make goes to the background, and the
    # Montage page follows plan/montage.json; open N plays film N in this machine's own player. trailer is the
    # line's short film (the newest generations committed and one champion's duel), plan/trailer.json its state.
    if argv[2:3] in (["make"], ["trailer"]):
        background([sys.executable, "-I", os.path.join(HERE, "montage.py"), q.d] + argv[2:])
        print("%s: begun; %s" % (argv[2], "the Montage page follows it" if argv[2] == "make" else "plan/trailer.json follows it"))
        sys.exit(0)
    if argv[2:3] == ["open"] and argv[3:4] and argv[3].isdigit():
        mp4 = os.path.join(q.d, "archive", "montages", "%04d" % int(argv[3]), "montage.mp4")
        if not os.path.exists(mp4):
            print("no film %s" % argv[3])
            sys.exit(1)
        background(["open" if sys.platform == "darwin" else "xdg-open", mp4])
        print("playing %s" % mp4)
        sys.exit(0)
    delegate(q, "montage.py", argv[2:])


def videos(q, argv):
    # Results, Videos: a film in orrery's output folder opened in this machine's own player, or shown in its
    # file browser. NAME is a file's name in that folder and nothing else: no path reaches here.
    out = os.environ.get("ORRERY_OUTPUT") or os.path.join(os.path.dirname(HERE), "output")
    verb, name = (argv[2:3] or [""])[0], (argv[3:4] or [""])[0]
    path = os.path.join(out, name)
    if verb not in ("open", "show") or not re.match(r"^[\w.-]+\.mp4$", name) or not os.path.isfile(path):
        print("videos open|show NAME: NAME an .mp4 in %s" % out)
        sys.exit(2)
    mac = sys.platform == "darwin"
    background((["open", path] if verb == "open" else ["open", "-R", path]) if mac else ["xdg-open", path if verb == "open" else out])
    print("%s %s" % ("playing" if verb == "open" else "showing", path))
    sys.exit(0)


def lineage(q, argv):
    # Results, Lineage (tools/report/lineage.py): `lineage [all|PROJECT]` writes the projects' documents again
    # in the background, a few seconds to a minute; `lineage open|show PROJECT NAME` plays or shows a film one
    # of PROJECT's documents names, by its file name. The tool looks the name up: no path reaches it.
    a = argv[2:]
    tool = os.path.join(HERE, "report", "lineage.py")
    if a[:1] in (["open"], ["show"]):
        r = subprocess.run([sys.executable, "-I", tool, q.d] + a, capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        sys.exit(r.returncode)
    background([sys.executable, "-I", tool, q.d] + (a[:1] or ["all"]))
    print("lineage: the documents are being written again (plan/lineage)")
    sys.exit(0)


def crucible(q, argv):
    # `crucible elect`: the forest home elects the window's best at the planner's next pass (the planner's
    # gpu_force reads plan/crucible-elect and removes it): the best candidate since the last GPU generation
    # that held every floor and the yardstick and stepped forward on the weighed gauntlet.
    # `crucible version ...`: the version change (the planner's version_change): begin, status, cancel, go.
    if argv[2:3] == ["version"]:
        version(q, argv[3:])
    if argv[2:3] != ["elect"]:
        print("crucible elect | crucible version [begin NAME [KEY=VALUE ...] [pull] [need=COMMIT] | cancel | go]")
        sys.exit(2)
    open(os.path.join(q.d, "plan", "crucible-elect"), "w").close()
    print("crucible elect: asked; the next planner pass elects the window's best, if one held every floor")
    sys.exit(0)


def version(q, a):
    """THE VERSION CHANGE (Paul, 3 December: "stopping all training ... to create milestone generations where we stop
    compute and move to major version type recompile of the fleet task ... allow orrery to communicate availability
    and arrange this"). `begin NAME [KEY=VALUE ...] [pull] [need=COMMIT]` (need: it waits, the islands training on,
    until COMMIT is on origin/main): the GPU islands drain, the window's best is elected as
    the old version's last generation, plan.json's crucible keys are set (near=1: the NEAR home) and treadcore's
    checkout brought to origin/main (pull), each island compiles and plays the new crucible, and they train again.
    The planner moves it a stage a pass. With no word: where it stands, and who is available to it."""
    import json
    pd = os.path.join(q.d, "plan")
    if a[:1] == ["begin"]:
        if len(a) < 2 or not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,40}$", a[1]):
            print("crucible version begin NAME [KEY=VALUE ...] [pull]: NAME letters, digits, . _ -")
            sys.exit(2)
        spec = {"name": a[1], "set": {}, "pull": False}
        for w in a[2:]:
            if w == "pull":
                spec["pull"] = True
            elif w.startswith("need=") and re.match(r"^need=[0-9a-f]{7,40}$", w):
                # The version waits, the islands training on, until this commit is on origin/main.
                spec["need"] = w[5:]
            elif re.match(r"^[a-z_]+=[A-Za-z0-9._-]+$", w):
                k, x = w.split("=", 1)
                spec["set"][k] = True if x in ("1", "true", "on") else False if x in ("0", "false", "off") else (float(x) if re.match(r"^-?[0-9.]+$", x) else x)
            else:
                print("not a KEY=VALUE or pull: %s" % w)
                sys.exit(2)
        tmp = os.path.join(pd, ".version-begin.json.tmp")
        with open(tmp, "w") as f:
            json.dump(spec, f, indent=1)
        os.replace(tmp, os.path.join(pd, "version-begin.json"))
        print("version %s: asked; the next planner pass begins it (%s)" % (a[1], "it waits for %s on origin/main, the islands training on" % spec["need"] if spec.get("need") else "the islands' queued segments leave the queue"))
        sys.exit(0)
    if a[:1] in (["cancel"], ["go"]):
        open(os.path.join(pd, "version-" + a[0]), "w").close()
        print("version %s: asked; the next planner pass reads it" % a[0])
        sys.exit(0)
    if a:
        print("crucible version [begin NAME [KEY=VALUE ...] [pull] | cancel | go]")
        sys.exit(2)
    print(availability(q, pd))
    sys.exit(0)


def availability(q, pd):
    """Where the version change stands, and the fleet as it is to it: each GPU island (its segment in hand, how long
    it has run, about when it ends, from the island's own last segments), each other machine (busy, idle, paused), the
    bench (answers or not), and what a person could turn on."""
    import json
    import time
    out = []
    v = None
    try:
        v = json.load(open(os.path.join(pd, "version-change.json")))
    except (OSError, ValueError):
        pass
    if v:
        out.append("version %s: %s (begun %s)" % (v["name"], v["stage"], v.get("begun", "?")))
        out.append("  now: %s" % v.get("now", ""))
        if v.get("waiting_on"):
            out.append("  waiting on: %s" % ", ".join(v["waiting_on"]))
        for t, text in (v.get("log") or [])[-8:]:
            out.append("  %s  %s" % (t[11:16], text))
    else:
        out.append("no version change has been begun")
    cfg = json.load(open(os.path.join(q.d, "config.json")))
    now = time.time()
    # Each island's last segments' lengths, from the tail of events.jsonl (its "done" events carry their seconds).
    took = {}
    try:
        with open(os.path.join(q.d, "events.jsonl"), "rb") as f:
            f.seek(max(0, os.path.getsize(f.name) - 4000000))
            for line in f.read().decode("utf-8", "replace").splitlines()[1:]:
                if '"event": "done"' in line and '"kind": "crucible"' in line:
                    try:
                        e = json.loads(line)
                        took.setdefault(e["host"], []).append(float(e["seconds"]))
                    except (ValueError, KeyError):
                        pass
    except OSError:
        pass
    out.append("")
    out.append("the GPU islands:")
    for h in cfg["hosts"]:
        if "cuda" not in h.get("caps", []):
            continue
        try:
            lane = json.load(open(os.path.join(q.d, "lanes", h["name"] + ".json")))
        except (OSError, ValueError):
            lane = {}
        seg = sorted(took.get(h["name"], [])[-6:])
        typ = seg[len(seg) // 2] if seg else None
        if lane.get("state") == "running" and lane.get("job"):
            ran = now - float(lane.get("since") or now)
            out.append("  %-15s %s, %d min in%s" % (h["name"], lane["job"], ran / 60,
                       ", about %d min left (its segments take %d)" % (max(0, typ - ran) / 60, typ / 60) if typ else ""))
        else:
            out.append("  %-15s %s" % (h["name"], "paused" if h.get("paused") else lane.get("state") or "idle"))
    out.append("")
    out.append("every other machine:")
    for h in cfg["hosts"]:
        if "cuda" in h.get("caps", []) or h.get("lane_of"):
            continue
        lanes = [x for x in cfg["hosts"] if x["name"] == h["name"] or x.get("lane_of") == h["name"]]
        busy = sum(1 for x in lanes if os.path.isdir(os.path.join(q.d, "running", x["name"])) and os.listdir(os.path.join(q.d, "running", x["name"])))
        out.append("  %-15s %s, %d of %d lanes busy" % (h["name"], "paused" if h.get("paused") else "in the queue", busy, len(lanes)))
    off = []
    for h in cfg.get("bench", []):
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=3", h.get("target", h["name"]), "true"], capture_output=True)
        out.append("  %-15s on the bench, %s" % (h["name"], "answers: `machine %s add` brings it in" % h["name"] if r.returncode == 0 else "does not answer"))
        if r.returncode:
            off.append(h["name"])
    out.append("")
    out.append("to a person: %s; a new machine (a Raspberry Pi with copal) joins from Machines, Join, then `machine NAME add`" % (
        "turn on %s" % ", ".join(off) if off else "every known machine is on"))
    return "\n".join(out)


def forget(q, argv):
    # `forget NAME`: a machine on the bench leaves every record the console reads -- the bench in config.json,
    # machines.json, storage.json and the Fleet chapter's orchestrate.json -- so its row is gone, not "Removed".
    # ONLY FROM THE BENCH: a machine still in the queue is removed first, so that its job in hand finishes and
    # nothing pinned to it is stranded (Paul, 6 November, of nasser and xinanjiang: "Forget them"). A return is
    # a fresh Join on the Machines screen.
    # ITS QUEUED JOBS GO WITH IT (14 December). A job that only this machine may take -- its own build,
    # needs "host:NAME" -- stayed in the queue for a machine that no longer existed, and stood on the
    # Flags page as stranded: prep-pukuki-3055f51, for a misspelling of pukaki forgotten by nobody
    # because full tilt kept putting it back. Such jobs go to stopped/, and the answer says how many.
    import json
    name = argv[2] if len(argv) > 2 else ""
    if not name:
        print("forget NAME: a removed machine leaves the fleet's records")
        sys.exit(2)
    path = os.path.join(q.d, "config.json")
    cfg = json.load(open(path))
    if any(name in (h["name"], h.get("lane_of")) for h in cfg["hosts"]):
        print("%s is in the queue: remove it first, then forget it" % name)
        sys.exit(1)
    gone = []
    lanes = {name} | {h["name"] for h in cfg.get("bench", []) if h.get("lane_of") == name}

    def rewrite(file, change):
        f = os.path.join(q.d, file)
        try:
            d = json.load(open(f))
        except (OSError, ValueError):
            return
        if change(d):
            tmp = os.path.join(q.d, "." + file + ".tmp")
            with open(tmp, "w") as out:
                json.dump(d, out, indent=1)
            os.replace(tmp, f)
            gone.append(file)

    def bench(d):
        keep = [h for h in d.get("bench", []) if name not in (h["name"], h.get("lane_of"))]
        hit = len(keep) != len(d.get("bench", []))
        d["bench"] = keep
        return hit

    def by_key(d):
        return d.pop(name, None) is not None

    def fleet(d):
        keep = [m for m in d.get("machines", []) if m.get("name") != name]
        hit = len(keep) != len(d.get("machines", []))
        d["machines"] = keep
        return hit

    rewrite("config.json", bench)
    rewrite("machines.json", by_key)
    rewrite("storage.json", by_key)
    rewrite("orchestrate.json", fleet)
    stopped = []
    qd = os.path.join(q.d, "queue")
    for fn in sorted(os.listdir(qd)) if os.path.isdir(qd) else []:
        if not fn.endswith(".json"):
            continue
        try:
            j = json.load(open(os.path.join(qd, fn)))
        except (OSError, ValueError):
            continue
        if j.get("needs") in {"host:" + n for n in lanes} or j.get("host") in lanes:
            os.makedirs(os.path.join(q.d, "stopped"), exist_ok=True)
            try:
                os.rename(os.path.join(qd, fn), os.path.join(q.d, "stopped", fn))
            except OSError:
                continue
            stopped.append(j.get("id") or fn)
    if not gone and not stopped:
        print("%s is in none of the fleet's records" % name)
        sys.exit(1)
    q.event("machine forgotten", host=name, stopped=stopped)
    print("%s forgotten: %s%s; a return is a fresh Join" % (name, ", ".join(gone) or "no record held it",
          "; %d queued job(s) only it could take are stopped (%s)" % (len(stopped), ", ".join(stopped)) if stopped else ""))
    sys.exit(0)


def setup(q, argv):
    # Settings, Setup (src/setup.rs): the getting-started list (check), and a queue made from
    # examples/queue/ (init). tools/queue-setup.py holds both.
    delegate(q, "queue-setup.py", argv[2:] or ["check"])


def chess(q, argv):
    # Parliament Chess's generation limit: `chess` says where it stands, `chess max N|+N` sets it
    # (Paul, 26 December: "Parliament Chess should continue, perhaps 1000 generations").
    delegate(q, "queue-setup.py", ["chess"] + argv[2:])


def boots(q, argv):
    # After a power cut (tools/boots.py): check [--force] [--host NAME], accept NAME, show. The keeper
    # asks for a check by itself; Check now and Accept on Settings, After a cut, are these.
    delegate(q, "boots.py", argv[2:])


def hearth(q, argv):
    # Regulate temperature (tools/hearth.py; Paul, 16 November: "the auto method on the fleet screen with a
    # regulate temperature, configurable on the heat screen, for target temp"). The Heat page's Hearth panel and
    # the Fleet page's switch run these and no other: target C, mode off|advise|act|full, step, status. Full is
    # full tilt (18 November: "code a button for the heat that goes full tilt"): every machine computes.
    # NOT `set`: the switch that lets act power a machine off and wake it is hearth.py's own, from the command
    # line, and so are the gains, the probes and the machines' addresses. A target or a mode that was taken is
    # an event of the queue's, so that who set act, and when, is in the record the keeper's own doings are in.
    a = argv[2:]
    # power-on NAME and power-off NAME (17 November: "Add the buttons to turn on and off") are a person's order
    # for one machine, as the queue's own Pause is: wake it and put it in the queue; or let it finish, leave
    # the queue and power off. hearth.py refuses the machine that carries the room's probes, and this Mac.
    ok = a in (["step"], ["status"]) or (len(a) == 2 and (a[0] == "target" or (a[0] == "mode" and a[1] in ("off", "advise", "act", "full"))
                                                         or (a[0] in ("power-on", "power-off") and a[1].replace("-", "").isalnum())))
    if not ok:
        print("hearth target C | mode off|advise|act|full | power-on NAME | power-off NAME | step | status: the Heat page's buttons, and no other")
        sys.exit(2)
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "hearth.py"), q.d] + a, capture_output=True, text=True)
    if r.returncode == 0 and a[0] in ("target", "mode", "power-on", "power-off"):
        q.event("hearth " + a[0], value=a[1], said=r.stdout.strip().splitlines()[-1:])
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    sys.exit(r.returncode)


VERBS = {"setup": setup, "chess": chess, "hearth": hearth, "boots": boots, "nets": nets, "growth": growth, "recordings": recordings, "bridge": bridge, "montage": montage, "videos": videos, "crucible": crucible, "forget": forget, "lineage": lineage}
