#!/usr/bin/env python3
"""hearth-hold-check: the hold, the controller's second law (tools/hearth_regulator.py), proved on a made-up
fleet. No machine is asked anything: the queue's command and the power orders are stand-ins that write down
what they were told, the room's probes and the fleet's watts are numbers handed in, and the law's memory is
a scratch directory.

    python3 tools/hearth-hold-check.py          ends PASSED, or says which claim failed

The made-up fleet has the real machines' names, so the real power model and the real order of preference
apply: saskatchewan carries the probes; calber, whitewolf and boburner have cards; bosporus and jaguaribe
are the two that spend most energy on a job; calber and bosporus are known to wake by the packet.
"""
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hearth as H  # noqa: E402
import hearth_regulator as R  # noqa: E402

FAILED = []
TOLD = []


def claim(ok, words, more=""):
    print("%s  %s%s" % ("ok" if ok else "FAILED:", words, "" if ok else "   " + str(more)))
    if not ok:
        FAILED.append(words)


H.run_queue = lambda q, *a: (TOLD.append(("queue",) + a), (True, "done"))[1]
H.power_order = lambda q, name, what: (TOLD.append(("power", name, what)), 0)[1]

WOL = {"calber": True, "bosporus": True}
CARDS = ("calber", "whitewolf", "boburner")
WATTS = {"saskatchewan": 125, "calber": 260, "whitewolf": 200, "boburner": 205, "bosporus": 230, "jaguaribe": 240, "columbia": 15}


def fleet(paused=(), off=(), bench=()):
    ms = {}
    for name, w in WATTS.items():
        lanes = [{"name": name, "caps": ["cpu"], "paused": name in paused}]
        cards = [{"name": name + "-cuda", "caps": ["cuda"], "lane_of": name, "paused": name + "-cuda" in paused}] if name in CARDS else []
        gone = name in off or name in bench
        ms[name] = {"name": name, "cpu": [] if gone else lanes, "card": [] if gone else cards, "bench": gone, "target": "user@" + name,
                    "poweroff": "doas -n /sbin/poweroff", "special": "", "wall_w": None if name in off else w, "fresh": name not in off,
                    "cpu_w": None, "gpu_w": None, "box": {}, "mine": {}, "in_hand": []}
    return ms


def scratch(target=26.7, held=(), offed=(), spare=("bosporus", "jaguaribe"), since=10000.0, slope=0.0, room=26.7, wol=WOL, orders=None):
    q = tempfile.mkdtemp(prefix="hold-check-")
    os.makedirs(os.path.join(q, "hearth"))
    t = time.time()
    if orders:
        json.dump({n: dict(o, t=t - o["ago"], done=t - o["ago"] + 1200) for n, o in orders.items()}, open(H.hp(q, "power.json"), "w"))
    json.dump({n: {"mac": "02:00:00:00:00:%02x" % i, "wol": wol.get(n)} for i, n in enumerate(WATTS)}, open(H.hp(q, "machines.json"), "w"))
    json.dump({"wh_a_job": {"columbia": 3.3, "saskatchewan": 8.7, "boburner": 11.3, "calber": 18.7, "whitewolf": 22.3, "jaguaribe": 37.6, "bosporus": 46.4}},
              open(H.hp(q, "energy.json"), "w"))
    # An hour of looks behind this one, on the slope asked for, and each probe at its usual place.
    rows = [[t - 3600 + i * 300, room - slope * (3600 - i * 300) / 3600] for i in range(12)]
    devs = [[t - 3600 + i * 300, {"room.a.c": 0.3, "room.b.c": -0.3}] for i in range(12)]
    hist = [[t - 3600 + i * 300, {"room.a.c": rows[i][1] + 0.3, "room.b.c": rows[i][1] - 0.3}] for i in range(12)]
    json.dump({"held": list(held), "offed": list(offed), "spare": list(spare), "last_change_t": t - since, "rows": rows, "pdevs": devs, "phist": hist},
              open(H.hp(q, "hold.json"), "w"))
    st = {"mode": "act", "target_c": target, "set": {"power": "on"}, "held": {}}
    return q, st, t


