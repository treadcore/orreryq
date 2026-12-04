#!/usr/bin/env python3
"""attend_port.py CRUCIBLE.cu QUEUE -- crucible's port of ATTEND held to attend.py, on the Mac, before any island builds
it (the plan's A4, its first half). The port's own source -- today's think() and the `#if ATTEND` block -- is cut from
CRUCIBLE.cu and compiled as C++ with a handful of stand-ins for CUDA's words (clang++, no CUDA needed); attend.py writes
two fixtures (ATPAR1: genes and inputs as f32, its own outputs, the memory running across the steps):

    random   random genes, inputs with the masks exercised: the port within 1e-5 of attend.py
    M0083    M0083 expanded into ATTEND-plus, on 300 recorded steps of trial 0028: the port bit for bit today's think()

The second also differs from attend.py by float32 against float64 on M0083's large sums, as today's think() does; the
bits are the test there. On the card the same holds for the tail, whose sums are fmaf in the same order (A4, A5).
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STANDINS = r'''
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#define __device__
#define __constant__ static
#define __restrict__
#define NAV 1
#define HYBRID 1
#define NEAR_IN 7
#define RAYS 12
#define NIN 71
#define H 48
#define NOUT 6
#define AT_WORLD 35
#define AT_NAV 55
#define AT_NEAR 64
static inline float rsqrtf(float x) { return 1.0f / sqrtf(x); }
struct Tank { float aring[8][8]; int an, ahead; unsigned int astep; };
'''
MAIN = r'''
int main(int argc, char** argv) {
    FILE* f = fopen(argv[1], "rb"); char mg[8]; uint32_t hd[6];
    if (!f || fread(mg, 1, 8, f) != 8 || fread(hd, 4, 6, f) != 6) { printf("no fixture\n"); return 1; }
    if (memcmp(mg, "ATPAR1\0\0", 8) || hd[1] != NIN || hd[2] != NOUT || hd[3] != NW_ATT) { printf("fixture does not fit: genes %u, the port's %d\n", hd[3], NW_ATT); return 1; }
    int steps = hd[4], nm = hd[5];
    std::vector<float> g(hd[3]), xs((size_t)steps * NIN), ys((size_t)steps * NOUT), mlp(nm);
    size_t got = fread(g.data(), 4, g.size(), f) + fread(xs.data(), 4, xs.size(), f) + fread(ys.data(), 4, ys.size(), f) + (nm ? fread(mlp.data(), 4, nm, f) : 0);
    if (got != g.size() + xs.size() + ys.size() + (size_t)nm) { printf("short fixture\n"); return 1; }
    Tank me = {}; double worst = 0; long bitdiff = 0;
    for (int t = 0; t < steps; t++) {
        float out[NOUT], o2[NOUT];
        think_attend(g.data(), &xs[(size_t)t * NIN], out, me);
        for (int k = 0; k < NOUT; k++) worst = fmax(worst, fabs((double)out[k] - ys[(size_t)t * NOUT + k]));
        if (nm) { think(mlp.data(), &xs[(size_t)t * NIN], o2); for (int k = 0; k < NOUT; k++) bitdiff += memcmp(&out[k], &o2[k], 4) != 0; }
    }
    printf("%d steps; the port against attend.py, worst %.2e", steps, worst);
    if (nm) printf("; against today's think(), %ld outputs differ in any bit\n", bitdiff); else printf("\n");
    return nm ? (bitdiff != 0) : (worst >= 1e-5);
}
'''


def main(a):
    if len(a) != 2:
        raise SystemExit(__doc__.split("\n\n")[0])
    src = open(os.path.expanduser(a[0])).read()
    think = src[src.index("__device__ void think(const float* __restrict__ w, const float* in, float* out) {"):]
    think = think[:think.index("\n}\n") + 3]
    # The gene layout sits beside NW at the top of the file (an ATTEND build's NW is ATTEND-plus's), the forward pass
    # after think(); both are cut, in that order.
    lay = ""
    if "#define NW NW_ATT" in src:
        lay = src[src.index("#if !defined(NAV) || NEAR_IN != 7 || !defined(HYBRID)"):]
        lay = lay[:lay.index("#define NW NW_ATT")]
    att = src[src.index("#if ATTEND\n// ---- ATTEND"):]
    att = att[len("#if ATTEND\n"):att.index("\n#endif\n", att.index("__device__ void think_attend")) + 1]
    d = tempfile.mkdtemp(prefix="attend-port-")
    open(os.path.join(d, "h.cpp"), "w").write(STANDINS + lay + think + att + MAIN)
    r = subprocess.run(["clang++", "-std=c++17", "-O2", "-ffp-contract=off", "-w", "-o", os.path.join(d, "h"), os.path.join(d, "h.cpp")], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("the port does not compile:\n" + r.stderr[-3000:])
    ok = True
    for name, args in (("random", []), ("M0083", [os.path.expanduser(a[1])])):
        fx = os.path.join(d, name + ".bin")
        subprocess.run([sys.executable, os.path.join(HERE, "attend.py"), "fixture", fx] + args, check=True, capture_output=True)
        r = subprocess.run([os.path.join(d, "h"), fx], capture_output=True, text=True)
        print("%-7s %s %s" % (name, "ok  " if r.returncode == 0 else "FAIL", r.stdout.strip()))
        ok = ok and r.returncode == 0
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
