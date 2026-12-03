#!/usr/bin/env python3
"""scalars_film: the film of *Winning Scalars* (docs/scalars-lab-report.md), by docs/film-directive.md.

    python3 tools/report/scalars_film.py pictures              the report's four figures as PNGs on the film's ground
    python3 tools/report/scalars_film.py list                  the scenes and when each begins
    python3 tools/report/scalars_film.py still T OUT.png       the frame at T seconds
    python3 tools/report/scalars_film.py stills DIR            one frame from the middle of every scene, to look at
    python3 tools/report/scalars_film.py film OUT.mp4 [DIR]    every frame (kept in DIR), then the film
    python3 tools/report/scalars_film.py page                  docs/scalars-film.html, its captions and its narration
    python3 tools/report/scalars_film.py youtube MASTER.mp4    the kit: output/youtube/scalars/ (not the repository)

The scenes are orreryq_film.py's kinds (zoom, cards, table, calc, act, title, end, ledger2), drawn from this report's
own storyboard, docs/scalars/storyboard.json. A zoom scene enters a picture; its pictures are the report's own SVG
figures (tools/report/scalars.py), each cut out of its page fragment, set on the film's near-black ground with the
dark theme's colours, and photographed at twice their size by Chrome, so a stop's rectangle is the figure's own
viewBox coordinates doubled. Chrome draws them because the figures are styled by CSS variables and colour mixes,
which librsvg does not read.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "docs", "scalars")
os.environ["FILM_DIR"] = OUT_DIR
sys.path.insert(0, HERE)

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SCALE = 2
FIGS = ("fig-stages", "fig-dots", "fig-g17", "fig-islands")
# The film's ground and ink (process_film.py), as the report page's tokens, so the figures read on it.
GROUND = """:root { --base: #0e1013; --tile: #15181d; --panel: #121418; --ink: #ece9e1; --dim: #9a978d; --line: #4a4944;
  --rule: #33332f; --accent: #f7d96f; --cond: "IBM Plex Sans Condensed", "Helvetica Neue", Arial, sans-serif;
  --mono: "IBM Plex Mono", Menlo, monospace; --step--1: 13px; color-scheme: dark; }
html, body { margin: 0; background: var(--base); color: var(--ink); }
.wsc { margin: 0 !important; }"""


def pictures():
    sys.path.insert(0, HERE)
    import scalars
    tmp = tempfile.mkdtemp(prefix="scalars-film-")
    for name in FIGS:
        frag = open(os.path.join(OUT_DIR, name + ".html")).read()
        # The figure is the fragment's largest drawing: a key's little marks are drawings too.
        area = lambda x: (lambda v: v[2] * v[3])([float(n) for n in re.search(r'viewBox="([^"]+)"', x).group(1).split()])
        svg = max(re.findall(r"<svg\b.*?</svg>", frag, re.S), key=area)
        vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
        w, h = int(vb[2]), int(vb[3])
        svg = re.sub(r'class="(wide|dots)"', "", svg, count=1)
        page = ('<!doctype html><html data-theme="dark"><head><meta charset="utf-8">'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans+Condensed:wght@400;600;700&display=swap">'
                '<style>%s</style>%s<style>.wsc svg{width:%dpx;height:%dpx;min-width:0}</style></head><body><div class="wsc">%s</div></body></html>') % (
            GROUND, scalars.STYLE, w, h, svg)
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