def look(room_a, room_b, ms, act=True, out=8.0, was=None, **kw):
    """One look with the two probes reading room_a and room_b; `was` is where the room stood over the hour before, where that is not their mean."""
    del TOLD[:]
    q, st, t = scratch(room=(room_a + room_b) / 2 if was is None else was, **kw)
    if "power" in kw.get("settings", {}):
        st["set"].update(kw["settings"])
    ps = [{"key": "room.a.c", "role": "room", "ok": True, "c": room_a, "machine": "saskatchewan"},
          {"key": "room.b.c", "role": "room", "ok": True, "c": room_b, "machine": "saskatchewan"}]
    plan = {"outside_c": out, "now_w": float(sum(m["wall_w"] or 0 for m in ms.values()))}
    said = []
    R.look(H, q, st, t, {}, ms, ps, plan, said, act)
    told = list(TOLD)
    shutil.rmtree(q)
    return told, plan, said


def scratch_kw(**kw):
    return kw


# ---- the band
told, plan, said = look(27.0, 26.4, fleet())
claim(told == [] and plan["would"] is None, "on its target with no slope, nothing is done", told)

# ---- too warm: the machine that spends most on a job, and has no card, goes first, and goes whole
told, plan, said = look(27.3, 26.7, fleet())
claim(told == [("power", "bosporus", "off")], "too warm (27.0): bosporus, no card, 46 Wh a job, known to wake, is switched off whole", told)
told, plan, said = look(27.3, 26.7, fleet(), wol={})
claim(len(told) == 1 and told[0][:2] == ("queue", "machine") and told[0][3] == "pause" and told[0][2] in ("bosporus", "jaguaribe"),
      "with no machine known to wake, the step is a lane of a machine without a card taking nothing new, and no machine is powered off", told)
claim(not any(x[0] == "power" for x in told), "a machine not known to wake is never powered off", told)

# ---- the machine that carries the probes
for ms in (fleet(), fleet(off=("bosporus", "jaguaribe", "columbia", "calber", "whitewolf", "boburner"))):
    told, plan, said = look(27.9, 27.5, ms, wol={"saskatchewan": True})
    claim(not any("saskatchewan" in str(x) for x in told), "the machine that carries the probes is neither paused nor powered off, at 27.7 with %d machines on" % sum(1 for m in ms.values() if m["fresh"]), told)

# ---- too cold: a card's lane comes back first; then a card machine is woken before a Supermicro
told, plan, said = look(26.5, 25.9, fleet(paused=("bosporus", "whitewolf-cuda", "columbia")), held=("bosporus", "whitewolf-cuda", "columbia"))
claim(told == [("queue", "machine", "whitewolf-cuda", "resume")], "too cold (26.2) with three lanes held: the card's lane works again first", told)
told, plan, said = look(26.5, 25.9, fleet(off=("calber", "bosporus")), offed=("calber", "bosporus"))
claim(told == [("power", "calber", "on")], "too cold with calber and bosporus off: calber, which has a card, is woken first", told)
told, plan, said = look(26.5, 25.9, fleet(off=("jaguaribe",)))
claim(told == [] and any("SWITCH ON JAGUARIBE" in s for s in said), "too cold, every lane working, and the one machine off is not known to wake: a person is asked, and no packet is sent", (told, said[:3]))

# ---- a machine that did not answer its packet is not asked again for three hours (19 November)
deaf = {"calber": {"what": "on", "ok": False, "ago": 1500, "state": "it did not answer in 20 min"}}
told, plan, said = look(26.5, 25.9, fleet(off=("calber",), paused=("whitewolf-cuda", "whitewolf")), held=("whitewolf-cuda", "whitewolf"), offed=("calber",), orders=deaf)
claim(told == [("queue", "machine", "whitewolf-cuda", "resume")], "too cold, calber off and deaf to its last packet 25 min ago: a lane this law held works again, and calber is not sent another", told)
claim(any("calber did not answer" in s for s in said), "and the log says why calber was passed over", said[:4])
told, plan, said = look(26.5, 25.9, fleet(off=("calber",)), offed=("calber",), orders={"calber": dict(deaf["calber"], ago=4 * 3600)})
claim(told == [("power", "calber", "on")], "four hours after its last packet failed, calber is tried again", told)
told, plan, said = look(26.5, 25.9, fleet(off=("calber",)), offed=("calber",), orders={"calber": {"what": "on", "ok": True, "ago": 1500}})
claim(told == [("power", "calber", "on")], "a packet that was answered last time is no reason to wait", told)

