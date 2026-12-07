#!/usr/bin/env python3
"""form.py REPORT.md [--still] [--no-render] [--name NAME] -- give a lab report the form every video's report takes.

Paul, 6 December 2026 (~/.claude/CLAUDE.md, for every project on this computer): "Every time we make YouTube, it
should include our lab reports written IEEE style, with two diagrams per paragraph, animated and multi-pass, starting
with ELI5 for laymen, to the technical engineer with formulas. Then show test data and simulations. Show the summary
up front, with the title: TL;DR, Question, Summary, then the video. Von Glurt Approved. I want it a bit animated, with
UML showing outside in: the big picture, then drill down." And on 7 December, for all the reports: "apply the rules of
YouTube video, explainer with 2 diagrams per paragraph, fixing grammar and spelling. Of all the lab reports."

A report's form is written as data beside it, NAME/form.json, by whoever read the report (a person or Claude), and
this file puts it in the report: the words in the Markdown, the pictures beside it. It changes only what lies between
its own markers, so it can be run again after the form is changed, and it never touches the report's own argument.

    ## Abstract: TL;DR, Question, Summary       the report's "## Abstract" heading, renamed
    <!-- form:front -->                          the seal, TL;DR, Question, Summary, then the video
    <!-- /form:front -->
    **Abstract.** the report's own abstract, as it was
    <!-- form:passes -->                         after the abstract: the argument three times, each paragraph with
    ## Three Passes: ...                         its two animated UML diagrams (Figs. P1 to P6), outside in
    <!-- /form:passes -->
    ... the report's own sections ...
    <!-- form:data -->                           before the references: the measurements and a simulation (Fig. T1...)
    ## Test Data and Simulations
    <!-- /form:data -->
    ## References

form.json, as uml.py draws it (every diagram there):
  {"name", "category", "series_title", "one_line", "prereqs": [NAME, ...], "keywords": [...],
   "tldr", "question", "summary",
   "passes": [{"text": "...", "diagrams": [D, D]} x 3],          pass 1 for a five-year-old, 2 for everyone, 3 the engineer
   "data": {"text", "table": {"head": [...], "rows": [[...]]}?, "charts": [D, ...], "simulation": "..."}}

The pictures go in NAME/form/: p1..p6 (the passes) and t1.. (the data), each ID.mp4 (a silent loop) and ID.png (its
poster), and the fragments the Markdown pastes: seal.html, films.html, pass1-3.html, data.html. A picture is drawn
again only when its description changed (form/hashes.json). --still draws only the posters, to look at first.
"""
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import uml  # noqa: E402

ORRERY = os.path.dirname(os.path.dirname(HERE))
SEAL = os.path.join(ORRERY, "docs", "everything-read", "seal.html")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
PASSES = [("Like you are five.", "Pass 1"), ("For everyone.", "Pass 2"), ("For the engineer.", "Pass 3")]
PASSES_HEAD = "## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer"
DATA_HEAD = "## Test Data and Simulations"


def roman(n):
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s
            n -= v
    return out


def report_date(lines):
    for l in lines[1:8]:
        m = re.search(r"([0-9]{1,2}) ([A-Z][a-z]+) ([0-9]{4})", l)
        if m and m.group(2) in MONTHS:
            return int(m.group(1)), m.group(2), int(m.group(3))
    return None


def name_of(md, given=None):
    if given:
        return given
    base = os.path.basename(md)
    return base[:-len("-lab-report.md")] if base.endswith("-lab-report.md") else os.path.splitext(base)[0]


# ---- the pictures ---------------------------------------------------------------------------------------------------

def diagrams(spec):
    """Every diagram of the form, with its id, its pass and its figure label: P1..P6, then T1.."""
    out = []
    for k, p in enumerate(spec["passes"][:3]):
        for j, d in enumerate(p.get("diagrams", [])[:2]):
            d = dict(d, id="p%d" % (2 * k + j + 1), pass_no=k + 1, fig="P%d" % (2 * k + j + 1))
            out.append(d)
    for j, d in enumerate((spec.get("data") or {}).get("charts", [])[:3]):
        out.append(dict(d, id="t%d" % (j + 1), pass_no=0, fig="T%d" % (j + 1)))
    return out


def draw(spec, out, still=False):
    os.makedirs(out, exist_ok=True)
    hp = os.path.join(out, "hashes.json")
    hashes = json.load(open(hp)) if os.path.exists(hp) else {}
    made = []
    for d in diagrams(spec):
        nd = uml.normalized({k: v for k, v in d.items() if k not in ("pass_no", "fig")}, d["pass_no"])
        h = hashlib.sha1((json.dumps(nd, sort_keys=True) + open(uml.__file__).read()).encode()).hexdigest()[:16]
        have = os.path.exists(os.path.join(out, d["id"] + ".png")) and (still or os.path.exists(os.path.join(out, d["id"] + ".mp4")))
        if have and hashes.get(d["id"]) == h:
            continue
        uml.render_one(nd, out, still)
        if not still:
            hashes[d["id"]] = h
        made.append(d["id"])
    json.dump(hashes, open(hp, "w"), indent=1)
    return made


