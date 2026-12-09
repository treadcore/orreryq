#!/usr/bin/env python3
"""series.py [--build] -- the index of every lab report and its video: by topic, in watch order, with what to see first.

Paul, 7 December 2026: "Make it a coherent video series showing a dependency order and watch order if you want to know
certain topics, create that index, and a general categorization system for all these reports, videos."

It reads docs/series/catalog.json (every report in orrery, treadcore, Copal and Parliament Chess), each report's
form.json (its category, its short title, its one line, the reports to see first) and docs/series/produced.json (its
read-along: how long, whose voices), and writes docs/series.md; --build also makes docs/series.html with the reports'
own page (tools/report/build.py), so the index reads itself aloud like the reports.

THE ORDER. A report comes after every report it names as "watch first"; among those free to come next, the topic's
place in TOPICS decides, then the date. So the whole series is one line a newcomer can follow from the top, and each
topic is a path of its own, in the same order.
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.dirname(ROOT)
DOCS = os.path.join(ROOT, "docs")

TOPICS = [  # the categorization: slug, title, what it covers. Every report is in exactly one.
    ("start-here", "Start here", "What Orreryq is, how to use it, and how the whole system fits together: the reports to see first."),
    ("the-brain", "The brain", "The neural nets that play treadcore: how they are built, trained, measured, compared and promoted."),
    ("the-game", "The game", "treadcore itself: its rules, its balance, its economy, its maps and the tasks the tanks are set."),
    ("the-fleet", "The fleet", "The queue, the keeper and the planner: how a room of machines is kept busy, and what goes wrong."),
    ("the-machines", "The machines", "The hardware and the systems under it: CUDA, firmware, disks, memory, networks, clocks and power."),
    ("the-app", "The app", "Orrery.app on the Mac: the AppKit program without crates, its pages, its signing and its frames."),
    ("the-house", "The house", "The fleet as the house's heater: the hearth controller, the room's model and the long soaks."),
    ("the-films", "The films and the reports", "How every report becomes a film and a read-along: the drawings, the voices, the form."),
    ("copal", "Copal Linux", "Copal, the Linux the fleet's machines run: its desktop, its installer, its console and its tools."),
    ("parliament-chess", "Parliament Chess", "Parliament Chess (Vote King): the game, its nets and how they are elected."),
]
TOPIC = {t[0]: t for t in TOPICS}


def load():
    # A book read in parts (treadcore's brain report, 121,198 words, in 12 parts since 8 December) is listed by its
    # parts, each its own report and film; the book stays the record, linked from every part's table.
    cat = [c for c in json.load(open(os.path.join(DOCS, "series", "catalog.json"))) if not c.get("parts")]
    led_p = os.path.join(DOCS, "series", "produced.json")
    led = json.load(open(led_p)) if os.path.exists(led_p) else {}
    for c in cat:
        f = os.path.join(CODE, os.path.dirname(c["path"]), c["dir"], "form.json")
        c["form"] = json.load(open(f)) if os.path.exists(f) else {}
        md = os.path.join(CODE, c["path"])
        text = open(md).read() if os.path.exists(md) else ""
        c["formed"] = ("<!-- form:passes -->" in text and "<!-- form:front -->" in text) or c["name"] == "everything-read"
        c["topic"] = c["form"].get("category") or guess(c)
        c["made"] = led.get(c["name"], {})
    return cat


def guess(c):
    """Before a report has its form, a first guess from where it lives and what it is called; the form's word wins."""
    n = c["name"]
    if c["repo"] == "copal":
        return "copal"
    if c["repo"] == "chess":
        return "parliament-chess"
    rules = [("hearth|house", "the-house"), ("film|voice|everything-read|visual|line-film|demonstrations", "the-films"),
             ("appkit|mac-app|local-signing|analysis|nets$", "the-app"),
             ("calber|cuda|alpine|pascal|ram|x8dt3|storage|jaguaribe|firmware|network|copal-machines", "the-machines"),
             ("balance|economy|endless|round-corner|ready|difficulty|deployables|pillboys|playtest|treadcore-lab", "the-game"),
             ("fleet|duty|orange|idle|navigation|deployed|checked|placement|reopened|one-rule|loop|diff|double|whole-line|packages", "the-fleet"),
             ("orreryq", "start-here")]
    for pat, t in rules:
        if re.search(pat, n):
            return t
    return "the-brain"


