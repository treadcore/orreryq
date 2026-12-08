#!/usr/bin/env python3
"""known_tree.py: Parliament Chess's known space, measured: the B-tree that stores it, the tree the nets
actually played, its branches named, and what a table of solved positions would cost.

    python3 -I tools/report/known_tree.py QUEUE            read, measure, draw: the figures, numbers.json, tree.json
    python3 -I tools/report/known_tree.py QUEUE --fresh    read every gauntlet recording again (five seconds)
    python3 -I tools/report/known_tree.py QUEUE --learn    build a book from every gauntlet game with the game's
                                                           own learner (bin/book.php learn; two minutes)
    python3 -I tools/report/known_tree.py QUEUE --play     the book against no book, Easy and Medium, on this
                                                           machine (four processes, about fifteen minutes)
    python3 -I tools/report/known_tree.py QUEUE --pass     a king-and-pawn ending chess draws, asked of the
                                                           game's engine with elections on and off
    python3 -I tools/report/known_tree.py --pictures       the figures as pictures for the film

Paul, 26 November: "I want to see the b-tree state representation. Perhaps write a separate lab report about
using the b-tree of known solved solutions for chess, and the general AI will assist in achieving those states
... If we don't use this way, please advise, how different AI easy, medium, hard, and neural nets are
addressed. If the state or branches on the trees have commonality, then lets attempt to name the style of
branch." docs/known-tree-lab-report.md is the account; this draws every number in it.

WHAT IT READS. The gauntlet recordings the fleet kept (QUEUE/results/pc-gNNN-gauntlet-*/pc-out/*/*.json: every
move, its position, who chose it), the chess checkout (CHESS, default ~/code/chess) for the thirty lines of
theory and, under --learn and --play, its engine. IT NEVER WRITES IN THE CHESS CHECKOUT: the book it builds
lives in QUEUE/plan/lineage/known-tree/ and is handed to the engine by PC_DATA_DIR.

WHAT IT WRITES. QUEUE/plan/lineage/parliament-chess.tree.json, the tree for Orrery's screen (about 600 nodes);
docs/known-tree/numbers.json, every number of the report; docs/known-tree/fig-*.html, the figures, inline SVG
that follows the page's theme.

A STYLE IS A RULE, NEVER ONLY A NAME. Each style below is one sentence a program applies to a side's moves; a
branch takes a style's name only when the rule holds under it more often than in the whole corpus by two
standard errors, and the strongest such rule names it. A branch where none does is Mixed, and is counted.
"""
import collections
import html
import json
import math
import os
import re
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DOCS = os.path.join(ROOT, "docs", "known-tree")
CHESS = os.environ.get("CHESS", os.path.expanduser("~/code/chess"))
PHP = os.environ.get("PHP", "/opt/homebrew/bin/php")

# ---- the corpus ----------------------------------------------------------------------------------------------

PIECES = "PNBRQK"


def men_of(board):
    """A FEN's board as (white counts, black counts) by type, P N B R Q K."""
    w, b = [0] * 6, [0] * 6
    for ch in board:
        i = PIECES.find(ch.upper())
        if i >= 0:
            (w if ch.isupper() else b)[i] += 1
    return w, b


def extract(q, out):
    """Every gauntlet recording, each as the little this report reads. The Writs in hand are followed move by
    move (one to start, one for each Knight, Bishop, Rook or Queen lost, one from the other side's Contested
    Coronation, three at most, one spent by filing) and CHECKED AGAINST THE RECORDING'S OWN LAST POSITION."""
    import glob
    games, seen = [], set()
    for f in sorted(glob.glob(os.path.join(q, "results", "pc-g*-gauntlet-*", "pc-out", "*", "*-s[0-9]*.json"))):
        try:
            d = json.load(open(f))
        except (ValueError, OSError):
            continue
        if d.get("id") in seen or not d.get("log"):
            continue
        seen.add(d["id"])
        log = d["log"]
        gen = re.search(r"pc-(g\d+)-gauntlet", d["id"]).group(1)
        writs = {1: 1, -1: 1}
        prev = men_of("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR")
        m7 = m5 = None
        for e in log:
            s = e["by"]
            if e.get("writ"):
                writs[s] -= 1
            now = men_of(e["fen"].split()[0])
            was, is_ = (prev[1], now[1]) if s == 1 else (prev[0], now[0])
            if any(is_[i] < was[i] for i in (1, 2, 3, 4)):
                writs[-s] = min(3, writs[-s] + 1)
            # A count is logged with the move that precedes it (the other side's reply) and names its own side.
            if e.get("count") and e["count"].get("outcome") == "contested":
                c = int(e["count"].get("color", -s))
                writs[-c] = min(3, writs[-c] + 1)
            prev = now
            total = sum(now[0]) + sum(now[1])
            if m7 is None and total <= 7:
                m7 = [e["ply"], [writs[1], writs[-1]], now[0], now[1]]
            if m5 is None and total <= 5:
                m5 = [e["ply"], [writs[1], writs[-1]], now[0], now[1]]
        p = d.get("position") or {}
        rec_w = [int((p.get("writs") or {}).get("1", -1)), int((p.get("writs") or {}).get("-1", -1))]
        # Who could still stand at the end, exactly, from the Ledger: not the King, not a Queen, never crowned.
        elig = [0, 0]
        board, ids, lf = (p.get("fen") or " ").split()[0], p.get("id") or [], p.get("lf") or {}
        sq, r = 0, 7
        for row in board.split("/"):
            fl = 0
            for ch in row:
                if ch.isdigit():
                    fl += int(ch)
                    continue
                at = r * 8 + fl
                if ch.upper() not in "KQ" and at < len(ids) and not (int(lf.get(str(ids[at]), 0)) & 1):
                    elig[0 if ch.isupper() else 1] += 1
                fl += 1
            r -= 1
        games.append({
            "id": d["id"], "gen": gen, "cw": d["white"] == "medium+net2",
            "res": d["result"], "term": d["termination"], "n": len(log),
            "uci": [e["uci"] for e in log], "san": [e["san"] for e in log[:40]],
            "fen": [" ".join(e["fen"].split()[:4]) for e in log[:30]],
            "src": "".join((e.get("source") or "?")[0] for e in log[:12]),
            "writ": [e["ply"] for e in log if e.get("writ")],
            "count": [[e["ply"], (e["count"] or {}).get("outcome"), 0 if int((e["count"] or {}).get("color", 1)) == 1 else 1] for e in log if e.get("count")],
            "m7": m7, "m5": m5,
            "end": {"men": sum(prev[0]) + sum(prev[1]), "w": prev[0], "b": prev[1], "writs": rec_w, "elig": elig,
                    "ok": rec_w == [writs[1], writs[-1]]}})
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(games, open(out, "w"))
    return games


def corpus(q, fresh=False):
    p = os.path.join(q, "plan", "lineage", "known-tree", "games.json")
    if fresh or not os.path.exists(p):
        return extract(q, p)
    return json.load(open(p))


def white_score(g):
    return {"1-0": 1.0, "0-1": 0.0}.get(g["res"], 0.5)


def theory_lines():
    """The thirty lines the book is seeded with, read from the game's own source."""
    text = open(os.path.join(CHESS, "src", "AI", "KnownSpace.php")).read()
    body = text[text.index("function theory"):]
    return [(m.group(2), m.group(3).split()) for m in re.finditer(r"""(['"])(.+?)\1 => '([a-h1-8 ]+)'""", body)]


# ---- styles: one sentence a program applies to a side's opening ------------------------------------------------

STYLES = [  # key, name, code, the rule
    (0, "Mixed", "··", "No rule below holds under the branch more often than in the whole corpus by two standard errors."),
    (1, "Early trades", "ET", "Three or more of the side's first ten moves are captures."),
    (2, "Open center", "OC", "The side moves both its d-pawn and its e-pawn two squares within its first ten moves."),
    (3, "Castled keep", "CK", "The side castles by its fifteenth move."),
    (4, "Knights first", "KF", "Two of the side's moves 2 to 5 are knight moves."),
    (5, "Queen raid", "QR", "The side's Queen leaves its home square in its moves 2 to 6."),
    (6, "Flank storm", "FS", "Three or more of the side's first ten moves push a pawn on the a, b, g or h file."),
    (7, "King walk", "KW", "The side's King steps, without castling, in its moves 2 to 12."),
]
SNAME = {k: n for k, n, _, _ in STYLES}
SCODE = {n: c for _, n, c, _ in STYLES}
FEATS = ["trades", "centre", "castle", "knights", "queen", "flank", "kingwalk"]   # in the styles' order, keys 1..7
POLITICS = ["writ", "crown"]


