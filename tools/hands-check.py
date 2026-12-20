#!/usr/bin/env python3
"""hands-check: a machine switched by hand is never ordered off or woken, and a person is asked instead.

    python3 -I tools/hands-check.py          ends "N claims, all true", or says which failed

Paul, 14 December 2026: "The Raspberry Pis, a series of computers, don't support power off and on and
wake-on-LAN. Add a way to disallow wake-on-LAN and powering off; instead show an icon asking the user
to please turn off or on certain devices." calber had hung at its power-off that morning, the sixth
time in 47, and stood waiting for a finger on its button.

The fleet is made up, with the real machines' names, as tools/hearth-hold-check.py makes it: the
queue's command and the power orders are stand-ins that write down what they were told, the room's
probes and the fleet's watts are numbers handed in, and the law's memory is a scratch directory. No
machine is asked anything. The tools read are the ones beside this file.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flags as F  # noqa: E402
import hearth as H  # noqa: E402
import hearth_regulator as R  # noqa: E402

claims, TOLD, ASKED = [], [], []


def claim(text, ok, more=""):
    claims.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "FAIL", text, "" if ok else "   " + str(more)[:400]))


real_order, real_flag = H.power_order, getattr(H, "hands_flag", None)
H.run_queue = lambda q, *a: (TOLD.append(("queue",) + a), (True, "done"))[1]
H.power_order = lambda q, name, what: (TOLD.append(("power", name, what)), 0)[1]
H.hands_flag = lambda q, name, what, t, text: (ASKED.append((name, what, text)), True)[1]

CARDS = ("calber", "whitewolf", "boburner")
WATTS = {"saskatchewan": 125, "calber": 260, "whitewolf": 200, "boburner": 205, "bosporus": 230, "jaguaribe": 240, "columbia": 15}


def fleet(paused=(), off=(), bench=(), watts=None):
    """Every machine with its lanes. `off`: it does not answer, and its lanes are still the queue's. `bench`: it has left the queue."""
    ms = {}
    for name, w in dict(WATTS, **(watts or {})).items():
        lanes = [{"name": name, "caps": ["cpu"], "paused": name in paused}]
        cards = [{"name": name + "-cuda", "caps": ["cuda"], "lane_of": name, "paused": name + "-cuda" in paused}] if name in CARDS else []
        gone = name in bench
        dark = name in off or gone
        ms[name] = {"name": name, "cpu": [] if gone else lanes, "card": [] if gone else cards, "bench": gone, "target": "user@" + name,
                    "poweroff": "doas -n /sbin/poweroff", "special": "", "wall_w": None if dark else w, "fresh": not dark,
                    "cpu_w": None, "gpu_w": None, "box": {}, "mine": {}, "in_hand": []}
    return ms


def look(room, ms, marks, wol=("calber", "bosporus"), held=(), offed=(), hands=None, act=True, settings=None, since=10000.0, target=26.7):
    """One look of the hold with the room at `room` C. (what it told the queue and the power, the plan, its words, its memory after.)"""
    del TOLD[:], ASKED[:]
    q = tempfile.mkdtemp(prefix="hands-check-")
    os.makedirs(os.path.join(q, "hearth"))
    t = time.time()
    json.dump({n: dict({"mac": "02:00:00:00:00:%02x" % i, "wol": n in wol}, **({"switch": marks[n]} if n in marks else {})) for i, n in enumerate(WATTS)},
              open(H.hp(q, "machines.json"), "w"))
    json.dump({"wh_a_job": {"columbia": 3.3, "saskatchewan": 8.7, "boburner": 11.3, "calber": 18.7, "whitewolf": 22.3, "jaguaribe": 37.6, "bosporus": 46.4}},
              open(H.hp(q, "energy.json"), "w"))
    rows = [[t - 3600 + i * 300, room] for i in range(12)]
    devs = [[t - 3600 + i * 300, {"room.a.c": 0.3, "room.b.c": -0.3}] for i in range(12)]
    hist = [[t - 3600 + i * 300, {"room.a.c": room + 0.3, "room.b.c": room - 0.3}] for i in range(12)]
    hs = {"held": list(held), "offed": list(offed), "spare": ["bosporus", "jaguaribe"], "last_change_t": t - since, "rows": rows, "pdevs": devs, "phist": hist}
    if hands:
        hs["hands"] = {n: dict(a, t=int(t - a.get("ago", 600)), unseen=a.get("unseen", 0)) for n, a in hands.items()}
    json.dump(hs, open(H.hp(q, "hold.json"), "w"))
    st = {"mode": "act", "target_c": target, "set": dict({"power": "on"}, **(settings or {})), "held": {}}
    ps = [{"key": "room.a.c", "role": "room", "ok": True, "c": room + 0.3, "machine": "saskatchewan"},
          {"key": "room.b.c", "role": "room", "ok": True, "c": room - 0.3, "machine": "saskatchewan"}]
    plan = {"outside_c": 8.0, "now_w": float(sum(m["wall_w"] or 0 for m in ms.values()))}
    said = []
    R.look(H, q, st, t, {}, ms, ps, plan, said, act)
    after = json.load(open(H.hp(q, "hold.json")))
    shutil.rmtree(q)
    return list(TOLD), plan, said, after, list(ASKED)


