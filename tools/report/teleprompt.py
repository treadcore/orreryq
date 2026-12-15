#!/usr/bin/env python3
"""teleprompt.py PAGE.html OUT.mp4 [--wpm 180] [--size 1280x720] [--fps 15] [--dark] [--av1] [--bundle DIR] [--silent]
teleprompt.py PAGE.html --lines        what the voice will say, block by block, and what it leaves to the eye

A lab report's page read aloud: scrolled at reading speed, each figure held for a look, each
film held and played to its end, as the page's own Read along button does (Paul, 6 November: "scrolls the
webpage with enough reading time, which then it starts the animation when its in view, stops scrolling to
view it, then continues ... add that special something to the process which helps doing this repeatedly
from an HTML to an MP4 ... I want really small or compressable filesizes").

THE SPECIAL SOMETHING, three things:
  ONE TIMELINE. The pace is the page's own: the recorder asks headless Chrome for window.teleprompt.timeline()
    (tools/report/page.html) at the video's size, so the page played in a browser and its video agree. Films'
    lengths come from ffprobe, written on the page as data-duration, so nothing waits on a video to load.
  NO SCREEN RECORDING. The page is photographed once, whole (Chrome, the sticky bar hidden), and FFmpeg
    slides a window down the picture by the timeline: a crop moved by sendcmd, a whole pixel at a time, every
    film laid over its own place for its time. Nothing depends on the machine's speed; the same page and
    options give the same file, every time.
  SMALL BY CONSTRUCTION. A frame is the last one moved by whole pixels, or the same: the encoder finds every
    block of it in the frame before (a motion vector, no residual), and a held frame costs nearly nothing.
    x264 at a long GOP, or AV1 (--av1, SVT-AV1 with its screen-content tools) for less.

THE VOICE (Paul, 6 December: "Make the read-along with voices, please"; docs/film-directive.md, "The read-along").
  The read-along is read aloud in its report's voice (the rotation's ledger, docs/voices.json, under the report's
  NAME, so the page and its film share one), block by block, and THE PAGE WAITS FOR IT: each block's stretch of
  scroll lasts as long as its words take to say, never less than the page's own pace. EVERYTHING IS READ: the title
  and byline, every paragraph and heading, a table row by row under its column headings, each figure's caption, each
  film's caption, the references without their addresses. Only code and the companions' list of files are left to
  the eye, at the page's pace.
  A FILM IS ZOOMED TO (Paul, 6 December: "zoom in ... to be full screen ... then back to normal, continuing like it
  does"): its caption is said with the page in view, the view closes on it until it fills the frame (one perspective
  move, eased, at subpixel steps), the film plays at its own size with its own voice (its kit's narration, or the
  sound it carries), holds its last frame, and the view opens back onto the page. The crossfades between the film on
  the page and the film at full size happen only while the view is still, so nothing doubles.
  The recording is kept beside the film (OUT.narration.wav, .json) with a line for the description (OUT.txt).
  --silent makes the old, unvoiced film at the page's pace (a page's own copy; never one for YouTube). --lines says
  what would be spoken, for reading before a render, as a still is looked at before a film.

--bundle DIR also writes the smallest form of all: the page as WebP tiles, the timeline, the films, and a
player (index.html) that slides and plays them in any browser, a few hundred bytes of script.
"""
import html as htmlmod
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import film as voicing  # noqa: E402  (the narrator's door: voice_ready, voices, spoken_seconds, voiced)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HIDE = "<style>.bar,.tele-line{display:none!important} html{scroll-behavior:auto!important}</style>"
# THE FILM'S TYPE. Paul, 7 December: "We also want the words to be almost double the size. The scrolling text should be
# full width for the normal width of the text column." So the page the film photographs is set larger than the page a
# browser shows: the root size 28 px (the body's text about 29 px against 17), and the column, its paragraphs, captions
# and tables the frame's whole width less a margin. The timeline and the photograph both see it, so they agree.
FILM = ("<style>html{font-size:28px!important} body{padding-left:44px!important;padding-right:44px!important}"
        " .wrap,.bar-in{max-width:none!important} p,ul,ol,blockquote,figcaption,h1,.front p,.front li{max-width:none!important}"
        " table{min-width:0!important;width:100%} .table{overflow:visible!important} .code pre{font-size:.72rem!important}"
        " footer{padding-bottom:60vh!important} .pf{grid-template-columns:1fr 1fr!important}"
        " .pf figure[style*='grid-column']{grid-template-columns:1fr 1fr!important}</style>")   # room below the end, so the last lines still scroll up as they are read


def chrome(args, timeout=180):
    return subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--mute-audio",
                           "--force-device-scale-factor=1", "--run-all-compositor-stages-before-draw"] + args,
                          capture_output=True, text=True, timeout=timeout)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 10.0


def fragment(src):
    """A film's file and the second it starts at: a page may start an excerpt with a media fragment ("film.mp4#t=31.9",
    Network's Film 1 from 0:31, 8 December), which is no file's name."""
    m = re.match(r"^(.*?)#t=([\d.]+)", src or "")
    return (m.group(1), float(m.group(2))) if m else ((src or "").split("#")[0], 0.0)


