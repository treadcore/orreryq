#!/usr/bin/env python3
"""queue-setup.py -- a new queue made from the examples, the list of what a working queue needs, and the
settings a person changes by hand.

    tools/queue-setup.py QUEUE check [--json]     the getting-started list: each step done or not, and what
                                                  to do next (reads files only; no machine is asked)
    tools/queue-setup.py QUEUE init [--projects treadcore,parliament-chess] [--force]
                                                  make the queue from examples/queue/, filled in for this
                                                  computer; refuses to write over a file unless --force
                                                  (then the old one is kept beside it)
    tools/queue-setup.py QUEUE chess              Parliament Chess: generations listed, the limit, the champion
    tools/queue-setup.py QUEUE chess max N|+N     set the limit (or raise it by N)

The console runs the same through `fleet-queue.py QUEUE setup ...` and `fleet-queue.py QUEUE chess ...`
(tools/fleet-verbs.py), and Settings, Setup draws `check --json` (src/setup.rs). docs/getting-started.md
walks through it in order.

WHY (Paul, 26 December 2026: "in the repo, is there something like a config .example file to give a good
starting point or a way to configure this? ... we need a getting started, or maybe even a GUI now that we
have the initialization conditions thought about."). The queue's two files were written by hand on 26
October and grown since; the only description was docs/fleet-train.md's, two months behind them; and
Parliament Chess's generation limit lived inside a 10,000-line plan.json, stopping the chain quietly four
times before someone asked why.
"""
import glob
import json
import os
import shutil
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ORRERY = os.path.dirname(HERE)
EXAMPLES = os.path.join(ORRERY, "examples", "queue")
HOME = os.path.expanduser("~")
PROJECTS = ("treadcore", "parliament-chess")


def load(p):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def write_json(p, doc):
    """Whole, by rename: the keeper and the planners read these files while they run."""
    tmp = p + ".tmp-setup"
    with open(tmp, "w") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, p)


def keeper_pid(qd):
    """The keeper's pid when keeper.pid names a live fleet-queue.py, else None (as keeper_alive)."""
    try:
        pid = int(open(os.path.join(qd, "keeper.pid")).read())
        os.kill(pid, 0)
    except (OSError, ValueError):
        return None
    try:
        cmd = subprocess.run(["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return pid
    return pid if "fleet-queue.py" in cmd else None


def scripts_of(cmd):
    """The files a planner command runs: its words that end .py or .php, and its program if a path."""
    words = cmd.split()
    out = [w for w in words if w.endswith((".py", ".php"))]
    if words and words[0].startswith("/"):
        out.insert(0, words[0])
    return out


# ---- chess ---------------------------------------------------------------------------------------------

def chess_state(qd):
    """Parliament Chess's plan as the page shows it, or None when the queue has no chess."""
    sd = os.path.join(qd, "parliament")
    plan = load(os.path.join(sd, "plan.json"))
    if plan is None:
        return None
    gens = plan.get("generations") or []
    rows = load(os.path.join(sd, "generations.json")) or []
    decided = [r for r in rows if isinstance(r, dict) and r.get("name")]
    elected = [r["name"] for r in decided if r.get("elected")]
    return {"max": int((plan.get("continue") or {}).get("max") or 0), "listed": len(gens),
            "last": gens[-1]["name"] if gens else "", "decided": decided[-1]["name"] if decided else "",
            "champion": elected[-1] if elected else "", "elected": len(elected),
            "stopped": bool(gens) and len(gens) >= int((plan.get("continue") or {}).get("max") or 0)
            and bool(decided) and decided[-1]["name"] == gens[-1]["name"]}


def chess(qd, args):
    sd = os.path.join(qd, "parliament")
    p = os.path.join(sd, "plan.json")
    st = chess_state(qd)
    if st is None:
        sys.exit("no Parliament Chess in %s (no parliament/plan.json): `queue-setup.py QUEUE init` makes one" % qd)
    if not args:
        print(chess_words(st))
        return
    if args[0] != "max" or len(args) < 2:
        sys.exit("chess [max N|+N]")
    try:
        n = st["max"] + int(args[1][1:]) if args[1].startswith("+") else int(args[1])
    except ValueError:
        sys.exit("chess max takes a number, or +N to raise it by N")
    if n < st["listed"]:
        sys.exit("refused: %d generations are already listed (to %s); the limit can be no lower" % (st["listed"], st["last"]))
    plan = load(p)
    old = int((plan.get("continue") or {}).get("max") or 0)
    if n == old:
        print("the limit is already %d\n%s" % (n, chess_words(st)))
        return
    bak = os.path.join(sd, "plan.json.bak-before-max%d-%s" % (n, time.strftime("%Y%m%d-%H%M%S")))
    shutil.copy2(p, bak)
    # The chess planner rewrites plan.json itself when it lists a generation (extendPlan, read then
    # rename). Read, change and rename at once, then read it back: a pass that crossed this write would
    # show as a limit that is not ours, and is said, not hidden.
    plan.setdefault("continue", {})["max"] = n
    write_json(p, plan)
    back = load(p) or {}
    got = int((back.get("continue") or {}).get("max") or 0)
    if got != n:
        sys.exit("the chess planner wrote plan.json at the same moment: the limit reads %d; run this again" % got)
    try:
        with open(os.path.join(qd, "events.jsonl"), "a") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": "chess limit", "from": old, "to": n,
                                "by": os.environ.get("USER", "someone")}) + "\n")
    except OSError:
        pass
    print("Parliament Chess limit %d -> %d (the old plan kept as %s)" % (old, n, os.path.basename(bak)))
    print(chess_words(chess_state(qd)))
    if st["stopped"]:
        print("it had stopped at its limit: the next planner pass (within about five minutes) lists %s" % next_name(st["last"]))


