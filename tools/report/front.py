#!/usr/bin/env python3
"""front.py -- orreryq.com's front: one catalog of every report, a short landing page, the library, a page a project.

Paul, 22 December: "Can we get a high-level review of things linkable from the orreryq.com web page, and update
it? By that I mean: create shorter snippets with links, shorter explanations, more projects, more collection and
organization of the lab reports." (docs/plan.md, 3H.)

  python3 tools/report/front.py          write all of it (collect.py runs this last)

WHAT IT WRITES.
  docs/catalog.json         every report of five projects, one record each: title, headline, snippet (25 words
                            at most), date, project, topic, links. Every page below is drawn from it.
  index.html                the landing page: two lines, the Now strip, the projects, where to start, the newest,
                            each topic's three newest. The long guide that stood here is docs/about.html.
  docs/reports.html         the library: every report on a line, a filter by project, topic and month, a search.
  docs/projects/NAME.html   a page a project: what it is, its links, its reports newest first.

WHERE THE REPORTS COME FROM. orrery's docs/*-lab-report.md with its form.json (category, one line); the
snippet from tools/report/snippets.json. The other projects' from series.py's catalog (docs/series/catalog.json)
and, for any not in it yet, straight from their checkouts' origin/main: Copal's docs/*-lab-report.md,
treadcore's lab reports as collect.py builds them, its check-ins, and the reports posted on treadcore.org. A
report from elsewhere gets its title's subtitle as its snippet, or its form's one line when that is short.

It reads the other checkouts and the queue, and writes only in this repository. site-check.py checks the result.
"""
import datetime
import glob
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
DOCS = os.path.join(ROOT, "docs")
CODE = os.path.dirname(ROOT)
TC = os.path.expanduser(os.environ.get("TREADCORE", "~/code/treadcore"))
QUEUE = os.path.expanduser(os.environ.get("ORRERY_QUEUE", "~/code/treadcore/build/queue/grove"))
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
SNIPPET_MAX = 25
e = html.escape

TOPICS = [(t[0], t[1], t[2]) for t in series.TOPICS]
TOPIC = {t[0]: t for t in TOPICS}

# The projects: slug, name, one line, three sentences, links. A report's project: its repository, and for
# orrery's own reports its topic (the house is Hearth, the machines are the machines).
PROJECTS = [
    ("orreryq", "Orreryq", "The queue and the console that run a room of machines.",
     "Orreryq, the Orrery Queue, keeps a room of ordinary machines busy with one queue: every job is a file, every "
     "answer comes back as one. A planner decides what to try next, a keeper hands each free lane its job over ssh, "
     "and what holds goes into the game. The console is a Rust program for the Mac with no dependencies.",
     [("orreryq.com", "https://orreryq.com/"), ("GitHub", "https://github.com/treadcore/orreryq"), ("About Orreryq", "../about.html")]),
    ("treadcore", "treadcore", "The tank game, and the brain the fleet trains to play it.",
     "treadcore is a tank game whose bots are driven by hand-written rules and a small neural net beside them. The "
     "fleet tunes the rules' dials on CPUs and evolves the net on graphics cards (crucible), and only what holds out "
     "on unseen seeds reaches the game. Its own reports, check-ins and site are listed here with orrery's reports on the brain and the game.",
     [("treadcore.org", "https://treadcore.org/"), ("GitHub", "https://github.com/treadcore/treadcore")]),
    ("hearth", "Hearth", "The fleet as the house's heater.",
     "The fleet burns about a kilowatt, so it heats the house. Orrery reads the room's thermometers and the outside "
     "air, and sets how many watts the fleet should burn to hold a target. The reports measure the house itself: "
     "its heat capacity, its losses, and how fast it answers.",
     [("About Orreryq", "../about.html")]),
    ("machines", "The machines", "The hardware under the fleet: CUDA, firmware, disks, networks, power.",
     "Sixteen computers, from an old Supermicro server to a rack of Raspberry Pis, with three CUDA cards among them. "
     "These reports are what it took to bring each one up, keep it current, and bring it back after a power cut. "
     "Each is written so the next machine is quicker.",
     []),
    ("parliament-chess", "Parliament Chess", "A chess variant where the king is voted in.",
     "Parliament Chess (Vote King) is a chess variant whose king is elected. The fleet trains its nets and elects "
     "them by a gauntlet, as it does treadcore's. Its rules and its nets live in their own repository.",
     [("GitHub", "https://github.com/vonglurt/parliamentchess")]),
    ("copal", "Copal Linux", "The Linux the fleet's machines run.",
     "Copal is an Alpine-based Linux with its own desktop, installer and tools, and the system most of the fleet's "
     "machines run. Its reports cover the desktop, the console, the installer, small boards and the tools built on it. "
     "copal-tm, its task manager, is also the fleet's instrument panel.",
     [("copallinux.org", "https://copallinux.org/"), ("GitHub", "https://github.com/copallinux/copal"), ("copal-tm", "https://github.com/vonglurt/copal-tm")]),
    ("radbeeper", "radbeeper", "A Geiger counter on Linux or a Mac, and the room's thermometer.",
     "radbeeper reads a GQ GMC-320 Geiger counter: a live reading, a gap-free log and drum spectrograms. The counters' "
     "own thermometers turned out to be the only instruments reading the fleet's room, so radbeeper is how Hearth "
     "knows the temperature. The Hearth reports say how it is used.",
     [("GitHub", "https://github.com/vonglurt/radbeeper")]),
]
PROJECT = {p[0]: p for p in PROJECTS}
RELATED = {"radbeeper": ["hearth", "hearth-auto", "hearth-regulation"]}  # reports shown on a project page that live elsewhere