def prepared(page, dark, extra=""):
    """The page as the recorder sees it: the bar hidden, each film's length on it, the theme chosen."""
    html = open(page).read()
    base = os.path.dirname(os.path.abspath(page))

    def dur(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        f, start = fragment(src.group(1)) if src else ("", 0.0)
        d = max(0.5, probe(os.path.join(base, f)) - start) if src else 10.0
        return tag.replace("<video", '<video data-duration="%.3f"' % d, 1)
    html = re.sub(r"<video\b[^>]*>", dur, html)
    html = re.sub(r"(<video\b[^>]*?)\s+autoplay\b", r"\1", html)   # an animated diagram plays when zoomed to, not before
    look = HIDE + ("" if os.environ.get("TELEPROMPT_PAGE_TYPE") == "page" else FILM)
    html = html.replace("</head>", look + "</head>", 1) if "</head>" in html else look + html
    if dark:
        html = '<script>document.documentElement.setAttribute("data-theme","dark")</script>' + html
    return html + extra


def write_beside(page, html, tag):
    p = os.path.join(os.path.dirname(os.path.abspath(page)), ".tele-%s-%s" % (tag, os.path.basename(page)))
    open(p, "w").write(html)
    return p


# The blocks the voice reads, found as the page's blocks() finds them (tools/report/page.html keeps it private), in the
# same order; `aligned` holds the two to each other by count and by where each read ends, and stops if they part.
READS = """var line=%(h)d*0.33,sel=".mast h1, .mast .front p, .mast .front figure, main h2, main h3, main h4, main h5, main p, main li, main table, main pre, main blockquote, main figure, main video, main svg, main img",
all=Array.prototype.slice.call(document.querySelectorAll(sel)),reads=[],looks=[],refs=false;
all.forEach(function(el){
 for(var a=el.parentElement;a;a=a.parentElement)if(all.indexOf(a)>=0&&a.tagName!=="LI")return;
 if(el.closest("figure")&&el.tagName!=="FIGURE"&&el.closest("figure")!==el)return;
 var r=el.getBoundingClientRect();if(r.height<2)return;
 if(el.tagName==="VIDEO"||el.querySelector("video"))return;
 if(el.tagName==="FIGURE"||/^svg$/i.test(el.tagName)||el.tagName==="IMG"||el.querySelector("svg, img")){var fc=el.tagName==="FIGURE"?el.querySelector("figcaption"):null;
  looks.push({cap:fc?(fc.innerText||""):"",tall:r.height>%(h)d*0.85});return;}
 if(el.tagName==="H2")refs=/^references$/i.test(el.textContent.trim());
 var own=el.innerText||el.textContent||"";
 if(el.tagName==="LI"&&el.querySelector("ul,ol,p,pre,table,blockquote,figure,div")){var cl=el.cloneNode(true);Array.prototype.forEach.call(cl.querySelectorAll("ul,ol,p,pre,table,blockquote,figure,div"),function(x){x.remove()});own=cl.textContent;}
 if(own===(el.innerText||el.textContent||"")&&el.querySelector("code")){var cc=el.cloneNode(true),hit=0;Array.prototype.forEach.call(cc.querySelectorAll("code"),function(c){if(c.textContent.trim()==="/"){c.textContent="slash";hit=1}});if(hit)own=cc.textContent;}
 reads.push({tag:el.tagName,cls:String(el.className||""),text:own,refs:refs,mast:!!el.closest(".mast"),
  head:el.tagName==="TABLE"&&!!(el.tHead&&(el.tHead.innerText||"").trim()),
  rows:el.tagName==="TABLE"?Array.prototype.map.call(el.rows,function(row){return Array.prototype.map.call(row.cells,function(c){return (c.innerText||"").trim()})}):null,
  y1:Math.max(0,Math.round(r.top+window.scrollY+r.height-line))});
});
t.reads=reads;t.looks=looks;t.caps={};
Array.prototype.forEach.call(document.querySelectorAll("main video"),function(v){var f=v.closest("figure"),c=f&&f.querySelector("figcaption");
 t.caps[v.getAttribute("src")]=c?(c.innerText||""):"";});"""


def timeline(page, w, h, wpm, dark, reads=False):
    dump = ('<script>addEventListener("load",function(){setTimeout(function(){var t=window.teleprompt.timeline({wpm:%d,width:%d,height:%d});' % (wpm, w, h)
            + (READS % {"h": h} if reads else "")
            + 'var p=document.createElement("pre");p.id="tele-dump";p.textContent=JSON.stringify(t);document.body.appendChild(p);},300);});</script>')
    p = write_beside(page, prepared(page, dark, dump), "t")
    try:
        r = chrome(["--window-size=%d,%d" % (w, h), "--virtual-time-budget=6000", "--dump-dom", "file://" + p])
    finally:
        os.remove(p)
    m = re.search(r'<pre id="tele-dump">(.*?)</pre>', r.stdout, re.S)
    if not m:
        raise SystemExit("no timeline from the page (is it built from tools/report/page.html?): %s" % r.stderr[-300:])
    return json.loads(htmlmod.unescape(m.group(1)))


# ---- the voice ---------------------------------------------------------------------------------------------------

# EACH ENGINE'S PACE. Measured 7 December on one paragraph of 49 words: Kitten about 110 words a minute at its own
# speed, Tiny Voca about 126, Kokoro about 160; the films ran 58 to 99 a minute in Kitten and Tiny Voca's turns, and an
# hour for a report of 4,900 words. A read-along is said at about 140: Kitten at 1.25, Tiny Voca at 1.1, Kokoro as is.
PACE = {"kitten": 1.25, "tinyvoca": 1.1, "kokoro": 1.0}
# A FILM'S OWN PACE. Paul, 14 December 2026: "Let's sample a good voice rather than random. I want to hear a few
# samples and try to find one with high wpm." He heard every voice at three speeds and chose two at 1.3 (233 and 248
# words a minute, no word heard wrong). A film whose entry in the ledger (docs/voices.json) carries "pace" is read at
# that speed in every voice; a film without one is read at its engines' paces, as before.
FILM_PACE = [None]


def film_pace(name):
    """The pace the ledger gives this film, or None: {"voices": [...], "pace": 1.3}."""
    try:
        v = json.load(open(os.path.join(ROOT, "docs", "voices.json")))["films"].get(name, {}).get("pace")
        return float(v) if v else None
    except (OSError, ValueError, KeyError):
        return None


def pace(vid):
    return FILM_PACE[0] or PACE.get((vid or "").split(":")[0], 1.0)


LEAD, TAIL = 0.25, 0.5          # a block has arrived at the reading line before it is read; a breath after it
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
SUP = str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079", "0123456789")


def roman(r):
    """A Roman numeral as a number: VII -> 7. A table's or a section's numeral is said as a person says it, not as an engine guesses (tiny-voca read "Table II" as "table the second")."""
    v, t, p = {"I": 1, "V": 5, "X": 10, "L": 50}, 0, 0
    for c in reversed(r):
        t, p = (t - v[c], p) if v[c] < p else (t + v[c], v[c])
    return str(t)


SAID = [(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F-]*\u2026", "a UUID"), (r"\b(Xeons? )([ELXW])(\d{2})(\d{2})(s?)\b", r"\1\2 \3 \4"), (r"\b((?:January|February|March|April|May|June|July|August|September|October|November|December),? |at )([01]?\d|2[0-3]):00\b(?!:)", lambda m: m.group(1) + "%d %s" % (int(m.group(2)) % 12 or 12, "p.m." if int(m.group(2)) >= 12 else "a.m.")), (r"\barXiv:(\d{4})\.(\d{4,5})\b", lambda m: "arXiv %s %s dot %s" % (m.group(1)[:2], m.group(1)[2:], " ".join(m.group(2)))), (r"\b(Tables?|Sections?|Parts?|Chapters?|Appendix|Appendices)\s+([IVXL]+(?:(?:,\s*|,? and |,? or | to |–)[IVXL]+)*)\b", lambda m: m.group(1) + " " + re.sub(r"[IVXL]+", lambda n: roman(n.group(0)), m.group(2))), (r"(?<=: )([a-z]\w*(?: \| [a-z]\w*)+)(?=\))", lambda m: m.group(1).replace(" | ", " or ")), (r"\b([a-z]\w*(?: \| [a-z]\w*){2,})\b", lambda m: m.group(1).replace(" | ", " or ")), (r"(?<=\w)::(?=\w)", " "), (r"\((\d+)-(\d+)\)", r"(\1 to \2)"), (r"\b(\d+)\.\.(\d+)\b", r"\1 to \2"), (r"\b([A-Z][A-Z0-9_]{2,}) - ([A-Z][A-Z0-9_]{2,})\b", r"\1 minus \2"), (r"\b([A-Z]{3,})-(\d+)\b", r"\1 \2"), (r"(?<=[a-z]) x (?=\d)", " times "), (r"\s--\s", ", "), (r"\(([a-z]\w*(?: \| [a-z]\w*)+)\)", lambda m: "(" + m.group(1).replace(" | ", " or ") + ")"), (r"\b(\d+) h (\d+) m\b", r"\1 hours \2 minutes"), (r"(?<![\w@])@(?=[a-z])", "at "), (r"(?<=[a-z])\|(?=[a-z])", " or "), (r"(?<=\d) se\b", " standard errors"), (r"\b\d+(?:-\d+){3,}\b", lambda m: m.group(0).replace("-", ", ")), (r"\[([A-Z]\w*(?:, \w+)+)\]", lambda m: m.group(1).replace(", ", " by ")), (r"(?<=\w)=\)", " equals nothing)"), (r"(?<=[a-z0-9]),(?=[a-z])", ", "), (r"\b\d{4}-\d{2}-\d{2}-([a-z][\w-]*)\.html\b", lambda m: m.group(1).replace("-", " ") + " page"), (r"\b20\d{6}-\d{6}\b", "a time stamp"), (r"(?<=[a-z]):(?=[a-z])", " "), (r"(?<![\w!])!(?=[a-z_])", "not "), (r"(?<![/\w])([a-z]\w*)/([a-z]\w*_\w+)\b(?![/.])", r"\1 or \2"), (r"(?<![/\w])([a-z]\w*_\w+)/([a-z]\w*)\b(?![/.])", r"\1 or \2"), (r"\b([A-Z])\[(\w+)\]\[(\w+)\]", r"\1 of \2 and \3"), (r"\(([^()]+)\)th\b", r"\1-th"), (r"(?<![\w.])-(?=\d{6}\b)", "dash "), (r"\((\d+(?:\.\d+)?) x ([^()]+?)\)\^2", lambda m: "(" + m.group(1) + " times " + m.group(2).replace(" / ", " over ") + ") squared"), (r"\b0s and 1s\b", "zeros and ones"), (r"(?<=[\d)]) x (?=[\w(])", " times "), (r"\b([A-Za-z]\w*_\w+) x (?=[\w(])", r"\1 times "), (r"(?<=\d) - (?=(?:ln|log|exp)\b)", " minus "), (r"\bln (?=\d)", "the natural log of "), (r"\bV\.(?=\d)", "version "), (r"(?<=[\s(:,])\*(?=[a-z_]\w*)", ""), (r"\b([A-Z][A-Z0-9]*_[A-Z0-9_]+) - (?=[A-Z])", r"\1 minus "), (r"(?<=\d) x (?=\d)", " times "), (r"\^2\b", " squared"), (r"\^3\b", " cubed"), (r"\b(\d{1,3})((?: \d{3})+)\b(?![.,]?\d)", lambda m: m.group(1) + m.group(2).replace(" ", "")), (r"\|([\w.]+) - ([\w.]+)\|", r"the absolute value of \1 minus \2"), (r"(?<=\s)x(?!86\b)(\d{1,3})\b(?!,\s*[a-z]\d)", r"times \1"), (r"(?<=\d) sqrt\(", " times the square root of ("), (r"\bsqrt\(", "the square root of ("), (r"\b([A-Za-z]\w*_\w+) / (?=\d)", r"\1 over "), (r"\b0/1\b", "0 or 1"), (r"(?<=\w) =\)", " equals nothing)"), (r"\b(LR \d+(?:\'s)?) -([a-z]\w*)", r"\1 \2 off"), (r"\b[A-Z]\w*(?: > [A-Z]\w*){2,}", lambda m: m.group(0).replace(" > ", ", then ")), (r"(?<=[A-Za-z])\{", ": "), (r"(?<=[A-Za-z_]) % (?=\w)", " modulo "), (r"\((\d+(?:\.\d+)?) - ([A-Za-zͰ-Ͽ]\w*)\)", r"(\1 minus \2)"), (r"\(\)\.(?=[a-z_])", " dot "), (r"\[(\w+); (\w+)\]", r"an array of \2 \1"), (r"(?<![\w&])&(?=[A-Z])", "a reference to "), (r"\bfn\(", "a function of ("), (r"(?<=\w)\.(\w+)\.(log|txt|json|md|html|mp4|wav|png|sh|py)\b", r" dot \1 dot \2"), (r">\((\w+)\s*…?\s*\)", r"process substitution with \1"), (r"(?<=\d)\.{2,3}(?=[0-9a-f]{6,40}\b)", r" to "), (r"\b([a-z]+[A-Z]\w*)/([a-z]+[A-Z]\w*)\b", r"\1 or \2"), (r"(\d) ms (frames?|steps?|ticks?|intervals?|windows?|slices?|budgets?|delays?|pauses?|polls?|timeouts?|bursts?|waits?|gaps?|stalls?)\b", r"\1 millisecond \2"), (r"\b(stages|lines|steps|phases|seeds|games|rows) (\d+)/(\d+)\b", r"\1 \2 and \3"), (r"\[([yY])/([nN])\]", r"\1 or \2"), (r"\u2318", " command "), (r"\u21e7", " shift "), (r"\u2325", " option "), (r"\u2303", " control "), (r"(?<=\w)=\s+(?=-)", " equals, "), (r"\b([1-9]\d{1,4})x(\d{2,5})\b", r"\1 by \2"), (r"\b0x0\b", "0 by 0"), (r"(?<=[A-Za-z%]{2})\s+/\s+(?=\d)", ", "), (r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b", "a UUID"), (r"\b([A-Z]{3,}[A-Z0-9]*?\d+)(GB|TB|MB)\b", lambda m: m.group(1) + " " + " ".join(m.group(2))), (r"\b([a-z]{2,4})\u2013(?=[a-z]{2,4}\b)", r"\1 to "), (r"\b(\d+)m (\d+)s\b", r"\1 minutes \2 seconds"), (r"(?<![\w#])#!(?=[\s/]|$)", "hash bang "), (r"(?i)(?<![a-z0-9])ed25519\b", "ed 25519"), (r"<(https?://[^>\s]+)>", r"\1"), (r"\b(https?)://(?=[\s).,;:]|$)", lambda m: " ".join(m.group(1).upper()) + " colon slash slash"), (r"\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?::(\d+))?\b", lambda m: " dot ".join(m.group(i) for i in range(1, 5)) + (" port " + m.group(5) if m.group(5) else "")), (r"\s*Available:\s*https?://\S+", ""), (r"https?://(?:www\.)?([^/\s()]*[^/\s().,;:])(?:[/?#](?:[^\s()]|\([^\s()]*\))*(?:[^\s().,;:]|\([^\s()]*\)))?(?=[\s().,;:]|$)", lambda m: m.group(1).replace(".", " dot ")), (r"\bZero 2 W\b", "Zero 2 double-u"), (r"(?<![\w<])<([A-Za-z][\w-]*)>", r"\1"), (r"(?i)\b(copyright)\s*\(c\)", r"\1"), (r"\s*={2,3}\s*", " equals "), (r"\s*\|\|\s*", " or "), (r"\$!", "dollar bang"), (r"\bfile://", "file colon slash slash "), (r"(?<=\d) ?px\b", " pixels"), (r"(?<=\d) ?kB\b", " kilobytes"), (r"(?<=\w)\*\.(?=\w)", " star dot "), (r"(?<=\d)/s\b", " a second"), (r"\s*\u2261\s*", " is identical to "), (r"(?<=\s):(?=\d)", "colon "), (r"(?<!\bbin)(?<!\bsbin)(?<!\blib)(?<!\betc)(?<!\bshare)(?<!\bopt)(?<!\bvar)(?<=[\ds%])\s*/\s*(?=(?:games?|moves?|turns?|runs?|jobs?|seats?|match(?:es)?|plies|ply|epochs?|machines?|cores?|cards?|nodes?|kills?|shots?)\b(?![/\w]))", " per "), (r"\b[Nn]/[Aa]\b", "not applicable"), (r"\bm/s\b", "meters a second"), (r"(?<=[a-z]{2})/s\b", " a second"), (r"(?<=[\w)]) ?(?![\u00b2\u00b3](?![\u2070-\u2079\u00b9\u00b2\u00b3]))([\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)(?![\u207a\u207b])", lambda m: " to the " + m.group(1).translate(SUP)), (r"(?<=/)\*(?=/)", "star"), (r"(?<=\w)\.\*(?![\w*])", " dot star"), (r"(?<![\w/~])~(?=\d)", "about "), (r"\u2713|\u2714", "yes"), (r"\u2717|\u2718", "no"), (r"(?<=\S)\s+\u2013\s+(?=\S)", ", "), (r"(?<=[A-Za-z]-\d)/(?=\d\b)", " and "), (r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*0000)[0-9a-f]{5,16}\b", lambda m: " ".join(m.group(0))), (r"(?<![/\w])[pnbrqkPNBRQK1-8]{1,8}(?:/[pnbrqkPNBRQK1-8]{1,8}){5,}(?![\w/])(?:\s+[wb]\b(?:\s+[KQkq-]+)?(?:\s+(?:[a-h][1-8]|-))?(?:\s+\d+){0,2})?", "a position string"), (r"(?<=[A-Za-z])@(?=[a-h][1-8]\b)", " at "), (r"\u2016([^\u2016]+)\u2016\s*/\s*\u2016([^\u2016]+)\u2016", r"the norm of \1 over the norm of \2"), (r"\u2016([^\u2016]+)\u2016", r"the norm of \1"), (r"\blog2\(([^()/]*?)\s*/\s*([^()]*?)\)", r"log base two of \1 over \2"), (r"\blog2\(", "log base two of ("), (r"\bd([A-Za-z])\s*/\s*d([a-z])\b", r"d \1 by d \2"), (r"(?<=[+=\u00d7\u2212\u00f7-] )(\d[\d,.]*)/(?=\d)", r"\1 over "), (r"(?<![\w/])(\d[\d,.]*)/(\d[\d,.]*)(?=\s*[=\u00d7+\u2212\u00f7])", r"\1 over \2"), (r"\s*=>\s*", " to "), (r"\b10\u207b([\u2070\u00b9\u00b2\u00b3\u2074-\u2079]+)(\s*\u00d7)?", lambda m: " ten to the minus " + m.group(1).translate(SUP) + (" times" if m.group(2) else "")), (r"\b10([\u2070\u00b9\u00b2\u00b3\u2074-\u2079]{1,3})(?![\u2070-\u2079])(\s*\u00d7)?", lambda m: " ten to the " + m.group(1).translate(SUP) + (" times" if m.group(2) else "")), (r"\s*\u221e", " infinity"), (r"\bmean\s+\|(\w{1,12})\|", r"mean absolute \1"), (r"(?<![|\w])\|(?=\S)([^|\n]{1,30}?)(?<=\S)\|(?![|\w])", r"the absolute value of \1"), (r"(?<=\d) rad\b", " radians"), (r"(?<=\w)>>(?=\w)", ", "), (r"(?<=[\w)]) \| (?=[a-z])", " piped to "), (r"[\u2500\u2501\u2550]+", " "), (r"\(c\)(?=\s*(?:19|20)\d\d)", "copyright"), (r"(?<![\w-])-(?=[A-Z]{2,}\d*\b)", "dash "), (r"(?<=\w)_\*", " underscore star"), (r"(?<=/)\*\*(?=/)", "star star"), (r"(?<=/)\*\.(?=\w)", "star dot "), (r"(?<![\w.~/])/(?=[a-z][\w.-]*)", "slash "), (r"(?<=[A-Za-z])\+\+", " plus plus"), (r"(?<=/)\.(?=\w)", "dot "), (r"(?<![\w.~/*])\.([a-z][a-z0-9]{1,4})\b", r"dot \1"), (r"\b2>&1", "2 to 1"), (r"\$@", "dollar at"), (r"\$\?", "dollar question mark"), (r"\$\(", "dollar ("), (r"\\?\$(?=[A-Za-z_{])", "dollar "), (r"(?<!\S)~(?!\S)", "tilde"), (r"(?<=[\w)]\s)-\s+(?=[a-z]\b)", "minus "), (r"\b([A-Za-z_]\w+)\.([ch])\b(?![.\w(/])", r"\1 dot \2"), (r"(?<=\d) ?Hz\b", " hertz"), (r"(?<=\d) ?kHz\b", " kilohertz"), (r"(?<!the )\b(?![12]\d\d0s\b)(\d+(?:\.\d+)?)s\b", r"\1 seconds"), (r"(?<=[A-Za-z])/s(?:\^2|\u00b2)", " per second squared"), (r"\b(\w*_\w*)\s+/\s+(?=\w)", r"\1 over "), (r"(?<=\w)\s+/\s+(\w*_\w*)\b", r" over \1"), (r"(?<=\w)_<([A-Za-z][\w-]*)>", r" \1"), (r"(?<=\w) \{ ([^{}]{1,60}?) \}", r" with \1"), (r"(?<=\w)\s+/\s+(?=\d)", " over "), (r"::<", "<"), (r"\b([A-Za-z_]\w*)<([^<>\s][^<>]*|)>", r"\1 of \2"), (r"\b([A-Za-z_]\w*)<([^<>\s][^<>]*|)>", r"\1 of \2"), (r"\b(20\d\d)-(0[1-9]|1[0-2])-([0-3]\d)\b", lambda m: "%d %s %s" % (int(m.group(3)), MONTHS[int(m.group(2)) - 1], m.group(1))), (r"\b([A-Za-z_][A-Za-z_\d]+)\.([a-z_][a-z_\d]+)\b(?![.\w(/])", r"\1 dot \2"), (r"_\(([^()|]+)\|([^()]+)\)", r" of \1 given \2"), (r"(?<![\w/])([a-z\u03b1-\u03c9])/([a-z\u03b1-\u03c9]\w{0,2})(?![\w/])", r"\1 over \2"), (r"(?<=\d) deg\b", " degrees"), (r"([A-Za-z])\u0302", r"\1 hat"), (r"\u0109", "c hat"), (r"\u015d", "s hat"), (r"\u011d", "g hat"), (r"\u0177", "y hat"), (r"\u1e91", "z hat"), (r"\u1d40", " transpose "), (r"(?<=[A-Z])/s\b", " a second"), (r"\bsha256\s+[0-9a-f]{4,64}(?:\u2026[0-9a-f]{2,64})?", "a sha256 checksum"), (r"\b(?:commits?\s+)?(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{4,40}\u2026[0-9a-f]{2,40}\b", "a commit"), (r"(?<![^\s(])/(?=[.,;:)]|$)", "slash"), (r"(?<=\w)::(?=\w)", " "), (r"(?<=[\w)]) \* (?=[\w(])", " times "), (r"\b([A-Z]+)_-(?=[a-z])", r"\1 underscore "), (r"(?<=\w)-\*\.(?=\w)", " dash star dot "), (r"(?<=\w)/\*(?![\w*])", " slash star"), (r"\[\[([^\]]+)\]\]", r"\1"), (r"(?<=\w)@(?=(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b)", " at "), (r"(?<![\w/.])(\d+(?:\.\d+)?)/([A-Z]{1,3}|[a-z\u03b1-\u03c9])(?![\w/])", r"\1 over \2"), (r"\b(xargs|nice|head|tail|kill|sort|renice|ionice|ulimit) -(\d)", r"\1 dash \2"), (r"(\s=\s*[A-Za-z\u0370-\u03ff][\w.]*)/(?=[A-Za-z(\u0370-\u03ff])", r"\1 over "), (r"(?<=[A-Za-z])/\s*\u00b0C\b", " per degree Celsius"), (r"\u00b0C/h\b", "degrees Celsius an hour"), (r"\u00b0C/W\b", "degrees Celsius per watt"), (r"(?<![\d\s])\s*\u00b0C\b", " degrees Celsius"), (r"(?<![\d\s])\s*\u00b0F\b", " degrees Fahrenheit"), (r"(?<=\s)\u00b0C\b", "degrees Celsius"), (r"(?<=\s)\u00b0F\b", "degrees Fahrenheit"), (r"(?<=[\w)]\s)-\s+(?=\d)", "minus "), (r"\bper \u00b0C\b", "per degree Celsius"), (r"\bMJ\b", "megajoules"), (r"(?<![\d.,])1 h\b", "1 hour"), (r"(?<=\d) h\b", " hours"), (r"\bkJ\b", "kilojoules"), (r"\bv(\d+(?:\.\d+)+)-[0-9a-f]{6,40}\b", r"version \1"), (r"\bv(?=\d+\.\d)", "version "), (r"\b([A-Z]\w*_\w+|[A-Z]|\))\s+x\s+(?=[A-Za-z(\d])", r"\1 times "), (r"\s*Available:\s*(?=\S*[/.]\w)\S+", ""), (r"https?://(?:[^\s()]|\([^\s()]*\))*(?:[^\s().,;:]|\([^\s()]*\))", ""), (r"\s*,\s*(?=\.(?![.\w]))", ""), (r"\u00a7\s*", "Section "), (r"\bA\*", "A star"), (r"\u00b2", " squared"), (r"\u00b3", " cubed"), (r"\b([A-Z][a-z]{2,})\s+>\s+(?=[A-Z][a-z]{2,})", r"\1, "), (r"(?<=[\w\u2080-\u2089)])\s+>\s+(?=[\w(])", " is more than "), (r"(?<=[\w\u2080-\u2089)])\s+<\s+(?=[\w(])", " is less than "), (r"(?<=[\w.%)])[*\u2020\u2021]+(?!\w)", ""), (r"(^|\s)[*\u2020\u2021]+(?=\s)", r"\1"), (r"(?<=\s)@(?=[\s:,.])", "at"),                                   # a link first, before its = and / are said
        (r"\[(\d+)\] and \[(\d+)\]", r"sources \1 and \2"), (r"\b(of|in|from|see|by|with|per) \[(\d+)\]", r"\1 source \2"),         # "[1] and [2] give different dates"
        (r"\s*>=\s*", " is at least "), (r"\s*<=\s*", " is at most "), (r"\s*!=\s*", " is not "), (r"\s*==\s*", " equals "), (r"((?<![A-Za-z])[A-Za-z]|\d|\))\s*>\s*(?=[\d.\u2212-])", r"\1 is more than "), (r"((?<![A-Za-z])[A-Za-z]|\d|\))\s*<\s*(?=[\d.\u2212-])", r"\1 is less than "), (r"(?<![\w<>-])>\s*(?=[\d.])", "more than "), (r"(?<![\w<>-])<\s*(?=[\d.])", "less than "),
        (r"(?<=[A-Za-z_)\]])\[(\d+)\]", r" \1"),                # c[3]: an index, written against its name, is said
        (r"\s*\[\d+\](?:\s*[,\u2013-]\s*\[\d+\])*", ""),       # [3], [1]-[4]: a citation is for the eye
        (r"\s*\[\d+(?:\s*[,\u2013-]\s*\d+)+\]", ""),            # [2, 3]
        (r"\s*,\s*(?=[;:!?]|\.(?![.\w]))", ""),                      # "[4], [6];": the comma a citation left
        (r"\bFigs\.\s*", "Figures "), (r"\bFig\.\s*", "Figure "),
        (r"(?<=[\w)])\u00b7(?=[\w(])", " times "),                   # X·S, a product, unspaced
        (r"\b([A-Za-z])/(\d+)\b", r"\1 over \2"),                   # P/2
        (r"\s*[\u00b7\u2014]\s*", ", "),                           # a middle dot or an em dash is a pause
        (r"~~", ""), (r"(?<![\w~])~/", "home/"), (r"#([0-9a-fA-F]{6})\b", lambda m: "hex " + " ".join(m.group(1).lower())), (r"#(?=\d)", "number "), (r"(?<=\w)\u2212\s*", " minus "), (r"\u2212\s*", "minus "), (r"\s*\+/-\s*", " plus or minus "), (r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{4,40}\u2026", "a commit"), (r"\s*\u2026\s*(?=[.,;:!?])", ""), (r"\s*\u2026\s*", ", "), (r"\s*->\s*", " to "), (r"(\d)\s+x\s+(?=\d)", r"\1 by "), (r"(?<![\w).])-(?=\d)", "minus "), (r"(?<=\d)/(?=\d*\.\d|\u221a)", " over "), (r"(?<=\d) / (?=\d)", " over "), (r"(?<![\w/.])(\d+)/(\d+)\b(?![/.]\d)", lambda m: "%s %s %s" % (m.group(1), "of" if int(m.group(1)) <= int(m.group(2)) < 1000 else "and" if int(m.group(1)) > int(m.group(2)) else "or", m.group(2))),   # 77/77, 0/4; 5500/5520           # struck-through, PR #2, -9.4
        (r"(\d)\s*\u00d7\s*(?=\d+\.\d)", r"\1 times "), (r"(\d\.\d+)\s*\u00d7\s*(?=\d)", r"\1 times "), (r"(\d)\s*\u00d7\s*(\d)", r"\1 by \2"), (r"(\d)\s*\u00d7", r"\1 times"), (r"\s*\u00d7\s*", " times "), (r"\b(\d+)x\b", r"\1 times"),
        (r"\bMT/s\b", "megatransfers a second"), (r"(\d)\s?kW\b", r"\1 kilowatts"), (r"(\d)\s?W\b", r"\1 watts"), (r"(\d)\s?V\b", r"\1 volts"), (r"(\d)\s?GHz\b", r"\1 gigahertz"), (r"(\d)\s?MHz\b", r"\1 megahertz"), (r"\bGb/s\b", "gigabits a second"), (r"\bMb/s\b", "megabits a second"), (r"\b(KB|MB|GB|TB|kB)/s\b", r"\1 a second"),
        (r"(\d) ([a-z]+)/s\b", r"\1 \2 a second"), (r"(\d) ([a-z]+)/min\b", r"\1 \2 a minute"), (r"(\d) ([a-z]+)/h\b", r"\1 \2 an hour"),   # 2 shells/s
        (r"(?<![\w:.-])(\d+(?:\.\d+)?)e-0*(\d{1,3})(?![\w:-])", r"\1 times ten to the minus \2"), (r"(?<![\w:.-])(?![\da-f]{7,40}(?![\w.]))(\d+(?:\.\d+)?)e\+?0*([1-9]\d{0,2})(?![\w:-])", r"\1 times ten to the \2"),
        (r"(?<=[.!?])\s*[;,]+", ""), (r"\s*;\s*$", "."), (r"(\d)\s?KB\b", r"\1 kilobytes"), (r"(\d)\s?MB\b", r"\1 megabytes"), (r"(\d)\s?GB\b", r"\1 gigabytes"), (r"(\d)\s?TB\b", r"\1 terabytes"),
        (r"(?<=[\w)])\+(?=[\w(])", " plus "), (r"(?<![\w)+])\+(?=\d)", "plus "), (r"\b(commits?) \d{7,40}\b", r"\1"), (r"(?<=[A-Za-z0-9\u0370-\u03ff])_(?=[A-Za-z0-9\u0370-\u03ff])", " "), (r"[{}]", ""), (r"\bKB (?=\d)", "article "), (r"\bKB\b", "kilobytes"), (r"\bMB\b", "megabytes"), (r"\bGB\b", "gigabytes"), (r"\bTB\b", "terabytes"), (r"(\d)\s?GiB\b", r"\1 gibibytes"), (r"(\d)\s?MiB\b", r"\1 mebibytes"), (r"(\d)\s?KiB\b", r"\1 kibibytes"),
        (r"(\d)\s?GbE\b", r"\1 gigabit Ethernet"), (r"(\d)\s?Gb\b", r"\1 gigabits"), (r"(\d)\s?Mb\b", r"\1 megabits"),
        (r"(\d)\u00a2", r"\1 cents"), (r"\ba kWh\b", "a kilowatt hour"), (r"\bkWh\b", "kilowatt hours"), (r"(\d)\s?°C\b", r"\1 degrees Celsius"), (r"(\d)\s?°F\b", r"\1 degrees Fahrenheit"),
        (r"(\d) s\b", r"\1 seconds"), (r"(\d) ms\b", r"\1 milliseconds"), (r"(\d) ns\b", r"\1 nanoseconds"), (r"(\d) (?:\u00b5s|us)\b", r"\1 microseconds"), (r"\b0x([0-9A-Fa-f]+)\b", lambda m: "hex " + " ".join(m.group(1).upper())), (r"\[ \]\s*", ""), (r"\[[xX]\]\s*", "done: "), (r"(\d) min\b", r"\1 minutes"), (r"(\d)\s?Wh\b", r"\1 watt hours"), (r"(\d)\u00be", r"\1 and three quarters"), (r"(\d)\u00bd", r"\1 and a half"), (r"(\d)\u00bc", r"\1 and a quarter"), (r",\s*,", ","),
        (r"(\d)\s?\u2013\s?(?=\d)", r"\1 to "),                       # 1–2 GB, 4–6: a range (an en dash only; 2026-12-07 is a date)
        (r"\b([Aa]n?) (\d[\d,.]*) (kilobyte|megabyte|gigabyte|terabyte|gigabit|megabit|watt|volt|kilowatt|second|minute|hour|degree)s\b", r"\1 \2 \3"), (r"(\d) (kilobyte|megabyte|gigabyte|terabyte|gigabit|megabit|watt|volt|kilowatt)s (?=(?!was\b|is\b|has\b|does\b|as\b|plus\b|less\b|minus\b)[a-z]+s\b|SSDs\b)", r"\1 \2 "), (r"(?<![\d.,])1 (kilobyte|megabyte|gigabyte|terabyte|gibibyte|mebibyte|kibibyte|gigabit|megabit|second|millisecond|degree|volt|watt|kilowatt|minute|watt hour)s\b", r"1 \1"),
        (r"\bTL;DR\b", "T L D R"),
        # A formula, as an engineer reads one aloud (the reports now carry them: ~/.claude/CLAUDE.md)
        (r"(?<![\w.])max\(", "the larger of ("), (r"(?<![\w.])min\(", "the smaller of ("), (r"(\w)\u00b2", r"\1 squared"),
        (r"\s*(?<![<>!=])=(?!=)\s*", " equals "), (r"\)\s*/\s*", ") over "),
        (r"(\b\w+|\))\s*\u2248\s*", lambda m: m.group(1) + (" about " if m.group(1).lower() in ("and", "or", "of", "is", "at", "to", "with", "by", "was", "be", "are", "were", "in", "on", "for", "from", "than", "each", "only", "just", "still", "then", "now", "but", "so", "the", "a", "an", "all", "every") else " is about ")), (r"\u2248\s*", "about "), (r"\s*\u2192\s*", " to "), (r"\u00b1\s*", "plus or minus "),
        (r"((?<![A-Za-z])[A-Za-z][\u2080-\u2089\u1d62\u2099\u209c]*|\d|\))\s*\u2265\s*", r"\1 is at least "), (r"((?<![A-Za-z])[A-Za-z][\u2080-\u2089\u1d62\u2099\u209c]*|\d|\))\s*\u2264\s*", r"\1 is at most "), (r"\u2265\s*", "at least "), (r"\u2264\s*", "at most "),
        # The letters a formula is written in, said (Kokoro is silent on a symbol it does not know)
        (r"\blog\u2082\s*(?:of\s+)?", "log base two of "), (r"\u0394", "delta "), (r"\s*\u00f7\s*", " divided by "), (r"(?<=[\w)\u0370-\u03ff])\s*/\s*(?=\u221a)", " over "), (r"(?:(?<=\b[A-Za-z])|(?<=[\d)\u0370-\u03ff]))\s+/\s+(?=[A-Za-z]{1,2}\b|[\d(\u0370-\u03ff])", " over "), (r"(?<=\w)\s+/\s+(?=\w)", ", "), (r"(?<=[\w)\u0370-\u03ff])\s+\+\s+(?=[\w(\u0370-\u03ff])", " plus "), (r"\bln\s*(?=[(\[])", "the natural log of "), (r"(?<=[\d)])\s*(?:\u00d7\s*)?\u221a\s*", " times the square root of "), (r"\u221a\s*", "the square root of "), (r"(?<![\w-])--(?=[a-z])", "dash dash "), (r"\[[\"']([\w ]+)[\"']\]", r" \1"), (r"(?<![\w-])-(?=[a-z]\s*(?:/\s|[*\u00d7\u00b7+=<>]|(?:(?:over|times|plus|minus)\s+(?:\d|[a-z]\b|\()|(?:is|equals)\b)))", "minus "), (r"(?<![\w-])(?<![=+*/\u00d7] )(?<![=+*/\u00d7])(?<!equals )(?<!plus )(?<!times )(?<!over )-(?=[A-Za-z])", "dash "), (r"(?:(?<=equals )|(?<=plus )|(?<=times )|(?<=over )|(?<=[=+*/\u00d7] ))-(?=[A-Za-z])", "minus "), (r"(?<=\w)/(?=[\s.,;:)]|$)", ""), (r"\u2211|\u03a3", "the sum of "),
        (r"\u03bc", "mu "), (r"\u03c3", "sigma "), (r"\u03c4", "tau "), (r"\u03b1", "alpha "), (r"\u03b2", "beta "), (r"\u03b3", "gamma "),
        (r"\u03bb", "lambda "), (r"\u03b8", "theta "), (r"\u03b5", "epsilon "), (r"\u03c0", "pi "), (r"\u03c1", "rho "), (r"\u03c9", "omega "),
        (r"\u03b4", "delta "), (r"\u03b7", "eta "), (r"[\u03a6\u03c6]", "phi "), (r"\u2032", " prime"), (r"\u2260\s*", "is not "), (r"\u221d\s*", "is proportional to "), (r"(\w)\u00b3", r"\1 cubed"),
        (r"\u2080", " zero"), (r"\u2081", " one"), (r"\u2082", " two"), (r"\u2083", " three"), (r"\u2099", " n"), (r"\u2092", " o"), (r"\u2090", " a"), (r"\u2091", " e"), (r"\u2093", " x"), (r"\u2096", " k"), (r"\u2098", " m"), (r"\u1d62", " i"), (r"\u209c", " t"),
        (r"\s*Available:\s*(?=\S*[/.]\w)\S+", ""), (r"\bcommits?\s+(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", "a commit"), (r"\s*\((?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\)", ""), (r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])(?:[0-9a-f]{13,39}|[0-9a-f]{41,128})\b", "a hash"), (r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", "a commit"),   # a commit code is for the eye
        (r"https?://[^\s)]+", ""), (r"\s*\(\s*[,;.]?\s*\)", ""),
        (r"(?<=[\w)])\^\(([^()]+)\)", r" to the \1"), (r"(?<=[\w)])\^(-?[\w.]+)", r" to the \1"), (r"(?<=\d)/(?=\()", " over "),                 # 2^18: "2 to the 18" (r"~/", ""), (r"(?<!\w)--(?=\w)", ""),
        (r"(?<=\w)/(?=[\w.])", " "),                                    # tools/voice/run: "tools voice run"
        (r"(?<=\w)\.(py|rs|cu|md|json|html|sh|tsv|toml|lock|mp4|wav|png|svg|txt|vtt|srt|yml|yaml|map|bin|log|csv)\b", r" dot \1"), (r"(?<=[A-Za-z0-9])@(?=[A-Za-z0-9])", " at "), (r"\s+([,;:])", r"\1")]


DASH = re.compile(r"^[\s\-\u2010-\u2015\u2212]*$")   # a cell of only a dash says "nothing here": skipped


HASH = re.compile(r"(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}")


def table_said(rows, has_head=True):
    rows = [["" if DASH.match(c or "") else c for c in r] for r in rows]
    """A table as a person reads one aloud: row by row, the row's name, then each cell after its column's heading. A
    table without headings (a list of names and values) is read a row at a time as "name: value"."""
    if not has_head:
        rows = [r for r in rows if any(c.strip() for c in r)]
        return " ".join((": ".join(" ".join(c.split()) for c in r if c.strip())).rstrip(".") + "." for r in rows)
    head, out = rows[0], []
    # Columns headed by commits (Table II of The Placement Fleet: five of them) are numbered, said once in order, so
    # each cell is not "a commit: 0.156" (8 December).
    hx = [i for i, h in enumerate(head) if i and HASH.fullmatch((h or "").strip())]
    if len(hx) >= 2:
        head = list(head)
        for k, i in enumerate(hx):
            head[i] = "commit %d" % (k + 1)
        out.append("The columns are %d commits, numbered 1 to %d in order." % (len(hx), len(hx)))
    for row in rows[1:]:
        cells = [" ".join(c.split()) for c in row]
        if not any(cells):
            continue
        parts = [cells[0]] + [("%s: %s" % (h, c) if h else c).rstrip(".") for h, c in zip(head[1:], cells[1:]) if c]
        out.append(", ".join(x for x in parts if x).rstrip(".") + ".")
    return " ".join(out)


def said(r):
    """What the voice says for one block of the page: EVERYTHING but what no one reads aloud, which is left to the
    eye: code, and the companions' list of files. A table is read row by row; a reference without its address.
    Codes and project words are the narrator's business (tools/voice/lexicon.tsv); here only what a page has and a
    caption does not: paths, citations, marks."""
    tag, t = r["tag"], " ".join(r["text"].split())
    if not t or tag == "PRE" or (r["mast"] and t.startswith("Companions")):
        return ""
    if tag == "TABLE":
        t = table_said(r["rows"] or [], r.get("head", True))
    if tag == "H2":                                    # "## IV. Results"; a "### I." is a subsection's letter
        t = re.sub(r"^[IVX]+(?:-[A-Z])?\.\s+", "", t)
    if r["refs"]:
        t = re.sub(r"^\[(\d+)\]\s*", r"\1. ", t)
    for pat, rep_ in SAID:
        t = re.sub(pat, rep_, t)
    return " ".join(t.split())


def aligned(tl):
    """The read blocks, one for each of the page timeline's reads, or a stop: never a voice out of step."""
    reads, segs = tl.pop("reads"), [s for s in tl["segments"] if s["kind"] == "read"]
    if len(reads) != len(segs) or any(abs(r["y1"] - s["y1"]) > 1 for r, s in zip(reads, segs)):
        raise SystemExit("teleprompt: the page's timeline has %d reads and the voice found %d blocks: has blocks() in "
                         "tools/report/page.html changed? Bring READS here into step with it." % (len(segs), len(reads)))
    looks = sum(1 for s in tl["segments"] if s["kind"] == "look")
    if looks != sum(2 if v["tall"] else 1 for v in tl.get("looks", [])):
        raise SystemExit("teleprompt: the page's timeline has %d looks and the voice found %d figures: has timeline() in "
                         "tools/report/page.html changed?" % (looks, len(tl.get("looks", []))))
    return reads


def description(page, reads, credit):
    """The YouTube description: the title, the report's TL;DR, Question and Summary when it has them (the form every
    video's report takes, ~/.claude/CLAUDE.md), what the video is, and whose voice reads it."""
    title = re.search(r"<title>(.*?)</title>", open(page).read(), re.S)
    up = [" ".join(r["text"].split()) for r in reads
          if re.match(r"(TL;DR|Question|Summary)\.", " ".join(r["text"].split()))]
    return "%s: read along\n\n%s%s\n\n%s\n" % (
        htmlmod.unescape(title.group(1).strip()) if title else page_name(page), "".join(u + "\n\n" for u in up),
        "The lab report's page, scrolled as it is read aloud: every figure held while its caption is read, every film "
        "zoomed to full screen and played in its own voice.", credit)


def page_name(page):
    """docs/NAME-lab-report.html -> NAME: the read-along is read in its report's voice."""
    base = os.path.basename(page)
    return base[:-len("-lab-report.html")] if base.endswith("-lab-report.html") else os.path.splitext(base)[0]


def film_voice(src, path, dur, scratch):
    """A page film's own voice: its kit's narration if the kit was spoken and is the film's length (a report's film is
    silent on the page and spoken on YouTube), or else the sound the file itself carries (an excerpt of a spoken film).
    A film started part way in ("#t=") has its voice from that second."""
    src, start = fragment(src)
    path = fragment(path)[0]
    if start:
        got = film_voice(src, path, dur + start, scratch)
        if not got:
            return None
        cut = os.path.join(scratch, "from-%s.wav" % re.sub(r"\W", "-", src))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % start, "-i", got[0], cut], check=True)
        return cut, got[1]
    keep = os.path.join(os.environ.get("ORRERY_OUTPUT", os.path.join(ROOT, "output")), "youtube",
                        os.path.basename(os.path.dirname(src)), "narration")
    if (os.path.basename(src) == "film.mp4" and os.path.exists(keep + ".wav") and os.path.exists(keep + ".json")
            and abs(voicing.seconds_of(keep + ".wav") - dur) <= 1.5):
        return keep + ".wav", json.load(open(keep + ".json")).get("voice", "")
    has = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    if not has:
        return None
    wav = os.path.join(scratch, "own-%s.wav" % re.sub(r"\W", "-", src))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "24000", wav], check=True)
    return wav, "recorded"