def next_name(name):
    try:
        return "g%03d" % (int(name[1:]) + 1)
    except ValueError:
        return "the next generation"


def chess_words(st):
    s = "Parliament Chess: %d of %d generations listed (to %s)" % (st["listed"], st["max"], st["last"] or "none")
    if st["decided"]:
        s += "; last decided %s" % st["decided"]
    s += "; champion %s (%d elected)" % (st["champion"], st["elected"]) if st["champion"] else "; no champion yet (Medium stands in)"
    if st["stopped"]:
        s += ". STOPPED at its limit: raise it to go on"
    return s


# ---- check ---------------------------------------------------------------------------------------------

def check(qd):
    """The getting-started list, in order. Each step: id, title, state (ok, todo, warn, bad), what was found,
    and what to do (with the console verb that does it, when there is one)."""
    steps = []

    def step(sid, title, state, found, todo="", verb=""):
        steps.append({"id": sid, "title": title, "state": state, "found": found, "todo": todo, "verb": verb})

    cfg = load(os.path.join(qd, "config.json"))
    plan = load(os.path.join(qd, "plan.json"))
    made = os.path.isdir(os.path.join(qd, "queue"))
    step("folder", "The queue's folder", "ok" if made else "todo", qd if made else "%s is not made yet" % qd,
         "" if made else "Make the queue: the button beside, or tools/queue-setup.py QUEUE init", "" if made else "setup init")

    if os.path.exists(os.path.join(qd, "config.json")) and cfg is None:
        step("config", "config.json: who works", "bad", "config.json does not read as JSON", "Fix it by hand, or init --force to start again from the example")
    elif cfg is None:
        step("config", "config.json: who works", "todo", "no config.json", "Made with the queue, from examples/queue/config.json", "setup init")
    else:
        hosts = cfg.get("hosts") or []
        bench = cfg.get("bench") or []
        step("config", "config.json: who works", "ok" if hosts else "todo",
             "%d machine(s) working (%s); %d on the bench" % (len(hosts), ", ".join(h.get("name", "?") for h in hosts[:8]) + (" ..." if len(hosts) > 8 else ""), len(bench)),
             "" if hosts else "Add a machine: Machines, or fleet-queue.py QUEUE machine NAME add")

    if cfg:
        cmds = [("planner", cfg.get("planner", ""))] + [(p.get("name", "?"), p.get("cmd", "")) for p in cfg.get("planners") or []]
        missing = [(n, f) for n, c in cmds for f in scripts_of(c) if not os.path.exists(f)]
        if not cfg.get("planner"):
            step("planners", "The planners: who decides the work", "bad", "config.json names no planner", "Copy \"planner\" from examples/queue/config.json")
        elif missing:
            step("planners", "The planners: who decides the work", "bad", "; ".join("%s: %s is missing" % m for m in missing),
                 "Clone the project, or take its planner out of config.json \"planners\"")
        else:
            step("planners", "The planners: who decides the work", "ok", ", ".join(n for n, _ in cmds[1:]) or cmds[0][1])

    if os.path.exists(os.path.join(qd, "plan.json")) and plan is None:
        step("plan", "plan.json: what treadcore trains", "bad", "plan.json does not read as JSON", "Fix it by hand, or init --force")
    elif plan is None:
        step("plan", "plan.json: what treadcore trains", "todo", "no plan.json", "Made with the queue, from examples/queue/plan.json", "setup init")
    else:
        proj = os.path.expanduser(plan.get("project", ""))
        if not os.path.isdir(os.path.join(proj, ".git")):
            step("plan", "plan.json: what treadcore trains", "bad", "the project %s is not a git checkout" % (proj or "(none)"), "Clone treadcore there, or set \"project\"")
        else:
            w = plan.get("weights") or {}
            step("plan", "plan.json: what treadcore trains", "ok", "%s at %s; censuses of %s seeds x %s s; census host %s" % (
                proj.replace(HOME, "~"), plan.get("commit", "?"), w.get("seeds", "?"), w.get("secs", "?"), plan.get("census_host", "?")))

    if cfg:
        lanes = {}
        for f in glob.glob(os.path.join(qd, "lanes", "*.json")):
            d = load(f) or {}
            lanes[d.get("host") or os.path.basename(f)[:-5]] = d.get("state", "")
        names = [h.get("name") for h in cfg.get("hosts") or []]
        heard = [n for n in names if lanes.get(n) and lanes[n] not in ("unreachable", "down")]
        deaf = [n for n in names if lanes.get(n) in ("unreachable", "down")]
        if not lanes:
            step("lanes", "Every machine answers", "todo", "no lane has run yet", "Start the keeper (next step); each machine's lane reports here")
        else:
            step("lanes", "Every machine answers", "warn" if deaf else "ok",
                 "%d of %d answer%s" % (len(heard), len(names), ("; not answering: " + ", ".join(deaf)) if deaf else ""),
                 "Check the machine is on and `ssh TARGET true` works without a password" if deaf else "")

    if made:
        pid = keeper_pid(qd)
        step("keeper", "The keeper runs", "ok" if pid else "todo", "pid %d" % pid if pid else "not running",
             "" if pid else "Start it: the keeper switch in the header, or fleet-queue.py QUEUE ensure", "" if pid else "ensure")

    st = chess_state(qd)
    if cfg and any(p.get("name") == "parliament-chess" for p in cfg.get("planners") or []):
        caps = [set(h.get("caps") or []) for h in cfg.get("hosts") or []]
        php, gpu = any("php" in c for c in caps), any(c & {"gpu", "cuda"} for c in caps)
        if st is None:
            step("chess", "Parliament Chess", "bad", "listed as a planner, but parliament/plan.json is missing", "init writes it (it never writes over one)", "setup init")
        else:
            lack = [w for w, ok in (("a PHP lane (caps \"php\")", php), ("a GPU lane (caps \"gpu\")", gpu)) if not ok]
            state = "warn" if st["stopped"] or lack else "ok"
            todo = "Raise the limit to go on" if st["stopped"] else ("It needs %s to run" % " and ".join(lack) if lack else "")
            step("chess", "Parliament Chess", state, chess_words(st).split(": ", 1)[1], todo, "chess max +100" if st["stopped"] else "")

    settings = {}
    if cfg:
        settings = {"auto": cfg.get("auto", True) is not False, "rotation": cfg.get("rotation", True) is not False,
                    "auto_restart": bool(cfg.get("auto_restart")), "low_water": cfg.get("low_water")}
    if st:
        settings["chess"] = st
    left = [s for s in steps if s["state"] != "ok"]
    return {"queue": qd, "examples": EXAMPLES, "guide": os.path.join(ORRERY, "docs", "getting-started.md"),
            "steps": steps, "settings": settings, "ready": not left,
            "next": left[0]["title"] if left else ""}


