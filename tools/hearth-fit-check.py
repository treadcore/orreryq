#!/usr/bin/env python3
"""hearth-fit-check.py -- the week's fit (tools/hearth-fit.py) proved on a house whose figures are known.

A made-up house of eight days, C 6.0 MJ/C, UA 65 W/C, P0 200 W, the sun 1000 W an index, is heated by a
fleet that a hold switches between 450 and 1,350 W, under a made-up November's weather and cloud. Its two
probes read in tenths, 0.3 C apart, and one of them jumps 0.8 C by itself every four hours and twenty
minutes; the door is opened four mornings (the air 4 C colder in twenty minutes, back with a time constant
of 25 minutes); an oven runs one evening; the probe machine starts once and its counters read cold for an
hour. The fit must find the house's figures through all of it, find the doors and the oven, and refuse
a record too short to believe. Reads nothing of the live queue and writes nothing outside a scratch folder.
"""
import importlib.util
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hearth_fit", os.path.join(HERE, "hearth-fit.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

FAILS = []


def claim(ok, words, more=""):
    print(("ok  " if ok else "NO  ") + words + ("" if ok else "   %s" % (more,)))
    if not ok:
        FAILS.append(words)


TRUE = {"C": 6.0e6, "UA": 65.0, "P0": 200.0, "S": 1000.0}
T0 = 1795046400            # Monday 23 November 2026, 00:00 local (08:00 UTC), as a made-up start
DOORS = [T0 + d * 86400 + 8.5 * 3600 for d in (1, 3, 4, 6)]
OVEN = T0 + 2 * 86400 + 17.5 * 3600
BOOT = T0 + 5 * 86400 + 13 * 3600


def house(days=8, seed=7):
    rnd = random.Random(seed)
    rows, T, P = [], 26.0, 900.0
    deficit, oven = 0.0, 0.0
    cloud = 0.7
    for k in range(days * 144):
        t = T0 + k * 600 + 300
        hour = ((t - T0) / 3600) % 24
        To = 8.0 + 3.5 * math.sin((hour - 9) / 24 * 2 * math.pi) + 2.5 * math.sin((t - T0) / (5 * 86400) * 2 * math.pi)
        if k % 18 == 0:
            cloud = min(1.0, max(0.0, cloud + rnd.uniform(-0.35, 0.35)))
        el = F.elevation(t - 300, 47.5455, -122.3147)
        sun = max(0.0, math.sin(math.radians(el))) * (1 - 0.75 * cloud)
        # the hold: more watts when the room is under 26.7, fewer over, a change at most each forty minutes
        if k % 4 == 0:
            P = 1350.0 if T < 26.5 else 450.0 if T > 26.9 else P
        # the room, one lump, with a little of what nothing models
        dt = 600.0
        a = math.exp(-TRUE["UA"] / TRUE["C"] * dt)
        settle = To + (P + TRUE["P0"] + TRUE["S"] * sun) / TRUE["UA"]
        T = settle + (T - settle) * a + rnd.gauss(0, 0.01)
        # a door: the air falls 4 C over twenty minutes and comes back with a time constant of 25 minutes;
        # the room's heat loses what warming that air again costs (0.2 MJ/C of air, give or take)
        for d in DOORS:
            if d <= t < d + 1200:
                deficit = 4.0 * (t - d + 600) / 1200
                T -= 0.2e6 * 2.0 / TRUE["C"]
        if not any(d <= t < d + 1200 for d in DOORS):
            deficit *= math.exp(-600 / (25 * 60))
        oven = 1.5 if OVEN <= t < OVEN + 3600 else oven * math.exp(-600 / 1800)
        air = T - deficit + oven
        up = None if not (BOOT <= t < BOOT + 4 * 3600) else t - BOOT
        cold = max(0.0, 3.0 * (1 - (t - BOOT) / 3600)) if BOOT <= t < BOOT + 3600 else 0.0
        a_probe = round(air + 0.15 - cold + rnd.gauss(0, 0.02), 1)
        b_probe = round(air - 0.15 - cold + rnd.gauss(0, 0.02), 1)
        if k % 26 == 5:
            b_probe += 0.8
        rows.append({"t": t, "To": To, "P": P, "machines": 7, "probes": {"room.a.c": a_probe, "room.b.c": b_probe},
                     "up": up if up is not None else 500000.0 + k * 600, "sun": sun, "_true": T, "_air": air})
    return rows


rows = F.clean(house(), ["room.a.c", "room.b.c"])
spikes = [r for r in rows if "room.b.c" in r["left_out"]]
claim(len(spikes) >= 25 and all(abs(r["room"] - r["_air"]) < 0.12 for r in spikes),
      "the probe that jumps by itself is left out of those lines (%d of them) and the room is read from the other" % len(spikes),
      max(abs(r["room"] - r["_air"]) for r in spikes) if spikes else None)
door_lines = [r for r in rows if any(d <= r["t"] < d + 1200 for d in DOORS)]
claim(all(not r["left_out"] for r in door_lines), "when every probe falls together the room fell: a door's lines keep both probes")
boot = [r for r in rows if BOOT <= r["t"] < BOOT + 3 * 3600]
claim(boot and all(r["why"] == "boot" for r in boot), "the probe machine's first three hours are not read")