# ---- a lane a person paused is not the law's to resume
told, plan, said = look(26.5, 25.9, fleet(paused=("boburner",)))
claim(not any("boburner" in str(x) for x in told), "a lane a person paused is not resumed", told)

# ---- the pace
told, plan, said = look(27.3, 26.7, fleet(), since=1200.0)
claim(told == [], "too warm, and a change was made twenty minutes ago with a small budget: it waits", told)
told, plan, said = look(27.3, 26.7, fleet(), since=1200.0, slope=0.5)
claim(len(told) == 1, "the same with the room rising half a degree an hour (a budget over 400 W): fifteen minutes is enough", (told, plan.get("budget")))

# ---- the ceiling
told, plan, said = look(27.6, 27.0, fleet(), since=700.0, slope=0.6)
claim(told == [("power", "bosporus", "off")], "at the ceiling (a degree F over the target) and rising, twelve minutes after a change: the largest step among the machines without a card, bosporus whole", told)
told, plan, said = look(27.6, 27.0, fleet(off=("bosporus", "jaguaribe")), since=700.0, slope=0.6, offed=("bosporus",))
claim(told == [("power", "calber", "off")], "the same with both Supermicros already off: calber whole, though it has a card", told)
told, plan, said = look(27.6, 27.0, fleet(), since=300.0, slope=0.6)
claim(told == [], "at the ceiling five minutes after a change: it waits out ten", told)

# ---- one probe's spike
told, plan, said = look(27.0, 27.4, fleet(), was=26.7)          # probe b a degree over its usual place, probe a where it was
claim(abs(plan["budget"]["room_c"] - 26.7) < 0.06 and any("spike" in s for s in said), "a probe that jumps a degree by itself is left out: the room is still read as 26.7", (plan["budget"]["room_c"], said[:2]))
told, plan, said = look(27.1, 27.9, fleet(), since=700.0, was=26.8)
claim(len(told) == 1, "but for the ceiling the hotter reading is believed: with the plain mean at 27.5, heat is shed", (told, plan["budget"]["room_c"]))

# ---- where the room is heading
told, plan, said = look(27.1, 26.5, fleet(paused=("whitewolf-cuda",)), held=("whitewolf-cuda",), slope=-0.5)
claim(told == [("queue", "machine", "whitewolf-cuda", "resume")], "inside the band (26.8) and falling 0.5 C an hour: heat is added now, not at the band's foot", (told, said[:2]))
told, plan, said = look(26.9, 26.3, fleet(), slope=0.5)
claim(len(told) == 1 and told[0][0] == "power" and told[0][2] == "off", "inside the band (26.6) and rising 0.5 C an hour: heat is shed now", (told, said[:2]))
told, plan, said = look(27.0, 26.4, fleet(), slope=0.1)
claim(told == [], "inside the band and drifting a tenth of a degree an hour: nothing", told)

# ---- a machine that is on computes
told, plan, said = look(27.0, 26.4, fleet(bench=("bosporus",)))
claim(told == [("queue", "machine", "bosporus", "add")], "a spare that answers and is not in the queue is put in it", told)
told, plan, said = look(27.3, 26.7, fleet(bench=("bosporus",)), slope=0.2)
claim(told == [("power", "bosporus", "off")], "the same with the room too warm and rising: it is switched off instead", told)

# ---- advise
told, plan, said = look(27.3, 26.7, fleet(), act=False)
claim(told == [] and plan["would"] and "bosporus" in plan["would"]["what"] and any("WOULD" in s for s in said), "not in act: it says what it would do and does nothing", (told, plan["would"]))

# ---- the power switch
del TOLD[:]
q, st, t = scratch(room=27.0)
st["set"]["power"] = "off"
ps = [{"key": "room.a.c", "role": "room", "ok": True, "c": 27.3, "machine": "saskatchewan"}, {"key": "room.b.c", "role": "room", "ok": True, "c": 26.7, "machine": "saskatchewan"}]
plan = {"outside_c": 8.0, "now_w": 1200.0}
R.look(H, q, st, t, {}, fleet(), ps, plan, [], True)
shutil.rmtree(q)
claim(TOLD and not any(x[0] == "power" for x in TOLD), "with the power switch off, too warm is a lane taking nothing new and no machine is powered off", TOLD)

# ---- no probe, no watts
del TOLD[:]
q, st, t = scratch()
plan = {"outside_c": 8.0, "now_w": 1200.0}
R.look(H, q, st, t, {}, fleet(), [], plan, [], True)
claim(TOLD == [], "with no fresh room probe nothing is done", TOLD)
shutil.rmtree(q)