def side_feats(g, side):
    """One side's opening, as the rules above. side 0 is White. Its own plies are side, side + 2, ...; the first
    of them was drawn at random by the gauntlet, so what the net chose begins at its second move."""
    u, s = g["uci"], g["san"]
    own = [(i, u[i], s[i]) for i in range(side, min(len(s), 40), 2)]
    net = own[1:]
    f = {"trades": sum(1 for x in own[:10] if "x" in x[2]) >= 3}
    f["centre"] = sum(1 for x in own[:10] if x[1] in ("e2e4", "d2d4", "e7e5", "d7d5")) >= 2
    f["castle"] = any(x[2].startswith("O-O") for x in own[:15])
    f["knights"] = sum(1 for x in net[:4] if x[2][0] == "N") >= 2
    f["queen"] = any(x[2][0] == "Q" for x in net[:5])
    f["flank"] = sum(1 for x in own[:10] if x[2][0] in "abgh" and "x" not in x[2][:2]) >= 3
    f["kingwalk"] = any(x[2][0] == "K" for x in net[:11])
    f["writ"] = any((p - 1) % 2 == side for p in g["writ"])
    f["crown"] = any(c == side and o in ("coronation", "contested", "swap") for _, o, c in g["count"])
    return f


def z2(a_hits, a_n, b_hits, b_n):
    """Two shares apart, in standard errors."""
    if not a_n or not b_n:
        return 0.0
    pa, pb = a_hits / a_n, b_hits / b_n
    p = (a_hits + b_hits) / (a_n + b_n)
    se = math.sqrt(max(p * (1 - p), 1e-9) * (1 / a_n + 1 / b_n))
    return (pa - pb) / se


P_NAME = 0.005      # a rule names a branch when chance would put it this far over its corpus rate once in two hundred


def tail(k, n, p):
    """P(X >= k) for X binomial(n, p): exact while n is small, the normal curve past that."""
    if k <= 0:
        return 1.0
    if n > 400:
        z = (k - 0.5 - n * p) / math.sqrt(max(n * p * (1 - p), 1e-9))
        return 0.5 * math.erfc(z / math.sqrt(2))
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def branch_style(rows, base):
    """A branch's style from the sides played under it: the rule furthest over its corpus rate, if chance would
    put it there less than once in two hundred. Seven rules are tried, so about 3.4% of branches are named by
    chance alone: the report says how many that is."""
    n = len(rows)
    if n < 12:
        return None, 0.0
    best, bp, bz = None, P_NAME, 0.0
    for k, f in enumerate(FEATS, start=1):
        p0 = base[f]
        hit = sum(1 for r in rows if r[f])
        pv = tail(hit, n, p0)
        if pv < bp:
            best, bp, bz = SNAME[k], pv, (hit / n - p0) / math.sqrt(max(p0 * (1 - p0), 1e-9) / n)
    return best or "Mixed", bz


FIRST = {"e4": "King's pawn", "d4": "Queen's pawn", "c4": "English", "Nf3": "Réti", "g3": "King's fianchetto", "b3": "Nimzowitsch-Larsen",
         "f4": "Bird", "b4": "Polish", "g4": "Grob", "Nc3": "Van Geet", "a3": "Anderssen", "h3": "Clemenz", "e3": "Van 't Kruijs",
         "d3": "Mieses", "c3": "Saragossa", "a4": "Ware", "h4": "Kádas", "f3": "Barnes", "Na3": "Durkin", "Nh3": "Amar"}
SECOND = {("e4", "e5"): "Open game", ("e4", "c5"): "Sicilian", ("e4", "e6"): "French", ("e4", "c6"): "Caro-Kann", ("e4", "d5"): "Scandinavian",
          ("e4", "d6"): "Pirc", ("e4", "Nf6"): "Alekhine", ("e4", "g6"): "Modern", ("e4", "b6"): "Owen", ("e4", "Nc6"): "Nimzowitsch",
          ("e4", "a6"): "St George", ("e4", "g5"): "Borg", ("d4", "d5"): "Closed game", ("d4", "Nf6"): "Indian", ("d4", "f5"): "Dutch",
          ("d4", "c5"): "Old Benoni", ("d4", "b5"): "Polish defence", ("d4", "g6"): "Modern", ("c4", "e5"): "Reversed Sicilian",
          ("c4", "c5"): "Symmetrical English", ("f4", "e5"): "From's gambit", ("f4", "d5"): "Bird, main line", ("Nf3", "d5"): "Réti, main line"}


# ---- the B-tree as stored ---------------------------------------------------------------------------------------

def btree(path, what):
    """A book file's B-tree, page by page, from SQLite's own dbstat table."""
    if not os.path.exists(path):
        return None
    # Read a copy: the file may be another program's (the chess checkout's own book), and SQLite opening a
    # write-ahead-logged file leaves a -shm beside it even to read.
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp(prefix="known-tree-")
    for ext in ("", "-wal"):
        if os.path.exists(path + ext):
            shutil.copy(path + ext, os.path.join(tmp, "known.sqlite" + ext))
    real = path
    path = os.path.join(tmp, "known.sqlite")
    c = sqlite3.connect(path)
    d = {"what": what, "file": real, "file_bytes": os.path.getsize(real), "page_size": c.execute("PRAGMA page_size").fetchone()[0],
         "pages": c.execute("PRAGMA page_count").fetchone()[0]}
    r = c.execute("SELECT COUNT(DISTINCT h), COUNT(*), SUM(theory), SUM(w + d + l) FROM known").fetchone()
    d.update(positions=r[0], rows=r[1], theory_rows=r[2] or 0, visits=r[3] or 0)
    try:
        pages = c.execute("SELECT path, pagetype, ncell, payload, unused FROM dbstat WHERE name = 'known'").fetchall()
    except sqlite3.Error:
        pages = []
    if pages:
        leaf = [p for p in pages if p[1] == "leaf"]
        inner = [p for p in pages if p[1] == "internal"]
        d.update(depth=max(p[0].count("/") for p in pages) if inner else 1, interior_pages=len(inner), leaf_pages=len(leaf),
                 rows_per_leaf=round(sum(p[2] for p in leaf) / max(1, len(leaf)), 1),
                 bytes_per_row=round(sum(p[3] for p in leaf) / max(1, sum(p[2] for p in leaf)), 1),
                 leaf_fill=round(1 - sum(p[4] for p in leaf) / (d["page_size"] * max(1, len(leaf))), 3),
                 root_children=next((p[2] + 1 for p in inner if p[0] == "/"), 0),
                 inner_children=round(sum(p[2] + 1 for p in inner if p[0] != "/") / max(1, len(inner) - 1), 1) if len(inner) > 1 else 0)
    by_ply = c.execute("SELECT ply, COUNT(*), SUM(w + d + l >= 3), SUM(w + d + l) FROM known WHERE theory = 0 GROUP BY ply ORDER BY ply").fetchall()
    d["by_ply"] = [{"ply": p, "edges": n, "playable": k or 0, "visits": v or 0} for p, n, k, v in by_ply]
    d["playable_rows"] = c.execute("SELECT COUNT(*) FROM known WHERE theory = 0 AND w + d + l >= 3 AND (w + 0.5 * d + 1.0) / (w + d + l + 2.0) >= 0.45").fetchone()[0]
    d["seen3_rows"] = c.execute("SELECT COUNT(*) FROM known WHERE theory = 0 AND w + d + l >= 3").fetchone()[0]
    # A few real neighbours on one leaf, for the picture: a position with several moves, and the row after.
    h = c.execute("SELECT h FROM known WHERE theory = 0 AND ply = 2 GROUP BY h HAVING COUNT(*) BETWEEN 3 AND 4 ORDER BY SUM(w + d + l) DESC, h LIMIT 1").fetchone()
    d["sample"] = [list(r) for r in c.execute("SELECT h, mv, w, d, l, theory, ply FROM known WHERE h >= ? ORDER BY h, mv LIMIT 5", (h[0],))] if h else []
    d["blend_positions"] = c.execute("SELECT COUNT(*) FROM (SELECT h FROM known GROUP BY h HAVING SUM(w + d + l) >= 4)").fetchone()[0]
    c.close()
    shutil.rmtree(tmp, ignore_errors=True)
    return d