none = [False] * len(rows)
first = F.fit(rows, none)
_, xs, zs = F.kf(first, rows, none, keep=True)
mask, evs, sd = F.events(rows, zs)
colds = [e for e in evs if e["kind"] == "cold"]
claim(all(any(e["from"] <= d + 600 <= e["to"] for e in colds) for d in DOORS), "each of the four doors is found, and found cold", [(e["kind"], e["from"]) for e in evs])
claim(any(e["kind"] == "warm" and e["from"] <= OVEN + 1200 <= e["to"] for e in evs), "the oven is found, and found warm", [(e["kind"], e["from"] - OVEN) for e in evs])
claim(sum(mask) < 0.15 * len(rows), "and the stretches taken out are a small part of the record: %d lines of %d" % (sum(mask), len(rows)))

best = F.fit(rows, mask, starts=[dict(first), {"C": 5.5e6, "UA": 70.0, "P0": 300.0, "S": 800.0}])
rel = lambda k: abs(best[k] / TRUE[k] - 1)
claim(rel("C") < 0.15, "C is found within 15%%: %.2f MJ/C for 6.00" % (best["C"] / 1e6))
claim(rel("UA") < 0.12, "UA within 12%%: %.1f W/C for 65" % best["UA"])
claim(abs(best["P0"] - TRUE["P0"]) < 120, "P0 within 120 W: %.0f W for 200" % best["P0"])
claim(rel("S") < 0.4, "the sun within 40%%: %.0f W an index for 1000" % best["S"])
claim(abs(best["C"] / best["UA"] / 3600 - 6.0e6 / 65 / 3600) < 4.0, "the time constant within four hours: %.1f h for %.1f" % (best["C"] / best["UA"] / 3600, 6.0e6 / 65 / 3600))
naive = F.fit(rows, none, sun=False, starts=[{"C": 5.5e6, "UA": 70.0, "P0": 300.0}])
claim(abs(naive["UA"] / TRUE["UA"] - 1) > rel("UA") or abs(naive["C"] / TRUE["C"] - 1) > rel("C"),
      "with the events left in and no sun the figures are further off (C %.2f, UA %.1f)" % (naive["C"] / 1e6, naive["UA"]))

mid = (rows[0]["t"] + rows[-1]["t"]) / 2
got = F.predict(best, rows, mask, mid, rows[-1]["t"] + 1)
claim(got["6"][0] < 0.25 and abs(got["6"][1]) < 0.15, "it predicts the room six hours ahead within 0.25 C, and without a lean: %r" % (got["6"],))
wrong = dict(best, P0=best["P0"] - 400.0)
claim(F.predict(wrong, rows, mask, mid, rows[-1]["t"] + 1)["6"][1] > 0.5, "figures missing 400 W of other heat predict the room too cold, as the figures before 27 November did")

dd = F.days(rows, mask, best["C"], best["S"])
claim(dd["n"] >= 6 and abs(dd["ua_w_c"] / TRUE["UA"] - 1) < 0.3, "the days' own balance agrees on UA within 30%%: %.1f +- %.1f W/C over %d days" % (dd.get("ua_w_c", 0), dd.get("se_ua", 0), dd["n"]))

_, xs, _ = F.kf(best, rows, mask, keep=True)
dr = F.doors(rows, evs, xs)
taus = [d["back_tau_min"] for d in dr if d["back_tau_min"]]
claim(len(dr) == 4 and len({d["low_t"] for d in dr}) == 4, "four doors, each counted once: %r" % [(d["drop_c"], d["back_tau_min"]) for d in dr])
claim(taus and all(15 <= x <= 40 for x in taus), "each door's way back has a time constant near the 25 minutes it was made with: %r" % taus)

halves = [{"fitted_on": "first", "test": {"6": [0.3, 0.0, 50]}, "in_use_test": {"6": [0.9, 0.6, 50]}},
          {"fitted_on": "second", "test": {"6": [0.4, 0.1, 50]}, "in_use_test": {"6": [1.2, 1.0, 50]}}]
claim(F.verdict(192.0, best, halves, False) == [], "eight days, figures in bounds, and both halves predicting better than the figures in use: believed")
claim(any("hours" in w for w in F.verdict(40.0, best, halves, False)), "under four days: not believed")
worse = [halves[0], dict(halves[1], test={"6": [0.9, 0.0, 50]}, in_use_test={"6": [0.6, 0.0, 50]})]
claim(any("second half" in w for w in F.verdict(192.0, best, worse, False)),
      "one half predicting worse than figures in use that are not a fit: not believed, and the half is named")
claim(F.verdict(192.0, best, worse, True) == [],
      "but figures in use that are a fit of the same record have seen the test's hours, and losing to them is no reason")
claim(any("most allowed" in w for w in F.verdict(192.0, best, [halves[0], dict(halves[1], test={"6": [1.4, 0.0, 50]})], True)),
      "a half that misses the other by more than a degree six hours ahead is not believed, fit or no fit in use")
claim(any(w.startswith("C ") for w in F.verdict(192.0, dict(best, C=0.3e6), halves, False)), "a C that is not a room's: not believed")

print("\nFAILED: %d" % len(FAILS) if FAILS else "\nPASSED")
sys.exit(1 if FAILS else 0)