ZOOM, XF, HOLD = 0.9, 0.3, 0.4  # the zoom in and out; the crossfade to the film at its own size; the last frame held


def film_said(cap):
    """A film's caption as said before it plays: what the page says of it, less what is true only on the page."""
    cap = re.sub(r"\s*\((?:no sound|silent)[^)]*\)", "", " ".join(cap.split()))
    # said as every other caption is (7 December: a zoomed diagram's caption went to the voice with its ×, − and
    # file names as written)
    return said({"tag": "FIGCAPTION", "text": cap, "refs": False, "mast": False, "cls": "", "rows": None}) if cap else ""


def spoken_timeline(tl, reads, vid, scratch, base, vtab=None, vfig=None):
    """The page's timeline with each read block as long as its words take to say (never shorter than the page's own
    pace), and the lines to say: [{"at", "text", "voice"}], plus a film's own voice where one plays. A FILM IS ZOOMED
    TO: its caption is said with the page in view, the view closes on the film until it fills the frame, the film plays
    at its own size with its own voice, holds its last frame, and the view opens back onto the page.
    THREE VOICES (Paul, 7 December: "different voices for tables, and figure descriptions, from main content"): the
    body in the report's voice, a table in the second, a figure's or a film's caption in the third."""
    vtab, vfig = vtab or vid, vfig or vid
    says = [said(r) for r in reads]
    who = [vtab if r["tag"] == "TABLE" else vid for r in reads]
    inpl = {d["src"] for d in tl.get("inplace", [])}       # a paragraph's diagrams play in place, their captions unsaid
    caps = {src: film_said(c) for src, c in tl.get("caps", {}).items() if src not in inpl}
    lines = [{"id": str(i), "text": t, "voice": who[i]} for i, t in enumerate(says) if t]
    lines += [{"id": "cap:" + src, "text": c, "voice": vfig} for src, c in caps.items() if c]
    figs, firsts = [said({"tag": "FIGCAPTION", "text": v["cap"], "refs": False, "mast": False, "cls": "", "rows": None})
                    for v in tl.get("looks", [])], []
    for v in tl.get("looks", []):
        firsts += [True, False] if v["tall"] else [True]
    lines += [{"id": "fig:%d" % i, "text": c, "voice": vfig} for i, c in enumerate(figs) if c]
    for x in lines:
        x["speed"] = pace(x["voice"])
    secs = voicing.spoken_seconds(lines, scratch)
    segs, rows, t, k, lk, fig = [], [], 0.0, 0, 0, -1
    for s in tl["segments"]:
        d, s = s["t1"] - s["t0"], dict(s)
        # What is for the eye alone (a code listing, a picture with no caption) passes at three seconds and 800 pixels
        # a second, not at a reader's pace: 7 December, the appendix of From Cargo to a Mac Application held 29 of its
        # 97 minutes silent on its listings, src/mac.rs alone for 12.
        brisk = lambda d: min(d, 3.0 + abs(s.get("y1", 0) - s.get("y0", 0)) / 800.0)  # noqa: E731
        if s["kind"] == "look":
            said_here = False
            if firsts[lk]:
                fig += 1
                if figs[fig]:                      # a figure that carries its caption: held while it is read
                    d = max(brisk(d), LEAD + secs["fig:%d" % fig] + TAIL)
                    rows.append({"at": round(t + LEAD, 3), "text": figs[fig], "voice": vfig})
                    said_here = True
            if not said_here:
                d = brisk(d)
            lk += 1
        elif s["kind"] == "read":
            if says[k]:
                d = max(d, LEAD + secs[str(k)] + TAIL)
                rows.append({"at": round(t + LEAD, 3), "text": says[k], "voice": who[k]})
            else:
                d = brisk(d)
            k += 1
        elif s["kind"] == "film":
            fl = tl["films"][s["film"]]
            eye = max(0.0, d - 0.6 - fl["dur"])        # what the page gave the caption, read by the eye after the film
            a, cap = t + LEAD, caps.get(fl["src"], "")
            own = film_voice(fl["src"], os.path.join(base, fl["src"]), fl["dur"], scratch)
            if own:
                # A film with a voice of its own: its caption first, on the page, then the film. (A silent film of its
                # own story, longer than 12 s, was read the same way until 8 December: the caption on the still page
                # froze Taking the House for 14 s before its trial; it is now zoomed to at once, as a loop is.)
                if cap:
                    rows.append({"at": round(a, 3), "text": cap, "voice": vfig})
                    a += secs["cap:" + fl["src"]] + 0.3
                    eye = 0.0
                start = a + ZOOM                       # the view has landed: the crossfade happens with nothing moving
                out, loops = start + fl["dur"] + HOLD, 0
            else:
                # A silent film: an animated diagram (a loop of a few seconds) or a film of its own story. Zoomed to at
                # once, its caption said while it plays, and a loop played again for as long as the caption lasts
                # (7 December: read first on the still page, a long caption held the picture frozen for 13 to 17 seconds).
                start, play = a + ZOOM, fl["dur"]
                if cap:
                    rows.append({"at": round(start + 0.2, 3), "text": cap, "voice": vfig})
                    play = max(play, secs["cap:" + fl["src"]] + 0.8)
                    eye = 0.0
                loops = max(0, int(math.ceil(play / fl["dur"] - 0.05)) - 1)
                out = start + play + HOLD
            s["zoom"] = {"in": round(a, 3), "start": round(start, 3), "out": round(out, 3), "loops": loops}
            if own:
                rows.append({"at": round(start, 3), "wav": own[0], "voice": own[1], "text": ""})
            d = out + ZOOM + 0.5 + eye - t
        if s["kind"] == "look" and d > 10.0 and s["y0"] == s["y1"]:
            # A still picture held past ten seconds while its caption is said drifts a little down and back, so the
            # picture is never frozen (7 December: the two icons held 36 s, flagged frozen at 19 and 18 s).
            dy = min(48.0, d * 2.0) * (1 if s["y0"] + 48 <= tl["page"] - tl["height"] else -1)
            mid = round(t + d / 2.0, 3)
            segs.append(dict(s, t0=round(t, 3), t1=mid, y1=round(s["y0"] + dy)))
            segs.append(dict(s, t0=mid, t1=round(t + d, 3), y0=round(s["y0"] + dy), y1=s["y0"]))
            t += d
            continue
        s["t0"], s["t1"] = round(t, 3), round(t + d, 3)
        t += d
        segs.append(s)
    # The end: once the scroll can go no further and nothing is left to say, hold three seconds and stop, rather than
    # sit silent on the references for as long as the page would give a reader's eye.
    bottom, last = tl["page"] - tl["height"], max([r["at"] for r in rows] or [0.0])
    for i, s in enumerate(segs):
        if s["y0"] >= bottom and s["t0"] > last:
            segs, t = segs[:i] + [{"t0": s["t0"], "t1": round(s["t0"] + 3.0, 3), "y0": bottom, "y1": bottom, "kind": "look"}], s["t0"] + 3.0
            break
    for r in rows:
        if r.get("text"):
            r["speed"] = pace(r["voice"])
    return dict(tl, segments=segs, duration=t), rows