def learn(q):
    """The game's own learner over every gauntlet recording, into a book of our own folder."""
    k = os.path.join(q, "plan", "lineage", "known-tree", "fleet")
    os.makedirs(k, exist_ok=True)
    for f in ("known.sqlite", "known.sqlite-wal", "known.sqlite-shm"):
        if os.path.exists(os.path.join(k, "book", f)):
            os.remove(os.path.join(k, "book", f))
    pat = os.path.join(q, "results", "pc-g*-gauntlet-*", "pc-out", "*", "*-s[0-9]*.json")
    t0 = time.time()
    r = subprocess.run([PHP, "bin/book.php", "learn", pat], cwd=CHESS, env=dict(os.environ, PC_DATA_DIR=k), capture_output=True, text=True)
    said = (r.stdout + r.stderr).strip()
    json.dump({"seconds": round(time.time() - t0), "rc": r.returncode, "said": said[:600],
               "memory_limit_hit": "Allowed memory size" in said}, open(os.path.join(k, "learn.json"), "w"))
    print(said[:400])


PLAY_PHP = r"""<?php
declare(strict_types=1);
// A book player against the same player without a book, colours alternating, from the start position.
// php play.php CHESS_ROOT BOOK.sqlite SPEC GAMES SEED OFFSET
[$me, $root, $bookPath, $spec, $games, $seed, $offset] = $argv;
require $root . '/src/autoload.php';
use Parliament\AI\Players;
use Parliament\AI\KnownSpace;
use Parliament\Engine\Game;
$book = new KnownSpace($bookPath);
$rows = [];
for ($i = (int)$offset; $i < (int)$offset + (int)$games; $i++) {
    $gs = (int)$seed * 1000 + $i;
    $aWhite = $i % 2 === 0;
    $A = Players::make($spec, $book, $gs);
    $B = Players::make($spec, null, $gs + 7919);
    $players = $aWhite ? [1 => $A, -1 => $B] : [1 => $B, -1 => $A];
    $g = new Game(null, ['elections' => true, 'queenEligible' => false]);
    $bookMoves = 0; $lastBook = 0;
    while ($g->status === 'playing' && count($g->log) < 300) {
        $info = $players[$g->pos->side]->choose($g);
        if (!$info['move']) { break; }
        if (($info['source'] ?? '') === 'book') { $bookMoves++; $lastBook = count($g->log) + 1; }
        $g->playInt($info['move'], null, ['source' => $info['source']]);
    }
    if ($g->status === 'playing') { $g->finish('draw', null, 'adjudicated: ply limit'); }
    $w = $g->winner;
    $rows[] = ['i' => $i, 'aWhite' => $aWhite, 'a' => $w === null ? 0.5 : (($w === 1) === $aWhite ? 1.0 : 0.0), 'plies' => count($g->log),
        'book' => $bookMoves, 'lastBook' => $lastBook, 'term' => $g->termination,
        'open' => implode(' ', array_map(fn($e) => $e['san'], array_slice($g->log, 0, 12)))];
}
echo json_encode($rows), "\n";
"""
ARMS = [("easy", "theory", 100), ("easy", "fleet", 100), ("medium", "theory", 40), ("medium", "fleet", 20)]   # level, book, games a process


def play(q):
    """The book's player against the same player without it. Four processes an arm; nothing on the fleet."""
    k = os.path.join(q, "plan", "lineage", "known-tree")
    script = os.path.join(k, "play.php")
    open(script, "w").write(PLAY_PHP)
    theory = os.path.join(k, "theory")
    if not os.path.exists(os.path.join(theory, "book", "known.sqlite")):
        os.makedirs(theory, exist_ok=True)
        subprocess.run([PHP, "bin/book.php", "stats"], cwd=CHESS, env=dict(os.environ, PC_DATA_DIR=theory), capture_output=True)
    for level, book, per in ARMS:
        t0 = time.time()
        ps = [subprocess.Popen([PHP, "-d", "memory_limit=1G", script, CHESS, os.path.join(k, book, "book", "known.sqlite"), level, str(per), "7", str(w * per)],
                               stdout=open(os.path.join(k, "play-%s-%s-%d.json" % (level, book, w)), "w"), stderr=subprocess.DEVNULL) for w in range(4)]
        for p in ps:
            p.wait()
        print(level, book, 4 * per, "games", round(time.time() - t0), "s")


def played(q):
    """What the arms read: the book side's share, with its error, and how long the book lasted."""
    k = os.path.join(q, "plan", "lineage", "known-tree")
    out = []
    for level, book, _ in ARMS:
        rows = []
        for w in range(4):
            try:
                rows += json.load(open(os.path.join(k, "play-%s-%s-%d.json" % (level, book, w))))
            except (ValueError, OSError):
                pass
        if not rows:
            continue
        n = len(rows)
        a = [r["a"] for r in rows]
        mean = sum(a) / n
        se = math.sqrt(sum((x - mean) ** 2 for x in a) / max(1, n - 1) / n)
        out.append({"level": level, "book": book, "games": n, "score": round(mean, 4), "se": round(se, 4), "z": round((mean - 0.5) / se, 2) if se else 0,
                    "wins": sum(1 for x in a if x == 1), "draws": sum(1 for x in a if x == 0.5), "losses": sum(1 for x in a if x == 0),
                    "book_moves": round(sum(r["book"] for r in rows) / n, 2), "last_book_ply": round(sum(r["lastBook"] for r in rows) / n, 2),
                    "max_book_ply": max(r["lastBook"] for r in rows), "plies": round(sum(r["plies"] for r in rows) / n, 1),
                    "as_white": round(sum(r["a"] for r in rows if r["aWhite"]) / max(1, sum(1 for r in rows if r["aWhite"])), 3),
                    "as_black": round(sum(r["a"] for r in rows if not r["aWhite"]) / max(1, sum(1 for r in rows if not r["aWhite"])), 3)})
    return out


PASS_PHP = r"""<?php
declare(strict_types=1);
// King and pawn against king, White to move, Black holding the opposition: chess draws it. Is a Writ a legal
// pass here, and what do two deep searches make of it with elections on and off?
[$me, $root] = $argv;
require $root . '/src/autoload.php';
use Parliament\Engine\Game;
use Parliament\Engine\Position;
use Parliament\AI\Players;
$fen = '8/3k4/8/3K4/3P4/8/8/8 w - - 0 40';
$g = new Game($fen, ['elections' => true, 'queenEligible' => false]);
$out = ['fen' => $fen, 'writs' => $g->pos->writs, 'canWrit' => $g->pos->canWrit(1),
    'legal' => array_map(fn($m) => Game::uci($m) . ((($m >> 16) & Position::F_WRIT) ? ' (Writ)' : ''), $g->pos->legalMoves()), 'lines' => []];
foreach ([true, false] as $elections) {
    $g = new Game($fen, ['elections' => $elections, 'queenEligible' => false]);
    $A = Players::make('hard', null, 1); $B = Players::make('hard', null, 2);
    $A->depth = 9; $B->depth = 9; $A->maxNodes = 4000000; $B->maxNodes = 4000000;
    $line = [];
    while ($g->status === 'playing' && count($g->log) < 60) {
        $info = ($g->pos->side === 1 ? $A : $B)->choose($g);
        if (!$info['move']) { break; }
        $g->playInt($info['move']);
        $line[] = end($g->log)['san'];
        if (str_contains(end($line), '=')) { break; }
    }
    $out['lines'][] = ['elections' => $elections, 'moves' => implode(' ', $line), 'status' => $g->status, 'promoted' => str_contains(end($line), '=')];
}
echo json_encode($out), "\n";
"""


def pass_check(q):
    """The Writ as a spare move, asked of the game's own engine."""
    k = os.path.join(q, "plan", "lineage", "known-tree")
    script = os.path.join(k, "pass.php")
    open(script, "w").write(PASS_PHP)
    r = subprocess.run([PHP, script, CHESS], capture_output=True, text=True)
    open(os.path.join(k, "pass.json"), "w").write(r.stdout)
    print(r.stdout[:600] or r.stderr[:600])


# ---- what a table of solved positions would hold ---------------------------------------------------------------

def side_states(men):
    """One side's election state beyond where its men stand. men: its men besides the crown, by type (P N B R Q).
    Each man that is not a Queen has or has not worn the crown; while any may still stand, the Writs in hand
    (0..3), the term (0..5 full moves since its last count) and the election pending (none, or one of them)
    all change what can happen. With none who may stand, nothing of it matters: one state."""
    m = sum(n for t, n in men.items() if t != "Q")
    total = 0
    for worn in range(m + 1):
        e = m - worn
        total += math.comb(m, worn) * (1 if e == 0 else 4 * 6 * (1 + e))
    return total


def placements(w, b, variant):
    """Ways to set two crowns and the men on the board, by the same loose rule for both games (no legality,
    no symmetry): a pawn has 48 squares in chess and 64 here (an election can leave one on any rank)."""
    free, ways = 64, 64 * 63
    free -= 2
    for men in (w, b):
        for t, n in sorted(men.items()):
            if not n:
                continue
            if t == "P" and not variant:
                ways *= math.comb(48, n)      # loose: ignores the kings standing on those squares
            else:
                ways *= math.comb(free, n)
            free -= n
    return ways * 2      # the side to move