HAND = {"calber": "hand"}
others_off = ("bosporus", "jaguaribe", "columbia", "whitewolf", "boburner")
both = ("calber", "calber-cuda")

# ---- no order and no packet
told, plan, said, hs, asked = look(27.2, fleet(bench=others_off), {})
claim("before the mark: too warm with calber the one machine to take, it is powered off (it is known to wake)", told == [("power", "calber", "off")], told)
told, plan, said, hs, asked = look(27.2, fleet(bench=others_off), HAND)
claim("marked by hand: no power-off is sent; a lane of calber's takes nothing new",
      len(told) == 1 and told[0][:2] == ("queue", "machine") and told[0][2] in both and told[0][3] == "pause", told)
told, plan, said, hs, asked = look(27.2, fleet(bench=others_off), {"calber": "never"})
claim("marked never: the same, a lane and no power-off", len(told) == 1 and told[0][0] == "queue" and told[0][3] == "pause", told)
told, plan, said, hs, asked = look(26.0, fleet(bench=("calber",)), {}, offed=("calber",))
claim("before the mark: too cold with calber off by this law, it is sent the packet", told == [("power", "calber", "on")], told)
told, plan, said, hs, asked = look(26.0, fleet(bench=("calber",)), HAND, offed=("calber",))
claim("marked by hand: no packet is sent", not any(x[0] == "power" for x in told), told)
claim("and a person is asked to switch it on, with the room's figures and what calber gives",
      [a[:2] for a in asked] == [("calber", "on")] and "Please switch on calber" in asked[0][2] and "no packet is sent" in asked[0][2] and hs["hands"]["calber"]["what"] == "on", asked)
claim("the ask is on the plan for the screen, with its watts", [(a["name"], a["what"]) for a in plan.get("asks", [])] == [("calber", "on")] and plan["asks"][0]["w"] > 100, plan.get("asks"))
told, plan, said, hs, asked = look(26.0, fleet(bench=("calber",)), {"calber": "never"}, offed=("calber",))
claim("marked never: no packet, and nobody is asked", not any(x[0] == "power" for x in told) and asked == [] and not hs.get("hands"), (told, asked))

# ---- please switch off
rest = fleet(paused=both, watts={"calber": 46})
told, plan, said, hs, asked = look(26.7, rest, HAND, held=both)
claim("rested whole by the hold and drawing 46 W idle, the room on its target: a person is asked to switch calber off",
      [a[:2] for a in asked] == [("calber", "off")] and "about 46 W" in asked[0][2] and told == [], (asked, told))
claim("the ask says nothing is sent and nothing is lost", bool(asked) and "sends it no power-off" in asked[0][2] and "nothing is lost" in asked[0][2], asked)
told, plan, said, hs, asked = look(26.7, rest, HAND, held=("calber-cuda",))
claim("a lane a person paused is a person's business: no ask", asked == [] and not hs.get("hands"), asked)
told, plan, said, hs, asked = look(26.7, fleet(paused=both, watts={"calber": 9}), HAND, held=both)
claim("under the floor of 15 W it is not worth a walk: no ask", asked == [], asked)
told, plan, said, hs, asked = look(26.7, fleet(paused=both, watts={"calber": 9}), HAND, held=both, settings={"ask_floor": 5.0})
claim("with the floor set to 5 W it is asked", [a[:2] for a in asked] == [("calber", "off")], asked)
told, plan, said, hs, asked = look(26.7, fleet(paused=("calber-cuda",), watts={"calber": 120}), HAND, held=("calber-cuda",))
claim("a machine with a lane still at work is not asked about", asked == [], asked)
busy = fleet(paused=both, watts={"calber": 178})
busy["calber"]["in_hand"] = ["calber-cuda"]
told, plan, said, hs, asked = look(26.7, busy, HAND, held=both)
claim("a paused lane still ending the job it has in hand: its 178 W are not idle watts, and nobody is asked yet", asked == [] and not hs.get("hands"), asked)
told, plan, said, hs, asked = look(26.7, busy, HAND, held=both, hands={"calber": {"what": "off", "w": 178, "text": "Please switch off calber", "ago": 300}})
claim("an ask raised while a job was in hand is withdrawn until the job ends",
      "calber" not in hs["hands"] and "still has a job in hand (calber-cuda)" in hs["hands_done"]["calber"]["how"], hs.get("hands_done"))