def order(cat):
    """Prerequisites first; then the topic's place; then the date."""
    by = {c["name"]: c for c in cat}
    need = {c["name"]: [p for p in c["form"].get("prereqs", []) if p in by and p != c["name"]] for c in cat}
    rank = {t[0]: i for i, t in enumerate(TOPICS)}
    key = lambda n: (rank.get(by[n]["topic"], 99), by[n]["iso"], n)  # noqa: E731
    done, out = set(), []
    left = set(by)
    while left:
        free = [n for n in left if all(p in done for p in need[n])]
        if not free:      # a loop of "watch first": the oldest goes first
            free = [min(left, key=lambda n: by[n]["iso"])]
        n = min(free, key=key)
        out.append(by[n])
        done.add(n)
        left.discard(n)
    return out


def clock(s):
    s = int(s)
    return "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60) if s >= 3600 else "%d:%02d" % (s // 60, s % 60)


def title_of(c):
    return c["form"].get("series_title") or re.sub(r"\s+", " ", c["title"].split(":")[0]).strip()


GITHUB = {"copal": "https://github.com/copallinux/copal/blob/main/", "chess": "https://github.com/vonglurt/parliamentchess/blob/main/",
          "treadcore": "https://github.com/treadcore/treadcore/blob/main/"}
REPO_DIR = {"copal": "copal", "chess": "chess", "treadcore": "treadcore"}
PROJECT = [("orrery", "Orreryq", "orreryq.com: the console, the fleet, the brain's measurements, the house"),
           ("treadcore", "treadcore", "the game and its brain; its pages here are orreryq.com's copies, each reading itself aloud"),
           ("copal", "Copal Linux", "copallinux.org: the Linux the fleet's machines run"),
           ("chess", "Parliament Chess", "Parliament Chess (Vote King) on its own site")]


def published(c, rel, branch="origin/main"):
    """Is this file on the project's main branch at origin, so its site serves it? (Or on another branch there.)"""
    d = os.path.join(CODE, REPO_DIR[c["repo"]])
    return subprocess.run(["git", "-C", d, "cat-file", "-e", branch + ":" + rel], capture_output=True).returncode == 0


def href(c):
    """Where the report can be read today: its page if its site serves one, else its Markdown on GitHub."""
    if c["repo"] == "orrery":
        return os.path.basename(c["page"])
    rel = c["path"].split("/", 1)[1]
    page_rel = c["page"].split("/", 1)[1]
    if published(c, page_rel):        # its own site serves the formed page (treadcore.org, copallinux.org, the chess site)
        return c["url"]
    copy = "treadcore/%s.html" % os.path.basename(rel)[:-3].lower()
    if c["repo"] == "treadcore" and os.path.exists(os.path.join(DOCS, copy)):
        return copy                   # orreryq.com builds a copy of each on treadcore's main (collect.py), with Read aloud
    if published(c, rel, "origin/report-forms"):   # only in the pull request's branch yet (the brain's parts, 8 December)
        return GITHUB[c["repo"]].replace("/blob/main/", "/blob/report-forms/") + rel
    return GITHUB[c["repo"]] + rel


PULLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "series", "pulls.json")


def pull(c):
    """The pull request that carries a formed report to its own site, while it waits there to be merged."""
    page_rel = c["page"].split("/", 1)[1]
    if c["repo"] == "orrery" or not c["formed"] or published(c, page_rel) or not published(c, page_rel, "origin/report-forms"):
        return None
    try:
        return json.load(open(PULLS)).get(c["repo"])
    except (OSError, ValueError):
        return None


