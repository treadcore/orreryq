#!/usr/bin/env python3
"""check: a lab report and a film looked over by a program before a person is told they are done.

    python3 -I tools/report/check.py report NAME          docs/NAME-lab-report.md and its page
    python3 -I tools/report/check.py film FILE.mp4 [--sheet OUT.png] [--page]
    python3 -I tools/report/check.py all                  every report in tools/report/all.sh

Paul, 26 November: "Please improve the quality and video and lab report creation." The directive
(docs/film-directive.md) already says a film is never "done" when nobody has seen it in motion, and the
reports' house form is written down; what was missing is anything that holds a report or a film to them.
Three films in a row were reported "checked as stills, nobody has watched it play". A still cannot show a
scene that froze, a stretch of black where a clip failed to load, or a film whose index is at its end so a
browser downloads all of it before the first frame. A PROGRAM CAN, and now does.

A REPORT is held to the form: the title with its clauses, the format line with a date, the licence line,
Companions, an Abstract, sections in roman numerals in order, a section saying what is not done, References;
every picture it names is there and is not empty; its figures are numbered 1, 2, 3 in the order they appear
and each is spoken of in the text; no line of an em-dash-free house has "TODO" left in it; its page exists
and is not older than its Markdown.

A FILM is held to what a page and a person need: it opens, its picture is the size and rate it says, it is
yuv420p H.264 (what every browser plays), its index is at the front (faststart), a page copy is 720p and under
15 MB (--page), no stretch of black longer than two seconds, no frozen picture longer than twelve (a title
card held on purpose is shorter than that; the credits hold twelve), and its length agrees with the
storyboard's chapters when a summary.json or chapters file sits beside it. --sheet writes a contact sheet,
one frame every tenth of the film, so that a person can look at thirty moments in one picture.

Exit 0 when nothing is wrong, 1 when something is; every finding is one line that says what and where.
"""
import json
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs")
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]


