#!/usr/bin/env python3
"""The house's figures from every hour the fleet has heated it: the heat capacity, the loss a degree, the
heat nothing reads, the sun, and the time constants. It reads the record; the hold adopts what it writes
when the figures are believed (hearth/fit.json); it commands nothing itself.

    hearth-fit.py QUEUE              fill the station's history, rebuild the record, fit, test, say, write hearth/fit.json
    hearth-fit.py QUEUE --no-fetch   the same from the weather already kept
    hearth-fit.py QUEUE --station K  another station's weather than the hold's (state.json's outside_station)
    hearth-fit.py QUEUE --events     every stretch the balance does not describe, a line each
    hearth-fit.py QUEUE --record F   the cleaned record as well, a line each ten minutes (the report's pictures)
    hearth-fit.py QUEUE --out F      the fit to F and not to hearth/fit.json: the hold does not see it

Paul, 27 November 2026: "We currently have been seeing a week of activity of heating, can we find better
more fitting values for heatcapacity and thermal mass and thermal rates measurements and timeconstants.
Sometimes we open the door, and sometimes we bake, so there are data inconsistencies, but in general we
have the delta T to outside." And: "a more accurate temperature source is KBFI (Boeing Field) -- the
nearest ASOS".

THE BALANCE is the one the hold works from, with the sun added:

    C dT/dt = P + P0 + S x sun - UA (T - To)

T the room (its probes), To the outside (the station's observation), P the fleet's watts (the power
model), P0 the heat nothing reads, sun an index of the sunshine at the station (the sun's height, its
sine, times what the cloud leaves: 0 at night and under a full overcast, about 0.37 at a clear November
noon here), S the watts a whole index's sun brings in, UA the watts lost a degree, C the joules a degree.

HOW IT IS FITTED, AND WHY NOT AS BEFORE. The step of 17 November fitted C, UA and P0 by simulating the
room for eleven hours; the steady stretches (hearth_regulator.py) fit UA and P0 from the hours the room
stood still. Both are right about what they see and blind to the rest. Here a KALMAN FILTER carries the
room from one ten-minute line to the next by the balance, corrects it by the probes, and the four numbers
are moved until the filter's surprises are smallest (the prediction-error method; Madsen and Holst
1995, Bacher and Madsen 2011). Every hour counts, the still ones and the moving ones.

THE DOOR, THE OVEN, AND THE PROBES' OWN FAULTS. A surprise counts by its square up to 1.5 standard
deviations and in proportion beyond (Huber's loss), so one wild ten minutes cannot drag the figures.
Then the stretches whose surprise passed four robust standard deviations are taken out and the fit is
made again: a door left open (the room falls degrees in twenty minutes and is back within the hour), an
oven, the probe machine starting (its counters read cold and warm with it; three hours after each start
are left out before any fit), and one probe jumping by itself while the other does not (that probe is
left out of that line; the counter C2EA does it about every four hours and twenty minutes).

BELIEVED, OR NOT. The record is cut in two halves by time. Each half is fitted alone and made to predict
the other, 1, 3, 6 and 12 hours ahead from each hour, with the watts and the weather as they were; the
figures the hold is using are made to predict the same hours. The new figures are believed, and the
hold takes them, only when there are four days, they fall inside sane bounds, and in BOTH halves they
predict six hours ahead no worse than the figures in use.

THE WEATHER. The station's whole history comes from the Iowa Environmental Mesonet's archive of the
ASOS observations (the same reports the weather service serves, kept for years), so no hour is lost if
this is not run for a week; the weather service's own latest observations, kept by the hold in
outside.tsv, fill the last hour. Kept in QUEUE/hearth/weather-STATION.tsv. The requests carry nothing of
this house: a generic client name and the station's code.
"""
import bisect
import calendar
import csv
import importlib.util
import io
import json
import math
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("hearth_house", os.path.join(HERE, "hearth-house.py"))
house = importlib.util.module_from_spec(_s)
_s.loader.exec_module(house)

B = 600                       # seconds a line
R_PROBE = 0.03 ** 2           # the probes' own noise, C^2: two counters reading in tenths, ten minutes' median
HUBER = 1.5
EVENT_Z = 4.0                 # a surprise this many robust standard deviations out is an event
BOOT_S = 3 * 3600             # the probe machine's first three hours are its counters warming
WANT_HOURS = 96
WANT_SIX_C = 1.0              # the most a half's fit may miss the other half by, six hours ahead (rms): the figures
                              # in use before 27 November missed by 1.02 and 1.47 on this test, the fit by 0.75 and 0.78
