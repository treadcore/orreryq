#!/usr/bin/env python3
"""Replay a recorded trial through a net with a group of its senses K steps late, and count the steps where the
tank's command changes: python3 tools/report/late_senses.py QUEUE TRIAL FILE [NET] [GROUP] [K,K,...]

Written 4 December 2026 for E2's arcs (Where the Tank Looks, fourth edition, Section XIII). The census's `stale` switch
made the arcs 1, 3 and 10 steps late, and the anchor played every gauntlet file exactly as itself: the same passes and
the same median reactions. A switch that never reached its inputs would read the same, so this asks the question
from the other end. It takes the inputs a trial recorded, delays the group the census delayed, and runs both through
the net. It counts the steps where the command that reaches the tank differs, not only the net's outputs. The command
is what `decide()` makes of the net (`crucible.cu`): with the gate open, the rules' answer plus the net's, clamped to
±1; with it shut, the rules' answer alone; the two memory cells written either way. A net output that changes behind
a shut gate, or past the clamp, changes nothing the world sees.

What it found: on B1 (trial 0001) and T3 (trial 0019), M0083's arcs read 1.0 at every step, so a late value is the same
value; on M3, the @ maze, late arcs change the command on 3 to 27 of 900 steps; on the siege (trial 0028, P4, not a
gauntlet file), 73 to 401 of 2,069. The switch is sound; the gauntlet hardly exercises the arcs.

Read only: the trial's trace (`t-FILE.bin`) and the nets named in its `trial.json`, through montage's Trace and Net.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GROUPS = {"rays": range(0, 24), "body": range(24, 32), "24-26": range(24, 27), "compass": range(27, 30), "rules": range(32, 35),
          "prays": range(35, 47), "slot": range(47, 55), "route": range(55, 59), "arcs": range(59, 62), "memory": range(62, 64)}


def montage():
    spec = importlib.util.spec_from_file_location("montage", os.path.join(HERE, "..", "montage.py"))
    mt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mt)
    return mt


def command(x, y):
    """What reaches the tank from inputs X (the rules' turn, speed and fire are inputs 32-34) and the net's outputs Y."""
    if y[3] > 0.0:
        c = tuple(max(-1.0, min(1.0, x[32 + i] + y[i])) for i in range(3))
    else:
        c = tuple(x[32 + i] for i in range(3))
    return c + (y[4], y[5])


def replay(q, trial, name, net_id="M0083", group="arcs", lags=(1, 3, 10), duels=3):
    mt = montage()
    w = os.path.join(q, "archive", "trials", trial)
    info = json.load(open(os.path.join(w, "trial.json")))
    tr = mt.Trace(os.path.join(w, "t-%s.bin" % name))
    out = []
    for c, g in enumerate(info["gens"]):
        if not g["id"].startswith(net_id):
            continue
        net = mt.Net(g["bin"], 64, 48, 6)
        idx = list(GROUPS[group])
        xs_all = [[list(tr.mind(c, d, t)[0]) for t in range(tr.champs[c]["lasted"][d])] for d in range(min(tr.nd, duels))]
        steps = sum(len(xs) for xs in xs_all)
        varies = sum(1 for xs in xs_all for t in range(1, len(xs)) if any(xs[t][i] != xs[t - 1][i] for i in idx))
        for k in lags:
            diff = 0
            for xs in xs_all:
                for t in range(len(xs)):
                    x = list(xs[t])
                    for i in idx:
                        x[i] = xs[max(t - k, 0)][i]
                    diff += command(x, net.think(x)[2]) != command(xs[t], net.think(xs[t])[2])
            out.append({"trial": trial, "file": name, "net": g["id"][:5], "group": group, "late": k, "steps": steps,
                        "group_changes": varies, "command_differs": diff})
    return out


def main(a):
    if len(a) < 3:
        raise SystemExit(__doc__.split("\n\n")[0])
    q, trial, name = os.path.expanduser(a[0]), a[1], a[2]
    net = a[3] if len(a) > 3 else "M0083"
    group = a[4] if len(a) > 4 else "arcs"
    lags = tuple(int(k) for k in a[5].split(",")) if len(a) > 5 else (1, 3, 10)
    for r in replay(q, trial, name, net, group, lags):
        print("%s %-28s %s %s %2d steps late: the group changes on %d of %d steps; the command differs on %d" % (
            r["trial"], r["file"], r["net"], r["group"], r["late"], r["group_changes"], r["steps"], r["command_differs"]))


if __name__ == "__main__":
    main(sys.argv[1:])
