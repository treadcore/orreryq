#!/usr/bin/env python3
"""demonstrations: the register of Parliament Chess's demonstrations, written into its lab report.

    python3 -I tools/report/demonstrations.py QUEUE [--check]

Paul, 26 November: "lets write a lab report about these visualization improvements, specifically, to keep
track of the Parliament Chess demonstrations." A register kept by hand is right on the day it is written. So
the two tables of docs/demonstrations-lab-report.md that list things (every film, and every game chosen as
excellent) are not typed: this reads them from the same files the Lineage page reads
(QUEUE/plan/lineage/parliament-chess.json, .films.json and .games.json), writes them between the report's
two marker lines, and builds the page again. A film that no longer exists is listed as gone, not dropped:
a register that forgets is not one.

--check writes nothing and exits 1 when the report's tables are not what the files say now.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs")
REPORT = os.path.join(DOCS, "demonstrations-lab-report.md")
BEGIN = "*The register begins. It is written by `tools/report/demonstrations.py` from the files the Lineage page reads; a change made here by hand is lost at the next run.*"
END = "*The register ends.*"


def load(q, name):
    try:
        with open(os.path.join(q, "plan", "lineage", name)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def clock(s):
    return "%d:%02d" % (int(s) // 60, int(s) % 60) if isinstance(s, (int, float)) else "not read"


def where(path):
    """A path as a reader can use it: from the home folder, or from the queue."""
    home = os.path.expanduser("~")
    return ("~" + path[len(home):]) if path.startswith(home) else path


def register(q):
    doc, films, games = load(q, "parliament-chess.json"), load(q, "parliament-chess.films.json"), load(q, "parliament-chess.games.json")
    rows = list(doc.get("films", [])) + list(films.get("films", []))
    out = ["### A. The films", ""]
    total = sum(f.get("seconds") or 0 for f in rows)
    out.append("%d films, %s in all, as the Films tab lists them on %s." % (len(rows), clock(total), (films.get("at") or doc.get("at") or "").replace("T", " ")))
    out += ["", "| # | Film | Kind | Length | Size | Made | Tells | Where |", "|---|---|---|---|---|---|---|---|"]
    for i, f in enumerate(rows, 1):
        gens = f.get("gens") or []
        tells = ", ".join(gens) if len(gens) <= 3 else "%s to %s (%d)" % (gens[0], gens[-1], len(gens))
        there = os.path.exists(f.get("path", ""))
        out.append("| %d | %s | %s | %s | %s | %s | %s | `%s`%s |" % (
            i, f.get("title", ""), f.get("kind", ""), clock(f.get("seconds")), "%.1f MB" % (f["bytes"] / 1e6) if f.get("bytes") else "",
            (f.get("made") or "").replace("T", " "), tells or "", where(f.get("path", "")), "" if there else " **(gone)**"))
    gl = games.get("games", [])
    out += ["", "### B. The games chosen as excellent", ""]
    if not gl:
        out.append("No game has been chosen yet: `tools/report/parliament_film.py` writes the list.")
    else:
        out.append("%d games chosen from %s scanned. %s" % (len(gl), games.get("scanned", "the"), games.get("how", "")))
        out += ["", "| Generation | Result | Moves | White | Black | Why it was chosen | Turning points |", "|---|---|---|---|---|---|---|"]
        for g in gl:
            marks = "; ".join("%d: %s" % ((m.get("ply", 0) + 1) // 2, m.get("what", "")) for m in (g.get("marks") or [])[:3])
            out.append("| %s%s | %s, %s | %d | %s | %s | %s | %s |" % (
                g.get("gen", ""), " (the generation's best)" if g.get("best_of_gen") and not g.get("top") else "", g.get("result", ""), g.get("end", ""),
                (int(g.get("plies") or 0) + 1) // 2, g.get("white", ""), g.get("black", ""), " ".join((g.get("why") or [])[:2]), marks))
    return "\n".join(out)


def main(a):
    if not a:
        sys.exit(__doc__.split("\n\n")[1])
    q = a[0].rstrip("/")
    text = open(REPORT).read()
    if BEGIN not in text or END not in text:
        sys.exit("demonstrations: the report's two marker lines are not both there")
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    new = head + BEGIN + "\n\n" + register(q) + "\n\n" + END + tail
    if "--check" in a:
        print("the register is %s" % ("what the files say" if new == text else "NOT what the files say now: run without --check"))
        sys.exit(0 if new == text else 1)
    if new != text:
        with open(REPORT + ".tmp", "w") as f:
            f.write(new)
        os.replace(REPORT + ".tmp", REPORT)
    r = subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "demonstrations-lab-report.md", "demonstrations-lab-report.html",
                        "Three Lineages, One Page", "Orreryq · the console · every project's generations drawn one way, and the register of Parliament Chess's demonstrations"],
                       cwd=DOCS, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("demonstrations: the page was not built: " + (r.stderr or r.stdout)[-300:])
    print("the register %s; the page is built" % ("is written again" if new != text else "was already right"))


if __name__ == "__main__":
    main(sys.argv[1:])
