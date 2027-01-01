#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Paul Richeson -- part of Orrery.
"""flags-check.py: tools/flags.py's rules, proved on a fake queue. Exits 1 on the first claim false.

Each claim is a flag the live queue held on 24 November, in a queue folder built here with the
files the sweep reads; the sweep is run twice, once without --do (nothing may change) and once with.
"""

import importlib.util
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("flags", os.path.join(HERE, "flags.py"))
flags = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flags)

claims = 0


def claim(ok, what):
    global claims
    claims += 1
    print("%s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        sys.exit(1)


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f)


def queue(beating=True):
    q = tempfile.mkdtemp(prefix="flags-check-")
    now = time.time()
    write(os.path.join(q, "config.json"), {"hosts": [{"name": n} for n in ("boburner", "boburner-cuda", "saskatchewan", "saskatchewan-2", "mac", "macmini")]})
    for host, state in (("boburner", "running"), ("boburner-cuda", "running"), ("saskatchewan", "unreachable"), ("mac", "paused"),
                        ("saskatchewan-2", "delivering")):
        write(os.path.join(q, "lanes", host + ".json"), {"host": host, "state": state})
    # A forty-minute segment: the lane's file is old, and its state is still the answer.
    old = now - 3600
    os.utime(os.path.join(q, "lanes", "boburner-cuda.json"), (old, old))
    write(os.path.join(q, "temps.json"), {"boburner": {"t": now, "cpu": 75.0, "cpu_hot": 85, "cooling": False},
                                          "saskatchewan": {"t": now, "cpu": 84.0, "cpu_hot": 80, "cooling": True}})
    write(os.path.join(q, "plan", "crucible.json"), {"boburner-cuda": {"segments": 1615, "failures": 0}})
    write(os.path.join(q, "plan", "growth.json"), {"sizes": {"warnings": ["mac: the queue holds 33.7 GB, over the 20 GB limit"]}})
    write(os.path.join(q, "plan", "boots.json"), {"health": ["warn", "whitewolf came back different"], "machines": {
        "boburner": {"boot": {"id": "new-boot"}},
        # The same boot read again by a boots.py that reads the list by name: nothing flagged, and the sentence why.
        "macmini": {"boot": {"id": "reader-boot", "changed": [["kernel", "7.0.0-43", "7.0.0-44"]],
                             "explained": ["boot entries 10 -> 11: the list now holds Generic STORAGE DEVICE 9451, removable, and still boots from ubuntu"]}},
        # The same boot, still flagged; and one with nothing flagged but no sentence: neither is closed.
        "mac": {"boot": {"id": "csm-boot", "changed": [["csm", "off", "on"]], "explained": ["the boot list's removable devices: a stick came"]}},
        "saskatchewan": {"boot": {"id": "mute-boot", "changed": [], "explained": []}}}})
    # The hold's power orders: calber (out of the queue here) answered a later packet; boburner's lane was written after its flag.
    write(os.path.join(q, "hearth", "power.json"), {"calber": {"what": "on", "ok": True, "done": now - 60}, "macmini": {"what": "on", "ok": False, "done": now - 60}})
    write(os.path.join(q, "keeper.json"), {"last_plan": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now - 30))})
    write(os.path.join(q, "queue", "1-x-calber-cuda-4048.json"), {"id": "x-calber-cuda-4048", "needs": "host:calber-cuda"})
    open(os.path.join(q, "keeper.beat"), "w").close()
    if not beating:
        os.utime(os.path.join(q, "keeper.beat"), (now - 3600, now - 3600))
    rows = [
        ("host", "host:boburner-cuda:2026-11-17 18", "boburner-cuda cannot be reached", True),
        ("host", "host:nasser:2026-11-18 02", "nasser cannot be reached", True),
        ("host", "host:saskatchewan:2026-11-20 21", "saskatchewan cannot be reached", False),
        ("host", "host:saskatchewan-2:2026-11-18 13", "saskatchewan-2 cannot be reached (it is delivering a job now)", True),
        ("heat", "heat:boburner:2026-11-17 07", "boburner is hot", True),
        ("heat", "heat:saskatchewan:2026-11-23 11", "saskatchewan is hot", False),
        ("heat", "heat:calber:2026-11-17 12", "calber is hot", True),
        ("crucible", "crucible:boburner-cuda:1435", "crucible on boburner-cuda failed three segments", True),
        ("size", "size:mac:the queue:30", "mac: the queue holds 30.1 GB", True),
        ("size", "size:mac:the queue:40", "mac: the queue holds 40.0 GB", False),
        ("size", "size:macmini:~/fleet:20", "macmini: ~/fleet holds 20.0 GB", True),
        ("boot", "boot:boburner:old-boot", "boburner came back different (an older boot; but the record is not quiet now)", False),
        ("boot", "boot:macmini:reader-boot", "macmini came back different: boot entries 10 -> 11 (a card reader, and the record says so)", True),
        ("boot", "boot:mac:csm-boot", "mac came back different: CSM off -> on (a removable device explained beside it does not close that)", False),
        ("boot", "boot:saskatchewan:mute-boot", "saskatchewan came back different (its record holds nothing flagged now, and no sentence why)", False),
        ("power", "power:boburner:2000-01-01T00:00:00", "boburner did not answer its wake packet (its lane runs now)", True),
        ("power", "power:calber:2000-01-01T00:00:00", "calber did not answer its wake packet (a later packet was answered)", True),
        ("power", "power:macmini:2000-01-01T00:00:00", "macmini did not answer its wake packet (and its last packet was not answered either)", False),
        ("power", "power:nasser:2000-01-01T00:00:00", "nasser did not answer its wake packet (out of the queue: for this kind that is the condition, not its end)", False),
        ("watch", "watch:planner:2026-11-18 13", "the watch reads BAD on planner", True),
        ("stranded", "stranded:x-calber-cuda-4048", "x-calber-cuda-4048 waits for calber-cuda", False),
        ("stranded", "stranded:x-gone-1", "x-gone-1 waits", True),
        ("restart", "auto-restart-failed:saskatchewan:1795039343.08", "saskatchewan failed a job after its restart", False),
        ("restart", "auto-restart:boburner:the packages ask for a boot", "boburner still asks for a boot after one", False),
    ]
    want = {}
    for i, (kind, key, text, over) in enumerate(rows):
        fid = "%d-%s" % (1000 + i, kind)
        write(os.path.join(q, "flags", fid + ".json"), {"id": fid, "t": "2026-11-17T00:00:00", "kind": kind, "text": text, "key": key, "ack": None, "progress": False})
        want[fid] = (over, text)
    # One already acknowledged, and one progress record: neither is the sweep's.
    write(os.path.join(q, "flags", "0999-heat.json"), {"id": "0999-heat", "kind": "heat", "key": "heat:x:1", "text": "", "ack": {"t": "x", "by": "paul"}})
    write(os.path.join(q, "flags", "0998-found.json"), {"id": "0998-found", "kind": "found", "key": "found:1", "text": "", "progress": True})
    return q, want


