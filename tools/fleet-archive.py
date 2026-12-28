#!/usr/bin/env python3
"""fleet-archive.py QUEUE snapshot|list|verify|pack|disc|kit|counts|burned FIRST [LAST] [LABEL]|offload DISC [--do] -- the training record, kept.

Paul, 1 November: "I want to store all this training information. Github or maybe burned
compressed media. I want snapshots and generations."

TWO THINGS, BECAUSE THEY ARE DIFFERENT SIZES AND DIFFERENT USES:

    A GENERATION is small text: what the brain became and the evidence for it. One a promotion.
    It diffs, so it belongs in git. `snapshot` writes one for every promotion not yet recorded:
    QUEUE/archive/generations/NNNN-rXXXX/ with the values changed, the evidence, the test log's
    verdict, the families, the commit, and the settings the run had (tuning.json, plan.json).

    A SNAPSHOT is everything else, raw: results, logs, the GPU champions, the ledgers. Gigabytes
    of logs that compress ten to one and that nobody greps until the day they must. `pack` writes
    QUEUE/archive/packs/PACK-NNN.tar.xz of what no earlier pack holds, cut to fit one disc, and
    MANIFEST.tsv says which file went in which pack, with its sha256, so a disc can be checked
    alone, decades on, with nothing but sha256sum and tar.

NOTHING IS DELETED AND NOTHING IS SENT. Moving these to GitHub or burning them is a person's act:
see docs/whole-line-lab-report.md. `verify` reads every pack back against its manifest.

THE DISC (Paul, 14 December: "the destination media is compressed onto a Blu-ray 25 GB"). The packs
leave the Mac a disc at a time. `disc` says where that stands: the packs not yet burned, oldest first,
and how many of them fit one disc with MANIFEST.tsv beside them (23 GB of a 25 GB BD-R; tuning.json
`disc_gb` for another). When the next pack would not fit, the disc is FULL: growth.py says so on the
Growth page and raises a flag naming the packs. `burned FIRST [LAST] [LABEL]` is said by the person
after burning: it writes a row a pack in archive/packs/BURNED.tsv -- the pack, its sha256, its size,
the day, the disc's label -- so the disc can be checked alone (shasum -a 256 PACK-NNN.tar.xz), and the
count begins again at the next pack. It removes nothing: a burned pack stays on the Mac until a person
takes it off.

OFF THE MAC, AGAINST THE DISC (28 December: 50 burned packs, 26.9 GB, still stood on the Mac, and to
remove them by hand is to trust a disc nobody has read). `offload /Volumes/DISC` lists the burned packs
that disc holds whole -- its copy the size and the sha256 written at the burn, read now from end to
end -- and `offload /Volumes/DISC --do` takes those, and only those, off the Mac. A pack keeps its
number for good: the next pack is numbered past every one the manifest or BURNED.tsv names.

THE FOLDER STANDS ON ITS OWN (Paul, 14 December: "it needs to be file-based ... with maybe a data block
description and a retrieval script. In this folder, place its own documentation, because we will be
archiving this to Blu-ray and offlining it"). `kit` puts into archive/packs what a disc needs to be
read with no orrery beside it: README.txt (what this is and why it was kept), DATA.txt (the packs, the
manifest and a game log, block by block) and retrieve.py (list, get, margin, verify; Python 3 alone),
copied from tools/archive-kit, and two files it writes: PACKS.sha256, in the form `shasum -a 256 -c`
reads, and CONTENTS.txt, a line a pack. A pack is hashed once and never again; the nightly pack calls
`kit` after it writes, so the folder is always ready to burn. A disc is the packs named and every
other file in the folder.

WHAT WAS PLAYED, COUNTED BEFORE IT IS PACKED (Paul, 14 December: "Tally at pack time"). treadcore-count.py
says how much the fleet has played by reading the game logs on the disk, and a packed log is not on the
disk: from 6 November it counted a day of play and called it all. Each pack now has its count in
archive/packs/COUNTS.tsv -- for each kind of read, the logs, the games, the seat-ticks, the thinks and
the moves in it -- written by the nightly pack as it packs, and treadcore-count.py adds them. A log
whose bytes an earlier log had (a held-out read made of pieces was a second copy of them until 14
December) is counted as a copy, not as play. `counts` writes the rows of every pack that has none, by
reading the pack back: once, for the packs made before the tally.
"""
import hashlib
import io
import json
import lzma
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time