def report(name):
    """Findings for docs/NAME-lab-report.md, as (level, sentence): level "wrong" fails, "note" does not."""
    md = os.path.join(DOCS, name + "-lab-report.md")
    page = os.path.join(DOCS, name + "-lab-report.html")
    if not os.path.exists(md):
        return [("wrong", "%s is not there" % md)]
    text = open(md).read()
    lines = text.split("\n")
    out = []
    if not re.match(r"^# .+: .+", lines[0]):
        out.append(("wrong", "line 1: the title wants the form `# Title: its clauses`"))
    head = "\n".join(lines[:12])
    if not re.search(r"Lab Report.{0,40}IEEE.{0,80}\b20\d\d\b", head, re.S):
        out.append(("wrong", "the format line `*Paul Richeson · Lab Report — IEEE Format · DATE*` is missing or not dated"))
    if "MIT" not in head:
        out.append(("wrong", "the licence line (MIT) is not in the masthead"))
    if not re.search(r"^Companions?:", head, re.M):
        out.append(("note", "no Companions line names the code and the earlier reports this one leans on"))
    if "## Abstract" not in text:
        out.append(("wrong", "no `## Abstract`"))
    if not re.search(r"^## References", text, re.M):
        out.append(("wrong", "no `## References`"))
    # Sections in roman numerals, in order, none skipped.
    nums = re.findall(r"^## ([IVX]+)\. ", text, re.M)
    for want, got in zip(ROMAN, nums):
        if want != got:
            out.append(("wrong", "sections are numbered %s where %s is due" % (got, want)))
            break
    if not nums:
        out.append(("wrong", "no section is numbered in roman numerals (`## I. ...`)"))
    # Said in a heading or in the text: the house keeps "not done" and "still open" where a reader finds them.
    if not re.search(r"(?i)\b(not done|not built|still open|is open|not measured|not attempted|what paul decides|limits? of|open questions?|future work|not yet)\b", text):
        out.append(("wrong", "nowhere does it say what is not done or still open: an honest limit is kept, not dropped"))
    # Pictures: there, not empty, numbered in order, spoken of.
    figs = re.findall(r"!\[(.*?)\]\((.*?)\)", text)
    n_fig = 0
    for alt, src in figs:
        p = os.path.join(DOCS, src)
        if src.startswith(("http:", "https:", "data:")):
            continue
        if not os.path.exists(p):
            out.append(("wrong", "picture %s is named and is not there" % src))
        elif os.path.getsize(p) < 200:
            out.append(("wrong", "picture %s is %d bytes: empty" % (src, os.path.getsize(p))))
        m = re.match(r"Fig\. (\d+)\.", alt)
        if m:
            n_fig += 1
            if int(m.group(1)) != n_fig:
                out.append(("wrong", "Fig. %s comes where Fig. %d is due" % (m.group(1), n_fig)))
            if not re.search(r"Fig\. %s\b(?!\.\s)" % m.group(1), text.replace("![" + alt, "")) and len(re.findall(r"Fig\. %s\b" % m.group(1), text)) < 2:
                out.append(("note", "Fig. %s is drawn and never spoken of in the text" % m.group(1)))
    for i, l in enumerate(lines, 1):
        if re.search(r"\b(TODO|FIXME|XXX|TBD)\b", l):
            out.append(("wrong", "line %d: %s left in the text" % (i, re.search(r"\b(TODO|FIXME|XXX|TBD)\b", l).group(1))))
    refs = text.split("## References")[-1] if "## References" in text else ""
    # Code is not prose: `row[0]` cites nothing.
    prose = re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", text.split("## References")[0], flags=re.S))
    cited = set(int(x) for x in re.findall(r"\[(\d+)\]", prose) if 0 < int(x) < 200)
    listed = set(int(x) for x in re.findall(r"^\[(\d+)\]", refs, re.M))
    for k in sorted(cited - listed):
        out.append(("wrong", "[%d] is cited and is not in the References" % k))
    for k in sorted(listed - cited):
        out.append(("note", "[%d] is in the References and never cited" % k))
    if not os.path.exists(page):
        out.append(("wrong", "its page %s is not built (tools/report/all.sh)" % os.path.basename(page)))
    elif os.path.getmtime(page) + 1 < os.path.getmtime(md):
        out.append(("wrong", "its page is older than its Markdown: build it again"))
    words = len(re.findall(r"\w+", text))
    out.append(("note", "%d words, %d sections, %d figures, %d references" % (words, len(nums), n_fig, len(listed))))
    return out


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path], capture_output=True, text=True, timeout=60)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


def moov_first(path):
    """Is the index (moov) before the picture (mdat)? Read the top-level boxes only."""
    with open(path, "rb") as f:
        size = os.path.getsize(path)
        at = 0
        while at + 8 <= size:
            f.seek(at)
            n, kind = struct.unpack(">I4s", f.read(8))
            if n == 1:
                n = struct.unpack(">Q", f.read(8))[0]
            if kind == b"moov":
                return True
            if kind == b"mdat":
                return False
            if n < 8:
                break
            at += n
    return None


