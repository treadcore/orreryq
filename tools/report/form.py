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
   "data": {"text", "table": {"head": [...], "rows": [[...]]}?, "charts": [D, ...], "simulation": "..."},
   "sections": [{"heading": "III. Results", "after": "first words of a paragraph"?, "diagrams": [D, D]}, ...],
   "corrections": [{"find": "exact words in the report", "note": "what is wrong, with the arithmetic"}, ...],
   "update": "what changed since the report was written, and where it is told"}

Paul, 7 December, after the first films: "We need many more diagrams per page, and corrections inline, maybe an update
paragraph if needed." So every section of the report's own body carries its diagrams too (Figs. S1...: two to a
section, one to a subsection), each placed after the paragraph it draws, between <!-- form:sN --> markers; a number that
does not add up keeps its place and is followed by *[Correction, DATE: ...]* (after its table, for a number in one); and
what later work changed is said in one **Update, DATE.** paragraph under the video, between <!-- form:update -->.

And: "Like it's a visual story. Add more intermittent reminders during the read, that show between paragraphs, and maybe
even a separation of the two concepts between two paragraphs as a separator." So each numbered section of the body opens
with a card of where we are (every section, this one lit; <!-- form:mapN -->), drawn from the headings with nothing to
write; and "bridges": [{"after": "first words of a paragraph", "done": "what was just told", "next": "what comes",
"icon": NAME}] put a separator after that paragraph (<!-- form:bN -->): an icon, "So far: ... Next: ...", which the
read-along says in its figure voice, as it says each card's "Where we are".

Paul, 7 December, the films being made: "We need to add more diagrams for every document we are about to record.
Every paragraph, add a diagram, maybe two." So "paragraphs": [{"after": "words of the paragraph", "diagrams": [D] or
[D, D]}, ...] (in form.json, or a list of them in NAME/paragraphs.json beside it, in the report's order) puts one or two
diagrams under each paragraph of the body (Figs. D1...; <!-- form:gN -->), half the column each, drawn at 640 by 360:
on the page they loop where they stand, and the read-along plays them in place as the page scrolls past while the
paragraph is read, neither zoomed nor captioned aloud, so a film grows by a breath a paragraph, not a minute.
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
    for k, p in enumerate(spec.get("passes", [])[:3]):
        for j, d in enumerate(p.get("diagrams", [])[:2]):
            d = dict(d, id="p%d" % (2 * k + j + 1), pass_no=k + 1, fig="P%d" % (2 * k + j + 1))
            out.append(d)
    for j, d in enumerate((spec.get("data") or {}).get("charts", [])[:3]):
        out.append(dict(d, id="t%d" % (j + 1), pass_no=0, fig="T%d" % (j + 1)))
    n = 0
    for i, sec in enumerate(spec.get("sections", [])):
        num = re.match(r"^([IVXL]+\.(?:[A-Z]\.)?|[0-9]+(?:\.[0-9]+)*\.?)\s", sec.get("heading", "") + " ")
        where = sec.get("_where") or (("Section " + num.group(1).rstrip(".")) if num else clip_words(plain(sec.get("heading", ""))))
        for j, d in enumerate(sec.get("diagrams", [])[:2]):
            n += 1
            d = dict(d, id="s%d%s" % (i + 1, "ab"[j]), pass_no=100 + i, fig="S%d" % n)
            d.setdefault("kicker", "%s · %s" % (where, uml.KIND_NAME[d.get("kind", "story")]))
            out.append(d)
    n = 0
    for i, par in enumerate(spec.get("paragraphs", [])):
        for j, d in enumerate(par.get("diagrams", [])[:2]):
            n += 1
            d = dict(d, id="g%d%s" % (i + 1, "ab"[j]), pass_no=1000 + i, fig="D%d" % n)
            d.setdefault("kicker", "%s · %s" % (par.get("_where") or "The body", uml.KIND_NAME[d.get("kind", "story")]))
            out.append(d)
    return out


def draw(spec, out, still=False):
    os.makedirs(out, exist_ok=True)
    hp = os.path.join(out, "hashes.json")
    hashes = json.load(open(hp)) if os.path.exists(hp) else {}
    made = []
    for d in diagrams(spec):
        nd = uml.normalized({k: v for k, v in d.items() if k not in ("pass_no", "fig")}, d["pass_no"])
        small = (640, 360) if d["pass_no"] >= 1000 else None
        h = hashlib.sha1((json.dumps(nd, sort_keys=True) + open(uml.__file__).read() + str(small)).encode()).hexdigest()[:16]
        have = os.path.exists(os.path.join(out, d["id"] + ".png")) and (still or os.path.exists(os.path.join(out, d["id"] + ".mp4")))
        if have and hashes.get(d["id"]) == h:
            continue
        uml.render_one(nd, out, still, small)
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
              '<figcaption style="font-family:var(--cond);font-size:var(--step--1);color:var(--dim);margin-top:6px">Fig. %s. %s</figcaption></figure>\n') % (
            rel, d["id"], rel, d["id"], d["fig"], html.escape(d.get("caption", "").strip()))
    return s + "</div>\n"