def print_check(doc):
    mark = {"ok": "done", "todo": "TO DO", "warn": "LOOK", "bad": "FIX"}
    print("Queue %s: %s" % (doc["queue"], "ready" if doc["ready"] else "next, %s" % doc["next"]))
    for i, s in enumerate(doc["steps"], 1):
        print("%2d. %-5s %s: %s" % (i, mark.get(s["state"], s["state"]), s["title"], s["found"]))
        if s["todo"]:
            print("           -> %s" % s["todo"])
    st = doc["settings"]
    if st:
        print("Settings: auto %s, rotation %s, auto-restart %s%s" % (
            "on" if st.get("auto") else "off", "on" if st.get("rotation") else "off", "on" if st.get("auto_restart") else "off",
            "; chess limit %d" % st["chess"]["max"] if st.get("chess") else ""))
    print("The guide: %s" % doc["guide"])


# ---- init ----------------------------------------------------------------------------------------------

def fill(text, words):
    for k, v in words.items():
        text = text.replace("{{%s}}" % k, v)
    return text


def init(qd, args):
    force = "--force" in args
    found = [p for p in PROJECTS if os.path.isdir(os.path.join(HOME, "code", "treadcore" if p == "treadcore" else "chess"))]
    projects = args[args.index("--projects") + 1].split(",") if "--projects" in args else found or ["treadcore"]
    unknown = [p for p in projects if p not in PROJECTS]
    if unknown:
        sys.exit("unknown project(s) %s: the examples hold %s" % (", ".join(unknown), ", ".join(PROJECTS)))
    php = shutil.which("php") or "/opt/homebrew/bin/php"
    words = {"ORRERY": ORRERY, "QUEUE": qd, "HOME": HOME, "NAME": os.path.basename(qd.rstrip("/")),
             "HOSTNAME": socket.gethostname().split(".")[0], "PHP": php,
             "TREADCORE": os.path.join(HOME, "code", "treadcore"), "CHESS": os.path.join(HOME, "code", "chess")}
    for sub in ("queue", "running", "done", "failed", "stopped", "logs", "results", "lanes", "stop-job", "send-back"):
        os.makedirs(os.path.join(qd, sub), exist_ok=True)
    wrote, kept = [], []
    for rel in ("config.json", "plan.json") + (("parliament/plan.json",) if "parliament-chess" in projects else ()):
        doc = json.loads(fill(open(os.path.join(EXAMPLES, rel)).read(), words))
        if rel == "config.json":
            doc["planners"] = [p for p in doc["planners"] if p["name"] in projects]
            if len(doc["planners"]) == 1:
                doc["planner"] = doc["planners"][0]["cmd"]
                del doc["planners"]
            doc["projects"] = {k: v for k, v in doc["projects"].items() if k != "parliament-chess" or "parliament-chess" in projects}
        dst = os.path.join(qd, rel)
        if os.path.exists(dst):
            if not force:
                kept.append(rel)
                continue
            shutil.copy2(dst, dst + ".bak-before-init-" + time.strftime("%Y%m%d-%H%M%S"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        write_json(dst, doc)
        wrote.append(rel)
    print_check(check(qd))
    print()
    if kept:
        print("kept as they were (already there; --force to replace, the old kept beside): %s" % ", ".join(kept))
    # Last, as the console shows a control's last line.
    print("made %s for %s" % (", ".join(wrote) or "nothing new", ", ".join(projects)))


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    qd, cmd, args = os.path.abspath(os.path.expanduser(argv[0])), argv[1], argv[2:]
    if cmd == "check":
        doc = check(qd)
        if "--json" in args:
            print(json.dumps(doc, indent=1))
        else:
            print_check(doc)
    elif cmd == "init":
        init(qd, args)
    elif cmd == "chess":
        chess(qd, args)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