def spans(path, vf, word):
    """Stretches ffmpeg's detector reports: [(start, seconds)]."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", vf, "-an", "-f", "null", "-"], capture_output=True, text=True, timeout=1800)
    out = []
    if word == "black":
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)", r.stderr):
            out.append((float(m.group(1)), float(m.group(3))))
    else:
        starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
        durs = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", r.stderr)]
        out = list(zip(starts, durs))
    return out


def clock(t):
    return "%d:%02d" % (int(t) // 60, int(t) % 60)


def film(path, page=False, sheet=None):
    if not os.path.exists(path):
        return [("wrong", "%s is not there" % path)]
    p = probe(path)
    if not p:
        return [("wrong", "%s does not open as a film" % path)]
    v = next((s for s in p["streams"] if s.get("codec_type") == "video"), None)
    if not v:
        return [("wrong", "no picture stream")]
    out = []
    dur = float(p["format"].get("duration", 0))
    w, h = int(v["width"]), int(v["height"])
    num, den = (v.get("avg_frame_rate", "0/1").split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    mb = os.path.getsize(path) / 1e6
    out.append(("note", "%s, %dx%d at %.4g frames a second, %s %s, %.1f MB, %.0f kbit/s" % (clock(dur), w, h, fps, v.get("codec_name"), v.get("pix_fmt"), mb, mb * 8000 / max(dur, 1))))
    if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p":
        out.append(("wrong", "%s %s: a browser wants H.264 in yuv420p" % (v.get("codec_name"), v.get("pix_fmt"))))
    if w % 2 or h % 2:
        out.append(("wrong", "an odd picture size (%dx%d) will not play everywhere" % (w, h)))
    mf = moov_first(path)
    if mf is False:
        out.append(("wrong", "its index is at the end: a page downloads all of it before the first frame (-movflags +faststart)"))
    if page:
        if h > 720:
            out.append(("wrong", "a page copy is 720p; this is %dp" % h))
        if mb > 15:
            out.append(("wrong", "a page copy is under 15 MB; this is %.1f MB" % mb))
    if dur < 1:
        out.append(("wrong", "under a second long"))
    for start, d in spans(path, "blackdetect=d=2:pix_th=0.06", "black"):
        out.append(("wrong", "black for %.1f s from %s" % (d, clock(start))))
    for start, d in spans(path, "freezedetect=n=0.0005:d=12.5", "freeze"):
        out.append(("wrong", "the picture is frozen for %.0f s from %s (a card held on purpose is twelve at most)" % (d, clock(start))))
    # The chapters a summary beside it claims must end inside the film.
    for side in ("summary.json", os.path.splitext(path)[0] + ".json"):
        sp = side if os.path.isabs(side) else os.path.join(os.path.dirname(path), side)
        try:
            s = json.load(open(sp))
        except (OSError, ValueError):
            continue
        marks = [c.get("t", c.get("start")) for c in s.get("chapters", []) if isinstance(c, dict)]
        marks = [m for m in marks if isinstance(m, (int, float))]
        if marks and max(marks) > dur + 0.5:
            out.append(("wrong", "%s marks a chapter at %s, past the film's end at %s" % (os.path.basename(sp), clock(max(marks)), clock(dur))))
        if marks and marks != sorted(marks):
            out.append(("wrong", "%s's chapter marks are not in order" % os.path.basename(sp)))
        break
    if sheet:
        cols, rows = 6, 5
        every = max(dur / (cols * rows), 0.04)
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf", "fps=1/%.4f,scale=320:-2,tile=%dx%d" % (every, cols, rows), "-frames:v", "1", sheet],
                           capture_output=True, text=True, timeout=1800)
        out.append(("note", "contact sheet, a frame every %.1f s: %s" % (every, sheet)) if r.returncode == 0 and os.path.exists(sheet) else ("wrong", "the contact sheet was not written: %s" % r.stderr.strip()[-160:]))
    return out


def say(title, found):
    bad = [f for f in found if f[0] == "wrong"]
    print("%s: %s" % (title, "ok" if not bad else "%d wrong" % len(bad)))
    for level, text in found:
        print("  %s %s" % ("WRONG" if level == "wrong" else "     ", text))
    return len(bad)


def main(a):
    if not a:
        sys.exit(__doc__.split("\n\n")[1])
    if a[0] == "report" and len(a) == 2:
        sys.exit(1 if say(a[1], report(a[1])) else 0)
    if a[0] == "film" and len(a) >= 2:
        sheet = a[a.index("--sheet") + 1] if "--sheet" in a else None
        sys.exit(1 if say(os.path.basename(a[1]), film(a[1], page="--page" in a, sheet=sheet)) else 0)
    if a[0] == "all":
        names = re.findall(r"^([a-z0-9-]+)\|", open(os.path.join(HERE, "all.sh")).read(), re.M)
        bad = 0
        for nm in names:
            found = [f for f in report(nm) if f[0] == "wrong"]
            if found:
                bad += 1
                print("%s: %d wrong" % (nm, len(found)))
                for _, text in found:
                    print("  WRONG %s" % text)
        print("%d reports, %d with something wrong" % (len(names), bad))
        sys.exit(1 if bad else 0)
    sys.exit(__doc__.split("\n\n")[1])


if __name__ == "__main__":
    main(sys.argv[1:])
