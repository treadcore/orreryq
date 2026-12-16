#!/usr/bin/env python3
"""archive-kit-check.py [TOOLS] -- the archive folder read with nothing but itself, as from a disc.

    python3 -I tools/archive-kit-check.py          the tools beside this file
    python3 -I tools/archive-kit-check.py DIR      growth.py, fleet-archive.py and archive-kit/ of another folder

14 December 2026. Reads are packed on a scratch queue by the nightly pack's own code; the folder is
then copied to two "discs" in another place, and everything after that is done by the copy of
retrieve.py on the disc, run from there, with no path to this repository.
"""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
root = tempfile.mkdtemp(prefix="archive-kit-check-")
q = os.path.join(root, "queue")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


spec = importlib.util.spec_from_file_location("kit_growth", os.path.join(tools, "growth.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
g.machines = lambda q_: []
g.refresh = lambda q_, measure=False: None
HOME = os.path.join("fleet", "q-check")
kept = {}
n_done = [0]


def read(jid, diffs, age_days=3):
    d = os.path.join(q, "results", jid, HOME, "out", jid, "20261201-101500")
    os.makedirs(d)
    for i, x in enumerate(diffs):
        text = ("running 1 test\nbrain_census: rewards on\nseed %x on naval: trial team 0, over false at 900 s, won by None\n"
                "  team 0 (trial): score 45.29, kills 20, deaths 18\n" % (7000 + i)
                + "brain_census: difference %+.2f a seat, standard error 0.00 over 1 seeds (inside the noise); a seed: %+.2f\n" % (x, x)
                + "brain_census: on naval: difference %+.2f a seat, standard error 0.00 over 1 seeds (inside the noise); a seed: %+.2f\n" % (x, x)) * 1
        rel = os.path.join("results", jid, HOME, "out", jid, "20261201-101500", "g-%d.log" % (7000 + i))
        with open(os.path.join(q, rel), "w") as f:
            f.write(text)
        kept[rel] = text.encode()
    with open(os.path.join(d, "pooled.txt"), "w") as f:
        f.write("every map +0.00\n")
    with open(os.path.join(d, "run.env"), "w") as f:
        f.write("HOST=boburner\n")
    t = time.time() - age_days * 86400
    for r_, ds, fs in os.walk(os.path.join(q, "results", jid), topdown=False):
        for x in fs + ds:
            os.utime(os.path.join(r_, x), (t, t))
    os.utime(os.path.join(q, "results", jid), (t, t))
    n_done[0] += 1
    os.makedirs(os.path.join(q, "done"), exist_ok=True)
    json.dump({"id": jid}, open(os.path.join(q, "done", "%d-%s.json" % (1700000000000 + n_done[0], jid)), "w"))


def pack():
    out = sys.stdout
    sys.stdout = open(os.devnull, "w")
    try:
        g.purge(q, 1, True, kinds={"logs"}, by="archive-kit-check")
    finally:
        sys.stdout = out


os.makedirs(os.path.join(q, "plan"))
open(os.path.join(q, "events.jsonl"), "w").close()
read("h0001", [1.0, 2.0, 3.0, 6.0])
read("w0001", [-1.0, 1.0])
pack()                                   # PACK-001: h0001 and w0001
read("e0002", [0.5, 1.5, 2.5])
pack()                                   # PACK-002: e0002
packs = os.path.join(q, "archive", "packs")
have = sorted(os.listdir(packs))
claim("the nightly pack leaves the folder ready by itself: documentation, script, PACKS.sha256, CONTENTS.txt beside the packs and the manifest",
      all(f in have for f in ("README.txt", "DATA.txt", "retrieve.py", "PACKS.sha256", "CONTENTS.txt", "MANIFEST.tsv", "PACK-001.tar.xz", "PACK-002.tar.xz")))
a = subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "kit"], capture_output=True, text=True)
claim("`kit` asked again copies nothing and hashes nothing: a pack is hashed once", a.returncode == 0 and "documentation is current" in a.stdout and "0 hashed now" in a.stdout)
c = open(os.path.join(packs, "CONTENTS.txt")).read()
claim("CONTENTS.txt has a line a pack with its files, its jobs and the day of its reads", "PACK-001.tar.xz" in c and "PACK-002.tar.xz" in c and "2026-12-01 to 2026-12-01" in c and "not yet burned" in c)
sh = shutil.which("shasum")
if sh:
    a = subprocess.run([sh, "-a", "256", "-c", "PACKS.sha256"], cwd=packs, capture_output=True, text=True)
    claim("`shasum -a 256 -c PACKS.sha256` passes in the folder, with no script at all", a.returncode == 0 and a.stdout.count(": OK") == 2)