# ---- the fragments the Markdown pastes --------------------------------------------------------------------------------

def figure_pair(rel, ds):
    s = '<div class="plf" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin:1em 0">\n'
    for d in ds:
        s += ('<figure style="margin:0"><video autoplay muted loop playsinline preload="metadata" poster="%s/%s.png" '
              'style="width:100%%;border-radius:6px;background:#000" src="%s/%s.mp4"></video>\n'
              '<figcaption style="font:13px var(--cond);color:var(--dim);margin-top:6px">Fig. %s. %s</figcaption></figure>\n') % (
            rel, d["id"], rel, d["id"], d["fig"], html.escape(d.get("caption", "").strip()))
    return s + "</div>\n"


def seal(date):
    s = open(SEAL).read()
    if date:
        day, month, year = date
        s = s.replace("6 December 2026", "%d %s %d" % (day, month, year))
        s = s.replace("MMXXVI · XII · VI", "%s · %s · %s" % (roman(year), roman(MONTHS.index(month) + 1), roman(day)))
    return s


def films(docs, name, rel):
    """The video up front: the report's drawn film when it has one; otherwise the read-along itself, which the page
    plays here in the browser's voices (the YouTube copy is made by teleprompt.py and taken there by hand)."""
    film = os.path.join(docs, name, "film.mp4")
    if os.path.exists(film):
        poster = next((p for p in ("poster.png", "poster.jpg", "thumbnail.png") if os.path.exists(os.path.join(docs, name, p))), "")
        return ('<div class="plf" style="margin:1em 0">\n<figure style="margin:0"><video controls preload="metadata"%s '
                'style="width:100%%;border-radius:6px;background:#000" src="%s/film.mp4"></video>\n'
                '<figcaption style="font:13px var(--cond);color:var(--dim);margin-top:6px">The video: the report\'s film, drawn from its '
                'storyboard (silent here; its YouTube copy is spoken).</figcaption></figure>\n</div>\n') % (
            (' poster="%s/%s"' % (name, poster)) if poster else "", name)
    return ('<div class="form-video" style="margin:1.2em 0;padding:16px 18px;border:1px solid var(--line);border-radius:8px;'
            'display:flex;gap:16px;align-items:center;flex-wrap:wrap">'
            '<button type="button" class="tele-voice" onclick="window.teleprompt&amp;&amp;window.teleprompt.play({voice:true})" '
            'style="font:inherit;font-weight:600;padding:8px 16px;border-radius:6px;border:1px solid var(--accent);background:none;color:var(--ink);cursor:pointer">'
            '&#9654; Read this report aloud</button><div style="flex:1;min-width:240px;color:var(--dim);font-size:.92em">'
            'The video: this page, read aloud as it scrolls, every diagram played full screen. The button plays it here in your '
            'browser\'s voices; the YouTube copy is spoken by orrery\'s narrator.</div></div>\n')


def table_md(t):
    head = [str(c) for c in t.get("head", [])]
    rows = [[str(c) for c in r] for r in t.get("rows", [])]
    if not head:
        return ""
    clean = lambda c: c.replace("|", "\\|").replace("\n", " ")  # noqa: E731
    out = "| " + " | ".join(clean(c) for c in head) + " |\n|" + "|".join("---" for _ in head) + "|\n"
    for r in rows:
        out += "| " + " | ".join(clean(c) for c in (r + [""] * len(head))[:len(head)]) + " |\n"
    return out


# ---- the Markdown, between the markers -------------------------------------------------------------------------------

def between(text, tag, block, where):
    """Replace the block between <!-- form:TAG --> and <!-- /form:TAG -->, or put it where `where(text)` says."""
    a, b = "<!-- form:%s -->" % tag, "<!-- /form:%s -->" % tag
    block = "%s\n\n%s\n\n%s" % (a, block.strip("\n"), b)     # blank lines: a marker is never part of a paragraph
    if a in text and b in text:
        i, j = text.index(a), text.index(b) + len(b)
        return text[:i] + block + text[j:]
    return where(text, block)


