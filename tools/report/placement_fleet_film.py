#!/usr/bin/env python3
"""placement_fleet_film: the film of *Read for Another Session* (docs/placement-fleet-lab-report.md), by
docs/film-directive.md.

    python3 tools/report/placement_fleet_film.py pictures              the report's three figures as PNGs on the film's ground
    python3 tools/report/placement_fleet_film.py list                  the scenes and when each begins
    python3 tools/report/placement_fleet_film.py still T OUT.png       the frame at T seconds
    python3 tools/report/placement_fleet_film.py stills DIR            one frame from the middle of every scene, to look at
    python3 tools/report/placement_fleet_film.py film OUT.mp4 [DIR]    every frame (kept in DIR), then the film
    python3 tools/report/placement_fleet_film.py page                  docs/placement-fleet-film.html, its captions and narration
    python3 tools/report/placement_fleet_film.py youtube MASTER.mp4    the kit: output/youtube/placement-fleet/ (not the repository)

As scalars_film.py: the scenes are orreryq_film.py's kinds, drawn from docs/placement-fleet/storyboard.json; a
zoom scene's picture is one of the report's own SVG figures (tools/report/placement_fleet.py), set on the film's
near-black ground in the dark theme's colours and photographed by Chrome at twice its size, so a stop's rectangle
is the figure's viewBox coordinates doubled.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "docs", "placement-fleet")
os.environ["FILM_DIR"] = OUT_DIR
sys.path.insert(0, HERE)

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SCALE = 2
FIGS = ("fig-regret", "fig-p2", "fig-census")
GROUND = """:root { --base: #0e1013; --tile: #15181d; --panel: #121418; --ink: #ece9e1; --dim: #9a978d; --line: #4a4944;
  --rule: #33332f; --accent: #f7d96f; --cond: "IBM Plex Sans Condensed", "Helvetica Neue", Arial, sans-serif;
  --mono: "IBM Plex Mono", Menlo, monospace; --step--1: 13px; color-scheme: dark; }
html, body { margin: 0; background: var(--base); color: var(--ink); }
.plf { margin: 0 !important; }"""


def pictures():
    import placement_fleet
    tmp = tempfile.mkdtemp(prefix="placement-fleet-film-")
    for name in FIGS:
        frag = open(os.path.join(OUT_DIR, name + ".html")).read()
        svg = re.search(r"<svg\b.*?</svg>", frag, re.S).group(0)
        vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
        w, h = int(vb[2]), int(vb[3])
        page = ('<!doctype html><html data-theme="dark"><head><meta charset="utf-8">'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans+Condensed:wght@400;600;700&display=swap">'
                '<style>%s</style>%s<style>.plf svg{width:%dpx;height:%dpx;min-width:0}</style></head><body><div class="plf">%s</div></body></html>') % (
            GROUND, placement_fleet.STYLE, w, h, svg)
        src = os.path.join(tmp, name + ".html")
        open(src, "w").write(page)
        dst = os.path.join(OUT_DIR, name + ".png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=%d" % SCALE,
                        "--virtual-time-budget=4000", "--window-size=%d,%d" % (w, h), "--screenshot=%s" % dst, "file://" + src],
                       check=True, capture_output=True)
        print("%s: %d x %d" % (dst, w * SCALE, h * SCALE))


if __name__ == "__main__":
    if sys.argv[1:2] == ["pictures"]:
        pictures()
    else:
        import orreryq_film
        orreryq_film.main(sys.argv[1:])
