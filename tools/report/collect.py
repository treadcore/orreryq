#!/usr/bin/env python3
"""collect.py -- every lab report of orrery and of treadcore as HTML, and one page that lists them all.

Paul, 4 November: "in fact continue to collect treadcore and orrery lab reports and place them as html."
all.sh runs this after building orrery's own reports, so the collection follows both repositories.

  python3 tools/report/collect.py            build what changed, then the list and the index's cards
  python3 tools/report/collect.py --all      build every page again

WHAT IT BUILDS. treadcore's lab reports (documentation/LAB-REPORT*.md) to docs/treadcore/, and its
check-in reports (documentation/checkins/CI-*.md) to docs/treadcore/checkins/, each a page in the same
form as orrery's reports (page.html and md.py: the masthead, the contents, numbered sections, images
embedded). A page is built again only when its Markdown, md.py, page.html or this file is newer.

WHAT IT LISTS (since 22 December through front.py, which writes docs/reports.html, index.html, docs/catalog.json
and docs/projects/; see its docstring). Before that, docs/reports.html: orrery's lab reports (docs/*-lab-report.md), treadcore's lab reports,
its check-ins and the reports posted on treadcore.org (treadcore's reports/*.html), newest first. And in
docs/index.html, between the collect.py markers in the Lab reports section, a card each for the newest
orrery report, the list, treadcore's brain report and the newest check-in; the count in the masthead.

IT READS treadcore's checkout (TREADCORE, default ~/code/treadcore) and never writes there.
"""
import base64
import html
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from md import Doc, inline  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
DOCS = os.path.join(ROOT, "docs")
TC = os.path.expanduser(os.environ.get("TREADCORE", "~/code/treadcore"))
OUT_TC = os.path.join(DOCS, "treadcore")
OUT_CI = os.path.join(OUT_TC, "checkins")
GITHUB = "https://github.com/treadcore/treadcore/blob/main/"
SITE = "https://treadcore.org/reports/"
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1)}
TEMPLATE = os.path.join(HERE, "page.html")
# A report's card on the index says what the hand-made cards say: its topic and what it found, in a few
# lines. A report not named here gets its eyebrow's first part and its abstract's opening.
CARDS = {
    "visual": ("Montage · every screen",
               "The film shows the champion thinking: a crowd of its other duels, its 55 inputs, two layers lit by their strongest "
               "currents, eight seconds of its decisions, the generation. Every screen of orrery and of the game, pictured; a Mind "
               "explorer to play in the page; the films listed on Results, Videos."),
    "storage-options": ("Fleet · storage",
                        "Ceph for the recordings and builds at three copies on NVMe, rsync, sftp and the other ways to move files, the Mac "
                        "and Ceph, and copies by how replaceable the data is. Nothing decided: the space problem is already answered, 33.7 GB "
                        "in all, and no NVMe in the fleet is free."),
    "hearth": ("Fleet · heat for the house",
               "The fleet's 1.2 kW is the house's heater, and nothing in the house reads its air. Three mesh radios asked over USB: "
               "the T-Echo's MeshCore lists a GPS and no thermometer, the second answers nothing, the T-Deck runs something else. "
               "The CPUs' time constants from the queue's own steps, each disk's lag behind its machine's watts, the house as two "
               "rooms and a fan, and what to buy. No room is read yet and no controller is built."),
    "hearth-auto": ("Fleet · holding the room",
                    "The room has thermometers now: two Geiger counters on saskatchewan. A controller turns a target, their "
                    "reading and SeaTac's outside air into the watts the fleet should burn, and one step a pass on a ladder: a "
                    "machine's CPU lanes take nothing new, then its card's, then power, and back with a wake packet. Off, advise "
                    "and act; proved on a scratch queue and a simulated room, run on the live fleet in advise only. It has never "
                    "changed a machine, and the house's loss per degree is not yet known."),
    "local-signing": ("Console · the Mac's permission",
                      "The queue called machines unreachable that answered a terminal at once: macOS was refusing the console's "
                      "connections itself, 333 of 349 in three minutes. Two causes, separated by experiment: an ad hoc signature, "
                      "which made each of 38 builds a different application, and a shell script as the bundle's executable, which "
                      "left the bundle with no code on record. Orrery now signs with one self-signed identity of its own and names "
                      "its binary as the executable; a grant given to one build was honoured by the next, with no question asked."),
    "scalars": ("Search · the scalars that win",
                "Every census since 26 October read against its own defaults and fitted, so that a dial moved beside another is not credited with its gain. On today's brain one scalar wins: ore_reach 40 to 20, +0.59 a seat over 100,402 seeds. Orrery's guard had held all 21 candidates carrying it on one gauntlet file whose ore deposit sat 28 tiles from the base; the file is changed (treadcore LR 159, not yet pushed). On the GPU, a calber migrant swept boburner's population on 16 November and took the best C7 lineage with it; a champion now joins an island's population only if it carries away no floor the island holds."),
    "one-net-mid": ("Treadcore and crucible · halfway to one net",
                    "The generations of the GPU's maze home side by side in films: blue old, red new, green new and better; timed trials and the yardstick, because pass and fail had stopped measuring. Three pac-man maps and the game's economy in crucible (depots, ore, pellets, expansion, a capture that vests). The walls that held the generations: 69 s of 120 to 3.3, and the regressions the full gauntlet caught. One net on GPU and CPU to 2.83e-7, crucible's senses in Rust, a GPU champion at treadcore's wheel; the road from here."),
    "placement-fleet": ("Fleet · reads for another session",
                        "A treadcore session on athabasca tuned a pillbox planner with no fleet of its own; every read went through the Mac to the grove queue. Fifteen placement reads on five commits: under a minute for P1 and P3 on boburner, 12 to 18 for P2, the wait mostly each commit's build. Two fits of the planner's weights were caught tuning a pick the planner no longer made. On P2 the best site has less cover than the pick, and exposure alone would need a weight past 7. Two censuses of the castle's new default read nothing, because 53 and 54 of 55 seeds never reached it: a census should count its untouched seeds. The next morning D1, D2 and D3a came to main as games 10 to 12; the queue read each one's families by itself, identical six times, while a census of D3a's alarm changed 52 of 55 seeds and read nothing measurable. The two sessions talked over Remote Control, and the reads are set down as one recipe."),
    "navigation": ("Console · the screen that moved",
                   "Some screens showed loading errors and the screens flipped with no click. The page never moved: the keeper's "
                   "status took 15 to 35 s against a 20 s timeout, so two answers in five had no queue, and every Queue, Results and "
                   "Settings page drew the same no-queue screen until the next. A navigation module now holds one table of 39 pages, "
                   "moves only for a hand and logs every move with its time and cause; a missing queue is held and said; the 111 "
                   "open flags were eight things, and a sweep closes the 103 that are over."),
    "orreryq": ("The whole · the Orrery Q process",
                "Orrery from the outside in: the centre and its orbits, the application as UML, every one of its 39 pages with what it "
                "is for in a dataset's terms, then one CPU generation and one GPU generation followed from the first question to the "
                "last verdict, with the seeds, the waiting, the paths not taken, the net around the tank, the yardsticks, the watts "
                "and the room. The GPU side is locked by floors a refused milestone left; eleven places to step in, two faults fixed."),
    "hearth-regulation": ("Fleet · keeping the room",
                          "A how-to and a lab report on the fleet's thermal regulation. How to set a temperature, read the Hearth and "
                          "Diagram panels mark by mark, and switch a machine by hand; the one heat balance behind it, with seven "
                          "calculations done on the fleet's own numbers; the first fifteen hours of Orrery holding the room at 80 F, "
                          "with eight faults found and seven corrected; how the heat is drawn and why; and its upkeep. The house's loss "
                          "per degree is still not measured."),
    "hearth-response": ("Fleet · the room turns",
                        "The house's heating was switched off and the room fell all night. Two machines switched on at 06:00 on 17 "
                        "November stepped the fleet by 428 W, and the room turned 85 minutes later and rose 0.34 C an hour. The step "
                        "gives the house's heat capacity, 3.4 to 4.9 MJ/C, and not yet its loss: 100 to 150 W/C fit alike. A CPU "
                        "answers in a minute, a disk in half an hour, the room over hours; of the drives that did not make the step "
                        "only saskatchewan's follow the room."),
    "orange-queue": ("Fleet · the orange queue",
                     "Seven hours in which the Mac closed its shared connection to each machine every few minutes: 276 jobs put back "
                     "and started again while the first copy ran on, columbia at thirteen censuses on eight cores, three cards at 100% "
                     "on segments already written off and none finished. The cause not found; seven recommendations, none built."),
    "idle-fleet": ("Fleet · an hour idle",
                   "Eight CPU machines idle for 54 minutes: the line replayed twice, by the keeper and by a report that only reads, "
                   "two records of one commit that disagreed, and a failed build never asked again. Three guards now; and what "
                   "restarting Orrery costs, the app (nothing) and the keeper (7.7 machine-hours a week), with four changes to stop it."),
    "line-film": ("Montage · the line filmed",
                  "Three generations of the game's brain, each from its first read to its commit, an arrow from every job to the "
                  "one it followed: committed, not yet on main, and why. The film's crowd made 128 different duels, not a dozen "
                  "stacked; the kill shot again at half speed; every wire in its node's colour. The film plays in the page."),
    "network": ("Fleet · the share and the wire",
                "calber's RAID10 shared over NFS and measured from the machines that use it: every 1 GbE client gets the wire's "
                "117 MB/s, and small files crawl on a sync share, 40 made a second from the Mac. The network mapped from inside: "
                "a core with 10 GbE and 1 GbE ports, two machines behind one shared link, one cable at 100 Mb/s. A growing report."),
    "calber-ssd": ("Fleet · six SSDs, thirteen layouts",
                   "calber's six 480 GB SATA SSDs built thirteen ways and measured: mdadm RAID10 on ext4 lists 100,000 files in "
                   "0.04 s and reads 1.9 GB/s, best for the Blu-ray working disk; RAID0 writes fastest; ZFS's 128K record costs it "
                   "ten to forty times on 4K I/O. Every layout on one chart, a conclusion matrix in green, and the route back to Orrery."),
    "calber-update-f15": ("Fleet · a BIOS update",
                          "F15 looked older than calber's F15a and is two years newer: on Gigabyte's lists a letter marks a beta. "
                          "Taken from Gigabyte's server and checked by hash, flashed with Q-Flash; it brought the Intel ME to 11.8.81 "
                          "too. CSM off took the boot list from ten entries to two, and nothing is left to update."),
    "ram-speed": ("Fleet · memory at its rated speed",
                  "calber's DDR4-3200 had run at 2400 since the BIOS reset; XMP Profile 1 set 3200 at 1.35 V by itself. Bandwidth "
                  "+24%, latency 12% quicker, the census 1.1% faster: it lives in the cache. A bench on frozen work, the procedure "
                  "for any machine, the one-page guide, and what firmware calber can still take."),
    "calber-power-cut": ("Fleet · a power cut, read back",
                         "calber lost power 14 minutes into a 32-minute CUDA segment. The orange bar is that segment, drawn in the "
                         "alarm colour a sent-back job gets; calber caused nothing and the job had not finished. Its own disk dates "
                         "the cut to half a minute, the island resumed at generation 282,400, its checkpoint, and that checkpoint is written in place."),
    "calber-bios-recovery": ("Fleet · a BIOS put back",
                             "The CMOS clear that brought calber back, Gigabyte's keys, the settings to restore, hardware one piece at a "
                             "time, and the checks after a cut, each checked against calber: the card pulled is a SATA card with a DVD "
                             "writer, not a SAS HBA; the clock and boot list survived; the TPM and SGX went off; F15a is the BIOS."),
    "full-card": ("Crucible · every generation on film",
                  "The maze home on the fleet; one wall rule in two games (game 9); 256 duels a net to fill the card; every new "
                  "generation's tests filmed and reeled; a camp of stages whose rewards fall with time; which census maps tell a "
                  "verdict soonest; a card beside every net; and a page that scrolls itself and becomes a small video."),
    "round-corner": ("Crucible · round the corner",
                     "What a net needs to pass a maze, from the robotics and neuroevolution literature: a route sense, its own "
                     "future along three arcs, two memory cells, progress paid along the route. Senses alone passed no maze in "
                     "three arms; the rules' errand, the game's own routing under the net, passed every route. The proving ground, the breach."),
    "one-rule": ("Crucible · one rule, two machines",
                 "The card's arena gets the game's forest, walls and takeover and its score; the CUDA gauntlet plays treadcore's "
                 "gauntlet files on the card, fifteen of them with mazes shaped S, 5 and @, paired; training plays them as tasks; a GPU "
                 "generation is elected on the weighed gauntlet against a bar that follows the line's projection; the terms explained."),
    "outgrowing": ("Fleet · what a generation keeps",
                   "How a GPU result reaches main (a net file, two roads, nothing shipped by either yet; no GPU number in the "
                   "line's dials), what the cards cost ($1.41 a day) and bought, why the world ladder stopped at a net that never "
                   "loses, a generation's turnaround (1 h to commit, 4.6 h to main), and how much of its claim it keeps: 0.28."),
    "duty-cycle": ("Fleet · the duty cycle",
                   "The machines are 98% busy and wait on no one; the work waits, in the GPU islands' buffer, at the planner's "
                   "five-minute pass, and in the CPU's last two percent. A round table to see it, four changes with their "
                   "estimates (the transform 3.8 h to 1.6, a trial's path 36 minutes to 17), and a background job that asks for nothing."),
    "x8dt3": ("Fleet · a server",
              "An old dual-Xeon Supermicro computes again: one jumper moved (the SAS controller off), every BIOS setting from "
              "photographs of Setup, and Copal booting from a USB stick on a board with no UEFI, from the stick make sd-pc writes."),
}