told, plan, said, hs, asked = look(26.7, rest, {"calber": "never"}, held=both)
claim("marked never: rested whole, and nobody is asked", asked == [] and not plan.get("asks"), asked)
told, plan, said, hs, asked = look(26.7, fleet(paused=("saskatchewan",)), {"saskatchewan": "hand"}, held=("saskatchewan",))
claim("the machine that carries the probes is never asked about", asked == [], asked)
told, plan, said, hs, asked = look(26.7, rest, HAND, held=both, act=False)
claim("not in act: it says what it would ask, and raises no flag", asked == [] and any("it WOULD ask" in s for s in said), (asked, said[:3]))

# ---- the ask ends itself
off_ask = {"calber": {"what": "off", "w": 46, "text": "Please switch off calber", "ago": 900}}
told, plan, said, hs, asked = look(26.7, rest, HAND, held=both, hands=off_ask)
claim("an ask that stands is not raised again at the next look", asked == [] and hs["hands"]["calber"]["what"] == "off", asked)
dark = fleet(paused=both, off=("calber",))
told, plan, said, hs, asked = look(26.7, dark, HAND, held=both, hands=off_ask)
claim("calber not read at one look: the ask still stands (one missed reading is not a machine switched off)", "calber" in hs["hands"] and hs["hands"]["calber"]["unseen"] == 1, hs.get("hands"))
told, plan, said, hs, asked = look(26.7, dark, HAND, held=both, hands={"calber": dict(off_ask["calber"], unseen=1)})
claim("not read at the second look running: it is off, the ask is over, and the hold says thank you",
      "calber" not in hs["hands"] and "thank you" in hs["hands_done"]["calber"]["how"] and "calber is off" in hs["hands_done"]["calber"]["how"], hs.get("hands_done"))
told, plan, said, hs, asked = look(26.7, fleet(paused=("calber-cuda",), watts={"calber": 120}), HAND, held=("calber-cuda",), hands=off_ask)
claim("a lane put back to work: the ask is withdrawn", "calber" not in hs["hands"] and "stays on" in hs["hands_done"]["calber"]["how"], hs.get("hands_done"))
told, plan, said, hs, asked = look(25.6, rest, HAND, held=both, hands=off_ask)
claim("the room now wanting its heat back: the ask is withdrawn, and the law gives a lane of calber's back itself",
      "calber" not in hs["hands"] and len(told) == 1 and told[0][2] in both and told[0][3] == "resume", (hs.get("hands"), told))

# ---- please switch on
told, plan, said, hs, asked = look(26.0, fleet(paused=both + ("whitewolf-cuda",), off=("calber",)), HAND, held=both + ("whitewolf-cuda",))
claim("too cold, calber switched off by a hand with its lanes still the hold's: a person is asked to switch it on", [a[:2] for a in asked] == [("calber", "on")], asked)
claim("its lanes are not given work while it is off; a lane of a machine that is there is", told == [("queue", "machine", "whitewolf-cuda", "resume")], told)
told, plan, said, hs, asked = look(26.7, fleet(paused=both, off=("calber",)), HAND, held=both)
claim("the room on its target: calber may stay off, and nobody is asked", asked == [] and told == [], (asked, told))
on_ask = {"calber": {"what": "on", "w": 300, "text": "Please switch on calber", "ago": 1800}}
told, plan, said, hs, asked = look(26.0, fleet(paused=both), HAND, held=both, hands=on_ask)
claim("calber answers again: the ask is over with a thank you, and the law gives it work",
      "calber" not in hs["hands"] and "on again" in hs["hands_done"]["calber"]["how"] and len(told) == 1 and told[0][2] in both and told[0][3] == "resume", (hs.get("hands_done"), told))
