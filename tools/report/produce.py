#!/usr/bin/env python3
"""produce.py VERB NAME | queue -- every lab report made into its YouTube video, one at a time, and recorded.

Paul, 7 December 2026: "Apply the rules of YouTube video ... of all the lab reports. Where each lab report can be auto
read when clicking the read aloud and scroll button. Also make the scrolling videos, one for every lab report ... Do
this for each project report, one at a time." The rules are docs/film-directive.md; this file runs them in order, for
one report or for the whole catalog (docs/series/catalog.json), and writes what happened to docs/series/produced.json.

    produce.py page NAME      the report's page, from its line in tools/report/all.sh (or the defaults)
    produce.py lines NAME     what the voice will say, block by block: output/youtube/NAME/NAME-lines.txt
    produce.py film NAME      the read-along (teleprompt.py), heard back (voice run hear) and looked over (check.py,
                              with a contact sheet), each step's answer kept in the ledger
    produce.py all NAME       page, lines, film
    produce.py ready NAME..   the form is finished and read: the queue may film it
    produce.py queue [N] [--wait]   the catalog in order: every report whose form is in it, marked ready, and whose
                              film is not made yet, one at a time, at most N; --wait keeps watching for the next;
                              safe to stop and start again
    produce.py status         how far the catalog has come

A report outside orrery (treadcore, copal, Parliament Chess) is built into its own repository's site the same way, by
build.py with its project's bar; its read-along goes to output/youtube/NAME/ here, as orrery's do.
"""
import fcntl
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.dirname(ROOT)
CATALOG = os.path.join(ROOT, "docs", "series", "catalog.json")
LEDGER = os.path.join(ROOT, "docs", "series", "produced.json")
OUT = os.path.join(os.environ.get("ORRERY_OUTPUT", os.path.join(ROOT, "output")), "youtube")
PY = "python3"


def catalog():
    return json.load(open(CATALOG))


def entry(name):
    for c in catalog():
        if c["name"] == name:
            return c
    raise SystemExit("produce: %s is not in docs/series/catalog.json" % name)


def ledger():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}


