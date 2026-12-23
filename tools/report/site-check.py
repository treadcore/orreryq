#!/usr/bin/env python3
"""site-check.py -- what orreryq.com's front must be, checked: a claim a line, PASSED or FAILED.

  python3 tools/report/site-check.py

all.sh runs it after collect.py (which runs front.py). It reads the pages front.py wrote and the catalog, and
fails on: a dead local link on any page of the front (index.html, docs/about.html, docs/reports.html,
docs/series.html, docs/projects/*.html); a GitHub link into Copal, treadcore or Parliament Chess that names a
file their origin/main does not hold and is not on a branch origin has; a report without a snippet, a topic or a
project; a snippet over 25 words; an orrery lab report with a page that is not in the catalog; a project or a
topic with no way in from the landing page. A Now strip older than two days is said, and does not fail: the
strip is only as fresh as the last push.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DOCS = os.path.join(ROOT, "docs")
CODE = os.path.dirname(ROOT)
REPOS = {"copallinux/copal": "copal", "treadcore/treadcore": "treadcore", "vonglurt/parliamentchess": "chess"}

failed = 0
claims = 0


def claim(ok, what, detail=""):
    global failed, claims
    claims += 1
    if not ok:
        failed += 1
    print("%s  %s%s" % ("ok  " if ok else "FAIL", what, ("\n      " + detail) if detail and not ok else ""))


def links(page):
    s = open(page).read()
    return [h for h in re.findall(r'(?:href|src)="([^"]+)"', s)]


pages = [os.path.join(ROOT, "index.html"), os.path.join(DOCS, "about.html"), os.path.join(DOCS, "reports.html"),
         os.path.join(DOCS, "series.html")] + sorted(glob.glob(os.path.join(DOCS, "projects", "*.html")))

# 1. Every local link on the front resolves.
dead = []
gh = set()
for p in pages:
    for h in links(p):
        if h.startswith(("mailto:", "data:", "javascript:")):
            continue
        if h.startswith("http"):
            m = re.match(r"https://github\.com/([^/]+/[^/]+)/blob/([^/]+)/(.+)$", h)
            if m and m.group(1) in REPOS:
                gh.add((m.group(1), m.group(2), m.group(3)))
            continue
        path = h.split("#")[0].split("?")[0]
        if not path:
            continue
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), path))):
            dead.append("%s -> %s" % (os.path.relpath(p, ROOT), h))
claim(not dead, "every local link on %d pages resolves" % len(pages), "; ".join(dead[:8]) + (" (+%d)" % (len(dead) - 8) if len(dead) > 8 else ""))

# 2. Every GitHub link into the other projects names a file on a branch that exists.
bad = []
for repo, branch, rel in sorted(gh):
    d = os.path.join(CODE, REPOS[repo])
    ok = subprocess.run(["git", "-C", d, "cat-file", "-e", "origin/%s:%s" % (branch, rel)], capture_output=True).returncode == 0
    if ok and branch != "main":
        ok = bool(subprocess.run(["git", "-C", d, "ls-remote", "--heads", "origin", branch], capture_output=True, text=True).stdout.strip())
    if not ok:
        bad.append("%s %s:%s" % (repo, branch, rel))
claim(not bad, "every GitHub link into Copal, treadcore and Parliament Chess names a file a live branch holds (%d links)" % len(gh), "; ".join(bad[:6]) + (" (+%d)" % (len(bad) - 6) if len(bad) > 6 else ""))

# 3. The catalog: every report whole.
cat = json.load(open(os.path.join(DOCS, "catalog.json")))
reps = cat["reports"]
claim(len(reps) > 0, "the catalog lists reports (%d)" % len(reps))
miss = [c["repo"] + ":" + c["key"] for c in reps if not c.get("snippet") or not c.get("topic") or not c.get("project")]
claim(not miss, "every report has a snippet, a topic and a project", ", ".join(miss[:10]))
long = ["%s:%s (%d)" % (c["repo"], c["key"], len(c["snippet"].split())) for c in reps if len(c.get("snippet", "").split()) > 25]
claim(not long, "every snippet is 25 words or fewer", ", ".join(long[:10]))
unhand = [c["repo"] + ":" + c["key"] for c in reps if not c.get("hand")]
claim(not unhand, "every snippet is written by hand in tools/report/snippets.json, none taken from a title", ", ".join(unhand[:10]))
have = {c["key"] for c in reps if c["repo"] == "orrery"}
pagesd = {os.path.basename(m)[:-len("-lab-report.md")] for m in glob.glob(os.path.join(DOCS, "*-lab-report.md"))
          if os.path.exists(m[:-3] + ".html")}
claim(pagesd <= have, "every orrery lab report with a page is in the catalog (%d)" % len(pagesd), ", ".join(sorted(pagesd - have)))
keys = [(c["repo"], c["href"]) for c in reps]
claim(len(keys) == len(set(keys)), "no report is listed twice", ", ".join(sorted({"%s %s" % k for k in keys if keys.count(k) > 1})[:6]))

# 4. The landing page: short, and a way in to every project and topic.
land = open(os.path.join(ROOT, "index.html")).read()
text = re.sub(r"<(script|style)[\s\S]*?</\1>", "", land)
text = re.sub(r"<[^>]+>", " ", text)
sys.path.insert(0, HERE)
import front as sitepy  # noqa: E402  (tools/report/front.py)
projects = [p[0] for p in sitepy.PROJECTS]
claim(all('href="docs/projects/%s.html"' % p in land for p in projects), "the landing page links every project page (%d)" % len(projects))
topics = sorted({c["topic"] for c in reps})
claim(all("reports.html#t=%s" % t in land for t in topics), "the landing page opens the library on every topic (%d)" % len(topics))
claim('href="docs/about.html"' in land, "the landing page links About, where the long guide now stands")
newest = max(c["date"] for c in reps)
claim(newest in land or any(c["href"] in land for c in reps if c["date"] == newest), "the newest report (%s) is on the landing page" % newest)

# 5. The Now strip: said, not failed.
m = re.search(r"as of (\d{1,2} \w{3} \d{4})", land)
if m:
    age = (datetime.date.today() - datetime.datetime.strptime(m.group(1), "%d %b %Y").date()).days
    print("note  the Now strip is %d day%s old%s" % (age, "" if age == 1 else "s", ": run tools/report/front.py and push" if age > 2 else ""))
else:
    print("note  the landing page has no Now strip")

print("\nsite-check: %d claims, %d failed: %s" % (claims, failed, "FAILED" if failed else "PASSED"))
sys.exit(1 if failed else 0)
