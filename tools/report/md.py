#!/usr/bin/env python3
"""md.py: the Markdown the lab reports use, as HTML -- the converter that build.py (one report, one
page) and chapters.py (a book: an index and a page a chapter) share.

Headings, paragraphs, nested lists, tables, fenced code, block quotes, images (embedded), inline code,
bold, italic, links, and two things of our own: `!html(path)` pastes a figure drawn by a script as it is,
and a paragraph in *asterisks* alone is a note. A `Doc` keeps the table of contents its ## headings make,
so a page can set a sticky bar of section numerals from it. It was build.py's body until 2 November 2026;
the output is the same byte for byte, which all.sh run before and after proved."""
import base64
import html
import os
import re
import sys

ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def slug(t):
    t = re.sub(r"`|\*", "", t)
    m = re.match(r"^([IVX]+)\.\s+(.*)", t)
    if m:
        return "s" + m.group(1).lower()
    m = re.match(r"^Appendix ([A-Z])", t)
    if m:
        return "appendix-" + m.group(1).lower()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40]


# A picture inside a line (a table's cell, most often), drawn by the Doc being converted; None outside one.
IMAGE = None


def inline(t):
    codes = []

    def pic(m):
        # Pictures side by side in a table (19 November: the Orrery Q report's pages in pairs) were left as
        # "!" and a link; a cell's picture is the picture.
        try:
            # As wide as its cell: a picture's own width would set the column's, and two side by side overflow the page.
            codes.append(IMAGE(m.group(1), m.group(2)).replace("<img ", '<img style="width:100%" ', 1))
        except OSError:
            return m.group(0)          # a picture that is not there stays a link, as it was
        return "\x00%d\x00" % (len(codes) - 1)

    def keep(m):
        # A pipe escaped so a table cell does not split there is still a pipe in the command shown.
        codes.append("<code>%s</code>" % html.escape(m.group(1).replace("\\|", "|")))
        return "\x00%d\x00" % (len(codes) - 1)

    # A code span fenced by two backticks may hold one (Legacy BIOS's GRUB line "Booting `Copal...'", 8 December),
    # as Markdown allows; with one backtick it ran on to the next code span.
    t = re.sub(r"``\s?(.+?)\s?``", keep, t)
    t = re.sub(r"`([^`]+)`", keep, t)
    # A character escaped so it is not markup (Table IV's "\*" footnote mark in Fully Loaded, 8 December) is the
    # character, as Markdown has it; it showed its backslash and ended the italics it stood in.
    t = re.sub(r"\\([*_\[\]#])", lambda m: (codes.append(m.group(1)), "\x00%d\x00" % (len(codes) - 1))[1], t)
    if IMAGE is not None:
        t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", pic, t)
    t = t.replace("\\|", "|")
    t = html.escape(t, quote=False)
    # A link's address may hold a pair of parentheses, as Wikipedia's do: Chess_(game) (8 December: Parliament Chess).
    t = re.sub(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    # ~~struck~~ is struck through, as Markdown has it (8 December: The Endless Siege's Section VII showed the "~~").
    t = re.sub(r"~~(?!\s)(.+?)(?<!\s)~~", r"<del>\1</del>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], t)


class Doc:
    """One document's converter. Images and `!html` figures are read relative to `base`; `toc`
    collects (id, text) of each ## heading as blocks() meets it, in order."""

    def __init__(self, base):
        global IMAGE
        self.base = base
        self.toc = []
        IMAGE = self.image

    def image(self, alt, path):
        data = base64.b64encode(open(os.path.join(self.base, path), "rb").read()).decode()
        # The type by the file's extension: a photograph is a JPEG, and a browser told "png" for one must guess.
        ext = os.path.splitext(path)[1].lower()
        mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".svg": "image/svg+xml", ".webp": "image/webp"}.get(ext, "image/png")
        return '<img alt="%s" src="data:%s;base64,%s">' % (html.escape(alt), mime, data)

    def blocks(self, ls):
        # An image whose alt text wraps onto the next line is one image (8 December: The Desktop Is the Site's six
        # screenshots showed as text, and the voice read them).
        if any("![" in x for x in ls):
            ls = re.sub(r"!\[[^\]]*\]\([^)]*\)", lambda m: re.sub(r"\s*\n\s*", " ", m.group(0)), "\n".join(ls)).split("\n")
        out = []
        i = 0
        while i < len(ls):
            ln = ls[i]
            s = ln.strip()
            if not s:
                i += 1
                continue
            # A marker for a tool (<!-- form:front --> and the like, tools/report/form.py): not shown.
            if s.startswith("<!--") and s.endswith("-->"):
                i += 1
                continue
            # A figure drawn by a script, as it is: !html(path), relative to the report.
            m = re.match(r"^!html\((.+)\)$", s)
            if m:
                out.append(open(os.path.join(self.base, m.group(1))).read())
                i += 1
                continue
            # A listing indented four spaces, after a blank line and not under a list, is code, as Markdown has it
            # (8 December: F15 on calber ran three commands into one paragraph; the hearth reports' equations lost
            # their alignment).
            if re.match(r"(?: {4}|\t)(?![ \t]*(?:[-*+]|\d+[.)])\s)", ln) and (i == 0 or not ls[i - 1].strip()) \
                    and not (out and re.match(r"<[uo]l\b", out[-1])):
                j, body = i, []
                while j < len(ls) and (re.match(r" {4}|\t", ls[j]) or (not ls[j].strip() and j + 1 < len(ls) and re.match(r" {4}|\t", ls[j + 1]))):
                    body.append(ls[j][4:] if ls[j].startswith("    ") else ls[j][1:])
                    j += 1
                out.append('<div class="code" class="diagram"><pre><code>%s</code></pre></div>' % html.escape("\n".join(b.rstrip() for b in body)))
                i = j
                continue
            if s.startswith("```"):
                lang = s[3:].strip()
                j = i + 1
                body = []
                while j < len(ls) and not ls[j].strip().startswith("```"):
                    body.append(ls[j])
                    j += 1
                cls = ' class="diagram"' if not lang else ""
                label = '<span class="lang">%s</span>' % lang if lang else ""
                out.append('<div class="code"%s>%s<pre><code>%s</code></pre></div>' % (cls, label, html.escape("\n".join(body))))
                i = j + 1
                continue
            if s == "---":
                i += 1
                continue
            # #### and deeper are headings too (8 December: Copal's first lab report showed "#### Step 1" with its hashes,
            # and the voice read them).
            m = re.match(r"^(#{1,6})\s+(.*)", s)
            if m:
                n, text = len(m.group(1)), m.group(2)
                if n == 1:
                    out.append("<h1>%s</h1>" % inline(text))
                else:
                    sid = slug(text)
                    if n == 2:
                        self.toc.append((sid, re.sub(r"`", "", text)))
                        out.append('</section><section id="%s"><h2>%s</h2>' % (sid, inline(text)))
                    else:
                        out.append('<h%d id="%s">%s</h%d>' % (n, sid, inline(text), n))
                i += 1
                continue
            # One image or several on a line, side by side in one figure.
            pics = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", s)
            m = pics and re.fullmatch(r"(\s*!\[[^\]]*\]\([^)]+\))+\s*", s)
            if m:
                cap = ""
                j = i + 1
                while j < len(ls) and not ls[j].strip():
                    j += 1
                if j < len(ls) and ls[j].strip().startswith("*Fig."):
                    cl = []
                    while j < len(ls) and ls[j].strip():
                        cl.append(ls[j].strip())
                        j += 1
                    cap = "<figcaption>%s</figcaption>" % inline(" ".join(cl).strip("*"))
                    i = j
                else:
                    i += 1
                out.append("<figure>%s%s</figure>" % ("".join(self.image(alt, p) for alt, p in pics), cap))
                continue
            if s.startswith("|"):
                rows = []
                while i < len(ls) and ls[i].strip().startswith("|"):
                    rows.append(ls[i].strip())
                    i += 1
                cells = [re.split(r"(?<!\\)\|", r.strip("|")) for r in rows]
                head, body = cells[0], [c for c in cells[2:]]
                empty_head = all(not h.strip() for h in head)
                t = ['<div class="table"><table>']
                if not empty_head:
                    t.append("<thead><tr>%s</tr></thead>" % "".join("<th>%s</th>" % inline(h.strip()) for h in head))
                t.append("<tbody>")
                for r in body:
                    t.append("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c.strip()) for c in r))
                t.append("</tbody></table></div>")
                out.append("".join(t))
                continue
            if s.startswith(">"):
                q = []
                while i < len(ls) and ls[i].strip().startswith(">"):
                    q.append(ls[i].strip()[1:].strip())
                    i += 1
                out.append("<blockquote><p>%s</p></blockquote>" % inline(" ".join(q)))
                continue
            m = ITEM.match(ln)
            if m:
                base = len(m.group(1))
                ordered = m.group(2)[0].isdigit()
                items = []
                while i < len(ls):
                    mm = ITEM.match(ls[i])
                    if mm and len(mm.group(1)) == base:
                        items.append([mm.group(3)])
                        i += 1
                        continue
                    if ls[i].strip() and (len(ls[i]) - len(ls[i].lstrip())) > base:
                        items[-1].append(ls[i][base + (3 if ordered else 2):] if True else ls[i])
                        i += 1
                        continue
                    if not ls[i].strip() and i + 1 < len(ls) and ITEM.match(ls[i + 1]) and len(ITEM.match(ls[i + 1]).group(1)) >= base:
                        i += 1
                        continue
                    break
                tag = "ol" if ordered else "ul"
                # A numbered list that goes on after a code block between its items starts at its own first number, as
                # Markdown has it (8 December: Alpine CUDA Mode's steps began again at 1 after each command).
                first_no = int(m.group(2)[:-1]) if ordered else 1
                attr = ' start="%d"' % first_no if ordered and first_no != 1 else ""
                parts = []
                for it in items:
                    first, rest = it[0], it[1:]
                    # Continuation text belongs to the item's first paragraph
                    # until a nested list or a blank line starts.
                    k = 0
                    while k < len(rest) and rest[k].strip() and not ITEM.match(rest[k]):
                        first += " " + rest[k].strip()
                        k += 1
                    # The rest dedented as one, not line by line: a nested item's wrapped line keeps its indent
                    # under the item, so it stays the item's text (7 December: it was a stray paragraph).
                    body = rest[k:]
                    cut = min([len(r) - len(r.lstrip()) for r in body if r.strip()] or [0])
                    inner = self.blocks([r[cut:] for r in body]) if body else ""
                    parts.append("<li>%s%s</li>" % (inline(first), inner))
                out.append("<%s%s>%s</%s>" % (tag, attr, "".join(parts), tag))
                continue
            p = []
            # A wrapped line that begins with a number and a period ("2026. ", Bosporus's masthead, 8 December) goes on the
            # paragraph, as Markdown has it: only a bullet or a "1." starts a list inside a paragraph.
            while i < len(ls) and ls[i].strip() and not re.match(r"^(#{1,6}\s|```|\||>|!\[)", ls[i].strip()) and not (
                    ITEM.match(ls[i]) and (not p or ITEM.match(ls[i]).group(2) in ("-", "*", "1."))):
                p.append(ls[i].strip())
                i += 1
            if not p:
                # A line some block's pattern starts and no block took (a
                # heading past ###, an image line that is not one): a paragraph
                # of its own, rather than the loop standing on it for good.
                sys.stderr.write("md.py: line taken as text: %s\n" % ls[i].strip()[:70])
                p.append(ls[i].strip())
                i += 1
            # References written one to a line with no blank between ([1] ..., [2] ...) are one paragraph each, not one
            # run of all of them (8 December: Every Part's Firmware read its fifteen sources as one block).
            if len(p) > 1 and all(re.match(r"\[\d+\]\s", q) for q in p):
                out.extend("<p>%s</p>" % inline(q) for q in p)
                continue
            text = " ".join(p)
            if text.startswith("*") and text.endswith("*") and text.count("*") == 2:
                out.append('<p class="note">%s</p>' % inline(text.strip("*")))
            else:
                out.append("<p>%s</p>" % inline(text))
        return "".join(out)