# Paul's other public repositories, a line each (their GitHub descriptions, shortened). Private ones are never listed.
OTHERS = [
    ("chancerycursive", "Handwriting practice worksheets and an installable font for the italic hand."),
    ("mailhop", "Read mail from a Unix shell account on a Mac as plain text, over SSH."),
    ("codexofconquest", "A single-file, quest-driven fighter RPG played with tabletop dice."),
    ("birdshot", "Bird and sky capture for the Raspberry Pi HQ Camera, with metered auto-exposure."),
    ("staticstream", "A stream stopped in a file, and let go again: recorded like tape, played like a broadcast."),
    ("quadrf", "LoRa on a 5 GHz phased array: a gated investigation and a Rust design on Copal."),
    ("articlesalad", "A recipe box and kitchen dashboard built from plain text files."),
    ("urfinkel", "The Royal Game of Ur for the Commodore Plus/4."),
    ("ascitty", "A raytraced ASCII city, for color terminals and the Commodore Plus/4."),
    ("linux-antiquity", "A Linux theme in the manner of art nouveau and old drawings."),
    ("leanengineer", "Class notes and future projections."),
]
START_HERE = ["howto", "orreryq", "unattended-overview"]


# ---- the catalog ------------------------------------------------------------------------------------------

def words(s):
    return len(s.split())