def record(name, **kw):
    with open(LEDGER + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        led = ledger()
        led.setdefault(name, {}).update(kw)
        json.dump(led, open(LEDGER, "w"), indent=1, sort_keys=True)


def md_of(c):
    return os.path.join(CODE, c["path"])


def html_of(c):
    """The page: beside its Markdown, named for its folder (catalog.json's "page"), on its repository's site."""
    return os.path.join(CODE, c["page"])


def all_sh_line(name):
    for l in open(os.path.join(HERE, "all.sh")):
        if l.startswith(name + "|"):
            parts = l.rstrip("\n").split("|")
            return parts[1], parts[2]
    return "", ""


BRAND = {"orrery": ("Orreryq", "index.html"), "treadcore": ("treadcore", "../index.html"),
         "copal": ("Copal", "index.html"), "chess": ("Parliament Chess", "index.html")}


def page(c):
    md, out = md_of(c), html_of(c)
    short, eyebrow = all_sh_line(c["name"]) if c["repo"] == "orrery" else ("", "")
    if not eyebrow:
        eyebrow = {"orrery": "Orreryq · lab report", "treadcore": "treadcore · lab report", "copal": "Copal · lab report",
                   "chess": "Parliament Chess · lab report"}[c["repo"]]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    env = dict(os.environ, REPORT_BRAND=BRAND[c["repo"]][0], REPORT_HOME=BRAND[c["repo"]][1])
    r = subprocess.run([PY, os.path.join(HERE, "build.py"), md, out, short, eyebrow], capture_output=True, text=True, env=env)
    if r.returncode:
        raise SystemExit("produce: build.py: %s" % r.stderr[-500:])
    record(c["name"], page=out.replace(CODE + "/", ""), page_built=time.strftime("%Y-%m-%d %H:%M"))
    return out


def lines(c):
    out = os.path.join(OUT, c["name"])
    os.makedirs(out, exist_ok=True)
    r = subprocess.run([PY, "-I", os.path.join(HERE, "teleprompt.py"), html_of(c), "--lines"], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("produce: teleprompt --lines: %s" % (r.stderr or r.stdout)[-600:])
    path = os.path.join(out, c["name"] + "-lines.txt")
    open(path, "w").write(r.stdout)
    m = re.search(r"(\d+) blocks, (\d+) spoken, (\d+) words to say", r.stdout)
    rec = {"blocks": int(m.group(1)), "spoken": int(m.group(2)), "words": int(m.group(3))} if m else {}
    rec["films"] = r.stdout.count("\nFILM ")
    record(c["name"], lines=rec)
    return path, rec


def film(c):
    out_dir = os.path.join(OUT, c["name"])
    os.makedirs(out_dir, exist_ok=True)
    mp4 = os.path.join(out_dir, c["name"] + "-read-along.mp4")
    t0 = time.time()
    # The batch is a hundred films: x264's "medium" encodes about four times faster than "veryslow" for a file a
    # little larger (TELEPROMPT_PRESET; a single film made by hand keeps veryslow).
    env = dict(os.environ, TELEPROMPT_PRESET=os.environ.get("TELEPROMPT_PRESET", "medium"))
    r = subprocess.run([PY, "-I", os.path.join(HERE, "teleprompt.py"), html_of(c), mp4], capture_output=True, text=True, env=env)
    if r.returncode:
        record(c["name"], film_error=(r.stderr or r.stdout)[-800:], film_tried=time.strftime("%Y-%m-%d %H:%M"))
        raise SystemExit("produce: teleprompt: %s" % (r.stderr or r.stdout)[-800:])
    said = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout.strip() or 0)
    rec = {"path": mp4.replace(ROOT + "/", ""), "seconds": round(dur, 1), "mb": round(os.path.getsize(mp4) / 1e6, 1),
           "made": time.strftime("%Y-%m-%d %H:%M"), "render_s": round(time.time() - t0), "said": said}
    record(c["name"], film=rec, film_error=None)
    wav = os.path.splitext(mp4)[0] + ".narration.wav"
    h = subprocess.run([os.path.join(ROOT, "tools", "voice", "run"), "hear", wav], capture_output=True, text=True)
    heard = (h.stdout or "").strip()
    m = re.search(r"([\d.]+)% of words wrong overall; (\d+) lines over", heard)
    record(c["name"], hear={"wrong_pct": float(m.group(1)) if m else None, "lines_over": int(m.group(2)) if m else None,
                            "text": heard[:1500]})
    sheet = os.path.join(out_dir, c["name"] + "-sheet.png")
    k = subprocess.run([PY, "-I", os.path.join(HERE, "check.py"), "film", mp4, "--sheet", sheet], capture_output=True, text=True)
    record(c["name"], check={"ok": k.returncode == 0, "text": (k.stdout + k.stderr).strip()[-1200:], "sheet": sheet.replace(ROOT + "/", "")})
    return rec


def formed(c):
    md = md_of(c)
    t = open(md).read() if os.path.exists(md) else ""
    return ("<!-- form:passes -->" in t and "<!-- form:front -->" in t) or (c["name"] == "everything-read")


def queue(limit):
    lock = open(os.path.join(OUT, ".produce.lock"), "w") if os.path.isdir(OUT) else None
    if lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise SystemExit("produce: a queue is already running")
    made = 0
    while limit is None or made < limit:
        led = ledger()
        todo = [c for c in catalog() if formed(c) and led.get(c["name"], {}).get("ready") and not (led.get(c["name"], {}).get("film"))
                and not led.get(c["name"], {}).get("film_error") and not led.get(c["name"], {}).get("hold")]
        if not todo:
            print("produce: nothing formed is waiting; %s" % time.strftime("%H:%M"), flush=True)
            if "--wait" not in sys.argv:
                return
            time.sleep(120)
            continue
        c = todo[0]
        print("produce: %s (%d words) %s" % (c["name"], c["words"], time.strftime("%H:%M")), flush=True)
        try:
            page(c)
            lines(c)
            rec = film(c)
            print("produce: %s: %s" % (c["name"], rec["said"]), flush=True)
        except SystemExit as e:
            print("produce: %s FAILED: %s" % (c["name"], e), flush=True)
        made += 1


def status():
    led, cat = ledger(), catalog()
    n_form = sum(1 for c in cat if formed(c))
    n_film = sum(1 for c in cat if led.get(c["name"], {}).get("film"))
    secs = sum(led.get(c["name"], {}).get("film", {}).get("seconds", 0) for c in cat)
    print("%d reports; %d in the form; %d read-alongs made (%.1f hours)" % (len(cat), n_form, n_film, secs / 3600))
    for c in cat:
        r = led.get(c["name"], {})
        f = r.get("film") or {}
        print("%-28s %-9s form:%s film:%s hear:%s%s" % (c["name"], c["repo"], "yes" if formed(c) else "-",
              "%d:%02d" % divmod(int(f["seconds"]), 60) if f else "-", (r.get("hear") or {}).get("wrong_pct", "-"),
              "  ERROR" if r.get("film_error") else ""))


def main(a):
    if not a:
        print(__doc__)
        sys.exit(2)
    v = a[0]
    if v == "queue":
        queue(int(a[1]) if len(a) > 1 and a[1].isdigit() else None)
        return
    if v == "status":
        status()
        return
    if v == "ready":            # the form is finished and read: the queue may film it
        for n in a[1:]:
            entry(n)
            record(n, ready=time.strftime("%Y-%m-%d %H:%M"))
        return
    c = entry(a[1])
    if v in ("page", "all"):
        print(page(c))
    if v in ("lines", "all"):
        print(lines(c))
    if v in ("film", "all"):
        print(film(c))


if __name__ == "__main__":
    main(sys.argv[1:])