# ---- the budget's arithmetic, against the report's two worked cases
told, plan, said = look(26.3, 25.7, fleet(), slope=-0.07)
claim(abs(plan["budget"]["w"] - 166) <= 6, "the budget of 06:37 on 18 November (room 26.00, falling 0.07 C an hour) is +166 W within rounding: %d" % plan["budget"]["w"])
told, plan, said = look(27.4, 26.8, fleet(), slope=0.69, since=100.0)
claim(plan["budget"]["w"] == -600, "the budget of 18:37 on 17 November (room 27.10, rising 0.69) is -853 W, held at -600: %d" % plan["budget"]["w"])

# ---- the week's fit (tools/hearth-fit.py, 27 November): believed and fresh, it is the budget's C and UA
def look_with_fit(doc, person_ua=None, slope=-0.07, person_c=None):
    del TOLD[:]
    q, st, t = scratch(room=26.0, slope=slope)
    if doc is not None:
        json.dump(dict(doc, t=t - doc.get("age", 3600)), open(H.hp(q, "fit.json"), "w"))
    if person_ua:
        st["set"]["ua"] = person_ua
    if person_c:
        st["set"]["c"] = person_c
    ps = [{"key": "room.a.c", "role": "room", "ok": True, "c": 26.3, "machine": "saskatchewan"},
          {"key": "room.b.c", "role": "room", "ok": True, "c": 25.7, "machine": "saskatchewan"}]
    plan = {"outside_c": 8.0, "now_w": float(sum(WATTS.values()))}
    R.look(H, q, st, t, {}, fleet(), ps, plan, [], True)
    shutil.rmtree(q)
    return plan["budget"]


WEEK = {"believed": True, "made": "2026-11-27T08:40:00", "hours": 258.0, "station": "KBFI", "c_mj_c": 8.0, "ua_w_c": 90.0, "p0_w": 150.0, "sun_w": 900.0, "tau_h": 24.7}
b = look_with_fit(WEEK)
claim(b["c_mj_c"] == 8.0 and b["ua_w_c"] == 90.0 and b["ua_from"].startswith("the week's fit") and b["c_from"].startswith("the week's fit")
      and b["house"]["p0_w"] == 150 and b["house"]["station"] == "KBFI",
      "a believed fit of an hour ago is the budget's C and UA, and the plan carries its other heat and station", b)
claim(abs(b["w"] - (-(90.0 * (26.0 - 26.7) + 8.0e6 * -0.07 / 3600))) <= 1, "and the budget is worked from them: %d W" % b["w"])
b = look_with_fit(dict(WEEK, believed=False))
claim(b["c_mj_c"] == R.C_MJ_C and b["ua_w_c"] == R.UA_W_C and b["house"] is None and b["ua_from"] == "the fit of 27 November, in the code",
      "a fit that is not believed is not taken: the figures in the code are", b)
b = look_with_fit(dict(WEEK, age=9 * 86400))
claim(b["c_mj_c"] == R.C_MJ_C and b["house"] is None, "nor one nine days old", b)
b = look_with_fit(dict(WEEK, c_mj_c=0.2))
claim(b["c_mj_c"] == R.C_MJ_C, "nor one whose C is not a room's (0.2 MJ/C)", b)
b = look_with_fit(WEEK, person_ua=75.0)
claim(b["ua_w_c"] == 75.0 and b["ua_from"] == "set by a person" and b["c_mj_c"] == 8.0, "a person's `set ua` comes before the fit's UA; the fit's C stands", b)
b = look_with_fit(WEEK, person_c=10.0)
claim(b["c_mj_c"] == 10.0 and b["c_fit_mj_c"] == 8.0 and b["c_from"].startswith("set by a person") and b["ua_w_c"] == 90.0,
      "a person's `set c` is the budget's C (6 December: the hours', not the fit's ten minutes); the fit's UA stands", b)
claim(abs(b["w"] - (-(90.0 * (26.0 - 26.7) + 10.0e6 * -0.07 / 3600))) <= 1, "and the budget is worked from it: %d W" % b["w"])
fast = (float(sum(WATTS.values())) + R.OTHER_HEAT_W) / 8.0e6 * 3600
b = look_with_fit(WEEK, person_c=10.0, slope=fast + 1.0)
claim(abs(b["slope_c_h"] - round(fast, 3)) <= 0.002, "but a rise is bounded by the fit's C, the air's: %.3f C an hour, not the %.3f a 10 MJ/C room allows" % (
    b["slope_c_h"], fast * 8.0 / 10.0), b)
