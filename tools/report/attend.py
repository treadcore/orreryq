#!/usr/bin/env python3
"""attend.py -- ATTEND, a tank's attention, as a reference implementation: the answer key that crucible's CUDA, the
game's Rust and the films must agree with (*Where the Tank Looks*, Sections IX, XII and XV; the plan's A1).

Paul, 4 December 2026: "describe the whole process of how we are adding more inputs and weights, and using the
patterns of matrix math additions, we can asssume the past design by expanding the matrix ... and now the attention.
The idea, is if a tank wants vision. it should request or know to send up vision bots. and previous context of
recent inputs or output decision are correlated to current action, that would be the attention ... please write a
implimentation according to the transcript offered earlier" (Welch Labs, *How DeepSeek Rewrote the Transformer*).

What the transcript's multi-head latent attention becomes for a tank, and what this file builds:

    tokens      every thing sensed now is a token with a bearing: 12 rays, 5 whiskers, 3 arcs, the enemy, the
                nearest pillbox, the waypoint (gathered from the 71 inputs crucible already computes; no sense
                changes); and, when a recon drone is up, what it sees (the "vision bots": `recon` tokens)
    the latent  each token is projected, by one matrix a kind, to a latent of 8 numbers (DeepSeek's c_KV): every
                head reads the same latent, so the up-projections are absorbed and never multiplied at run time
    position    RoPE, but by bearing: each pair of the latent turned by theta, 2 theta, 3 theta, 4 theta. Because a
                tank's query always sits at bearing 0 and age 0 (the tank, now), the turn can act on the cached
                latent and absorption stays exact. DeepSeek needed decoupled RoPE because a word's query moves
                along the sequence; a tank's does not
    the cache   the KV cache is the tank's recent past: every 5 steps the moment is compressed into one latent of
                8 -- what the heads read and what the tank decided (its 6 outputs) -- and kept in a ring of 8: 4 s.
                Remembered moments are tokens too, turned by their age, so the current action attends to recent
                inputs and decisions. A latent of 8 a moment against 64 for multi-head keys and values: the
                transcript's 57x, here 8x
    queries     one a head from the tank's own 11 values (armour, shells, the rules' three, its memories ...),
                made unit length, as is every key (QK-norm); a temperature gene a head sets how sharply it looks
    reads       the online softmax (Milakov and Gimelshein): each token made, scored and folded in, none stored
    the tail    today's net: 48, 48, the 6 outputs (and a 7th, "send eyes up", when recon is on)

THE PAST DESIGN, BY EXPANDING THE MATRIX. Every widening since 28 October kept the old net's answers exactly: new
input columns at zero (32 -> 35 -> 55 -> 64 -> 71), new hidden units with zero weights (32 -> 48). ATTEND-plus does
the same once more: today's first layer W1 (48 x 71) kept whole, the heads' 32 columns appended at zero, the
attention genes beside it. Generation 0 is M0083, bit for bit (`test_expansion` proves it on trial 0028's recorded
inputs); evolution then grows the heads' columns, and a census on ATTEND-plus says which slot columns attention has
made redundant, to be pruned to lean ATTEND later.

    python3 tools/report/attend.py costs                   genes and multiply-adds of every form
    python3 tools/report/attend.py test [QUEUE]            the tests (QUEUE: the expansion test on trial 0028 too)
    python3 tools/report/attend.py report QUEUE OUT.json   the tests' results, for the report's figures
    python3 tools/report/attend.py fixture OUT.bin [QUEUE] random genes and inputs (or, with QUEUE, M0083 expanded on
                                                           trial 0028), for crucible's port to be held to

Pure Python, no dependencies, as the house asks of its tools.
"""
import json
import math
import os
import random
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
NIN, NH, NOUT = 71, 48, 6
DC, HEADS, MEM, EVERY = 8, 4, 8, 5        # the latent; heads; remembered moments; a moment every 5 steps (0.5 s)
SELF = (24, 25, 26, 31, 32, 33, 34, 53, 54, 62, 63)