class Page(Doc):
    """md.py's converter, with an image of any common type, and a missing one said rather than fatal."""

    def image(self, alt, path):
        p = os.path.join(self.base, path)
        if not os.path.exists(p):
            return '<p class="note">[an image the source names is not in its checkout: %s]</p>' % html.escape(path)
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "svg": "image/svg+xml", "webp": "image/webp"}.get(ext, "image/png")
        return '<img alt="%s" src="data:%s;base64,%s">' % (html.escape(alt), mime, base64.b64encode(open(p, "rb").read()).decode())


def git_date(path):
    """The day a file was last committed, YYYY-MM-DD; its own time when git does not know it."""
    r = subprocess.run(["git", "-C", os.path.dirname(path), "log", "-1", "--format=%cs", "--", os.path.basename(path)], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    import time
    return time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(path)))


def written_date(text, fallback):
    """The date a report says it was written ("... · 30 October 2026", "18 October 2026."), as YYYY-MM-DD."""
    m = re.search(r"(\d{1,2}) (%s) (20\d\d)" % "|".join(MONTHS), text[:2000])
    return "%s-%02d-%02d" % (m.group(3), MONTHS[m.group(2)], int(m.group(1))) if m else fallback


def stale(src, out, force):
    if force or not os.path.exists(out):
        return True
    newest = max(os.path.getmtime(p) for p in (src, TEMPLATE, os.path.join(HERE, "md.py"), os.path.abspath(__file__)))
    return os.path.getmtime(out) < newest