# A disc's use, leaving room for the filesystem: BD-R 25 GB, and M-DISC BD-R at the same size.
DISC_BYTES = {"bd25": 23 * 10 ** 9, "bd50": 46 * 10 ** 9, "dvd": 4 * 10 ** 9}
# What a snapshot holds, relative to the queue. plan/ is the ledgers and the fit's inputs.
RAW = ("results", "logs", "done", "failed", "stopped", "crucible", "crucible-hybrid", "models", "patches", "plan", "flags", "runs")
LOOSE = ("events.jsonl", "config.json", "plan.json", "tuning.json", "keeper.log")


def load(p, default=None):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def promotions(q):
    """[(run id, its run file, its state)] of every promotion asked for, oldest first."""
    out = []
    runs = os.path.join(q, "runs")
    for fn in sorted(os.listdir(runs)):
        r = load(os.path.join(runs, fn), {}) or {}
        if r.get("kind") == "promote":
            rid = fn[:-5]
            out.append((rid, r, load(os.path.join(q, "plan", "runs", rid, "state.json"), {}) or {}))
    return out


def snapshot(q):
    """A generation for each promotion that became one, and a line for each that failed: a
    failure is half of what a record is for."""
    home = os.path.join(q, "archive", "generations")
    os.makedirs(home, exist_ok=True)
    families = load(os.path.join(q, "plan", "families.json"), {}) or {}
    # A GENERATION'S NUMBER IS KEPT ONCE WRITTEN (23 December). It was counted afresh at each snapshot
    # over the promotions still standing, so when the proof took r0445 off the line (orphaned) the next,
    # r0446, was written as 0050 beside it, and r0447 would have been a third. Now a run already recorded
    # keeps its folder and number, a new one takes the next number after the highest, and a recorded
    # generation the proof took off keeps its folder with its status brought up to date: a generation
    # that fell is half of what a record is for.
    have = {}
    for fn in os.listdir(home):
        m = re.match(r"^(\d{4})-(r\d+)$", fn)
        if m:
            have[m.group(2)] = (int(m.group(1)), os.path.join(home, fn))
    top = max([k for k, _ in have.values()] or [0])
    n, wrote = 0, 0
    rows = []
    for rid, r, st in promotions(q):
        ok = st.get("status") in ("approved", "self-modified")
        name = (r.get("params") or {}).get("candidate", "")
        rows.append({"run": rid, "asked": r.get("asked"), "candidate": name, "status": st.get("status"), "why": st.get("why", ""), "commit": st.get("commit", ""), "changed": st.get("changed", [])})
        if rid in have:
            g = os.path.join(have[rid][1], "generation.json")
            rec = load(g, None)
            if rec is not None and rec.get("status") != st.get("status"):
                rec["status"], rec["status_was"], rec["status_changed"] = st.get("status"), rec.get("status"), time.strftime("%Y-%m-%dT%H:%M:%S")
                with open(g, "w") as f:
                    json.dump(rec, f, indent=1, sort_keys=True)
                    f.write("\n")
            n += ok
            continue
        if not ok:
            continue
        n += 1
        top += 1
        d = os.path.join(home, "%04d-%s" % (top, rid))
        os.makedirs(d)
        wrote += 1
        rec = {"generation": top, "run": rid, "candidate": name, "asked": r.get("asked"), "by": r.get("by"), "approved": st.get("approved"),
               "confirmed": st.get("confirmed"), "status": st.get("status"), "commit": st.get("commit"), "changed": st.get("changed", []),
               "evidence": st.get("evidence"), "families": (families.get(name) or {}).get("families", []), "written": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with open(os.path.join(d, "generation.json"), "w") as f:
            json.dump(rec, f, indent=1, sort_keys=True)
            f.write("\n")
        src = os.path.join(q, "plan", "runs", rid, "promote.weights")
        if os.path.exists(src):
            shutil.copy(src, os.path.join(d, "promote.weights"))
    with open(os.path.join(q, "archive", "generations.json"), "w") as f:
        json.dump(rows, f, indent=1)
        f.write("\n")
    # What the run's settings and the search's ledgers are now: small, and they diff.
    now_ = os.path.join(q, "archive", "now")
    os.makedirs(now_, exist_ok=True)
    for rel in ("tuning.json", "plan.json", "plan/ledger-all.tsv", "plan/history.tsv", "plan/pipeline.json", "crucible-hybrid/lineage.tsv"):
        p = os.path.join(q, rel)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(now_, rel.replace("/", "-")))
    print("%d generations recorded, %d new; %d promotions asked in all" % (n, wrote, len(rows)))


