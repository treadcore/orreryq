#!/usr/bin/env python3
"""retrieve.py -- read this archive with nothing but Python 3 (3.6 or later, no packages).

Run it from the folder it is in (a disc, or a copy of one):

    python3 retrieve.py                      what is here: packs present, packs elsewhere, the totals
    python3 retrieve.py list [WORD]          the jobs whose id contains WORD: files, size, pack
    python3 retrieve.py get JOB [--to DIR]   one job's files out of their pack(s), each checked against
                                             its sha256, written under DIR (default: ./restored)
    python3 retrieve.py margin JOB           the job's result computed from its logs: the mean
                                             difference a seat and its standard error
    python3 retrieve.py verify [PACK ...]    every file of the packs present, read back and checked
    python3 retrieve.py --packs DIR ...      also look for packs in DIR (another disc, mounted); may
                                             be given more than once

A JOB is a read of the game: w36441 (a first read), e40511 (a read-on), h3000 (a held-out read),
h3000-p2 (one piece of it), pv0799 (a proof read), rt0101 (a yardstick read), bridge-012-c. DATA.txt
says what each is and what every line of a game log means; README.txt says why this was kept.

`get` never writes over a file that is already there: one with the same bytes is left, one that
differs is reported and left. To put a job's logs back into a live queue, give the queue as DIR:
the paths in the manifest are the queue's own (results/JOB/...).

Written 14 December 2026 for Paul Richeson's training archive. MIT License, Copyright (c) 2026 Paul Richeson.
"""
import hashlib
import math
import os
import re
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))


def job_of(path):
    parts = path.split("/")
    return parts[1] if parts[0] == "results" and len(parts) > 1 else parts[0]


def manifest():
    """[(pack, sha256, size, path)] of MANIFEST.tsv, beside this script."""
    p = os.path.join(HERE, "MANIFEST.tsv")
    if not os.path.exists(p):
        sys.exit("MANIFEST.tsv is not beside retrieve.py: it lists what is in which pack, and nothing can be found without it")
    rows = []
    with open(p, errors="replace") as f:
        for line in f:
            c = line.rstrip("\n").split("\t", 3)
            if len(c) == 4 and c[2].isdigit():
                rows.append((c[0], c[1], int(c[2]), c[3]))
    return rows


def burned():
    """{pack: disc label} of BURNED.tsv, if the folder has one."""
    out = {}
    try:
        with open(os.path.join(HERE, "BURNED.tsv")) as f:
            for line in f:
                c = line.rstrip("\n").split("\t")
                if len(c) >= 4:
                    out[c[0]] = c[4] if len(c) > 4 and c[4] else "a disc burned %s" % c[3]
    except OSError:
        pass
    return out


def find_pack(name, dirs):
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def where_is(name):
    label = burned().get(name)
    return "%s is not here%s" % (name, ": it is on %s" % label if label else " (another disc of this archive holds it)")


def summary(rows, dirs):
    packs = {}
    for pack, _, size, _ in rows:
        n, b = packs.get(pack, (0, 0))
        packs[pack] = (n + 1, b + size)
    here = [p for p in sorted(packs) if find_pack(p, dirs)]
    print("This archive: %d files in %d packs, %.1f GB when unpacked." % (len(rows), len(packs), sum(b for _, b in packs.values()) / 1e9))
    print("Packs present here: %d%s" % (len(here), (" (%s to %s)" % (here[0][:8], here[-1][:8])) if here else ""))
    away = [p for p in sorted(packs) if p not in here]
    if away:
        print("Packs not here: %d (%s to %s); MANIFEST.tsv still lists what they hold." % (len(away), away[0][:8], away[-1][:8]))
    print("Read README.txt and DATA.txt; then: python3 retrieve.py list h30")


def listing(rows, word):
    jobs = {}
    for pack, _, size, path in rows:
        j = job_of(path)
        if word and word not in j:
            continue
        n, b, ps = jobs.get(j, (0, 0, set()))
        ps.add(pack)
        jobs[j] = (n + 1, b + size, ps)
    for j in sorted(jobs):
        n, b, ps = jobs[j]
        print("%-22s %5d files %9.1f MB  %s" % (j, n, b / 1e6, ", ".join(p[:8] for p in sorted(ps))))
    print("%d jobs%s" % (len(jobs), (" with \"%s\" in the id" % word) if word else ""))


def members(rows, job):
    """{pack: {path: (sha256, size)}} of one job, or of every path that begins with what was given."""
    want = {}
    for pack, digest, size, path in rows:
        if job_of(path) == job or path.startswith(job.rstrip("/") + "/"):
            want.setdefault(pack, {})[path] = (digest, size)
    return want