b = look_with_fit(None, person_c=10.0)
claim(b["c_mj_c"] == 10.0 and b["c_fit_mj_c"] == R.C_MJ_C, "with no fit, a person's C still stands, and the code's bounds the rise", b)
b = look_with_fit(None)
claim(b["c_mj_c"] == 6.25 and b["ua_w_c"] == 63.0 and b["ua_measured"], "with no fit at all the figures are 27 November's, 6.25 MJ/C and 63 W/C, and are a measurement", b)

# ---- the house's loss from the steady stretches
rows = [[0, 7200, 26.0, 26.0 - d, d, 125.0 * d - 1200.0] for d in (14.0, 16.5, 19.0, 21.0)]
fit = R.steady_fit(rows)
claim(fit is not None and abs(fit[0] - 125) < 0.5 and abs(fit[1] - 1200) < 5 and fit[2] == 4, "four steady stretches on the line P = 125 (T - To) - 1200 give UA 125 W/C and an other heat of 1200 W", fit)
claim(R.steady_fit(rows[:2]) is None and R.steady_fit([rows[0], rows[0], rows[0]]) is None, "two stretches, or three at one height over the weather, give no line")
looks = [(i * 600.0, 4.0 if i < 60 else 10.0) for i in range(120)]       # ten hours at 4 C, then ten at 10 C
claim(4.0 < R.lagged(looks, 60 * 600.0 + 3600) < 5.0 and 7.5 < R.lagged(looks, 119 * 600.0) < 9.0,
      "the weather the room has felt lags the weather: an hour after it turned from 4 to 10 C it is still under 5; ten hours after, between 7.5 and 9",
      (R.lagged(looks, 60 * 600.0 + 3600), R.lagged(looks, 119 * 600.0)))

# ---- the probes warming are not the room (18 November, 15:07: saskatchewan restarted, its counters came back
# cold and climbed; read as the room rising four degrees an hour, it switched calber off with the room under target)
told, plan, said = look(25.1, 24.5, fleet(), slope=4.14)
claim(told == [] and any("taken as the probes warming" in s for s in said),
      "a room under its target whose probes climb 4.1 C an hour, faster than the fleet's watts could warm it, sheds nothing", (told, said[:3]))
told, plan, said = look(26.9, 26.3, fleet(), slope=0.5)
claim(len(told) == 1 and not any("probes warming" in s for s in said), "a rise of half a degree an hour, which the heat can make, is still believed and acted on", (told, said[:2]))


# ---- full tilt (18 November: "code a button for the heat that goes full tilt. essentially setting temp to max")
def full(ms, lanes, orders=None, dry=False, wol=WOL):
    """One full-tilt pass on a scratch queue; `lanes` is {lane: seconds before full tilt began that it changed}
    (negative: after)."""
    del TOLD[:]
    q, st, t = scratch(wol=wol)
    st.update(mode="full", full_from=t - 600, before_full="act")
    os.makedirs(os.path.join(q, "lanes"))
    json.dump({"hosts": [{"name": n, "target": "user@" + n} for n in WATTS]}, open(os.path.join(q, "config.json"), "w"))
    for lane, before in lanes.items():
        json.dump({"host": lane, "state": "unreachable" if before is None else "paused", "since": t - 600 - (before or 0)}, open(os.path.join(q, "lanes", lane + ".json"), "w"))
    if orders:
        json.dump({n: dict(o, t=t - o.pop("ago")) for n, o in orders.items()}, open(H.hp(q, "power.json"), "w"))
    plan, said = {"temp_c": 25.5}, []
    H.full_tilt(q, st, t, ms, plan, said, dry)
    told = list(TOLD)
    shutil.rmtree(q)
    return told, plan, said


told, plan, said = full(fleet(), {"bosporus": None})
claim(("power", "bosporus", "on") in told and "bosporus" not in plan["full"]["running"],
      "an unreachable machine still in the queue needs a wake and does not count as working", told)