told, plan, said, hs, asked = look(26.9, fleet(paused=both, off=("calber",)), HAND, held=both, hands=on_ask)
claim("the room warm again before anyone came: the ask is withdrawn", "calber" not in hs["hands"] and "may stay off" in hs["hands_done"]["calber"]["how"], hs.get("hands_done"))
told, plan, said, hs, asked = look(26.0, fleet(paused=both, off=("calber",)), {}, held=both, hands=on_ask)
claim("the mark taken off: its ask goes with it", "calber" not in hs["hands"], hs.get("hands"))

# ---- off by itself, on by hand (the same afternoon: "whitewolf can switch itself off"; its packet was tried and not answered)
ON = {"whitewolf": "hand-on"}
alone = ("bosporus", "jaguaribe", "columbia", "calber", "boburner")
wolf = ("whitewolf", "whitewolf-cuda")
told, plan, said, hs, asked = look(27.2, fleet(bench=alone), {})
claim("before the mark: too warm, whitewolf is not known to wake, so a lane of its takes nothing new and it stays on",
      len(told) == 1 and told[0][:2] == ("queue", "machine") and told[0][2] in wolf and told[0][3] == "pause", told)
told, plan, said, hs, asked = look(27.2, fleet(bench=alone), ON)
claim("marked hand-on: too warm, it is switched off whole, though no packet could wake it", told == [("power", "whitewolf", "off")] and "whitewolf" in hs["offed"], (told, hs.get("offed")))
claim("and the hold says who brings it back", any("a hand switches it back on" in x for x in said), said[-2:])
told, plan, said, hs, asked = look(27.2, fleet(paused=wolf, bench=alone, watts={"whitewolf": 67}), ON, held=wolf)
claim("rested lane by lane already and drawing 67 W: it is switched off, and nobody is asked to do it", told == [("power", "whitewolf", "off")] and asked == [], (told, asked))
ending = fleet(paused=wolf, bench=alone, watts={"whitewolf": 180})
ending["whitewolf"]["in_hand"] = ["whitewolf-cuda"]
told, plan, said, hs, asked = look(27.2, ending, ON, held=wolf)
claim("with a job still in hand it is not switched off yet", not any(x[0] == "power" for x in told), told)
told, plan, said, hs, asked = look(26.7, fleet(paused=wolf, bench=alone, watts={"whitewolf": 67}), ON, held=wolf,
                                   hands={"whitewolf": {"what": "off", "w": 67, "text": "Please switch off whitewolf", "ago": 3000}})
claim("an ask to switch it off, raised while it was marked hand, is withdrawn: it switches itself off",
      "whitewolf" not in hs["hands"] and "switches itself off" in hs["hands_done"]["whitewolf"]["how"], hs.get("hands_done"))
told, plan, said, hs, asked = look(26.0, fleet(bench=alone + ("whitewolf",)), ON, offed=("whitewolf",))
claim("too cold with whitewolf off by this law: no packet is sent to it", ("power", "whitewolf", "on") not in told, told)
claim("and a person is asked to switch it on", [a[:2] for a in asked] == [("whitewolf", "on")] and "switched on by hand" in asked[0][2] and "no packet is sent" in asked[0][2], asked)
back = fleet(bench=alone + ("whitewolf",))
back["whitewolf"].update(fresh=True, wall_w=60)
told, plan, said, hs, asked = look(26.0, back, ON, offed=("whitewolf",), hands={"whitewolf": {"what": "on", "w": 300, "text": "Please switch on whitewolf", "ago": 900}})
claim("switched on by a hand, it answers: the ask ends with thanks, and it is put in the queue",
      "whitewolf" not in hs["hands"] and "thank you" in hs["hands_done"]["whitewolf"]["how"] and ("queue", "machine", "whitewolf", "add") in told, (hs.get("hands_done"), told))

# ---- a hand switches it on unasked (15:20 the same day: it answered, and stood out of the queue for 22 minutes)
told, plan, said, hs, asked = look(26.7, back, ON, offed=("whitewolf",), since=300.0)
claim("switched on by a hand and asked for by nobody, five minutes after the law's last change: it is put in the queue at this look",
      told == [("queue", "machine", "whitewolf", "add")] and any("switched on by a hand" in x for x in said), (told, said[-2:]))