def form_cell(c):
    if not c["formed"]:
        return "not yet"
    p = pull(c)
    return "given; [in pull request #%s](%s)" % (p.rstrip("/").rsplit("/", 1)[1], p) if p else "given"


def link(c, here="orrery"):
    t = title_of(c).replace("[", "(").replace("]", ")")
    return "[%s](%s)" % (t, href(c))


def video(c):
    f = c["made"].get("film")
    if not f:
        return "being made" if c.get("formed") else "not yet"
    return clock(f["seconds"])


def voices_of(c):
    v = json.load(open(os.path.join(DOCS, "voices.json"))).get("films", {}).get(c["name"], {}).get("voices") or []
    return v


def said_by(c):
    v = voices_of(c)
    if not v:
        return ""
    names = [x.split(":")[1] for x in v]
    return names[0] + ("; tables %s" % names[1] if len(names) > 1 else "") + ("; figures %s" % names[2] if len(names) > 2 else "")


def by_project(cat):
    L = ["## I. Every report, by project and date", "",
         "Newest first in each project. *Form* says whether the report has been given the full form yet (the summary up front, three passes, two animated diagrams to a paragraph, test data). *Read-along* is the film of its page read aloud, with its length, and *Voices* the three narrators who read it: the body, the tables, the figures. A report without a film still reads itself aloud on its page.", ""]
    for repo, name, about in PROJECT:
        cs = sorted([c for c in cat if c["repo"] == repo], key=lambda c: (c["iso"], c["name"]), reverse=True)
        if not cs:
            continue
        made = [c for c in cs if c["made"].get("film")]
        L += ["### %s" % name, "", "%d reports, %d in the form, %d read-along%s made; %s." % (len(cs), sum(1 for c in cs if c["formed"]), len(made), "" if len(made) == 1 else "s", about), ""]
        L += ["| Date | Report | Topic | Form | Read-along | Voices |", "|---|---|---|---|---|---|"]
        for c in cs:
            L.append("| %s | %s | %s | %s | %s | %s |" % (c["iso"], link(c), TOPIC[c["topic"]][1], form_cell(c),
                                                        video(c), said_by(c)))
        L.append("")
    return L