def photograph(page, w, total, dark, out, chunk=8000):
    """The whole page as one picture, shot in chunks (a window is kept under Chrome's limits) and stacked."""
    parts = []
    for k in range(math.ceil(total / chunk)):
        hk = min(chunk, total - k * chunk)
        shift = '<style>body{margin-top:-%dpx!important}</style>' % (k * chunk) if k else ""
        p = write_beside(page, prepared(page, dark, shift), "s%d" % k)
        part = out + ".%d.png" % k
        try:
            r = chrome(["--window-size=%d,%d" % (w, hk), "--virtual-time-budget=4000", "--screenshot=" + part, "file://" + p])
        finally:
            os.remove(p)
        if not os.path.exists(part):
            raise SystemExit("chrome took no picture: %s" % r.stderr[-300:])
        parts.append(part)
    subprocess.run(["magick"] + parts + ["-append", out], check=True)
    for q in parts:
        os.remove(q)


def positions(tl, fps):
    """The window's top at every frame: whole pixels, held where the timeline holds."""
    n = int(math.ceil(tl["duration"] * fps)) + fps
    segs, ys, i = tl["segments"], [], 0
    for f in range(n):
        t = f / fps
        while i < len(segs) and t >= segs[i]["t1"]:
            i += 1
        if i >= len(segs):
            y = segs[-1]["y1"] if segs else 0
        else:
            s = segs[i]
            y = s["y0"] + (s["y1"] - s["y0"]) * max(0.0, (t - s["t0"]) / max(1e-6, s["t1"] - s["t0"]))
        ys.append(int(round(min(max(0, y), max(0, tl["page"] - tl["height"])))))
    return ys