BOUNDS = {"C": (1e6, 40e6), "UA": (20.0, 400.0), "P0": (-500.0, 3000.0), "S": (-500.0, 5000.0)}
# Where the stations are, for the sun's height. A station not here is asked of the weather service once.
STATIONS = {"KBFI": (47.5455, -122.3147, "Boeing Field (KBFI)"), "KSEA": (47.4447, -122.3144, "SeaTac airport (KSEA)")}
COVER = {"CLR": 0.0, "SKC": 0.0, "NCD": 0.0, "NSC": 0.0, "FEW": 0.2, "SCT": 0.45, "BKN": 0.75, "OVC": 1.0, "VV": 1.0}


def med(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


# ---- the weather ---------------------------------------------------------------------------------

def where(station):
    if station in STATIONS:
        return STATIONS[station]
    try:
        req = urllib.request.Request("https://api.weather.gov/stations/%s" % station, headers={"User-Agent": "orrery-hearth"})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
        lon, lat = d["geometry"]["coordinates"][:2]
        return lat, lon, d["properties"].get("name") or station
    except Exception:
        return 47.55, -122.31, station


def weather(q, station, since, fetch):
    """{epoch: (degrees C, cloud 0..1 or None)} for the station, and what to say. The archive is asked
    from the day before `since`; what it gives is kept, merged with what was kept, so a failed fetch
    loses nothing."""
    path = os.path.join(q, "hearth", "weather-%s.tsv" % station)
    obs, said = {}, []
    try:
        for l in open(path):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 2 and w[0].isdigit():
                obs[int(w[0])] = (float(w[1]), float(w[2]) if len(w) > 2 and w[2] else None)
    except OSError:
        pass
    had = len(obs)
    if fetch:
        a, b = time.gmtime(since - 86400), time.gmtime(time.time() + 86400)
        ident = station[1:] if len(station) == 4 and station.startswith("K") else station
        url = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=%s&data=tmpc&data=skyc1&data=skyc2&data=skyc3"
               "&year1=%d&month1=%d&day1=%d&year2=%d&month2=%d&day2=%d&tz=Etc/UTC&format=onlycomma&latlon=no&missing=M"
               "&trace=T&direct=no&report_type=3&report_type=4") % (ident, a.tm_year, a.tm_mon, a.tm_mday, b.tm_year, b.tm_mon, b.tm_mday)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "orrery-hearth"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8", "replace")
            n = 0
            for row in csv.DictReader(io.StringIO(text)):
                if row.get("tmpc") in (None, "", "M"):
                    continue
                t = calendar.timegm(time.strptime(row["valid"], "%Y-%m-%d %H:%M"))
                layers = [COVER[row[k]] for k in ("skyc1", "skyc2", "skyc3") if row.get(k) in COVER]
                obs[t] = (float(row["tmpc"]), max(layers) if layers else None)
                n += 1
            if not n:
                said.append("the archive gave no observation of %s (%s)" % (station, text.strip().splitlines()[0][:80] if text.strip() else "empty"))
        except Exception as e:
            said.append("the archive's fetch of %s failed (%s); using what was kept" % (station, str(e)[:100] or type(e).__name__))
    # The hold's own latest observations of the same station fill the newest hour.
    try:
        for l in open(os.path.join(q, "hearth", "outside.tsv")):
            w = l.rstrip("\n").split("\t")
            if len(w) >= 5 and w[4] == station:
                obs.setdefault(int(w[2]), (float(w[1]), None))
    except (OSError, ValueError):
        pass
    if fetch and len(obs) > had:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".new", "w") as f:
            f.write("#t\tc\tcloud\n")
            for t in sorted(obs):
                f.write("%d\t%.2f\t%s\n" % (t, obs[t][0], "" if obs[t][1] is None else "%.2f" % obs[t][1]))
        os.replace(path + ".new", path)
    return obs, had, said


def elevation(t, lat, lon):
    """The sun's height in degrees at epoch t (the almanac's short formulas, good to a few tenths)."""
    d = t / 86400.0 + 2440587.5 - 2451545.0
    g = math.radians((357.529 + 0.98560028 * d) % 360)
    lam = math.radians(((280.459 + 0.98564736 * d) % 360) + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.00000036 * d)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ha = math.radians(((18.697374558 + 24.06570982441908 * d) % 24) * 15 + lon) - ra
    la = math.radians(lat)
    return math.degrees(math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha)))