def disc_bytes(q):
    """What one disc holds: tuning.json disc_gb, or a 25 GB BD-R's 23."""
    try:
        return int(float((load(os.path.join(q, "tuning.json"), {}) or {}).get("disc_gb")) * 10 ** 9)
    except (TypeError, ValueError):
        return DISC_BYTES["bd25"]


def next_pack_number(q):
    """One past the highest pack ever written: those on the Mac, those the manifest names and those
    burned. A pack taken off the Mac after its disc was read (`offload`) keeps its number for good."""
    home = os.path.join(q, "archive", "packs")
    names = set(f for f in (os.listdir(home) if os.path.isdir(home) else []) if f.startswith("PACK-") and f.endswith(".tar.xz"))
    names |= set(burned_rows(q))
    names |= {v[0] for v in manifest(q)[1].values()}
    nums = [int(f[5:8]) for f in names if f.startswith("PACK-") and f[5:8].isdigit()]
    return max(nums, default=0) + 1


def offload(q, where, do=False):
    """The burned packs that the disc at WHERE holds whole are taken off the Mac. A pack goes only when
    BURNED.tsv names it, the disc's copy has its size, and the disc's copy, read now from end to end,
    has the sha256 written when it was burned. Without --do it lists and removes nothing."""
    home = os.path.join(q, "archive", "packs")
    done = burned_rows(q)
    here = sorted(f for f in (os.listdir(home) if os.path.isdir(home) else []) if f in done)
    if os.path.realpath(where) == os.path.realpath(home):
        sys.exit("offload: %s is the Mac's own folder, not a disc" % where)
    go, freed, said = [], 0, []
    for f in here:
        p = os.path.join(where, f)
        digest, size = done[f][0], done[f][1]
        if not os.path.isfile(p):
            continue
        if os.path.getsize(p) != size or os.path.getsize(os.path.join(home, f)) != size:
            said.append("%s: the size differs from the burn's record; kept" % f)
            continue
        h = hashlib.sha256()
        try:
            with open(p, "rb") as fh:
                for b in iter(lambda: fh.read(1 << 20), b""):
                    h.update(b)
        except OSError as e:
            said.append("%s: the disc could not be read (%s); kept" % (f, e))
            continue
        if h.hexdigest() != digest:
            said.append("%s: the disc's copy does not hash to the burn's record; kept" % f)
            continue
        go.append(f)
        freed += size
    for f in go if do else []:
        os.remove(os.path.join(home, f))
    for l in said:
        print(l)
    print("%d burned packs on the Mac; %d read whole on %s, %.1f GB: %s" % (
        len(here), len(go), where, freed / 1e9, "taken off the Mac" if do and go else "nothing removed (say --do)" if go else "nothing to take off"))
    if do and go:
        with open(os.path.join(q, "events.jsonl"), "a") as fh:
            fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": "offload", "packs": go, "freed": freed, "disc": where}) + "\n")
        kit(q, quiet=True)
    return go