ms = fleet(paused=("columbia", "whitewolf-cuda", "boburner"), bench=("calber",), off=("bosporus", "jaguaribe"))
ms["mac"] = {"name": "mac", "cpu": [{"name": "mac", "caps": ["own"], "paused": True}], "card": [], "bench": False, "target": "-", "special": "",
             "fresh": True, "wall_w": 24, "in_hand": []}
told, plan, said = full(ms, {"columbia": 3600, "whitewolf-cuda": 3600, "boburner": -300, "mac": 3600})
claim(sorted(told) == sorted([("queue", "machine", "columbia", "resume"), ("queue", "machine", "whitewolf-cuda", "resume"),
                              ("queue", "machine", "calber", "add"), ("power", "bosporus", "on")]),
      "full tilt: lanes paused before it work again, a machine on the bench that answers is put in the queue, one known to wake is woken", told)
claim(not any("boburner" in str(x) for x in told), "a lane a person paused after full tilt began is left paused", told)
claim(not any("mac" == x[2] for x in told if len(x) > 2), "this Mac's own lane is never touched", told)
claim(not any("jaguaribe" in str(x) for x in told) and any("JAGUARIBE" in w.upper() and "SWITCH IT ON" in w for w in said),
      "a machine off and not known to wake is not sent a packet: a person is asked to switch it on", said)
claim(not any(x[0] == "power" and x[2] == "off" for x in told) and not any(len(x) > 3 and x[3] in ("pause", "finish", "remove") for x in told),
      "full tilt sheds nothing and powers nothing off", told)

told, plan, said = full(fleet(paused=("whitewolf", "whitewolf-cuda")), {"whitewolf": 3600, "whitewolf-cuda": -60})
claim(told == [("queue", "machine", "whitewolf", "resume"), ("queue", "machine", "whitewolf-cuda", "pause")],
      "the queue's resume of a machine resumes its card too: a card lane a person paused after full tilt began is paused again", told)

told, plan, said = full(fleet(), {})
claim(told == [] and not plan["full"]["running"], "idle lanes need no changes and do not count as computing", (told, said))

told, plan, said = full(fleet(off=("bosporus",), bench=()), {}, orders={"bosporus": {"what": "on", "ago": 120}})
claim(told == [], "a machine whose packet went two minutes ago is not sent another", told)
told, plan, said = full(fleet(off=("bosporus",)), {}, orders={"bosporus": {"what": "on", "ago": 300, "done": 1, "ok": False, "state": "it did not answer"}})
claim(told == [], "one that did not answer a packet sent since full tilt began is not sent another within the hour", told)

# A new power order over an old finished one is in flight (18 November: the old order's `done` stood on the
# new one, and full tilt sent jaguaribe a packet every pass).
_q = tempfile.mkdtemp(prefix="hold-check-")
os.makedirs(os.path.join(_q, "hearth"))
H.power_note(_q, "jaguaribe", what="on", t=100.0, state="it answered", ok=True, done=200.0)
H.power_note(_q, "jaguaribe", what="on", t=1000.0, state="the wake packet was sent", ok=None)
_o = json.load(open(H.hp(_q, "power.json")))["jaguaribe"]
shutil.rmtree(_q)
claim("done" not in _o and _o["t"] == 1000.0, "a new power order starts a new record: an earlier order's finish does not stand on it", _o)

# WHAT BECAME OF A POWER-OFF (26 November). calber's record of 17 to 26 November, as power.log holds it: an
# `rc 0` is an order taken, not a machine down, and after two of seventeen it answered no packet.
_q = tempfile.mkdtemp(prefix="hold-check-")
os.makedirs(os.path.join(_q, "hearth"))
json.dump({"hosts": [{"name": "bosporus", "target": "user@bosporus"}]}, open(os.path.join(_q, "config.json"), "w"))
_log = """2026-11-19T09:46:02 calber off: rc 0 
2026-11-19T10:14:24 calber on: answered in 43 s; calber is in the queue; its lane starts at the keeper's next beat
2026-11-19T12:18:20 calber off: rc 0 
2026-11-19T14:42:17 calber on: no answer in 1200 s
2026-11-19T15:22:12 calber on: no answer in 1200 s
2026-11-23T13:03:04 calber off: rc 0 
2026-11-23T14:02:38 calber on: no answer in 1200 s
2026-11-24T20:30:07 calber off: rc 0 
2026-11-24T21:55:51 calber on: answered in 38 s; calber is in the queue
2026-11-25T07:55:45 calber off: rc 1 sudo: a password is required
2026-11-26T05:47:05 calber off: rc 0 
2026-11-26T04:32:34 bosporus off: rc 0 
2026-11-26T06:46:18 bosporus on: no answer in 1200 s
2026-11-26T07:10:00 bosporus on: answered in 165 s; bosporus is in the queue
"""
open(H.hp(_q, "power.log"), "w").write(_log)
_h = H.power_history(_q)
_c = H.power_tally(_h["calber"])
claim([r["outcome"] for r in _h["calber"]] == ["woke", "stranded", "stranded", "woke", "waiting"],
      "each power-off has its outcome: woke by the packet, stranded (no packet answered before the next), or still waiting; a refused order is none", _h["calber"])
