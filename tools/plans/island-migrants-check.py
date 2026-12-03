#!/usr/bin/env python3
"""island-migrants-check: a champion that misses a floor the receiving island holds is sent as an opponent only, and one
that holds a floor the island lost is sent as a migrant several times over (the planner's migrants_for, crucible_jobs).

    python3 -I tools/plans/island-migrants-check.py [PLANNER]      ends PASSED, or says which claim failed

On a scratch queue, a maze home with three CUDA islands, four gauntlet files and the floors of 19 November (C7 0.2148,
C8 0.8281, T2 0.9375, T3 0.7227), the morning of 16 November replayed: boburner's newest champion meets C7's floor
(0.25), calber's and whitewolf's score C7 0.000. A planner pass (crucible_jobs, as the keeper's pass calls it) must
send boburner calber's and whitewolf's champions as opponents and not as migrants, flag that once, and send
boburner's champion to calber and to whitewolf MIGRANT_COPIES times as a migrant, since it brings back the C7 they
lost; calber and whitewolf, both without C7, are each other's migrants once. The segment's own commands are then run
in bash on a made-up island: --import and --migrate take the lists apart, and the standing top and the shipped net
are in both. Given an older planner (PLANNER), the first claim shows its fault: every island's champion was a
migrant, and at 04:02 on 16 November calber's took boburner's population and its C7 with it.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "treadcore.py")
spec = importlib.util.spec_from_file_location("planner_under_check", SRC)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)

FAILED = []
HOME = "crucible-world-hybrid-forest-nav"
TOP = "M0001-calber-cuda-g100"
SHIPPED = "M0000-calber-cuda-g50"
ISLANDS = ("boburner-cuda", "calber-cuda", "whitewolf-cuda")
FILES = {"c7-pillbox-outside-its-ring.toml": "C7 a pillbox from outside its ring", "c8-out-of-a-pillboxs-ring.toml": "C8 out of a pillbox's ring",
         "t2-take-the-base.toml": "T2 take the base", "t3-build-a-base.toml": "T3 build a base: take the ground and hold it"}
FLOORS = {"C7 a pillbox from outside its ring": 0.2148, "C8 out of a pillbox's ring": 0.8281, "T2 take the base": 0.9375,
          "T3 build a base: take the ground and hold it": 0.7227}


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


def gauntlet(path, c7):
    """A CUDA gauntlet's tsv, the champion and the standing top on the same runs; only C7 differs between islands."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("item\tbrain\tpassed\truns\tshare\tse\treaction_median\treaction_n\tfloor\tholds\n")
        for brain, mine in (("champion", c7), (TOP, 0.277)):
            for name in FILES.values():
                v = mine if name.startswith("C7") else 0.9 if name.startswith("C8") else 1.0 if name.startswith("T2") else 0.79
                f.write("%s\t%s\t%d\t256\t%.4f\t0.02\t0\t0\t-\t-\n" % (name, brain, round(v * 256), v))


def scratch(c7):
    """A scratch queue whose islands' newest champions score C7 as given ({island: share})."""
    q = tempfile.mkdtemp(prefix="island-migrants-")
    src = os.path.join(q, "src-crucible")
    os.makedirs(os.path.join(src, "src"))
    os.makedirs(os.path.join(src, "gauntlet"))
    open(os.path.join(src, "src", "crucible.cu"), "w").close()
    open(os.path.join(src, "Makefile"), "w").close()
    for f, name in FILES.items():
        open(os.path.join(src, "gauntlet", f), "w").write('# a file\nname = "%s"\nseconds = 12\n' % name)
    json.dump({"crucible": {"world": True, "hybrid": True, "forest": True, "nav": True, "task_p": 0.5, "source": src}}, open(os.path.join(q, "plan.json"), "w"))
    json.dump({"hosts": [{"name": i, "caps": ["cuda"], "target": "-"} for i in ISLANDS]}, open(os.path.join(q, "config.json"), "w"))
    P = tc.Plan(q)
    P.flags = []
    P.flag = lambda kind, text, key=None, progress=False: (P.flags.append(text) if key not in P.__dict__.setdefault("_keys", set()) else None,
                                                         P._keys.add(key))
    P.world_flags = lambda: ""
    os.makedirs(P.crucible_dir("milestones", home=HOME))
    for m in (SHIPPED, TOP):
        open(P.crucible_dir("milestones", m + ".bin", home=HOME), "wb").close()
    os.makedirs(P.crucible_dir("latest", home=HOME), exist_ok=True)
    for i in ISLANDS:
        open(P.crucible_dir("latest", i + ".bin"), "wb").close()
    lad = P.ladder_state(HOME)
    lad["milestones"] = [{"id": SHIPPED, "job": "x-calber-cuda-1", "island": "calber-cuda", "gen": 50, "made": "2026-11-09T07:40:00"},
                         {"id": TOP, "job": "x-calber-cuda-2", "island": "calber-cuda", "gen": 100, "made": "2026-11-10T07:40:00", "game": {"refused": False}}]
    lad["floor_rule"], lad["floors"], lad["floors_from"] = 2, dict(FLOORS), TOP
    P.state["bridge"] = {"shipped": SHIPPED}
    rows = ["time\tjob\tisland\tgen\tyard_win\tagainst\twin\tdraw\tloss\tmargin_se\tladder_mean\tresult"]
    for n, (isl, share) in enumerate(sorted(c7.items())):
        j = "x-%s-%d" % (isl, 10 + n)
        gauntlet(os.path.join(q, "results", j, P.home, "out", j, "gauntlet.tsv"), share)
        rows.append("2026-11-16T0%d:00:00\t%s\t%s\t%d\t0.65\t%s\t0.1\t0.8\t0.1\t0.5\t0.1\tkept" % (n + 1, j, isl, 200 + n, TOP))
    open(P.crucible_dir("lineage.tsv", home=HOME), "w").write("\n".join(rows) + "\n")
    return q, P


