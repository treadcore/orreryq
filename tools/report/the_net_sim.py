#!/usr/bin/env python3
"""the_net_sim.py [--vault DIR] [--json OUT] -- the arithmetic of *The Net, Explained*, worked from its sources.

The report (docs/the-net-lab-report.md) explains the net that plays treadcore. Every number it computes rather than
quotes is computed here, from the formulas its sources state and the files they name. Nothing is fitted, and nothing
is drawn at random. What it works out, in order:

  1. THE SIZE OF EACH NET. A net of n inputs, two hidden layers of H and m outputs has
     W = n*H + H + H*H + H + H*m + m weights (crucible.cu, NW_MLP). Worked for every home's shape (the attention
     report's table of homes), for ATTEND-plus from crucible.cu's own AT_ layout, and as bytes: two nets must fit a
     Pascal block's 48 KB of shared memory, 2 * W * 4 <= 49,152 (crucible.cu's static_assert).
  2. THE MOST INPUTS THAT FIT at H = 48 and m = 6: the largest n with 2 * 4 * W(n) <= 49,152.
  3. A FORWARD PASS BY HAND: treadcore's own test (onenet.rs, the_forward_pass_is_crucibles_think_by_hand), a net of
     one input and one unit a layer, through the same layout code a real net uses (W1, b1, W2, b2, W3, b3, row-major,
     tanh after every layer), and the gate's rule applied to its output.
  4. THE ANCHOR AND THE CHALLENGER, as orrery's vault keeps them (TCNET2, read only): the header, the sha256 of the
     weights against SPEC-BRAIN-2's table, and the RMS of a weight in each block of M0083's first layer against the
     drift mutation alone gives, 0.03 * sqrt(G) after G generations (the Orrery Q report, Section XV).
  5. THE SWITCH POINT: atanh(0.99), where tanh reads 0.99, and M0083's median first-layer sum (66, the attention
     report) as a multiple of it.
  6. THE JUDGES' ARITHMETIC: a floor, 1/sqrt(256); the z of stated reads, mean / se; the se of a difference of two
     independent reads, sqrt(se1^2 + se2^2); and the chance overlap of two random top quarters.

Plain Python, no dependencies. Prints what it found; --json writes the same as data (the report's charts use it).
"""
import hashlib
import json
import math
import os
import struct
import sys

VAULT = os.path.expanduser("~/code/treadcore/build/queue/grove/vault")
SHARED = 49152          # bytes of shared memory a Pascal block may have (crucible.cu)
SIGMA = 0.03            # mutation's sigma (crucible.cu, Opt::sigma; the attention report, Table IV)


def nw(n, h, m):
    """crucible.cu's NW_MLP: NIN*H + H + H*H + H + H*NOUT + NOUT."""
    return n * h + h + h * h + h + h * m + m


def nw_attend(nin=71, h=48, nout=6, dc=8, heads=4, nself=11):
    """crucible.cu's NW_ATT, by its own AT_ macros, in its order."""
    p_ray = 0
    p_whisker = p_ray + dc * 3
    p_arc = p_whisker + dc
    p_enemy = p_arc + dc
    p_pillbox = p_enemy + dc * 4
    p_waypoint = p_pillbox + dc * 6
    e = p_waypoint + dc * 6
    e_mem = e + 6 * dc
    p_act = e_mem + dc
    a = p_act + dc * nout
    a0 = a + heads * dc * nself
    t = a0 + heads * dc
    at_in = nin + heads * dc
    w1 = t + heads
    b1 = w1 + h * at_in
    w2 = b1 + h
    b2 = w2 + h * h
    w3 = b2 + h
    b3 = w3 + h * nout
    return b3 + nout


def think(w, nin, h, nout, x):
    """crucible's think (and onenet.rs's layers): each sum begun at the bias, grown in input order, then tanh."""
    w1, b1 = 0, nin * h
    w2, b2 = b1 + h, b1 + h + h * h
    w3, b3 = b2 + h, b2 + h + h * nout

    def layer(rows, cols, wa, ba, inp):
        out = []
        for j in range(rows):
            s = w[ba + j]
            for i in range(cols):
                s += w[wa + j * cols + i] * inp[i]
            out.append(math.tanh(s))
        return out
    h1 = layer(h, nin, w1, b1, x)
    h2 = layer(h, h, w2, b2, h1)
    return h1, h2, layer(nout, h, w3, b3, h2)


def gate(rules, out):
    """crucible.cu: open when out[3] > 0, then clamp(rules + correction) to +-1; shut, the rules alone."""
    if out[3] > 0.0:
        return [max(-1.0, min(1.0, r + c)) for r, c in zip(rules, out[:3])], True
    return list(rules), False