def burned_rows(q):
    """{pack: (sha256, size, day, label)} of archive/packs/BURNED.tsv."""
    out = {}
    try:
        for l in open(os.path.join(q, "archive", "packs", "BURNED.tsv")):
            c = l.rstrip("\n").split("\t")
            if len(c) >= 4:
                out[c[0]] = (c[1], int(c[2]), c[3], c[4] if len(c) > 4 else "")
    except (OSError, ValueError):
        pass
    return out


def disc(q):
    """Where the next disc stands: the packs not yet burned, oldest first, and those of them that fit
    one disc beside the manifest. full: the packs waiting no longer all fit, so the first are a disc."""
    home = os.path.join(q, "archive", "packs")
    names = sorted(f for f in (os.listdir(home) if os.path.isdir(home) else []) if f.startswith("PACK-") and f.endswith(".tar.xz"))
    done = burned_rows(q)
    size = {f: os.path.getsize(os.path.join(home, f)) for f in names}
    # Every disc carries every file that is not a pack: the manifest, the documentation, the script.
    room = disc_bytes(q) - sum(os.path.getsize(os.path.join(home, f)) for f in (os.listdir(home) if os.path.isdir(home) else [])
                               if not f.startswith("PACK-") and os.path.isfile(os.path.join(home, f)))
    waiting = [f for f in names if f not in done]
    take, total = [], 0
    for f in waiting:
        if total + size[f] > room:
            break
        take.append(f)
        total += size[f]
    return {"disc_bytes": disc_bytes(q), "room": room, "waiting": waiting, "waiting_bytes": sum(size[f] for f in waiting),
            "take": take, "take_bytes": total, "full": len(take) < len(waiting),
            "burned": [f for f in names if f in done], "burned_bytes": sum(size[f] for f in names if f in done)}


def disc_words(q):
    d = disc(q)
    print("%d packs not yet burned, %.1f GB; a disc holds %.1f GB of them beside the manifest; %d packs burned and still here, %.1f GB" % (
        len(d["waiting"]), d["waiting_bytes"] / 1e9, d["room"] / 1e9, len(d["burned"]), d["burned_bytes"] / 1e9))
    if d["full"] and d["take"]:
        print("A DISC IS FULL: burn %s to %s (%d packs, %.1f GB) and every other file in the folder (the manifest, README.txt, DATA.txt, retrieve.py ...), from %s" % (
            d["take"][0][:8], d["take"][-1][:8], len(d["take"]), d["take_bytes"] / 1e9, os.path.join(q, "archive", "packs")))
        print("then say so: python3 -I tools/fleet-archive.py %s burned %s %s LABEL" % (q, d["take"][0][:8], d["take"][-1][:8]))
    elif d["full"]:
        print("the next pack, %s, is larger than a disc by itself: raise disc_gb (tools/fleet-tune.py QUEUE disc_gb 46 for a 50 GB disc)" % d["waiting"][0])
    else:
        print("not yet a disc: %.1f GB more before one is full" % ((d["room"] - d["waiting_bytes"]) / 1e9))


# ---- what was played, a pack at a time --------------------------------------------------------

GAME = re.compile(rb"^seed \S+ on \S+: trial team \d+, over", re.M)
METER = re.compile(rb"^brain_census: trial .*meter: (\d+) seat-ticks, (\d+) thinks, (\d+) moves", re.M)
KINDS = (("w", "weight trial"), ("e", "read on"), ("h", "held-out read"), ("f", "family read"), ("j", "net judge"))
COUNT_FIELDS = ("logs", "games", "seat_ticks", "thinks", "moves", "copies")


def is_game_log(path):
    b = path.rsplit("/", 1)[-1]
    return b.startswith("g-") and b.endswith(".log")


def count_kind(path):
    """The kind of read a path's job is, in treadcore-count.py's words."""
    parts = path.replace(os.sep, "/").split("/")
    job = parts[1] if parts[0] == "results" and len(parts) > 1 else parts[0]
    if job.startswith("pv") and job[2:3].isdigit():
        return "proof read"
    if job.startswith("rt") and job[2:3].isdigit():
        return "yardstick read"
    if job.startswith("bridge-"):
        return "bridge census"
    for letter, word in KINDS:
        if job[:1] == letter and job[1:2].isdigit():
            return word
    return "other"


