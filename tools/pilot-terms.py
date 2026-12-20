#!/usr/bin/env python3
"""pilot-terms: where a net's seats lose their points, term by term, against the rules in the same seats.

    python3 -I tools/pilot-terms.py PILOT.tsv RULES.tsv PILOT-CENSUS-DIR [--style Pilot] [--tsv OUT]

Both files are the census's REWARD_LOG (treadcore, fleet.rs brain_census) of the same seeds: once with the net in the
some of the trial team's seats (bot_style 18, bot_mix 2; the census folder's game logs say which), once with the rules in
every seat. Each seat is paired with itself: the same seed, map, team and seat, the same second. For every term of the score it prints what a net's seat
earns, what the rules earn there, and the difference with its error, taken seed by seed; then what the net's seats cost
the rest of their team, what they give the other teams, and when in the match the gap opens.
"""
import glob
import math
import os
import re
import sys
from collections import defaultdict

KEY = ("seed", "map", "trial", "second", "seat", "team", "score")


def load(path):
    """{(seed, trial, seat): {second: (team, map, {term: value})}}, the terms in the file's order, and the rows dropped.

    A CENSUS'S JOBS WRITE ONE FILE AT ONCE, a piece of a line at a time, so about 3 rows in 100 are tangled with
    another's. A row is believed only if it has every field and its terms add up to its score; a seat whose row at
    its match's last look was lost is left out, for its earlier rows are not its final score."""
    out, bad = defaultdict(dict), 0
    with open(path) as f:
        head = f.readline().rstrip("\n").split("\t")
        terms = [k for k in head if k not in KEY and not k.startswith(("count ", "proposed "))]
        for line in f:
            r = line.rstrip("\n").split("\t")
            try:
                if len(r) != len(head):
                    raise ValueError
                r = dict(zip(head, r))
                v = {k: float(r[k]) for k in terms}
                v["score"] = float(r["score"])
                if abs(sum(v[k] for k in terms) - v["score"]) > 0.02:
                    raise ValueError
                out[(r["seed"], r["trial"], int(r["seat"]))][int(r["second"])] = (r["team"], r["map"], v)
            except ValueError:
                bad += 1
    ends = defaultdict(int)
    for (seed, trial, _), t in out.items():
        ends[(seed, trial)] = max(ends[(seed, trial)], max(t))
    return {k: t for k, t in out.items() if max(t) == ends[k[:2]]}, terms, bad


def stat(by_seed):
    """(mean, error) of the seeds' own means."""
    m = [sum(v) / len(v) for v in by_seed.values() if v]
    if not m:
        return 0.0, 0.0
    a = sum(m) / len(m)
    return a, math.sqrt(sum((x - a) ** 2 for x in m) / (len(m) - 1) / len(m)) if len(m) > 1 else 0.0


def roles(census, style):
    """{(seed, trial, seat): "net" | "mates"}, from the game logs of the net's census, which name each trial seat's
    player. Not guessed from the seats' numbers: which seats bot_mix gives the style to is the game's to say (the
    first form of this tool took the team's last by number, and averaged rules seats in as the net's)."""
    out = {}
    for f in glob.glob(os.path.join(census, "g-*.log")):
        game = None
        for l in open(f, errors="replace"):
            m = re.match(r"seed (\S+) on \S+: trial team (\d+)", l)
            if m:
                game = m.groups()
                continue
            m = re.match(r"\s+seat (\d+) \((\w+)\): score", l)
            if m and game:
                out[(game[0], game[1], int(m.group(1)))] = "net" if m.group(2) == style else "mates"
    return out


def compare(pilot, rules, terms, role):
    """{role: {term: [net mean, rules mean, difference, its error]}} at the match's end."""
    acc = {r: {t: (defaultdict(list), defaultdict(list), defaultdict(list)) for t in terms + ["score"]} for r in ("net", "mates", "others")}
    for k, t in pilot.items():
        if k not in rules:
            continue
        a, b = t[max(t)][2], rules[k][max(rules[k])][2]
        for x in terms + ["score"]:
            for slot, v in zip(acc[role.get(k, "others")][x], (a[x], b[x], a[x] - b[x])):
                slot[k[0]].append(v)
    return {r: {x: [stat(s[0])[0], stat(s[1])[0], *stat(s[2])] for x, s in d.items()} for r, d in acc.items()}


def over_time(pilot, rules, role, every=150):
    """[(second, the net's seat, the rules' there)] through the match."""
    rows = defaultdict(lambda: ([], []))
    for k, t in pilot.items():
        if role.get(k) != "net" or k not in rules:
            continue
        for s, (_, _, v) in t.items():
            if s % every == 0 and s in rules[k]:
                w = rules[k][s][2]
                rows[s][0].append(v["score"])
                rows[s][1].append(w["score"])
    return [(s, sum(a) / len(a), sum(b) / len(b)) for s, (a, b) in sorted(rows.items())]


def main(argv):
    opt, args = {"--style": "Pilot", "--tsv": None}, list(argv)
    for flag in opt:
        if flag in args:
            i = args.index(flag)
            opt[flag] = args[i + 1]
            del args[i:i + 2]
    out = opt["--tsv"]
    if len(args) != 3:
        sys.exit(__doc__)
    pilot, terms, bad = load(args[0])
    rules, terms_b, bad_b = load(args[1])
    if terms != terms_b:
        sys.exit("the two logs score different terms: they are not of one game")
    both = set(pilot) & set(rules)
    if not both:
        sys.exit("no seat is in both logs: were they played on the same seeds?")
    role = roles(args[2], opt["--style"])
    if "net" not in role.values():
        sys.exit("no seat of %s is named %s in its game logs" % (args[2], opt["--style"]))
    c = compare(pilot, rules, terms, role)
    print("%d seeds, %d seat-games of the net's (%d tangled rows dropped)\n" % (len({k[0] for k in both}), sum(1 for k in both if role.get(k) == "net"), bad + bad_b))
    print("%-18s %9s %9s %9s %7s" % ("the net's seats", "net", "rules", "gap", "error"))
    for t in sorted(terms, key=lambda t: c["net"][t][2]) + ["score"]:
        a, b, d, e = c["net"][t]
        if t == "score" or abs(d) >= 0.05 or abs(d) > 2 * e > 0:
            print("%-18s %9.2f %9.2f %+9.2f %7.2f" % (t, a, b, d, e))
    for r, words in (("mates", "the rest of its team"), ("others", "the other teams")):
        worst = sorted(terms, key=lambda t: -abs(c[r][t][2]))[:4]
        print("\n%s: %+.2f +/- %.2f a seat (%s)" % (words, c[r]["score"][2], c[r]["score"][3], ", ".join("%s %+.2f" % (t, c[r][t][2]) for t in worst)))
    print("\n%8s %9s %9s %9s" % ("second", "net", "rules", "gap"))
    for s, a, b in over_time(pilot, rules, role):
        print("%8d %9.2f %9.2f %+9.2f" % (s, a, b, a - b))
    if out:
        with open(out, "w") as f:
            f.write("role\tterm\tnet\trules\tgap\terror\n")
            for r, d in c.items():
                for t, v in d.items():
                    f.write("%s\t%s\t%s\n" % (r, t, "\t".join("%.4f" % x for x in v)))


if __name__ == "__main__":
    main(sys.argv[1:])
