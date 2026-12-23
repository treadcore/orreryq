#!/usr/bin/env python3
"""stack-check: the small finds past their sequential read and their drills are put together, strongest first and
moving nothing twice, and the whole is adopted as one trial, once.

    python3 -I tools/plans/stack-check.py [PLANNER]      ends PASSED, or says which claim failed
"""
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "treadcore.py")
spec = importlib.util.spec_from_file_location("planner_under_check", SRC)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)
Planner = next(c for c in vars(tc).values() if isinstance(c, type) and hasattr(c, "es_run"))
FAILED = []


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


def read(q, name, d, se=0.5, below=False):
    path = os.path.join(q, name, "")
    os.makedirs(path, exist_ok=True)
    with open(os.path.join(path, "pooled.txt"), "w") as f:
        f.write("every map         %+.2f +/- %.2f over 376 seeds (inside the noise)\n" % (d, se))
        f.write("naval             %+.2f +/- 0.30 over  32 seeds (inside the noise)\n" % (-1.5 if below else 0.1))
    return path


TRIALS = {   # jid: (weights, held-out mean, families, guard, below)
    "w1": ("a = 1\nb = 2\n", 0.93, "holds", "holds", False),
    "w2": ("c = 1  # a comment\n", 0.46, "holds", "holds", False),
    "w3": ("b = 3\nd = 1\n", 0.40, "holds", "holds", False),        # moves b, which w1 moves: left out
    "w4": ("e = 1\n", 0.30, "UNDER", "holds", False),               # a family refuses it
    "w5": ("f = 1\n", 0.30, "holds", "under", False),               # the guard refuses it
    "w6": ("g = 1\n", 0.05, "holds", "holds", False),               # under STACK_FLOOR
    "w7": ("h = 1\n", 0.50, "holds", "holds", True),                # a map under in its held-out reads
    "w8": ("i = 1\n", 0.20, "holds", "holds", False),
    "w9": ("caps = baseline, -escort\n", 0.6, "holds", "holds", False),
}


def planner(q):
    p = object.__new__(Planner)
    p.q, p.home, p.pd, p.name = q, "home", q, "grove"
    p.state = {"weights_n": 500, "guard": {"reads": {"grove/" + j: {"commit": "abc1234", "verdict": t[3]} for j, t in TRIALS.items()}}}
    p.short = lambda: "abc1234"
    p.auto = lambda: True
    p.defaults = lambda: "defaults"
    p.flagged = []
    p.flag = lambda kind, text, key=None, progress=False: p.flagged.append((kind, text))
    pairs = {j: [read(q, j, t[1], below=t[4])] for j, t in TRIALS.items()}
    p.held_pairs = lambda: pairs
    tc.save(os.path.join(q, "families.json"), {"grove/" + j: {"verdict": t[2]} for j, t in TRIALS.items()})
    return p


SEQ = {j: {"status": "passed", "text": t[0]} for j, t in TRIALS.items()}
SEQ["w10"] = {"status": "dropped", "text": "k = 1\n"}

with tempfile.TemporaryDirectory() as q:
    p = planner(q)
    parts = [x[0] for x in p.stack_parts(SEQ)]
    claim(parts == ["w1", "w2", "w3", "w8"], "the parts: passed, both drills holding, no map under, over the floor, no caps; strongest first", parts)
    jid = p.stack(SEQ)
    a = p.state.get("adopt") or []
    claim(jid and len(a) == 1 and a[0]["what"] == "stack of 3", "a stack of three is adopted as one trial", a)
    text = a[0]["text"] if a else ""
    claim(tc.parse_weights(text) == {"a": 1.0, "b": 2.0, "c": 1.0, "i": 1.0}, "its weights are the parts', and w3, which moves b again, is left out",
          tc.parse_weights(text))
    claim("w1 +0.93, w2 +0.46, w8 +0.20" in text and "a comment" not in text, "its text names each part and its held-out mean", text)
    claim(p.flagged and p.flagged[0][0] == "stack", "one line of news says so", p.flagged)
    claim(p.stack(SEQ) is None, "not again within STACK_EVERY_H")
    p.state["stack"]["last_at"] = 0
    claim(p.stack(SEQ) is None and len(p.state["adopt"]) == 1, "nor the same stack again, ever")
    SEQ[jid] = {"status": "passed", "text": text}
    claim(jid not in [x[0] for x in p.stack_parts(SEQ)], "a stack is never a part of another")
    SEQ["w11"] = {"status": "passed", "text": "m = 1\n"}
    TRIALS["w11"] = ("m = 1\n", 0.25, "holds", "holds", False)
    p2 = planner(q)
    p2.state["stack"] = p.state["stack"]
    p2.state["stack"]["last_at"] = 0
    claim(p2.stack(SEQ) is not None and "w11 +0.25" in p2.state["adopt"][0]["text"], "a new find makes a new stack")

    p3 = planner(q)
    few = {j: SEQ[j] for j in ("w1", "w2")}
    claim(p3.stack(few) is None and not p3.state.get("adopt"), "fewer than STACK_MIN parts: no stack")
    p4 = planner(q)
    p4.STACK_MAX = 0
    claim(p4.stack(SEQ) is None, "STACK_MAX 0 turns it off")
    p5 = planner(q)
    p5.STACK_MAX = 2
    p5.STACK_MIN = 2
    p5.stack(SEQ)
    claim(len(tc.parse_weights(p5.state["adopt"][0]["text"])) == 3, "at most STACK_MAX parts", p5.state.get("adopt"))

print("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED))
sys.exit(1 if FAILED else 0)