def count_log(data):
    """(games, seat-ticks, thinks, moves) of one game log's bytes, as treadcore-count.py reads a log."""
    t = [len(GAME.findall(data)), 0, 0, 0]
    for m in METER.finditer(data):
        t[1] += int(m.group(1))
        t[2] += int(m.group(2))
        t[3] += int(m.group(3))
    return t


def counts_rows(q):
    """{pack: {kind: [logs, games, seat-ticks, thinks, moves, copies]}} of COUNTS.tsv."""
    out = {}
    try:
        for l in open(os.path.join(q, "archive", "packs", "COUNTS.tsv")):
            c = l.rstrip("\n").split("\t")
            if len(c) == 8 and c[2].isdigit():
                out.setdefault(c[0], {})[c[1]] = [int(x) for x in c[2:8]]
    except OSError:
        pass
    return out


def write_counts(q, pack, tally):
    """A pack's rows, a kind each; a pack with no game log gets one row of zeros, so it is known counted."""
    p = os.path.join(q, "archive", "packs", "COUNTS.tsv")
    new = not os.path.exists(p)
    with open(p, "a") as f:
        if new:
            f.write("pack\tkind\t%s\n" % "\t".join(COUNT_FIELDS))
        for kind in sorted(tally) or ["other"]:
            f.write("%s\t%s\t%s\n" % (pack, kind, "\t".join(str(x) for x in tally.get(kind, [0] * 6))))


def read_pack(path):
    """Every game log of one pack, in the pack's order: (16 bytes of its sha256, its kind, its count)."""
    out = []
    with tarfile.open(path, "r:xz") as tar:
        for m in tar:
            if m.isfile() and is_game_log(m.name):
                data = tar.extractfile(m).read()
                out.append((hashlib.sha256(data).digest()[:16], count_kind(m.name), count_log(data)))
    return out


def counts(q, workers=4):
    """The rows of every pack that has none, read back from the pack. A log is play once: bytes an earlier
    log had, in this pack or one before it, are a copy. The packs are read several at a time (unpacking is
    the whole cost, and a pack unpacks on one core); they are counted in the order they were made."""
    import concurrent.futures
    home = os.path.join(q, "archive", "packs")
    have = counts_rows(q)
    # The packs in the order they were made, and the digests of the game logs in each (16 bytes are enough to tell two logs apart).
    by, order = {}, []
    mp = os.path.join(home, "MANIFEST.tsv")
    for l in open(mp, errors="replace") if os.path.exists(mp) else []:
        c = l.rstrip("\n").split("\t", 3)
        if len(c) == 4 and len(c[1]) == 64 and is_game_log(c[3]):
            if c[0] not in by:
                by[c[0]] = []
                order.append(c[0])
            by[c[0]].append(bytes.fromhex(c[1])[:16])
    todo = [p for p in order if p not in have and os.path.exists(os.path.join(home, p))]
    seen, did = set(), 0
    t0 = time.time()
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, min(workers, len(todo) or 1))) as pool:
        reading = {p: pool.submit(read_pack, os.path.join(home, p)) for p in todo}
        for pack in order:
            if pack not in reading:
                seen.update(by[pack])
                continue
            tally = {}
            for digest, kind, g in reading.pop(pack).result():
                t = tally.setdefault(kind, [0] * 6)
                if digest in seen:
                    t[5] += 1
                    continue
                seen.add(digest)
                t[0] += 1
                for i in range(4):
                    t[1 + i] += g[i]
            write_counts(q, pack, tally)
            did += 1
            print("%s: %d logs, %d games%s" % (pack, sum(v[0] for v in tally.values()), sum(v[1] for v in tally.values()),
                  ", %d copies not counted" % sum(v[5] for v in tally.values()) if any(v[5] for v in tally.values()) else ""), flush=True)
    away = [p for p in order if p not in have and not os.path.exists(os.path.join(home, p))]
    print("%d packs counted in %.0f s; %d had their count already%s" % (did, time.time() - t0, len([p for p in order if p in have]),
          "; %d are not here to be read (%s ...)" % (len(away), away[0]) if away else ""))


