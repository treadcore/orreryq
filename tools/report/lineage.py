#!/usr/bin/env python3
"""lineage: every project's lineage document, for Results, Lineage (src/lineage.rs).

    python3 -I tools/report/lineage.py QUEUE [all | treadcore | crucible | parliament-chess]
    python3 -I tools/report/lineage.py QUEUE open|show PROJECT NAME

One document a project, QUEUE/plan/lineage/PROJECT.json, all of one shape: gens (a value, its error, its
bar, kept or not), series (secondary measures on the same generations), parts and changes (the colour
chart), net (layers, activations, wires), films, open. Parliament Chess's is written by lineage_pc.py from
its nets and gauntlets; treadcore's and crucible's by lineage_grove.py from the line, the milestones and the
archive. A project whose writer fails leaves its last document standing and says so on stderr: one
project's fault is never another's blank page. The films of the generic slideshow and Parliament's own
(tools/report/lineage_film.py, parliament_film.py) are separate files beside these and are not touched here.

open and show are the page's two buttons: a film that a document of PROJECT names, by its file name and
nothing else, opened in this machine's player or shown in its file browser. NO PATH REACHES HERE: the name
is looked up in the documents, and a name they do not hold is refused.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECTS = ("treadcore", "crucible", "parliament-chess")


def write(q, project):
    """Run one project's writer. Returns its one line, or raises."""
    tool = "lineage_pc.py" if project == "parliament-chess" else "lineage_grove.py"
    path = os.path.join(HERE, tool)
    if not os.path.exists(path):
        raise RuntimeError("%s is not there" % tool)
    args = [sys.executable, "-I", path, q] + ([] if project == "parliament-chess" else [project])
    r = subprocess.run(args, capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:])
    return r.stdout.strip()


def films_of(q, project):
    out = []
    for name in ("%s.json" % project, "%s.films.json" % project, "%s.games.json" % project):
        try:
            with open(os.path.join(q, "plan", "lineage", name)) as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        out += [f.get("path") for f in d.get("films", []) if f.get("path")]
        out += [g.get("film") for g in d.get("games", []) if g.get("film")]
    return out


def main(a):
    if not a:
        sys.exit(__doc__.split("\n\n")[1])
    q = a[0].rstrip("/")
    verb = a[1] if len(a) > 1 else "all"
    if verb in ("open", "show"):
        if len(a) != 4 or a[2] not in PROJECTS:
            sys.exit("lineage %s PROJECT NAME: PROJECT one of %s" % (verb, ", ".join(PROJECTS)))
        hit = [p for p in films_of(q, a[2]) if os.path.basename(p) == a[3] and os.path.isfile(p)]
        if not hit:
            sys.exit("no film named %s is in %s's documents" % (a[3], a[2]))
        mac = sys.platform == "darwin"
        cmd = (["open", hit[0]] if verb == "open" else ["open", "-R", hit[0]]) if mac else ["xdg-open", hit[0] if verb == "open" else os.path.dirname(hit[0])]
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        print("%s %s" % ("playing" if verb == "open" else "showing", hit[0]))
        return
    which = PROJECTS if verb == "all" else (verb,)
    if any(p not in PROJECTS for p in which):
        sys.exit("lineage: %s is not a project (%s)" % (verb, ", ".join(PROJECTS)))
    os.makedirs(os.path.join(q, "plan", "lineage"), exist_ok=True)
    bad = 0
    for p in which:
        t0 = time.time()
        try:
            print(write(q, p))
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            bad += 1
            sys.stderr.write("lineage: %s was not written after %.0f s, its last document stands: %s\n" % (p, time.time() - t0, e))
    sys.exit(1 if bad == len(which) else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
