#!/usr/bin/env python3
"""demonstrations_film: the film of *Three Lineages, One Page* (docs/demonstrations-lab-report.md), by
docs/film-directive.md.

    python3 tools/report/demonstrations_film.py pictures              the report's figures, doubled for the film
    python3 tools/report/demonstrations_film.py list                  the scenes and when each begins
    python3 tools/report/demonstrations_film.py still T OUT.png       the frame at T seconds
    python3 tools/report/demonstrations_film.py stills DIR            one frame from the middle of every scene, to look at
    python3 tools/report/demonstrations_film.py film OUT.mp4 [DIR]    every frame (kept in DIR), then the film
    python3 tools/report/demonstrations_film.py page                  docs/demonstrations-film.html, its captions and its narration
    python3 tools/report/demonstrations_film.py youtube MASTER.mp4    the kit: output/youtube/demonstrations/ (not the repository)

The scenes are orreryq_film.py's kinds, drawn from docs/demonstrations/storyboard.json. The pictures are the report's
own: frames of Orrery drawn by its --frame renderer, which are bitmap type, so they are doubled pixel for pixel
(nearest neighbour) rather than smoothed, and a stop's rectangle is the figure's own pixels doubled.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "docs", "demonstrations")
os.environ["FILM_DIR"] = OUT_DIR
sys.path.insert(0, HERE)

FIGS = ("pc-timeline", "pc-changes", "pc-net", "pc-net-change", "tc-changes", "cr-changes", "pc-games", "pc-tree")


def pictures():
    from PIL import Image
    for name in FIGS:
        im = Image.open(os.path.join(OUT_DIR, "live", name + ".png")).convert("RGB")
        big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        dst = os.path.join(OUT_DIR, "film-" + name + ".png")
        big.save(dst, optimize=True)
        print("%s: %d x %d" % (dst, big.width, big.height))


if __name__ == "__main__":
    if sys.argv[1:2] == ["pictures"]:
        pictures()
    else:
        import orreryq_film
        orreryq_film.main(sys.argv[1:])