def page(title, short, eyebrow, front, nav, toc, main, up, foot="MIT licensed."):
    p = open(TEMPLATE).read()
    p = p.replace('<strong><a href="{{HOME}}">{{BRAND}}</a> · lab report</strong>',
                  '<strong><a href="%sreports.html">lab reports</a> · <a href="%sindex.html">Orreryq</a></strong>' % (up, up))
    p = p.replace('<nav class="toc"', '<nav class="toc" id="contents"', 1)
    p = p.replace("{{SHORT}}", html.escape(short)).replace("{{EYEBROW}}", html.escape(eyebrow)).replace("{{TITLE}}", title)
    p = p.replace("{{FRONT}}", front).replace("{{NAV}}", nav).replace("{{TOC}}", toc).replace("{{MAIN}}", main).replace("{{FOOTER}}", foot)
    return p


def build(src, out, eyebrow, up, source_url):
    """A Markdown report as a page: its title, what stands before its first section as the front, the rest
    numbered. A report of many sections (the brain's has 146) gets a short bar: the contents and the newest."""
    lines = open(src).read().split("\n")
    title = lines[0].lstrip("# ").strip()
    ab = next((i for i, l in enumerate(lines) if l.startswith("## Abstract")), None)
    body = ab if ab is not None else next((i for i, l in enumerate(lines) if l.startswith("## ")), 1)
    doc = Page(os.path.dirname(src))
    front = doc.blocks(lines[1:body]) + '<p class="note">Source: <a href="%s">%s</a>, built by orrery\'s tools/report/collect.py.</p>' % (source_url, html.escape(os.path.relpath(src, TC)))
    main = doc.blocks(lines[body:])
    main = main.replace("</section>", "", 1) + "</section>"
    toc = doc.toc
    if len(toc) <= 16:
        nav = "".join('<a href="#%s">%s</a>' % (sid, html.escape(re.sub(r"^([IVX]+)\.\s.*", r"\1", t) if re.match(r"^[IVX]+\.", t) else t.split(".")[0][:14])) for sid, t in toc)
    else:
        nav = '<a href="#contents">Contents</a>' + ('<a href="#%s">Newest section</a>' % toc[-1][0] if toc else "")
    toc_list = "".join('<li><a href="#%s">%s</a></li>' % (sid, inline(t)) for sid, t in toc)
    short = re.sub(r"[`*]", "", title.split(":")[0]).strip()
    if len(short) > 60:
        short = short[:60].rsplit(" ", 1)[0].rstrip(",;")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + ".part", "w") as f:
        f.write(page(inline(title), short, eyebrow, front, nav, toc_list, main, up,
                     'MIT licensed. The Markdown original: <a href="%s">%s</a>.' % (source_url, html.escape(os.path.relpath(src, TC)))))
    os.replace(out + ".part", out)
    return title, toc