def plain(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    return re.sub(r"[*`_]", "", s).strip()


def split_title(t):
    """'Headline: subtitle' -> (headline, subtitle as a sentence)."""
    t = plain(t)
    if ":" in t:
        head, sub = t.split(":", 1)
        sub = sub.strip()
        sub = sub[:1].upper() + sub[1:]
        if sub and sub[-1] not in ".?!":
            sub += "."
        return head.strip(), sub
    return t, ""


def iso_of(text, fallback):
    m = re.search(r"(\d{1,2}) (%s) (20\d\d)" % "|".join(MONTHS), text[:3000])
    return "%s-%02d-%02d" % (m.group(3), MONTHS.index(m.group(2)) + 1, int(m.group(1))) if m else fallback


def git(repo, *a):
    r = subprocess.run(["git", "-C", repo] + list(a), capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def orrery_project(topic):
    return {"the-house": "hearth", "the-machines": "machines", "parliament-chess": "parliament-chess",
            "the-brain": "treadcore", "the-game": "treadcore"}.get(topic, "orreryq")


def catalog():
    snippets = json.load(open(os.path.join(HERE, "snippets.json")))
    out = []
    # orrery's own reports: every one with a page.
    for md in sorted(glob.glob(os.path.join(DOCS, "*-lab-report.md"))):
        key = os.path.basename(md)[:-len("-lab-report.md")]
        if not os.path.exists(os.path.join(DOCS, key + "-lab-report.html")):
            continue
        text = open(md).read()
        title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), key)
        fp = os.path.join(DOCS, key, "form.json")
        form = json.load(open(fp)) if os.path.exists(fp) else {}
        topic = form.get("category") or series.guess({"name": key, "repo": "orrery"})
        head, sub = split_title(title)
        snip = snippets.get(key) or form.get("one_line") or sub
        film = key + "-film.html" if os.path.exists(os.path.join(DOCS, key + "-film.html")) else None
        out.append({"key": key, "repo": "orrery", "project": orrery_project(topic), "topic": topic, "title": plain(title),
                    "headline": form.get("series_title", head).split(":")[0].strip() if form.get("series_title") else head,
                    "snippet": snip, "hand": key in snippets, "date": iso_of(text, "2026-01-01"),
                    "href": key + "-lab-report.html", "md": key + "-lab-report.md", "film": film})
    have = {(c["repo"], c["key"]) for c in out}
    seen = set()  # (repo, the Markdown's file name, lower case): one record a report, whatever the series calls it
    # The other projects' reports, from the series' catalog: where it says each can be read today.
    for c in json.load(open(os.path.join(DOCS, "series", "catalog.json"))):
        if c["repo"] == "orrery" or c.get("parts") or re.search(r"-PART-\d+\.md$", c["path"]):
            continue  # the brain's book is listed whole (below), not by the parts its films are made of
        rel = c["path"].split("/", 1)[1]
        if (c["repo"], os.path.basename(rel).lower()) in seen:
            continue
        seen.add((c["repo"], os.path.basename(rel).lower()))
        f = os.path.join(CODE, os.path.dirname(c["path"]), c["dir"], "form.json")
        c["form"] = json.load(open(f)) if os.path.exists(f) else {}
        c["topic"] = c["form"].get("category") or series.guess(c)
        try:
            href = series.href(c)
        except Exception:
            href = series.GITHUB[c["repo"]] + rel
        if "/blob/report-forms/" in href and series.published(c, rel):
            href = series.GITHUB[c["repo"]] + rel  # on main too: link main, which stays
        out.append(other_record(c["name"], c["repo"], c["title"], c["iso"], href, c["form"], c["topic"]))
        have.add((c["repo"], c["name"]))
    # Copal's reports on its main that the series has not caught up with.
    cp = os.path.join(CODE, "copal")
    for rel in git(cp, "ls-tree", "--name-only", "origin/main", "docs/").split():
        if not rel.endswith("lab-report.md"):
            continue
        name = os.path.basename(rel)[:-len("-lab-report.md")] or "lab-report"
        if ("copal", os.path.basename(rel).lower()) in seen:
            continue
        text = git(cp, "show", "origin/main:" + rel)
        title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), name)
        out.append(other_record(name, "copal", title, iso_of(text, git(cp, "log", "-1", "--format=%cs", "origin/main", "--", rel).strip() or "2026-01-01"),
                                series.GITHUB["copal"] + rel, {}, "copal"))
    # treadcore's own lab reports as collect.py builds them, the ones the series does not list by part.
    for page in sorted(glob.glob(os.path.join(DOCS, "treadcore", "lab-report*.html"))):
        slug = os.path.basename(page)[:-5]
        if slug.startswith("lab-report-brain-part") or ("treadcore", slug + ".md") in seen:
            continue
        srcs = [p for p in glob.glob(os.path.join(TC, "documentation", "LAB-REPORT*.md")) if os.path.basename(p)[:-3].lower() == slug]
        if not srcs:
            continue
        src = srcs[0]
        text = open(src).read()
        title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), slug)
        out.append(other_record(slug, "treadcore", title, git(TC, "log", "-1", "--format=%cs", "--", os.path.relpath(src, TC)).strip() or iso_of(text, "2026-01-01"),
                                "treadcore/%s.html" % slug, {}, series.guess({"name": slug, "repo": "treadcore"})))
    out.sort(key=lambda c: (c["date"], c["key"]), reverse=True)
    return out


SNIPPETS = json.load(open(os.path.join(HERE, "snippets.json")))


def other_record(name, repo, title, iso, href, form, topic):
    head, sub = split_title(title)
    one = form.get("one_line", "")
    snip = SNIPPETS.get("%s:%s" % (repo, name)) or (one if one and words(one) <= SNIPPET_MAX else sub or one or head)
    if words(snip) > SNIPPET_MAX:
        snip = " ".join(snip.split()[:SNIPPET_MAX]).rstrip(",;:") + "..."
    project = {"treadcore": "treadcore", "copal": "copal", "chess": "parliament-chess"}[repo]
    return {"key": name, "repo": repo, "project": project, "topic": topic, "title": plain(title),
            "headline": (form.get("series_title") or head).split(":")[0].strip(), "snippet": snip, "hand": "%s:%s" % (repo, name) in SNIPPETS,
            "date": iso, "href": href, "md": None, "film": None}