# The kinds of token: (name, features, count). Features are read from the 71 inputs by `tokens`.
SENSED = [("ray", 3, 12), ("whisker", 1, 5), ("arc", 1, 3), ("enemy", 4, 1), ("pillbox", 6, 1), ("waypoint", 6, 1)]
RECON_F = 5            # a recon sighting: enemy or pillbox, nearness, its health, how old the sighting is, 1
WHISKER_DEG = (-90.0, -45.0, 0.0, 45.0, 90.0)   # in[64+k] is at the heading + (k - 2) x 45 deg (crucible.cu 1250)
ARC_DEG = (-45.0, 0.0, 45.0)                     # in[59..61]: arc_free(k = -1, 0, +1), turning at half rate


class Form:
    """Which ATTEND. `plus`: today's whole first layer kept (the expansion; generation 0 is the MLP exactly);
    `decisions`: a remembered moment holds what the tank did as well as what it read; `recon`: a 7th output asks for
    a recon drone, and what the drone sees comes in as tokens."""

    def __init__(self, plus=False, decisions=True, recon=False, compass=True):
        self.plus, self.decisions, self.recon, self.compass = plus, decisions, recon, compass
        self.nout = NOUT + (1 if recon else 0)
        self.kinds = [(n, f) for n, f, _ in SENSED] + ([("recon", RECON_F)] if recon else [])
        self.tail_in = (NIN if plus else len(SELF)) + HEADS * DC
        # The layout, in order: a name and a length for each block. Flat, so breed() needs nothing new.
        L = []
        for n, f in self.kinds:
            L.append(("P_" + n, DC * f))
        for n, _ in self.kinds:
            L.append(("e_" + n, DC))
        L.append(("e_memory", DC))
        if decisions:
            L.append(("P_act", DC * self.nout))
        L += [("A", HEADS * DC * len(SELF)), ("a", HEADS * DC), ("t", HEADS),
              ("W1", NH * self.tail_in), ("b1", NH), ("W2", NH * NH), ("b2", NH), ("W3", self.nout * NH), ("b3", self.nout)]
        self.layout, at = {}, 0
        for n, k in L:
            self.layout[n] = (at, k)
            at += k
        self.n = at

    def name(self):
        return "ATTEND%s%s%s" % ("-plus" if self.plus else "", "" if self.decisions else " (reads only)", " + recon" if self.recon else "")

    def block(self, g, n):
        a, k = self.layout[n]
        return g[a:a + k]


def tokens(x, form, recon=()):
    """The things sensed now, from crucible's 71 inputs: (kind, features, cos, sin, sensed). Nothing here is a new
    sense; a token is a regrouping of inputs the MLP already reads, with the bearing each one already has."""
    out = []
    for r in range(12):
        t = r * math.pi / 6
        out.append(("ray", (x[2 * r], x[2 * r + 1], x[35 + r]), math.cos(t), math.sin(t), True))
    for k in range(5):
        t = math.radians(WHISKER_DEG[k])
        out.append(("whisker", (x[64 + k],), math.cos(t), math.sin(t), True))
    for k in range(3):
        t = math.radians(ARC_DEG[k])
        out.append(("arc", (x[59 + k],), math.cos(t), math.sin(t), True))
    seen = any(x[2 * r + 1] > 0 for r in range(12))
    out.append(("enemy", (x[27], x[28], x[29], x[30]), x[29], x[28], x[27] > 0 and (form.compass or seen)))
    out.append(("pillbox", tuple(x[47:53]), x[48], x[47], abs(x[47]) + abs(x[48]) > 1e-6))
    out.append(("waypoint", (x[55], x[56], x[57], x[58], x[69], x[70]), x[56], x[55], abs(x[55]) + abs(x[56]) > 1e-6))
    if form.recon:
        for f, c, s in recon:                  # (features, cos, sin) of each thing a recon drone sees
            out.append(("recon", tuple(f), c, s, True))
    return out