def acks(q):
    out = {}
    for f in os.listdir(os.path.join(q, "flags")):
        j = json.load(open(os.path.join(q, "flags", f)))
        out[j["id"]] = j.get("ack")
    return out


q, want = queue()
before = acks(q)
doc = flags.sweep(q, do=False)
claim(acks(q) == before, "without --do nothing is acknowledged")
claim(os.path.exists(os.path.join(q, "plan", "flags.json")), "the account is written either way (plan/flags.json)")
over = {r["id"] for r in doc["over"]}
for fid, (is_over, text) in want.items():
    claim((fid in over) == is_over, "%s: %s" % ("over" if is_over else "stands", text))
claim(all(r["decide"] for r in doc["standing"]), "every standing flag says what deciding it means")
claim("0999-heat" not in over and "0998-found" not in over, "an acknowledged flag and a progress record are not the sweep's")

flags.sweep(q, do=True)
after = acks(q)
for fid, (is_over, text) in want.items():
    a = after[fid]
    claim(bool(a) == is_over, "after --do, %s %s" % (text, "is acknowledged" if is_over else "is not"))
    if a:
        claim(a["by"].startswith("sweep: "), "its ack says the sweep closed it and why: %r" % a["by"])
claim(after["0999-heat"] == {"t": "x", "by": "paul"}, "a person's ack is left as it was")
ev = open(os.path.join(q, "events.jsonl")).read()
claim('"flags swept"' in ev, "the sweep is in the keeper's events")