def write(cat):
    seq = order(cat)
    pos = {c["name"]: i + 1 for i, c in enumerate(seq)}
    by = {c["name"]: c for c in cat}
    n_form = sum(1 for c in cat if c["formed"])
    n_film = sum(1 for c in cat if c["made"].get("film"))
    hours = sum((c["made"].get("film") or {}).get("seconds", 0) for c in cat) / 3600.0
    words = sum(c["words"] for c in cat)
    L = []
    L.append("# Every Lab Report, Read Aloud: The Summary Index, by Project and Date, by Topic, and in Watch Order")
    L.append("")
    L.append("*Paul Richeson · Index · 7 December 2026*")
    L.append("")
    L.append("Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.")
    L.append("")
    L.append("Companions: orrery `tools/report/series.py` (this index), `docs/series/catalog.json` (every report), `docs/series/produced.json` (every read-along made), `tools/report/produce.py` (the queue that makes them), `tools/report/form.py` and `tools/report/form-brief.md` (the form each report is given), `docs/film-directive.md` (the rules).")
    L.append("")
    L.append("## Abstract")
    L.append("")
    L.append("Paul, 7 December 2026: \"Make it a coherent video series showing a dependency order and watch order if you want to know certain topics, create that index, and a general categorization system for all these reports and videos.\" This is that index. It lists %d lab reports from four projects (orrery, treadcore, Copal and Parliament Chess), %s words in all, each with its page and its video. Every page reads itself aloud: press **Read aloud** in its bar, and the page scrolls as it is read, the report in one voice, its tables in a second and its figures in a third, each film and diagram played as it is reached. Every video is that reading, filmed: the read-along, made for YouTube. As of this index, %d reports have their form (the summary up front, three passes from a five-year-old to the engineer, two animated diagrams to each paragraph, the test data) and %d read-alongs are made, %.1f hours of them." % (len(cat), "{:,}".format(words), n_form, n_film, hours))
    L.append("")
    L.append("**How to use it.** To find a report by its project and its date, read Section I. To learn one topic, take its path in Section IV, top to bottom: each report there comes after the ones it builds on. To see everything, follow Section V from number 1. A report's *Watch first* names the reports that make it easier to follow. On any page, press **Read aloud** to hear it; Shift-click it to scroll without the voice.")
    L.append("")
    L += by_project(cat)
    L.append("## II. The topics")
    L.append("")
    L.append("Every report is in exactly one topic, the one it is mostly about.")
    L.append("")
    L.append("| Topic | What it covers | Reports | Video made |")
    L.append("|---|---|---|---|")
    for slug, title, about in TOPICS:
        cs = [c for c in cat if c["topic"] == slug]
        secs = sum((c["made"].get("film") or {}).get("seconds", 0) for c in cs)
        L.append("| %s | %s | %d | %s |" % (title, about, len(cs), clock(secs) if secs else "none yet"))
    L.append("")
    L.append("## III. Where to start")
    L.append("")
    start = [c for c in seq if c["topic"] == "start-here"]
    firsts = start + [next((c for c in seq if c["topic"] == slug), None) for slug, _, _ in TOPICS[1:]]
    L.append("If you watch nothing else: the start-here reports, then the first report of each topic.")
    L.append("")
    for c in [c for c in firsts if c]:
        L.append("- %s (%s): %s" % (link(c), TOPIC[c["topic"]][1], c["form"].get("one_line") or c["title"]))
    L.append("")
    L.append("## IV. Watch order, by topic")
    L.append("")
    for slug, title, about in TOPICS:
        cs = [c for c in seq if c["topic"] == slug]
        if not cs:
            continue
        L.append("### %s" % title)
        L.append("")
        L.append(about)
        L.append("")
        for k, c in enumerate(cs, 1):
            pre = [by[p] for p in c["form"].get("prereqs", []) if p in by]
            L.append("%d. %s. %s%s Video: %s." % (k, link(c), (c["form"].get("one_line") or c["title"]).rstrip(".") + ".",
                     (" Watch first: %s." % ", ".join(link(p) for p in pre)) if pre else "", video(c)))
        L.append("")
    L.append("## V. The whole series in dependency order")
    L.append("")
    L.append("Each report comes after every report it names as *watch first*; among those free to come next, the topic's place in Section II decides, then the date.")
    L.append("")
    L.append("| # | Report | Topic | Project | Date | Watch first | Video |")
    L.append("|---|---|---|---|---|---|---|")
    for c in seq:
        pre = [p for p in c["form"].get("prereqs", []) if p in by]
        L.append("| %d | %s | %s | %s | %s | %s | %s |" % (pos[c["name"]], link(c), TOPIC[c["topic"]][1], c["repo"],
                 c["iso"], ", ".join("%d" % pos[p] for p in pre) or "", video(c)))
    L.append("")
    L.append("## VI. How each report and video is made")
    L.append("")
    L.append("Every report is given its form by `tools/report/form-brief.md`, one report at a time: its words corrected in US English (Paul's quoted words corrected, his meaning kept), the Von Glurt seal, TL;DR, Question and Summary up front, then the video; the argument three times, for a five-year-old, for everyone and for the engineer, with two animated UML diagrams to each paragraph, from the outside in; then its test data and a simulation or a replay of its numbers. `tools/report/produce.py queue` then builds its page, prints what the voice will say, films the read-along (`tools/report/teleprompt.py`), hears it back (`tools/voice/run hear`) and looks it over (`tools/report/check.py`, with a contact sheet), and records each answer in `docs/series/produced.json`. The rules are `docs/film-directive.md`. The videos are not uploaded: they wait in `output/youtube/NAME/` for a person to take them to YouTube.")
    L.append("")
    open(os.path.join(DOCS, "series.md"), "w").write("\n".join(L) + "\n")
    return seq