# Two discs, somewhere else: disc 1 has PACK-001, disc 2 has PACK-002; both have every other file.
subprocess.run([sys.executable, "-I", os.path.join(tools, "fleet-archive.py"), q, "burned", "PACK-001", "PACK-001", "DISC", "A"], capture_output=True, text=True)
d1, d2 = os.path.join(root, "disc1"), os.path.join(root, "disc2")
for d, mine in ((d1, "PACK-001.tar.xz"), (d2, "PACK-002.tar.xz")):
    os.makedirs(d)
    for f in os.listdir(packs):
        if not f.startswith("PACK-") or f == mine:
            shutil.copy2(os.path.join(packs, f), os.path.join(d, f))
shutil.rmtree(q)                         # the queue and this repository are gone, for all the disc knows
py = "/usr/bin/python3" if os.path.exists("/usr/bin/python3") else sys.executable
work = os.path.join(root, "elsewhere")
os.makedirs(work)


def disc(d, *a):
    return subprocess.run([py, "-I", os.path.join(d, "retrieve.py")] + list(a), capture_output=True, text=True, cwd=work, env={"PATH": "/usr/bin:/bin"})


a = disc(d1)
claim("on disc 1, with the queue gone: the script says what is here and what is on another disc", a.returncode == 0 and "Packs present here: 1" in a.stdout and "Packs not here: 1" in a.stdout)
a = disc(d1, "list", "h00")
claim("list finds a job by part of its id, with its files and its pack", "h0001" in a.stdout and "4 files" in a.stdout and "PACK-001" in a.stdout and "w0001" not in a.stdout)
a = disc(d1, "get", "h0001")
got = {}
for r_, ds, fs in os.walk(os.path.join(work, "restored")):
    for f in fs:
        p = os.path.join(r_, f)
        got[os.path.relpath(p, os.path.join(work, "restored"))] = open(p, "rb").read()
want = {k: v for k, v in kept.items() if "/h0001/" in k.replace(os.sep, "/")}
claim("get writes the job's four logs under ./restored, byte for byte what was packed", a.returncode == 0 and got == want and len(got) == 4)
a = disc(d1, "get", "h0001")
claim("get again writes over nothing, and says the files are already there", "0 files written" in a.stdout and "4 already there, the same" in a.stdout)
one = os.path.join(work, "restored", sorted(got)[0])
open(one, "a").write("an edit\n")
a = disc(d1, "get", "h0001")
claim("a file that differs from the archive's is left alone and reported", "LEFT ALONE" in a.stderr and open(one).read().endswith("an edit\n"))
a = disc(d1, "margin", "h0001")
claim("margin computes the read's result from the logs alone: +3.00 +/- 1.08 over 4 seeds", "h0001: +3.00 +/- 1.08 a seat over 4 seeds" in a.stdout)
a = disc(d1, "verify")
claim("verify reads every file of the pack present and finds it whole", a.returncode == 0 and "PACK-001.tar.xz: 6 files read back whole" in a.stdout and "every file checked is whole" in a.stdout)
a = disc(d1, "get", "e0002")
claim("a job on the other disc: nothing written, and the pack that holds it is named", a.returncode != 0 and "PACK-002.tar.xz is not here" in a.stderr)
a = disc(d2, "get", "h0001")
claim("from disc 2, a job on disc 1 is said to be on the disc its label names", "PACK-001.tar.xz is not here: it is on DISC A" in a.stderr)
a = disc(d1, "--packs", d2, "get", "e0002", "--to", os.path.join(work, "queue"))
p = os.path.join(work, "queue", "results", "e0002", HOME, "out", "e0002", "20261201-101500")
claim("with the other disc named by --packs, the job comes out, at the queue's own paths under --to", a.returncode == 0 and os.path.isdir(p) and len(os.listdir(p)) == 3)
bad = os.path.join(d2, "PACK-002.tar.xz")
b = bytearray(open(bad, "rb").read())
b[len(b) // 2] ^= 0xFF
open(bad, "wb").write(bytes(b))
a = disc(d2, "verify")
claim("a pack with one byte changed fails verify", a.returncode != 0 and "every file checked is whole" not in a.stdout)
if sh:
    a = subprocess.run([sh, "-a", "256", "-c", "PACKS.sha256"], cwd=d2, capture_output=True, text=True)
    claim("and fails `shasum -c` too", a.returncode != 0 and "PACK-002.tar.xz: FAILED" in a.stdout)
readme, data = open(os.path.join(d1, "README.txt")).read(), open(os.path.join(d1, "DATA.txt")).read()
claim("README.txt says why it was kept and how to use it; DATA.txt describes the manifest and a game log", "WHY IT WAS KEPT" in readme and "python3 retrieve.py get" in readme
      and "MANIFEST.tsv" in data and "a seed:" in data and "column 2" in data)
shutil.rmtree(root, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