def read_tcnet2(path):
    b = open(path, "rb").read()
    if b[:8] != b"TCNET2\0\0":
        raise SystemExit("the_net_sim: %s is not a TCNET2 file" % path)
    spec, nin, h, nout = struct.unpack("<4I", b[8:24])
    body = b[24:]
    w = list(struct.unpack("<%df" % (len(body) // 4), body))
    return {"spec": spec, "nin": nin, "h": h, "nout": nout, "w": w, "sha": hashlib.sha256(body).hexdigest()[:12]}


def rms(xs):
    return math.sqrt(sum(v * v for v in xs) / len(xs)) if xs else 0.0


def main(a):
    vault = a[a.index("--vault") + 1] if "--vault" in a else VAULT
    out = {}

    # 1. the size of each net
    homes = [("duel", 32, 32, 3, None), ("hybrid", 35, 32, 4, 2340), ("world", 55, 48, 4, None),
             ("maze", 64, 48, 6, 5766), ("NEAR", 71, 48, 6, 6102)]
    print("1. THE SIZE OF EACH NET: W = n*H + H + H*H + H + H*m + m; two nets in 48 KB need 8*W <= 49,152")
    sizes = []
    for name, n, h, m, stated in homes:
        k = nw(n, h, m)
        two = 2 * 4 * k
        sizes.append({"home": name, "shape": "%d-%d-%d-%d" % (n, h, h, m), "weights": k, "two_nets_bytes": two,
                      "fits": two <= SHARED, "stated": stated})
        print("   %-7s %-12s %6d weights  two nets %6d bytes  %s%s" % (
            name, "%d-%d-%d-%d" % (n, h, h, m), k, two, "fits" if two <= SHARED else "OVER",
            ("  (stated %d: %s)" % (stated, "equal" if stated == k else "DIFFERENT")) if stated else ""))
    att = nw_attend()
    sizes.append({"home": "ATTEND-plus", "shape": "71 senses + 4 heads", "weights": att, "one_net_bytes": 4 * att,
                  "fits": 4 * att <= SHARED, "stated": 8298})
    print("   ATTEND-plus (crucible.cu's AT_ layout): %d weights, %d bytes for the learner alone (stated 8,298 and 33,192)"
          % (att, 4 * att))
    out["sizes"] = sizes
    out["most_weights_two_nets"] = SHARED // 8
    print("   the most weights two nets can have: 49,152 / 8 = %d" % (SHARED // 8))

    # 2. the most inputs that fit at H = 48, m = 6
    n = 1
    while 8 * nw(n + 1, 48, 6) <= SHARED:
        n += 1
    out["most_inputs"] = n
    print("2. THE MOST INPUTS AT H=48, m=6: %d (W %d, %d bytes); %d inputs would take %d bytes" % (
        n, nw(n, 48, 6), 8 * nw(n, 48, 6), 74, 8 * nw(74, 48, 6)))

    # 3. a forward pass by hand: onenet.rs's test, x = 0.8, weights [W1, b1, W2, b2, W3, b3]
    w = [0.5, 0.1, -0.7, 0.2, 1.3, -0.4]
    h1, h2, y = think(w, 1, 1, 1, [0.8])
    out["by_hand"] = {"x": 0.8, "weights": w, "h1": round(h1[0], 4), "h2": round(h2[0], 4), "y": round(y[0], 4)}
    print("3. A FORWARD PASS BY HAND (onenet.rs's test): x 0.8 -> h1 tanh(0.5*0.8+0.1) = %.4f -> h2 tanh(-0.7*h1+0.2) = "
          "%.4f -> y tanh(1.3*h2-0.4) = %.4f" % (h1[0], h2[0], y[0]))
    print("   as a gate (out[3]) it is %s: below zero, so the rules alone would drive" % ("open" if y[0] > 0 else "shut"))

    # 4. the anchor and the challenger, from the vault (read only)
    stated = {"anchor": ("anchor-M0083-c13855600bba.bin", "e51b1df9edd0", (64, 48, 6)),
              "challenger": ("challenger-calber-4348-43121ef771ee.bin", "be09dbdeca9a", (71, 48, 6))}
    out["vault"] = {}
    print("4. THE ANCHOR AND THE CHALLENGER (orrery's vault, %s)" % vault)
    for role, (f, sha, shape) in stated.items():
        p = os.path.join(vault, f)
        if not os.path.exists(p):
            print("   %s: %s not found; skipped" % (role, f))
            continue
        net = read_tcnet2(p)
        k = len(net["w"])
        ok = (net["nin"], net["h"], net["nout"]) == shape and net["sha"] == sha and k == nw(*shape)
        out["vault"][role] = {"file": f, "shape": "%d-%d-%d-%d" % (net["nin"], net["h"], net["h"], net["nout"]),
                              "weights": k, "sha": net["sha"], "stated_sha": sha, "agrees": ok}
        print("   %-10s %d-%d-%d-%d, %d weights, sha256 of the weights %s (SPEC-BRAIN-2: %s): %s" % (
            role, net["nin"], net["h"], net["h"], net["nout"], k, net["sha"], sha, "agrees" if ok else "DIFFERS"))
        if role != "anchor":
            continue
        # The first layer's blocks by age, as the Orrery Q report dates them for boburner's line (Section XV): the
        # first 32 hidden units' weights on the rays, body and rules (inputs 0-34) from about generation 0; the world's
        # senses (35-54) and the hidden units 32-47 from about 85,000; the route, arcs and memory (55-63) from 112,600.
        # M0083 is generation 177,700 of the same island (its name: M0083-boburner-cuda-g177700).
        nin, h = net["nin"], net["h"]
        W1 = net["w"][:nin * h]
        cell = lambda j, i: W1[j * nin + i]  # noqa: E731
        G = 177700
        blocks = [("rays, body, rules", 0, [cell(j, i) for j in range(32) for i in range(35)]),
                  ("the world", 85000, [cell(j, i) for j in range(h) for i in range(35, 55)] +
                   [cell(j, i) for j in range(32, h) for i in range(35)]),
                  ("route, arcs, memory", 112600, [cell(j, i) for j in range(h) for i in range(55, 64)])]
        drift = []
        for name, born, xs in blocks:
            age = G - born
            want = SIGMA * math.sqrt(age)
            got = rms(xs)
            drift.append({"block": name, "born": born, "age": age, "drift": round(want, 2), "rms": round(got, 2), "n": len(xs)})
            print("   M0083 %-20s %4d weights, born ~%6d, age %6d: drift 0.03*sqrt(age) %5.2f, measured RMS %5.2f" % (
                name, len(xs), born, age, want, got))
        out["drift"] = drift
        out["drift_curve"] = [[g, round(SIGMA * math.sqrt(g), 3)] for g in range(0, 180001, 10000)]

    # 5. the switch point
    sw = math.atanh(0.99)
    out["switch_point"] = round(sw, 3)
    out["m0083_median_sum_over_switch"] = round(66 / sw, 1)
    print("5. THE SWITCH POINT: tanh(s) passes 0.99 at s = atanh(0.99) = %.3f; M0083's median sum 66 is %.1f times it"
          % (sw, 66 / sw))

    # 6. the judges' arithmetic
    floor = 1 / math.sqrt(256)
    out["floor_margin"] = floor
    print("6. THE JUDGES' ARITHMETIC")
    print("   a floor: the milestone's share less 1/sqrt(256) = %.4f; M0083's C7 0.945 -> %.4f, T3 1.000 -> %.4f"
          % (floor, 0.945 - floor, 1.0 - floor))
    reads = [("w21532, pooled held-out read", 0.47, 0.15, 3.13), ("w21532, the line's proof", 0.59, 0.14, 4.27),
             ("ATTEND vs M0083 on the gauntlet (paired)", -0.03, 0.003, None)]
    out["z"] = []
    for name, m, se, z_stated in reads:
        z = m / se
        out["z"].append({"read": name, "mean": m, "se": se, "z": round(z, 2), "stated": z_stated})
        print("   z of %-42s %+.2f / %.3f = %+.2f%s" % (name, m, se, z, ("  (stated %.2f)" % z_stated) if z_stated else ""))
    d, se = -12.17 - (-3.33), math.sqrt(0.94 ** 2 + 0.78 ** 2)
    out["m0049_bridge"] = {"difference": round(d, 2), "se": round(se, 2), "z": round(d / se, 1)}
    print("   M0049 in the game: %.2f - (%.2f) = %.2f a seat, se sqrt(0.94^2 + 0.78^2) = %.2f, z %.1f (stated -8.84 +- 1.22)"
          % (-12.17, -3.33, d, se, d / se))
    n, top = 2048, 512
    out["chance_overlap"] = top * top / n
    out["rank_corr_se"] = round(1 / math.sqrt(n - 1), 4)
    print("   two random top quarters of %d share %d of %d by chance (%.0f%%); a rank correlation of %d has se about %.3f"
          % (n, top * top // n, top, 100.0 * top / n, n, 1 / math.sqrt(n - 1)))

    if "--json" in a:
        p = a[a.index("--json") + 1]
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
        json.dump(out, open(p, "w"), indent=1)
        print("wrote %s" % p)


if __name__ == "__main__":
    main(sys.argv[1:])