told, plan, said, hs, asked = look(27.1, back, ON, offed=("whitewolf",))
claim("with the room too warm: it is still put in the queue, and not switched off again", told == [("queue", "machine", "whitewolf", "add")], told)
waker = fleet(bench=alone + ("whitewolf",))
waker["bosporus"].update(fresh=True, wall_w=60)
told, plan, said, hs, asked = look(26.7, waker, ON, offed=("whitewolf",), since=300.0)
claim("a machine that wakes by the packet, on and idle inside the law's wait, is left as it is, as before", told == [], told)
q = tempfile.mkdtemp(prefix="hands-check-q-")
os.makedirs(os.path.join(q, "hearth"))
json.dump({"hosts": [{"name": "calber", "target": "user@calber.invalid", "poweroff": "doas -n /sbin/poweroff"},
                     {"name": "onega", "target": "user@onega.invalid", "poweroff": "doas -n /sbin/poweroff"}], "bench": []}, open(os.path.join(q, "config.json"), "w"))
json.dump({"calber": {"mac": "02:00:00:00:00:01", "wol": True}}, open(H.hp(q, "machines.json"), "w"))


def tool(*a):
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "hearth.py"), q] + list(a), capture_output=True, text=True, timeout=60)
    return r.returncode, (r.stdout + r.stderr).strip()


rc, out = tool("machine", "calber", "switch", "hand")
mine = json.load(open(H.hp(q, "machines.json")))
claim("`machine calber switch hand` marks it, keeps what was known of it, and says what the mark means",
      rc == 0 and mine["calber"] == {"mac": "02:00:00:00:00:01", "wol": True, "switch": "hand"} and "asks a person" in out, (rc, out, mine))
rc, out = tool("machine", "onega", "switch", "never")
claim("`machine onega switch never` marks a machine with no record yet", rc == 0 and json.load(open(H.hp(q, "machines.json")))["onega"] == {"switch": "never"}, (rc, out))
rc, out = tool("machine", "onega", "switch", "sometimes")
claim("any other word is refused", rc != 0 and "hand, hand-on, never or packet" in out, (rc, out))
for name, words in (("calber", "switched by hand"), ("onega", "never switched")):
    for what in ("off", "on"):
        try:
            real_order(q, name, what)
            got = "it went on"
        except SystemExit as e:
            got = str(e)
        claim("a person's power-%s of %s is refused: it is %s" % (what, name, words), words in got and "nothing is sent" in got, got)
claim("and no order was written down for either", not os.path.exists(H.hp(q, "power.json")), os.listdir(os.path.join(q, "hearth")))
rc, out = tool("machine", "onega", "switch", "hand-on")
claim("`machine onega switch hand-on` marks it, and says the queue switches it off and a hand switches it on",
      rc == 0 and json.load(open(H.hp(q, "machines.json")))["onega"] == {"switch": "hand-on"} and "on by hand" in out and "no packet is sent" in out, (rc, out))
try:
    real_order(q, "onega", "on")
    got = "it went on"
except SystemExit as e:
    got = str(e)
claim("a person's power-on of a hand-on machine is refused: no packet is sent, its button is wanted", "switched on by hand" in got and "no packet is sent" in got, got)
os.environ["HEARTH_NO_WAIT"] = "1"
try:
    rc0, got = real_order(q, "onega", "off"), "ordered"
except SystemExit as e:
    rc0, got = None, str(e)
os.environ.pop("HEARTH_NO_WAIT", None)
order = (json.load(open(H.hp(q, "power.json"))) if os.path.exists(H.hp(q, "power.json")) else {}).get("onega", {})
claim("and its power-off is taken as any machine's", rc0 == 0 and order.get("what") == "off", (rc0, got, order))
if os.path.exists(H.hp(q, "power.json")):
    os.remove(H.hp(q, "power.json"))
tool("machine", "onega", "switch", "never")
rc, out = tool("machine", "calber", "switch", "packet")
claim("`machine calber switch packet` takes the mark off, and what it was known to do is as it was",
      rc == 0 and json.load(open(H.hp(q, "machines.json")))["calber"] == {"mac": "02:00:00:00:00:01", "wol": True}, (rc, out))