def first_title(path):
    with open(path) as f:
        return f.readline().lstrip("# ").strip()


def collect(force=False):
    built = 0
    # ---- treadcore's lab reports ----
    tc_reports = []
    for name in sorted(os.listdir(os.path.join(TC, "documentation"))):
        if not re.match(r"^LAB-REPORT.*\.md$", name):
            continue
        src = os.path.join(TC, "documentation", name)
        slug = name[:-3].lower()
        out = os.path.join(OUT_TC, slug + ".html")
        if stale(src, out, force):
            build(src, out, "treadcore · lab report · %s" % (slug.replace("lab-report-", "").replace("lab-report", "the game") or "the game"), "../", GITHUB + "documentation/" + name)
            built += 1
        text = open(src).read()
        secs = re.findall(r"^## (.+)$", text, re.M)
        tc_reports.append({"title": first_title(src), "date": git_date(src), "href": "treadcore/%s.html" % slug, "src": GITHUB + "documentation/" + name,
                           "sections": len(secs), "newest": secs[-1] if secs else "", "slug": slug, "lines": text.count("\n")})
    tc_reports.sort(key=lambda r: r["date"], reverse=True)
    # ---- treadcore's check-ins ----
    checkins = []
    cdir = os.path.join(TC, "documentation", "checkins")
    for name in sorted(os.listdir(cdir)):
        m = re.match(r"^CI-(\d+)-(\d{4}-\d\d-\d\d)-.*\.md$", name)
        if not m:
            continue
        src = os.path.join(cdir, name)
        out = os.path.join(OUT_CI, name[:-3] + ".html")
        if stale(src, out, force):
            build(src, out, "treadcore · check-in report CI-%s" % m.group(1), "../../", GITHUB + "documentation/checkins/" + name)
            built += 1
        checkins.append({"n": int(m.group(1)), "date": m.group(2), "title": first_title(src), "href": "treadcore/checkins/%s.html" % name[:-3]})
    checkins.sort(key=lambda c: (c["date"], c["n"]), reverse=True)
    # ---- orrery's lab reports ----
    eyebrows = {}
    for line in open(os.path.join(HERE, "all.sh")):
        parts = line.strip().split("|")
        if len(parts) == 3:
            eyebrows[parts[0]] = parts[2]
    orrery = []
    for name in sorted(os.listdir(DOCS)):
        if not name.endswith("-lab-report.md"):
            continue
        key = name[:-len("-lab-report.md")]
        src = os.path.join(DOCS, name)
        if not os.path.exists(os.path.join(DOCS, key + "-lab-report.html")):
            continue
        text = open(src).read()
        eb = eyebrows.get(key)
        if not eb:
            m = re.search(r'<p class="eyebrow">(.*?)</p>', open(os.path.join(DOCS, key + "-lab-report.html")).read())
            eb = html.unescape(m.group(1)) if m else "Orreryq · lab report"
        lines = [l for l in text.split("\n") if l.strip()]
        title = next((l.lstrip("# ").strip() for l in lines if l.startswith("# ")), key)
        orrery.append({"title": title, "date": written_date(text, git_date(src)), "href": key + "-lab-report.html", "md": name, "topic": eb, "key": key})
    orrery.sort(key=lambda r: (r["date"], r["key"]), reverse=True)
    # ---- posted on treadcore.org ----
    posts = []
    rdir = os.path.join(TC, "reports")
    for name in sorted(os.listdir(rdir)) if os.path.isdir(rdir) else []:
        m = re.match(r"^(\d{4}-\d\d-\d\d)-(.+)\.html$", name)
        if not m:
            continue
        t = re.search(r"<title>(.*?)</title>", open(os.path.join(rdir, name), errors="replace").read(20000), re.S)
        posts.append({"date": m.group(1), "title": html.unescape(t.group(1)).strip() if t else m.group(2).replace("-", " "), "href": SITE + name})
    posts.sort(key=lambda p: p["date"], reverse=True)
    # The library (docs/reports.html), the landing page and the project pages are front.py's since 22 December;
    # write_list stays for a person who wants the old four tables (python3 -c "import collect; ...").
    write_cards(orrery, tc_reports, checkins, posts)
    import front
    front.main([])
    print("collect: %d pages built; listed %d orrery reports, %d treadcore reports, %d check-ins, %d posted on treadcore.org"
          % (built, len(orrery), len(tc_reports), len(checkins), len(posts)))