def extras():
    """treadcore's check-ins and the reports posted on treadcore.org: listed, not catalogued a report each."""
    checkins = []
    for page in sorted(glob.glob(os.path.join(DOCS, "treadcore", "checkins", "CI-*.html"))):
        m = re.match(r"CI-(\d+)-(\d{4}-\d\d-\d\d)-(.*)\.html$", os.path.basename(page))
        if m:
            checkins.append({"n": int(m.group(1)), "date": m.group(2), "href": "treadcore/checkins/" + os.path.basename(page),
                             "title": m.group(3).replace("-", " ")})
    checkins.sort(key=lambda c: (c["date"], c["n"]), reverse=True)
    posts = []
    for name in sorted(os.listdir(os.path.join(TC, "reports"))) if os.path.isdir(os.path.join(TC, "reports")) else []:
        m = re.match(r"^(\d{4}-\d\d-\d\d)-(.+)\.html$", name)
        if m:
            t = re.search(r"<title>(.*?)</title>", open(os.path.join(TC, "reports", name), errors="replace").read(20000), re.S)
            posts.append({"date": m.group(1), "href": "https://treadcore.org/reports/" + name,
                          "title": html.unescape(t.group(1)).strip() if t else m.group(2).replace("-", " ")})
    posts.sort(key=lambda p: p["date"], reverse=True)
    return checkins, posts


# ---- the Now strip --------------------------------------------------------------------------------------

