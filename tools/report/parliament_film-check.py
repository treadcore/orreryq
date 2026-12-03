#!/usr/bin/env python3
"""parliament_film-check: what the Parliament films and the slides claim about themselves, proved against the queue.

    python3 -I tools/report/parliament_film-check.py QUEUE [--every N]

The films take three liberties with a recording, and each could be quietly wrong on screen: the board BEFORE a count
is rebuilt by playing the campaign move by hand (`play`), "the crown leaves the check" is this file's own reading of
that board (`attacked`), and the choice of games is a rule (`excellence`). The first two are held here to the
engine's own record, on every plain ply of every Nth recording: a move played by hand must give the board the engine
wrote, and a King read as attacked must be a King the engine marked in check. The rule is held to what it says of
itself. The games file is held to the shape the Orrery screen reads. The slides are held to drawing a document with
nothing in it but names.

Exit 1 if any claim fails; the count of claims is printed either way.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parliament_film as pf  # noqa: E402
import lineage_film as lf  # noqa: E402

FAILED, CLAIMS = [], [0]


def claim(ok, what):
    CLAIMS[0] += 1
    if not ok:
        FAILED.append(what)
        print("  FAILED: " + what)


def main(a):
    if not a:
        sys.exit(__doc__)
    q = a[0]
    every = int(a[a.index("--every") + 1]) if "--every" in a else 11
    files = pf.recordings(q)
    claim(len(files) > 0, "the queue has gauntlet recordings")
    plies = bad_play = bad_check = counts = 0
    for f in files[::every]:
        d = json.load(open(f))
        b = pf.board_of(d["initialFen"])
        for e in d["log"]:
            after = pf.board_of(e["fen"])
            if e["count"]:
                counts += 1
            elif not e["writ"]:
                plies += 1
                bad_play += pf.play(b, e["uci"], e["by"] == 1) != after
                ks = pf.king_sq(after, e["by"] != 1)
                bad_check += (ks is not None and pf.attacked(after, ks, e["by"] == 1)) != (e["san"][-1] in "+#")
            b = after
    claim(plies > 1000, "enough plain plies were read to mean something (%d)" % plies)
    claim(bad_play == 0, "a move played by hand gives the engine's board, every time (%d of %d did not)" % (bad_play, plies))
    claim(bad_check == 0, "a King read as attacked is a King the engine marked in check, every time (%d of %d did not)" % (bad_check, plies))
    claim(counts > 0, "the sample holds counts (%d)" % counts)

    # the rule, of itself
    rows = pf.scan(q)
    claim(len(rows) == len(files), "every recording has a score (%d of %d)" % (len(rows), len(files)))
    draws = [r["score"] for r in rows if r["f"].get("draw")]
    mates = [r["score"] for r in rows if not r["f"].get("draw") and not r["f"].get("blunder_mate")]
    claim(not draws or not mates or max(draws) < min(mates) or max(draws) < sorted(mates)[len(mates) // 20], "a draw scores under nineteen mates in twenty")
    claim(all(r["f"].get("moves", 99) < 12 for r in rows if r["f"].get("blunder_mate")), "only a mate before move 12 is called a blunder-mate")
    again = pf._scan(rows[0]["path"])
    claim(again["score"] == rows[0]["score"], "a recording scores the same twice")
    picked, _ = pf.choose(q)
    tops = [r for r in picked if r.get("top")]
    claim(len(tops) <= 10, "ten top games at most")
    per = {}
    for r in tops:
        per[r["gen"]] = per.get(r["gen"], 0) + 1
    claim(max(per.values() or [0]) <= 2, "two a generation at most among the top")
    best = [r["gen"] for r in picked if r.get("best_of_gen")]
    claim(len(best) == len(set(best)) == len({r["gen"] for r in rows}), "one best game for every generation that played")
    kinds = {}
    for r in pf.montage_games(q):
        kinds[pf.headline(r["f"])] = kinds.get(pf.headline(r["f"]), 0) + 1
    claim(all(kinds.get(k, 0) <= n for k, n in pf.QUOTA) and set(kinds) <= {k for k, _ in pf.QUOTA}, "the montage takes no more of a kind than its quota: %r" % kinds)

    # the games file, as the screen reads it
    gp = os.path.join(q, "plan", "lineage", "parliament-chess.games.json")
    claim(os.path.exists(gp), "plan/lineage/parliament-chess.games.json is there")
    if os.path.exists(gp):
        doc = json.load(open(gp))
        claim(all(k in doc for k in ("at", "how", "scanned", "games")), "the games file has at, how, scanned, games")
        claim(os.path.getsize(gp) < 1500000, "the games file is under 1.5 MB (%d bytes)" % os.path.getsize(gp))
        ok_b = ok_s = ok_m = ok_r = ok_f = ok_k = True
        for g in doc["games"]:
            ok_b &= len(g["boards"]) == g["plies"] + 1 and all(len(b) == 64 for b in g["boards"]) and g["boards"][0].count("K") == 1
            ok_s &= len(g["san"]) == g["plies"]
            ok_m &= all(1 <= m["ply"] <= g["plies"] and m["what"] for m in g["marks"])
            ok_r &= os.path.exists(g["recording"])
            ok_f &= g["film"] is None or os.path.exists(g["film"])
            ok_k &= all(b.count("K") == 1 and b.count("k") == 1 for b in g["boards"])
        claim(ok_b, "a board for the start and one after every ply, 64 squares each")
        claim(ok_k, "one crown a side on every board, whatever wears it")
        claim(ok_s, "a move's notation for every ply")
        claim(ok_m, "every mark names a ply of its game and says what happened")
        claim(ok_r, "every game's recording is where the file says")
        claim(ok_f, "a game's film is a file that exists, or null")
        claim(all(g["why"] for g in doc["games"]), "every game says why it was picked")

    # the films file
    fp = os.path.join(q, "plan", "lineage", "parliament-chess.films.json")
    if os.path.exists(fp):
        fl = json.load(open(fp))["films"]
        claim(all(os.path.exists(f["path"]) and f["bytes"] == os.path.getsize(f["path"]) for f in fl), "every film listed is a file of the size listed")
        claim(all(f["kind"] in ("montage", "trailer", "reel", "generations", "slideshow") for f in fl), "every film is of a known kind")

    # the slides: a document with nothing but names still draws, and sampling keeps the ends
    doc = {"project": "nothing", "gens": [{"id": "a"}, {"id": "b", "value": None, "kept": None}]}
    try:
        svgs = [lf.title_slide(doc, ""), lf.gen_slide(doc, 0, 2, 4), lf.gen_slide(doc, 1, 3, 4), lf.close_slide(doc, "")]
        claim(all(s.startswith("<svg") and "None" not in s and "nan" not in s for s in svgs), "a project that says nothing but its generations' names draws, and prints no None")
    except Exception as e:  # noqa: BLE001
        claim(False, "a project that says nothing but its generations' names draws (%r)" % e)
    idx, how = lf.sampled(500, 80)
    claim(idx[0] == 0 and idx[-1] == 499 and len(idx) <= 80 and how, "500 generations are sampled to 80 at most, the first and the last kept, and it says so")
    idx, how = lf.sampled(30, 80)
    claim(idx == list(range(30)) and how == "", "30 generations all have a slide, and nothing is said of sampling")
    claim(lf.colour(None, 1.0, False) is None and lf.colour(0.5, 1.0, True) != lf.colour(-0.5, 1.0, True), "a part not touched has no colour; up and down have different ones")

    print("%d claims, %d failed" % (CLAIMS[0], len(FAILED)))
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