def table_cost():
    rows = []
    for label, w, b in [("K Q v K", {"Q": 1}, {}), ("K R v K", {"R": 1}, {}), ("K P v K", {"P": 1}, {}), ("K R v K R", {"R": 1}, {"R": 1}),
                        ("K R P v K", {"R": 1, "P": 1}, {}), ("K P P v K", {"P": 2}, {}), ("K R P v K R", {"R": 1, "P": 1}, {"R": 1}),
                        ("K N P P v K B", {"N": 1, "P": 2}, {"B": 1})]:
        f, v = placements(w, b, False), placements(w, b, True)
        s = side_states(w) * side_states(b)
        rows.append({"class": label, "men": 2 + sum(w.values()) + sum(b.values()), "chess": f, "here": v * s, "states": s, "ratio": round(v * s / f, 1)})
    # Every class up to N men.
    types = "PNBRQ"
    totals = []
    for n_max in (3, 4, 5, 6):
        f = v = 0
        def multisets(k):
            if k == 0:
                yield {}
                return
            def rec(i, left, cur):
                if i == len(types):
                    if left == 0:
                        yield dict(cur)
                    return
                for c in range(left + 1):
                    cur[types[i]] = c
                    yield from rec(i + 1, left - c, cur)
                cur.pop(types[i], None)
            yield from rec(0, k, {})
        for extra in range(0, n_max - 1):
            for wn in range(extra + 1):
                for w in multisets(wn):
                    for b in multisets(extra - wn):
                        w2 = {t: c for t, c in w.items() if c}
                        b2 = {t: c for t, c in b.items() if c}
                        f += placements(w2, b2, False)
                        v += placements(w2, b2, True) * side_states(w2) * side_states(b2)
        totals.append({"men": n_max, "chess": f, "here": v, "ratio": round(v / f, 1), "bytes_here": v})
    return rows, totals


# ---- measuring --------------------------------------------------------------------------------------------------