claim(_c["offs"] == 5 and _c["woke"] == 2 and len(_c["stranded"]) == 2 and _h["calber"][1]["packets"] == 2,
      "two unanswered packets after one power-off are one stranding, not two", _c)
claim(_h["bosporus"][0]["outcome"] == "woke" and H.power_words("bosporus", H.power_tally(_h["bosporus"])) == "",
      "a machine that answered a later packet had gone down: it is not counted stranded, and a clean record says nothing", _h["bosporus"])
claim("2 left it deaf to the packet" in H.power_words("calber", _c) and "5 power-offs" in H.power_words("calber", _c),
      "the status says how many of a machine's power-offs left it deaf to its packet, and when", H.power_words("calber", _c))
# The unanswered packet raises a flag, once an incident. The stand-in ssh answers nothing; wake_wait is no wait.
json.dump({"set": {"wake_wait": 0.0}}, open(H.hp(_q, "state.json"), "w"))
json.dump({"hosts": [], "bench": [{"name": "calber", "target": "user@calber", "poweroff": "sudo -n /usr/bin/systemctl poweroff"}]}, open(os.path.join(_q, "config.json"), "w"))
_ssh, _keep = os.environ.get("HEARTH_SSH"), H.run_ssh
H.run_ssh = lambda target, script, timeout=60: (255, "no route")
_flags = lambda: sorted(json.load(open(os.path.join(_q, "flags", f))) for f in os.listdir(os.path.join(_q, "flags")) if f.endswith(".json")) if os.path.isdir(os.path.join(_q, "flags")) else []
_rc = H.power_wait(_q, "calber", "on")
_f = [j for j in (json.load(open(os.path.join(_q, "flags", f))) for f in (os.listdir(os.path.join(_q, "flags")) if os.path.isdir(os.path.join(_q, "flags")) else []))]
claim(_rc == 1 and len(_f) == 1 and _f[0]["kind"] == "power" and _f[0]["key"] == "power:calber:2026-11-26T05:47:05" and _f[0]["ack"] is None,
      "a machine powered off that does not answer its wake packet raises a flag of kind power, keyed by the power-off", _f)
claim(_f and "wants its button" in _f[0]["text"] and "third of its 5" in _f[0]["text"],
      "the flag asks for its button and says how many of its power-offs ended so", _f and _f[0]["text"])
claim(open(H.hp(_q, "power.log")).read().rstrip().endswith("calber on: no answer in 0 s"), "the order's line is in power.log whoever started it (it was the launcher's redirect before, and an order seen through by hand left none)")
H.power_wait(_q, "calber", "on")
claim(len(os.listdir(os.path.join(_q, "flags"))) == 1, "a second unanswered packet in the same incident raises no second flag", os.listdir(os.path.join(_q, "flags")))
# A packet with no power-off of ours before it (a power cut took the machine down) is not this flag's business.
open(H.hp(_q, "power.log"), "w").write("")
shutil.rmtree(os.path.join(_q, "flags"))
H.power_wait(_q, "calber", "on")
claim(not os.path.isdir(os.path.join(_q, "flags")) or not os.listdir(os.path.join(_q, "flags")), "an unanswered packet that follows no power-off of the hold's raises none")
H.run_ssh = _keep
shutil.rmtree(_q)

told, plan, said = full(fleet(paused=("columbia",), off=("bosporus",)), {"columbia": 3600}, dry=True)
claim(told == [] and any(w.startswith("would:") for w in plan["full"]["did"]), "a dry pass says what it would do and does nothing", (told, plan["full"]))

print("\n%s" % ("PASSED" if not FAILED else "FAILED: %d claim(s)" % len(FAILED)))
sys.exit(1 if FAILED else 0)