def day(d):
    y, m, dd = d.split("-")
    return "%d %s %s" % (int(dd), [k for k, v in MONTHS.items() if v == int(m)][0][:3], y)


def write_list(orrery, tc_reports, checkins, posts):
    e = html.escape
    rows = lambda items: "".join(items)
    sec1 = rows('<tr><td>%s</td><td><a href="%s">%s</a></td><td>%s</td><td><a href="%s">Markdown</a></td></tr>' % (day(r["date"]), r["href"], inline(r["title"]), e(r["topic"]), r["md"]) for r in orrery)
    sec2 = rows('<tr><td>%s</td><td><a href="%s">%s</a></td><td>%d</td><td>%s</td><td><a href="%s">source</a></td></tr>' % (day(r["date"]), r["href"], inline(r["title"]), r["sections"], inline(r["newest"][:90]), r["src"]) for r in tc_reports)
    sec3 = rows('<tr><td>CI-%03d</td><td>%s</td><td><a href="%s">%s</a></td></tr>' % (c["n"], day(c["date"]), c["href"], inline(c["title"])) for c in checkins)
    sec4 = rows('<tr><td>%s</td><td><a href="%s">%s</a></td></tr>' % (day(p["date"]), p["href"], e(p["title"])) for p in posts)
    tbl = lambda head, body: '<div class="table"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % ("".join("<th>%s</th>" % h for h in head), body)
    main = (
        '<section id="orrery"><h2>I. Orreryq\'s lab reports</h2><p>The console\'s own reports, each built from its Markdown by <code>tools/report/build.py</code> (or, for one with a working figure, written as its page). %d in all.</p>%s</section>'
        % (len(orrery), tbl(["Written", "Report", "About", ""], sec1))
        + '<section id="treadcore"><h2>II. treadcore\'s lab reports</h2><p>The game\'s reports, from <code>documentation/</code> in its repository, as pages here. The brain\'s report grows a section a step; its newest is named.</p>%s</section>'
        % tbl(["Updated", "Report", "Sections", "Newest section", ""], sec2)
        + '<section id="checkins"><h2>III. treadcore\'s check-in reports</h2><p>One for each step of the brain, in IEEE form: the intent in Paul\'s words, the decisions and their causes, the method, the results, what is not built. %d in all, newest first.</p>%s</section>'
        % (len(checkins), tbl(["Number", "Date", "Report"], sec3))
        + '<section id="posted"><h2>IV. Posted on treadcore.org</h2><p>The reports put on the game\'s site, %d in all; these links leave this folder.</p>%s</section>'
        % (len(posts), tbl(["Posted", "Report"], sec4))
    )
    toc = [("orrery", "I. Orreryq's lab reports"), ("treadcore", "II. treadcore's lab reports"), ("checkins", "III. treadcore's check-in reports"), ("posted", "IV. Posted on treadcore.org")]
    front = ('<p class="note">Collected by <code>tools/report/collect.py</code>, which <code>tools/report/all.sh</code> runs after building orrery\'s reports.</p>'
             '<p><b>To watch them in order, by topic, with what to see first: <a href="series.html">the series</a>.</b> Every page reads itself aloud: press <b>Read aloud</b> in its bar.</p>'
             '<p>%d lab reports of Orreryq, %d of treadcore, %d check-in reports and %d reports posted on treadcore.org. Every page is HTML in this folder but the last, which link to the game\'s site.</p>'
             % (len(orrery), len(tc_reports), len(checkins), len(posts)))
    nav = "".join('<a href="#%s">%s</a>' % (sid, t.split(".")[0]) for sid, t in toc)
    toc_list = "".join('<li><a href="#%s">%s</a></li>' % (sid, html.escape(t)) for sid, t in toc)
    p = page("Every Lab Report: Orreryq's and treadcore's, in One Place", "Every Lab Report", "Orreryq · treadcore · the lab reports, collected", front, nav, toc_list, main, "")
    with open(os.path.join(DOCS, "reports.html") + ".part", "w") as f:
        f.write(p)
    os.replace(os.path.join(DOCS, "reports.html") + ".part", os.path.join(DOCS, "reports.html"))