# The restart flag's decision made: `auto-restart on` given, and the flag is over.
cfgp = os.path.join(q, "config.json")
cfg = json.load(open(cfgp)); cfg["auto_restart"] = True; write(cfgp, cfg)
doc3 = flags.sweep(q, do=True)
claim(any(r["kind"] == "restart" for r in doc3["over"]), "with auto-restart on again, the restart flag is over")
claim(any(r["text"].startswith("boburner still asks") for r in doc3["standing"]), "but a machine still asking for a boot after one stands: restarts on or off, a person reads its log")
claim(all(r["kind"] in ("stranded", "host", "heat", "size", "restart", "boot", "power") for r in doc3["standing"]), "and nothing else changed its mind: %s" % [r["kind"] for r in doc3["standing"]])

# A quiet record closes an older boot's flag, as before.
bp = os.path.join(q, "plan", "boots.json")
rec = json.load(open(bp)); rec["health"] = ["ok", "nothing back different"]; write(bp, rec)
doc4 = flags.sweep(q, do=True)
claim(any(r["text"].startswith("boburner came back different") for r in doc4["over"]), "once the record reads nothing back different, a flag of an older boot is over")

# boots.py's own rule, which writes the sentence the sweep closes on: the boot list by name.
spec = importlib.util.spec_from_file_location("boots", os.path.join(HERE, "boots.py"))
boots = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boots)
SSD = "; ".join(["SATA SSD"] * 6) + "; HP SSD EX900 1TB; HP SSD EX950 2TB"
READER = "; Generic STORAGE DEVICE 9451 (removable)"
OS = "UEFI OS [\\EFI\\BOOT\\BOOTX64.EFI]; ubuntu [\\EFI\\UBUNTU\\SHIMX64.EFI]"
base = {"firmware": "F15 11/13/2021", "csm": "on", "boot_entry": "ubuntu", "boot_entries": "10", "loaders": OS, "devices": SSD, "disks": "6 x SATA SSD 480GB"}
flagged = lambda ch: [c for c in ch if c[0] in boots.FLAGGED]
ch, said = boots.changes(base, dict(base, boot_entries="11", devices=SSD + READER))
claim(ch == [] and len(said) == 1 and "Generic STORAGE DEVICE 9451 came" in said[0], "a card reader come into the firmware's list is said and is no change: %r" % (said,))
ch, said = boots.changes(dict(base, boot_entries="11", devices=SSD + READER), base)
claim(ch == [] and "went" in said[0], "and gone from it, the same")
ch, said = boots.changes(base, dict(base, boot_entries="9", loaders="ubuntu [\\EFI\\UBUNTU\\SHIMX64.EFI]"))
claim([c[0] for c in flagged(ch)] == ["loaders"], "a loader gone from the list is flagged, by name and not as a count: %r" % (ch,))
ch, said = boots.changes(base, dict(base, boot_entries="9", devices="; ".join(["SATA SSD"] * 5) + "; HP SSD EX900 1TB; HP SSD EX950 2TB", disks="5 x SATA SSD 480GB"))
claim([c[0] for c in flagged(ch)] == ["disks"] and any(c[0] == "devices" for c in ch), "a fixed disk gone is flagged as a disk, and its device entry is shown: %r" % ([c[0] for c in ch],))
ch, said = boots.changes(base, dict(base, csm="off", boot_entries="11", devices=SSD + READER))
claim([c[0] for c in flagged(ch)] == ["csm"] and said, "CSM changed beside a reader: CSM is flagged, the reader said")
old = {k: v for k, v in base.items() if k not in ("loaders", "devices", "disks")}
ch, said = boots.changes(old, dict(base, boot_entries="11", devices=SSD + READER))
claim(ch == [] and said and "inferred" in said[0], "a count-only record against a named one: grown by one, one removable device, same entry booted, is explained and says it is inferred")
ch, said = boots.changes(dict(old, boot_entries="11"), base)
claim([c[0] for c in ch] == ["boot_entries"], "a count-only record whose list SHRANK is flagged as before: what left has no name on record")
ch, said = boots.changes(old, dict(base, boot_entries="12", devices=SSD + READER))
claim([c[0] for c in ch] == ["boot_entries"], "grown by two with one removable device: not explained, flagged")
ch, said = boots.changes(old, dict(old, boot_entries="2"))
claim([c[0] for c in ch] == ["boot_entries"], "two count-only records (an old efibootmgr): the count is all there is, and it is flagged")