def lists(job, q, P):
    """The segment's lines from its imports to the crucible call, run in bash on a made-up island: (opponents, migrants)."""
    lines = job["cmd"].split("\n")
    a = next(i for i, l in enumerate(lines) if l.startswith("I="))
    b = next(i for i, l in enumerate(lines) if l.startswith("./crucible"))
    H = tempfile.mkdtemp(prefix="island-", dir=q)
    for d in ("ladder", "in"):
        os.makedirs(os.path.join(H, d))
    shutil.copytree(os.path.join(P.crucible_src(), "gauntlet"), os.path.join(H, "gauntlet"))
    for k in (0, 1):
        open(os.path.join(H, "ladder", "slot-%d.bin" % k), "wb").close()
    open(os.path.join(H, "ladder", "ladder.txt"), "w").write("slot-0.bin\t%s\nslot-1.bin\t%s\n" % (SHIPPED, TOP))
    migrate = "$M" if "--migrate $M" in lines[b] else "$I" if "--migrate $I" in lines[b] else ""
    script = "set -e; H=%s\n%s\necho \"$I\"\necho \"%s\"\n" % (H, "\n".join(lines[a:b]), migrate)
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True).stdout.splitlines()
    names = lambda s: [os.path.basename(x)[:-4] for x in s.split(",") if x]
    return (names(out[-2]), names(out[-1])) if len(out) >= 2 else ([], [])


# ---- 16 November replayed: boburner holds C7, calber and whitewolf do not
q, P = scratch({"boburner-cuda": 0.25, "calber-cuda": 0.0, "whitewolf-cuda": 0.0})
jobs = P.crucible_jobs()
seg = {i: next(j for j in jobs if j["id"].startswith("x-%s-" % i)) for i in ISLANDS}
imp, mig = lists(seg["boburner-cuda"], q, P)
claim("calber-cuda" in imp and "calber-cuda" not in mig and "whitewolf-cuda" in imp and "whitewolf-cuda" not in mig,
      "boburner meets C7's floor and calber's and whitewolf's champions do not: they are its opponents, not its migrants", (imp, mig))
claim(TOP in mig and "game" in mig and TOP in imp and "game" in imp, "the standing top and the shipped net are boburner's opponents and its migrants", (imp, mig))
k = getattr(P, "MIGRANT_COPIES", 0)
imp, mig = lists(seg["calber-cuda"], q, P)
claim(k > 1 and mig.count("boburner-cuda") == k and imp.count("boburner-cuda") == 1,
      "calber lost C7 and boburner's champion holds it: a migrant %d times over, an opponent once" % k, (imp, mig))
claim(mig.count("whitewolf-cuda") == 1, "whitewolf's champion, without C7 as calber is, brings nothing and takes nothing: a migrant once", mig)
imp, mig = lists(seg["whitewolf-cuda"], q, P)
claim(mig.count("boburner-cuda") == k and mig.count("calber-cuda") == 1, "the same for whitewolf: boburner's %d times, calber's once" % k, mig)
held = [x for x in P.flags if "boburner-cuda is sent calber-cuda's champion as an opponent only" in x and "C7" in x]
claim(len(held) == 1 and any("calber-cuda is sent boburner-cuda's champion %d times" % k in x for x in P.flags),
      "a flag says boburner meets calber's champion as an opponent only, and why; another that calber is sent boburner's %d times" % k, P.flags)
n = len(P.flags)
P.crucible_jobs()
claim(len(P.flags) == n, "the next pass raises nothing more", P.flags[n:])
m = (P.ladder_state(HOME).get("migrants") or {}).get("boburner-cuda") or {}
claim(sorted(m.get("held", {})) == ["calber-cuda", "whitewolf-cuda"] and m["held"]["calber-cuda"] == ["C7 a pillbox from outside its ring"],
      "the ladder's state records whom boburner holds as opponents only, and on which file", m)
shutil.rmtree(q)

# ---- every island under C7: everyone a migrant once, as before
q, P = scratch({"boburner-cuda": 0.0, "calber-cuda": 0.0, "whitewolf-cuda": 0.0})
jobs = P.crucible_jobs()
imp, mig = lists(next(j for j in jobs if j["id"].startswith("x-boburner-cuda-")), q, P)
claim(sorted(x for x in mig if x.endswith("-cuda")) == ["calber-cuda", "whitewolf-cuda"] and sorted(x for x in imp if x.endswith("-cuda")) == ["calber-cuda", "whitewolf-cuda"],
      "when no island holds what another lacks, every champion is an opponent and a migrant once, as before", (imp, mig))
shutil.rmtree(q)

print("\nFAILED: %d claim(s)" % len(FAILED) if FAILED else "\nPASSED")
sys.exit(1 if FAILED else 0)