def now_lines():
    """What the fleet did in the last 24 hours, from the queue's events and treadcore's line, a line each."""
    lines, t = [], datetime.datetime.now()
    t0 = (t - datetime.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%S")
    done, hosts, kinds = 0, set(), {}
    ev = os.path.join(QUEUE, "events.jsonl")
    if os.path.exists(ev):
        with open(ev, "rb") as f:
            f.seek(max(0, os.path.getsize(ev) - 40_000_000))
            f.readline()
            for raw in f:
                try:
                    x = json.loads(raw)
                except ValueError:
                    continue
                if x.get("t", "") >= t0 and x.get("event") == "done":
                    done += 1
                    hosts.add(x.get("host"))
                    kinds[x.get("kind")] = kinds.get(x.get("kind"), 0) + 1
    if done:
        census = kinds.get("weights", 0) + kinds.get("census", 0)
        chess = sum(v for k, v in kinds.items() if str(k).startswith("pc-"))
        lines.append(("", "last 24 h: %s jobs on %d lanes; %s game reads, %s Parliament Chess, %s GPU segments"
                      % (f"{done:,}", len(hosts), f"{census:,}", f"{chess:,}", kinds.get("crucible", 0))))
    main = git(TC, "log", "-1", "--format=%h|%cs|%s", "origin/main").strip().split("|", 2)
    since = (t - datetime.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%S")
    gens = [l.split("|", 2) for l in git(TC, "log", "--since=" + since, "--format=%h|%cs|%s", "orrery/accepted").strip().split("\n") if l]
    for h, d, s in gens[:4]:
        m = re.match(r"promote (\S+) as the brain's defaults -- (.*?); census", s)
        if m:
            dials = ", ".join(x.split(" ")[0] for x in m.group(2).split("; "))
            lines.append(("amber", "line: %s promoted (%s), %s" % (m.group(1), dials, h)))
    if len(main) == 3:
        m = re.match(r"promote (\S+)", main[2])
        lines.append(("", "main: %s, since %s%s" % (main[0], main[1], " (%s)" % m.group(1) if m else "")))
    stamp = t.astimezone().strftime("%-d %b %Y, %H:%M %Z")
    return stamp, lines


# ---- the pages ------------------------------------------------------------------------------------------

NAV = [("Projects", "#projects"), ("Lab reports", "docs/reports.html"), ("The series", "docs/series.html"),
       ("About", "docs/about.html"), ("treadcore.org", "https://treadcore.org/"), ("GitHub", "https://github.com/treadcore/orreryq")]

CSS = """
.now{font:500 .86rem/1.55 var(--mono);margin:1.4rem 0 0}
.now li{list-style:none;padding:.1rem 0}
.now .amber{color:#ffbf4d}
.now small{opacity:.7}
.shelf{margin:0 0 1.8rem}
.shelf>p{background:rgba(0,18,22,.6);display:inline-block;padding:.2rem .6rem;border-radius:8px}
.shelf h3{font:800 1.05rem/1.3 var(--sans);margin:0 0 .4rem;display:inline-block;padding:.25rem .7rem;border-radius:8px;background:rgba(0,18,22,.72);color:#e8f4f0}
.shelf h3 small{font:500 .78rem var(--mono);opacity:.75;margin-left:.6rem}
.rows{list-style:none;margin:0;padding:.2rem .9rem;background:rgba(0,18,22,.72);border-radius:12px}
.rows li{padding:.55rem .2rem;border-bottom:1px solid rgba(255,255,255,.08);line-height:1.45}
.rows .d{font:500 .74rem var(--mono);opacity:.75;margin-right:.6rem;white-space:nowrap}
.rows .p{font:600 .7rem var(--mono);letter-spacing:.06em;text-transform:uppercase;opacity:.8;margin-right:.5rem}
.rows a.t{font-weight:700}
.rows .s{display:block;font-size:.92rem;opacity:.9}
.rows .l a{font:500 .75rem var(--mono);margin-right:.7rem}
.filters{display:flex;flex-wrap:wrap;gap:.6rem;margin:0 0 1.2rem}
.filters select,.filters input{font:500 .9rem var(--mono);padding:.45rem .6rem;border-radius:8px;border:1px solid rgba(255,255,255,.2);background:rgba(0,0,0,.35);color:inherit}
.filters input{flex:1;min-width:14rem}
.count{font:500 .8rem var(--mono);opacity:.75;margin:0 0 .6rem}
.others{columns:2 22rem;margin:0;padding:.6rem 1rem;list-style:none;background:rgba(0,18,22,.72);border-radius:12px}
.others li{break-inside:avoid;padding:.3rem 0}
details.ci summary{cursor:pointer;font-weight:700;margin:.6rem 0}
.prose3{max-width:46rem;font-size:1.02rem;line-height:1.6}
"""


def shell(title, desc, up, body, canonical):
    def to(h):
        if h.startswith("http"):
            return h
        if h.startswith("#"):
            return h if not up else up + "index.html" + h
        return up + h
    nav = "".join('<li><a class="btn%s" href="%s">%s</a></li>' % (" lit" if i < 2 else "", to(h), e(t)) for i, (t, h) in enumerate(NAV))
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="https://orreryq.com/%(canonical)s">
<meta property="og:type" content="website">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:image" content="https://orreryq.com/docs/site/card.png">
<link rel="stylesheet" href="%(up)sdocs/site/assets/site.css">
<style>%(css)s</style>
<script src="%(up)sdocs/site/assets/site.js" defer></script>
<script src="%(up)sdocs/site/assets/field.js" defer></script>
</head>
<body>
<!-- Written by tools/report/front.py: edit that, not this page. -->
<a class="skip" href="#main">Skip to the page</a>
<canvas class="field" aria-hidden="true"></canvas><div class="veil" aria-hidden="true"></div>
<nav class="nav" aria-label="Site"><div class="wrap"><div class="bar metal">
<a class="brand etched" href="%(up)sindex.html">Orreryq</a>
<ul>%(nav)s</ul>
</div></div></nav>
%(body)s
<footer><div class="wrap"><div class="bar metal">
<ul><li><a href="%(up)sindex.html">Orreryq</a></li><li><a href="%(up)sdocs/reports.html">Lab reports</a></li><li><a href="%(up)sdocs/series.html">The series</a></li><li><a href="%(up)sdocs/about.html">About</a></li><li><a href="https://github.com/treadcore/orreryq">GitHub</a></li></ul>
<p>Orreryq, the Orrery Queue &mdash; MIT. Copyright &copy; 2026 Paul Richeson. The style is treadcore.org's, with its stylesheet.</p>
</div></div></footer>
</body>
</html>
""" % {"title": e(title), "desc": e(desc), "up": up, "css": CSS, "body": body, "canonical": canonical, "nav": nav}


def day(iso):
    y, m, d = iso.split("-")
    return "%d %s %s" % (int(d), MONTHS[int(m) - 1][:3], y)


def href_from(c, where):
    """A report's link from a page in WHERE ('root', 'docs' or 'projects')."""
    h = c["href"]
    if h.startswith("http"):
        return h
    return {"root": "docs/", "docs": "", "projects": "../"}[where] + h


def card(href, label, head, text):
    return '<a class="metal reveal" href="%s"><p class="label etched">%s</p><b class="etched">%s</b><span>%s</span></a>' % (href, label, e(head), e(text))


def row(c, where, project=True):
    links = []
    if c.get("film"):
        links.append('<a href="%s">film</a>' % (("docs/" if where == "root" else "../" if where == "projects" else "") + c["film"]))
    if c.get("md"):
        links.append('<a href="%s">Markdown</a>' % (("docs/" if where == "root" else "../" if where == "projects" else "") + c["md"]))
    return ('<li data-p="%s" data-t="%s" data-m="%s"><span class="d">%s</span>%s<a class="t" href="%s">%s</a>'
            '<span class="s">%s</span><span class="l">%s</span></li>'
            % (c["project"], c["topic"], c["date"][:7], day(c["date"]),
               '<span class="p">%s</span>' % e(PROJECT[c["project"]][1]) if project else "",
               href_from(c, where), e(c["headline"]), e(c["snippet"]), "".join(links)))


def landing(cat, checkins, now):
    stamp, lines = now
    by = {c["key"]: c for c in cat if c["repo"] == "orrery"}
    count = {p[0]: sum(1 for c in cat if c["project"] == p[0]) for p in PROJECTS}
    hero = """<header class="hero"><div class="wrap">
<div class="plate metal screws"><span class="foot"></span>
<p class="eyebrow label etched">The Orrery Queue &middot; a fleet, its lab reports, and the projects around it</p>
<h1 class="etched">Orreryq</h1>
<p class="lcd screen scan phos">A room of ordinary machines and one queue, training <a href="https://treadcore.org/">treadcore</a>'s bots. <b>A planner guesses, the machines read, and what holds goes into the game.</b> Every step is written up as a lab report.</p>
<div class="cta"><a class="btn lit" href="docs/reports.html">All %d reports</a><a class="btn lit" href="#projects">Projects</a><a class="btn" href="docs/series.html">Watch in order</a><a class="btn" href="docs/about.html">About Orreryq</a></div>
<ul class="now etched" aria-label="The fleet now">%s<li><small>as of %s; written by tools/report/front.py</small></li></ul>
</div></div></header>
""" % (len(cat), "".join('<li class="%s">%s</li>' % (cls, e(t)) for cls, t in lines), e(stamp))
    projects = "".join(card("docs/projects/%s.html" % p[0], "%d reports" % count[p[0]] if count[p[0]] else "project", p[1], p[2]) for p in PROJECTS)
    start = "".join(card("docs/" + by[k]["href"], TOPIC[by[k]["topic"]][1], by[k]["headline"], by[k]["snippet"]) for k in START_HERE if k in by)
    newest = "".join(row(c, "root") for c in cat[:8])
    shelves = ""
    for slug, name, about in TOPICS:
        cs = [c for c in cat if c["topic"] == slug]
        if not cs:
            continue
        shelves += '<div class="shelf"><h3 class="etched">%s<small>%d &middot; <a href="docs/reports.html#t=%s">all</a></small></h3><p>%s</p><ul class="rows">%s</ul></div>' % (
            e(name), len(cs), slug, e(about), "".join(row(c, "root") for c in cs[:3]))
    others = "".join('<li><a href="https://github.com/vonglurt/%s"><b>%s</b></a> &mdash; %s</li>' % (n, n, e(t)) for n, t in OTHERS)
    body = hero + """<main id="main">
<section class="sec" id="projects"><div class="wrap">
<div class="head metal reveal"><h2 class="etched">Projects</h2><p>What the fleet works on, and what it runs on. Each page has the project in three sentences and its reports, newest first.</p></div>
<div class="chan">%s</div></div></section>
<section class="sec" id="start"><div class="wrap">
<div class="head metal reveal"><h2 class="etched">Start here</h2><p>Three reports that explain the rest.</p></div>
<div class="chan">%s</div></div></section>
<section class="sec" id="newest"><div class="wrap">
<div class="head metal reveal"><h2 class="etched">Newest</h2><p>The latest reports from every project. <a href="docs/reports.html">The library</a> has all %d, with a filter and a search.</p></div>
<ul class="rows">%s</ul></div></section>
<section class="sec" id="topics"><div class="wrap">
<div class="head metal reveal"><h2 class="etched">By topic</h2><p>Every report sits under one topic. The three newest of each:</p></div>
%s</div></section>
<section class="sec" id="others"><div class="wrap">
<div class="head metal reveal"><h2 class="etched">Other projects</h2><p>Paul's other open-source work, MIT unless it says otherwise.</p></div>
<ul class="others">%s</ul></div></section>
</main>""" % (projects, start, len(cat), newest, shelves, others)
    return shell("Orreryq — the Orrery Queue", "A room of ordinary machines, one queue, and the lab reports of every project around it: treadcore, Copal, Parliament Chess, Hearth and the machines.", "", body, "")


FILTER_JS = """<script>
(function(){
var list=document.getElementById('lib'),items=[].slice.call(list.children),q=document.getElementById('q'),
    fp=document.getElementById('fp'),ft=document.getElementById('ft'),fm=document.getElementById('fm'),n=document.getElementById('n');
function apply(){var s=q.value.toLowerCase().trim(),k=0;
 items.forEach(function(li){var ok=(!fp.value||li.dataset.p==fp.value)&&(!ft.value||li.dataset.t==ft.value)&&(!fm.value||li.dataset.m==fm.value)&&(!s||li.textContent.toLowerCase().indexOf(s)>=0);
  li.hidden=!ok;if(ok)k++;});n.textContent=k+' of '+items.length+' reports';
 var h=[];if(fp.value)h.push('p='+fp.value);if(ft.value)h.push('t='+ft.value);if(fm.value)h.push('m='+fm.value);if(s)h.push('q='+encodeURIComponent(s));
 history.replaceState(null,'',h.length?'#'+h.join('&'):location.pathname);}
location.hash.slice(1).split('&').forEach(function(kv){var p=kv.split('=');if(p[0]=='p')fp.value=p[1];if(p[0]=='t')ft.value=p[1];if(p[0]=='m')fm.value=p[1];if(p[0]=='q')q.value=decodeURIComponent(p[1]||'');});
[q,fp,ft,fm].forEach(function(x){x.addEventListener('input',apply);});apply();
})();
</script>"""


def library(cat, checkins, posts):
    months = sorted({c["date"][:7] for c in cat}, reverse=True)
    opt = lambda v, t: '<option value="%s">%s</option>' % (v, e(t))  # noqa: E731
    sel_p = opt("", "Every project") + "".join(opt(p[0], p[1]) for p in PROJECTS if any(c["project"] == p[0] for c in cat))
    sel_t = opt("", "Every topic") + "".join(opt(t[0], t[1]) for t in TOPICS if any(c["topic"] == t[0] for c in cat))
    sel_m = opt("", "Every month") + "".join(opt(m, "%s %s" % (MONTHS[int(m[5:]) - 1], m[:4])) for m in months)
    ci = "".join('<li><span class="d">%s</span><a class="t" href="%s">CI-%03d</a> <span class="s">%s</span></li>' % (day(c["date"]), c["href"], c["n"], e(c["title"])) for c in checkins)
    po = "".join('<li><span class="d">%s</span><a class="t" href="%s">%s</a></li>' % (day(p["date"]), p["href"], e(p["title"])) for p in posts)
    body = """<header class="hero"><div class="wrap"><div class="plate metal screws"><span class="foot"></span>
<p class="eyebrow label etched">Orreryq &middot; the library</p><h1 class="etched">Every Lab Report</h1>
<p class="lcd screen scan phos">%d reports from five projects, newest first, each in a line. Filter them, or search their titles and summaries. Every page reads itself aloud: press <b>Read aloud</b> in its bar.</p>
<div class="cta"><a class="btn lit" href="series.html">Watch in order</a><a class="btn" href="../index.html#projects">Projects</a><a class="btn" href="#checkins">treadcore's check-ins</a></div>
</div></div></header>
<main id="main"><section class="sec"><div class="wrap">
<div class="filters"><select id="fp" aria-label="Project">%s</select><select id="ft" aria-label="Topic">%s</select><select id="fm" aria-label="Month">%s</select><input id="q" type="search" placeholder="Search titles and summaries" aria-label="Search"></div>
<p class="count" id="n"></p>
<ul class="rows" id="lib">%s</ul>
<h2 class="etched" id="checkins">treadcore's check-ins</h2>
<p>One report for each step of the brain: the intent, the decisions and their causes, the method, the results. %d in all.</p>
<details class="ci"><summary>Show all %d check-ins</summary><ul class="rows">%s</ul></details>
<h2 class="etched" id="posted">Posted on treadcore.org</h2>
<details class="ci"><summary>Show all %d</summary><ul class="rows">%s</ul></details>
</div></section></main>%s""" % (len(cat), sel_p, sel_t, sel_m, "".join(row(c, "docs") for c in cat), len(checkins), len(checkins), ci, len(posts), po, FILTER_JS)
    p = shell("Every Lab Report — Orreryq", "Every lab report of Orreryq, treadcore, Copal, Parliament Chess and Hearth, with a short summary each, a filter and a search.", "../", body, "docs/reports.html")
    return p


def project_page(p, cat, checkins, posts):
    slug, name, line, about, links = p
    cs = [c for c in cat if c["project"] == slug]
    rel = [c for c in cat if c["repo"] == "orrery" and c["key"] in RELATED.get(slug, [])]
    lk = "".join('<a class="btn%s" href="%s">%s</a>' % (" lit" if i == 0 else "", h, e(t)) for i, (t, h) in enumerate(links))
    lk += '<a class="btn" href="../reports.html#p=%s">In the library</a>' % slug if cs else ""
    topics = {}
    for c in cs:
        topics.setdefault(c["topic"], []).append(c)
    secs = ""
    for t in TOPICS:
        if t[0] in topics:
            secs += '<div class="shelf"><h3 class="etched">%s<small>%d</small></h3><ul class="rows">%s</ul></div>' % (e(t[1]), len(topics[t[0]]), "".join(row(c, "projects", False) for c in topics[t[0]]))
    if rel:
        secs += '<div class="shelf"><h3 class="etched">Where it is used</h3><ul class="rows">%s</ul></div>' % "".join(row(c, "projects") for c in rel)
    if slug == "treadcore":
        secs += '<div class="shelf"><h3 class="etched">Check-ins<small>%d</small></h3><ul class="rows">%s</ul><p><a href="../reports.html#checkins">All %d check-ins</a> &middot; <a href="https://treadcore.org/reports/">%d reports on treadcore.org</a></p></div>' % (
            len(checkins), "".join('<li><span class="d">%s</span><a class="t" href="../%s">CI-%03d</a> <span class="s">%s</span></li>' % (day(c["date"]), c["href"], c["n"], e(c["title"])) for c in checkins[:5]), len(checkins), len(posts))
    if not secs:
        secs = "<p>No lab reports yet.</p>"
    body = """<header class="hero"><div class="wrap"><div class="plate metal screws"><span class="foot"></span>
<p class="eyebrow label etched">Orreryq &middot; projects</p><h1 class="etched">%s</h1>
<p class="lcd screen scan phos">%s</p><div class="cta">%s</div></div></div></header>
<main id="main"><section class="sec"><div class="wrap">
<div class="head metal"><p class="prose3">%s</p></div>
%s</div></section></main>""" % (e(name), e(line), lk, e(about), secs)
    return shell("%s — Orreryq" % name, line, "../../", body, "docs/projects/%s.html" % slug)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".part", "w") as f:
        f.write(text)
    os.replace(path + ".part", path)


def main(argv):
    cat = catalog()
    checkins, posts = extras()
    write(os.path.join(DOCS, "catalog.json"), json.dumps({"written": datetime.date.today().isoformat(), "reports": cat,
                                                          "checkins": len(checkins), "posted": len(posts)}, indent=1, ensure_ascii=False) + "\n")
    now = now_lines()
    write(os.path.join(ROOT, "index.html"), landing(cat, checkins, now))
    write(os.path.join(DOCS, "reports.html"), library(cat, checkins, posts))
    for p in PROJECTS:
        write(os.path.join(DOCS, "projects", p[0] + ".html"), project_page(p, cat, checkins, posts))
    by = {}
    for c in cat:
        by[c["project"]] = by.get(c["project"], 0) + 1
    print("site: %d reports (%s), %d check-ins, %d posted; index.html, docs/reports.html, %d project pages"
          % (len(cat), ", ".join("%s %d" % (k, v) for k, v in sorted(by.items())), len(checkins), len(posts), len(PROJECTS)))


if __name__ == "__main__":
    main(sys.argv[1:])