KIT = ("README.txt", "DATA.txt", "retrieve.py")


def kit(q, quiet=False):
    """The folder made to stand on its own: the documentation and the script copied in, PACKS.sha256 and
    CONTENTS.txt written. Returns what it did, in words."""
    home = os.path.join(q, "archive", "packs")
    os.makedirs(home, exist_ok=True)
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "archive-kit")
    copied = []
    for name in KIT:
        a, b = os.path.join(src, name), os.path.join(home, name)
        if not os.path.exists(a):
            sys.exit("tools/archive-kit/%s is missing: the kit is not whole" % name)
        if not os.path.exists(b) or open(a, "rb").read() != open(b, "rb").read():
            shutil.copyfile(a, b + ".part")
            os.replace(b + ".part", b)
            copied.append(name)
    names = sorted(f for f in os.listdir(home) if f.startswith("PACK-") and f.endswith(".tar.xz"))
    # A pack is hashed once: it never changes after it is written.
    sp = os.path.join(home, "PACKS.sha256")
    have = {}
    try:
        for l in open(sp):
            c = l.split()
            if len(c) == 2 and len(c[0]) == 64:
                have[c[1]] = c[0]
    except OSError:
        pass
    hashed = 0
    for f in names:
        if f in have:
            continue
        h = hashlib.sha256()
        with open(os.path.join(home, f), "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        have[f] = h.hexdigest()
        hashed += 1
    with open(sp + ".part", "w") as fh:
        fh.writelines("%s  %s\n" % (have[f], f) for f in names)
    os.replace(sp + ".part", sp)
    # A line a pack, from the manifest: files, bytes unpacked, jobs, and the days of its reads.
    by = {}
    mp = os.path.join(home, "MANIFEST.tsv")
    if os.path.exists(mp):
        for l in open(mp, errors="replace"):
            c = l.rstrip("\n").split("\t", 3)
            if len(c) != 4 or not c[2].isdigit():
                continue
            e = by.setdefault(c[0], [0, 0, set(), "9", "0"])
            e[0] += 1
            e[1] += int(c[2])
            parts = c[3].split("/")
            e[2].add(parts[1] if parts[0] == "results" and len(parts) > 1 else parts[0])
            day = parts[-2][:8] if len(parts) > 2 and len(parts[-2]) == 15 and parts[-2][:8].isdigit() else ""
            if day:
                e[3], e[4] = min(e[3], day), max(e[4], day)
    done = burned_rows(q)
    lines = ["THE PACKS OF THIS ARCHIVE, written %s. A line a pack; DATA.txt says what each column is.\n" % time.strftime("%d %B %Y").lstrip("0"),
             "%-16s %10s %9s %12s %7s  %-21s %s\n" % ("pack", "on disc", "files", "unpacked", "jobs", "reads of", "disc")]
    for f in names:
        n, b, jobs, d0, d1 = by.get(f, [0, 0, set(), "9", "0"])
        days = "%s-%s-%s to %s-%s-%s" % (d0[:4], d0[4:6], d0[6:8], d1[:4], d1[4:6], d1[6:8]) if d1 != "0" else "-"
        lines.append("%-16s %7.1f MB %9d %9.1f MB %7d  %-21s %s\n" % (f, os.path.getsize(os.path.join(home, f)) / 1e6, n, b / 1e6, len(jobs), days,
                                                                     (done[f][3] or "burned " + done[f][2]) if f in done else "not yet burned"))
    tot = [sum(os.path.getsize(os.path.join(home, f)) for f in names), sum(v[0] for v in by.values()), sum(v[1] for v in by.values())]
    lines.append("\n%d packs, %.1f GB on disc; %d files, %.1f GB unpacked.\n" % (len(names), tot[0] / 1e9, tot[1], tot[2] / 1e9))
    cp = os.path.join(home, "CONTENTS.txt")
    with open(cp + ".part", "w") as fh:
        fh.writelines(lines)
    os.replace(cp + ".part", cp)
    said = "the archive folder stands on its own: %s; %d packs listed, %d hashed now; %s" % (
        ("copied " + ", ".join(copied)) if copied else "its documentation is current", len(names), hashed, home)
    if not quiet:
        print(said)
    return said


def mark_burned(q, first, last=None, label=""):
    """The packs FIRST to LAST are on a disc: a row each in BURNED.tsv, with the pack's sha256 read now."""
    home = os.path.join(q, "archive", "packs")
    norm = lambda x: (x if x.endswith(".tar.xz") else x + ".tar.xz")
    first, last = norm(first), norm(last or first)
    names = sorted(f for f in os.listdir(home) if f.startswith("PACK-") and f.endswith(".tar.xz"))
    if first not in names or last not in names or last < first:
        sys.exit("no such packs in %s: %s to %s" % (home, first, last))
    done = burned_rows(q)
    rows = []
    for f in names:
        if not first <= f <= last or f in done:
            continue
        h = hashlib.sha256()
        with open(os.path.join(home, f), "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        rows.append("%s\t%s\t%d\t%s\t%s\n" % (f, h.hexdigest(), os.path.getsize(os.path.join(home, f)), time.strftime("%Y-%m-%d"), label))
    with open(os.path.join(home, "BURNED.tsv"), "a") as fh:
        fh.writelines(rows)
    kit(q, quiet=True)   # CONTENTS.txt says which disc each pack is on
    print("%d packs marked burned%s; nothing was removed. The disc can be checked alone: shasum -a 256 -c PACKS.sha256" % (
        len(rows), (" on " + label) if label else ""))


def walk_raw(q):
    for top in RAW:
        base = os.path.join(q, top)
        for root, dirs, files in os.walk(base):
            dirs.sort()
            for fn in sorted(files):
                yield os.path.relpath(os.path.join(root, fn), q)
    for fn in LOOSE:
        if os.path.exists(os.path.join(q, fn)):
            yield fn


def manifest(q):
    p = os.path.join(q, "archive", "packs", "MANIFEST.tsv")
    out = {}
    if os.path.exists(p):
        for l in open(p):
            pack, digest, size, rel = l.rstrip("\n").split("\t", 3)
            out[rel] = (pack, digest, int(size))
    return p, out


def xz_writer(path):
    """A file to write a pack's .xz through: the system's xz on every core when it is here, else
    Python's lzma. ON EVERY CORE (23 December): Python's lzma is one core, about 120 KB/s of pack on
    the Mac, so a disc's 4.5 GB was ten hours; xz -T0 is the same format at the same preset, written
    in blocks that any xz, Python's lzma and retrieve.py read."""
    exe = shutil.which("xz") or next((x for x in ("/opt/homebrew/bin/xz", "/usr/local/bin/xz", "/usr/bin/xz") if os.access(x, os.X_OK)), None)
    if not exe:
        return lzma.open(path, "wb", preset=6), None
    out = open(path, "wb")
    p = subprocess.Popen([exe, "-6", "-T0", "-c"], stdin=subprocess.PIPE, stdout=out)
    return p.stdin, (p, out)


def xz_close(xz, proc, path):
    """Close what xz_writer gave; a pack xz did not finish is an error, never a pack."""
    xz.close()
    if proc:
        rc = proc[0].wait()
        proc[1].close()
        if rc:
            sys.exit("xz stopped with %d writing %s: the pack was not kept" % (rc, path))


def pack(q, disc="bd25", limit_files=None):
    """What has changed since the last pack, into new packs that each fit one disc. Compressed
    size is unknown until written, so a pack closes at the disc's size of compressed output as
    counted by a writer in the middle; the check after it is a person's `verify`."""
    home = os.path.join(q, "archive", "packs")
    os.makedirs(home, exist_ok=True)
    mpath, have = manifest(q)
    todo = []
    for rel in walk_raw(q):
        p = os.path.join(q, rel)
        try:
            st = os.stat(p)
        except OSError:
            continue
        known = have.get(rel)
        # Same size and older than the pack holding it: a finished job's files do not change.
        if known and known[2] == st.st_size:
            continue
        todo.append(rel)
    if limit_files:
        todo = todo[:limit_files]
    if not todo:
        print("nothing new to pack")
        return
    n = next_pack_number(q)
    limit, i, raw = DISC_BYTES[disc], 0, 0
    t0 = time.time()
    while i < len(todo):
        name = "PACK-%03d.tar.xz" % n
        path = os.path.join(home, name)
        tmp = path + ".part"
        rows = []
        xz, proc = xz_writer(tmp)
        with tarfile.open(fileobj=xz, mode="w|") as tar:
            while i < len(todo) and os.path.getsize(tmp) < limit * 0.95:
                rel = todo[i]
                i += 1
                p = os.path.join(q, rel)
                # Read once, so that what is hashed is what is packed: the keeper may rewrite
                # plan/state.json between a look and a copy.
                try:
                    ti = tar.gettarinfo(p, arcname=rel)
                    with open(p, "rb") as f:
                        data = f.read()
                except OSError:
                    continue
                ti.size = size = len(data)
                digest = hashlib.sha256(data).hexdigest()
                tar.addfile(ti, io.BytesIO(data))
                rows.append("%s\t%s\t%d\t%s\n" % (name, digest, size, rel))
                raw += size
        xz_close(xz, proc, tmp)
        os.replace(tmp, path)
        with open(mpath, "a") as m:
            m.writelines(rows)
        print("%s: %d files, %.0f MB on disc" % (name, len(rows), os.path.getsize(path) / 1e6))
        n += 1
    print("%.0f MB of raw record in %.0f s" % (raw / 1e6, time.time() - t0))


def verify(q):
    """Every file of every pack, read back from the pack and hashed against the manifest."""
    home = os.path.join(q, "archive", "packs")
    _, have = manifest(q)
    by = {}
    for rel, (pk, digest, size) in have.items():
        by.setdefault(pk, {})[rel] = digest
    bad = 0
    done = burned_rows(q)
    for pk in sorted(by):
        seen = 0
        if pk in done and not os.path.exists(os.path.join(home, pk)):
            print("%s: on its disc (%s), not on the Mac: not read" % (pk, done[pk][3] or "burned " + done[pk][2]))
            continue
        with tarfile.open(os.path.join(home, pk), "r:xz") as tar:
            for m in tar:
                if not m.isfile() or m.name not in by[pk]:
                    continue
                h = hashlib.sha256()
                f = tar.extractfile(m)
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b)
                seen += 1
                if h.hexdigest() != by[pk][m.name]:
                    bad += 1
                    print("BAD %s %s" % (pk, m.name))
        print("%s: %d files read back" % (pk, seen))
    print("%d files differ" % bad)
    sys.exit(1 if bad else 0)


def listing(q):
    rows = load(os.path.join(q, "archive", "generations.json"), []) or []
    for r in rows:
        print("%-6s %-16s %-14s %-14s %s" % (r["run"], (r.get("asked") or "")[:16], r.get("candidate", "")[:14], r.get("status"), (r.get("changed") or [""])[0][:44]))
    home = os.path.join(q, "archive", "packs")
    if os.path.isdir(home):
        for f in sorted(os.listdir(home)):
            print("%s %.1f MB" % (f, os.path.getsize(os.path.join(home, f)) / 1e6))


def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    q, cmd = os.path.abspath(a[0]), a[1]
    if cmd == "snapshot":
        snapshot(q)
    elif cmd == "pack":
        pack(q, a[2] if len(a) > 2 else "bd25")
    elif cmd == "verify":
        verify(q)
    elif cmd == "list":
        listing(q)
    elif cmd == "disc":
        disc_words(q)
    elif cmd == "kit":
        kit(q)
    elif cmd == "counts":
        counts(q)
    elif cmd == "offload" and len(a) > 2:
        offload(q, a[2], "--do" in a[3:])
    elif cmd == "burned" and len(a) > 2:
        last = a[3] if len(a) > 3 and a[3].startswith("PACK-") else None
        mark_burned(q, a[2], last, " ".join(a[(4 if last else 3):]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
