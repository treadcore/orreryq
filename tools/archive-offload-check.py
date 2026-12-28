#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""archive-offload-check.py -- a burned pack leaves the Mac only against a disc read whole.

    python3 -I tools/archive-offload-check.py

A made-up archive of four packs, three marked burned, and a made-up disc: one pack whole, one of the
right size and the wrong bytes, one never marked burned. fleet-archive.py's `offload` is asked without
and with --do, and the numbering of the next pack is read with no burned pack left on the Mac.
"""
import contextlib
import hashlib
import importlib.util
import io
import os
import shutil
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fleet_archive_under_test", os.path.join(here, "fleet-archive.py"))
fa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fa)

q = tempfile.mkdtemp(prefix="archive-offload-check-")
home, disc = os.path.join(q, "archive", "packs"), os.path.join(q, "disc")
os.makedirs(home)
os.makedirs(disc)
rows = []
for n, data in ((1, b"a" * 1000), (2, b"b" * 2000), (3, b"c" * 3000), (4, b"d" * 10)):
    name = "PACK-%03d.tar.xz" % n
    with open(os.path.join(home, name), "wb") as f:
        f.write(data)
    if n < 4:
        rows.append("%s\t%s\t%d\t2026-12-23\tdisc one\n" % (name, hashlib.sha256(data).hexdigest(), len(data)))
with open(os.path.join(home, "BURNED.tsv"), "w") as f:
    f.writelines(rows)
shutil.copy(os.path.join(home, "PACK-001.tar.xz"), disc)        # whole
with open(os.path.join(disc, "PACK-002.tar.xz"), "wb") as f:    # the size, not the bytes
    f.write(b"x" * 2000)
with open(os.path.join(disc, "PACK-004.tar.xz"), "wb") as f:    # on the disc, never marked burned
    f.write(b"d" * 10)

claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


said = io.StringIO()
with contextlib.redirect_stdout(said):
    got = fa.offload(q, disc, False)
claim("without --do: the one pack the disc holds whole is listed, and nothing is removed", got == ["PACK-001.tar.xz"] and len(os.listdir(home)) == 5)
with contextlib.redirect_stdout(said):
    fa.offload(q, disc, True)
left = sorted(f for f in os.listdir(home) if f.startswith("PACK-"))
claim("with --do the pack read whole is gone from the Mac", "PACK-001.tar.xz" not in left)
claim("a pack whose disc copy hashes wrong, one not on the disc and one never marked burned all stay", left == ["PACK-002.tar.xz", "PACK-003.tar.xz", "PACK-004.tar.xz"])
claim("it says the bad copy was kept", "does not hash" in said.getvalue())
for f in left:
    os.remove(os.path.join(home, f))
claim("the next pack is numbered past every burned pack, though none is on the Mac", fa.next_pack_number(q) == 4)
try:
    with contextlib.redirect_stdout(said):
        fa.offload(q, home, True)
    claim("the Mac's own folder is refused as a disc", False)
except SystemExit:
    claim("the Mac's own folder is refused as a disc", True)

shutil.rmtree(q, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