def figure_para(rel, ds):
    """A paragraph's diagrams, under it: two side by side, or one beside its caption; each half the column, playing
    where it stands (the read-along neither zooms to them nor reads their captions: class "pf")."""
    one = len(ds) == 1
    s = '<div class="plf pf" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin:.6em 0 1.2em">\n'
    for d in ds:
        vid = ('<video autoplay muted loop playsinline preload="metadata" poster="%s/%s.png" style="width:100%%;aspect-ratio:16/9;'
               'border-radius:6px;background:#000" src="%s/%s.mp4"></video>' % (rel, d["id"], rel, d["id"]))
        cap = ('<figcaption style="font-family:var(--cond);font-size:var(--step-%s);color:var(--dim);%s">Fig. %s. %s</figcaption>'
               % ("0" if one else "-1", "align-self:center" if one else "margin-top:6px", d["fig"], html.escape(d.get("caption", "").strip())))
        if one:
            s += ('<figure style="margin:0;grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));'
                  'gap:16px;align-items:center">%s\n%s</figure>\n' % (vid, cap))
        else:
            s += '<figure style="margin:0">%s\n%s</figure>\n' % (vid, cap)
    return s + "</div>\n"


def clip_words(h, n=40):
    """A heading short enough for a kicker, cut at a word ("What the toolkit brought wit" was a heading cut at 28)."""
    if len(h) <= n:
        return h
    return h[:n + 1].rsplit(" ", 1)[0].rstrip(",;:-–— ") + "…"


def where_of(text, find):
    """"Section IV" (or a heading's first words): the numbered section a paragraph stands in, for its kicker."""
    k = own_find(text, find)
    heads = [m for m in re.finditer(r"^(#{2,3}) +(.+?)\s*$", text[:max(0, k)], re.M)]
    for m in reversed(heads):
        h = plain(m.group(2))
        # a section's numeral is Roman (## IV.); a subsection's is a letter (### I. is the ninth, not Section I),
        # numbered only when it carries its section's numeral too (### IV.A.)
        sub = len(m.group(1)) == 3
        num = re.match(r"^([IVXL]+\.[A-Z]\.?|[0-9]+(?:\.[0-9]+)+\.?)\s" if sub else
                       r"^([IVXL]+\.|[0-9]+\.?)\s", h + " ")
        if num:
            return "Section " + num.group(1).rstrip(".")
        if not h.lower().startswith(("three passes", "test data", "abstract")):
            return clip_words(h)
    return "The body"


# A section is "## IV. Title", or "## Lab Report IV — Title" as Parliament Chess numbers its parts (8 December: its
# eleven sections had no "Where we are" cards).
SECTION = re.compile(r"^## +(?:(?:Lab Report|Part|Chapter) +(?=(?:[IVXL]+|[0-9]+)\b(?!\.))|(?=(?:[IVXL]+|[0-9]+)\.))"
                     r"((?:[IVXL]+|[0-9]+)\.?)(?:\s*[\u2014\u2013:-])? +(.+?)\s*$", re.M)
ORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"]
TEENS = ["thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth", "nineteenth"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def ordinal(n):
    """An ordinal in words, as the card is read aloud: "the twenty-first of 23" (8 December: the brain's part 1 has 23
    sections, and past twelve the card said "21th")."""
    if n <= 12:
        return ORD[n - 1]
    if n < 20:
        return TEENS[n - 13]
    if n < 100:
        t, o = divmod(n, 10)
        return TENS[t][:-1] + "ieth" if o == 0 else TENS[t] + "-" + ORD[o - 1]
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def body_sections(text):
    """The report's own numbered sections (I., II. ... or 1., 2. ...), outside the blocks this file wrote."""
    spans = [(m.start(), text.find("<!-- /form:%s -->" % m.group(1), m.end())) for m in re.finditer(r"<!-- form:([a-z0-9]+) -->", text)]
    return [m for m in SECTION.finditer(text) if not any(a <= m.start() < b for a, b in spans if b > 0)]


def plain(s):
    """A heading's words without its Markdown: `code`, **bold**, *italic*, [text](link)."""
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    # An underscore inside a name is the name's (IX. `w_smooth`, split: the card said "wsmooth", 8 December).
    return re.sub(r"(?<!\w)_|_(?!\w)", "", re.sub(r"[`*]", "", s)).strip()


def section_map(secs, k):
    """Where we are: every section a pill, this one lit; for a long report the nearest seven."""
    n = len(secs)
    lo = max(0, min(k - 3, n - 7)) if n > 7 else 0
    show = list(range(lo, min(n, lo + 7)))
    w = 1200.0 / len(show)
    g = ""
    for j, i in enumerate(show):
        num, title = secs[i]
        x = j * w
        on = i == k
        short = title if len(title) <= int(w / 11) else title[:max(4, int(w / 11) - 1)].rstrip() + "…"
        g += ('<rect x="%.1f" y="8" width="%.1f" height="80" rx="10" style="fill:%s;stroke:var(--accent);stroke-width:%s;opacity:%s"/>'
              % (x + 4, w - 8, "var(--accent)" if on else "none", "2" if on else "1", "1" if on or i < k else ".45"))
        g += ('<text x="%.1f" y="42" text-anchor="middle" style="font:700 26px var(--cond);fill:%s">%s</text>'
              % (x + w / 2, "var(--base)" if on else "var(--ink)", html.escape(num.rstrip("."))))
        g += ('<text x="%.1f" y="70" text-anchor="middle" style="font:500 16px var(--cond);fill:%s">%s</text>'
              % (x + w / 2, "var(--base)" if on else "var(--dim)", html.escape(short)))
    num, title = secs[k]
    nth = ordinal(k + 1)
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
    cap = "Where we are: Section %s, %s, the %s of %s." % (num.rstrip("."), title.rstrip("."), nth, words[n] if n < len(words) else n)
    return ('<figure class="tele-map" style="margin:.6em 0 1.4em"><svg viewBox="0 0 1200 96" width="100%%" role="img" aria-label="%s">%s</svg>'
            '<figcaption style="font:600 var(--step--1) var(--mono);letter-spacing:.06em;color:var(--accent);margin-top:6px">%s</figcaption></figure>\n'
            % (html.escape(cap), g, html.escape(cap)))


def bridge(b):
    """A separator between two paragraphs: what was just told, and what comes."""
    ic = uml.icon(b.get("icon", "arrow"), 32, 32, 52, "currentColor")
    cap = "So far: %s. Next: %s." % (b["done"].strip().rstrip("."), b["next"].strip().rstrip("."))
    return ('<figure class="tele-bridge" style="margin:1.8em 0;padding:14px 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);'
            'display:flex;align-items:center;gap:18px"><svg viewBox="0 0 64 64" width="56" height="56" style="flex:none;color:var(--accent)" aria-hidden="true">%s</svg>'
            '<figcaption style="font:600 var(--step-0) var(--cond);color:var(--ink);margin:0">%s</figcaption></figure>\n' % (ic, html.escape(cap)))


def seal(date):
    s = open(SEAL).read()
    if date:
        day, month, year = date
        s = s.replace("6 December 2026", "%d %s %d" % (day, month, year))
        s = s.replace("MMXXVI · XII · VI", "%s · %s · %s" % (roman(year), roman(MONTHS.index(month) + 1), roman(day)))
    return s


def films(docs, name, rel, where=None, path=None):
    """The video up front: the report's drawn film when it has one; otherwise the read-along itself, which the page
    plays here in the browser's voices (the YouTube copy is made by teleprompt.py and taken there by hand). A film kept
    in a folder of another name is named by form.json's "film_dir" (calber-ssd's is docs/calber-disks/film.mp4); one
    kept under another file name by form.json's "film", a path beside the report (Parliament Chess's is
    media/parliament_chess.mp4)."""
    name = where or name
    film = os.path.join(docs, name, "film.mp4")
    if path and os.path.exists(os.path.join(docs, path)):
        name, film = os.path.dirname(path), os.path.join(docs, path)
    if os.path.exists(film):
        poster = next((p for p in ("poster.png", "poster.jpg", "thumbnail.png") if os.path.exists(os.path.join(docs, name, p))), "")
        return ('<div class="plf" style="margin:1em 0">\n<figure style="margin:0"><video controls preload="metadata"%s '
                'style="width:100%%;border-radius:6px;background:#000" src="%s"></video>\n'
                '<figcaption style="font-family:var(--cond);font-size:var(--step--1);color:var(--dim);margin-top:6px">The video: the report\'s film, drawn from its '
                'storyboard (silent here; its YouTube copy is spoken).</figcaption></figure>\n</div>\n') % (
            (' poster="%s/%s"' % (name, poster)) if poster else "", os.path.relpath(film, docs))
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
    ds = diagrams(spec)
    if not spec.get("native"):
        text = the_form(text, spec, rel, ds)
    text = the_body(text, spec, rel, ds)
    open(md, "w").write(text if text.endswith("\n") else text + "\n")


def the_form(text, spec, rel, ds):
    """The front, the passes and the data (a report whose form was written by hand, "native", keeps its own)."""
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
    parts = [PASSES_HEAD, ""]
    for k, p in enumerate(spec["passes"][:3]):
        pair = [d for d in ds if d["pass_no"] == k + 1]
        figs = " and ".join("Fig. %s" % d["fig"] for d in pair)
        body = p["text"].strip()
        if figs and "Fig. P" not in body and "Figs. P" not in body:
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
            # before the references, whatever the heading calls them ("VII. Acknowledgment and References", 7 December)
            m = re.search(r"^## (?:[^\n]*\s)?(?:References|Links)\s*$", t, re.M)
            at = m.start() if m else len(t.rstrip("\n")) + 1
            return t[:at].rstrip("\n") + "\n\n" + block + "\n\n" + t[at:]
        text = re.sub(r"\n*<!-- form:data -->.*?<!-- /form:data -->\n*", "\n\n", text, flags=re.S)   # placed afresh each run
        text = between(text, "data", block, put_data)
    return text


def the_body(text, spec, rel, ds):
    """The update under the video, the sections' diagrams, the corrections inline."""
    # 4. the update, under the video
    if (spec.get("update") or "").strip():
        upd = "**Update, %s.** %s" % (today(), spec["update"].strip())

        def put_update(t, block):
            b = "<!-- /form:front -->"
            at = t.index(b) + len(b) if b in t else 0
            return t[:at] + "\n\n" + block + "\n\n" + t[at:].lstrip("\n")
        text = between(text, "update", upd, put_update)
    # 5. the sections' diagrams, each after the paragraph it draws. The blocks keyed by their place in a list (sN, bN,
    # gN) are taken out and put back every time: one added in the middle of a list renumbers those after it, and a
    # block left where it was would carry the next one's pictures (7 December).
    text = re.sub(r"\n*<!-- form:([sbg][0-9]+) -->.*?<!-- /form:\1 -->\n*", "\n\n", text, flags=re.S)
    for i, sec in enumerate(spec.get("sections", [])):
        if not [d for d in ds if d["pass_no"] == 100 + i]:
            continue
        tag = "s%d" % (i + 1)

        def put_sec(t, block, sec=sec):
            m = re.search(r"^#{2,4} +" + re.escape(sec["heading"].strip()) + r"[ \t]*$", t, re.M)
            if not m:
                heads = re.findall(r"^#{2,4} +(.+)$", t, re.M)
                raise SystemExit("form.py: no heading %r; the report's are: %s" % (sec["heading"], " | ".join(heads)))
            at = block_end(t, m.end(), sec.get("after"))
            return t[:at] + "\n\n" + block + "\n\n" + t[at:].lstrip("\n")
        text = between(text, tag, "!html(%s/%s.html)" % (rel, tag), put_sec)
    # 6. where we are, at the head of each numbered section; and the bridges between paragraphs
    secs = [(m.group(1), m.group(2)) for m in body_sections(text)]
    if len(secs) >= 2:
        for k in range(len(secs)):
            def put_map(t, block, k=k):
                m = body_sections(t)[k]
                return t[:m.end()] + "\n\n" + block + "\n\n" + t[m.end():].lstrip("\n")
            text = between(text, "map%d" % (k + 1), "!html(%s/map%d.html)" % (rel, k + 1), put_map)
    for k, b in enumerate(spec.get("bridges", [])):
        def put_bridge(t, block, b=b):
            i = own_find(t, b["after"])
            if i < 0:
                raise SystemExit("form.py: bridge: paragraph %r is not in the report's own text" % b["after"][:60])
            at = past(t, block_end(t, t.rfind("\n", 0, i) + 1), "[sg][0-9]+")   # after the paragraph's own diagrams
            return t[:at] + "\n\n" + block + "\n\n" + t[at:].lstrip("\n")
        text = between(text, "b%d" % (k + 1), "!html(%s/b%d.html)" % (rel, k + 1), put_bridge)
    # 6b. a diagram or two under each paragraph (Paul, 7 December: "every paragraph, add a diagram, maybe two")
    for i, par in enumerate(spec.get("paragraphs", [])):
        if not [d for d in ds if d["pass_no"] == 1000 + i]:
            continue

        def put_par(t, block, par=par):
            k = own_find(t, par["after"])
            if k < 0:
                raise SystemExit("form.py: paragraph %r is not in the report's own text" % par["after"][:60])
            ls = t.rfind("\n", 0, k) + 1
            if t.startswith("```", ls) or t.count("\n```", 0, ls) % 2:    # a code listing's line: under the listing
                j = t.find("\n```", ls + 3)
                at = len(t) if j < 0 else (t.find("\n", j + 4) if t.find("\n", j + 4) >= 0 else len(t))
            elif t[ls:ls + 1] == "#":
                raise SystemExit("form.py: paragraph %r is in a heading: anchor it in prose, a list, a table or code" % par["after"][:60])
            elif t[ls:ls + 1] == "|":          # a table's row: under the whole table
                at = ls
                while True:
                    nl = t.find("\n", at)
                    if nl < 0 or t[nl + 1:nl + 2] != "|":
                        at = len(t) if nl < 0 else nl
                        break
                    at = nl + 1
            else:
                at = block_end(t, ls)
            at = past(t, at, "[sg][0-9]+")   # after the section's own diagrams (outside in), and in order in one table
            return t[:at] + "\n\n" + block + "\n\n" + t[at:].lstrip("\n")
        text = between(text, "g%d" % (i + 1), "!html(%s/g%d.html)" % (rel, i + 1), put_par)
    # 7. the corrections, where the number stands
    text = CORR.sub("", text)
    for c in spec.get("corrections", []):
        find, note = c["find"], " ".join(c["note"].split()).replace("]*", "]")
        k = own_find(text, find)
        if k < 0:
            raise SystemExit("form.py: correction: %r is not in the report's own text" % find[:60])
        say = "*[Correction, %s: %s]*" % (today(), note)
        ls = text.rfind("\n", 0, k) + 1
        if text[ls:ls + 1] == "|":           # in a table: after the table, as its own paragraph
            e = ls
            while True:
                nl = text.find("\n", e)
                if nl < 0 or not text[nl + 1:nl + 2] == "|":
                    e = len(text) if nl < 0 else nl
                    break
                e = nl + 1
            text = text[:e] + "\n\n" + say + "\n" + text[e:]
        else:
            k += len(find)
            text = text[:k] + " " + say + text[k:]
    return re.sub(r"\n{3,}", "\n\n", text)


CORR = re.compile(r"(\n\n\*\[Correction, [0-9]{1,2} [A-Z][a-z]+ [0-9]{4}: [^\n]*?\]\*(?=\n)| \*\[Correction, [0-9]{1,2} [A-Z][a-z]+ [0-9]{4}: [^\n]*?\]\*)")


def past(t, at, tags):
    """Past the blocks this file wrote right at `at` whose tags match `tags` (a regular expression)."""
    while True:
        m = re.match(r"\s*<!-- form:(%s) -->" % tags, t[at:])
        if not m:
            return at
        e = t.find("<!-- /form:%s -->" % m.group(1), at)
        if e < 0:
            return at
        at = e + len("<!-- /form:%s -->" % m.group(1))


def own_find(t, find):
    """The first place `find` stands in the report's own words, outside every block this file wrote."""
    spans = [(m.start(), t.find("<!-- /form:%s -->" % m.group(1), m.end())) for m in re.finditer(r"<!-- form:([a-z0-9]+) -->", t)]
    k = t.find(find)
    while k >= 0:
        if not any(a <= k < b for a, b in spans if b > 0):
            return k
        k = t.find(find, k + 1)
    return -1


def today():
    import time
    t = time.localtime()
    return "%d %s %d" % (t.tm_mday, MONTHS[t.tm_mon - 1], t.tm_year)


def block_end(t, i, after=None):
    """Where the paragraph (or list, table or code) that follows position i ends; with `after`, the block that starts
    with those words. Before a subheading when the section opens with one."""
    if after:
        k = t.find(after, i)
        if k < 0:
            raise SystemExit("form.py: section paragraph %r is not in the report" % after[:60])
        i = t.rfind("\n", 0, k) + 1
    else:
        # Past blank lines and past any block this file wrote there (a "Where we are" card under the heading): a
        # section's diagrams placed inside a card's markers were lost when the card was written again (7 December).
        while True:
            while t[i:i + 1] == "\n":
                i += 1
            m = re.match(r"<!-- form:([a-z0-9]+) -->", t[i:])
            if not m:
                break
            e = t.find("<!-- /form:%s -->" % m.group(1), i)
            if e < 0:
                break
            i = e + len("<!-- /form:%s -->" % m.group(1))
        if t[i:i + 1] == "#":
            return i
    if t.startswith("```", i):
        j = t.find("\n```", i + 3)
        j = t.find("\n", j + 4) if j >= 0 else len(t)
        return len(t) if j < 0 else j
    j = t.find("\n\n", i)
    return len(t) if j < 0 else j


def check(spec):
    bad = []
    if spec.get("native"):
        spec = dict(spec, tldr="-", question="-", summary="-", passes=[{"text": "-", "diagrams": [{"kind": "story", "caption": "-"}] * 2}] * 3)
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
    for k, sec in enumerate(spec.get("sections", [])):
        if not sec.get("heading"):
            bad.append("section %d has no heading" % (k + 1))
        for d in sec.get("diagrams", []):
            if d.get("kind") not in uml.DRAW:
                bad.append("section %r: kind %r" % (sec.get("heading"), d.get("kind")))
            if not d.get("caption"):
                bad.append("section %r: a diagram without a caption" % sec.get("heading"))
    for k, par in enumerate(spec.get("paragraphs", [])):
        if not par.get("after"):
            bad.append("paragraph %d has no after" % (k + 1))
        if not 1 <= len(par.get("diagrams", [])) <= 2:
            bad.append("paragraph %d (%r) has %d diagrams, not one or two" % (k + 1, par.get("after", "")[:30], len(par.get("diagrams", []))))
        for d in par.get("diagrams", []):
            if d.get("kind") not in uml.DRAW:
                bad.append("paragraph %d: kind %r" % (k + 1, d.get("kind")))
            if not d.get("caption"):
                bad.append("paragraph %d: a diagram without a caption" % (k + 1))
    for c in spec.get("corrections", []):
        if not (c.get("find") and c.get("note")):
            bad.append("a correction without find and note")
    for b in spec.get("bridges", []):
        if not (b.get("after") and b.get("done") and b.get("next")):
            bad.append("a bridge without after, done and next")
        if b.get("icon") and b["icon"] not in uml.ICONS:
            bad.append("bridge icon %r is not one of uml.py's" % b["icon"])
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
    extra = os.path.join(docs, name, "paragraphs.json")
    if os.path.exists(extra):
        spec["paragraphs"] = spec.get("paragraphs", []) + json.load(open(extra))
    text0 = open(md).read()
    for par in spec.get("paragraphs", []):
        par["_where"] = where_of(text0, par.get("after") or "\x00")
    # A section of the form whose heading is a ### with a bare letter numeral (### I., the ninth subsection) is not
    # Section I, nor a "### 1." Section 1: its kicker is its heading (8 December: The Known Tree's "### I." and
    # treadcore's fleet report's "### 1." were labeled as sections).
    levels = {plain(m.group(2)): len(m.group(1)) for m in re.finditer(r"^(#{2,3}) +(.+?)\s*$", text0, re.M)}
    for sec in spec.get("sections", []):
        h = plain(sec.get("heading", ""))
        if levels.get(h) == 3 and re.match(r"^(?:[IVXL]+|[0-9]+)\.\s", h + " "):
            sec["_where"] = clip_words(h)
    bad = check(spec)
    if bad:
        raise SystemExit("form.py: %s: %s" % (spec_path, "; ".join(bad)))
    out = os.path.join(docs, name, "form")
    rel = name + "/form"
    if "--no-render" not in a:
        made = draw(spec, out, "--still" in a)
        print("form: %s: drew %s" % (name, ", ".join(made) or "nothing new"))
    date = report_date(open(md).read().split("\n"))
    if not spec.get("native"):
        open(os.path.join(out, "seal.html"), "w").write(seal(date))
        open(os.path.join(out, "films.html"), "w").write(films(docs, name, rel, spec.get("film_dir"), spec.get("film")))
    ds = diagrams(spec)
    for k in range(3 if not spec.get("native") else 0):
        open(os.path.join(out, "pass%d.html" % (k + 1)), "w").write(figure_pair(rel, [d for d in ds if d["pass_no"] == k + 1]))
    data = [d for d in ds if d["pass_no"] == 0]
    if data:
        open(os.path.join(out, "data.html"), "w").write(figure_pair(rel, data))
    for i in range(len(spec.get("sections", []))):
        sd = [d for d in ds if d["pass_no"] == 100 + i]
        if sd:
            open(os.path.join(out, "s%d.html" % (i + 1)), "w").write(figure_pair(rel, sd))
    secs = [(m.group(1), plain(m.group(2))) for m in body_sections(open(md).read())]
    for k in range(len(secs) if len(secs) >= 2 else 0):
        open(os.path.join(out, "map%d.html" % (k + 1)), "w").write(section_map(secs, k))
    for k, b in enumerate(spec.get("bridges", [])):
        open(os.path.join(out, "b%d.html" % (k + 1)), "w").write(bridge(b))
    keep = {d["id"] for d in ds}                # a list renumbered leaves pictures and fragments no block points at
    for f in os.listdir(out):
        m = re.match(r"^(g[0-9]+)([ab])?\.(png|mp4|html)$", f)
        if m and ((m.group(2) and m.group(1) + m.group(2) not in keep) or (not m.group(2) and m.group(1) + "a" not in keep)):
            os.remove(os.path.join(out, f))
    for i in range(len(spec.get("paragraphs", []))):
        gd = [d for d in ds if d["pass_no"] == 1000 + i]
        if gd:
            open(os.path.join(out, "g%d.html" % (i + 1)), "w").write(figure_para(rel, gd))
    if "--still" not in a:
        apply(md, spec, name, rel)
        print("form: %s: the report has its front, its passes, its data, %d section diagrams, %d corrections%s" % (
            md, sum(1 for d in ds if 100 <= d["pass_no"] < 1000), len(spec.get("corrections", [])), ", an update" if spec.get("update") else "")
            + ", %d bridges, %d paragraph diagrams under %d paragraphs" % (len(spec.get("bridges", [])), sum(1 for d in ds if d["pass_no"] >= 1000),
                                                                        len(spec.get("paragraphs", []))))


if __name__ == "__main__":
    main(sys.argv[1:])
