#!/usr/bin/env python3
"""merge-move-check.py PLANNER [OLD_PLANNER] -- a held-out read made of its pieces by moving their logs.

    python3 -I tools/plans/merge-move-check.py                    the planner beside this file
    python3 -I tools/plans/merge-move-check.py PLANNER OLD        and, beside it, a planner of before to compare

14 December 2026. The pieces are real ones: the newest held-out reads of the queue named by QUEUE (or
~/code/treadcore/build/queue/grove) whose pieces still hold their logs, COPIED to a scratch place. The
live queue is only read. The merge is pooled by treadcore's own scripts/pool.sh.
"""
import glob, hashlib, importlib.util, json, os, re, shutil, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
planner = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "treadcore.py")
old = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
LIVE = os.environ.get("QUEUE") or os.path.expanduser("~/code/treadcore/build/queue/grove")
TC = os.path.expanduser("~/code/treadcore")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def digest(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def logs(d):
    return {os.path.basename(f): digest(f) for f in glob.glob(os.path.join(d, "g-*.log"))}


# Real reads whose four pieces still hold their logs.
found = []
for d in sorted(glob.glob(os.path.join(LIVE, "results", "h*", "*", "*", "out", "h*", "*", "run.env")), reverse=True):
    env = open(d).read()
    m = re.search(r"^PIECES=(\S+)", env, re.M)
    if "HOST=pieces" not in env or not m:
        continue
    hid = d.split(os.sep)[-3]
    ps = m.group(1).strip("'").split(",")
    pd = [sorted(glob.glob(os.path.join(LIVE, "results", p, "*", "*", "out", p, "*", "")))[-1:] for p in ps]
    if len(ps) == 4 and all(x and glob.glob(os.path.join(x[0], "g-*.log")) and os.path.exists(os.path.join(x[0], "pooled.txt")) for x in pd):
        s0 = re.search(r"^SEED0=(\d+)", env, re.M)
        found.append((hid, ps, [x[0] for x in pd], os.path.dirname(d), int(s0.group(1)) if s0 else 0))
    if len(found) == 3:
        break
if not found:
    sys.exit("no held-out read in %s still has its four pieces' logs: nothing to merge here (a day after a merge they are packed)" % LIVE)


def scratch(tag):
    """The pieces of every read found, copied; a planner over the copy."""
    q = os.path.join(root, tag)
    out = {}
    for hid, ps, pdirs, _, seed0 in found:
        ds = []
        for p, src in zip(ps, pdirs):
            to = os.path.join(q, "results", p, "fleet", "q-check", "out", p, os.path.basename(src.rstrip("/")))
            shutil.copytree(src, to)
            ds.append(to + os.sep)
        out[hid] = ds
    return q, out


def plan_over(m, q, tc=TC):
    p = m.Plan.__new__(m.Plan)
    p.q, p.pd, p.home, p.tc, p.writer, p.state = q, os.path.join(q, "plan"), "fleet/q-check", tc, True, {}
    return p


def used(q):
    seen, n = set(), 0
    for r_, ds, fs in os.walk(q):
        for f in fs:
            st = os.lstat(os.path.join(r_, f))
            if st.st_ino not in seen:
                seen.add(st.st_ino)
                n += st.st_size
    return n


root = tempfile.mkdtemp(prefix="merge-move-check-")
new = mod(planner, "planner_new")
q, pieces = scratch("new")
p = plan_over(new, q)
before = {hid: [logs(d) for d in ds] for hid, ds in pieces.items()}
size_before = used(q)
same_reading = same_logs = lastwins = left_right = nothing_lost = sides_ok = True
for hid, ps, pdirs, live_dir, seed0 in found:
    p.merge_pieces(hid, {"per": 100, "n": 4, "seed0": seed0}, pieces[hid])
    out = sorted(glob.glob(os.path.join(q, "results", hid, "fleet", "q-check", "out", hid, "*", "")))[-1]
    same_reading &= open(os.path.join(out, "pooled.txt")).read() == open(os.path.join(live_dir, "pooled.txt")).read()
    same_logs &= logs(out) == logs(live_dir)
    merged = logs(out)
    # The last piece that has a name gives the read its log.
    for name in merged:
        last = [b[name] for b in before[hid] if name in b][-1]
        lastwins &= merged[name] == last
    after = [logs(d) for d in pieces[hid]]
    # A piece keeps exactly the logs it did not give: the names a later piece also has.
    for i, (b, a) in enumerate(zip(before[hid], after)):
        later = set().union(*[set(x) for x in before[hid][i + 1:]]) if i + 1 < len(before[hid]) else set()
        left_right &= set(a) == set(b) & later and all(a[n] == b[n] for n in a)
    every = {v for b in before[hid] for v in b.values()}
    still = set(merged.values()) | {v for a in after for v in a.values()}
    nothing_lost &= every <= still
    sides_ok &= os.path.exists(os.path.join(out, "sides.json")) and all(os.path.exists(os.path.join(d, "pooled.txt")) and os.path.exists(os.path.join(d, "run.env")) for d in pieces[hid])
names = ", ".join(f[0] for f in found)
claim("%s made again from copies of their real pieces: pooled.txt is, to the byte, what the queue's own merge wrote" % names, same_reading)
claim("the read holds the same logs, byte for byte, as the queue's merged read", same_logs)
claim("a name two pieces share is the last piece's in the read, as the copy had it", lastwins)
claim("each piece keeps only the logs a later piece also has, unchanged; every other log has left it", left_right)
claim("no log's bytes are gone: each is in the read or still in its piece", nothing_lost)
claim("each piece keeps its own reading (pooled.txt, run.env), and the read has its side read", sides_ok)
size_after = used(q)

if old:
    om = mod(old, "planner_old")
    q2, pieces2 = scratch("old")
    b2 = used(q2)
    p2 = plan_over(om, q2)
    same = True
    for hid, ps, pdirs, live_dir, seed0 in found:
        p2.merge_pieces(hid, {"per": 100, "n": 4, "seed0": seed0}, pieces2[hid])
        o_new = sorted(glob.glob(os.path.join(q, "results", hid, "fleet", "q-check", "out", hid, "*", "")))[-1]
        o_old = sorted(glob.glob(os.path.join(q2, "results", hid, "fleet", "q-check", "out", hid, "*", "")))[-1]
        same &= open(os.path.join(o_new, "pooled.txt")).read() == open(os.path.join(o_old, "pooled.txt")).read() and logs(o_new) == logs(o_old)
    claim("beside the planner of before, on the same pieces: the same read, to the byte", same)
    grew_old, grew_new = used(q2) - b2, size_after - size_before
    claim("the copy added %.1f MB to the queue for these reads; the move adds %.2f MB" % (grew_old / 1e6, grew_new / 1e6), grew_new < grew_old * 0.05)

# A pool that fails: the pieces are left whole, to be merged again.
q3, pieces3 = scratch("fail")
bad_tc = os.path.join(root, "bad-tc")
os.makedirs(os.path.join(bad_tc, "scripts"))
open(os.path.join(bad_tc, "scripts", "pool.sh"), "w").write("#!/bin/sh\necho 'pool.sh: broken' >&2\nexit 1\n")
p3 = plan_over(new, q3, tc=bad_tc)
hid = found[0][0]
b3 = [logs(d) for d in pieces3[hid]]
p3.merge_pieces(hid, {"per": 100, "n": 4, "seed0": found[0][4]}, pieces3[hid])
claim("when the pooling fails, every piece still holds every one of its logs", [logs(d) for d in pieces3[hid]] == b3)
p3.tc = TC
p3.merge_pieces(hid, {"per": 100, "n": 4, "seed0": found[0][4]}, pieces3[hid])
outs = sorted(glob.glob(os.path.join(q3, "results", hid, "fleet", "q-check", "out", hid, "*", "")))
claim("and the merge made again from them gives the read the queue has", open(os.path.join(outs[-1], "pooled.txt")).read() == open(os.path.join(found[0][3], "pooled.txt")).read())

shutil.rmtree(root, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