def turn(c, co, si):
    """Pair k of the latent turned by k+1 times the bearing; each multiple's cosine and sine from the last by the
    angle-sum rule, so no trigonometry is computed at run time (`turn` in crucible would be the same)."""
    cn, sn = co, si
    out = list(c)
    for p in range(DC // 2):
        a, b = c[2 * p], c[2 * p + 1]
        out[2 * p], out[2 * p + 1] = a * cn - b * sn, a * sn + b * cn
        cn, sn = cn * co - sn * si, sn * co + cn * si
    return out


def unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return [a / n for a in v] if n > 1e-12 else [0.0] * len(v)


class Mind:
    """A run's own memory: the ring of remembered latents (the KV cache), newest first, and the step count."""

    def __init__(self):
        self.ring, self.step = [], 0


def latent(form, g, kind, f):
    """P_kind f + e_kind: one matrix a kind, shared by every token of that kind (DeepSeek's down-projection)."""
    P, e = form.block(g, "P_" + kind), form.block(g, "e_" + kind)
    n = len(f)
    return [e[d] + sum(P[d * n + i] * f[i] for i in range(n)) for d in range(DC)]


def think(form, g, x, mind, recon=(), trace=None):
    """One step: the tank's outputs from its 71 inputs, its memory, and what a recon drone sees. `trace`, a dict,
    gets each head's weights over the tokens (for the films' head maps and the tests)."""
    s = [x[i] for i in SELF]
    A, a0, T = form.block(g, "A"), form.block(g, "a"), form.block(g, "t")
    q = [unit([a0[h * DC + d] + sum(A[(h * DC + d) * len(SELF) + i] * s[i] for i in range(len(SELF))) for d in range(DC)]) for h in range(HEADS)]
    mx, den, z = [-math.inf] * HEADS, [0.0] * HEADS, [[0.0] * DC for _ in range(HEADS)]
    seen = []
    toks = [(k, f, c, sn) for k, f, c, sn, ok in tokens(x, form, recon) if ok]
    e_mem = form.block(g, "e_memory")
    for age, m in enumerate(mind.ring):                              # remembered moments: tokens turned by their age
        t = age * math.pi / 4
        toks.append(("memory", m, math.cos(t), math.sin(t)))
    for kind, f, co, si in toks:
        c = [m + e for m, e in zip(f, e_mem)] if kind == "memory" else latent(form, g, kind, f)
        c = turn(c, co, si)
        k = unit(c)
        for h in range(HEADS):
            sc = T[h] * sum(qq * kk for qq, kk in zip(q[h], k))        # t_h times the cosine: in [-t_h, t_h]
            nm = max(mx[h], sc)
            ra, rb = math.exp(mx[h] - nm) if mx[h] > -math.inf else 0.0, math.exp(sc - nm)
            den[h] = den[h] * ra + rb                                    # the online softmax: rescale, then add
            z[h] = [zz * ra + rb * cc for zz, cc in zip(z[h], c)]
            mx[h] = nm
        if trace is not None:
            seen.append((kind, [T[h] * sum(qq * kk for qq, kk in zip(q[h], k)) for h in range(HEADS)]))
    z = [[v / den[h] for v in z[h]] if den[h] > 0 else [0.0] * DC for h in range(HEADS)]
    if trace is not None:
        trace["tokens"] = [k for k, _ in seen]
        trace["weights"] = [[math.exp(sc[h] - mx[h]) / den[h] for _, sc in seen] for h in range(HEADS)]
    inp = (list(x) if form.plus else s) + [v for h in range(HEADS) for v in z[h]]
    W1, b1, W2, b2, W3, b3 = (form.block(g, n) for n in ("W1", "b1", "W2", "b2", "W3", "b3"))
    n1 = form.tail_in
    # The same expression as crucible's think() and montage.Net: b + the sum in input order, so a column of zeros
    # adds exact zeros and the expansion changes no bit.
    h1 = [math.tanh(b1[j] + sum(a * v for a, v in zip(W1[j * n1:(j + 1) * n1], inp))) for j in range(NH)]
    h2 = [math.tanh(b2[j] + sum(a * v for a, v in zip(W2[j * NH:(j + 1) * NH], h1))) for j in range(NH)]
    out = [math.tanh(b3[k] + sum(a * v for a, v in zip(W3[k * NH:(k + 1) * NH], h2))) for k in range(form.nout)]
    # The moment, compressed into one latent for the cache: what the heads read, and what the tank decided.
    if mind.step % EVERY == 0:
        m = [sum(z[h][d] for h in range(HEADS)) / HEADS for d in range(DC)]
        if form.decisions:
            P = form.block(g, "P_act")
            m = [m[d] + sum(P[d * form.nout + i] * out[i] for i in range(form.nout)) for d in range(DC)]
        mind.ring = [m] + mind.ring[:MEM - 1]
    mind.step += 1
    return out


# ---- the past design, by expanding the matrix ------------------------------------------------------------------

def expand(mlp, form, rnd=None, sigma=0.03):
    """ATTEND-plus from an MLP of 71 inputs (6,102 floats in crucible's order): W1 kept whole with the heads' 32
    columns appended at zero, every other tail block copied, the attention genes small noise (as seed_pop starts a
    hybrid's). With the heads' columns at zero the tail never reads the heads, so the net is the MLP exactly."""
    assert form.plus and len(mlp) == NIN * NH + NH + NH * NH + NH + NH * NOUT + NOUT
    rnd = rnd or random.Random(7)
    g = [0.0] * form.n
    for n, (a, k) in form.layout.items():
        if n.startswith(("P_", "e_", "A", "a")) and n not in ("b1",):
            for i in range(k):
                g[a + i] = sigma * rnd.gauss(0.0, 1.0)
    a, _ = form.layout["t"]
    for h in range(HEADS):
        g[a + h] = 4.0                                    # mid-range until Paul sets the range (D4)
    W1 = mlp[:NIN * NH]
    rest = mlp[NIN * NH:]
    a, _ = form.layout["W1"]
    for j in range(NH):
        for i in range(NIN):
            g[a + j * form.tail_in + i] = W1[j * NIN + i]
        # columns NIN .. NIN + 32: the heads, at zero
    k = 0
    for n, ln in (("b1", NH), ("W2", NH * NH), ("b2", NH), ("W3", NOUT * NH), ("b3", NOUT)):
        a, _ = form.layout[n]
        g[a:a + ln] = rest[k:k + ln]
        k += ln
    return g


def widen_history():
    """Every shape crucible's line has had, oldest first: (home, inputs, hidden, outputs, weights). Each step kept
    the last net's answers: new columns and units at zero (crucible's `widen`)."""
    nw = lambda i, h, o: i * h + h + h * h + h + h * o + o
    rows = [("duel", 32, 32, 3), ("hybrid", 35, 32, 4), ("world", 55, 48, 4), ("maze", 64, 48, 6), ("NEAR", 71, 48, 6)]
    out = [{"home": n, "inputs": i, "hidden": h, "outputs": o, "weights": nw(i, h, o)} for n, i, h, o in rows]
    for f in (Form(plus=True), Form(plus=False), Form(plus=False, recon=True)):
        out.append({"home": f.name(), "inputs": NIN, "hidden": NH, "outputs": f.nout, "weights": f.n})
    return out


# ---- costs, and the cache the transcript is about --------------------------------------------------------------

def costs(form):
    """Genes and multiply-adds a step, counted from the shapes (as attention.py's costs; a turn of a pair is four,
    an exponential one)."""
    toks = sum(c for _, _, c in SENSED) + MEM
    feats = sum(f * c for _, f, c in SENSED)
    m = feats * DC + (toks - MEM) * DC * 2 + HEADS * len(SELF) * DC + HEADS * toks * (DC * 2 + 1) + (toks + HEADS) * DC
    m += form.tail_in * NH + NH * NH + NH * form.nout + (DC * form.nout if form.decisions else 0) // EVERY
    return {"form": form.name(), "genes": form.n, "madds": m}


def cache():
    """Floats a tank keeps for each remembered moment, and for a block of 256 runs holding 8 moments, by design:
    the transcript's comparison, for the tank's past. Multi-head keeps a key and a value a head; grouped-query two
    groups; multi-query one key and value; latent one latent of 8 (keys and values are up-projections of it)."""
    rows = [("multi-head", 2 * HEADS * DC), ("grouped-query, 2 groups", 2 * 2 * DC), ("multi-query", 2 * DC), ("latent (MLA)", DC)]
    return [{"design": n, "per_moment": f, "per_tank": f * MEM, "per_block_kb": round(f * MEM * 256 * 4 / 1024, 1)} for n, f in rows]


def shared_memory():
    """Bytes of shared memory a block needs for each pairing of learner and opponent; a Pascal card gives 49,152.
    `global` reads the opponent through the read-only cache (__ldg) and keeps only the learner in shared memory."""
    mlp = NIN * NH + NH + NH * NH + NH + NH * NOUT + NOUT
    lean, plus = Form(plus=False).n, Form(plus=True).n
    rows = [("today: MLP and MLP", mlp, mlp, True), ("ATTEND and an MLP milestone", lean, mlp, True),
            ("ATTEND-plus and an MLP milestone", plus, mlp, True), ("ATTEND-plus, opponent read from global", plus, 0, True)]
    return [{"pairing": n, "learner": 4 * a, "opponent": 4 * b, "bytes": 4 * (a + b), "fits": 4 * (a + b) <= 49152} for n, a, b, _ in rows]


# ---- the tests -------------------------------------------------------------------------------------------------

def rand_inputs(rnd):
    x = [rnd.uniform(-1, 1) for _ in range(NIN)]
    for r in range(12):
        x[2 * r] = rnd.random()
        x[2 * r + 1] = rnd.random() if rnd.random() < 0.3 else 0.0
        x[35 + r] = rnd.random() if rnd.random() < 0.2 else 0.0
    b = rnd.uniform(-math.pi, math.pi)
    x[28], x[29] = math.sin(b), math.cos(b)
    b = rnd.uniform(-math.pi, math.pi)
    x[47], x[48] = math.sin(b), math.cos(b)
    b = rnd.uniform(-math.pi, math.pi)
    x[55], x[56] = math.sin(b), math.cos(b)
    x[27] = rnd.random()
    return x


def rand_genes(form, rnd, sigma=0.5):
    g = [sigma * rnd.gauss(0, 1) for _ in range(form.n)]
    a, _ = form.layout["t"]
    for h in range(HEADS):
        g[a + h] = 3.0
    return g


def test_order(rnd):
    """Tokens of a kind shuffled, each with its own bearing: the same outputs (the softmax sums over them)."""
    f = Form()
    g = rand_genes(f, rnd)
    worst = 0.0
    for _ in range(50):
        x = rand_inputs(rnd)
        y0 = think(f, g, x, Mind())
        # Shuffle the 12 rays among the slots, carrying each ray's bearing with it: the scene is the same scene.
        perm = list(range(12))
        rnd.shuffle(perm)
        xs = list(x)
        orig = tokens
        def shuffled(xx, form, recon=()):
            t = orig(xx, form, recon)
            rays = [t[p] for p in perm]
            return rays + t[12:]
        globals()["tokens"] = shuffled
        try:
            y1 = think(f, g, xs, Mind())
        finally:
            globals()["tokens"] = orig
        worst = max(worst, max(abs(a - b) for a, b in zip(y0, y1)))
    return {"test": "order: rays shuffled with their bearings", "cases": 50, "worst": worst, "pass": worst < 1e-9}


def test_absorption(rnd):
    """Scores by the factors (a query Q_h s in a head's space, a key U_h c) against the absorbed A_h = U_h^T Q_h
    acting in the latent: equal, so the factors never need to exist (DeepSeek's absorption)."""
    worst, dh = 0.0, 16
    for _ in range(200):
        Q = [[rnd.gauss(0, 1) for _ in range(len(SELF))] for _ in range(dh)]
        U = [[rnd.gauss(0, 1) for _ in range(DC)] for _ in range(dh)]
        s = [rnd.gauss(0, 1) for _ in range(len(SELF))]
        c = [rnd.gauss(0, 1) for _ in range(DC)]
        q = [sum(Q[r][i] * s[i] for i in range(len(SELF))) for r in range(dh)]
        k = [sum(U[r][d] * c[d] for d in range(DC)) for r in range(dh)]
        factored = sum(a * b for a, b in zip(q, k))
        A = [[sum(U[r][d] * Q[r][i] for r in range(dh)) for i in range(len(SELF))] for d in range(DC)]
        qa = [sum(A[d][i] * s[i] for i in range(len(SELF))) for d in range(DC)]
        absorbed = sum(a * b for a, b in zip(qa, c))
        worst = max(worst, abs(factored - absorbed) / max(1.0, abs(factored)))
    return {"test": "absorption: (Q s).(U c) = (U^T Q s).c", "cases": 200, "worst": worst, "pass": worst < 1e-9}


def test_rotation(rnd):
    """The turn by bearing on the cached latent: a token's score with the tank's query depends on its bearing,
    and turning by theta then by phi is turning by theta + phi (what lets a cached moment be turned by its age)."""
    worst = 0.0
    for _ in range(200):
        c = [rnd.gauss(0, 1) for _ in range(DC)]
        t1, t2 = rnd.uniform(-3, 3), rnd.uniform(-3, 3)
        a = turn(turn(c, math.cos(t1), math.sin(t1)), math.cos(t2), math.sin(t2))
        b = turn(c, math.cos(t1 + t2), math.sin(t1 + t2))
        worst = max(worst, max(abs(u - v) for u, v in zip(a, b)))
    return {"test": "rotation: turn(theta) then turn(phi) = turn(theta + phi)", "cases": 200, "worst": worst, "pass": worst < 1e-9}


def test_masks(rnd):
    """A token not sensed (no pillbox, no route) changes nothing, whatever its features hold."""
    f = Form()
    g = rand_genes(f, rnd)
    worst = 0.0
    for _ in range(50):
        x = rand_inputs(rnd)
        x[47:53] = [0.0] * 6
        y0 = think(f, g, x, Mind())
        x2 = list(x)
        x2[49:53] = [rnd.random() for _ in range(4)]     # nearness, reload, health, "it has you": no bearing, masked
        y1 = think(f, g, x2, Mind())
        worst = max(worst, max(abs(a - b) for a, b in zip(y0, y1)))
    return {"test": "masks: an unsensed pillbox's features ignored", "cases": 50, "worst": worst, "pass": worst == 0.0}


def test_online(rnd):
    """The online softmax equals the two-pass one: max, then sum, then the weighted read."""
    worst = 0.0
    for _ in range(200):
        n = rnd.randint(3, 31)
        sc = [rnd.uniform(-8, 8) for _ in range(n)]
        v = [rnd.gauss(0, 1) for _ in range(n)]
        m = max(sc)
        w = [math.exp(a - m) for a in sc]
        two = sum(a * b for a, b in zip(w, v)) / sum(w)
        mx, den, z = -math.inf, 0.0, 0.0
        for a, b in zip(sc, v):
            nm = max(mx, a)
            ra = math.exp(mx - nm) if mx > -math.inf else 0.0
            rb = math.exp(a - nm)
            den, z, mx = den * ra + rb, z * ra + rb * b, nm
        worst = max(worst, abs(two - z / den))
    return {"test": "online softmax = two-pass softmax", "cases": 200, "worst": worst, "pass": worst < 1e-12}


def test_memory(rnd):
    """The cache: a moment every 5 steps, at most 8 kept, newest first; and the past changes the present -- the
    same inputs after a different history give a different answer (what attention over the past is for)."""
    f = Form()
    g = rand_genes(f, rnd)
    m1, m2 = Mind(), Mind()
    for _ in range(60):
        think(f, g, rand_inputs(rnd), m1)
    for _ in range(60):
        think(f, g, rand_inputs(rnd), m2)
    x = rand_inputs(rnd)
    y1, y2 = think(f, g, x, m1), think(f, g, x, m2)
    diff = max(abs(a - b) for a, b in zip(y1, y2))
    ok = len(m1.ring) == MEM and m1.step == 61 and diff > 1e-6
    return {"test": "memory: 8 moments kept; a different past, a different answer", "cases": 1, "worst": diff, "pass": ok}


def test_expansion(q, steps_every=1, limit=None):
    """ATTEND-plus made from M0083 by expanding its matrix, run on trial 0028's recorded inputs beside the MLP:
    every output equal, bit for bit, at every step read. The trace's 64 inputs are widened to 71 with the NEAR
    senses at 0.37 (any value: M0083's widened columns for them are zero)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("montage", os.path.join(HERE, "..", "montage.py"))
    mt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mt)
    w = os.path.join(q, "archive", "trials", "0028")
    info = json.load(open(os.path.join(w, "trial.json")))
    tr = mt.Trace(os.path.join(w, "t-p4-the-siege.bin"))
    res = []
    for c, gen in enumerate(info["gens"]):
        if limit and gen["id"][:5] not in limit:
            continue
        raw = open(gen["bin"], "rb").read()
        src = struct.unpack("<%df" % (len(raw) // 4), raw)
        mlp = mt.widen(src, NIN, NH, NOUT, gen["bin"]) if len(src) != NIN * NH + NH + NH * NH + NH + NH * NOUT + NOUT else list(src)
        net = mt.Net(gen["bin"], NIN, NH, NOUT)
        f = Form(plus=True)
        g = expand(mlp, f)
        mind = Mind()
        n = bad = 0
        worst = 0.0
        t0 = time.time()
        for d in range(tr.nd):
            for t in range(0, tr.champs[c]["lasted"][d], steps_every):
                x64, _ = tr.mind(c, d, t)
                x = list(x64) + [0.37] * (NIN - len(x64))
                y_mlp = net.think(x)[2]
                y_att = think(f, g, x, mind)
                n += 1
                dif = max(abs(a - b) for a, b in zip(y_mlp, y_att))
                worst = max(worst, dif)
                bad += any(a != b for a, b in zip(y_mlp, y_att))
        res.append({"net": gen["id"][:5], "steps": n, "unequal_bits": bad, "worst": worst, "seconds": round(time.time() - t0, 1)})
    return res


# ---- the fixture: the CUDA port held to this file ---------------------------------------------------------------

def f32(v):
    return struct.unpack("<f", struct.pack("<f", v))[0]


def varied_inputs(rnd):
    """Random inputs with the masks exercised: a pillbox, a route or an enemy now and then absent."""
    x = rand_inputs(rnd)
    if rnd.random() < 0.3:
        x[47:53] = [0.0] * 6
    if rnd.random() < 0.3:
        x[55], x[56] = 0.0, 0.0
    if rnd.random() < 0.2:
        x[27] = 0.0
    return x


def fixture(path, steps=60, seed=11, mlp=None, xs=None):
    """ATPAR1: magic, u32 version 1, NIN, NOUT, genes, steps, (MLP genes or 0); the genes, the inputs and attend.py's
    outputs as f32, then the MLP's genes when given. Genes and inputs are rounded to f32 first, so both sides read the
    same numbers; the memory runs on across the steps."""
    f = Form(plus=True)
    rnd = random.Random(seed)
    g = [f32(v) for v in (expand(mlp, f) if mlp else rand_genes(f, rnd))]
    xs = [[f32(v) for v in x] for x in (xs or [varied_inputs(rnd) for _ in range(steps)])]
    mind = Mind()
    ys = [think(f, g, x, mind) for x in xs]
    with open(path, "wb") as fh:
        fh.write(b"ATPAR1\0\0" + struct.pack("<6I", 1, NIN, NOUT, len(g), len(xs), len(mlp) if mlp else 0))
        fh.write(struct.pack("<%df" % len(g), *g))
        for x in xs:
            fh.write(struct.pack("<%df" % NIN, *x))
        for y in ys:
            fh.write(struct.pack("<%df" % NOUT, *y))
        if mlp:
            fh.write(struct.pack("<%df" % len(mlp), *mlp))
    return len(xs)


def trace_fixture(q, path, net="M0083", limit=300):
    """The expansion's fixture: M0083 expanded, on the first LIMIT steps of trial 0028's run 0, NEAR's 7 at 0.37."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("montage", os.path.join(HERE, "..", "montage.py"))
    mt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mt)
    w = os.path.join(q, "archive", "trials", "0028")
    info = json.load(open(os.path.join(w, "trial.json")))
    tr = mt.Trace(os.path.join(w, "t-p4-the-siege.bin"))
    c = next(i for i, g in enumerate(info["gens"]) if g["id"].startswith(net))
    raw = open(info["gens"][c]["bin"], "rb").read()
    mlp = [f32(v) for v in mt.widen(struct.unpack("<%df" % (len(raw) // 4), raw), NIN, NH, NOUT, info["gens"][c]["bin"])]
    xs = [list(tr.mind(c, 0, t)[0]) + [0.37] * 7 for t in range(min(limit, tr.champs[c]["lasted"][0]))]
    return fixture(path, mlp=mlp, xs=xs)


def run_tests(q=None):
    rnd = random.Random(20261204)
    out = {"unit": [test_order(rnd), test_absorption(rnd), test_rotation(rnd), test_masks(rnd), test_online(rnd), test_memory(rnd)]}
    if q:
        out["expansion"] = test_expansion(q, steps_every=5)
    out["costs"] = [costs(f) for f in (Form(plus=False, decisions=False), Form(plus=False), Form(plus=True), Form(plus=False, recon=True))]
    out["layout"] = {Form(plus=True).name(): Form(plus=True).layout, Form().name(): Form().layout}
    out["cache"] = cache()
    out["shared"] = shared_memory()
    out["widen"] = widen_history()
    return out


def main(a):
    if a[:1] == ["costs"]:
        for f in (Form(plus=False, decisions=False), Form(plus=False), Form(plus=True), Form(plus=False, recon=True)):
            print("%-34s %6d genes %7d multiply-adds" % (f.name(), f.n, costs(f)["madds"]))
        for r in cache():
            print("%-26s %3d floats a moment, %4d a tank, %7.1f KB a block" % (r["design"], r["per_moment"], r["per_tank"], r["per_block_kb"]))
        for r in shared_memory():
            print("%-40s %6d bytes %s" % (r["pairing"], r["bytes"], "fits" if r["fits"] else "does not fit"))
        return
    if a[:1] in (["test"], ["report"]):
        q = os.path.expanduser(a[1]) if len(a) > 1 else None
        R = run_tests(q)
        for t in R["unit"]:
            print("%-4s %-58s %4d cases, worst %.2e" % ("ok" if t["pass"] else "FAIL", t["test"], t["cases"], t["worst"]))
        for e in R.get("expansion", []):
            print("%-4s expansion %s: %d steps, %d unequal, worst %.1e (%.1f s)" % ("ok" if not e["unequal_bits"] else "FAIL", e["net"], e["steps"], e["unequal_bits"], e["worst"], e["seconds"]))
        if a[0] == "report" and len(a) > 2:
            json.dump(R, open(a[2], "w"), indent=1)
        if not all(t["pass"] for t in R["unit"]) or any(e["unequal_bits"] for e in R.get("expansion", [])):
            raise SystemExit(1)
        return
    if a[:1] == ["fixture"] and len(a) >= 2:
        n = trace_fixture(os.path.expanduser(a[2]), a[1]) if len(a) > 2 else fixture(a[1])
        print("%s: %d steps" % (a[1], n))
        return
    raise SystemExit(__doc__.split("\n\n")[0])


if __name__ == "__main__":
    main(sys.argv[1:])