def read_job(rows, job, dirs):
    """Yield (path, bytes) of each of the job's files, checked; says what is missing or wrong on stderr."""
    want = members(rows, job)
    if not want:
        sys.exit("no job \"%s\" in MANIFEST.tsv: try `python3 retrieve.py list %s`" % (job, job[:3]))
    for pack in sorted(want):
        p = find_pack(pack, dirs)
        if not p:
            print("%s: %d files of %s are in it" % (where_is(pack), len(want[pack]), job), file=sys.stderr)
            continue
        left = dict(want[pack])
        with tarfile.open(p, "r:xz") as tar:
            for m in tar:
                if not left:
                    break
                if not m.isfile() or m.name not in left:
                    continue
                data = tar.extractfile(m).read()
                digest, size = left.pop(m.name)
                if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                    print("DAMAGED: %s in %s does not match its sha256 in MANIFEST.tsv; not written" % (m.name, pack), file=sys.stderr)
                    continue
                yield m.name, data
        for name in sorted(left):
            print("MISSING: %s is listed in %s and is not in it" % (name, pack), file=sys.stderr)


def get(rows, job, dirs, to):
    wrote = same = differ = 0
    for name, data in read_job(rows, job, dirs):
        out = os.path.join(to, *name.split("/"))
        if os.path.exists(out):
            with open(out, "rb") as f:
                if f.read() == data:
                    same += 1
                else:
                    differ += 1
                    print("LEFT ALONE: %s is already there and differs from the archive's" % out, file=sys.stderr)
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp = out + ".part"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, out)
        wrote += 1
    print("%s: %d files written under %s, each checked against its sha256%s%s" % (
        job, wrote, to, "; %d already there, the same" % same if same else "", "; %d already there and different, left alone" % differ if differ else ""))
    return 0 if wrote or same else 1


def margin(rows, job, dirs):
    """The read's result from its own logs, as the fleet pooled it: every "a seed:" difference of every
    log, their mean a seat and the standard error of that mean."""
    xs, logs = [], 0
    for name, data in read_job(rows, job, dirs):
        if not re.search(r"/g-[^/]*\.log$", name):
            continue
        logs += 1
        for line in data.decode("utf-8", "replace").splitlines():
            if line.startswith("brain_census: difference") and "a seed:" in line:
                xs += [float(x) for x in line.split("a seed:", 1)[1].split()]
    if not xs:
        sys.exit("%s: no game log with a difference line was read (%d logs)" % (job, logs))
    mean = sum(xs) / len(xs)
    se = math.sqrt(sum((x - mean) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) if len(xs) > 1 else 0.0
    print("%s: %+.2f +/- %.2f a seat over %d seeds, from %d logs (%s the noise)" % (
        job, mean, se, len(xs), logs, "outside" if se > 0 and abs(mean) > 2 * se else "inside"))


def verify(rows, names, dirs):
    by = {}
    for pack, digest, size, path in rows:
        by.setdefault(pack, {})[path] = (digest, size)
    names = [n if n.endswith(".tar.xz") else n + ".tar.xz" for n in names] or [p for p in sorted(by) if find_pack(p, dirs)]
    bad = 0
    for pack in names:
        p = find_pack(pack, dirs)
        if not p:
            print(where_is(pack))
            bad += 1
            continue
        left = dict(by.get(pack, {}))
        seen = wrong = 0
        try:
            with tarfile.open(p, "r:xz") as tar:
                for m in tar:
                    if not m.isfile() or m.name not in left:
                        continue
                    data = tar.extractfile(m).read()
                    digest, size = left.pop(m.name)
                    seen += 1
                    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                        wrong += 1
                        print("DAMAGED %s %s" % (pack, m.name))
        except (tarfile.TarError, EOFError, OSError) as e:
            print("%s cannot be read to its end: %s" % (pack, e))
            bad += 1
        bad += wrong + len(left)
        print("%s: %d files read back whole%s%s" % (pack, seen - wrong, ", %d damaged" % wrong if wrong else "", ", %d listed and not found" % len(left) if left else ""))
    print("every file checked is whole" if not bad else "%d faults" % bad)
    return 1 if bad else 0


def main(a):
    dirs = [HERE]
    while "--packs" in a:
        i = a.index("--packs")
        if i + 1 >= len(a):
            sys.exit("--packs DIR")
        dirs.append(a[i + 1])
        del a[i:i + 2]
    to = os.path.join(os.getcwd(), "restored")
    if "--to" in a:
        i = a.index("--to")
        if i + 1 >= len(a):
            sys.exit("--to DIR")
        to = a[i + 1]
        del a[i:i + 2]
    if a and a[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    rows = manifest()
    if not a:
        summary(rows, dirs)
        return 0
    if a[0] == "list":
        listing(rows, a[1] if len(a) > 1 else "")
        return 0
    if a[0] == "get" and len(a) > 1:
        return get(rows, a[1], dirs, to)
    if a[0] == "margin" and len(a) > 1:
        margin(rows, a[1], dirs)
        return 0
    if a[0] == "verify":
        return verify(rows, a[1:], dirs)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
