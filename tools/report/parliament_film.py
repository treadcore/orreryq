#!/usr/bin/env python3
"""parliament_film: Parliament Chess's gauntlet games as films -- the excellent ones chosen by a written rule,
a montage of them, a trailer, and a reel for every generation.

    python3 -I tools/report/parliament_film.py QUEUE select             choose the games; plan/lineage/parliament-chess.games.json
    python3 -I tools/report/parliament_film.py QUEUE still KIND OUT.png [--game ID] [--ply N] [--gen gNNN]
                                                                        one frame to look at: board, writ, count, title, verdict, end, plate
    python3 -I tools/report/parliament_film.py QUEUE montage [--games N]  archive/parliament/montage-NNNN/, output/parliament-montage-NNNN.mp4
    python3 -I tools/report/parliament_film.py QUEUE trailer            output/parliament-trailer-NNNN.mp4, about 45 s
    python3 -I tools/report/parliament_film.py QUEUE reels [gNNN ...]   archive/parliament/gens/gNNN.mp4, then output/parliament-generations.mp4
    python3 -I tools/report/parliament_film.py QUEUE films              plan/lineage/parliament-chess.films.json: every film there is
    python3 -I tools/report/parliament_film.py calls RECORDING.json     every ply's call, as the voice will say it: read them before a render

Paul, 26 November: "We want the generational videos, slideshow, montage, recordings of all these ... to keep track of
the Parliament Chess demonstrations. We want to see a montage of excellent chess games."

WHAT THERE IS TO FILM. A Parliament generation (~/code/chess/bin/orrery-gen.php) labels positions, trains a net and
then plays a gauntlet: two hundred games, the new net against the champion of the day, each kept whole as a
"parliament-chess-recording" in QUEUE/results/pc-gNNN-gauntlet-KKK/. The verdict reads only who won. The games
themselves had no reader: thirty generations, 5,824 recordings, and nobody had watched one.

EXCELLENT IS A RULE, WRITTEN HERE AND IN THE DATA FILE, and it reads only what a recording holds: the result and how
it came, the length, every Writ and count, and the material on the board after each ply by the hand evaluation's own
piece values (100, 320, 330, 500, 900). `excellence` is the rule; `HOW` is its two sentences. It was read against the
games it picked and changed where it picked dull ones (the notes are beside each term). It is a rule about what is
worth WATCHING. It says nothing about which net is stronger: the gauntlet's score says that.

THE BOARD IS DRAWN, NOT TYPESET. The pieces are vector shapes of this file's own (a font's chess glyphs are the
classic way to film a board of empty boxes). The piece that wears the crown is drawn as what it was BORN, under a gold
crown, because that is the whole joke of the game: a Bishop is King. A dethroned King is a pawn with a hollow ring.

AN ELECTION IS ITS OWN BEAT. The log gives a count in the entry of the campaign move, already applied. The film takes
it apart again: the Writ (the candidate ringed), the opponent's one move (the board as it stood BEFORE the count,
rebuilt by playing the move on the board before), the count (every voter's line to the one it backs, the tally on a
plate), and then the board after.

EVERY FRAME IS A FUNCTION OF ITS TIME (film.py's rule), SVG rasterised by librsvg and joined by FFmpeg. A board holds
still between moves, so most frames of a game are the same picture: `render` draws each DISTINCT frame once and names
the rest after it, which is the difference between an hour and a few minutes. Lengths come from words: a caption
holds as long as it takes to read at READ_WPM, a move as long as MOVE_S.

THE VOICE (Paul, 6 December 2026: "for Parliament Chess too (and use voices to call the moves, fully annotated)"). A
film that goes to output/ is spoken, in three voices from the rotation (film.voices; docs/voices.json keeps who read
what): the NARRATOR reads every card and every caption, and WHITE'S CALLER and BLACK'S call every move of their side in
full (`call`): the move number on White's turn, the piece -- a crowned one by what it was born, a dethroned King as
what it is now --, from and to, what it takes, en passant, a promotion, check or mate, and a Writ by its candidate. A
move holds as long as its call, as a scene holds as long as its narration: a film is laid out once to learn what it
will say, every line is spoken and measured (tools/voice, cached), and it is laid out again (`laid_out`). The trailer
calls only the moves it names. The archive's film.mp4 and its 720p copy stay silent; the copy in output/ carries the
voice, and narration.wav and narration.json are kept in the film's archive folder. Without `make voice` nothing is
rendered for output/: a film for YouTube is not made silent.

This file reads the queue and writes films. It asks the fleet for nothing and changes no game.
"""
import glob
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import film  # noqa: E402
from film import clamp, smooth, out, back, seg, lerp, mix, esc, appear, swell  # noqa: E402

W, H, FPS = 1920, 1080, 24
PROCS = int(os.environ.get("PC_FILM_PROCS", "6"))     # the keeper and Orrery share this Mac: never a process a core
BG, INK, DIM, FAINT, PANEL = "#0e1013", "#ece9e1", "#9a978d", "#4a4944", "#15181d"
GREEN, CORAL, BLUE, YELLOW, RED = "#83c167", "#ff8c5a", "#58c4dd", "#f7d96f", "#fc6255"
SERIF = "Iowan Old Style, Palatino, Georgia, serif"
SANS, MONO = "Avenir Next, Helvetica Neue, Helvetica, Arial, sans-serif", "Menlo, Consolas, monospace"
READ_WPM = 170     # captions are read, not heard
MOVE_S = 0.80      # a quiet move
SLIDE_S = 0.25     # of which the piece travels this long
CREDITS = ["Orrery · treadcore.org", "Paul Richeson: producer, animator, writer, coder, implementer, developer, founder",
           "Team pair: Claude Code (Fable 5.2)", "MIT License · Copyright (c) 2026 Paul Richeson"]

VAL = {"p": 100, "n": 320, "b": 330, "r": 500, "q": 900, "k": 0}     # ~/code/chess/src/AI/Evaluator.php VAL
NAMES = {"p": "pawn", "n": "Knight", "b": "Bishop", "r": "Rook", "q": "Queen", "k": "King"}
TYPES = {1: "p", 2: "n", 3: "b", 4: "r", 5: "q", 6: "k"}
HOW = ("Every gauntlet game is scored from its recording alone: a checkmate of 20 to 65 moves scores best, and it gains for the "
       "challenger beating the champion, for an election the winner won and the game then turned on (most of all a count that "
       "carried the crown out of check), for material given up when not already winning and repaid by mate or with interest, for a win from behind, and "
       "for a mating attack of checks. It loses for a draw, a mate before move 12, repeated positions, and every move spent "
       "chasing a bare king, so a long endgame of technique is not picked over a short game with an idea in it.")


# ---- a recording, read ---------------------------------------------------------------------------------------------