def write_local(cat):
    """output/youtube/index.html: every read-along made, playable here (the films stay on this Mac for YouTube, never
    on a site), by project and date, with its contact sheet, what was said, and its report's page."""
    import html as H
    out = os.path.join(ROOT, "output", "youtube")
    rows = []
    for repo, name, _ in PROJECT:
        cs = sorted([c for c in cat if c["repo"] == repo], key=lambda c: (c["iso"], c["name"]), reverse=True)
        cs = [c for c in cs if c["made"].get("film") or os.path.exists(os.path.join(out, c["name"], c["name"] + "-lines.txt"))]
        if not cs:
            continue
        rows.append("<h2>%s</h2>" % H.escape(name))
        for c in cs:
            f = c["made"].get("film") or {}
            hear = ((c["made"].get("hear") or {}) or {}).get("wrong_pct")
            page = os.path.relpath(os.path.join(CODE, c["page"]), out) if c["repo"] == "orrery" else href(c)
            parts = ['<h3>%s &middot; %s</h3><p><a href="%s">the report</a>' % (H.escape(c["iso"]), H.escape(title_of(c)), H.escape(page))]
            if os.path.exists(os.path.join(out, c["name"], c["name"] + "-lines.txt")):
                parts.append(' &middot; <a href="%s/%s-lines.txt">what the voice says</a>' % (c["name"], c["name"]))
            if f:
                parts.append(' &middot; <a href="%s/%s-sheet.png">contact sheet</a> &middot; %s, %.0f MB, read by %s%s</p>'
                             % (c["name"], c["name"], clock(f["seconds"]), f["mb"], H.escape(said_by(c) or "?"),
                                (", heard back %.1f%% of words wrong" % hear) if hear is not None else ""))
                parts.append('<video controls preload="none" src="%s/%s-read-along.mp4" poster="%s/%s-sheet.png"></video>' % (c["name"], c["name"], c["name"], c["name"]))
            else:
                parts.append(' &middot; the film is in the queue</p>')
            rows.append('<section>%s</section>' % "".join(parts))
    n = sum(1 for c in cat if c["made"].get("film"))
    doc = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>The Read-Alongs on This Mac</title><style>'
           'body{background:#0d1117;color:#d8dee9;font:16px/1.5 -apple-system,Helvetica,sans-serif;max-width:1100px;margin:2em auto;padding:0 1em}'
           'a{color:#7cc4ff}h1{font-weight:600}h2{border-bottom:1px solid #333;padding-bottom:.2em;margin-top:2em}h3{margin:.2em 0;font-weight:500}'
           'section{margin:1.2em 0 2em}video{width:100%%;background:#000;border:1px solid #333}</style></head><body>'
           '<h1>The Read-Alongs on This Mac</h1><p>%d read-along films made so far, by project and date, newest first. They wait here, in '
           '<code>output/youtube/</code>, for Paul to take to YouTube; they are never put on a site. The public index of every report is '
           '<a href="https://orreryq.com/docs/series.html">orreryq.com/docs/series.html</a>. Written by <code>tools/report/series.py</code>, %s.</p>%s</body></html>'
           % (n, time.strftime("%d %B %Y %H:%M"), "".join(rows)))
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w").write(doc)
    return os.path.join(out, "index.html")


def main(a):
    seq = write(load())
    print(write_local(load()))
    print("docs/series.md: %d reports in order" % len(seq))
    if "--build" in a:
        subprocess.run([sys.executable, os.path.join(HERE, "build.py"), os.path.join(DOCS, "series.md"), os.path.join(DOCS, "series.html"),
                        "Every Lab Report, Read Aloud", "Orreryq · the summary index · every report of four projects, by project and date, by topic, in watch order"], check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
