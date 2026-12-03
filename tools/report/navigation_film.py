#!/usr/bin/env python3
"""navigation_film: the film of *The Screen That Moved by Itself* (docs/navigation-lab-report.md), by
docs/film-directive.md.

    python3 tools/report/navigation_film.py pictures              the report's figures, doubled for the film
    python3 tools/report/navigation_film.py list                  the scenes and when each begins
    python3 tools/report/navigation_film.py still T OUT.png       the frame at T seconds
    python3 tools/report/navigation_film.py stills DIR            one frame from the middle of every scene, to look at
    python3 tools/report/navigation_film.py film OUT.mp4 [DIR]    every frame (kept in DIR), then the film
    python3 tools/report/navigation_film.py page                  docs/navigation-film.html, its captions and its narration
    python3 tools/report/navigation_film.py youtube MASTER.mp4    the kit: output/youtube/navigation/ (not the repository)

The scenes are orreryq_film.py's kinds, drawn from docs/navigation/storyboard.json. The pictures are the report's
own: frames of Orrery drawn by its --frame renderer, which are bitmap type, so they are doubled pixel for pixel
(nearest neighbour) rather than smoothed, and a stop's rectangle is the figure's own pixels doubled.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "docs", "navigation")
os.environ["FILM_DIR"] = OUT_DIR
sys.path.insert(0, HERE)

FIGS = ("four-pages-before", "columns", "nets-before-after", "held-notice")


def pictures():
    from PIL import Image
    for name in FIGS:
        im = Image.open(os.path.join(OUT_DIR, name + ".png")).convert("RGB")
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