def measure(q, games):
    N = {"games": len(games), "at": time.strftime("%Y-%m-%dT%H:%M")}
    gens = sorted(set(g["gen"] for g in games))
    N["generations"] = [gens[0], gens[-1], len(gens)]
    N["results"] = dict(collections.Counter(g["res"] for g in games))
    N["terminations"] = dict(collections.Counter(g["term"] for g in games))
    N["white_score"] = round(sum(white_score(g) for g in games) / len(games), 4)
    N["plies_mean"] = round(sum(g["n"] for g in games) / len(games), 1)
    N["sources_first4"] = dict(collections.Counter(g["src"][:4] for g in games))
    N["writs_ok"] = sum(1 for g in games if g["end"]["ok"])
    theory = theory_lines()
    N["theory_lines"] = len(theory)
    tset = set()
    for _, line in theory:
        for i in range(1, len(line) + 1):
            tset.add(tuple(line[:i]))
    N["theory_edges"] = len(tset)

    # The tree by path and by position.
    fan = []
    for ply in (1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 30):
        paths = collections.Counter(tuple(g["uci"][:ply]) for g in games if g["n"] >= ply)
        by = collections.defaultdict(set)
        cnt = collections.Counter()
        for g in games:
            if g["n"] >= ply:
                by[g["fen"][ply - 1]].add(tuple(g["uci"][:ply]))
                cnt[g["fen"][ply - 1]] += 1
        multi = [k for k, v in by.items() if len(v) > 1]
        fan.append({"ply": ply, "games": sum(paths.values()), "paths": len(paths), "positions": len(by), "merged_positions": len(multi),
                    "games_in_merged": sum(cnt[k] for k in multi), "paths_seen3": sum(1 for v in paths.values() if v >= 3),
                    "games_alone": sum(1 for v in paths.values() if v == 1), "biggest": max(paths.values())})
    N["fan"] = fan
    # The widest meeting of move orders, as an example.
    by4 = collections.defaultdict(collections.Counter)
    for g in games:
        if g["n"] >= 4:
            by4[g["fen"][3]][" ".join(g["san"][:4])] += 1
    k, v = max(by4.items(), key=lambda kv: (len(kv[1]), sum(kv[1].values())))
    N["transposition_example"] = {"fen": k, "orders": [{"moves": o, "games": n} for o, n in v.most_common()], "games": sum(v.values())}

    # Does a net, left to itself, walk the theory?
    follow = []
    for ply in (3, 4, 5, 6, 7, 8):
        on = [g for g in games if tuple(g["uci"][:ply - 1]) in tset and g["n"] >= ply]
        # only where the theory has a move to give
        on = [g for g in on if any(len(l) >= ply and tuple(l[:ply - 1]) == tuple(g["uci"][:ply - 1]) for _, l in theory)]
        hit = [g for g in on if tuple(g["uci"][:ply]) in tset]
        follow.append({"ply": ply, "on_theory": len(on), "played_theory": len(hit)})
    N["theory_follow"] = follow
    book4 = {g["id"]: tuple(g["uci"][:4]) in tset for g in games}
    N["book4_games"] = sum(book4.values())
    N["theory_openings"] = sorted(set(" ".join(g["san"][:2]) for g in games if tuple(g["uci"][:2]) in tset))

    # Who the champion was in each generation's gauntlet: the newest generation elected before it, and
    # before any was, plain Medium with no net (the planner's record, QUEUE/parliament/generations.json).
    try:
        elected = [x["name"] for x in json.load(open(os.path.join(q, "parliament", "generations.json"))) if x.get("elected")]
    except (ValueError, OSError):
        elected = []
    champ_of, cur = {}, "medium"
    for ge in gens:
        champ_of[ge] = cur
        if ge in elected:
            cur = ge
    N["elected"] = elected
    N["champion_of"] = champ_of

    # Sides and their styles.
    sides = []
    for g in games:
        for side in (0, 1):
            f = side_feats(g, side)
            chal = g["cw"] == (side == 0)
            f.update(score=white_score(g) if side == 0 else 1 - white_score(g), gen=g["gen"], chal=chal, side=side, gid=g["id"],
                     net=g["gen"] if chal else champ_of[g["gen"]])
            sides.append(f)
    base = {f: sum(1 for r in sides if r[f]) / len(sides) for f in FEATS + POLITICS}
    N["sides"] = len(sides)
    feats = []
    for f in FEATS + POLITICS:
        a = [r["score"] for r in sides if r[f]]
        b = [r["score"] for r in sides if not r[f]]
        ma, mb = sum(a) / max(1, len(a)), sum(b) / max(1, len(b))
        va = sum((x - ma) ** 2 for x in a) / max(1, len(a) - 1)
        vb = sum((x - mb) ** 2 for x in b) / max(1, len(b) - 1)
        se = math.sqrt(va / max(1, len(a)) + vb / max(1, len(b)))
        N["early_gens"], N["late_gens"] = [gens[1], gens[10]], [gens[-10], gens[-1]]
        early = [r for r in sides if r["chal"] and r["gen"] in gens[1:11]]
        late = [r for r in sides if r["chal"] and r["gen"] in gens[-10:]]
        feats.append({"key": f, "name": SNAME.get(FEATS.index(f) + 1) if f in FEATS else {"writ": "Files a Writ", "crown": "Moves the crown"}[f],
                      "share": round(len(a) / len(sides), 4), "n": len(a), "score_with": round(ma, 4), "score_without": round(mb, 4),
                      "diff": round(ma - mb, 4), "z": round((ma - mb) / se, 2) if se else 0,
                      "white": round(sum(1 for r in sides if r[f] and r["side"] == 0) / max(1, len(a)), 3),
                      "early": round(sum(1 for r in early if r[f]) / max(1, len(early)), 4), "late": round(sum(1 for r in late if r[f]) / max(1, len(late)), 4),
                      "drift_z": round(z2(sum(1 for r in late if r[f]), len(late), sum(1 for r in early if r[f]), len(early)), 2)})
    N["features"] = feats
    N["by_gen"] = [{"gen": ge, **{f: round(sum(1 for r in sides if r["gen"] == ge and r["chal"] and r[f]) / max(1, sum(1 for r in sides if r["gen"] == ge and r["chal"])), 4)
                                  for f in FEATS + POLITICS}} for ge in gens]
    champs = []
    for net in ["medium"] + elected:
        rs = [r for r in sides if not r["chal"] and r["net"] == net]
        if rs:
            champs.append({"net": net, "sides": len(rs), "score": round(sum(r["score"] for r in rs) / len(rs), 4),
                           **{f: round(sum(1 for r in rs if r[f]) / len(rs), 4) for f in FEATS + POLITICS}})
    rs = [r for r in sides if r["chal"]]
    champs.append({"net": "every challenger", "sides": len(rs), "score": round(sum(r["score"] for r in rs) / len(rs), 4),
                   **{f: round(sum(1 for r in rs if r[f]) / len(rs), 4) for f in FEATS + POLITICS}})
    N["champions"] = champs

    # The trie, with a style at every branch that has the games to carry one.
    by_gid = collections.defaultdict(list)
    for r in sides:
        by_gid[r["gid"]].append(r)
    root = {"move": "", "san": "", "kids": {}, "games": []}
    for g in games:
        node = root
        node["games"].append(g)
        for i in range(min(6, g["n"])):
            node = node["kids"].setdefault(g["uci"][i], {"move": g["uci"][i], "san": g["san"][i], "kids": {}, "games": []})
            node["games"].append(g)

    def dress(node, path, inherited):
        gs = node["games"]
        n = len(gs)
        w = sum(1 for g in gs if g["res"] == "1-0")
        l = sum(1 for g in gs if g["res"] == "0-1")
        rows = [r for g in gs for r in by_gid[g["id"]]]
        style, z = branch_style(rows, base) if path else (None, 0.0)
        if style is None:
            style = inherited
        node.update(n=n, w=w, d=n - w - l, l=l, score=round((w + 0.5 * (n - w - l)) / n, 4), style=style, style_z=round(z, 2),
                    theory=tuple(path) in tset if path else False, plies=round(sum(g["n"] for g in gs) / n, 1),
                    writ=round(sum(1 for g in gs if g["writ"]) / n, 4),
                    crown=round(sum(1 for g in gs if any(o in ("coronation", "contested", "swap") for _, o, _c in g["count"])) / n, 4),
                    draw=round((n - w - l) / n, 4))
        if len(path) == 1:
            node["name"] = FIRST.get(node["san"], "")
        elif len(path) == 2:
            node["name"] = SECOND.get((gs[0]["san"][0], gs[0]["san"][1]), "")
        else:
            node["name"] = ""
        for k, kid in node["kids"].items():
            dress(kid, path + [k], style)
    dress(root, [], None)
    root["name"] = "the start"

    # The styles, counted over the 400 two-ply branches.
    twos = [k2 for k1 in root["kids"].values() for k2 in k1["kids"].values()]
    N["branches"] = len(twos)
    N["branch_games_median"] = sorted(b["n"] for b in twos)[len(twos) // 2]
    styles = []
    for key, name, code, what in STYLES:
        bs = [b for b in twos if b["style"] == name]
        gs = [g for b in bs for g in b["games"]]
        n = len(gs)
        styles.append({"key": key, "name": name, "code": code, "what": what, "n": len(bs), "games": n,
                       "score": round(sum(white_score(g) for g in gs) / n, 4) if n else None,
                       "se": round(math.sqrt(0.21 / n), 4) if n else None,
                       "draw": round(sum(1 for g in gs if g["res"] == "1/2-1/2") / n, 4) if n else None,
                       "writ": round(sum(1 for g in gs if g["writ"]) / n, 4) if n else None,
                       "crown": round(sum(1 for g in gs if any(o in ("coronation", "contested", "swap") for _, o, _c in g["count"])) / n, 4) if n else None,
                       "plies": round(sum(g["n"] for g in gs) / n, 1) if n else None,
                       "examples": [" ".join(b["games"][0]["san"][:2]) for b in sorted(bs, key=lambda b: -b["style_z"])[:4]]})
    N["styles"] = styles
    N["named_by_chance"] = round(len(twos) * (1 - (1 - P_NAME) ** len(FEATS)), 1)
    firsts = sorted(root["kids"].values(), key=lambda k: -k["n"])
    N["first_moves"] = [{"san": k["san"], "name": k["name"], "n": k["n"], "score": k["score"], "style": k["style"], "z": k["style_z"]} for k in firsts]

    # Politics over the whole corpus.
    N["writ_games"] = sum(1 for g in games if g["writ"])
    N["counts"] = dict(collections.Counter(o for g in games for _, o, _c in g["count"]))
    N["first_writ_median_ply"] = sorted(min(g["writ"]) for g in games if g["writ"])[N["writ_games"] // 2]
    N["writ_by_ply30"] = sum(1 for g in games if g["writ"] and min(g["writ"]) <= 30)

    # Where a table of solved positions could speak.
    def live(writs, men):   # could this side ever file: a man who is not a Queen (the Ledger is not known mid-game)
        return sum(men[i] for i in (0, 1, 2, 3)) > 0
    tb = {}
    for key in ("m7", "m5"):
        hit = [g for g in games if g[key]]
        both_dead = sum(1 for g in hit if not live(g[key][1][0], g[key][2]) and not live(g[key][1][1], g[key][3]))
        one = sum(1 for g in hit if live(g[key][1][0], g[key][2]) != live(g[key][1][1], g[key][3]))
        hand = sum(1 for g in hit if (live(0, g[key][2]) and g[key][1][0] > 0) or (live(0, g[key][3]) and g[key][1][1] > 0))
        tb[key] = {"games": len(hit), "ply_median": sorted(g[key][0] for g in hit)[len(hit) // 2] if hit else None, "both_dead": both_dead, "one_live": one,
                   "both_live": len(hit) - both_dead - one, "writ_in_hand_and_a_candidate": hand,
                   "writs_mean": round(sum(g[key][1][0] + g[key][1][1] for g in hit) / max(1, 2 * len(hit)), 2)}
    ends = [g for g in games if g["end"]["men"] <= 7]
    tb["end7"] = {"games": len(ends), "both_dead": sum(1 for g in ends if g["end"]["elig"] == [0, 0]),
                  "one_live": sum(1 for g in ends if (g["end"]["elig"][0] == 0) != (g["end"]["elig"][1] == 0)),
                  "both_live": sum(1 for g in ends if g["end"]["elig"][0] and g["end"]["elig"][1]),
                  "can_pass": sum(1 for g in ends if any(g["end"]["elig"][i] and g["end"]["writs"][i] > 0 for i in (0, 1)))}
    N["tablebase_reach"] = tb
    N["table_classes"], N["table_totals"] = table_cost()

    # The books on disk.
    k = os.path.join(q, "plan", "lineage", "known-tree")
    N["books"] = [b for b in (btree(os.path.join(CHESS, "data", "book", "known.sqlite"), "the Mac's own book: theory and the games played in its lobby"),
                              btree(os.path.join(k, "theory", "book", "known.sqlite"), "theory alone: the thirty lines, as every machine seeds it"),
                              btree(os.path.join(k, "fleet", "book", "known.sqlite"), "theory and all %d gauntlet games, learned by bin/book.php for this report" % len(games))) if b]
    try:
        N["learn"] = json.load(open(os.path.join(k, "fleet", "learn.json")))
    except (ValueError, OSError):
        pass
    N["play"] = played(q)
    try:
        N["pass"] = json.load(open(os.path.join(k, "pass.json")))
    except (ValueError, OSError):
        pass
    return N, root


# ---- tree.json for Orrery's screen -------------------------------------------------------------------------------

def tree_json(q, N, root, limit=600):
    twos = [(k1, k2) for k1 in root["kids"].values() for k2 in k1["kids"].values()]
    keep = set()
    thirds = sorted((k3 for _, k2 in twos for k3 in k2["kids"].values()), key=lambda k: -k["n"])
    for k3 in thirds[:max(0, limit - 1 - len(root["kids"]) - len(twos))]:
        keep.add(id(k3))

    def out(node, depth):
        d = {"move": node["move"], "san": node["san"], "n": node["n"], "w": node["w"], "d": node["d"], "l": node["l"], "score": node["score"],
             "theory": node["theory"], "name": node.get("name", ""), "style": node["style"] if depth else None}
        kids = [k for k in node["kids"].values() if depth < 2 or id(k) in keep]
        d["kids"] = [out(k, depth + 1) for k in sorted(kids, key=lambda k: -k["n"])] if depth < 3 else []
        return d
    fleet = next((b for b in N["books"] if "gauntlet" in b["what"]), N["books"][-1] if N["books"] else {})
    doc = {"at": N["at"], "source": "%d gauntlet games of generations %s to %s (two random plies, then the nets, no book), in QUEUE/results; the B-tree is %s" % (
               N["games"], N["generations"][0], N["generations"][1], fleet.get("what", "not built")),
           "positions": fleet.get("positions", 0), "edges": fleet.get("rows", 0), "theory_edges": fleet.get("theory_rows", 0), "games": N["games"],
           "styles": [{"name": s["name"], "what": s["what"], "n": s["n"], "score": s["score"], "key": s["key"]} for s in N["styles"]],
           "btree": {k: fleet.get(k) for k in ("page_size", "depth", "interior_pages", "leaf_pages", "rows", "rows_per_leaf", "file_bytes", "what")},
           "root": out(root, 0)}
    doc["root"]["name"] = "the start"
    p = os.path.join(q, "plan", "lineage", "parliament-chess.tree.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(doc, open(p + ".tmp", "w"), separators=(",", ":"))
    os.replace(p + ".tmp", p)

    def count(n):
        return 1 + sum(count(k) for k in n["kids"])
    return p, count(doc["root"])


# ---- figures: inline SVG that follows the page's theme ------------------------------------------------------------

STYLE = """<style>
.kt { --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100; --s5: #e87ba4; --s6: #008300; --s7: #6250d6; --s8: #e34948; --pos: #2a78d6; --neg: #e34948;
  margin: 1.2em 0 .5em; font-family: var(--cond); }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .kt { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #d55181; --s6: #0ca30c; --s7: #9085e9; --s8: #e66767; --pos: #3987e5; --neg: #e66767; } }
:root[data-theme="dark"] .kt { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #d55181; --s6: #0ca30c; --s7: #9085e9; --s8: #e66767; --pos: #3987e5; --neg: #e66767; }
.kt .scroll { overflow-x: auto; max-width: 100%; }
.kt svg { display: block; width: 100%; height: auto; min-width: 760px; }
.kt text { font-family: var(--cond); fill: var(--ink); font-size: 12px; }
.kt .mono { font-family: var(--mono); } .kt .dim { fill: var(--dim); } .kt .sm { font-size: 10.5px; } .kt .b { font-weight: 700; }
.kt .box { fill: var(--tile); stroke: var(--line); stroke-width: 1.2; } .kt .hot { stroke: var(--s4); stroke-width: 2.5; }
.kt .wire { stroke: var(--line); stroke-width: 1; fill: none; } .kt .hotw { stroke: var(--s4); stroke-width: 2.2; fill: none; }
.kt .grid { stroke: var(--line); stroke-width: 1; } .kt .axis { stroke: var(--dim); stroke-width: 1.2; }
.kt .w4 { fill: color-mix(in srgb, var(--pos) 85%, var(--tile)); } .kt .w3 { fill: color-mix(in srgb, var(--pos) 60%, var(--tile)); }
.kt .w2 { fill: color-mix(in srgb, var(--pos) 38%, var(--tile)); } .kt .w1 { fill: color-mix(in srgb, var(--pos) 18%, var(--tile)); }
.kt .e0 { fill: color-mix(in srgb, var(--dim) 14%, var(--tile)); }
.kt .l1 { fill: color-mix(in srgb, var(--neg) 18%, var(--tile)); } .kt .l2 { fill: color-mix(in srgb, var(--neg) 38%, var(--tile)); }
.kt .l3 { fill: color-mix(in srgb, var(--neg) 60%, var(--tile)); } .kt .l4 { fill: color-mix(in srgb, var(--neg) 85%, var(--tile)); }
.kt .once { fill: color-mix(in srgb, var(--line) 55%, var(--base)); }
.kt .cell { stroke: var(--base); stroke-width: 1; }
.kt .k0 { fill: color-mix(in srgb, var(--line) 45%, var(--tile)); } .kt .k1 { fill: var(--s7); } .kt .k2 { fill: var(--s1); } .kt .k3 { fill: var(--s3); }
.kt .k4 { fill: var(--s6); } .kt .k5 { fill: var(--s5); } .kt .k6 { fill: var(--s2); } .kt .k7 { fill: var(--s8); }
.kt .on { fill: #fff; font-weight: 700; font-size: 10px; font-family: var(--mono); } .kt .off { fill: var(--dim); font-size: 10px; font-family: var(--mono); }
.kt .line { fill: none; stroke: var(--s1); stroke-width: 2; stroke-linejoin: round; } .kt .dot { fill: var(--s1); } .kt .elect { stroke: var(--s4); stroke-width: 1.5; stroke-dasharray: 4 3; }
.kt .bar { fill: var(--s1); } .kt .bar2 { fill: color-mix(in srgb, var(--dim) 30%, var(--tile)); }
.kt .legend { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: var(--step--1); margin: 0 0 8px; color: var(--dim); }
.kt .chip { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.kt .sw { width: 12px; height: 12px; border-radius: 3px; display: inline-block; flex: none; border: 1px solid var(--line); }
</style>"""


def e(s):
    return html.escape(str(s))


def bucket(score, n):
    if n < 3:
        return "once"
    d = score - 0.5
    for lim, pos, neg in ((0.30, "w4", "l4"), (0.18, "w3", "l3"), (0.09, "w2", "l2"), (0.035, "w1", "l1")):
        if abs(d) >= lim:
            return pos if d > 0 else neg
    return "e0"


def wrap(svg, legend=""):
    return STYLE + '<div class="kt">%s<div class="scroll">%s</div></div>' % (legend, svg)


def num(n):
    return "{:,}".format(n)


def fig_btree(N):
    """The stored tree: three levels of pages, one probe lit."""
    b = next(x for x in N["books"] if "gauntlet" in x["what"])
    mac = N["books"][0]
    W, H = 1000, 444
    o = []
    o.append('<text x="20" y="22" class="b">The book of %s games as SQLite stores it: %s pages of %s bytes, %s rows</text>' % (num(N["games"]), num(b["pages"]), num(b["page_size"]), num(b["rows"])))
    # root
    rx, ry, rw, rh = 430, 44, 140, 44
    o.append('<rect class="box hot" x="%d" y="%d" width="%d" height="%d" rx="4"/>' % (rx, ry, rw, rh))
    o.append('<text x="%d" y="%d" text-anchor="middle" class="b">root page</text>' % (rx + rw / 2, ry + 18))
    o.append('<text x="%d" y="%d" text-anchor="middle" class="sm dim">%d keys, %d children</text>' % (rx + rw / 2, ry + 34, b["root_children"] - 1, b["root_children"]))
    n_in = b["interior_pages"] - 1
    iw, gap = 96, 14
    x0 = (W - (n_in * iw + (n_in - 1) * gap)) / 2
    iy = 150
    hot_i = 2
    for i in range(n_in):
        x = x0 + i * (iw + gap)
        o.append('<path class="%s" d="M%d %d C%d %d %d %d %d %d"/>' % ("hotw" if i == hot_i else "wire", rx + rw / 2, ry + rh, rx + rw / 2, ry + rh + 40, x + iw / 2, iy - 40, x + iw / 2, iy))
        o.append('<rect class="box%s" x="%.1f" y="%d" width="%d" height="40" rx="4"/>' % (" hot" if i == hot_i else "", x, iy, iw))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" class="sm">interior</text>' % (x + iw / 2, iy + 17))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" class="sm dim">about %d children</text>' % (x + iw / 2, iy + 32, round(b["inner_children"])))
    # leaves: a strip, one tick a page
    ly, lh = 262, 34
    lx0, lx1 = 30, W - 30
    n_leaf = b["leaf_pages"]
    per = n_leaf / n_in
    for i in range(n_in):
        x = x0 + i * (iw + gap) + iw / 2
        a, c = lx0 + (lx1 - lx0) * i / n_in, lx0 + (lx1 - lx0) * (i + 1) / n_in
        o.append('<path class="wire" d="M%.1f %d L%.1f %d M%.1f %d L%.1f %d"/>' % (x, iy + 40, a + 2, ly, x, iy + 40, c - 2, ly))
    step = (lx1 - lx0) / n_leaf
    ticks = "".join("M%.2f %dv%d" % (lx0 + i * step, ly, lh) for i in range(0, n_leaf + 1, 10))
    o.append('<rect class="box" x="%d" y="%d" width="%d" height="%d"/>' % (lx0, ly, lx1 - lx0, lh))
    o.append('<path class="wire" d="%s"/>' % ticks)
    hot_leaf = int(per * hot_i + per * 0.4)
    hx = lx0 + hot_leaf * step
    o.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" style="fill:var(--s4)"/>' % (hx - 1, ly - 2, max(3.0, step) + 2, lh + 4))
    o.append('<path class="hotw" d="M%.1f %d L%.1f %d"/>' % (x0 + hot_i * (iw + gap) + iw / 2, iy + 40, hx + step / 2, ly - 2))
    o.append('<text x="%d" y="%d" class="sm dim" style="paint-order:stroke;stroke:var(--base);stroke-width:4px">%s leaf pages in key order (position key, move), a tick every tenth. About %d rows a page, %.0f bytes a row, %.0f%% full.</text>' % (
        lx0, ly + lh + 16, num(n_leaf), round(b["rows_per_leaf"]), b["bytes_per_row"], 100 * b["leaf_fill"]))
    # one leaf, opened
    oy = 330
    o.append('<path class="hotw" d="M%.1f %d L%d %d"/>' % (hx + step / 2, ly + lh + 2, 330, oy))
    o.append('<rect class="box hot" x="330" y="%d" width="640" height="98" rx="4"/>' % oy)
    o.append('<text x="342" y="%d" class="sm b">one leaf, opened: rows sorted by key, so every move from one position lies together</text>' % (oy + 16))
    rows = [("h (64-bit position key)", "mv", "w", "d", "l", "theory", "ply")] + [tuple(str(x) for x in r) for r in b.get("sample", [])[:4]]
    cols = [342, 560, 640, 690, 740, 800, 880]
    for r, row in enumerate(rows):
        for cx, cell in zip(cols, row):
            o.append('<text x="%d" y="%d" class="mono sm%s">%s</text>' % (cx, oy + 32 + r * 14, " dim" if r == 0 else "", e(cell)))
    o.append('<text x="20" y="%d" class="sm b">A probe</text>' % (oy + 16))
    o.append('<text x="20" y="%d" class="sm dim">reads %d pages, root to leaf:</text>' % (oy + 32, b["depth"]))
    o.append('<text x="20" y="%d" class="sm dim">the lit path. Each level multiplies</text>' % (oy + 46))
    o.append('<text x="20" y="%d" class="sm dim">the reach: %d, then %s, then %s rows.</text>' % (oy + 60, b["root_children"], num(b["leaf_pages"]), num(b["rows"])))
    o.append('<text x="20" y="%d" class="sm dim">The Mac\'s own book: %d pages, %d levels.</text>' % (oy + 78, mac["pages"], mac.get("depth", 2)))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The book as a B-tree: a root page, %d interior pages and %d leaf pages, with one probe of three page reads lit">%s</svg>' % (
        W, H, n_in, n_leaf, "".join(o))
    return wrap(svg)


LEGEND_SCORE = ('<div class="legend"><span class="chip"><span class="sw" style="background:color-mix(in srgb, var(--pos) 60%, var(--tile))"></span>White scores more under the branch</span>'
                '<span class="chip"><span class="sw" style="background:color-mix(in srgb, var(--dim) 14%, var(--tile))"></span>even</span>'
                '<span class="chip"><span class="sw" style="background:color-mix(in srgb, var(--neg) 60%, var(--tile))"></span>Black scores more</span>'
                '<span class="chip"><span class="sw" style="background:color-mix(in srgb, var(--line) 55%, var(--base))"></span>seen once or twice: no outcome to speak of</span></div>')


def fig_icicle(N, root):
    """The tree the games drew, six plies deep: width is games."""
    W, X0 = 1000, 58
    hs = [50, 44, 38, 32, 28, 24]
    top = 26
    H = top + sum(hs) + 54
    o = []
    ys = [top + sum(hs[:i]) for i in range(6)]

    def lay(node, depth, x0, x1):
        kids = sorted(node["kids"].values(), key=lambda k: -k["n"])
        x = x0
        small_n, small_w = 0, 0.0
        for k in kids:
            w = (x1 - x0) * k["n"] / node["n"]
            if depth >= 2 and k["n"] < 3:
                small_n += k["n"]
                small_w += w
                continue
            o.append('<rect class="%s%s" x="%.2f" y="%d" width="%.2f" height="%d"><title>%s: %d games, White %.0f%%</title></rect>' % (
                bucket(k["score"], k["n"]), " cell" if depth < 1 else "", x, ys[depth], w, hs[depth], e(k["path"]), k["n"], 100 * k["score"]))
            if depth == 0:
                o.append('<text x="%.1f" y="%d" text-anchor="middle" class="mono sm b">%s</text>' % (x + w / 2, ys[0] + 20, e(k["san"])))
                o.append('<text x="%.1f" y="%d" text-anchor="middle" class="sm dim">%d</text>' % (x + w / 2, ys[0] + 36, k["n"]))
            if depth < 5:
                lay(k, depth + 1, x, x + w)
            x += w
        if small_w > 0:
            o.append('<rect class="once" x="%.2f" y="%d" width="%.2f" height="%d"/>' % (x, ys[depth], small_w, sum(hs[depth:])))

    def paths(node, pre):
        for k in node["kids"].values():
            k["path"] = (pre + " " + k["san"]).strip()
            paths(k, k["path"])
    paths(root, "")
    lay(root, 0, X0, W)
    for i in range(6):
        o.append('<text x="0" y="%d" class="sm b">ply %d</text>' % (ys[i] + hs[i] / 2 + 1, i + 1))
        o.append('<text x="0" y="%d" class="sm dim">%s</text>' % (ys[i] + hs[i] / 2 + 13, "random" if i < 2 else "the nets"))
    o.append('<text x="0" y="16" class="b">%s games from the start position; every block a move, as wide as the games that played it</text>' % num(N["games"]))
    yb = top + sum(hs) + 18
    o.append('<text x="0" y="%d" class="sm dim">Distinct lines by ply: %s. By the sixth ply %s of %s games stand on a line no other game shares.</text>' % (
        yb, ", ".join("%s" % num(next(x for x in N["fan"] if x["ply"] == p)["paths"]) for p in range(1, 7)),
        num(next(x for x in N["fan"] if x["ply"] == 6)["games_alone"]), num(N["games"])))
    o.append('<text x="0" y="%d" class="sm dim">A block is coloured only when three games or more passed through it; below that the tree is drawn as one pale mass under its parent.</text>' % (yb + 16))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="The game tree of the gauntlet games to six plies: twenty first moves, four hundred replies, and a fan that is nearly one game a line by the sixth ply">%s</svg>' % (W, H, "".join(o))
    return wrap(svg, LEGEND_SCORE)


def fig_thin(N):
    """How fast the known thins: edges by ply, and the share seen three times."""
    b = next(x for x in N["books"] if "gauntlet" in x["what"])
    rows = [r for r in b["by_ply"] if r["ply"] <= 14]
    W, H = 1000, 312
    x0, x1, y0, y1 = 70, W - 20, 52, 242
    bw = (x1 - x0) / len(rows)
    o = ['<text x="0" y="18" class="b">Of the moves the book learned at each ply, the share it saw three times or more (the least it will play)</text>']
    for g in (0, 25, 50, 75, 100):
        y = y1 - (y1 - y0) * g / 100
        o.append('<path class="grid" d="M%d %.1fH%d"/><text x="%d" y="%.1f" text-anchor="end" class="sm dim">%d%%</text>' % (x0, y, x1, x0 - 8, y + 4, g))
    for i, r in enumerate(rows):
        x = x0 + i * bw
        share = r["playable"] / r["edges"]
        h = (y1 - y0) * share
        o.append('<rect class="bar2" x="%.1f" y="%d" width="%.1f" height="%d"/>' % (x + 6, y0, bw - 12, y1 - y0))
        o.append('<rect class="bar" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (x + 6, y1 - h, bw - 12, h))
        o.append('<text x="%.1f" y="%.1f" text-anchor="middle" class="mono sm b">%s</text>' % (x + bw / 2, min(y1 - h - 6, y1 - 6) if share > 0.08 else y1 - h - 6, num(r["playable"])))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" class="sm">%d</text>' % (x + bw / 2, y1 + 16, r["ply"] + 1))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" class="mono sm dim">%s</text>' % (x + bw / 2, y1 + 32, num(r["edges"])))
    o.append('<text x="%d" y="%d" text-anchor="end" class="sm dim">ply</text>' % (x0 - 8, y1 + 16))
    o.append('<text x="%d" y="%d" text-anchor="end" class="sm dim">moves</text>' % (x0 - 8, y1 + 32))
    o.append('<text x="0" y="%d" class="sm dim">Over each bar: the moves seen three times or more. Under it: every move learned at that ply. Plies 1 and 2 are the gauntlet\'s two random moves; the nets choose from ply 3.</text>' % (y1 + 54))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Share of learned moves seen three times or more, by ply: all of them at plies 1 and 2, under one in a hundred by ply 8">%s</svg>' % (W, H, "".join(o))
    return wrap(svg)


W_ORDER = ["a3", "a4", "b3", "b4", "c3", "c4", "d3", "d4", "e3", "e4", "f3", "f4", "g3", "g4", "h3", "h4", "Na3", "Nc3", "Nf3", "Nh3"]
B_ORDER = ["a6", "a5", "b6", "b5", "c6", "c5", "d6", "d5", "e6", "e5", "f6", "f5", "g6", "g5", "h6", "h5", "Na6", "Nc6", "Nf6", "Nh6"]


def fig_styles(N, root):
    """The four hundred openings, each by its style."""
    cw, ch, x0, y0 = 44, 22, 62, 64
    W, H = x0 + 20 * cw + 10, y0 + 20 * ch + 30
    o = ['<text x="0" y="16" class="b">Every two-ply opening the gauntlets drew, by the style of what the nets played from it</text>',
         '<text x="%d" y="38" class="sm dim">Black\'s reply, across</text>' % x0, '<text x="0" y="%d" class="sm dim">White\'s</text>' % (y0 - 6)]
    kids = {k["san"]: k for k in root["kids"].values()}
    for j, bm in enumerate(B_ORDER):
        o.append('<text x="%.1f" y="%d" text-anchor="middle" class="mono sm">%s</text>' % (x0 + j * cw + cw / 2, y0 - 6, bm))
    key_of = {n: k for k, n, _, _ in STYLES}
    for i, wm in enumerate(W_ORDER):
        o.append('<text x="%d" y="%.1f" text-anchor="end" class="mono sm">%s</text>' % (x0 - 8, y0 + i * ch + ch / 2 + 4, wm))
        k1 = kids.get(wm)
        if not k1:
            continue
        two = {k["san"]: k for k in k1["kids"].values()}
        for j, bm in enumerate(B_ORDER):
            k2 = two.get(bm)
            if not k2:
                continue
            key = key_of.get(k2["style"], 0)
            o.append('<rect class="k%d cell" x="%d" y="%d" width="%d" height="%d"><title>%s %s: %d games, White %.0f%%, %s</title></rect>' % (
                key, x0 + j * cw, y0 + i * ch, cw, ch, wm, bm, k2["n"], 100 * k2["score"], e(k2["style"])))
            o.append('<text x="%.1f" y="%.1f" text-anchor="middle" class="%s">%s</text>' % (x0 + j * cw + cw / 2, y0 + i * ch + ch / 2 + 4, "on" if key else "off", SCODE.get(k2["style"], "··")))
    legend = '<div class="legend">%s</div>' % "".join(
        '<span class="chip"><span class="sw" style="background:%s"></span><span class="mono">%s</span> %s (%d)</span>' % (
            ["color-mix(in srgb, var(--line) 45%, var(--tile))", "var(--s7)", "var(--s1)", "var(--s3)", "var(--s6)", "var(--s5)", "var(--s2)", "var(--s8)"][s["key"]],
            s["code"], e(s["name"]), s["n"]) for s in N["styles"])
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="A grid of the four hundred openings, White\'s first move down and Black\'s reply across, each cell lettered and coloured by its style">%s</svg>' % (W, H, "".join(o))
    return wrap(svg, legend)


def fig_gens(N):
    """Each rule's rate among the challengers, generation by generation."""
    feats = FEATS + POLITICS
    names = {f["key"]: f["name"] for f in N["features"]}
    rows = N["by_gen"][1:]      # g002 was a smoke run of 32 games
    pw, ph, gx, gy = 300, 120, 36, 44
    W, H = 3 * pw + 2 * gx + 60, 3 * (ph + gy) + 30
    o = ['<text x="0" y="16" class="b">How often each rule holds for the challenger\'s side, by generation (g003 to g031, 200 games each)</text>']
    for i, f in enumerate(feats):
        px, py = 40 + (i % 3) * (pw + gx), 44 + (i // 3) * (ph + gy)
        vals = [r[f] for r in rows]
        top = max(0.1, math.ceil(max(vals) * 10) / 10)
        o.append('<text x="%d" y="%d" class="b sm">%s</text>' % (px, py - 6, e(names[f])))
        for g in (0, top / 2, top):
            y = py + ph - ph * g / top
            o.append('<path class="grid" d="M%d %.1fH%d"/><text x="%d" y="%.1f" text-anchor="end" class="sm dim">%d%%</text>' % (px, y, px + pw, px - 5, y + 4, round(100 * g)))
        for ge in ("g005", "g015"):
            k = next((j for j, r in enumerate(rows) if r["gen"] == ge), None)
            if k is not None:
                x = px + pw * k / (len(rows) - 1)
                o.append('<path class="elect" d="M%.1f %dV%d"/>' % (x, py, py + ph))
                if i < 3:
                    o.append('<text x="%.1f" y="%d" text-anchor="middle" class="sm dim">%s elected</text>' % (x, py + ph + 14, ge))
        pts = [(px + pw * j / (len(rows) - 1), py + ph - ph * v / top) for j, v in enumerate(vals)]
        o.append('<path class="line" d="M%s"/>' % " L".join("%.1f %.1f" % p for p in pts))
        for (x, y), r in zip(pts, rows):
            o.append('<circle class="dot" cx="%.1f" cy="%.1f" r="2.4"><title>%s: %.0f%%</title></circle>' % (x, y, r["gen"], 100 * r[f]))
        fe = next(x for x in N["features"] if x["key"] == f)
        o.append('<text x="%d" y="%d" text-anchor="end" class="sm dim">%s–%s %.0f%%, %s–%s %.0f%% (z %+.1f)</text>' % (px + pw, py - 6, N["early_gens"][0], N["early_gens"][1], 100 * fe["early"],
                                                                                     N["late_gens"][0], N["late_gens"][1], 100 * fe["late"], fe["drift_z"]))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-label="Nine small charts, one a rule, of the share of challenger sides the rule holds for in each generation">%s</svg>' % (W, H, "".join(o))
    return wrap(svg)


def draw(N, root):
    os.makedirs(DOCS, exist_ok=True)
    figs = {"fig-btree.html": lambda: fig_btree(N), "fig-icicle.html": lambda: fig_icicle(N, root), "fig-thin.html": lambda: fig_thin(N),
            "fig-styles.html": lambda: fig_styles(N, root), "fig-gens.html": lambda: fig_gens(N)}
    for name, f in figs.items():
        try:
            open(os.path.join(DOCS, name), "w").write(f())
        except StopIteration:
            print("not drawn (its data is not there yet):", name)
    json.dump(N, open(os.path.join(DOCS, "numbers.json"), "w"), indent=1)


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def pictures():
    """The figures as pictures for the film (docs/film-directive.md): each SVG alone, in the page's dark
    theme, one SVG unit to two pixels, photographed by headless Chrome. docs/known-tree/film-NAME.png."""
    import tempfile
    page = open(os.path.join(HERE, "page.html")).read()
    css = re.search(r"<style>.*?</style>", page, re.S).group(0)
    for name in ("btree", "icicle", "thin", "styles", "gens"):
        fig = open(os.path.join(DOCS, "fig-%s.html" % name)).read()
        style = re.search(r"<style>.*?</style>", fig, re.S).group(0)
        svg = re.search(r"<svg.*</svg>", fig, re.S).group(0)
        w, h = (int(float(x)) for x in re.search(r'viewBox="0 0 (\S+) (\S+)"', svg).groups())
        tmp = os.path.join(tempfile.mkdtemp(prefix="known-tree-"), "fig.html")
        open(tmp, "w").write('<!doctype html><html data-theme="dark"><head><meta charset="utf-8">%s%s<style>.kt{margin:0}.kt svg{min-width:0;width:%dpx;height:%dpx}</style></head>'
                             '<body style="margin:0;padding:0;max-width:none;background:var(--base)"><div class="kt">%s</div></body></html>' % (css, style, w, h, svg))
        out = os.path.join(DOCS, "film-%s.png" % name)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2", "--window-size=%d,%d" % (w, h),
                        "--screenshot=" + out, "file://" + tmp], capture_output=True, timeout=120)
        print("%s: %d x %d" % (out, 2 * w, 2 * h))


def main(a):
    if a[:1] == ["--pictures"]:
        return pictures()
    if not a or a[0].startswith("-"):
        sys.exit(__doc__.split("\n\n")[1])
    q = a[0]
    if "--learn" in a:
        corpus(q, True)
        learn(q)
    if "--play" in a:
        play(q)
    if "--pass" in a:
        pass_check(q)
    games = corpus(q, "--fresh" in a)
    N, root = measure(q, games)
    p, n = tree_json(q, N, root)
    draw(N, root)
    print("%d games, %d two-ply branches; tree %s (%d nodes); figures and numbers.json in %s" % (N["games"], N["branches"], p, n, DOCS))


if __name__ == "__main__":
    main(sys.argv[1:])