def sq_name(sq):
    return "abcdefgh"[sq % 8] + str(sq // 8 + 1)


def at(sq):
    """A square's place in a board string: rank 8 first, the a-file first."""
    return (7 - sq // 8) * 8 + sq % 8


def board_of(fen):
    b = ""
    for ch in fen.split()[0]:
        if ch == "/":
            continue
        b += "." * int(ch) if ch.isdigit() else ch
    return b


def material(b):
    return sum((VAL[c.lower()] if c.isupper() else -VAL[c]) for c in b if c != ".")


def play(b, uci, white):
    """The board after a plain move, played by hand: the board a campaign move leaves BEFORE the count the log has
    already applied. Castling moves its rook, en passant takes its pawn, a fifth letter promotes."""
    f, t = "abcdefgh".index(uci[0]) + 8 * (int(uci[1]) - 1), "abcdefgh".index(uci[2]) + 8 * (int(uci[3]) - 1)
    c = list(b)
    p = c[at(f)]
    if p.lower() == "p" and f % 8 != t % 8 and c[at(t)] == ".":
        c[at(t - 8 if white else t + 8)] = "."
    if p.lower() == "k" and abs(f % 8 - t % 8) == 2:
        rf, rt = (f + 3, f + 1) if t > f else (f - 4, f - 1)
        c[at(rt)], c[at(rf)] = c[at(rf)], "."
    c[at(t)], c[at(f)] = (uci[4].upper() if white else uci[4].lower()) if len(uci) > 4 else p, "."
    return "".join(c)


def challenger_is(rec):
    """+1 when the new net plays White. The challenger is the plain "medium+net2" (PC_NET2 names its file on the lane);
    the champion is named by a path, or is plain "medium" before any net was elected."""
    return 1 if rec["white"] == "medium+net2" else -1


class Game:
    """One recording as the film and the rule need it: a board after every ply, the board before each count, the
    material, who wears the crown and what it was born, and the events in words."""

    def __init__(self, rec, path=""):
        self.rec, self.path, self.id = rec, path, rec["id"]
        self.log = rec["log"]
        self.n = len(self.log)
        self.boards = [board_of(rec["initialFen"])] + [board_of(e["fen"]) for e in self.log]
        self.mat = [material(b) for b in self.boards]
        self.winner = rec.get("winner")
        self.chall = challenger_is(rec)
        self.gen = rec["job"][3:7]
        self.end = rec.get("termination", "")
        self.result = rec.get("result", "*")
        self.pre = {}          # ply -> the board after that ply's move and before its count
        self.born = [{1: "k", -1: "k"}]      # after ply i: what each side's crowned piece was born
        self.pret = [frozenset()]            # after ply i: the squares of dethroned Kings, now pawns
        self.marks = []
        born, pret = {1: "k", -1: "k"}, set()
        for i, e in enumerate(self.log):
            ply, by, c = i + 1, e["by"], e.get("count")
            before = self.boards[i]
            if e["writ"]:
                who = NAMES[before[at(e["to"])].lower()]
                self.marks.append({"ply": ply, "what": "Writ filed for the %s %s" % (sq_name(e["to"]), who), "kind": "writ"})
            else:
                f, t = e["from"], e["to"]
                if t in pret:
                    pret.discard(t)
                if f in pret:
                    pret.discard(f)
                    if "=" not in e["san"]:
                        pret.add(t)
            if c:
                pre = self.pre[ply] = play(before, e["uci"], by == 1) if not e["writ"] else before
                o, col, cand = c["outcome"], c["color"], NAMES[TYPES.get(c.get("candType", 1), "p")]
                side = "White" if col == 1 else "Black"
                # The log's "+" is judged after the count, so whether the campaign move gave check is read here, from
                # the board before it: a crown that leaves a check is the game's own best trick.
                ks = king_sq(pre, col == 1)
                escaped = ks is not None and attacked(pre, ks, col != 1)
                if o in ("coronation", "contested"):
                    born = dict(born)
                    born[col] = TYPES.get(c.get("candType", 1), "p")
                    pret.add(c["kingSq"])
                    what = "%s: the %s %s is King%s" % ("Coronation" if o == "coronation" else "Contested Coronation", sq_name(c["candSq"]), cand,
                                                        ", and the crown leaves the check" if escaped else "")
                    if o == "contested":
                        what += "; %s gains a Writ" % ("Black" if col == 1 else "White")
                elif o == "swap":
                    what = "Royal Swap: %s's King and the %s %s change squares%s" % (side, sq_name(c["candSq"]), cand, ", and the crown leaves the check" if escaped else "")
                elif o == "defeat":
                    what = "Defeat: %s's pieces keep their King" % side
                elif o == "failed":
                    what = "The election fails: the candidate's square is attacked"
                else:
                    what = "The count is void: %s" % c.get("reason", "it would leave a King in check")
                self.marks.append({"ply": ply, "what": what, "kind": "count", "outcome": o, "color": col,
                                   "escaped": escaped and o in ("coronation", "contested", "swap")})
            self.born.append(born)
            self.pret.append(frozenset(pret))

    def san(self):
        return [e["san"] for e in self.log]

    def name(self, colour, champion):
        return self.gen if colour == self.chall else champion


def excellence(g):
    """The rule. Returns (score, features): every term is a number a person can check against the recording."""
    f = {"plies": g.n, "end": g.end, "result": g.result}
    s = 0.0
    wn = g.winner
    if wn not in (1, -1) or g.end != "checkmate":
        f["draw"] = True
        return -4.0 - g.n / 400.0, f
    s += 2.0
    wb = [m * wn for m in g.mat]                # the winner's material lead after every ply
    moves = (g.n + 1) // 2
    f["moves"] = moves
    # Length. A mate before move 12 in these games is a net walking into Scholar's Mate off two random opening plies
    # (the first reading's top five were all of them); past move 65 it is an endgame being converted.
    if moves < 12:
        s -= 3.0
        f["blunder_mate"] = True
    elif moves < 20:
        s += 0.8
    elif moves <= 45:
        s += 1.6
    elif moves <= 65:
        s += 1.6 - (moves - 45) * 0.08
    else:
        s -= min(4.0, (moves - 65) / 10.0)
    if wn == g.chall:
        s += 1.0
        f["challenger_won"] = True
    # Elections the winner won. One that carried the crown out of a check is the game's own best trick.
    crowns = [m for m in g.marks if m["kind"] == "count" and m["color"] == wn and m["outcome"] in ("coronation", "contested", "swap")]
    if crowns:
        m = crowns[0]
        e = g.log[m["ply"] - 1]
        s += 1.5
        f["crown_ply"] = m["ply"]
        f["crown_outcome"] = m["outcome"]
        if m.get("escaped"):
            s += 2.5
            f["crown_escapes_check"] = True
        if wb[m["ply"] - 1] <= 100:
            s += 1.0
            f["crown_not_ahead"] = True       # the winner was not already winning when the crown moved
        if g.n - m["ply"] <= 40:
            s += 0.5
    lost = [m for m in g.marks if m["kind"] == "count" and m["color"] == -wn and m["outcome"] in ("defeat", "failed", "void")]
    if lost:
        s += 0.3
        f["loser_lost_election"] = True
    # A sacrifice: the winner is down at least a minor piece two plies on (so not an exchange), and within sixteen plies
    # has mated, or is ahead of where it stood by a pawn and more.
    best = None
    for j in range(8, g.n - 2):
        if g.log[j]["by"] != wn:            # log[j] is ply j+1, the winner's move that gives
            continue
        drop = wb[j] - wb[min(g.n, j + 3)]
        if drop < 250:
            continue
        mate_in = g.n - (j + 1)
        repaid = max(wb[j + 3:j + 18] or [-9999]) >= wb[j] + 100
        if mate_in <= 16 or repaid:
            v = (2.5 if mate_in <= 16 else 1.5) + (0.5 if drop >= 500 else 0.0)
            if wb[j] > 300:
                # Given up from more than three pawns ahead it is a won game being finished, not a sacrifice (the fourth
                # reading's game five: a Rook "let go" by the side sixteen pawns up).
                v = 0.5
            if not best or v > best[0]:
                best = (v, j + 1, drop, mate_in)
    if best:
        s += best[0]
        f["sacrifice_ply"], f["sacrifice_cp"], f["sacrifice_mate_in"] = best[1], best[2], best[3]
        if wb[best[1] - 1] > 300:
            f["sacrifice_from_ahead"] = True
    # Behind, and winning anyway. A sacrifice makes its own deficit, so the low is read BEFORE it (the first reading
    # paid one queen given up two plies from mate three times over: as a sacrifice, as a comeback, as a mate while behind).
    # A deficit counts when it STANDS for three plies: a piece taken and taken back is an exchange (the second reading
    # called 3,014 of 5,214 decisive games comebacks, which is what counting mid-exchange gives).
    upto = best[1] if best else g.n + 1
    span = [max(wb[i:i + 3]) for i in range(20, max(20, upto - 2))]
    low = min(span or [0])
    if low <= -300:
        # From a queen down it is the leader who lost it (the third reading's game three: mated from 9.2 pawns ahead).
        s += 0.8 if low <= -900 else 2.0 if low <= -500 else 1.5
        f["behind_cp"], f["behind_ply"] = -low, 20 + span.index(low) + 1
    if wb[-1] <= -200 and (not best or wb[best[1] - 1] <= -200):
        # Mated from far ahead is the leader's blunder more than the winner's idea: it is worth less the further ahead.
        s += 1.0 if wb[-1] > -900 else 0.4
        f["mates_while_behind_cp"] = -wb[-1]
    checks = sum(1 for e in g.log[-12:] if e["by"] == wn and e["san"][-1] in "+#")
    s += min(0.9, 0.15 * checks)
    f["checks_in_last_six_moves"] = checks
    # The shuffle. Positions seen twice, and the tail in which the loser has a pawn's worth or less beside its King.
    twice = sum(1 for v in (g.rec.get("seen") or {}).values() if v >= 2)
    s -= min(2.0, 0.2 * twice)
    f["positions_twice"] = twice
    tail = 0
    for b in reversed(g.boards):
        if sum(VAL[c.lower()] for c in b if c != "." and (c.isupper() != (wn == 1))) > 100:
            break
        tail += 1
    s -= min(3.0, tail / 8.0)
    f["bare_king_plies"] = tail
    return round(s, 2), f


def why(g, f, champion):
    """What makes the game worth watching, in sentences that are true of the recording."""
    w = []
    wn = g.winner
    side = lambda c: "White" if c == 1 else "Black"
    role = lambda c: ("the challenger " + g.gen) if c == g.chall else ("the " + champion if champion != "Medium" else "plain Medium")
    who = role(wn)
    w.append("%s beats %s as %s, mate on move %d." % (who[0].upper() + who[1:], role(-wn), side(wn), (g.n + 1) // 2))
    if f.get("crown_escapes_check"):
        w.append("Its count on move %d carries the crown out of a check." % ((f["crown_ply"] + 1) // 2))
    elif "crown_ply" in f:
        m = next(m for m in g.marks if m["ply"] == f["crown_ply"])
        w.append("%s, move %d%s." % (m["what"].split(";")[0], (f["crown_ply"] + 1) // 2, ", while it was not ahead" if f.get("crown_not_ahead") else ""))
    if "sacrifice_ply" in f and not f.get("sacrifice_from_ahead"):
        w.append("It gives up %.1f pawns of material on move %d and %s." % (f["sacrifice_cp"] / 100.0, (f["sacrifice_ply"] + 1) // 2,
                 ("mates on the next move" if f["sacrifice_mate_in"] <= 2 else "mates %d moves later" % ((f["sacrifice_mate_in"] + 1) // 2)) if f["sacrifice_mate_in"] <= 16 else "is repaid with interest"))
    if "behind_cp" in f:
        w.append("It was %.1f pawns behind on move %d." % (f["behind_cp"] / 100.0, (f["behind_ply"] + 1) // 2))
    if "mates_while_behind_cp" in f:
        w.append("It mates while %.1f pawns down." % (f["mates_while_behind_cp"] / 100.0))
    if f.get("loser_lost_election"):
        w.append("%s calls an election of its own and loses it." % side(-wn))
    return w


# ---- the scan and the choice ---------------------------------------------------------------------------------------

def recordings(q):
    return sorted(glob.glob(os.path.join(q, "results", "pc-g[0-9][0-9][0-9]-gauntlet-*", "pc-out", "*", "pc-*-s*.json")))


def _scan(path):
    try:
        g = Game(json.load(open(path)), path)
    except (ValueError, KeyError, OSError):
        return None
    s, f = excellence(g)
    return {"id": g.id, "gen": g.gen, "path": path, "score": s, "f": f}


def generations(q):
    rows = json.load(open(os.path.join(q, "parliament", "generations.json")))
    champ, last = {}, None
    for r in rows:
        champ[r["name"]] = ("champion " + last) if last else "Medium"
        if r.get("elected"):
            last = r["name"]
    return rows, champ


def scan(q, fresh=False):
    """Every recording's score. Kept beside the films with the number of files it read, so a second film is not a
    second reading of 600 MB."""
    keep = os.path.join(q, "archive", "parliament", "scan.json")
    files = recordings(q)
    if not fresh and os.path.exists(keep):
        d = json.load(open(keep))
        if d.get("files") == len(files):
            return d["rows"]
    import multiprocessing
    with multiprocessing.get_context("fork").Pool(PROCS) as pool:
        rows = [r for r in pool.map(_scan, files, chunksize=40) if r]
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    json.dump({"files": len(files), "rows": rows}, open(keep, "w"))
    return rows


def choose(q, top=10, fresh=False):
    """The top games, two a generation at most among them so the list is not one afternoon's net, then every
    generation's own best."""
    rows = sorted(scan(q, fresh), key=lambda r: (-r["score"], r["id"]))
    picked, seen = [], {}
    for r in rows:
        if len(picked) >= top:
            break
        if seen.get(r["gen"], 0) >= 2:
            continue
        seen[r["gen"]] = seen.get(r["gen"], 0) + 1
        picked.append(dict(r, top=True))
    ids = {r["id"] for r in picked}
    best = {}
    for r in rows:
        best.setdefault(r["gen"], r)
    for gen in sorted(best):
        r = best[gen]
        if r["id"] in ids:
            next(p for p in picked if p["id"] == r["id"])["best_of_gen"] = True
        else:
            picked.append(dict(r, best_of_gen=True))
    return picked, len(rows)


def select(q, fresh=False):
    picked, scanned = choose(q, fresh=fresh)
    _, champ = generations(q)
    films = {}
    fp = os.path.join(q, "plan", "lineage", "parliament-chess.games.json")
    if os.path.exists(fp):
        try:
            films = {g["id"]: g.get("film") for g in json.load(open(fp)).get("games", [])}
        except ValueError:
            pass
    games = []
    keep = arch(q, "recordings")
    os.makedirs(keep, exist_ok=True)
    for r in picked:
        g = Game(json.load(open(r["path"])), r["path"])
        c = champ.get(g.gen, "Medium")
        # A CHOSEN GAME IS KEPT. results/ is the queue's working store and a purge may take it; the few games the films
        # are made of are copied beside the films, recording and notation, and the file points at the copy.
        mine = os.path.join(keep, g.id + ".json")
        if not os.path.exists(mine):
            shutil.copy(r["path"], mine)
            if os.path.exists(r["path"][:-5] + ".pcn"):
                shutil.copy(r["path"][:-5] + ".pcn", mine[:-5] + ".pcn")
        games.append({"id": g.id, "gen": g.gen, "white": g.name(1, c), "black": g.name(-1, c), "result": g.result, "end": g.end, "plies": g.n,
                      "score": r["score"], "best_of_gen": bool(r.get("best_of_gen")), "top": bool(r.get("top")), "why": why(g, r["f"], c),
                      "san": g.san(), "boards": g.boards, "marks": [{"ply": m["ply"], "what": m["what"]} for m in g.marks],
                      "recording": mine, "film": films.get(g.id) if films.get(g.id) and os.path.exists(films.get(g.id) or "") else None})
    doc = {"at": time.strftime("%Y-%m-%dT%H:%M"), "how": HOW, "scanned": scanned, "games": games}
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp + ".part", "w") as fh:
        json.dump(doc, fh, separators=(",", ":"))
    os.replace(fp + ".part", fp)
    return doc, picked


# ---- drawing: words, plates, pieces, the board ---------------------------------------------------------------------

def T(x, y, s, size=30, fill=INK, anchor="start", weight=400, family=SANS, op=1.0, spacing=0):
    if op <= 0.004 or s is None or s == "":
        return ""
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%.1f" font-weight="%d" fill="%s" fill-opacity="%.3f" text-anchor="%s" xml:space="preserve"%s>%s</text>' % (
        x, y, family, size, weight, fill, clamp(op), anchor, ' letter-spacing="%.1f"' % spacing if spacing else "", esc(s))


def written(x, y, s, size, p, fill=INK, anchor="start", weight=400, family=SANS, op=1.0):
    """Words written on a letter after another; p is the share written (process_film.py's `write`)."""
    if p <= 0 or op <= 0.004:
        return ""
    if p >= 1:
        return T(x, y, s, size, fill, anchor, weight, family, op)
    n = len(s)
    spans = "".join('<tspan fill-opacity="%.3f">%s</tspan>' % (op * clamp(p * (n + 4) - i), esc(ch)) for i, ch in enumerate(s))
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%.1f" font-weight="%d" fill="%s" text-anchor="%s" xml:space="preserve">%s</text>' % (
        x, y, family, size, weight, fill, anchor, spans)


def wrap(s, size, width, k=0.50):
    words, lines, cur = s.split(), [], ""
    room = max(8, int(width / (size * k)))
    for w_ in words:
        if len(cur) + len(w_) + 1 > room and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    return lines + ([cur] if cur else [])


def plate(x, y, w, h, op=1.0, stroke=FAINT, fill=PANEL, r=10):
    """Where words stand: nothing a viewer reads is laid straight on a moving picture."""
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" fill-opacity="%.3f" stroke="%s" stroke-opacity="%.3f" stroke-width="1.5"/>' % (
        x, y, w, h, r, fill, 0.94 * op, stroke, 0.8 * op)


def read_s(words, least=2.2, tail=0.9):
    """How long a caption holds: its words at READ_WPM and a breath."""
    return max(least, len(str(words).split()) * 60.0 / READ_WPM + tail)


LIGHT_SQ, DARK_SQ = "#8e9aae", "#4c586e"
W_FILL, W_LINE, B_FILL, B_LINE = "#f4f1e7", "#15171b", "#1b1e24", "#d6d2c5"
GOLD = YELLOW

# The pieces, each in a 100 by 100 cell, as shapes: a body list of path data, and details drawn in the line colour.
SHAPES = {
    "p": (["M50 18 a13 13 0 1 0 0.01 0 Z", "M36 47 a14 4.5 0 1 0 28 0 a14 4.5 0 1 0 -28 0 Z",
           "M41 49 C41 60 38 70 33 79 L67 79 C62 70 59 60 59 49 Z", "M28 79 h44 a3 3 0 0 1 3 3 v5 h-50 v-5 a3 3 0 0 1 3 -3 Z"], []),
    "r": (["M29 18 h10 v8 h7 v-8 h8 v8 h7 v-8 h10 v19 h-42 Z", "M35 37 h30 l4 42 h-38 Z", "M26 79 h48 a3 3 0 0 1 3 3 v5 h-54 v-5 a3 3 0 0 1 3 -3 Z"],
          ["M33 37 h34"]),
    "n": (["M33 79 C33 64 43 58 46 47 C40 51 33 54 27 52 C22 50 21 45 24 41 L39 25 C41 18 45 15 50 11 L54 19 C66 23 74 37 73 55 C72 65 69 71 69 79 Z",
           "M26 79 h48 a3 3 0 0 1 3 3 v5 h-54 v-5 a3 3 0 0 1 3 -3 Z"],
          ["M43.5 30 a2.4 2.4 0 1 0 0.01 0 Z", "M58 26 C64 34 66 44 64 56"]),
    "b": (["M50 9 a5.5 5.5 0 1 0 0.01 0 Z", "M50 20 C66 33 68 48 57 59 L43 59 C32 48 34 33 50 20 Z", "M35 61 a15 4.5 0 1 0 30 0 a15 4.5 0 1 0 -30 0 Z",
           "M43 63 C44 71 40 75 35 79 L65 79 C60 75 56 71 57 63 Z", "M27 79 h46 a3 3 0 0 1 3 3 v5 h-52 v-5 a3 3 0 0 1 3 -3 Z"],
          ["M54 31 L46 45"]),
    "q": (["M22 34 L33 60 L67 60 L78 34 L65 48 L63 25 L55 46 L50 21 L45 46 L37 25 L35 48 Z", "M22 28 a4 4 0 1 0 0.01 0 Z", "M37 19 a4 4 0 1 0 0.01 0 Z",
           "M50 15 a4 4 0 1 0 0.01 0 Z", "M63 19 a4 4 0 1 0 0.01 0 Z", "M78 28 a4 4 0 1 0 0.01 0 Z",
           "M33 60 C36 68 34 73 30 79 L70 79 C66 73 64 68 67 60 Z", "M26 79 h48 a3 3 0 0 1 3 3 v5 h-54 v-5 a3 3 0 0 1 3 -3 Z"],
          ["M33 60 h34"]),
    "k": (["M47 7 h6 v6 h6 v6 h-6 v8 h-6 v-8 h-6 v-6 h6 Z", "M31 40 C31 29 44 27 50 35 C56 27 69 29 69 40 C69 49 63 55 61 61 L39 61 C37 55 31 49 31 40 Z",
           "M38 61 C39 69 36 74 31 79 L69 79 C64 74 61 69 62 61 Z", "M26 79 h48 a3 3 0 0 1 3 3 v5 h-54 v-5 a3 3 0 0 1 3 -3 Z"],
          ["M39 61 h22", "M50 35 v20"]),
}
CROWN = "M30 3 L35 19 L65 19 L70 3 L59 12 L50 0 L41 12 Z"


def piece(kind, white, x, y, s, crowned=False, pretender=False, op=1.0):
    """A piece in a square of side s whose corner is (x, y). `kind` is what it was born; `crowned` puts the gold crown
    on a piece that was not born a King; `pretender` rings a pawn that was one."""
    fill, line = (W_FILL, W_LINE) if white else (B_FILL, B_LINE)
    body, detail = SHAPES[kind]
    k = s / 100.0
    g = '<g transform="translate(%.2f %.2f) scale(%.4f)"%s>' % (x, y, k, ' opacity="%.3f"' % op if op < 0.999 else "")
    if crowned:
        # The elected wear the crown above what they were born, a little smaller to make room for it.
        g += '<g transform="translate(8 17) scale(0.84)">'
    for d in body:
        g += '<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (d, fill, GOLD if crowned else line, 3.2 if crowned else 2.6)
    for d in detail:
        g += '<path d="%s" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>' % (d, line)
    if crowned:
        g += '</g><path d="%s" fill="%s" stroke="%s" stroke-width="2.4" stroke-linejoin="round"/>' % (CROWN, GOLD, W_LINE)
    if pretender:
        g += '<circle cx="50" cy="31" r="20" fill="none" stroke="%s" stroke-width="2.6" stroke-dasharray="5 4" stroke-opacity="0.9"/>' % GOLD
    return g + "</g>"


class Look:
    """Where a board stands on the frame."""

    def __init__(self, x0=70, y0=128, sq=108):
        self.x0, self.y0, self.sq = x0, y0, sq

    def xy(self, sq):
        return self.x0 + (sq % 8) * self.sq, self.y0 + (7 - sq // 8) * self.sq

    def mid(self, sq):
        x, y = self.xy(sq)
        return x + self.sq / 2.0, y + self.sq / 2.0


def draw_board(L, b, born, pret, last=None, moving=None, lit=(), check=None, coords=True, op=1.0):
    """The board `b`. `last` (from, to) is tinted; `moving` (from, to, p, letter) is a piece on its way, drawn over a
    board that does not yet have it; `lit` is [(square, colour, strength)]."""
    s = L.sq
    o = ['<g%s>' % (' opacity="%.3f"' % op if op < 0.999 else "")]
    o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#0a0b0d" stroke="%s" stroke-width="2"/>' % (L.x0 - 6, L.y0 - 6, 8 * s + 12, 8 * s + 12, FAINT))
    tint = {}
    if last:
        tint[last[0]], tint[last[1]] = (YELLOW, 0.30), (YELLOW, 0.42)
    if check is not None:
        tint[check] = (RED, 0.55)
    for sq, col, k in lit:
        tint[sq] = (col, k)
    for sq in range(64):
        x, y = L.xy(sq)
        base = DARK_SQ if (sq // 8 + sq % 8) % 2 == 0 else LIGHT_SQ
        if sq in tint:
            base = mix(base, tint[sq][0], tint[sq][1])
        o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x, y, s, s, base))
    if coords:
        for i in range(8):
            o.append(T(L.x0 + i * s + s / 2.0, L.y0 + 8 * s + 34, "abcdefgh"[i], 22, DIM, "middle", 500, MONO))
            o.append(T(L.x0 - 26, L.y0 + (7 - i) * s + s / 2.0 + 8, str(i + 1), 22, DIM, "middle", 500, MONO))
    hide = moving[0] if moving else None
    for sq in range(64):
        c = b[at(sq)]
        if c == "." or sq == hide:
            continue
        x, y = L.xy(sq)
        white = c.isupper()
        if c.lower() == "k":
            kind = born[1 if white else -1]
            o.append(piece(kind, white, x, y, s, crowned=kind != "k"))
        else:
            o.append(piece(c.lower(), white, x, y, s, pretender=sq in pret and c.lower() == "p"))
    if moving:
        f, t, p, c = moving
        (x0, y0), (x1, y1) = L.xy(f), L.xy(t)
        white = c.isupper()
        kind = born[1 if white else -1] if c.lower() == "k" else c.lower()
        o.append(piece(kind, white, lerp(x0, x1, p), lerp(y0, y1, p), s, crowned=c.lower() == "k" and kind != "k", pretender=f in pret and c.lower() == "p"))
    o.append("</g>")
    return "".join(o)


def ring(L, sq, col, p=1.0, width=7, dash=False):
    if p <= 0:
        return ""
    x, y = L.mid(sq)
    r = L.sq * (0.47 + 0.10 * (1 - clamp(p)))
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%d" stroke-opacity="%.3f"%s/>' % (
        x, y, r, col, width, clamp(p), ' stroke-dasharray="10 8"' if dash else "")


def vote_line(L, a, b_, col, p, width):
    """A voter's line to the one it backs, drawn from the voter outward."""
    if p <= 0:
        return ""
    (x0, y0), (x1, y1) = L.mid(a), L.mid(b_)
    d = math.hypot(x1 - x0, y1 - y0) or 1.0
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    x0, y0, x1, y1 = x0 + ux * 26, y0 + uy * 26, x1 - ux * 40, y1 - uy * 40
    xe, ye = lerp(x0, x1, p), lerp(y0, y1, p)
    s = '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-opacity="0.92"/>' % (x0, y0, xe, ye, col, width)
    s += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x0, y0, width * 0.9 + 2, col)
    if p >= 1:
        s += '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % (x1 + ux * 16, y1 + uy * 16, x1 - uy * 9, y1 + ux * 9, x1 + uy * 9, y1 - ux * 9, col)
    return s


def attacked(b, sq, by_white):
    """Is the square attacked by that side on this board? Only used to say a King stood in check before a count."""
    f0, r0 = sq % 8, sq // 8

    def pc(f, r):
        return b[at(r * 8 + f)] if 0 <= f < 8 and 0 <= r < 8 else None
    me = (lambda c: c.isupper()) if by_white else (lambda c: c.islower())
    for df, dr in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
        c = pc(f0 + df, r0 + dr)
        if c and c != "." and me(c) and c.lower() == "n":
            return True
    for df in (-1, 1):
        c = pc(f0 + df, r0 + (-1 if by_white else 1))
        if c and c != "." and me(c) and c.lower() == "p":
            return True
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            c = pc(f0 + df, r0 + dr)
            if (df or dr) and c and c != "." and me(c) and c.lower() == "k":
                return True
    for df, dr, kinds in ((1, 0, "rq"), (-1, 0, "rq"), (0, 1, "rq"), (0, -1, "rq"), (1, 1, "bq"), (1, -1, "bq"), (-1, 1, "bq"), (-1, -1, "bq")):
        f, r = f0 + df, r0 + dr
        while 0 <= f < 8 and 0 <= r < 8:
            c = pc(f, r)
            if c != ".":
                if me(c) and c.lower() in kinds:
                    return True
                break
            f, r = f + df, r + dr
    return False


def king_sq(b, white):
    i = b.find("K" if white else "k")
    return None if i < 0 else (7 - i // 8) * 8 + i % 8


# ---- the voice: who says what, how long it takes, and a move said in full --------------------------------------------

CALL_GAP = 0.25      # the quiet after a line before the next move
CARD_LEAD = 0.6      # a card's words begin this long after it does


class Voices:
    """The film's three voices and how long each line takes them. Not cast, the film is silent and every length is
    what it was before the voice: a still, a film for a page, a film made where the narrator is not set up."""

    def __init__(self):
        self.roles, self.secs, self.asked = {}, {}, set()

    @property
    def on(self):
        return bool(self.roles)

    def cast(self, name):
        n, w, b = film.voices(name, 3)
        self.roles = {"narrator": n, 1: w, -1: b}

    def need(self, role, words):
        """Seconds to say it: measured once it has been spoken, estimated (and asked for) until then; 0 when silent."""
        if not self.on or not words:
            return 0.0
        key = (self.roles[role], words)
        if key in self.secs:
            return self.secs[key]
        self.asked.add(key)
        return len(words.split()) * 60.0 / READ_WPM + 0.3

    def measure(self, scratch):
        ask = sorted(self.asked)
        if ask:
            got = film.spoken_seconds([{"id": str(i), "voice": v, "text": w} for i, (v, w) in enumerate(ask)], scratch)
            for i, key in enumerate(ask):
                self.secs[key] = got[str(i)]
        self.asked = set()


VOICES = Voices()


def cast(home, name):
    """A film for output/ is spoken: the narrator ready, and the film's three voices from the rotation."""
    film.voice_ready()
    VOICES.cast(name)
    os.makedirs(home, exist_ok=True)


def laid_out(build, home):
    """build() once to learn every line it will say, speak and measure them, build() again: every length then fits."""
    got = build()
    if VOICES.on and VOICES.asked:
        VOICES.measure(os.path.join(home, "voice"))
        got = build()
    return got


def speak(parts, film_p, out_p, home):
    """The film for output/ with its voice: every part's lines at their seconds in the joined film (a part as long as
    its file), recorded in the archive as narration.wav and narration.json. Not cast, a plain copy, as before."""
    if not VOICES.on:
        shutil.copy(film_p, out_p)
        return None
    lines, t = [], 0.0
    for path, F in parts:
        lines += F.spoken(t)
        t += seconds(path) or F.length
    return film.voiced(film_p, out_p, os.path.basename(home), lines=lines, keep=os.path.join(home, "narration"))


def call(g, k):
    """Ply k as a caller says it, in full. "Twelve. White, Knight g1 to f3, takes the Bishop, check." A crowned piece
    is named by what it was born ("the crowned Bishop"), a dethroned King as what it is now; a Writ by its candidate."""
    e, before = g.log[k - 1], g.boards[k - 1]
    side = "White" if e["by"] == 1 else "Black"
    num = "%d. " % ((k + 1) // 2) if e["by"] == 1 else ""
    san = e["san"]
    if e["writ"]:
        return "%s%s files a Writ for the %s %s." % (num, side, sq_name(e["to"]), NAMES[before[at(e["to"])].lower()])
    if san.startswith("O-O-O"):
        body = "castles queen side"
    elif san.startswith("O-O"):
        body = "castles king side"
    else:
        p = before[at(e["from"])].lower()
        born = g.born[k - 1][e["by"]]
        who = ("the crowned %s" % NAMES[born]) if p == "k" and born != "k" else "the dethroned King" if e["from"] in g.pret[k - 1] else NAMES[p]
        body = "%s %s to %s" % (who, sq_name(e["from"]), sq_name(e["to"]))
        took = before[at(e["to"])]
        if took != ".":
            body += ", takes the %s" % NAMES[took.lower()]
        elif p == "p" and e["from"] % 8 != e["to"] % 8:
            body += ", takes the pawn en passant"
        if len(e["uci"]) > 4:
            body += ", and promotes to a %s" % NAMES[e["uci"][4].lower()]
    tail = ", checkmate." if san.endswith("#") else ", check." if san.endswith("+") else "."
    return "%s%s, %s%s" % (num, side, body, tail)


def plain(s):
    """A card's words as a person reads them: the dots between fields a stop, "v" said "versus", capitals not shouted."""
    s = re.sub(r"\s*\u00b7\s*", ". ", s).replace(" v ", " versus ")
    return s.lower() if s.upper() == s else s


def voiced_card(dur, draw, words, lead=CARD_LEAD):
    """A card read aloud holds until its words are said, and a breath. Silent, it is as long as it was."""
    draw.said = words
    return (max(dur, lead + VOICES.need("narrator", words) + 1.0) if VOICES.on else dur), draw


# ---- a game as a film: the beats, the panel, the frame -------------------------------------------------------------

PACES = {
    # a quiet move, an opening move, a move the film runs through, the mate held, and whether captions are read out
    "montage": {"move": MOVE_S, "open": 0.42, "run": 0.30, "mate": 3.4, "end": 3.6, "read": 1.0},
    "reel": {"move": 0.58, "open": 0.34, "run": 0.24, "mate": 2.8, "end": 3.0, "read": 0.85},
    "trailer": {"move": 0.46, "open": 0.3, "run": 0.2, "mate": 1.6, "end": 1.9, "read": 0.55},
}
VOTES = {"p": 1, "n": 2, "b": 2, "r": 3, "q": 0, "k": 0}


class Show:
    """A game laid out in time. `beats` is the whole of it: (t0, t1, kind, ply). A frame is a beat and how far into it."""

    def __init__(self, g, champion, feats=None, reasons=None, pace="montage", label="", first=1, row=None, last=None, tail=None, end=True, counts=True):
        self.g, self.champion, self.f, self.why, self.label, self.row = g, champion, feats or {}, reasons or [], label, row
        self.P = PACES[pace]
        self.pace = pace
        self.names = {1: g.name(1, champion), -1: g.name(-1, champion)}
        self.title = "%s v %s" % (self.names[1], self.names[-1])
        self.caps = {}
        side = lambda c: "White" if c == 1 else "Black"
        for m in g.marks:
            self.caps[m["ply"]] = m["what"]
        wn = g.winner
        if "sacrifice_ply" in self.f and not self.f.get("sacrifice_from_ahead") and self.f["sacrifice_ply"] not in self.caps:
            self.caps[self.f["sacrifice_ply"]] = "%s lets %.1f pawns of material go" % (side(wn), self.f["sacrifice_cp"] / 100.0)
        if "behind_ply" in self.f and self.f["behind_ply"] not in self.caps and wn:
            self.caps[self.f["behind_ply"]] = "%s is %.1f pawns behind here" % (side(wn), self.f["behind_cp"] / 100.0)
        if g.n and g.end == "checkmate":
            self.caps[g.n] = "Checkmate: %s wins on move %d" % (self.names[wn], (g.n + 1) // 2)
        self.counts = {m["ply"]: m for m in g.marks if m["kind"] == "count"} if counts else {}
        self.quiet = not counts
        self.calls_all = pace != "trailer"       # the trailer calls only the moves it names
        # What the film runs through: a long game's plies far from anything named.
        keys = sorted(set(self.caps) | set(range(max(1, g.n - 15), g.n + 1)))
        self.run = set()
        if g.n > 70:
            for k in range(13, g.n + 1):
                if min(abs(k - x) for x in keys) > 7:
                    self.run.add(k)
        if tail:
            first = max(1, g.n - tail + 1)
        first = first or 1
        last = min(g.n, last or g.n)
        self.first = first
        self.beats, t = [], 0.0
        for k in range(first, last + 1):
            e = g.log[k - 1]
            d = self.P["open"] if k <= 10 and first == 1 else self.P["run"] if k in self.run else self.P["move"]
            if k in self.caps and k not in self.counts and not (self.quiet and k != g.n):
                d = max(d, read_s(self.caps[k]) * self.P["read"])
            if k in self.counts:
                d = max(d, 1.0)
            if k == g.n:
                d = max(d, self.P["mate"])
            d = max(d, sum(VOICES.need(role, words) + CALL_GAP for role, words in self.lines(k)))
            self.beats.append((t, t + d, "move", k))
            t += d
            if k in self.counts:
                c = e["count"]
                ct = self.count_times(c, self.caps[k])
                d = max(ct[-1], (ct[2] + VOICES.need("narrator", self.caps[k]) + 0.4) if VOICES.on else 0.0)
                self.beats.append((t, t + d, "count", k))
                t += d
        if end and last == g.n:
            self.beats.append((t, t + self.P["end"], "end", g.n))
            t += self.P["end"]
        self.length = t

    def lines(self, k):
        """What is said over ply k's move, in order: [(role, words)]. The side's call (every move, or in the trailer the
        named ones), then the narrator's caption if the move shows one -- a Writ's caption is its call already."""
        if not VOICES.on:
            return []
        e, out = self.g.log[k - 1], []
        if self.calls_all or k in self.caps or k == self.g.n:
            out.append((e["by"], call(self.g, k)))
        if k in self.caps and k not in self.counts and not (self.quiet and k != self.g.n) and not e["writ"]:
            out.append(("narrator", self.caps[k]))
        return out

    def spoken(self, t):
        """Every line said over the game, at its second from `t`: calls and captions on their moves, a count's verdict as
        the board turns."""
        out = []
        for b0, _, kind, k in self.beats:
            if kind == "move":
                at_ = t + b0 + 0.05
                for role, words in self.lines(k):
                    out.append({"at": round(at_, 3), "voice": VOICES.roles[role], "text": words})
                    at_ += VOICES.need(role, words) + CALL_GAP
            elif kind == "count" and VOICES.on:
                flip = self.count_times(self.g.log[k - 1]["count"], self.caps[k])[2]
                out.append({"at": round(t + b0 + flip, 3), "voice": VOICES.roles["narrator"], "text": self.caps[k]})
        return out

    def count_times(self, c, words):
        """A count's own clock: when the lines begin, when the tally shows, when the board turns, when it ends."""
        nv = len(c.get("voters") or {})
        fast = self.P["read"]
        if not nv:
            return 0.5, 0.5, 0.9, 0.9 + read_s(words) * fast
        step = min(0.42, 2.6 / nv) * (0.6 + 0.4 * fast)
        tally = 0.7 + step * nv + 0.25
        flip = tally + 1.3 * fast
        return 0.7, tally, flip, flip + read_s(words) * fast

    def beat(self, u):
        lo, hi = 0, len(self.beats) - 1
        while lo < hi:
            m = (lo + hi) // 2
            if u < self.beats[m][1]:
                hi = m
            else:
                lo = m + 1
        return self.beats[lo]

    def frame(self, u):
        g, L = self.g, Look()
        t0, t1, kind, k = self.beat(u)
        e = g.log[k - 1] if k >= 1 else None
        v = u - t0
        vq = math.floor(v * 12 + 1e-6) / 12.0      # words arrive at twelve steps a second: half the panels to draw
        cap, cap_p, tally = None, 1.0, None
        prev = g.log[k - 2] if k >= 2 else None
        last_prev = (prev["from"], prev["to"]) if prev and not prev["writ"] else None
        checked = lambda b, white: king_sq(b, white) if e and e["san"][-1] in "+#" else None
        if kind == "move":
            cap = self.caps.get(k) if k not in self.counts and not (self.quiet and k != g.n) else None
            cap_p = vq / 0.5
            if e["writ"]:
                brd = draw_board(L, g.boards[k], g.born[k], g.pret[k], last=last_prev)
                brd += ring(L, e["to"], GOLD, out(v / 0.45))
                done = k
            else:
                p = 1.0 if (k in self.run or (k <= 10 and self.first == 1 and self.pace != "montage")) else smooth(v / SLIDE_S)
                if p < 1:
                    brd = draw_board(L, g.boards[k - 1], g.born[k - 1], g.pret[k - 1], last=last_prev,
                                     moving=(e["from"], e["to"], p, g.boards[k - 1][at(e["from"])]))
                    done = k - 1
                else:
                    shown = g.pre.get(k, g.boards[k]) if k in self.counts else g.boards[k]
                    born = g.born[k - 1] if k in self.counts else g.born[k]
                    brd = draw_board(L, shown, born, g.pret[k], last=(e["from"], e["to"]),
                                     check=None if k in self.counts else checked(shown, e["by"] != 1))
                    done = k
                    if k in self.counts:       # the Writ still stands: its candidate keeps its ring through the campaign move
                        brd += ring(L, self.counts[k]["ply"] and e["count"]["candSq"], GOLD)
        elif kind == "count":
            c = e["count"]
            words = self.caps[k]
            a, tl, fl, _ = self.count_times(c, words)
            voters = sorted((c.get("voters") or {}).items(), key=lambda kv: (kv[1] == "X", int(kv[0])))
            pre = g.pre[k]
            done = k
            if v < fl:
                bad = c["outcome"] == "failed"
                brd = draw_board(L, pre, g.born[k - 1], g.pret[k], last=None if e["writ"] else (e["from"], e["to"]))
                brd += ring(L, c["candSq"], RED if bad else GOLD, out(v / 0.4))
                if not bad:
                    brd += ring(L, c["kingSq"], BLUE, out((v - 0.15) / 0.4))
                step = (tl - 0.25 - a) / max(1, len(voters))
                for i, (sq, how) in enumerate(voters):
                    p = out((v - a - i * step) / max(0.2, step * 0.9))
                    sq = int(sq)
                    wt = 4 + 2.5 * VOTES.get(pre[at(sq)].lower(), 1)
                    if how == "X":
                        brd += ring(L, sq, DIM, p, width=4, dash=True)
                    else:
                        brd += vote_line(L, sq, c["candSq"] if how == "C" else c["kingSq"], GOLD if how == "C" else BLUE, p, wt)
            else:
                brd = draw_board(L, g.boards[k], g.born[k], g.pret[k], last=None)
                if c["outcome"] in ("coronation", "contested", "swap"):
                    ks = king_sq(g.boards[k], c["color"] == 1)
                    if ks is not None:
                        brd += ring(L, ks, GOLD) + ring(L, ks, GOLD, clamp(1 - (v - fl) / 0.7), width=12)
                else:
                    # The candidate that did not get the crown keeps a ring while the words say why.
                    brd += ring(L, c["candSq"], RED if c["outcome"] in ("failed", "void") else DIM, dash=c["outcome"] == "defeat")
            tally = (c, clamp((vq - tl) / 0.5) if c.get("voters") else 0.0, clamp((vq - fl) / 0.4) if c.get("voters") else clamp((vq - a) / 0.4), words)
        else:
            brd = draw_board(L, g.boards[g.n], g.born[g.n], g.pret[g.n], last=(e["from"], e["to"]) if e and not e["writ"] else None,
                             check=checked(g.boards[g.n], e["by"] != 1) if e else None)
            done = g.n
            # The result stands on the caption plate: a plate over the board would cover the mate it is the result of.
            wn = g.winner
            big = {"1-0": "1 – 0", "0-1": "0 – 1"}.get(g.result, "½ – ½")
            line = ("%s wins by checkmate on move %d" % (self.names[wn], (g.n + 1) // 2)) if wn and g.end == "checkmate" else "drawn: %s" % g.end
            return brd, self.panel(done, None, 1.0, None, result=(big, line, out(vq / 0.5)))
        return brd, self.panel(done, cap, cap_p, tally, running=kind == "move" and k in self.run)

    def panel(self, k, cap, cap_p, tally, running=False, result=None):
        g = self.g
        x, w = 1010, 850
        o = []
        # the header: what film, which game
        o.append(T(70, 62, "PARLIAMENT CHESS", 20, DIM, weight=700, spacing=5))
        o.append(T(70, 100, self.title, 40, INK, weight=600, family=SERIF))
        o.append(T(x + w, 62, self.label, 20, DIM, "end", 700, spacing=3))
        o.append(T(x + w, 100, "gauntlet of %s  ·  %s" % (g.gen, (g.rec.get("created") or "")[:10]), 24, DIM, "end"))
        # the players, Black above as it sits on the board
        o.append(plate(x, 128, w, 132))
        mover = 0 if k >= g.n else (1 if k % 2 == 0 else -1)
        for i, c in enumerate((-1, 1)):
            y = 172 + i * 56
            chall = c == g.chall
            o.append('<circle cx="%d" cy="%d" r="15" fill="%s" stroke="%s" stroke-width="2.5"/>' % (x + 38, y - 10, W_FILL if c == 1 else B_FILL, W_LINE if c == 1 else B_LINE))
            o.append(T(x + 70, y, self.names[c], 34, INK, weight=600))
            o.append(T(x + 70 + 20 * len(self.names[c]) + 24, y, "the challenger, a new net" if chall else ("the champion" if "champion" in self.names[c] else "the hand evaluation, no net"), 23, BLUE if chall else GREEN))
            if mover == c:
                o.append('<path d="M%d %d l-16 -10 v20 Z" fill="%s"/>' % (x + w - 24, y - 10, YELLOW))
                o.append(T(x + w - 50, y - 2, "to move", 20, YELLOW, "end", 600))
        # the material, from White's side, the whole game faint and the part played bright
        o.append(plate(x, 276, w, 150))
        o.append(T(x + 22, 306, "MATERIAL, WHITE LESS BLACK, IN PAWNS", 16, DIM, weight=700, spacing=2.5))
        gx, gy, gw, gh = x + 22, 320, w - 150, 92
        yy = lambda m: gy + gh / 2.0 - clamp(m / 100.0, -12, 12) / 12.0 * (gh / 2.0)
        xx = lambda i: gx + gw * i / float(max(1, g.n))
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1.5"/>' % (gx, gy + gh / 2.0, gx + gw, gy + gh / 2.0, FAINT))
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.5" stroke-linejoin="round"/>' % (" ".join("%.1f,%.1f" % (xx(i), yy(g.mat[i])) for i in range(k + 1)), INK))
        o.append('<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (xx(k), yy(g.mat[k]), YELLOW))
        m = g.mat[k] / 100.0
        o.append(T(x + w - 22, 372, ("%+.1f" % m) if m else "level", 38, YELLOW if m else INK, "end", 600, MONO))
        o.append(T(x + w - 22, 402, "White ahead" if m > 0 else "Black ahead" if m < 0 else "", 18, DIM, "end"))
        # the moves, or the count
        o.append(plate(x, 442, w, 346))
        if tally:
            o.append(self.tally(tally, x, 442, w))
        else:
            o.append(T(x + 22, 474, "MOVES%s" % ("   ·   THE FILM RUNS ON" if running else ""), 16, YELLOW if running else DIM, weight=700, spacing=2.5))
            mv = (k + 1) // 2
            rows = range(max(1, mv - 7), max(1, mv - 7) + 8)
            for r, n in enumerate(rows):
                y = 514 + r * 36
                if 2 * n - 1 > k:
                    break
                o.append(T(x + 74, y, "%d." % n, 25, DIM, "end", 400, MONO))
                for j in (0, 1):
                    ply = 2 * n - 1 + j
                    if ply > k:
                        continue
                    san = g.log[ply - 1]["san"]
                    san = "Writ " + san[2:] if san.startswith("W@") else san
                    cur = ply == k
                    cx = x + 100 + j * 230
                    if cur:
                        o.append('<rect x="%d" y="%d" width="%d" height="34" rx="6" fill="%s" fill-opacity="0.16"/>' % (cx - 10, y - 26, 26 + 15.2 * len(san), YELLOW))
                    o.append(T(cx, y, san, 25, YELLOW if cur else INK, weight=600 if cur else 400, family=MONO))
                    if ply in self.counts:
                        o.append('<path d="%s" transform="translate(%.1f %.1f) scale(0.5)" fill="%s"/>' % (CROWN, cx + 15.2 * len(san) - 6, y - 21, GOLD))
            o.append(T(x + w - 22, 474, "move %d of %d" % ((k + 1) // 2, (g.n + 1) // 2), 18, DIM, "end", 500, MONO))
            # the events of the game, a tick each along a line: where the film is among them
            ex, ew = x + 560, w - 600
            o.append('<line x1="%d" y1="760" x2="%d" y2="760" stroke="%s" stroke-width="2"/>' % (ex, ex + ew, FAINT))
            for ply in sorted(self.caps):
                px = ex + ew * ply / float(max(1, g.n))
                o.append('<line x1="%.1f" y1="750" x2="%.1f" y2="770" stroke="%s" stroke-width="3"/>' % (px, px, YELLOW if ply <= k else DIM))
            o.append('<circle cx="%.1f" cy="760" r="6" fill="%s"/>' % (ex + ew * k / float(max(1, g.n)), INK))
        # the caption: what just happened, or why this game is in the film
        o.append(plate(x, 804, w, 188, stroke=YELLOW if (cap or tally or result) else FAINT))
        words = tally[3] if tally else cap
        if result:
            big, line, p = result
            o.append(T(x + 150, 930, big, 96, YELLOW, "middle", 600, SERIF, p))
            for i, ln in enumerate(wrap(line, 32, w - 340, 0.5)[:3]):
                o.append(T(x + 300, 890 + i * 44, ln, 32, INK, weight=500, op=p))
        elif words:
            p = tally[2] if tally else cap_p
            lines = wrap(words, 36, w - 50, 0.47)
            for i, ln in enumerate(lines[:4]):
                o.append(written(x + 26, 858 + i * 46 - (len(lines) > 3) * 14, ln, 36, clamp(p * 1.5 - i * 0.4), INK, family=SERIF))
        elif self.why:
            o.append(T(x + 26, 838, "WHY THIS GAME", 16, DIM, weight=700, spacing=2.5))
            lines = []
            for s_ in self.why:
                more = wrap(s_, 25, w - 50, 0.5)
                if len(lines) + len(more) > 4:       # whole sentences only: a reason is never cut in half
                    break
                lines += more
            for i, ln in enumerate(lines):
                o.append(T(x + 26, 876 + i * 34, ln, 25, DIM, family=SERIF))
        return "".join(o)

    def tally(self, tl, x, y, w):
        c, p, q, _ = tl
        side = "White" if c["color"] == 1 else "Black"
        o = [T(x + 22, y + 32, "THE COUNT  ·  %s'S ELECTION, MOVE %d" % (side.upper(), c.get("full", 0)), 16, YELLOW, weight=700, spacing=2.5)]
        cand = NAMES[TYPES.get(c.get("candType", 1), "p")]
        o.append(T(x + 22, y + 84, "The %s %s stands against the King on %s." % (sq_name(c["candSq"]), cand, sq_name(c["kingSq"])), 28, INK, family=SERIF))
        if not c.get("voters"):
            o.append(T(x + 22, y + 150, "No vote is taken.", 30, RED, weight=600, op=q))
            o.append(T(x + 22, y + 196, c.get("reason", ""), 26, DIM, op=q))
            return "".join(o)
        o.append(T(x + 360, y + 134, "candidate", 20, GOLD, "middle", 700))
        o.append(T(x + 560, y + 134, "King", 20, BLUE, "middle", 700))
        rows = [("Commons", c["commons"], "a pawn, one vote", c.get("popularWinner")), ("College", c["college"], "Knight 2, Bishop 2, Rook 3", c.get("collegeWinner"))]
        for i, (nm, (a, b), note, won) in enumerate(rows):
            yy = y + 184 + i * 58
            o.append(T(x + 22, yy, nm, 32, INK, weight=600, op=p))
            o.append(T(x + 360, yy, str(a), 40, GOLD, "middle", 700, MONO, p))
            o.append(T(x + 460, yy, "–", 34, DIM, "middle", op=p))
            o.append(T(x + 560, yy, str(b), 40, BLUE, "middle", 700, MONO, p))
            o.append(T(x + 622, yy - 14, note, 16, DIM, op=p))
            o.append(T(x + 622, yy + 8, "backs the %s" % ("candidate" if won == "candidate" else "King"), 19, GOLD if won == "candidate" else BLUE, weight=600, op=p))
        a, b = c["college"]
        if a == b:
            o.append(T(x + 22, y + 290, "A tied College: %s." % ("the Queen, as Speaker, breaks it for the candidate" if c.get("collegeWinner") == "candidate" else "a tie backs the King"), 23, DIM, family=SERIF, op=p))
        nx = sum(1 for v in c["voters"].values() if v == "X")
        if nx:
            o.append(T(x + 22, y + 322, "%d piece%s under attack abstain%s (the dashed rings)." % (nx, "" if nx == 1 else "s", "s" if nx == 1 else ""), 21, DIM, family=SERIF, op=p))
        return "".join(o)


BOARD_BOX = (20, 110, 930, 930)     # the part of the frame a game's board, its letters and its rings can touch


def _ground(fade):
    grid = "".join('<line x1="%d" y1="0" x2="%d" y2="%d" stroke="#ffffff" stroke-opacity="0.022"/>' % (x, x, H) for x in range(0, W, 120))
    grid += "".join('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="#ffffff" stroke-opacity="0.022"/>' % (y, W, y) for y in range(0, H, 120))
    f = '<rect width="%d" height="%d" fill="%s" fill-opacity="%.3f"/>' % (W, H, BG, fade) if fade > 0.004 else ""
    return '<rect width="%d" height="%d" fill="%s"/>%s' % (W, H, BG, grid), f


def svg_page(body, fade=0.0):
    """A frame: the ground, a faint plane, the body, and a fade to the ground at a segment's ends."""
    g, f = _ground(fade)
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s%s%s</svg>' % (W, H, W, H, g, body, f)


def svg_board(body, fade=0.0):
    """The board's part of a frame alone, on the same ground: a move changes only this, and it is under half the
    picture, so a game's frames are drawn as two layers and FFmpeg lays one on the other."""
    g, f = _ground(fade)
    x, y, w, h = BOARD_BOX
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%d %d %d %d">%s%s%s</svg>' % (w, h, x, y, w, h, g, body, f)


# ---- cards: the opening, how to read, a game's title, a generation's verdict, the close ----------------------------

def heading(small, big, sub="", p=1.0, y=250):
    o = T(110, y - 110, small, 22, DIM, weight=700, spacing=6, op=clamp(p * 3))
    o += written(110, y, big, 96, clamp(p * 2.2), INK, weight=600, family=SERIF)
    if sub:
        o += T(110, y + 66, sub, 34, DIM, op=clamp(p * 2.2 - 0.9))
    return o


def card_lines(lines, x, y, size, v, width, gap=1.45, fill=INK, family=SERIF, start=0.6, each=None):
    """Sentences that arrive one after another, each when the one before has been read."""
    o, t, yy = "", start, y
    for s_ in lines:
        wl = wrap(s_, size, width, 0.47)
        for i, ln in enumerate(wl):
            o += written(x, yy, ln, size, clamp((v - t) / 0.5 - i * 0.35), fill, family=family)
            yy += size * gap
        yy += size * 0.35
        t += each if each is not None else max(0.9, len(s_.split()) * 60.0 / READ_WPM * 0.75)
    return o


def lines_s(lines, start=0.6, tail=1.6, each=None):
    return start + sum((each if each is not None else max(0.9, len(s_.split()) * 60.0 / READ_WPM * 0.75)) for s_ in lines) + tail


def gen_timeline(rows, cur, x, y, w, h, upto=None):
    """Every generation's score against the champion of its day, one mark each: green and filled when elected, the one
    this card is about ringed. The step line is the champion: it rises only at an election."""
    o = [plate(x, y, w, h)]
    o.append(T(x + 22, y + 32, "EVERY GENERATION'S SCORE AGAINST THE CHAMPION OF ITS DAY, OVER ITS GAUNTLET", 16, DIM, weight=700, spacing=2.5))
    gx, gy, gw, gh = x + 90, y + 56, w - 130, h - 108
    lo, hi = 0.25, 0.70
    yy = lambda v: gy + gh - (clamp(v, lo, hi) - lo) / (hi - lo) * gh
    xx = lambda i: gx + gw * (i + 0.5) / float(len(rows))
    for v in (0.3, 0.4, 0.5, 0.6, 0.7):
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="%s"/>' % (gx, yy(v), gx + gw, yy(v), FAINT if v != 0.5 else DIM, "1" if v != 0.5 else "2"))
        o.append(T(gx - 14, yy(v) + 7, "%.1f" % v, 19, DIM, "end", family=MONO))
    o.append(T(x + w - 22, y + 32, "0.5 IS LEVEL WITH THE CHAMPION  ·  GREEN: ELECTED", 16, DIM, "end", 700, spacing=2.5))
    for i, r in enumerate(rows):
        if upto is not None and i > upto:
            break
        if r.get("score") is None:  # a net refused unchanged was never played: a mark on the floor, no score drawn
            o.append(T(xx(i), gy + gh - 4, "×", 22, DIM, "middle", family=MONO))
            continue
        px, py = xx(i), yy(r["score"])
        se = r.get("se") or 0
        col = GREEN if r.get("elected") else INK
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" stroke-opacity="0.55"/>' % (px, yy(r["score"] - se), px, yy(r["score"] + se), col))
        o.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (px, py, 9 if r.get("elected") else 6, col))
        if r["name"] == cur:
            o.append('<circle cx="%.1f" cy="%.1f" r="17" fill="none" stroke="%s" stroke-width="4"/>' % (px, py, YELLOW))
        if r.get("elected") or r["name"] == cur or i % 5 == 0:
            o.append(T(px, gy + gh + 30, r["name"], 18, YELLOW if r["name"] == cur else GREEN if r.get("elected") else DIM, "middle", 600 if r["name"] == cur else 400, MONO))
    return "".join(o)


def verdict_card(rows, champ, name):
    r = next(x for x in rows if x["name"] == name)
    pol, lane = r.get("politics") or {}, r.get("laneSeconds") or {}
    ok = bool(r.get("elected"))
    verdict = "ELECTED" if ok else "NOT ELECTED"
    said = ["%s over %d games against %s." % ("Score %.3f, give or take %.3f," % (r["score"], r.get("se") or 0), r["games"], champ.get(name, "Medium")),
            "%d Writs filed in the gauntlet, %d crowns moved, %d Kings crowned, %d promotions." % (pol.get("writs", 0), pol.get("crownMoves", 0), pol.get("coronations", 0), pol.get("promotions", 0)),
            "%s labelled positions; lane time: label %.0f min, train %.1f, gauntlet %.0f; %.0f minutes on the wall, %d machines." % (
                format(r.get("labels") or 0, ","), lane.get("label", 0) / 60.0, lane.get("train", 0) / 60.0, lane.get("gauntlet", 0) / 60.0, (r.get("wallSeconds") or 0) / 60.0, len(r.get("hosts") or []))]
    dur = lines_s(said, start=1.4, tail=1.8, each=2.0)

    def draw(v):
        o = T(110, 96, "PARLIAMENT CHESS  ·  A GENERATION'S VERDICT", 22, DIM, weight=700, spacing=6)
        o += written(104, 292, name, 190, clamp(v / 0.5), INK, weight=600, family=SERIF)
        p = out((v - 0.7) / 0.5)
        o += '<rect x="110" y="376" width="%d" height="64" rx="8" fill="%s" fill-opacity="%.3f"/>' % (300 if ok else 400, GREEN if ok else FAINT, p)
        o += T(132, 422, verdict, 40, BG if ok else INK, weight=700, spacing=3, op=p)
        o += T(110, 484, r.get("why", ""), 30, GREEN if ok else DIM, family=SERIF, op=out((v - 1.0) / 0.5))
        o += T(110, 526, "decided %s UTC" % (r.get("decided") or "")[:16].replace("T", " "), 22, DIM, family=MONO, op=out((v - 1.0) / 0.5))
        # z against the bar, on a line
        zx, zy, zw = 760, 262, 1040
        q = out((v - 1.2) / 0.6)
        zz = lambda z: zx + zw * (clamp(z, -4.5, 4.5) + 4.5) / 9.0
        o += '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="3" stroke-opacity="%.3f"/>' % (zx, zy, zx + zw, zy, DIM, q)
        for z in range(-4, 5):
            o += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="2" stroke-opacity="%.3f"/>' % (zz(z), zy - 8, zz(z), zy + 8, DIM, q)
            o += T(zz(z), zy + 40, "%+d" % z if z else "0", 20, DIM, "middle", family=MONO, op=q)
        bar = r.get("bar", 2)
        o += '<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="5" stroke-opacity="%.3f"/>' % (zz(bar), zy - 46, zz(bar), zy + 14, YELLOW, q)
        o += T(zz(bar), zy - 58, "the bar, z %g" % bar, 22, YELLOW, "middle", 600, op=q)
        zp = lerp(0, r["z"], smooth((v - 1.5) / 0.9))
        o += '<circle cx="%.1f" cy="%d" r="15" fill="%s" fill-opacity="%.3f"/>' % (zz(zp), zy, GREEN if ok else INK, q)
        o += T(zx, zy - 80, "z %+.2f" % r["z"], 64, GREEN if ok else INK, weight=600, family=MONO, op=out((v - 2.2) / 0.4))
        o += T(zx + 330, zy - 80, "standard errors from level", 26, DIM, op=out((v - 2.2) / 0.4))
        o += card_lines(said, zx, 372, 29, v, 1040, start=1.4, each=2.0)
        o += gen_timeline(rows, name, 110, 600, 1700, 400)
        return o
    return voiced_card(dur, draw, "Generation %s. %s. %s %s" % (name, "Elected" if ok else "Not elected", r.get("why", ""), " ".join(said)))


def game_card(sh, small, row):
    lines = list(sh.why)[:3]      # the rest ride on the panel while the game plays
    dur = lines_s(lines, start=1.2, tail=1.5)
    g = sh.g

    def draw(v):
        o = heading(small, sh.title, "", v / 1.2)
        if row:
            o += T(110, 318, "%s: score %.3f against %s, z %+.2f, %s" % (g.gen, row["score"], sh.champion, row["z"], "elected" if row.get("elected") else "not elected"),
                   30, GREEN if row.get("elected") else DIM, family=MONO, op=out((v - 0.9) / 0.5))
        o += T(110, 420, "WHY THIS GAME", 20, YELLOW, weight=700, spacing=5, op=out((v - 1.1) / 0.4))
        o += card_lines(lines, 110, 492, 44, v, 1650, start=1.2)
        return o
    return voiced_card(dur, draw, "%s. %s. %s" % (plain(small), plain(sh.title), " ".join(lines)))


def cold_card(lines, small="PARLIAMENT CHESS"):
    dur = lines_s(lines, start=0.5, tail=1.6)

    def draw(v):
        return T(110, 140, small, 22, DIM, weight=700, spacing=6) + card_lines(lines, 110, 400, 62, v, 1650, start=0.5)
    return voiced_card(dur, draw, " ".join(lines), lead=0.5)


def title_card(big, sub, sub2="", dur=4.2):
    def draw(v):
        o = T(W / 2, 400, "PARLIAMENT CHESS", 30, DIM, "middle", 700, spacing=12, op=out(v / 0.5))
        o += written(W / 2, 540, big, 120, clamp(v / 1.1), INK, "middle", 600, SERIF)
        o += T(W / 2, 630, sub, 40, YELLOW, "middle", op=out((v - 1.0) / 0.5))
        o += T(W / 2, 690, sub2, 28, DIM, "middle", op=out((v - 1.3) / 0.5))
        o += T(W / 2, 980, "Every move FIDE. Every crown elected.", 26, DIM, "middle", family=SERIF, op=out((v - 1.6) / 0.5))
        return o
    return voiced_card(dur, draw, " ".join(plain(x) + "." for x in ("Parliament Chess", big, sub, sub2) if x) + " Every move FIDE. Every crown elected.", lead=0.3)


def howto_card():
    """How to read the board, on a board: a small count (three votes and an abstention), then what it leaves -- a
    crowned Bishop and the King it replaced."""
    b = "r....rk.ppp..ppp..n.....................PPP.....PP...NPPR.B...KR"
    lines = ["At a count, a gold line backs the candidate and a blue line the King. A dashed grey ring abstains: that piece is under attack.",
             "A gold crown is an elected King, drawn as the piece it was born.",
             "A dashed gold ring is a dethroned King: it is a pawn now.",
             "The strip is the material from White's side. The ticks are the moments the film names."]
    each = 2.9
    dur = lines_s(lines, start=0.8, tail=1.6, each=each)
    L = Look(110, 190, 92)
    flip = 0.8 + each

    def draw(v):
        o = T(110, 110, "HOW TO READ THE BOARD", 22, DIM, weight=700, spacing=6)
        if v < flip:
            o += draw_board(L, b, {1: "k", -1: "k"}, frozenset())
            o += ring(L, 2, GOLD, out((v - 0.6) / 0.4)) + ring(L, 6, BLUE, out((v - 0.7) / 0.4))
            o += vote_line(L, 8, 2, GOLD, out((v - 1.1) / 0.5), 6.5) + vote_line(L, 0, 2, GOLD, out((v - 1.4) / 0.5), 11.5)
            o += vote_line(L, 15, 6, BLUE, out((v - 1.7) / 0.5), 6.5) + ring(L, 13, DIM, out((v - 2.1) / 0.4), width=4, dash=True)
        else:
            bb = list(b)
            bb[at(2)], bb[at(6)] = "K", "P"          # the c1 Bishop wears the crown, the old King on g1 is a pawn
            o += draw_board(L, "".join(bb), {1: "b", -1: "k"}, frozenset([6]))
            o += ring(L, 2, GOLD, clamp(1 - (v - flip) / 1.2), width=12) + ring(L, 2, GOLD)
        o += card_lines(lines, 960, 300, 36, v, 880, start=0.8, each=each)
        return o
    return voiced_card(dur, draw, "How to read the board. " + " ".join(lines))


def close_card(title, lines, listing=()):
    dur = 14.0

    def draw(v):
        o = T(110, 110, title, 22, DIM, weight=700, spacing=6)
        o += card_lines(lines, 110, 190, 30, v, 1700, start=0.6, fill=INK, each=1.2)
        y = 190 + 46 * sum(len(wrap(s_, 30, 1700, 0.47)) for s_ in lines) + 40
        for i, ln in enumerate(listing[:10]):
            o += T(110, y + i * 34, ln, 23, DIM, family=MONO, op=out((v - 2.0 - i * 0.12) / 0.4))
        for i, ln in enumerate(CREDITS):
            o += T(W / 2, 860 + i * 44, ln, 30 if i == 0 else 26, INK if i < 3 else DIM, "middle", 600 if i == 0 else 400, op=out((v - 3.0 - i * 0.3) / 0.6))
        return o
    return voiced_card(dur, draw, "%s. %s %s" % (plain(title), " ".join(lines), " ".join(plain(c) + "." for c in CREDITS)))


# ---- a film: segments in time, drawn once each, encoded for keeping ---------------------------------------------------

class Film:
    def __init__(self):
        self.segs = []          # (t0, dur, draw, chapter title or None)
        self.length = 0.0
        self.said = []          # (t0, what is said over it: a card's words, a Show, or None)

    def add(self, dur_draw, title=None):
        dur, draw = dur_draw
        self.said.append((self.length, getattr(draw, "said", None)))
        self.segs.append((self.length, dur, draw, title))
        self.length += dur
        return self

    def show(self, sh, title=None):
        self.add((sh.length, sh.frame), title)
        self.said[-1] = (self.said[-1][0], sh)
        return self

    def spoken(self, t=0.0):
        """Every line said over the film, at its second from `t`: [{"at", "voice", "text"}] for tools/voice."""
        out = []
        for t0, what in self.said:
            if isinstance(what, Show):
                out += what.spoken(t + t0)
            elif what and VOICES.on:
                out.append({"at": round(t + t0 + CARD_LEAD, 3), "voice": VOICES.roles["narrator"], "text": what})
        return out

    def at(self, t):
        for t0, dur, draw, _ in self.segs:
            if t < t0 + dur or (t0 + dur) >= self.length:
                u = clamp(t - t0, 0, dur)
                return draw, u, smooth(max(0.0, 1 - u / 0.3, 1 - (dur - u) / 0.3))
        return (lambda u: ""), 0.0, 0.0

    def layers(self, t):
        """(the whole frame less the board, the board's box or None). A card is one layer, drawn at twelve steps a
        second; a game is two."""
        draw, u, fade = self.at(t)
        got = draw(u)
        if isinstance(got, tuple):
            return svg_page(got[1], fade), svg_board(got[0], fade)
        return svg_page(draw(math.floor(u * 12 + 1e-6) / 12.0), fade), None

    def frame(self, t):
        """The frame whole, as a still wants it."""
        draw, u, fade = self.at(t)
        got = draw(u)
        return svg_page("".join(got) if isinstance(got, tuple) else got, fade)

    def chapters(self):
        return [(t0, title) for t0, _, _, title in self.segs if title]


_JOB = {}


def _raster(svg, w, h):
    j = _JOB
    name = hashlib.md5(svg).hexdigest()
    png = os.path.join(j["tmp"], name + ".png")
    if not os.path.exists(png):
        part = "%s.%d.part" % (png, os.getpid())
        subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", part], input=svg, check=True)
        os.replace(part, png)
    return name


def _draw(span):
    """A worker's run of frames: draw each layer, and rasterise only a picture no worker has made yet."""
    res = []
    for i in range(*span):
        page, brd = _JOB["film"].layers(i / float(FPS))
        res.append((_raster(page.encode(), W, H), _raster(brd.encode(), BOARD_BOX[2], BOARD_BOX[3]) if brd else None))
    return span[0], res


def render(flm, out_path, crf=18, poster=None, said=None):
    """Every frame of the film, each DISTINCT layer drawn once, PROCS at a time; then x264 at a quality worth keeping
    (preset slow, tune animation, crf 18 for a master), yuv420p so every player takes it, the index at the front."""
    import multiprocessing
    n = max(1, int(round(flm.length * FPS)))
    tmp = tempfile.mkdtemp(prefix="pcfilm-")
    _JOB.update(film=flm, tmp=tmp)
    spans = [(a, min(n, a + 36)) for a in range(0, n, 36)]
    t = time.time()
    try:
        clear = os.path.join(tmp, "clear.png")
        subprocess.run(["rsvg-convert", "-w", str(BOARD_BOX[2]), "-h", str(BOARD_BOX[3]), "-o", clear],
                       input=('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"/>' % BOARD_BOX[2:]).encode(), check=True)
        with multiprocessing.get_context("fork").Pool(PROCS) as pool:
            got = dict(pool.imap_unordered(_draw, spans))
        hs = [h for a in sorted(got) for h in got[a]]
        for i, (pg, bd) in enumerate(hs):
            os.symlink(os.path.join(tmp, pg + ".png"), os.path.join(tmp, "p%06d.png" % i))
            os.symlink(os.path.join(tmp, bd + ".png") if bd else clear, os.path.join(tmp, "b%06d.png" % i))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "p%06d.png"), "-framerate", str(FPS), "-i", os.path.join(tmp, "b%06d.png"),
                        "-filter_complex", "[0:v][1:v]overlay=%d:%d:format=auto,format=yuv420p[v]" % BOARD_BOX[:2], "-map", "[v]", "-c:v", "libx264",
                        "-crf", str(crf), "-preset", "slow", "-tune", "animation", "-movflags", "+faststart", out_path + ".part.mp4"], check=True)
        os.replace(out_path + ".part.mp4", out_path)
        if poster is not None:
            still(flm, poster, os.path.splitext(out_path)[0] + ".png")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if said is not None:
        said("%s: %.1f s, %d frames, %d pages and %d boards drawn, %.0f s to make" % (os.path.basename(out_path), n / float(FPS), n, len({a for a, _ in hs}), len({b for _, b in hs if b}), time.time() - t))
    return n / float(FPS)


def still(flm, t, png):
    subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-o", png], input=flm.frame(t).encode(), check=True)


def join(parts, out_path):
    """Segments encoded alike, joined without encoding again."""
    lst = out_path + ".list"
    with open(lst, "w") as f:
        for p in parts:
            f.write("file '%s'\n" % p.replace("'", "'\\''"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out_path + ".part.mp4"], check=True)
    os.replace(out_path + ".part.mp4", out_path)
    os.remove(lst)


def seconds(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 2)
    except ValueError:
        return None


def small_copy(src, dst, height=720, crf=24):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", "scale=-2:%d" % height, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf),
                    "-preset", "slow", "-tune", "animation", "-movflags", "+faststart", dst], check=True)


def clock(t):
    return "%d:%02d" % (t // 60, t % 60)


def say(s):
    print(time.strftime("%H:%M:%S"), s, flush=True)


# ---- the films ---------------------------------------------------------------------------------------------------------

def arch(q, *more):
    return os.path.join(q, "archive", "parliament", *more)


def outdir():
    d = os.environ.get("ORRERY_OUTPUT") or os.path.join(ROOT, "output")
    os.makedirs(d, exist_ok=True)
    return d


def headline(f):
    """What kind of game the rule thinks it is, by its largest term: the montage takes a few of each kind."""
    if f.get("crown_escapes_check"):
        return "escape"
    if "crown_ply" in f:
        return "crown"
    if "sacrifice_ply" in f and not f.get("sacrifice_from_ahead"):
        return "sacrifice"
    return "comeback" if "behind_cp" in f else "mate"


QUOTA = [("escape", 3), ("crown", 1), ("sacrifice", 1)]     # five games, about seven minutes


def montage_games(q, want=None):
    """The montage's games: the best by the rule, one a generation, and no more of a kind than QUOTA allows -- by score
    alone the first five were all the same trick, a crown carried out of a check."""
    rows = sorted(scan(q), key=lambda r: (-r["score"], r["id"]))
    left, gens, picked = dict(QUOTA), set(), []
    total = want or sum(n for _, n in QUOTA)
    for r in rows:
        k = headline(r["f"])
        if r["gen"] in gens or left.get(k, 0) <= 0:
            continue
        left[k] -= 1
        gens.add(r["gen"])
        picked.append(r)
        if len(picked) >= total:
            break
    return sorted(picked, key=lambda r: -r["score"])


def load_show(q, r, champ, pace, label, **kw):
    g = Game(json.load(open(r["path"])), r["path"])
    c = champ.get(g.gen, "Medium")
    return Show(g, c, r["f"], why(g, r["f"], c), pace=pace, label=label, **kw)


def describe(path, title, blurb, marks, extra=""):
    """The .txt beside a film in output/, in the form tools/montage.py writes and Results, Videos reads: the title, a
    blank line, the description, a blank line, the chapter marks, the licence."""
    with open(os.path.splitext(path)[0] + ".txt", "w") as f:
        f.write("%s\n\n%s\n\n%s\n\n%sMIT licensed: https://treadcore.org  Made by orrery (tools/report/parliament_film.py) on %s.\n" % (
            title, blurb, "\n".join("%s %s" % (clock(t), nm) for t, nm in marks), extra, time.strftime("%Y-%m-%d")))


def next_number(q, kind):
    n = 1
    while os.path.exists(arch(q, "%s-%04d" % (kind, n), "film.mp4")):
        n += 1
    return n


def fresh(seg_dir):
    """A montage's segments laid out for other voices, or for none, cannot be reused: their moves hold for other words.
    They are moved aside into seg/old-N/, not deleted, and drawn again."""
    stamp = os.path.join(seg_dir, "voices.json")
    want = [VOICES.roles.get("narrator"), VOICES.roles.get(1), VOICES.roles.get(-1)]
    have = json.load(open(stamp)) if os.path.exists(stamp) else None
    old = sorted(glob.glob(os.path.join(seg_dir, "*.mp4")))
    if have != want and old:
        k = 1
        while os.path.exists(os.path.join(seg_dir, "old-%d" % k)):
            k += 1
        os.makedirs(os.path.join(seg_dir, "old-%d" % k))
        for f in old:
            os.replace(f, os.path.join(seg_dir, "old-%d" % k, os.path.basename(f)))
    json.dump(want, open(stamp, "w"))


def montage(q, number=None, stills_only=False):
    grows, champ = generations(q)
    byname = {r["name"]: r for r in grows}
    picked = montage_games(q)
    n = number or next_number(q, "montage")
    home = arch(q, "montage-%04d" % n)
    os.makedirs(os.path.join(home, "seg"), exist_ok=True)
    scanned = len(scan(q))
    if not stills_only:
        cast(home, "parliament-montage-%04d" % n)
        fresh(os.path.join(home, "seg"))
    def build():
        parts = []       # (file, film)
        cold = ["%d generations of Parliament Chess nets played %s games against the champion of their day." % (len(grows), format(scanned, ",")),
                "The verdicts read who won. Nobody watched a game.",
                "These are %d worth watching, picked by a written rule." % len(picked)]
        F = Film().add(cold_card(cold), "A cold open").add(title_card("The Excellent Games", "montage %d  ·  %d games from %d generations" % (n, len(picked), len(grows)),
                       "%s to %s, decided %s to %s" % (grows[0]["name"], grows[-1]["name"], grows[0]["decided"][:10], grows[-1]["decided"][:10])), "Title").add(howto_card(), "How to read the board")
        parts.append((os.path.join(home, "seg", "00-open.mp4"), F))
        shows = []
        for i, r in enumerate(picked):
            sh = load_show(q, r, champ, "montage", "MONTAGE %d  ·  GAME %d OF %d" % (n, i + 1, len(picked)))
            shows.append((r, sh))
            F = Film().add(game_card(sh, "GAME %d OF %d  ·  FROM THE GAUNTLET OF GENERATION %s" % (i + 1, len(picked), sh.g.gen.upper()), byname.get(sh.g.gen)),
                           "Game %d: %s, %s" % (i + 1, sh.title, r["f"].get("crown_outcome") and "an election" or "a sacrifice")).show(sh)
            parts.append((os.path.join(home, "seg", "%02d-%s.mp4" % (i + 1, sh.g.id)), F))
        listing = ["%d  %-26s score %5.2f  %s" % (i + 1, sh.title, r["score"], sh.why[1] if len(sh.why) > 1 else "") for i, (r, sh) in enumerate(shows)]
        F = Film().add(close_card("HOW THEY WERE CHOSEN", [HOW], listing), "How they were chosen, and the credits")
        parts.append((os.path.join(home, "seg", "99-close.mp4"), F))
        return parts, shows
    parts, shows = laid_out(build, home)
    if stills_only:
        return parts
    marks, t = [], 0.0
    for path, F in parts:
        if not os.path.exists(path):
            render(F, path, said=say, poster=1.5 if "00-open" in path else None)
        for t0, title in F.chapters():
            marks.append((t + t0, title))
        t += seconds(path) or F.length
    film_p = os.path.join(home, "film.mp4")
    join([p for p, _ in parts], film_p)
    small_copy(film_p, os.path.join(home, "film-720.mp4"))
    total = seconds(film_p)
    games = [{"id": sh.g.id, "gen": sh.g.gen, "title": sh.title, "score": r["score"], "kind": headline(r["f"]), "why": sh.why, "plies": sh.g.n, "result": sh.g.result,
              "clip": parts[i + 1][0], "recording": r["path"]} for i, (r, sh) in enumerate(shows)]
    json.dump({"n": n, "made": time.strftime("%Y-%m-%dT%H:%M"), "seconds": total, "how": HOW, "scanned": scanned, "quota": QUOTA,
               "chapters": [{"t": round(a, 2), "title": b} for a, b in marks], "marks": ["%s %s" % (clock(a), b) for a, b in marks], "games": games,
               "encode": "1920x1080, 24 fps, libx264 preset slow, tune animation, crf 18, yuv420p, faststart; film-720.mp4 is the page copy at crf 24",
               "voices": {"narrator": VOICES.roles.get("narrator"), "white": VOICES.roles.get(1), "black": VOICES.roles.get(-1)}},
              open(os.path.join(home, "summary.json"), "w"), indent=1)
    out_p = os.path.join(outdir(), "parliament-montage-%04d.mp4" % n)
    rec = speak(parts, film_p, out_p, home)
    describe(out_p, "Parliament Chess: the excellent games, montage %d, generations %s to %s" % (n, grows[0]["name"], grows[-1]["name"]),
             "%d games from the gauntlets of %d generations of Parliament Chess nets (chess with elected Kings: a side may file a Writ, its own pieces vote, and the crown can move to another piece). "
             "Each game is a new net against the champion of its day, chosen from %s recordings by a written rule: %s A gold crown marks an elected King, drawn as the piece it was born; at a count, gold lines back "
             "the candidate and blue lines the King." % (len(picked), len(grows), format(scanned, ","), HOW), marks,
             (film.voice_credit(rec) + "\n\n") if rec else "")
    say("montage %d: %s, %s" % (n, clock(total), out_p))
    return film_p


def trailer(q, number=None, stills_only=False):
    """About forty-five seconds: one election whole, then four mates."""
    grows, champ = generations(q)
    picked = montage_games(q)
    n = number or next_number(q, "trailer")
    home = arch(q, "trailer-%04d" % n)
    os.makedirs(home, exist_ok=True)
    scanned = len(scan(q))
    if not stills_only:
        cast(home, "parliament-trailer-%04d" % n)
    def build():
        F = Film().add(cold_card(["%s games. %d generations. One written rule." % (format(scanned, ","), len(grows))]), "Title")
        r = picked[0]
        full = load_show(q, r, champ, "trailer", "")
        cp = r["f"].get("crown_ply")
        if cp:
            sh = load_show(q, r, champ, "trailer", "THE ELECTION", first=max(1, cp - 5), last=cp + 1, end=False)
            F.show(sh, "An election: %s" % full.title)
        for i, r in enumerate(picked[:4]):
            sh = load_show(q, r, champ, "trailer", "THE MATE  ·  %d OF 4" % (i + 1), first=None, tail=6, counts=False)
            F.show(sh, "A mate: %s" % sh.title)

        def last(v):
            o = T(W / 2, 470, "Parliament Chess", 110, INK, "middle", 600, SERIF, out(v / 0.5))
            o += T(W / 2, 560, "The excellent games: the montage, and a reel for every generation", 36, YELLOW, "middle", op=out((v - 0.5) / 0.5))
            for i, ln in enumerate(CREDITS):
                o += T(W / 2, 760 + i * 40, ln, 24, INK if i < 3 else DIM, "middle", op=out((v - 0.9 - i * 0.15) / 0.5))
            return o
        last.said = "Parliament Chess. The excellent games: the montage, and a reel for every generation."
        F.add(voiced_card(5.0, last, last.said, lead=0.3), "Credits")
        return F
    F = laid_out(build, home)
    if stills_only:
        return F
    film_p = os.path.join(home, "film.mp4")
    render(F, film_p, said=say, poster=F.segs[1][0] + 2.0)
    marks = F.chapters()
    json.dump({"n": n, "made": time.strftime("%Y-%m-%dT%H:%M"), "seconds": seconds(film_p), "marks": ["%s %s" % (clock(a), b) for a, b in marks],
               "games": [r["id"] for r in picked[:4]]}, open(os.path.join(home, "summary.json"), "w"), indent=1)
    out_p = os.path.join(outdir(), "parliament-trailer-%04d.mp4" % n)
    rec = speak([(film_p, F)], film_p, out_p, home)
    describe(out_p, "Parliament Chess: the excellent games, trailer %d" % n,
             "One election and four mates from the gauntlets of %d generations of Parliament Chess nets, chess with elected Kings. The games were chosen from %s recordings by a written rule; "
             "the montage plays them whole." % (len(grows), format(scanned, ",")), marks, (film.voice_credit(rec) + "\n\n") if rec else "")
    say("trailer %d: %s, %s" % (n, clock(seconds(film_p) or 0), out_p))
    return film_p


def reel_film(q, name, grows, champ, best):
    r = best[name]
    sh = load_show(q, r, champ, "reel", "GENERATION %s  ·  ITS BEST GAME" % name.upper())
    row = next(x for x in grows if x["name"] == name)
    return Film().add(verdict_card(grows, champ, name), "%s: %s" % (name, "elected" if row.get("elected") else "not elected")) \
        .add(game_card(sh, "GENERATION %s  ·  ITS BEST GAME, BY THE RULE" % name.upper(), None), None).show(sh), sh


def reels(q, names=None, force=False, join_only=False):
    """A film a generation -- its verdict, then its best game -- and all of them as one, a chapter each."""
    grows, champ = generations(q)
    rows = sorted(scan(q), key=lambda r: (-r["score"], r["id"]))
    best = {}
    for r in rows:
        best.setdefault(r["gen"], r)
    home = arch(q, "gens")
    os.makedirs(home, exist_ok=True)
    cast(home, "parliament-generations")
    want = [VOICES.roles["narrator"], VOICES.roles[1], VOICES.roles[-1]]
    stale = lambda path: not os.path.exists(path) or (json.load(open(os.path.splitext(path)[0] + ".json")).get("voices") if os.path.exists(os.path.splitext(path)[0] + ".json") else None) != want
    todo = [r["name"] for r in grows if r["name"] in best and (not names or r["name"] in names)]
    for name in todo:
        path = os.path.join(home, name + ".mp4")
        if join_only or not (force or stale(path)):
            continue
        F, sh = laid_out(lambda: reel_film(q, name, grows, champ, best), home)
        render(F, path, said=say, poster=F.segs[0][1] - 0.5)
        json.dump({"gen": name, "made": time.strftime("%Y-%m-%dT%H:%M"), "seconds": seconds(path), "game": sh.g.id, "score": best[name]["score"], "why": sh.why,
                   "recording": best[name]["path"], "voices": want}, open(os.path.join(home, name + ".json"), "w"), indent=1)
    if names:
        return
    have = [r["name"] for r in grows if os.path.exists(os.path.join(home, r["name"] + ".mp4"))]
    if not have:
        return
    opener, closer = os.path.join(home, "00-open.mp4"), os.path.join(home, "99-close.mp4")
    open_f = laid_out(lambda: Film().add(title_card("Every Generation", "%d generations, each one's verdict and its best game" % len(have),
                                                    "%s to %s  ·  the best game is chosen by a written rule, not by who won" % (have[0], have[-1])), "Title").add(howto_card(), "How to read the board"), home)
    close_f = laid_out(lambda: Film().add(close_card("HOW EACH GENERATION'S GAME WAS CHOSEN", [HOW]), "Credits"), home)
    for path, F in ((opener, open_f), (closer, close_f)):
        if force or stale(path):
            render(F, path, said=say)
            json.dump({"made": time.strftime("%Y-%m-%dT%H:%M"), "seconds": seconds(path), "voices": want}, open(os.path.splitext(path)[0] + ".json", "w"), indent=1)
    marks, t = [(0.0, "Title"), (open_f.segs[1][0], "How to read the board")], seconds(opener) or 0
    for name in have:
        row = next(x for x in grows if x["name"] == name)
        marks.append((t, "%s: score %.3f, z %+.2f, %s" % (name, row["score"], row["z"], "elected" if row.get("elected") else "not elected")))
        t += seconds(os.path.join(home, name + ".mp4")) or 0
    marks.append((t, "How each game was chosen, and the credits"))
    out_p = os.path.join(outdir(), "parliament-generations.mp4")
    whole = os.path.join(home, "generations.mp4")
    join([opener] + [os.path.join(home, nm + ".mp4") for nm in have] + [closer], whole)
    parts = [(opener, open_f)] + [(os.path.join(home, nm + ".mp4"), laid_out(lambda: reel_film(q, nm, grows, champ, best), home)[0]) for nm in have] + [(closer, close_f)]
    rec = speak(parts, whole, out_p, home)
    describe(out_p, "Parliament Chess: every generation, %s to %s" % (have[0], have[-1]),
             "A chapter a generation of Parliament Chess nets (chess with elected Kings): the generation's verdict against the champion of its day over its gauntlet, then the best game of that gauntlet by a written "
             "rule. %s Green marks an elected generation." % HOW, marks, (film.voice_credit(rec) + "\n\n") if rec else "")
    json.dump({"made": time.strftime("%Y-%m-%dT%H:%M"), "seconds": seconds(out_p), "gens": have, "marks": ["%s %s" % (clock(a), b) for a, b in marks]},
              open(os.path.join(home, "summary.json"), "w"), indent=1)
    say("every generation: %s, %s" % (clock(seconds(out_p) or 0), out_p))


def films(q):
    """Every Parliament film there is, for the screens: plan/lineage/parliament-chess.films.json. And each chosen
    game's own film, written back into the games file."""
    rows = []

    def add(kind, title, path, gens):
        if os.path.exists(path):
            st = os.stat(path)
            rows.append({"kind": kind, "title": title, "path": path, "seconds": seconds(path), "bytes": st.st_size, "gens": gens,
                         "made": time.strftime("%Y-%m-%dT%H:%M", time.localtime(st.st_mtime))})
    out = outdir()
    for d in sorted(glob.glob(arch(q, "montage-[0-9]*"))):
        sm = json.load(open(os.path.join(d, "summary.json"))) if os.path.exists(os.path.join(d, "summary.json")) else {}
        p = os.path.join(out, "parliament-montage-%s.mp4" % d[-4:])
        add("montage", "The excellent games, montage %d" % int(d[-4:]), p if os.path.exists(p) else os.path.join(d, "film.mp4"), sorted({g["gen"] for g in sm.get("games", [])}))
    for d in sorted(glob.glob(arch(q, "trailer-[0-9]*"))):
        p = os.path.join(out, "parliament-trailer-%s.mp4" % d[-4:])
        add("trailer", "The excellent games, trailer %d" % int(d[-4:]), p if os.path.exists(p) else os.path.join(d, "film.mp4"), [])
    reel = {}
    for p in sorted(glob.glob(arch(q, "gens", "g[0-9][0-9][0-9].mp4"))):
        name = os.path.basename(p)[:-4]
        add("reel", "%s: its verdict and its best game" % name, p, [name])
        reel[name] = p
    add("generations", "Every generation: verdicts and best games", os.path.join(out, "parliament-generations.mp4"), sorted(reel))
    add("slideshow", "Parliament Chess: the generations as slides", os.path.join(out, "parliament-chess-slideshow.mp4"), [])
    fp = os.path.join(q, "plan", "lineage", "parliament-chess.films.json")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    json.dump({"at": time.strftime("%Y-%m-%dT%H:%M"), "films": rows}, open(fp + ".part", "w"), indent=1)
    os.replace(fp + ".part", fp)
    gp = os.path.join(q, "plan", "lineage", "parliament-chess.games.json")
    if os.path.exists(gp):
        doc = json.load(open(gp))
        clips = {}
        for d in sorted(glob.glob(arch(q, "montage-[0-9]*", "summary.json"))):
            for g in json.load(open(d)).get("games", []):
                if os.path.exists(g.get("clip", "")):
                    clips[g["id"]] = g["clip"]
        best = {}
        for p in glob.glob(arch(q, "gens", "g[0-9][0-9][0-9].json")):
            d = json.load(open(p))
            best[d["game"]] = p[:-5] + ".mp4"
        for g in doc["games"]:
            g["film"] = best.get(g["id"]) or clips.get(g["id"])
        with open(gp + ".part", "w") as fh:
            json.dump(doc, fh, separators=(",", ":"))
        os.replace(gp + ".part", gp)
    return rows


def main(a):
    if a[:1] == ["calls"] and len(a) == 2:
        VOICES.roles = {"narrator": "", 1: "", -1: ""}        # cast in name only: calls need no voice to be written
        g = Game(json.load(open(a[1])), a[1])
        for k in range(1, g.n + 1):
            print("%4d  %-8s %s" % (k, g.log[k - 1]["san"], call(g, k)))
        return
    if len(a) < 2:
        sys.exit(__doc__)
    q, cmd, rest = a[0], a[1], a[2:]
    opt = lambda k, d=None: rest[rest.index(k) + 1] if k in rest else d
    if cmd == "select":
        doc, picked = select(q, fresh="--fresh" in rest)
        say("%d games chosen of %d scanned; plan/lineage/parliament-chess.games.json" % (len(doc["games"]), doc["scanned"]))
        for g in doc["games"][:10]:
            print("  %5.2f %s %s v %s: %s" % (g["score"], g["gen"], g["white"], g["black"], " ".join(g["why"][:2])))
    elif cmd == "montage":
        montage(q, number=int(opt("--n", 0)) or None)
        films(q)
    elif cmd == "trailer":
        trailer(q, number=int(opt("--n", 0)) or None)
        films(q)
    elif cmd == "reels":
        names = [x for x in rest if re.match(r"^g\d{3}$", x)]
        reels(q, names or None, force="--force" in rest, join_only="--join" in rest)
        films(q)
    elif cmd == "films":
        for r in films(q):
            print("  %-11s %7s %6.1f MB  %s" % (r["kind"], clock(r["seconds"] or 0), r["bytes"] / 1e6, r["path"]))
    elif cmd == "still":
        kind, png = rest[0], rest[1]
        grows, champ = generations(q)
        if kind in ("verdict",):
            F = Film().add(verdict_card(grows, champ, opt("--gen", "g015")))
            still(F, float(opt("--t", F.length - 0.5)), png)
        elif kind in ("howto", "title", "close"):
            F = Film().add({"howto": howto_card, "title": lambda: title_card("The Excellent Games", "montage 1", ""), "close": lambda: close_card("HOW THEY WERE CHOSEN", [HOW])}[kind]())
            still(F, float(opt("--t", F.length - 0.5)), png)
        else:
            rows = sorted(scan(q), key=lambda r: (-r["score"], r["id"]))
            r = next((x for x in rows if x["id"] == opt("--game")), None) or montage_games(q)[0]
            sh = load_show(q, r, champ, "montage", "STILL")
            F = Film().add(game_card(sh, "GAME", None)).show(sh)
            if kind == "gamecard":
                t = F.segs[0][1] - 0.5
            elif opt("--t"):
                t = F.segs[1][0] + float(opt("--t"))
            else:
                want = {"writ": "move", "count": "count", "end": "end"}.get(kind, "move")
                ply = int(opt("--ply", 0))
                b = [x for x in sh.beats if x[2] == want and (not ply or x[3] == ply) and (kind != "writ" or sh.g.log[x[3] - 1]["writ"])]
                b = b[0] if b else sh.beats[len(sh.beats) // 2]
                t = F.segs[1][0] + (b[1] - 0.3 if kind != "board" else b[0] + 0.12)
            still(F, t, png)
        say(png)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