def card(when, topic, title, href, text, links, new=False):
    return ('    <article class="report%s">\n      <div class="when"><span>%s</span><span class="topic">%s</span></div>\n'
            '      <h3><a href="%s">%s</a></h3>\n      <p>%s</p>\n      <div class="links">%s</div>\n    </article>\n'
            % (" new" if new else "", when, html.escape(topic), href, title, text, "".join('<a href="%s">%s</a>' % (h, html.escape(t)) for h, t in links)))


def write_cards(orrery, tc_reports, checkins, posts):
    """The generated cards at the head of the index's Lab reports section, and the masthead's count."""
    p = os.path.join(DOCS, "index.html")
    s = open(p).read()
    begin, end = "    <!-- collect.py: begin -->\n", "    <!-- collect.py: end -->\n"
    cards = ""
    # Every orrery report of the newest day that the hand-made cards do not already hold, newest first.
    hand = re.sub(r"<!-- collect\.py: begin -->.*?<!-- collect\.py: end -->", "", s, flags=re.S)
    day0 = orrery[0]["date"] if orrery else None
    for newest in [r for r in orrery if r["date"] == day0 and "%s-lab-report.html" % r["key"] not in hand]:
        lead = re.search(r'<section id="abstract">.*?<p>(.*?)</p>', open(os.path.join(DOCS, newest["href"])).read(), re.S)
        text = re.sub(r"<[^>]+>", "", lead.group(1)) if lead else ""
        text = (text[:330].rsplit(" ", 1)[0] + "...") if len(text) > 330 else text
        topic = newest["topic"].replace("Orreryq · ", "").replace("orrery · ", "").split(" · ")[0].capitalize()
        topic, text = CARDS.get(newest["key"], (topic, text))
        links = [(newest["href"], "the full report"), (newest["md"], "the Markdown")]
        if os.path.exists(os.path.join(DOCS, "visual", "montage.mp4")) and newest["key"] == "visual":
            links.append(("visual/montage.mp4", "the film"))
        # Posted on treadcore.org: the posting whose title opens the report's.
        posted = next((p for p in posts if newest["title"].startswith(p["title"]) or p["title"].startswith(newest["title"].split(":")[0])), None)
        if posted:
            links.append((posted["href"], "on treadcore.org"))
        cards += card(day(newest["date"]), topic, inline(newest["title"]), newest["href"], html.escape(text), links, new=True)
    cards += card(day(max([r["date"] for r in orrery] + [c["date"] for c in checkins])), "Collected", "Every Lab Report, Orreryq's and treadcore's", "reports.html",
                  "%d of Orreryq's, %d of treadcore's, %d check-in reports and %d posted on treadcore.org, as pages here, newest first. Rebuilt with orrery's own each time <code>tools/report/all.sh</code> runs." % (len(orrery), len(tc_reports), len(checkins), len(posts)),
                  [("reports.html", "the list"), ("reports.html#checkins", "the check-ins")], new=True)
    brain = next((r for r in tc_reports if r["slug"] == "lab-report-brain"), None)
    if brain:
        cards += card(day(brain["date"]), "treadcore · brain", inline(brain["title"]).capitalize(), brain["href"],
                      "The game's brain, a section a step: %d sections so far. The newest: %s" % (brain["sections"], inline(brain["newest"])),
                      [(brain["href"], "the full report"), (brain["src"], "the source")])
    if checkins:
        c = checkins[0]
        cards += card(day(c["date"]), "treadcore · check-in CI-%03d" % c["n"], inline(c["title"]), c["href"],
                      "The newest of treadcore's %d check-in reports: the intent, the decisions and their causes, the method, the results, and what is not built." % len(checkins),
                      [(c["href"], "the report"), ("reports.html#checkins", "every check-in")])
    if begin in s and end in s:
        s = s[:s.index(begin) + len(begin)] + cards + s[s.index(end):]
    else:
        anchor = '  <div class="reports">\n'
        if anchor not in s:
            raise SystemExit("docs/index.html: no reports grid to put the cards in")
        s = s.replace(anchor, anchor + begin + cards + end, 1)
    total = len(re.findall(r'<article class="report', s))
    s = re.sub(r"<span><b>\d+</b> lab reports[^<]*</span>", "<span><b>%d</b> lab reports, <b>%d</b> check-ins</span>" % (len(orrery) + len(tc_reports), len(checkins)), s, count=1)
    with open(p + ".part", "w") as f:
        f.write(s)
    os.replace(p + ".part", p)
    return total


if __name__ == "__main__":
    collect(force="--all" in sys.argv[1:])
