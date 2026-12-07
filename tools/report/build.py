#!/usr/bin/env python3
"""build.py REPORT.md OUT.html [SHORT [EYEBROW]] -- a lab report as a page.

all.sh builds every one, each with its eyebrow (the small line over the
title).

SHORT is the browser tab's title, a few words (the report's own title up
to its colon by default). The page links back to docs/index.html, where
every report is listed. The converter for the Markdown the reports use
(headings, paragraphs, nested lists, tables, fenced code, block quotes,
images, inline code, bold, italic, links; images embedded) is md.py beside
this file, which chapters.py shares for a book of chapters.
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md import Doc, inline  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
BASE = os.path.dirname(os.path.abspath(SRC))
lines = open(SRC).read().split("\n")

# The masthead: the title, the format line, the copyright, the companions.
title = lines[0].lstrip("# ").strip()
body_start = next(i for i, l in enumerate(lines) if l.startswith("## Abstract"))
doc = Doc(BASE)
front = doc.blocks(lines[1:body_start])
main = doc.blocks(lines[body_start:])
main = main.replace("</section>", "", 1) + "</section>"
toc = doc.toc

nav = "".join('<a href="#%s">%s</a>' % (sid, html.escape(re.sub(r"^([IVX]+)\.\s.*", r"\1", t) if re.match(r"^[IVX]+\.", t) else t.split(":")[0].split(".")[0])) for sid, t in toc)
toc_list = "".join('<li><a href="#%s">%s</a></li>' % (sid, inline(t)) for sid, t in toc)

page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html")).read()
short = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else re.sub(r"`", "", title.split(":")[0]).strip()
eyebrow = sys.argv[4] if len(sys.argv) > 4 else "Orreryq · lab report"
page = page.replace("{{SHORT}}", html.escape(short)).replace("{{EYEBROW}}", html.escape(eyebrow)).replace("{{TITLE}}", inline(title)).replace("{{FRONT}}", front).replace("{{NAV}}", nav)
# The footer names the report's own date and source. Until 6 December it was a fixed line from the first report
# (28 October, the AppKit one), so every page said it was that report.
when = next((m.group(1) for l in lines[1:6] for m in [re.search(r"·\s*([0-9]{1,2} [A-Z][a-z]+ [0-9]{4})\*?\s*$", l)] if m), "")
foot = "Paul Richeson%s. MIT licensed. The Markdown original: <code>%s</code>." % (", " + when if when else "", html.escape(os.path.basename(SRC)))
# The bar names the project the page belongs to (orrery's reports, and treadcore's, Copal's and Parliament Chess's
# built by the same page: tools/report/produce.py sets these).
page = page.replace("{{BRAND}}", html.escape(os.environ.get("REPORT_BRAND", "Orreryq"))).replace("{{HOME}}", html.escape(os.environ.get("REPORT_HOME", "index.html")))
page = page.replace("{{TOC}}", toc_list).replace("{{MAIN}}", main).replace("{{FOOTER}}", foot)
open(OUT, "w").write(page)
print("wrote", OUT, len(page), "bytes;", len(toc), "sections")