# A promotion's values (14 December): closed by the planner's own record of the promotion, and by nothing else.
q3 = tempfile.mkdtemp(prefix="flags-check-")
os.makedirs(os.path.join(q3, "plan"))
write(os.path.join(q3, "config.json"), {"hosts": [{"name": "macmini"}]})
with open(os.path.join(q3, "keeper.beat"), "w") as f:
    f.write("x")
for rid, st in (("r0371", {"status": "self-modified", "confirmed": "2026-12-14T06:00:00", "hosts": {"macmini": "confirmed at d584315"}}),
                ("r0372", {"status": "self-modified", "hosts": {"macmini": "confirmed at 250a025", "onega": "building 3055f51"}}),
                ("r0373", {"status": "self-modified", "hosts": {"macmini": "confirmed at 3055f51", "onega": "differs at 3055f51: beta"}})):
    write(os.path.join(q3, "plan", "runs", rid, "state.json"), st)
for i, rid in enumerate(("r0371", "r0372", "r0373", "r0399")):
    write(os.path.join(q3, "flags", "%d-propagated.json" % i), {"id": "%d-propagated" % i, "t": "2026-12-13T12:46:52", "kind": "propagated",
          "text": "promotion %s: not every machine has its values" % rid, "key": "propagation:%s:on the line at d584315; values confirmed on 2 of 11 machines" % rid,
          "ack": None, "progress": False})
doc3 = flags.sweep(q3, do=True)
over3 = {r["id"]: r["why"] for r in doc3["over"]}
stand3 = {r["id"]: r["decide"] for r in doc3["standing"]}
claim("0-propagated" in over3 and "confirmed" in over3["0-propagated"], "a promotion the planner has confirmed: its flag is over, and says when")
claim("1-propagated" in over3, "a promotion with a machine still building and none at fault: over")
claim("2-propagated" in stand3 and "onega" in stand3["2-propagated"], "a promotion with a machine that differs stands, and names the machine")
claim("3-propagated" in stand3, "a promotion with no record stands")

# The push flag of 30 December: raised 79 seconds after the Mac's boot, and every check since said ok.
q4, _ = queue()
for f in os.listdir(os.path.join(q4, "flags")):
    os.remove(os.path.join(q4, "flags", f))
for n, t in enumerate(("2026-12-30T07:43:57", "2026-12-31T19:00:00")):
    write(os.path.join(q4, "flags", "%d-push.json" % n), {"id": "%d-push" % n, "t": t, "kind": "push", "key": "push:%s" % t[:10], "ack": None,
          "text": "no push permission to ssh://git@ssh.github.com:443/treadcore/treadcore.git main: and the repository exists."})
write(os.path.join(q4, "plan", "push.json"), {"ok": True, "detail": "ok", "checked": "2026-12-31T18:20:15"})
doc4 = flags.sweep(q4, do=True)
claim([r["id"] for r in doc4["over"]] == ["0-push"] and "2026-12-31T18:20:15" in doc4["over"][0]["why"], "a push flag is over when a later check could push, and says which")
claim([r["id"] for r in doc4["standing"]] == ["1-push"], "a push flag raised after the last good check stands")
write(os.path.join(q4, "plan", "push.json"), {"ok": False, "detail": "ssh: Could not resolve hostname ssh.github.com", "checked": "2026-12-31T19:05:00"})
doc4 = flags.sweep(q4, do=True)
claim(len(doc4["standing"]) == 1 and "Could not resolve hostname" in doc4["standing"][0]["decide"], "while the check fails it stands, with the check's own cause")

q2, want2 = queue(beating=False)
doc2 = flags.sweep(q2, do=True)
claim(not doc2["over"] and not any(acks(q2)[f] for f in want2), "with the keeper's heartbeat an hour old, the sweep closes nothing")

print("%d claims, all true" % claims)