# ---- the record ----------------------------------------------------------------------------------

def record(q, obs, lat, lon):
    """Ten-minute lines: t, the probes, the fleet's watts, the outside, the sun, the probe machine's uptime."""
    boxes = (json.load(open(os.path.join(HERE, "plans", "power.json"))) or {}).get("boxes", {})
    reg = house_probes(q)
    rooms = {k for k, p in reg.items() if p.get("role") == "room"}
    carriers = {p.get("machine") for k, p in reg.items() if k in rooms}
    W, R, UP = {}, {}, {}
    for m, s in house.samples(q):
        b = int(s["t"] // B)
        w = house.wall(boxes.get(m), s)
        if w is not None:
            W.setdefault(b, {}).setdefault(m, []).append(w)
        if m in carriers and "up" in s:
            UP[b] = min(UP.get(b, 1e18), s["up"])
        for k, v in s.items():
            if k in rooms and not house.not_a_reading(v):
                R.setdefault(b, {}).setdefault(k, []).append(v)
    ts = sorted(obs)
    temps = {"t": ts, "v": [obs[t][0] for t in ts]}
    clouds = [(t, obs[t][1]) for t in ts if obs[t][1] is not None]
    cts = [c[0] for c in clouds]
    rows = []
    for b in sorted(set(R) | set(W)):
        t = b * B + B // 2
        cl = clouds[max(0, bisect.bisect_right(cts, t) - 1)][1] if clouds else 0.5
        el = elevation(t - B // 2, lat, lon)
        rows.append({"t": t, "To": house.at(temps, t, 2 * 3600), "P": sum(sum(v) / len(v) for v in W.get(b, {}).values()),
                     "machines": len(W.get(b, {})), "probes": {k: med(v) for k, v in R.get(b, {}).items()},
                     "up": UP.get(b), "sun": max(0.0, math.sin(math.radians(el))) * (1 - 0.75 * cl)})
    return rows, sorted(rooms)


def house_probes(q):
    try:
        return json.load(open(os.path.join(q, "hearth", "probes.json"))) or {}
    except (OSError, ValueError):
        return {}


def clean(rows, keys):
    """The room, one number a line. Each probe keeps its usual place against the others (a running median
    of its difference from their mean, half a day either side); a probe that stands 0.35 C from its own
    neighbours of the half hour either side while another does not is jumping by itself and is left out of
    that line; if every probe moves, the room moved. Marks 'boot' and 'gap' lines, which no fit reads."""
    for r in rows:
        ps = r["probes"]
        r["mean"] = sum(ps.values()) / len(ps) if ps else None
    for i, r in enumerate(rows):
        near = rows[max(0, i - 72):i + 73]
        r["off"] = {k: med([x["probes"][k] - x["mean"] for x in near if len(x["probes"]) == len(keys) and k in x["probes"]] or [0.0]) for k in keys}
    for i, r in enumerate(rows):
        ps = r["probes"]
        alone = set()
        if len(keys) > 1:
            for k in ps:
                nb = [rows[j]["probes"][k] for j in range(max(0, i - 3), min(len(rows), i + 4)) if j != i and k in rows[j]["probes"]]
                if nb and abs(ps[k] - med(nb)) > 0.35:
                    alone.add(k)
            if alone and len(alone) == len(ps):
                alone = set()           # all moved together: the room moved
        good = [k for k in ps if k not in alone]
        r["room"] = sum(ps[k] - r["off"][k] for k in good) / len(good) if good else None
        r["left_out"] = sorted(alone)
        r["why"] = None
        if r["up"] is not None and r["up"] < BOOT_S:
            r["why"] = "boot"
        elif r["room"] is None or r["To"] is None or not r["machines"]:
            r["why"] = "gap"
    # Lines after the probe machine's start, before its first sample that says so, read the same cold.
    for i, r in enumerate(rows):
        if r["why"] == "boot":
            j = i - 1
            while j >= 0 and rows[j]["why"] is None and rows[i]["t"] - rows[j]["t"] <= (r["up"] or 0) + B:
                rows[j]["why"] = "boot"
                j -= 1
    i0 = next((i for i, r in enumerate(rows) if r["why"] is None), len(rows))
    return rows[i0:]


# ---- the filter ----------------------------------------------------------------------------------

def kf(p, rows, mask, keep=False):
    """One lump, one state: the room. Returns the Huber-weighted negative log likelihood of the
    surprises, and if keep the filtered room and the standardised surprise of each line."""
    C, UA, P0, S, q = p["C"], p["UA"], p["P0"], p["S"], p["q"]
    x, var = rows[0]["room"], 0.01
    nll, xs, zs = 0.0, [x], [None]
    for k in range(1, len(rows)):
        r0, r1 = rows[k - 1], rows[k]
        dt = r1["t"] - r0["t"]
        a = math.exp(-UA / C * dt)
        settle = r0["To"] + (r0["P"] + P0 + S * r0["sun"]) / UA
        x = settle + (x - settle) * a
        var = a * a * var + q * dt
        z = None
        if r1["why"] is None and not mask[k]:
            s2 = var + R_PROBE
            nu = r1["room"] - x
            g = var / s2
            x, var = x + g * nu, var * (1 - g)
            z = nu / math.sqrt(s2)
            nll += math.log(s2) + (z * z if abs(z) <= HUBER else 2 * HUBER * abs(z) - HUBER * HUBER)
        xs.append(x)
        zs.append(z)
    return (nll, xs, zs) if keep else nll


def nelder(f, x0, step, iters=2500, tol=1e-8):
    n = len(x0)
    pts = [list(x0)] + [[x0[j] + (step[j] if j == i else 0.0) for j in range(n)] for i in range(n)]
    vals = [f(p) for p in pts]
    for it in range(iters):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if it > 60 and abs(vals[-1] - vals[0]) < tol * (abs(vals[0]) + 1.0):
            break
        c = [sum(p[j] for p in pts[:-1]) / n for j in range(n)]
        xr = [2 * c[j] - pts[-1][j] for j in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [3 * c[j] - 2 * pts[-1][j] for j in range(n)]
            fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [(c[j] + pts[-1][j]) / 2 for j in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = [(pts[0][j] + pts[i][j]) / 2 for j in range(n)]
                    vals[i] = f(pts[i])
    i = min(range(n + 1), key=lambda i: vals[i])
    return pts[i], vals[i]


def fit(rows, mask, sun=True, starts=None):
    """The figures that make the filter least surprised. C, UA and q are fitted by their logarithms."""
    starts = starts or [{"C": 5.5e6, "UA": 70.0, "P0": 300.0, "S": 800.0}, {"C": 8e6, "UA": 50.0, "P0": 0.0, "S": 0.0},
                        {"C": 3e6, "UA": 110.0, "P0": 900.0, "S": 1500.0}]

    def unpack(v):
        return {"C": math.exp(v[0]), "UA": math.exp(v[1]), "P0": v[2], "q": math.exp(v[3]), "S": v[4] if sun else 0.0}

    def cost(v):
        p = unpack(v)
        if not (BOUNDS["C"][0] / 3 < p["C"] < BOUNDS["C"][1] * 3 and 5 < p["UA"] < 2000):
            return 1e12
        return kf(p, rows, mask)
    best = None
    for s in starts:
        v0 = [math.log(s["C"]), math.log(s["UA"]), s["P0"], math.log(s.get("q", 1.7e-5)), s.get("S", 0.0)]
        st = [0.4, 0.4, 200.0, 1.0, 400.0]
        if not sun:
            v0, st = v0[:4] + [0.0], st[:4] + [0.0]
        v, f = nelder(cost, v0, st)
        if best is None or f < best[1]:
            best = (unpack(v), f)
    best[0]["nll"] = best[1]
    return best[0]


def events(rows, zs):
    """The lines whose surprise passed EVENT_Z robust standard deviations, twenty minutes either side, as a
    mask, and the stretches they make. A stretch is 'cold' if the room first went under the filter's
    expectation (a door, a window), 'warm' if over (an oven, the sun through a window, people)."""
    got = sorted(abs(z) for z in zs if z is not None)
    sd = med(got) / 0.6745 if got else 1.0
    mask = [False] * len(rows)
    for k, z in enumerate(zs):
        if z is not None and abs(z) > EVENT_Z * sd:
            for j in range(max(0, k - 2), min(len(rows), k + 3)):
                mask[j] = True
    out, k = [], 0
    while k < len(rows):
        if mask[k]:
            j = k
            while j + 1 < len(rows) and mask[j + 1]:
                j += 1
            first = next((zs[i] for i in range(k, j + 1) if zs[i] is not None and abs(zs[i]) > EVENT_Z * sd), 0.0)
            rs = [rows[i]["room"] for i in range(k, j + 1) if rows[i]["room"] is not None]
            out.append({"from": rows[k]["t"] - B // 2, "to": rows[j]["t"] + B // 2, "kind": "cold" if first < 0 else "warm",
                        "low": min(rs) if rs else None, "high": max(rs) if rs else None})
            k = j + 1
        else:
            k += 1
    return mask, out, sd


def predict(p, rows, mask, lo, hi, horizons=(1, 3, 6, 12)):
    """From each hour in [lo, hi), the room run forward by the balance alone with the watts and weather as
    they were: (rms, mean miss, how many) at each horizon, the miss as the room less the prediction."""
    _, xs, _ = kf(p, rows, mask, keep=True)
    C, UA, P0, S = p["C"], p["UA"], p["P0"], p["S"]
    err = {h: [] for h in horizons}
    for k0 in range(0, len(rows) - 1, 3600 // B):
        if not (lo <= rows[k0]["t"] < hi) or mask[k0] or rows[k0]["why"]:
            continue
        x = xs[k0]
        for k in range(k0 + 1, min(len(rows), k0 + 1 + max(horizons) * 3600 // B)):
            r0 = rows[k - 1]
            settle = r0["To"] + (r0["P"] + P0 + S * r0["sun"]) / UA
            x = settle + (x - settle) * math.exp(-UA / C * (rows[k]["t"] - r0["t"]))
            h = (rows[k]["t"] - rows[k0]["t"]) / 3600.0
            for hh in horizons:
                if abs(h - hh) < 0.01 and rows[k]["why"] is None and not mask[k]:
                    err[hh].append(rows[k]["room"] - x)
    return {str(h): [round(math.sqrt(sum(e * e for e in v) / len(v)), 3), round(sum(v) / len(v), 3), len(v)] for h, v in err.items() if v}


def days(rows, mask, C, S):
    """THE DAYS' OWN BALANCE, a cross-check that needs no filter: over a whole day the room's heat hardly
    changes, so P + C dT/dt + S sun = UA (T - To) - P0 a day a point. Days with nine lines in ten read."""
    pts, t = [], rows[0]["t"]
    lt = time.localtime(t)
    t = t - lt.tm_hour * 3600 - lt.tm_min * 60 - lt.tm_sec + 86400
    while t + 86400 <= rows[-1]["t"] + B:
        w = [r for r in rows if t <= r["t"] < t + 86400 and r["why"] is None]
        if len(w) >= 0.85 * 86400 / B:
            still = [r for r, m in zip(rows, mask) if t <= r["t"] < t + 86400 and r["why"] is None and not m]
            head = [r["room"] for r in still if r["t"] < t + 7200] or [w[0]["room"]]
            tail = [r["room"] for r in still if r["t"] >= t + 86400 - 7200] or [w[-1]["room"]]
            slope = (sum(tail) / len(tail) - sum(head) / len(head)) / (22 * 3600)
            pts.append({"t": t, "P": sum(r["P"] for r in w) / len(w), "over": sum(r["room"] - r["To"] for r in w) / len(w),
                        "sun": sum(r["sun"] for r in w) / len(w), "store_w": C * slope})
        t += 86400
    if len(pts) < 4:
        return {"n": len(pts), "rows": pts}
    xs = [d["over"] for d in pts]
    ys = [d["P"] + d["store_w"] + S * d["sun"] for d in pts]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    ua = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - ua * mx
    s2 = sum((y - a - ua * x) ** 2 for x, y in zip(xs, ys)) / (n - 2)
    return {"n": n, "ua_w_c": ua, "p0_w": -a, "se_ua": math.sqrt(s2 / sxx), "se_p0": math.sqrt(s2 * (1 / n + mx * mx / sxx)), "rows": pts}


def doors(rows, evs, xs):
    """A cold stretch whose room fell 2 C or more within forty minutes: how far, and how fast the room came
    back. The way back is the air being warmed again by the walls and the furniture, which hold their heat
    through a door's few minutes: the room's FAST time constant, which one lump does not have. It is
    measured against xs, where the filter, which does not read the probes through an event, says the
    room would stand without the door: the hold changes the watts while the air comes back, and a way back
    measured against the room before the door counted that too (17 to 47 minutes for a made-up 25)."""
    out = []
    at = {r["t"]: i for i, r in enumerate(rows)}
    for e in evs:
        if e["kind"] != "cold":
            continue
        k = next((i for i, r in enumerate(rows) if r["t"] >= e["from"]), None)
        if k is None:
            continue
        before = [rows[i]["room"] for i in range(max(0, k - 7), k) if rows[i]["why"] is None and rows[i]["room"] is not None]
        span = [i for i in range(k, len(rows)) if rows[i]["t"] <= e["to"] + 3600 and rows[i]["room"] is not None and rows[i]["why"] is None]
        if not before or not span:
            continue
        base = med(before)
        lo = min(span, key=lambda i: rows[i]["room"])
        drop = base - rows[lo]["room"]
        start = next((i for i in span if base - rows[i]["room"] >= 0.3 * drop), lo)
        if drop < 2.0 or rows[lo]["t"] - rows[start]["t"] > 2400 or any(d["low_t"] == rows[lo]["t"] for d in out):
            continue          # too small, too slow, or a door already counted (two stretches can share one lowest line)
        pts = [((rows[i]["t"] - rows[lo]["t"]) / 60.0, xs[i] - rows[i]["room"]) for i in range(lo, min(len(rows), lo + 13))
               if rows[i]["why"] is None and xs[i] - rows[i]["room"] > 0.15]
        tau = None
        if len(pts) >= 3:
            n = len(pts)
            mx, my = sum(p[0] for p in pts) / n, sum(math.log(p[1]) for p in pts) / n
            sl = sum((p[0] - mx) * (math.log(p[1]) - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts)
            tau = -1 / sl if sl < 0 else None
        out.append({"t": rows[start]["t"], "low_t": rows[lo]["t"], "before_c": round(base, 2), "low_c": round(rows[lo]["room"], 2), "drop_c": round(drop, 2),
                    "fell_min": round((rows[lo]["t"] - rows[start]["t"]) / 60 + 10), "back_tau_min": round(tau) if tau else None})
    return out


def verdict(hours, best, halves, in_use_fitted):
    """Why the fit is not to be believed: [] when it is. Four days; every figure inside its bounds; each
    half, fitted alone, predicting the other six hours ahead within WANT_SIX_C; and, WHEN THE FIGURES IN USE
    ARE NOT THEMSELVES A FIT OF THIS RECORD, no worse than they do. Figures fitted to the whole record have
    seen the half they are tested on, and a half's fit, which has not, would lose to them for that alone:
    the first run after the hold took a fit refused the next one for exactly this (27 November, 08:37)."""
    six = lambda d: d.get("6", [None])[0]
    why = []
    if hours < WANT_HOURS:
        why.append("%.0f hours where %d are wanted" % (hours, WANT_HOURS))
    for k, (a, b) in BOUNDS.items():
        if not a <= best[k] <= b:
            why.append("%s %.3g outside %.3g to %.3g" % (k, best[k], a, b))
    for h in halves:
        if six(h["test"]) is None or six(h["test"]) > WANT_SIX_C:
            why.append("fitted on the %s half it misses the other by %s C six hours ahead, where %.1f is the most allowed" % (
                h["fitted_on"], "?" if six(h["test"]) is None else "%.2f" % six(h["test"]), WANT_SIX_C))
        elif not in_use_fitted and six(h["in_use_test"]) is not None and six(h["test"]) > six(h["in_use_test"]):
            why.append("fitted on the %s half it predicts six hours ahead no better than the figures in use" % h["fitted_on"])
    return why


def in_use(q):
    """The figures the hold is using now, from its last plan: C, UA, and the other heat it implies (the
    steady stretches' line, when UA is theirs; nothing, when UA is a figure)."""
    try:
        b = json.load(open(os.path.join(q, "hearth", "plan.json"))).get("budget") or {}
    except (OSError, ValueError):
        b = {}
    if b.get("c_from", "").startswith("the week's fit"):
        f = b.get("house") or {}
        return {"C": b["c_mj_c"] * 1e6, "UA": b["ua_w_c"], "P0": f.get("p0_w", 0.0), "S": f.get("sun_w", 0.0), "q": 1.7e-5, "from": "the week's fit before this one"}
    p0 = (b.get("fit") or {}).get("p0_w", 0.0) if "steady" in b.get("ua_from", "") else 0.0
    return {"C": (b.get("c_mj_c") or 4.2) * 1e6, "UA": b.get("ua_w_c") or 120.0, "P0": p0, "S": 0.0, "q": 1.7e-5, "from": b.get("ua_from") or "the figures in the code"}


def main(argv):
    if len(argv) < 2 or argv[1].startswith("-"):
        print(__doc__)
        return 2
    q = argv[1]
    t_run = time.time()
    st = {}
    try:
        st = json.load(open(os.path.join(q, "hearth", "state.json")))
    except (OSError, ValueError):
        pass
    station = (argv[argv.index("--station") + 1].upper() if "--station" in argv else st.get("outside_station")) or "KBFI"
    lat, lon, name = where(station)
    kept = sorted(x[:8] for d in os.listdir(os.path.join(q, "telemetry")) if os.path.isdir(os.path.join(q, "telemetry", d))
                  for x in os.listdir(os.path.join(q, "telemetry", d)) if x.endswith(".log") and x[:8].isdigit())
    since = calendar.timegm(time.strptime(kept[0], "%Y%m%d")) if kept else time.time() - 14 * 86400
    obs, had, said = weather(q, station, since, "--no-fetch" not in argv)
    for s in said:
        print(s)
    rows, keys = record(q, obs, lat, lon)
    rows = clean(rows, keys)
    if len(rows) < 6 * 24:
        print("fewer than a day of lines with the room, the outside and the watts: nothing is fitted")
        return 1
    stamp = lambda t: time.strftime("%a %d %b %H:%M", time.localtime(t))
    left = sum(1 for r in rows if r["left_out"])
    print("the record: %s to %s, %.1f days, %d lines; the outside from %s, %d observations (%d before this run); room probes %s" % (
        stamp(rows[0]["t"]), stamp(rows[-1]["t"]), (rows[-1]["t"] - rows[0]["t"]) / 86400, len(rows), name, len(obs), had, ", ".join(k[5:-2] for k in keys)))
    print("    %d lines after the probe machine started and %d gaps are not read; one probe was left out of %d lines for jumping by itself" % (
        sum(1 for r in rows if r["why"] == "boot"), sum(1 for r in rows if r["why"] == "gap"), left))
    none = [False] * len(rows)
    first_fit = fit(rows, none)
    _, xs, zs = kf(first_fit, rows, none, keep=True)
    mask, evs, sd = events(rows, zs)
    best = fit(rows, mask, starts=[dict(first_fit), {"C": 5.5e6, "UA": 70.0, "P0": 300.0, "S": 800.0}])
    plain = fit(rows, mask, sun=False, starts=[dict(best), {"C": 5.5e6, "UA": 70.0, "P0": 300.0}])
    tau_h = best["C"] / best["UA"] / 3600
    print("%d stretches the balance does not describe (%d cold, %d warm), %d lines, are left out of the fit" % (
        len(evs), sum(1 for e in evs if e["kind"] == "cold"), sum(1 for e in evs if e["kind"] == "warm"), sum(mask)))
    if "--events" in argv:
        for e in evs:
            print("    %-4s %s to %s   the room %.1f to %.1f C" % (e["kind"], stamp(e["from"]), time.strftime("%H:%M", time.localtime(e["to"])), e["low"], e["high"]))
    print("THE FIT: C = %.2f MJ/C, UA = %.1f W/C, P0 = %.0f W, the sun %.0f W an index (%.0f W at a clear noon now), tau = C/UA = %.1f hours" % (
        best["C"] / 1e6, best["UA"], best["P0"], best["S"], best["S"] * 0.37, tau_h))
    print("    without the sun: C = %.2f MJ/C, UA = %.1f W/C, P0 = %.0f W; the sun's term is worth %.1f in the log likelihood" % (
        plain["C"] / 1e6, plain["UA"], plain["P0"], plain["nll"] - best["nll"]))
    # the two halves, each fitted alone and made to predict the other
    mid = (rows[0]["t"] + rows[-1]["t"]) / 2
    km = next(i for i, r in enumerate(rows) if r["t"] >= mid)
    old = in_use(q)
    halves = []
    for name_h, fit_rows, fit_mask, lo, hi in (("first", rows[:km], mask[:km], mid, rows[-1]["t"] + 1), ("second", rows[km:], mask[km:], rows[0]["t"], mid)):
        p = fit(fit_rows, fit_mask, starts=[dict(best)])
        halves.append({"fitted_on": name_h, "C_mj_c": p["C"] / 1e6, "ua_w_c": p["UA"], "p0_w": p["P0"], "sun_w": p["S"],
                       "test": predict(p, rows, mask, lo, hi), "in_use_test": predict(old, rows, mask, lo, hi)})
    print("THE TEST: each half fitted alone, predicting the other; the miss in C at 1, 3, 6, 12 hours (rms, and the mean: + the room warmer than said)")
    for h in halves:
        f = lambda d: "  ".join("%.2f (%+.2f)" % tuple(d[k][:2]) for k in ("1", "3", "6", "12") if k in d)
        print("    fitted on the %-6s half (C %.2f, UA %.1f, P0 %.0f, sun %.0f): %s" % (h["fitted_on"], h["C_mj_c"], h["ua_w_c"], h["p0_w"], h["sun_w"], f(h["test"])))
        print("    the figures in use (C %.2f, UA %.1f, P0 %.0f)%s: %s%s" % (old["C"] / 1e6, old["UA"], old["P0"], " " * 12, f(h["in_use_test"]),
              "   (a fit of this record: they have seen these hours)" if old["from"].startswith(("the week's fit", "the fit of")) else ""))
    dd = days(rows, mask, best["C"], best["S"])
    if "ua_w_c" in dd:
        print("THE DAYS' OWN BALANCE (%d days): UA = %.1f +- %.1f W/C, P0 = %.0f +- %.0f W" % (dd["n"], dd["ua_w_c"], dd["se_ua"], dd["p0_w"], dd["se_p0"]))
    _, xs, _ = kf(best, rows, mask, keep=True)
    dr = doors(rows, evs, xs)
    taus = [d["back_tau_min"] for d in dr if d["back_tau_min"]]
    for d in dr:
        print("    a door: %s, the room %.1f to %.1f C in %d min, back with a time constant of %s min" % (
            stamp(d["t"]), d["before_c"], d["low_c"], d["fell_min"], d["back_tau_min"] or "?"))
    hours = (rows[-1]["t"] - rows[0]["t"]) / 3600
    fitted_before = old["from"].startswith(("the week's fit", "the fit of"))
    why = verdict(hours, best, halves, fitted_before)
    doc = {"t": t_run, "made": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t_run)), "station": station, "station_name": name,
           "from": rows[0]["t"], "to": rows[-1]["t"], "hours": round(hours, 1), "lines": len(rows), "probes": keys,
           "c_mj_c": round(best["C"] / 1e6, 3), "ua_w_c": round(best["UA"], 2), "p0_w": round(best["P0"], 1), "sun_w": round(best["S"], 1),
           "tau_h": round(tau_h, 2), "q": best["q"], "nll": best["nll"],
           "without_sun": {"c_mj_c": plain["C"] / 1e6, "ua_w_c": plain["UA"], "p0_w": plain["P0"], "nll": plain["nll"]},
           "in_use": {"c_mj_c": old["C"] / 1e6, "ua_w_c": old["UA"], "p0_w": old["P0"], "from": old["from"], "a_fit_of_this_record": fitted_before},
           "halves": halves, "days": dd, "doors": dr, "door_tau_min": med(taus) if taus else None,
           "events": evs, "event_sd": sd, "believed": not why, "why_not": why,
           "fit_s": round(time.time() - t_run, 1)}
    dest = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(q, "hearth", "fit.json")
    with open(dest + ".new", "w") as f:
        json.dump(doc, f, indent=1)
    os.replace(dest + ".new", dest)
    if "--record" in argv:
        path = argv[argv.index("--record") + 1]
        with open(path, "w") as f:
            f.write("#t\troom_c\toutside_c\tfleet_w\tsun\twhy\tfiltered_c\t%s\n" % "\t".join(k[5:-2] for k in keys))
            for r, m, x in zip(rows, mask, xs):
                f.write("%d\t%s\t%s\t%.0f\t%.3f\t%s\t%.3f\t%s\n" % (r["t"], "" if r["room"] is None else "%.3f" % r["room"], "" if r["To"] is None else "%.2f" % r["To"],
                        r["P"], r["sun"], r["why"] or ("event" if m else ""), x, "\t".join("%.2f" % r["probes"][k] if k in r["probes"] else "" for k in keys)))
    if "--out" in argv:
        print("written to %s; the hold does not read it" % dest)
    elif why:
        print("NOT BELIEVED, and the hold keeps its figures: " + "; ".join(why))
    else:
        print("BELIEVED: the hold takes C %.2f MJ/C, UA %.1f W/C (unless a person set one), the other heat %.0f W and the sun, at its next pass (hearth/fit.json)" % (
            best["C"] / 1e6, best["UA"], best["P0"]))
    print("    (%.0f s)" % (time.time() - t_run))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
