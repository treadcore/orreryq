#!/usr/bin/env python3
"""cuda_shim_film: the film of *Two Worlds on One Kernel* (docs/cuda-shim-lab-report.md), by docs/film-directive.md.

    python3 tools/report/cuda_shim_film.py pictures              the report's figures as PNGs on the film's ground, and stills of the trial films
    python3 tools/report/cuda_shim_film.py list                  the scenes and when each begins
    python3 tools/report/cuda_shim_film.py still T OUT.png       the frame at T seconds
    python3 tools/report/cuda_shim_film.py stills DIR            one frame from the middle of every scene, to look at
    python3 tools/report/cuda_shim_film.py film OUT.mp4 [DIR]    every frame (kept in DIR), then the film
    python3 tools/report/cuda_shim_film.py page                  docs/cuda-shim-film.html, its captions and narration
    python3 tools/report/cuda_shim_film.py youtube MASTER.mp4    the kit: output/youtube/cuda-shim/ (not the repository)

As ready_film.py: the scenes are orreryq_film.py's kinds, drawn from docs/cuda-shim/storyboard.json. A zoom scene's
picture is one of the report's own diagrams (tools/report/shim_diagrams.py), its SVG alone set on the film's near-black
ground in the dark theme's colours and photographed by Chrome at twice its size, so a stop's rectangle is the
diagram's viewBox coordinates doubled. The page's two animations are CSS beside the SVG, so the film's pictures are
their still, whole frames; the film's own motion is the camera's.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "docs", "cuda-shim")
os.environ["FILM_DIR"] = OUT_DIR
sys.path.insert(0, HERE)

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SCALE = 2
FIGS = ("d-001", "d-002", "d-003", "d-004", "d-005", "d-006", "d-007", "d-008", "d-009", "d-011", "d-012")
# Figures that are not one SVG, photographed whole at this size.
WHOLE = {}
# Stills of the trial films, by the film, the second and the name: (path from ROOT, seconds, file).
STILLS = []
GROUND = """:root { --base: #0e1013; --tile: #15181d; --panel: #121418; --ink: #ece9e1; --dim: #9a978d; --line: #4a4944;
  --rule: #33332f; --accent: #f7d96f; --cond: "IBM Plex Sans Condensed", "Helvetica Neue", Arial, sans-serif;
  --mono: "IBM Plex Mono", Menlo, monospace; --step--1: 13px; color-scheme: dark; }
html, body { margin: 0; background: var(--base); color: var(--ink); }
.plf { margin: 0 !important; }"""


def stills():
    for path, sec, name in STILLS:
        dst = os.path.join(OUT_DIR, name)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(sec), "-i", os.path.join(ROOT, path), "-frames:v", "1", dst], check=True)
        print(dst)


def pictures():
    import placement_fleet
    import house
    tmp = tempfile.mkdtemp(prefix="cuda-shim-film-")
    for name in FIGS:
        frag = open(os.path.join(OUT_DIR, name + ".html")).read()
        head = ('<!doctype html><html data-theme="dark"><head><meta charset="utf-8">'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans+Condensed:wght@400;600;700&display=swap">')
        if name in WHOLE:
            # Not one SVG (the roadmap's columns, the pair of charts): the whole fragment at a set size.
            w, h = WHOLE[name]
            page = head + '<style>%s</style></head><body><div style="width:%dpx;padding:8px 14px">%s</div></body></html>' % (GROUND, w - 28, frag)
        else:
            svg = re.search(r"<svg\b.*?</svg>", frag, re.S).group(0)
            vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
            w, h = int(vb[2]), int(vb[3])
            page = head + ('<style>%s</style>%s<style>.plf svg{width:%dpx;height:%dpx;min-width:0}</style></head><body><div class="plf">%s</div></body></html>') % (
                GROUND, placement_fleet.STYLE + house.DIAG, w, h, svg)
        src = os.path.join(tmp, name + ".html")
        open(src, "w").write(page)
        dst = os.path.join(OUT_DIR, name + ".png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=%d" % SCALE,
                        "--virtual-time-budget=4000", "--window-size=%d,%d" % (w, h), "--screenshot=%s" % dst, "file://" + src],
                       check=True, capture_output=True)
        print("%s: %d x %d" % (dst, w * SCALE, h * SCALE))
    stills()


if __name__ == "__main__":
    if sys.argv[1:2] == ["pictures"]:
        pictures()
    else:
        import orreryq_film
        orreryq_film.main(sys.argv[1:])