# ---- the flag: written once an ask, and closed by the hold's own word
t0 = int(time.time()) - 900
first = real_flag(q, "calber", "off", t0, "Please switch off calber: it draws about 46 W doing nothing")
again = real_flag(q, "calber", "off", t0, "Please switch off calber: it draws about 46 W doing nothing")
files = [f for f in os.listdir(os.path.join(q, "flags")) if f.endswith("-hands.json")]
flag = json.load(open(os.path.join(q, "flags", files[0]))) if files else {}
claim("an ask is one flag of kind hands, however often the hold looks", first is True and again is False and len(files) == 1 and flag.get("kind") == "hands" and flag.get("key") == "hands:calber:off:%d" % t0, (first, again, files))
json.dump({"hands": {"calber": {"what": "off", "t": t0, "w": 46}}}, open(H.hp(q, "hold.json"), "w"))
over, why, decide = F.judge(flag, F.Fleet(q), {})
claim("while the hold asks, the flag stands, and says how to stop being asked", over is False and "switch calber off by hand" in decide and "switch never" in decide, (over, why, decide))
json.dump({"hands": {}, "hands_done": {"calber": {"what": "off", "t": t0, "how": "calber is off, 15 min after it was asked for: thank you"}}}, open(H.hp(q, "hold.json"), "w"))
over, why, decide = F.judge(flag, F.Fleet(q), {})
claim("when the hold has seen it off, the flag is over with the hold's own words", over is True and "calber is off" in why and "thank you" in why, (over, why))
json.dump({"hands": {"calber": {"what": "on", "t": t0 + 600, "w": 300}}}, open(H.hp(q, "hold.json"), "w"))
over, why, decide = F.judge(flag, F.Fleet(q), {})
claim("a later ask for the same machine does not hold an old flag open", over is True, (over, why))
shutil.rmtree(q)

# ---- a reading from before the power-off is not the machine answering (whitewolf, seven times to 19 December)
q = tempfile.mkdtemp(prefix="hands-check-f-")
for d in ("hearth", "plan"):
    os.makedirs(os.path.join(q, d))
t = time.time()
json.dump({"hosts": [], "bench": [{"name": "whitewolf", "target": "user@whitewolf.invalid"}]}, open(os.path.join(q, "config.json"), "w"))


def read_at(age, off_ago, **order):
    """Whether whitewolf counts as on, last read `age` s ago and sent its power-off `off_ago` s ago."""
    json.dump({"t": t, "machines": [{"name": "whitewolf", "wall_w": 120, "age_s": age}]}, open(os.path.join(q, "plan", "thermal.json"), "w"))
    json.dump({"whitewolf": dict({"what": "off", "ok": True, "t": t - off_ago - 900, "done": t - off_ago}, **order)}, open(H.hp(q, "power.json"), "w"))
    return H.fleet(q, H.state(q), t)[1]["whitewolf"]["fresh"]


claim("read two minutes ago and switched off a minute ago: it is off", read_at(120, 73) is False)
claim("read on its way down, half a minute after the order: it is off", read_at(43, 73) is False)
claim("read ten minutes after its power-off: it is on, a hand has been at its button", read_at(5, 600) is True)
claim("a power-off that was refused leaves it on", read_at(120, 73, ok=False) is True)
shutil.rmtree(q)

# ---- the packet at an address a person set
SENT = []
H.send_wake = lambda rec: SENT.append(rec["mac"])
cold = fleet(bench=alone + ("whitewolf",))
look(26.0, cold, ON, offed=("whitewolf",))
claim("switched on by hand, its address only learned: no packet is sent", SENT == [], SENT)
real_load = H.load


def with_hand_mac(p, default=None):
    doc = real_load(p, default)
    if os.path.basename(p) == "machines.json" and os.path.basename(os.path.dirname(p)) == "hearth":
        doc["whitewolf"]["mac_by"] = "hand"
    return doc


H.load = with_hand_mac
told, plan, said, hs, asked = look(26.0, cold, ON, offed=("whitewolf",))
claim("its address set by a person: the packet is tried, and the person is asked all the same",
      len(SENT) == 1 and len(asked) == 1 and asked[0][:2] == ("whitewolf", "on"), (SENT, asked, said))
look(26.0, cold, ON, offed=("whitewolf",), act=False)
claim("not in act: no packet", len(SENT) == 1, SENT)
H.load = real_load

bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