def in_place(tl, ys, fps):
    """The paragraphs' diagrams (tl["inplace"]), each with its window, the frames from when its top comes into the
    picture to when its bottom leaves, dealt into lanes: a lane holds diagrams of one size whose windows do not meet,
    so a few overlays carry hundreds of loops (7 December: 300 overlays in a chain cost 105 s for every 10 minutes of
    film; a lane is one overlay)."""
    h, items = tl["height"], []
    for d in tl.get("inplace", []):
        top, bot = d["y"], d["y"] + d["h"]
        a = next((f for f, y in enumerate(ys) if y < bot and y + h > top), None)
        if a is None:
            continue
        b = a
        for f in range(a, len(ys)):
            if ys[f] < bot and ys[f] + h > top:
                b = f
            elif ys[f] >= bot:
                break
        items.append(dict(d, a=a, b=b, w=int(d["w"]) // 2 * 2, h=int(d["h"]) // 2 * 2))
    lanes = []
    for it in sorted(items, key=lambda x: x["a"]):
        for ln in lanes:
            if (ln["w"], ln["h"]) == (it["w"], it["h"]) and ln["end"] + 1 < it["a"]:
                ln["items"].append(it)
                ln["end"] = it["b"]
                break
        else:
            lanes.append({"w": it["w"], "h": it["h"], "end": it["b"], "items": [it]})
    return lanes


def scroll_expr(tl, t0, t1):
    """The window's top as an expression of t over [t0, t1], as positions() reckons it (held, clamped, rounded)."""
    hi = max(0, tl["page"] - tl["height"])
    segs = [s for s in tl["segments"] if s["t1"] > t0 - 0.5 and s["t0"] < t1 + 0.5] or tl["segments"][-1:]
    ex = None
    for s in reversed(segs):
        span = max(1e-6, s["t1"] - s["t0"])
        e = "%.3f+%.4f*clip((t-%.4f)/%.4f,0,1)" % (s["y0"], s["y1"] - s["y0"], s["t0"], span)
        ex = e if ex is None else "if(lt(t,%.4f),%s,%s)" % (s["t1"], e, ex)
    return "round(clip(%s,0,%d))" % (ex, hi)


ZOOMS = 32          # films a move of the view holds
TILE = 100000       # rows between the tops of the page's tiles; each tile is that and one frame more


def page_tiles(shot, ys, w, h, fps, work):
    """The page as the film's ground: its inputs and the filters that make [s0], the window at each frame.

    FFmpeg will not decode a picture much over 190,000 pixels tall at this width (8 December: The Double Report's page,
    213,357 pixels, failed to load at all), so a taller page is cut into tiles TILE apart, each a frame taller than its
    stride: any window lies wholly in one tile. Each tile is held and cropped as the one picture was; a tile is laid
    over the first for the frames whose window it holds."""
    tall = int(subprocess.run(["magick", "identify", "-format", "%h", shot], capture_output=True, text=True, check=True).stdout)
    n = 1 if tall <= TILE + h else -(-(tall - h) // TILE)
    tops = [m * TILE for m in range(n)]
    lows = [min(tall, t + TILE + h) for t in tops]
    tile = [min(n - 1, y // TILE) for y in ys] or [0]
    ins, fc = [], []
    for m in range(n):
        path = shot
        if n > 1:
            path = os.path.join(work, "tile%d.png" % m)
            subprocess.run(["magick", shot, "-crop", "%dx%d+0+%d" % (w, lows[m] - tops[m], tops[m]), "+repage", path], check=True)
        cmds = os.path.join(work, "scroll%d.cmd" % m)
        first, last = None, None
        with open(cmds, "w") as f:
            for k, y in enumerate(ys):
                if tile[k] != m:
                    continue
                y = min(max(0, y - tops[m]), lows[m] - tops[m] - h)
                first = y if first is None else first
                if y != last:
                    f.write("%.4f crop@t%d y %d;\n" % (max(0, (k - 0.5) / fps), m, y))   # half a frame early: at k/fps, rounded up, it came a frame late
                    last = y
        ins += ["-i", path]
        fc.append("[%d:v]loop=loop=-1:size=1:start=0,setpts=N/%d/TB,sendcmd=f=%s,crop@t%d=%d:%d:0:%d%s"
                  % (m, fps, cmds.replace(":", "\\:"), m, w, h, first or 0, "[s0]" if n == 1 else "[t%d]" % m))
    if n > 1:
        cur = "t0"
        for m in range(1, n):
            on, a = [], None
            for k, tm in enumerate(tile + [-1]):
                if tm == m and a is None:
                    a = k
                elif tm != m and a is not None:
                    on.append("between(t,%.4f,%.4f)" % ((a - 0.5) / fps, (k - 0.5) / fps))
                    a = None
            nxt = "s0" if m == n - 1 else "u%d" % m
            fc.append("[%s][t%d]overlay=0:0:eof_action=pass:enable='%s'[%s]" % (cur, m, "+".join(on) or "0", nxt))
            cur = nxt
    return ins, fc


def film(page, tl, shot, out, fps, av1):
    w, h = tl["width"], tl["height"]
    ys = positions(tl, fps)
    work = tempfile.mkdtemp(prefix="tele-")
    base = os.path.dirname(os.path.abspath(page))
    # The page is decoded once and held by the loop filter: "-loop 1" on the image decoded the whole photograph (35,000
    # pixels tall for a long report) for every frame, five times the work of the film itself (7 December: 9.5 s
    # against 1.8 s for 8 s of video, the frames identical).
    ins, fc = page_tiles(shot, ys, w, h, fps, work)
    cur, k, zooms = "s0", len(ins) // 2 - 1, []
    # The paragraphs' diagrams, played where they stand while the page scrolls: each lane a run of loops and black
    # (the black never shows: the lane is drawn only in a diagram's window), laid at the diagram's place on the page.
    for j, ln in enumerate(in_place(tl, ys, fps)):
        parts, at, xs, yx, on = [], 0, [], [], []
        for it in ln["items"]:
            if it["a"] > at:
                fc.append("color=c=black:s=%dx%d:r=%d,format=yuv420p,setsar=1,trim=end_frame=%d,setpts=PTS-STARTPTS[l%dg%d]"
                          % (ln["w"], ln["h"], fps, it["a"] - at, j, len(parts)))
                parts.append("[l%dg%d]" % (j, len(parts)))
            n = it["b"] - it["a"] + 1
            loops = int(math.ceil(n / (it["dur"] * fps))) + 1
            ins += ["-threads", "1", "-stream_loop", str(loops), "-i", os.path.join(base, fragment(it["src"])[0])]
            k += 1
            fc.append("[%d:v]fps=%d,scale=%d:%d,format=yuv420p,setsar=1,trim=end_frame=%d,setpts=PTS-STARTPTS[l%dd%d]"
                      % (k, fps, ln["w"], ln["h"], n, j, len(parts)))
            parts.append("[l%dd%d]" % (j, len(parts)))
            at = it["b"] + 1
            t0, t1 = (it["a"] - 0.5) / fps, (it["b"] + 0.5) / fps
            on.append("between(t,%.4f,%.4f)" % (t0, t1))
            xs.append("%s*%d" % (on[-1], int(it["x"])))
            yx.append("%s*(%d-%s)" % (on[-1], int(round(it["y"])), scroll_expr(tl, t0, t1)))
        fc.append("%sconcat=n=%d:v=1:a=0,setpts=N/%d/TB[lane%d]" % ("".join(parts), len(parts), fps, j))
        fc.append("[%s][lane%d]overlay=x='%s':y='%s':eval=frame:eof_action=pass:enable='%s'[ip%d]"
                  % (cur, j, "+".join(xs), "+".join(yx), "+".join(on), j))
        cur = "ip%d" % j
    for s in tl["segments"]:
        if s["kind"] != "film":
            continue
        fl, z = tl["films"][s["film"]], s.get("zoom")
        t0 = z["start"] if z else s["t0"] + 0.3
        until = z["out"] + ZOOM if z else t0 + fl["dur"]
        loops = (z or {}).get("loops", 0)
        ins += (["-stream_loop", str(loops)] if loops else []) + ["-itsoffset", "%.3f" % t0, "-i", os.path.join(base, fragment(fl["src"])[0])]
        k += 1
        fw, fh, x, top = int(fl["w"]) // 2 * 2, int(fl["h"]) // 2 * 2, int(fl["x"]), int(fl["y"] - s["y0"])
        if z:
            # The film twice: at its place on the page, which the view closes on, and at the frame's size, faded in
            # as the view lands so the film plays sharp; its last frame held through the opening out.
            fc.append("[%d:v]fps=%d,tpad=stop_mode=clone:stop_duration=%.3f,split[a%d][b%d]" % (k, fps, max(0.5, until - t0 - fl["dur"] * (loops + 1) + 1), k, k))
            fc.append("[a%d]scale=%d:%d[f%d]" % (k, fw, fh, k))
            fc.append("[b%d]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,format=yuva420p,"
                      "fade=t=in:st=%.3f:d=%.3f:alpha=1,fade=t=out:st=%.3f:d=%.3f:alpha=1[g%d]" % (k, w, h, w, h, t0, XF, z["out"] - XF, XF, k))
            cx, cy = x + fw / 2.0, top + fh / 2.0
            rw, rh = (fw, fw * h / float(w)) if fw * h > fh * w else (fh * w / float(h), fh)
            zooms.append((k, z, cx - rw / 2, cy - rh / 2, rw, rh, t0))
        else:
            fc.append("[%d:v]scale=%d:%d,fps=%d[f%d]" % (k, fw, fh, fps, k))
        fc.append("[%s][f%d]overlay=%d:%d:eof_action=pass:enable='between(t,%.3f,%.3f)'[s%d]" % (cur, k, x, top, t0, until, k))
        cur = "s%d" % k
    if zooms:
        # One move of the view for all the films: e(t), eased from 0 (the page) to 1 (the film's rectangle fills the
        # frame) and back; the corners of the source that land on the frame's corners, at subpixel steps (no jitter).
        # A move holds at most ZOOMS films: FFmpeg would not set up one holding 103 (8 December: The Double Report,
        # "Cannot allocate memory"; 80 went), and the films' windows do not meet, so the moves run one after another.
        T = "(in/%d)" % fps
        for c in range(0, len(zooms), ZOOMS):
            es, part = [], zooms[c:c + ZOOMS]
            for _, z, rx, ry, rw, rh, _ in part:
                u = "min(clip((%s-%.3f)/%.3f,0,1),clip((%.3f-%s)/%.3f,0,1))" % (T, z["in"], ZOOM, z["out"] + ZOOM, T, ZOOM)
                es.append(("(%s*%s*(3-2*%s))" % (u, u, u), rx, ry, rw, rh))
            sx0 = "+".join("%s*%.2f" % (e, rx) for e, rx, ry, rw, rh in es)
            sy0 = "+".join("%s*%.2f" % (e, ry) for e, rx, ry, rw, rh in es)
            sx1 = "%d+" % w + "+".join("%s*%.2f" % (e, rx + rw - w) for e, rx, ry, rw, rh in es)
            sy2 = "%d+" % h + "+".join("%s*%.2f" % (e, ry + rh - h) for e, rx, ry, rw, rh in es)
            on = "+".join("between(t,%.3f,%.3f)" % (z["in"] - 0.1, z["out"] + ZOOM + 0.1) for _, z, *_ in part)
            fc.append("[%s]perspective=x0='%s':y0='%s':x1='%s':y1='%s':x2='%s':y2='%s':x3='%s':y3='%s':sense=source:eval=frame:"
                      "interpolation=linear:enable='%s'[zz%d]" % (cur, sx0, sy0, sx1, sy0, sx0, sy2, sx1, sy2, on, c))
            cur = "zz%d" % c
        for k, z, *_ , t0 in zooms:
            fc.append("[%s][g%d]overlay=0:0:eof_action=pass:enable='between(t,%.3f,%.3f)'[o%d]" % (cur, k, t0, z["out"], k))
            cur = "o%d" % k
    enc = (["-c:v", "libsvtav1", "-crf", "42", "-preset", "6", "-svtav1-params", "scm=1:tune=0", "-g", str(fps * 20)] if av1
           else ["-c:v", "libx264", "-preset", os.environ.get("TELEPROMPT_PRESET", "veryslow"), "-crf", "27", "-tune", "animation", "-g", str(fps * 20), "-bf", "4"])
    graph = os.path.join(work, "graph.txt")         # hundreds of loops make a graph too long for a command line
    open(graph, "w").write(";\n".join(fc))
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-/filter_complex", graph, "-map", "[%s]" % cur,
                        "-t", "%.2f" % (len(ys) / fps), "-r", str(fps), "-pix_fmt", "yuv420p"] + enc + ["-movflags", "+faststart", out],
                       capture_output=True, text=True)
    shutil.rmtree(work, ignore_errors=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg: %s" % r.stderr[-600:])


PLAYER = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<style>html,body{margin:0;background:#111;height:100%%}#v{position:relative;overflow:hidden;margin:0 auto;background:#000}
#p{position:absolute;left:0;top:0;will-change:transform}#p img{display:block}video{position:absolute}
#c{position:fixed;left:0;right:0;bottom:0;display:flex;gap:8px;padding:8px;background:#000a;color:#ddd;font:13px system-ui}
#c input{flex:1}</style>
<div id="v"><div id="p">%(tiles)s</div></div><div id="c"><button id="b">Play</button><input id="r" type="range" min="0" max="1000" value="0"><span id="t"></span></div>
<script>
fetch("timeline.json").then(function(r){return r.json()}).then(function(tl){
var v=document.getElementById("v"),p=document.getElementById("p"),b=document.getElementById("b"),r=document.getElementById("r"),tt=document.getElementById("t");
v.style.width=tl.width+"px";v.style.height=tl.height+"px";
function fit(){var s=Math.min(innerWidth/tl.width,(innerHeight-40)/tl.height,1);v.style.transform="scale("+s+")";v.style.transformOrigin="top center"}fit();addEventListener("resize",fit);
var vids=tl.films.map(function(f){var e=document.createElement("video");e.src=f.src;e.muted=true;e.playsInline=true;e.style.left=f.x+"px";e.style.top=f.y+"px";e.style.width=f.w+"px";e.style.height=f.h+"px";e.style.display="none";p.appendChild(e);return e});
function y(t){for(var i=0;i<tl.segments.length;i++){var s=tl.segments[i];if(t<s.t1)return[s.y0+(s.y1-s.y0)*Math.max(0,(t-s.t0)/(s.t1-s.t0)),s]}var l=tl.segments[tl.segments.length-1];return[l.y1,l]}
var t=0,run=false,last=0,shown=-1;
function draw(){var a=y(t),s=a[1];p.style.transform="translateY("+(-Math.round(Math.min(a[0],tl.page-tl.height)))+"px)";
var want=s.kind==="film"?s.film:-1;if(want!==shown){if(shown>=0){vids[shown].pause();vids[shown].style.display="none"}if(want>=0){var e=vids[want];e.style.display="block";e.currentTime=Math.max(0,t-s.t0-0.3);if(run)e.play()}shown=want}
r.value=Math.round(1000*t/tl.duration);tt.textContent=Math.floor(t/60)+":"+("0"+Math.floor(t%%60)).slice(-2)+" / "+Math.floor(tl.duration/60)+":"+("0"+Math.floor(tl.duration%%60)).slice(-2)}
function loop(now){if(!run)return;t=Math.min(tl.duration,t+(now-last)/1000);last=now;draw();if(t>=tl.duration){run=false;b.textContent="Play";return}requestAnimationFrame(loop)}
b.onclick=function(){run=!run;b.textContent=run?"Pause":"Play";if(run){last=performance.now();if(shown>=0)vids[shown].play();requestAnimationFrame(loop)}else if(shown>=0)vids[shown].pause()};
r.oninput=function(){t=tl.duration*r.value/1000;shown=-2;draw()};draw()});
</script>
"""


def bundle(page, tl, shot, out, tile=4000):
    os.makedirs(out, exist_ok=True)
    tiles = []
    for k in range(math.ceil(tl["page"] / tile)):
        name = "page-%02d.webp" % k
        subprocess.run(["magick", shot, "-crop", "%dx%d+0+%d" % (tl["width"], tile, k * tile), "+repage", "-quality", "80", "-define", "webp:method=6",
                        os.path.join(out, name)], check=True)
        tiles.append('<img src="%s" width="%d" alt="">' % (name, tl["width"]))
    base = os.path.dirname(os.path.abspath(page))
    os.makedirs(os.path.join(out, "films"), exist_ok=True)
    tl = json.loads(json.dumps(tl))
    for f in tl["films"]:
        file, start = fragment(f["src"])
        dst = os.path.join("films", os.path.basename(file))
        shutil.copy(os.path.join(base, file), os.path.join(out, dst))
        f["src"] = dst + ("#t=%g" % start if start else "")
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"))
    title = re.search(r"<title>(.*?)</title>", open(page).read(), re.S)
    open(os.path.join(out, "index.html"), "w").write(PLAYER % {"title": (title.group(1) if title else "Read along"), "tiles": "".join(tiles)})


def excerpts(tl, base, work):
    """A film the page starts part way in ("#t=31.9") cut to its excerpt before it is filmed, so the encode plays and
    loops the excerpt as any film: seeking the whole file in the encode (8 December) let Network's Film 1 end its
    8 s while the view stayed zoomed on the page's black video for 30 s."""
    for k, fl in enumerate(tl.get("films", [])):
        f, start = fragment(fl["src"])
        if start:
            cut = os.path.join(work, "excerpt-%d.mp4" % k)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % start, "-i", os.path.join(base, f), "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-an", cut], check=True)
            fl["src"] = cut


def main(a):
    if len(a) < 2:
        print(__doc__)
        sys.exit(2)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    page, out = a[0], a[1]
    w, h = (int(x) for x in opt("--size", "1280x720").split("x"))
    fps, wpm, dark, av1 = int(opt("--fps", 15)), int(opt("--wpm", 180)), "--dark" in a, "--av1" in a
    # A film read fast must not wait on the page: the page's own pace is the least time a block is given, and at 180
    # words a minute it would hold each block past a voice that reads at 240 (14 December 2026).
    if film_pace(page_name(page)) and not opt("--wpm"):
        wpm = int(wpm * film_pace(page_name(page)) * 1.4)
    if out == "--lines":
        tl = timeline(page, w, h, wpm, dark, reads=True)
        reads = aligned(tl)
        for r in reads:
            t = said(r)
            print("%-10s %s" % (r["tag"] + ("*" if r["tag"] == "TABLE" else ""), t if t else "(to the eye) " + " ".join(r["text"].split())[:90]))
        inpl = {d["src"] for d in tl.get("inplace", [])}
        for src, c in tl.get("caps", {}).items():
            if src not in inpl:
                print("%-10s %s" % ("FILM", "%s, then zoomed to: %s" % (film_said(c) or "(no caption)", src)))
        if inpl:
            print("%-10s %d paragraph diagrams, played in place as the page passes, captions to the eye" % ("INPLACE", len(inpl)))
        for v in tl.get("looks", []):          # a picture held on screen while its caption is said: cards, bridges, images
            if v.get("cap"):
                print("%-10s %s" % ("LOOK", said({"tag": "FIGCAPTION", "text": v["cap"], "refs": False, "mast": False, "cls": "", "rows": None})))
        n = sum(len(said(r).split()) for r in reads)
        print("%d blocks, %d spoken, %d words to say" % (len(reads), sum(1 for r in reads if said(r)), n))
        return
    spoken = "--silent" not in a
    if spoken:
        voicing.voice_ready()                      # before Chrome, before a frame: no voice, no film
    tl = timeline(page, w, h, wpm, dark, reads=spoken)
    work = tempfile.mkdtemp(prefix="tele-voice-")
    rows, name = [], page_name(page)
    FILM_PACE[0] = film_pace(name)
    if spoken:
        vid, vtab, vfig = (voicing.voices(name, 3) + [None, None])[:3]
        reads = aligned(tl)
        tl, rows = spoken_timeline(tl, reads, vid, work, os.path.dirname(os.path.abspath(page)), vtab, vfig)
    excerpts(tl, os.path.dirname(os.path.abspath(page)), work)
    shot = os.path.splitext(out)[0] + "-page.png"
    photograph(page, w, tl["page"], dark, shot)
    master = os.path.join(work, "silent.mp4") if spoken else out
    film(page, tl, shot, master, fps, av1)
    if opt("--bundle"):
        bundle(page, tl, shot, opt("--bundle"))
    os.remove(shot)
    voiced = ""
    if spoken:
        keep = os.path.splitext(out)[0] + ".narration"
        rec = voicing.voiced(master, out, name, lines=rows, keep=keep)
        credit = ("Narration: synthetic voices, made on this Mac by orrery's narrator, tools/voice; no person spoke it. "
                  "The report in %s; the tables in %s; the figures and films in %s." % (vid, vtab, vfig))
        open(os.path.splitext(out)[0] + ".txt", "w").write(description(page, reads, credit))
        said_rows = [r for r in rec["lines"] if r.get("text")]
        voiced = ", read by %s (tables %s, figures %s): %d blocks spoken, latest %.2fs late" % (vid, vtab, vfig, len(said_rows), rec["latest"])
    shutil.rmtree(work, ignore_errors=True)
    films = sum(1 for s in tl["segments"] if s["kind"] == "film")
    print("%s: %d:%02d, %d films played, %d KB (the page %d px, %d words a minute%s)" % (
        out, tl["duration"] // 60, tl["duration"] % 60, films, os.path.getsize(out) // 1024, tl["page"], wpm, voiced))


if __name__ == "__main__":
    main(sys.argv[1:])