def apply(md, spec, name, rel):
    text = open(md).read()
    lines = text.split("\n")
    # 1. the front: the seal, TL;DR, Question, Summary, then the video
    front = "!html(%s/seal.html)\n\n**TL;DR.** %s\n\n**Question.** %s\n\n**Summary.** %s\n\n!html(%s/films.html)" % (
        rel, spec["tldr"].strip(), spec["question"].strip(), spec["summary"].strip(), rel)

    def put_front(t, block):
        m = re.search(r"^## Abstract[^\n]*\n", t, re.M)
        if m:
            head = "## Abstract: TL;DR, Question, Summary\n"
            rest = t[m.end():]
            body = rest.lstrip("\n")
            first = body.split("\n", 1)[0]
            if first and not re.match(r"^(\||>|!|-|\*\*Abstract|\d+\.|```|#|<)", first) and not first.startswith("*"):
                body = "**Abstract.** " + body
            elif first.startswith("*") and not first.startswith("**"):
                body = "**Abstract.** " + body
            return t[:m.start()] + head + "\n" + block + "\n\n" + body
        m = re.search(r"^## ", t, re.M)
        at = m.start() if m else len(t)
        return t[:at] + "## Abstract: TL;DR, Question, Summary\n\n" + block + "\n\n" + t[at:]
    text = between(text, "front", front, put_front)
    # 2. the three passes, after the abstract
    ds = diagrams(spec)
    parts = [PASSES_HEAD, ""]
    for k, p in enumerate(spec["passes"][:3]):
        pair = [d for d in ds if d["pass_no"] == k + 1]
        figs = " and ".join("Fig. %s" % d["fig"] for d in pair)
        body = p["text"].strip()
        if figs and "Fig. P" not in body:
            body = body.rstrip() + " (%s.)" % figs.replace("Fig. P%d and Fig. P" % (2 * k + 1), "Figs. P%d and P" % (2 * k + 1))
        parts += ["**%s** %s" % (PASSES[k][0], body), "", "!html(%s/pass%d.html)" % (rel, k + 1), ""]
    passes = "\n".join(parts)

    def put_passes(t, block):
        m = re.search(r"^## Abstract[^\n]*\n", t, re.M)
        start = m.end() if m else 0
        n = re.search(r"^## ", t[start:], re.M)
        at = start + n.start() if n else len(t)
        return t[:at] + block + "\n\n" + t[at:]
    text = between(text, "passes", passes, put_passes)
    # 3. the test data and the simulations, before the references
    data = spec.get("data") or {}
    if data:
        parts = [DATA_HEAD, ""]
        if data.get("text"):
            parts += [data["text"].strip(), ""]
        if data.get("table"):
            parts += [table_md(data["table"]).rstrip(), ""]
        if [d for d in ds if d["pass_no"] == 0]:
            parts += ["!html(%s/data.html)" % rel, ""]
        if data.get("simulation"):
            parts += [data["simulation"].strip(), ""]
        block = "\n".join(parts)

        def put_data(t, block):
            m = re.search(r"^## References\s*$", t, re.M)
            at = m.start() if m else len(t.rstrip("\n")) + 1
            return t[:at].rstrip("\n") + "\n\n" + block + "\n\n" + t[at:]
        text = between(text, "data", block, put_data)
    open(md, "w").write(text if text.endswith("\n") else text + "\n")


def check(spec):
    bad = []
    for k in ("tldr", "question", "summary"):
        if not str(spec.get(k, "")).strip():
            bad.append("no %s" % k)
    if len(spec.get("passes", [])) != 3:
        bad.append("passes: %d, not 3" % len(spec.get("passes", [])))
    for k, p in enumerate(spec.get("passes", [])):
        if len(p.get("diagrams", [])) != 2:
            bad.append("pass %d has %d diagrams, not 2" % (k + 1, len(p.get("diagrams", []))))
        if not p.get("text", "").strip():
            bad.append("pass %d has no words" % (k + 1))
        for d in p.get("diagrams", []):
            if d.get("kind") not in uml.DRAW:
                bad.append("pass %d: kind %r" % (k + 1, d.get("kind")))
            if not d.get("caption"):
                bad.append("pass %d: a diagram without a caption" % (k + 1))
    return bad


def main(a):
    if not a:
        print(__doc__)
        sys.exit(2)
    md = a[0]
    opt = lambda k: a[a.index(k) + 1] if k in a else None  # noqa: E731
    name = name_of(md, opt("--name"))
    docs = os.path.dirname(os.path.abspath(md))
    spec_path = os.path.join(docs, name, "form.json")
    spec = json.load(open(spec_path))
    bad = check(spec)
    if bad:
        raise SystemExit("form.py: %s: %s" % (spec_path, "; ".join(bad)))
    out = os.path.join(docs, name, "form")
    rel = name + "/form"
    if "--no-render" not in a:
        made = draw(spec, out, "--still" in a)
        print("form: %s: drew %s" % (name, ", ".join(made) or "nothing new"))
    date = report_date(open(md).read().split("\n"))
    open(os.path.join(out, "seal.html"), "w").write(seal(date))
    open(os.path.join(out, "films.html"), "w").write(films(docs, name, rel))
    ds = diagrams(spec)
    for k in range(3):
        open(os.path.join(out, "pass%d.html" % (k + 1)), "w").write(figure_pair(rel, [d for d in ds if d["pass_no"] == k + 1]))
    data = [d for d in ds if d["pass_no"] == 0]
    if data:
        open(os.path.join(out, "data.html"), "w").write(figure_pair(rel, data))
    if "--still" not in a:
        apply(md, spec, name, rel)
        print("form: %s: the report has its front, its passes and its data" % md)


if __name__ == "__main__":
    main(sys.argv[1:])
