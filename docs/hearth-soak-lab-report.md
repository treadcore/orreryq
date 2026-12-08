# The Soak: Full Tilt's Hot Day, Last Night's Cooling and This Morning's Recovery, and the House's Heat Capacity Asked Again for the Hours

*Paul Richeson · Lab Report — IEEE Format · 6 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair, on the Mac (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery.

Companions:
- `tools/report/hearth_soak.py`, which computes every number here from `docs/hearth-soak/`. It reads nothing of the live queue and commands nothing.
- `tools/report/soak_diagrams.py`, which draws the twenty-two pictures; twenty-one of them are animated.
- `docs/hearth-soak/record.tsv`, the record, one line every ten minutes (`hearth-fit.py QUEUE --record`).
- *The House, Measured* [9], whose one store this report asks again.
- *Keeping the Room* [10], the hold that uses its figures.

**How to read it.** The report is told three times, each pass complete in itself:
- **Pass 1, like you're five (section III):** a tub, a tap and a sponge.
- **Pass 2, the working picture (section IV):** the experiments, the hand calculations and the two models, for someone who runs the hold.
- **Pass 3, the derivation (section V):** each formula from the balance, with the numbers put in at the last step, for someone who will check it.

Sections VI to IX give the new values, what changed in Orrery, what Paul decides, and what is not settled.

Every picture marked *animated* holds still under reduced motion.

The film of this report: [The Soak, on film](hearth-soak-film.html) (7:59, slides, no sound; `tools/report/hearth-soak_film.py`, `docs/hearth-soak/storyboard.json`).

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(hearth-soak/form/seal.html)

**TL;DR.** For the hours the hold plans in, the house holds about twice the heat Orrery thought: 12.3 MJ/°C, not 6.85, and last night's time constant was 50.5 hours, not 29.9. A second, slow store, the walls, explains the rest: two stores predict the unseen night and morning to 0.13 °C, against 0.87 °C.

**Question.** What do full tilt's hot day, last night's cooling and this morning's recovery say about the house's heat capacity?

**Summary.** On 4 December at 20:08 full tilt put the whole fleet to work, 1,271 W on its steady night; the room stood at 27.6 °C, over the hold's ceiling of 27.2 °C, and peaked at 28.5 °C the next evening. At 20:08 on 5 December full tilt ended and the hold shed the fleet to about 360 W; the room fell 2.3 °C, to 25.85 °C at 06:45, and with the fleet back up to 1,142 W it reached its target of 26.7 °C again at 11:35. Orrery's one store, at 6.85 MJ/°C, got all three wrong: a rise of 0.11 °C an hour on a night that stood still, a fall of 0.454 °C an hour where the room fell 0.256, and a climb of 18 hours that took 4.8. Scored 1 to 12 hours ahead instead of 10 minutes, the one store's heat capacity is 12.3 MJ/°C (13.2 on the whole record), a time constant of 54 hours; last night alone gives 11.6 to 12.2 MJ/°C by three hand methods, and τ = 50.5 hours. Two stores, the room at 11.3 MJ/°C and the walls at 163 MJ/°C joined by 336 W/°C, predict the night and morning they never saw to 0.13 °C rms, against 0.87 °C for Orrery's figures. The walls drank 494 W at the end of full tilt and gave 333 W back at dawn, and the morning's fast climb also needed about 270 W of heat nothing reads. The hold's figures were left for Paul to decide.

!html(hearth-soak/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** The decision of Section VIII was taken the same evening. On Paul's word, option (b): since 6 December the hold's budget has used a heat capacity of 10 MJ/°C in its slope term (`hearth.py QUEUE set c 10`), while the rise's bound against a warming probe keeps the fit's C, and `set c unknown` returns to it; three new claims in tools/hearth-hold-check.py prove it, 67 in all. Two stores in the hold, the weather lag's τ and a morning P0 are still open (docs/plan.md, HT9). The same day `tools/hearth-check.sh` was found to fail on the committed code, still expecting SeaTac's probe (HT11), and the weather line's fix of Section VII was still not committed on 8 December.

<!-- /form:update -->

**Abstract.** On 4 December at 20:08, full tilt put every machine of the fleet to work: 1,271 W on its steady night. The room went over the hold's ceiling of 27.2 °C (81 °F). It stood at 27.6 °C all night, and on the evening of 5 December it peaked at 28.5 °C (83.3 °F). At 20:08 full tilt ended, and the hold shed the fleet to about 360 W. The room fell 2.3 °C, to 25.85 °C at 06:45. The hold began adding back at 02:35, when the room passed its target, and by the morning it ran 1,142 W. The room was back at its target of 26.7 °C at 11:35, 4.8 hours after its lowest.

Those forty hours are three experiments the hold would never have run on purpose:
- a long, hot, steady night;
- a cut in the heat;
- a recovery.

Orrery's one store of heat, with the heat capacity it uses today, 6.85 MJ/°C, gets all three wrong:
- **On full tilt's night** it says the room should have risen 0.11 °C an hour, 0.85 °C over the night. The room stood still.
- **Last night** it says the room should have fallen 0.454 °C an hour. It fell 0.256.
- **This morning** it says the climb back would take 18 hours. It took 4.8.

!html(hearth-soak/d-001.html)

*Fig. 1 (animated). The forty hours: the room through full tilt, the night after it and this morning. The three experiments are lit in turn, with the fleet's watts below.*

The answer has two parts.
- **FOR THE HOURS THE HOLD ACTS IN, THE HOUSE HOLDS ABOUT TWICE THE HEAT ORRERY THINKS IT DOES.** The one store was asked again, with its loss terms kept, and scored on its predictions 1 to 12 hours ahead instead of 10 minutes ahead. Its heat capacity comes out at 12.3 MJ/°C (13.2 on the whole record). Last night alone gives 11.6 to 12.2 MJ/°C by three hand methods.
- **There is a second store, far larger and slower: the walls, the floor and the building.** It sits at about 26.8 °C, where the hold has kept the room for three weeks.
  - At the end of full tilt it was drinking 494 W from the room.
  - At dawn it was giving 333 W back.
  - A model with the room and the walls as two stores predicts last night and this morning, hours it never saw, to 0.13 °C root mean square. Orrery's figures miss by 0.87 °C.

| | Orrery today | Asked again for the hours |
|---|---|---|
| Heat capacity C, one store | 6.85 MJ/°C, scored ten minutes ahead | **12.3 MJ/°C** fitted before last night; 13.2 on the whole record; scored 1 to 12 hours ahead |
| Time constant τ = C/UA | 29.9 h | **54 h** (58 h) |
| Last night alone, by hand | — | τ **50.5 h**; C **11.6 to 12.2 MJ/°C** by three methods |
| Two stores | — | the room **11.3 MJ/°C**, the walls **163 MJ/°C** (59 if their noise is let wander), **336 W/°C** between them; τ **7.5 hours** and **37 days** |
| UA, P0, the sun | 63.65 W/°C, 172 W, 1,277 W an index | kept as they are |
| Last night and this morning, predicted from 20:25 | miss 0.87 °C rms | one store for the hours 0.35; **two stores 0.13** |

The morning climbed faster than every model. Run forward from 06:45:
- two stores make 0.54 °C of its 0.85 °C;
- Orrery's one store makes 0.27 °C.

The walls gave about 3.6 MJ. Some 270 W of heat that nothing reads, a house waking up on a Sunday, gave the rest. So the morning's "apparent" heat capacity of 1.7 MJ/°C is not a heat capacity. It is the sum of those two missing terms.

**What changed in Orrery today** is one line of the Heat Diagram. Nine days after the outside station moved to Boeing Field, its weather line still said "SeaTac airport". It now reads the station from the plan.

The hold's own figures are unchanged. Whether it takes the hours' heat capacity, or two stores, is Paul's to decide (section VIII).

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our house has its heater off: its computers keep it warm, the way a tap fills a tub. The warmth leaks out through the walls like water through a hole, and the tub's width is how much warmth the house can hold. One day every computer ran, and the room got too warm. Then the helper that runs them turned most of them off, and the room cooled all night. In the morning it turned them back on, and the room warmed again. The room cooled more slowly, and warmed back faster, than the helper expected. The tub is wider than it thought, and there is a big sponge in it: the walls and the floor. The sponge soaked up warmth on the hot day and gave it back in the cold night, and in the morning a waking house added warmth of its own. (Figs. P1 and P2.)

!html(hearth-soak/form/pass1.html)

**For everyone.** The house's own heating is off: the fleet of computers is its heater, and Orrery's hold sets the fleet's watts to keep the room at 26.7 °C. The hold plans with figures fitted every day: the heat the house stores for each degree, the heat it loses for each degree over the outside, the heat nothing reads, and the sun. On 4 December full tilt ran every machine for a day, and the room went over its ceiling. At 20:08 on 5 December full tilt ended, the hold cut the fleet to about 360 W, and from 02:35 it added back, to 1,142 W by the morning. Those were three experiments. The daily fit scores its figures ten minutes ahead; scored one to twelve hours ahead, the stored heat comes out about twice as large, 12.3 MJ/°C instead of 6.85. A second, slow store, the walls, predicts the unseen night and morning best: 0.13 °C off, against 0.87. (Figs. P3 and P4.)

!html(hearth-soak/form/pass2.html)

**For the engineer.** One store: C dT/dt = P + P₀ + S·sun − UA (T − T_o), where C is the heat capacity, T the room, T_o the outside, P the fleet's watts, P₀ the heat nothing reads, S the sun's watts an index, UA the loss a degree; T heads for T_ss, with τ = C/UA. With T₁ and T₂ the room at 23:15 and 02:25, Δt = 3.167 h, ln the natural log, τ = Δt / ln[(T₁ − T_ss)/(T₂ − T_ss)] = 3.167 / ln(13.99/13.14) = 50.5 h, so C = τ·UA = 11.6 MJ/°C. Two stores, M the walls' temperature: C_a dT/dt = Φ − UA (T − T_o) − H (T − M) and C_m dM/dt = H (T − M), C_a and C_m their capacities, Φ the heat in, H the conductance between: C_a = 11.3, C_m = 163 MJ/°C and H = 336 W/°C give time constants 7.5 hours and 37 days. (Figs. P5 and P6.)

!html(hearth-soak/form/pass3.html)

<!-- /form:passes -->

## I. What Was Asked

<!-- form:map1 -->

!html(hearth-soak/form/map1.html)

<!-- /form:map1 -->

Paul, 6 December 2026:

> "We had a hot full-tilt day, and went over the heat target. This should help us calculate better specific heats and heat flow of the house. Write a lab report, using an adjustment of the heat capacity of the house. It looks like the thermal soak and reduced heat additions by lower wattage can be used. Please provide example calculations of last night's time constant and show the new Orrery values and diagrams. In fact, for the diagrams, create animations, with one or two diagrams per paragraph. Write an IEEE-form lab report about using heat addition in the house to relate to last night's cooling and this morning's steady-state recovery. Write 3 passes, starting with ELI5, then progressing to full technical formula engineering derivation and application, and substitutions using numbers at the final step."

<!-- form:g1 -->

!html(hearth-soak/form/g1.html)

<!-- /form:g1 -->

<!-- form:b1 -->

!html(hearth-soak/form/b1.html)

<!-- /form:b1 -->

Taken apart, that is six questions:
1. What does full tilt's hot day, the room held over its target, say about the house's heat capacity, its "specific heats" in one figure, and about the heat flowing in and out?
2. Can the thermal soak, the heat the house took in and gave back, adjust that heat capacity?
3. Can the reduced heat, the fleet's watts cut at 20:08, do the same?
4. What is last night's time constant, worked by hand?
5. How do the heat added this morning, last night's cooling and the climb back to a steady room fit one account?
6. What are the new values, and how do they look in Orrery?

<!-- form:s1 -->

!html(hearth-soak/form/s1.html)

<!-- /form:s1 -->

## II. The Record

<!-- form:map2 -->

!html(hearth-soak/form/map2.html)

<!-- /form:map2 -->

| | |
|---|---|
| The whole record | 16 November 14:05 to 6 December 13:15. That is 479 hours, 2,876 lines of ten minutes, 2,456 of them with the room read. |
| The window this report reads | 4 December 19:00 to 6 December 13:20 |
| The room | The two Geiger counters' thermometers on saskatchewan (probes 7F7E and C2EA), each line's median. They read in tenths, so the median moves in steps of 0.05 °C. |
| The fleet | Watts by the power model (`tools/plans/power.json`): a model, not a meter |
| The outside | Boeing Field (KBFI): 8 °C on full tilt's night, 5 °C at midnight, 3 °C at dawn, 7 °C by noon |
| The house's own heating | Off throughout. The fleet is the heater, with the people, the kitchen and the sun. |
| Not read | 4 December 19:05 to 22:35, while saskatchewan restarted for full tilt |
| Events | Stretches where the room moved faster than heat can move it: a window or a door. The fit marks six (shaded): 5 December 09:15, 12:05 (28.0 → 26.6 °C), 15:35, 18:05 and 19:35, and 6 December 11:45. They are left out of every score. |
| Fitted on, tested on | The fits use the record before 08:00 on 5 December: 191 starts, every second hour. Last night and this morning are predicted from 20:25 by figures that never saw them. |

<!-- form:s2 -->

!html(hearth-soak/form/s2.html)

<!-- /form:s2 -->

!html(hearth-soak/d-002.html)

*Fig. 2. The record of 4 to 6 December: the room with its target and ceiling, the outside at Boeing Field, and the fleet's watts, with the events shaded. Full tilt ends at 20:08. At 02:41 calber was asked to wake and did not. From 04:48 the hold could add no more without bosporus, which needs a hand at its power button.*

The night was not a clean cut. The hold shed the fleet from about 1,030 W at 20:25 to 360 W by 23:00. It began adding back at 02:35, ten minutes after the room fell below its target, and reached about 900 W by 04:25. The cleanest three hours run from 23:10 to 02:30: the watts level at 360 W, no event, the outside steady at 5 °C. *[Correction, 8 December 2026: The record gives the outside at 6.00 °C at 23:05 and 3.17 °C at 02:25: it fell about 3 °C over these hours. 5.05 °C is its mean over them, the figure Sections IV.C and V.B use.]* Section IV.B does its hand calculations there.

<!-- form:g2 -->

!html(hearth-soak/form/g2.html)

<!-- /form:g2 -->

## III. Pass 1: Like You're Five

<!-- form:map3 -->

!html(hearth-soak/form/map3.html)

<!-- /form:map3 -->

<!-- form:s3 -->

!html(hearth-soak/form/s3.html)

<!-- /form:s3 -->

### A. The tub

Think of the warmth in the room as water in a tub.
- **The tap** is the fleet: the computers turn electricity into heat.
- **The hole** in the bottom is the walls and windows: heat leaks out to the cold outside. The warmer the room, the fuller the tub and the faster it leaks.
- **The tub's width** is the house's *heat capacity*. A wide tub needs a lot of water to rise a little, so it rises and falls slowly.

<!-- form:g3 -->

!html(hearth-soak/form/g3.html)

<!-- /form:g3 -->

Leave the tap alone and the water settles where what comes in equals what leaks out. How long it takes to get most of the way there is the *time constant*.

<!-- form:g4 -->

!html(hearth-soak/form/g4.html)

<!-- /form:g4 -->

!html(hearth-soak/d-003.html)

*Fig. 3 (animated). A tub of warmth, the fleet's tap, and the leak to the outside.*

Orrery has measured the tub. It knows the hole (63.65 watts lost for each degree warmer than outside) and the tap. It thought the tub was 6.85 units wide: 6.85 million joules to warm the room one degree.

<!-- form:s4 -->

!html(hearth-soak/form/s4.html)

<!-- /form:s4 -->

### B. The sponge

The tub has a sponge in it: the walls, the floor and the building, all the heavy things. The sponge is huge and slow. It sits at about 26.8 °C, where the room has been kept for three weeks.

<!-- form:g5 -->

!html(hearth-soak/form/g5.html)

<!-- /form:g5 -->

When the room is warmer than the sponge, the sponge drinks heat. When the room is cooler, the sponge gives heat back.

<!-- form:s5 -->

!html(hearth-soak/form/s5.html)

<!-- /form:s5 -->

!html(hearth-soak/d-004.html)

*Fig. 4 (animated). The sponge soaks heat up on the hot day and gives it back at night.*

### C. What happened, in four pictures

!html(hearth-soak/d-005.html)

*Fig. 5 (animated). The story in four pictures, lit in turn.*

1. **Full tilt's night.** The tap ran hard (1,271 W) and the room sat at 27.6 °C, nearly a degree above the sponge. The sponge drank about 280 W. That is why the room did not rise as the tub alone said it would.
2. **The hot evening.** The room reached 28.5 °C, over the ceiling. The sponge was drinking about 490 W.
3. **The tap turned down.** At 20:08 the hold cut the tap to about 360 W, and the room fell. By 01:05 it had fallen below the sponge, and the sponge began to give back. By dawn it gave 333 W, nearly as much as the whole fleet then ran. *[Correction, 8 December 2026: At dawn the fleet ran far more than 333 W: Section II has it at about 900 W by 04:25, and the record gives 1,033 W at 06:45. 333 W is nearly the 360 W the fleet ran from 23:00 to 02:35.]* So the room fell more slowly than the tub alone says.
4. **The morning.** The hold had begun opening the tap at 02:35, when the room passed its target; by morning it ran 1,142 W. The room came back to its target in under five hours. The sponge helped, and so did a house waking up: people, breakfast, the sun.

<!-- form:s6 -->

!html(hearth-soak/form/s6.html)

<!-- /form:s6 -->

### D. Two buckets

A tub with a sponge in it is two buckets joined by a pipe.
- **The room**, the small quick bucket, holds about 11 units. It is the air, the furniture, the faces of the walls.
- **The walls**, the wide slow bucket, hold well over a hundred units. They are the rest of the building.

<!-- form:g6 -->

!html(hearth-soak/form/g6.html)

<!-- /form:g6 -->

The pipe between them carries 336 watts for every degree of difference. Only the room's bucket has the tap and the leak.

<!-- form:s7 -->

!html(hearth-soak/form/s7.html)

<!-- /form:s7 -->

!html(hearth-soak/d-006.html)

*Fig. 6 (animated). Two buckets: the small quick room and the wide slow walls, the pipe between them running one way, then the other.*

### E. What changes

!html(hearth-soak/d-007.html)

*Fig. 7. Orrery's heat capacity today; the one store asked again for the hours; and the two stores.*

Orrery judged the tub's width by how well it guessed the next ten minutes. In ten minutes the room is mostly its air answering the tap, and the air is a narrow tub. The hold, though, plans for hours. Judged on the next one to twelve hours, the same tub is about twice as wide: 12.3 units instead of 6.85.

<!-- form:g7 -->

!html(hearth-soak/form/g7.html)

<!-- /form:g7 -->

With two buckets, the guess is better still. **The hole and the tap are not changed at all. Only the width is asked again.**

<!-- form:s8 -->

!html(hearth-soak/form/s8.html)

<!-- /form:s8 -->

## IV. Pass 2: The Working Picture

<!-- form:map4 -->

!html(hearth-soak/form/map4.html)

<!-- /form:map4 -->

<!-- form:s9 -->

!html(hearth-soak/form/s9.html)

<!-- /form:s9 -->

### A. One store, as Orrery has it

The hold treats the room as one store of heat: a capacitor C charged by the heat in and drained through a resistance 1/UA to the outside:

```
C dT/dt = P + P0 + S·sun − UA (T − To)                            (1)
```

<!-- form:g8 -->

!html(hearth-soak/form/g8.html)

<!-- /form:g8 -->

- P is the fleet's watts.
- P0 is every other watt the house gets that nothing reads.
- S·sun is the sun through the windows.
- UA is the loss for each degree over the outside To.

<!-- form:g9 -->

!html(hearth-soak/form/g9.html)

<!-- /form:g9 -->

With everything steady, the room heads for T_ss = To + (P + P0 + S·sun)/UA with time constant τ = C/UA.

<!-- form:g10 -->

!html(hearth-soak/form/g10.html)

<!-- /form:g10 -->

<!-- form:b2 -->

!html(hearth-soak/form/b2.html)

<!-- /form:b2 -->

!html(hearth-soak/d-008.html)

*Fig. 8 (animated). One store as a circuit: the heat in, the room's store, the walls' loss to the outside.*

Orrery's daily fit sets C, UA, P0 and S together:
- by a Kalman filter scored on its surprise ten minutes ahead [1], [2];
- with a robust loss, so that a door does not drag the figures [5].

<!-- form:s10 -->

!html(hearth-soak/form/s10.html)

<!-- /form:s10 -->

That gave C = 6.85 MJ/°C, UA = 63.65 W/°C, P0 = 172 W and S = 1,277 W an index, τ = 29.9 h, this morning at 09:24. The fit made again at 13:15, with this morning in it, barely moved: C 6.86, UA 63.49, P0 169. **TEN MINUTES AHEAD, THE SOAK IS INVISIBLE.**

<!-- form:g11 -->

!html(hearth-soak/form/g11.html)

<!-- /form:g11 -->

### B. The three experiments, against one store

!html(hearth-soak/d-009.html)

*Fig. 9. The three experiments, each drawn as it happened, with the models beside the room. Panel 3 runs every model from the morning's own start; the dashed green line is two stores with 270 W more heat.*

**Full tilt's night (22:35 to 06:35, 8 hours).** The fleet held 1,271 W, the outside 8.07 °C, the room 27.58 °C, falling 0.008 ± 0.003 °C an hour. By (1), that is a surplus of 202 W, and the room should have risen 0.11 °C an hour. It did not.

<!-- form:g12 -->

!html(hearth-soak/form/g12.html)

<!-- /form:g12 -->

Either the house loses more than Orrery says, or something inside took the 202 W:
- With P0 as it is, a flat room needs UA = 74 W/°C, not 63.65.
- With UA as it is, P0 would have to be −30 W, which is impossible.

<!-- form:g13 -->

!html(hearth-soak/form/g13.html)

<!-- /form:g13 -->

The two stores say the walls took it: 284 W on average over those hours.

<!-- form:g14 -->

!html(hearth-soak/form/g14.html)

<!-- /form:g14 -->

<!-- form:b3 -->

!html(hearth-soak/form/b3.html)

<!-- /form:b3 -->

**Last night (23:10 to 02:30).** The room fell 0.256 °C an hour. Orrery's one store says it should have fallen 0.454, nearly twice as fast. Section IV.C works this one by hand.

<!-- form:g15 -->

!html(hearth-soak/form/g15.html)

<!-- /form:g15 -->

**This morning (06:45 to 11:35).** From 25.85 °C to 26.70 °C in 4.8 hours with 1,142 W. One store at 6.85 MJ/°C, run from the same start with the same watts and weather, ends at 26.12 °C. One store at 12.3 MJ/°C ends at 26.00. Two stores end at 26.39.

<!-- form:s11 -->

!html(hearth-soak/form/s11.html)

<!-- /form:s11 -->

### C. Last night's time constant, by hand

Three ways, all on the clean three hours. Pass 3 derives each one and puts the numbers in.

!html(hearth-soak/d-010.html)

*Fig. 10 (animated). Last night's slope and two points: the room from 23:10 to 02:30, the slope one store expects and the slope it had.*

1. **Two points.**
   - The room was 27.40 °C at 23:15 and 26.55 °C at 02:25.
   - With 360 W, P0 172 W and 5.05 °C outside, it was heading for 13.4 °C.
   - The distance left shrank from 13.99 to 13.14 °C in 3.17 hours.
   - So τ = 3.17 / ln(13.99/13.14) = **50.5 hours**, and C = τ·UA = **11.6 MJ/°C**.

   Two points read in steps of 0.05 °C are coarse: one step either way moves τ between 47.6 and 53.8 hours.
2. **The slope.**
   - At the night's mean room of 26.99 °C, the balance (1) is 864 W out.
   - The room fell 0.256 ± 0.009 °C an hour.
   - So C = 864 W × 3,600 / 0.256 = **12.2 MJ/°C** (11.7 to 12.6).
3. **The simulation.** One store run over the twenty lines with the watts and weather as they were, C chosen to fit: **11.8 MJ/°C**, missing by 0.037 °C rms. Orrery's 6.85 misses by 0.34.

<!-- form:s12 -->

!html(hearth-soak/form/s12.html)

<!-- /form:s12 -->

**THREE METHODS, ONE ANSWER: LAST NIGHT'S TIME CONSTANT WAS ABOUT 50 HOURS, NOT 30.** The whole night from 20:25 fits worse with one store (C 9.85, rms 0.19). Its first hours fell faster, as the room's own small store let go of full tilt's heat. Two stores are needed for that, and section IV.E has them.

<!-- form:g16 -->

!html(hearth-soak/form/g16.html)

<!-- /form:g16 -->

### D. The ledger: heat in, heat out

An energy ledger needs no filter and no model of the past [6]. Add up what came in and what went out by (1). Whatever is left must have gone into the room's store, or come out of it.

<!-- form:s13 -->

!html(hearth-soak/form/s13.html)

<!-- /form:s13 -->

<!-- form:b4 -->

!html(hearth-soak/form/b4.html)

<!-- /form:b4 -->

!html(hearth-soak/d-011.html)

*Fig. 11 (animated). The ledger of the night and of the morning: the heat in, the heat out, and the apparent heat capacity.*

| | Last night, 20:10 to 06:50 | This morning, 06:40 to 11:40 |
|---|---|---|
| Hours | 10.5 | 4.8 |
| In: the fleet | 23.5 MJ | 19.9 MJ |
| In: P0 | 6.5 MJ | 3.0 MJ |
| In: the sun | 0 | 3.4 MJ |
| Out: through the walls, UA (T − To) | 53.7 MJ | 24.8 MJ |
| What the house gave up (−) or kept (+) | **−23.6 MJ** | **+1.4 MJ** |
| The room moved | −2.30 °C | +0.85 °C |
| Apparent heat capacity | **10.3 MJ/°C** | **1.7 MJ/°C** |
| One store of 6.85 MJ/°C says | −15.8 MJ: 7.9 MJ unexplained | +5.8 MJ: 4.4 MJ unexplained |

A single store cannot be 10.3 MJ/°C at night and 1.7 MJ/°C in the morning. The night says the store is large. The morning, read alone, says it is tiny. The two stores resolve it:
- **At night** the room gave its own store's heat, and later the walls' as well.
- **In the morning** the walls gave 3.6 MJ that the ledger does not count, and the house made heat nothing reads.

<!-- form:g17 -->

!html(hearth-soak/form/g17.html)

<!-- /form:g17 -->

### E. Two stores

The two-store model is Bacher and Madsen's TiTm [3]:
- a room Ti of capacity Ca, with the heat in and the loss UA to the outside;
- walls Tm of capacity Cm, joined to the room by a conductance H.

<!-- form:g18 -->

!html(hearth-soak/form/g18.html)

<!-- /form:g18 -->

!html(hearth-soak/d-012.html)

*Fig. 12 (animated). Two stores as a circuit: heat into the walls at the end of full tilt, and back out of them at dawn.*

**The walls lose nothing to the outside on their own.** The house's loss stays UA, through the room. The steady state is therefore exactly the one store's: UA, P0 and the sun are kept, and only the capacities are new.

<!-- form:g19 -->

!html(hearth-soak/form/g19.html)

<!-- /form:g19 -->

Fitted on the record before 5 December 08:00, scored 1 to 12 hours ahead:
- Ca = 11.3 MJ/°C;
- Cm = 163 MJ/°C;
- H = 336 W/°C.

<!-- form:g20 -->

!html(hearth-soak/form/g20.html)

<!-- /form:g20 -->

That gives two time constants, 7.5 hours and 37 days.

<!-- form:g21 -->

!html(hearth-soak/form/g21.html)

<!-- /form:g21 -->

<!-- form:b5 -->

!html(hearth-soak/form/b5.html)

<!-- /form:b5 -->

!html(hearth-soak/d-013.html)

*Fig. 13 (animated). The walls' temperature and the heat they gave or took over forty hours, from the two stores' filter.*

The filter carries the walls' temperature line by line. It never sees it.
- It rose from 26.70 °C to 26.84 °C over full tilt's day. That is 23 MJ stored, about 6.4 kWh.
- At 20:05, the last line of full tilt, the room stood 1.47 °C above the walls, and the walls drank 494 W.
- At 01:05 the room fell below them.
- At 06:45, with the room 0.99 °C under them, they gave 333 W.

<!-- form:s14 -->

!html(hearth-soak/form/s14.html)

<!-- /form:s14 -->

Over the night as a whole the two nearly cancel: 0.55 MJ net into the walls. What the walls change is the night's *shape*:
- They take heat while the room is hot, so the first hours fall faster.
- They give it back once it is cool, so the last hours fall slower and the morning starts higher.

<!-- form:g22 -->

!html(hearth-soak/form/g22.html)

<!-- /form:g22 -->

### F. Prediction: the test that counts

The figures fitted before 08:00 on 5 December predicted the night and morning from 20:25, run forward with the watts and weather as they came. No reading of the room was used after 20:25.

<!-- form:g23 -->

!html(hearth-soak/form/g23.html)

<!-- /form:g23 -->

!html(hearth-soak/d-014.html)

*Fig. 14 (animated). Last night and this morning predicted from 20:25 by three models fitted on the record before 08:00 on 5 December.*

| Miss, °C (rms, and the mean: + the room warmer than said) | The night | The morning | The lowest it says |
|---|---|---|---|
| Orrery's one store, C 6.85 | 0.57 (+0.34) | 1.28 (+1.27) | 24.82 °C at 08:15 |
| One store for the hours, C 12.3 | 0.39 (−0.37) | 0.22 (+0.01) | 26.16 °C at 08:55 |
| **Two stores** | **0.13 (−0.05)** | **0.14 (+0.01)** | **26.04 °C at 06:45** |
| The room | | | 25.85 °C at 06:45 |

Orrery's one store has the room falling a degree too far and bottoming out 90 minutes late. Two stores have the lowest at the right minute, 0.19 °C high.

<!-- form:s15 -->

!html(hearth-soak/form/s15.html)

<!-- /form:s15 -->

<!-- form:b6 -->

!html(hearth-soak/form/b6.html)

<!-- /form:b6 -->

Over the whole record, from every second hour (201 starts):

!html(hearth-soak/d-015.html)

*Fig. 15. The miss 1 to 12 hours ahead over the whole record: Orrery's one store, the one store for the hours, and the two stores.*

| Miss, °C rms | 1 h | 3 h | 6 h | 12 h |
|---|---|---|---|---|
| Orrery's one store | 0.18 | 0.37 | 0.56 | 0.76 |
| One store for the hours | 0.19 | 0.36 | 0.49 | 0.63 |
| Two stores | 0.19 | 0.34 | 0.43 | **0.49** |
| The 13 starts it had not seen (5 Dec 08:00 to 6 Dec 01:20): Orrery's | 0.33 | 0.88 | 1.43 | 1.39 |
| The same: two stores | 0.28 | 0.55 | 0.74 | **0.29** |

One hour ahead they are level, which is where Orrery's fit is judged. At twelve hours the hours' one store cuts the miss by 16%, and two stores cut it by 35%.

<!-- form:g24 -->

!html(hearth-soak/form/g24.html)

<!-- /form:g24 -->

### G. Why the answer depends on how far ahead

For one store, the best C was scanned at each horizon separately, with every prediction started from the probes' own reading so that no filter's memory could stand in for a second store:

!html(hearth-soak/d-016.html)

*Fig. 16 (animated). The miss 1, 3, 6 and 12 hours ahead against one store's heat capacity, each prediction started from the probes: the best C grows with the horizon.*

| Horizon | 1 h | 3 h | 6 h | 12 h | All twelve together |
|---|---|---|---|---|---|
| Least miss at C | 8 MJ/°C | 9 to 10 | 12 | 14 | 13 |

**A HOUSE THAT WERE ONE STORE WOULD HAVE ONE BEST C AT EVERY HORIZON. THIS ONE HAS A BEST C THAT GROWS WITH THE HORIZON, AND THAT IS THE SIGNATURE OF A SECOND, SLOWER STORE.** Orrery's 6.85 sits below even the one-hour best, though the one-hour curve is nearly flat (0.176 °C at 6.85, 0.175 at 8). Its fit is scored on ten minutes, where the air's own half hour after a door weighs in. The same trend runs further back: the step of 17 November [12], read over its first three hours, gave 4.2 MJ/°C.

<!-- form:s16 -->

!html(hearth-soak/form/s16.html)

<!-- /form:s16 -->

<!-- form:b7 -->

!html(hearth-soak/form/b7.html)

<!-- /form:b7 -->

*The House, Measured* [9] reported that a second store "went to the doors' half hour, not to the walls" and predicted no better, so it was not kept. Two things differ here:
- **The score.** That fit was scored ten minutes ahead, which rewards the half hour. This one is scored on hours.
- **The record.** It now holds full tilt and the cut that followed it: a day a degree above the walls, then a night a degree below them. That pair shows the walls.

<!-- form:g25 -->

!html(hearth-soak/form/g25.html)

<!-- /form:g25 -->

### H. Every clock of the house

!html(hearth-soak/d-017.html)

*Fig. 17. Every clock of the house on one log scale, from the air after a door to the walls' five weeks.*

| Clock | Time constant | From |
|---|---|---|
| The air after a door | 34 min | the daily fit's door events |
| The room's store, two stores | 7.5 h | Ca, H and UA (section V.F) |
| Orrery's one store | 29.9 h | C/UA, scored ten minutes ahead |
| Last night, two points | 50.5 h | section IV.C |
| One store for the hours | 54 h (58 on the whole record) | C/UA, scored 1 to 12 hours ahead |
| The walls, two stores | 888 h, 37 days | section V.F |

<!-- form:s17 -->

!html(hearth-soak/form/s17.html)

<!-- /form:s17 -->

## V. Pass 3: The Derivation, with the Numbers Put In Last

<!-- form:map5 -->

!html(hearth-soak/form/map5.html)

<!-- /form:map5 -->

Every formula is derived in symbols first, and the numbers go in at the last line. The figures used:
- UA = 63.65 W/°C, P0 = 172.4 W, S = 1,277 W an index (Orrery's, 09:24, kept);
- C_O = 6.851 MJ/°C (Orrery's);
- Ca = 11.316 MJ/°C, Cm = 162.97 MJ/°C, H = 335.73 W/°C (two stores, fitted before last night).

<!-- form:s18 -->

!html(hearth-soak/form/s18.html)

<!-- /form:s18 -->

### A. One store: the solution

Take (1) with the inputs held constant over an interval, and write Φ = P + P0 + S·sun. Divide by C:

```
dT/dt = −(UA/C) (T − To) + Φ/C
      = −(1/τ) (T − T_ss),     τ = C/UA,   T_ss = To + Φ/UA          (2)
```

<!-- form:g26 -->

!html(hearth-soak/form/g26.html)

<!-- /form:g26 -->

Let u = T − T_ss. Then du/dt = −u/τ, so u(t) = u(0) e^(−t/τ):

```
T(t) = T_ss + (T(0) − T_ss) e^(−t/τ)                               (3)
```

At t = τ the room has gone 1 − e^(−1) = 63.2% of the way. The tangent at t = 0 reaches T_ss at t = τ.

<!-- form:g27 -->

!html(hearth-soak/form/g27.html)

<!-- /form:g27 -->

<!-- form:b8 -->

!html(hearth-soak/form/b8.html)

<!-- /form:b8 -->

!html(hearth-soak/d-018.html)

*Fig. 18 (animated). The one store's answer: the exponential toward T_ss, the time constant, and last night's three hours at its very start.*

Last night was heading for a T_ss far below the room. Its three clean hours are the first 6% of one time constant, so they look straight. That is why the slope alone, section V.C, can read C.

<!-- form:s19 -->

!html(hearth-soak/form/s19.html)

<!-- /form:s19 -->

### B. Last night's time constant by two points

Take (3) at two times t1 and t2 with the inputs constant between them, and divide:

```
(T2 − T_ss) / (T1 − T_ss) = e^(−(t2 − t1)/τ)
τ = (t2 − t1) / ln[ (T1 − T_ss) / (T2 − T_ss) ]                     (4)
C = τ · UA                                                         (5)
```

The numbers: t1 = 23:15, T1 = 27.40 °C; t2 = 02:25, T2 = 26.55 °C; Δt = 3.167 h; mean P = 359.8 W; mean To = 5.05 °C:

```
T_ss = 5.05 + (359.8 + 172.4) / 63.65 = 5.05 + 8.36 = 13.41 °C
τ    = 3.167 / ln[ (27.40 − 13.41) / (26.55 − 13.41) ]
     = 3.167 / ln( 13.99 / 13.14 ) = 3.167 / 0.0627 = 50.5 h
C    = 50.5 × 3,600 × 63.65 = 11.58 × 10⁶ J/°C = 11.6 MJ/°C
```

<!-- form:g28 -->

!html(hearth-soak/form/g28.html)

<!-- /form:g28 -->

<!-- form:b9 -->

!html(hearth-soak/form/b9.html)

<!-- /form:b9 -->

With Orrery's C, τ = 6.851 × 10⁶ / 63.65 = 107,600 s = 29.9 h. By (3), the room at 02:25 would then have been:

```
T2 = 13.41 + 13.99 × e^(−3.167 / 29.9) = 13.41 + 13.99 × 0.8995 = 13.41 + 12.58 = 25.99 °C
```

It was 26.55 °C.

<!-- form:s20 -->

!html(hearth-soak/form/s20.html)

<!-- /form:s20 -->

<!-- form:g29 -->

!html(hearth-soak/form/g29.html)

<!-- /form:g29 -->

### C. The slope method

Over a stretch short against τ, (1) is read directly. The room's mean slope s (°C an hour, fitted by least squares through the lines) and the balance at the stretch's mean values give:

```
C = [ P + P0 + S·sun − UA (T̄ − To) ] / (s / 3,600)                (6)
```

<!-- form:s21 -->

!html(hearth-soak/form/s21.html)

<!-- /form:s21 -->

<!-- form:g30 -->

!html(hearth-soak/form/g30.html)

<!-- /form:g30 -->

The numbers: P = 359.8 W, sun = 0, T̄ = 26.99 °C, To = 5.05 °C, s = −0.256 ± 0.009 °C/h:

```
imbalance = 359.8 + 172.4 − 63.65 × (26.99 − 5.05) = 532.2 − 1,396.5 = −864.3 W
C = −864.3 / (−0.256 / 3,600) = 864.3 × 3,600 / 0.256 = 12.15 × 10⁶ J/°C = 12.2 MJ/°C
with s = 0.247 or 0.265:  C = 12.6 or 11.7 MJ/°C
```

<!-- form:g31 -->

!html(hearth-soak/form/g31.html)

<!-- /form:g31 -->

What Orrery's C says the slope should have been:

```
s = −864.3 × 3,600 / 6.851 × 10⁶ = −0.454 °C/h
```

### D. The simulation and the ledger

**The simulation** applies (3) line by line, each ten minutes with that line's P, To and sun, from the first reading. C is chosen to minimize the squared miss (golden-section search [7]). On the twenty clean lines it gives C = 11.82 MJ/°C (τ = 51.6 h), rms 0.037 °C; Orrery's C gives 0.337 °C.

<!-- form:g32 -->

!html(hearth-soak/form/g32.html)

<!-- /form:g32 -->

<!-- form:b10 -->

!html(hearth-soak/form/b10.html)

<!-- /form:b10 -->

**The ledger** integrates (1) over an interval [ta, tb]:

```
C [T(tb) − T(ta)] = ∫ (P + P0 + S·sun) dt − ∫ UA (T − To) dt  ≡  Q_net     (7)
C_apparent = Q_net / ΔT                                                    (8)
```

Each integral is a sum over the ten-minute lines. Last night, 20:10 to 06:50:

```
Q_net = 23.54 + 6.52 + 0 − 53.70 = −23.65 MJ
ΔT = 25.85 − 28.15 = −2.30 °C
C_apparent = −23.65 / −2.30 = 10.3 MJ/°C
```

This morning, 06:40 to 11:40:

```
Q_net = 19.87 + 3.00 + 3.37 − 24.81 = +1.44 MJ
ΔT = 26.70 − 25.85 = +0.85 °C
C_apparent = 1.44 / 0.85 = 1.7 MJ/°C
```

<!-- form:g33 -->

!html(hearth-soak/form/g33.html)

<!-- /form:g33 -->

(8) holds only if (1) is the whole account. Section V.F adds the walls' term, and V.H the morning's missing heat.

<!-- form:s22 -->

!html(hearth-soak/form/s22.html)

<!-- /form:s22 -->

### E. Full tilt's steady night

With s ≈ 0, (1) is a balance with no store in it:

```
P + P0 + S·sun = UA (T − To)                                        (9)
```

The numbers, 22:35 to 06:35: P = 1,271.3 W, sun = 0, T = 27.58 °C, To = 8.07 °C, T − To = 19.51 °C:

```
left:   1,271.3 + 172.4 = 1,443.7 W
right:  63.65 × 19.51 = 1,241.8 W
surplus = 201.9 W
one store's rise = 201.9 × 3,600 / 6.851 × 10⁶ = 0.106 °C/h, 0.85 °C in 8 h
measured: −0.008 ± 0.003 °C/h
```

<!-- form:g34 -->

!html(hearth-soak/form/g34.html)

<!-- /form:g34 -->

Solved for one unknown with the other two kept:

```
UA = 1,443.7 / 19.51 = 74.0 W/°C          (P0 kept)
P0 = 1,241.8 − 1,271.3 = −29.6 W           (UA kept: impossible)
where one store says the room was headed: T_ss = 8.07 + 1,443.7 / 63.65 = 30.76 °C
```

<!-- form:g35 -->

!html(hearth-soak/form/g35.html)

<!-- /form:g35 -->

This is the UA–P0 ridge of [9] seen again. A house that loses 74 W/°C fits this night, but the twenty days do not support it. The two stores put the surplus into the walls: H (Tm − Ti) averaged −284 W over the same hours.

<!-- form:s23 -->

!html(hearth-soak/form/s23.html)

<!-- /form:s23 -->

### F. Two stores: state space, steady state, modes

The balance on each store:

```
Ca dTi/dt = Φ − UA (Ti − To) − H (Ti − Tm)                          (10)
Cm dTm/dt = H (Ti − Tm)                                            (11)
```

In matrix form, with x = (Ti, Tm):

```
dx/dt = A x + b,   A = [ −(UA + H)/Ca    H/Ca ]    b = [ (Φ + UA·To)/Ca ]
                       [   H/Cm         −H/Cm ]        [       0        ]     (12)
```

**The steady state.** Set (11) to zero, which gives Tm = Ti. Then (10) gives Ti = To + Φ/UA. That is (2)'s T_ss: **two stores settle exactly where one store does.** They differ only in the path.

<!-- form:g36 -->

!html(hearth-soak/form/g36.html)

<!-- /form:g36 -->

<!-- form:b11 -->

!html(hearth-soak/form/b11.html)

<!-- /form:b11 -->

**The characteristic equation.** det(A − λI) = 0:

```
λ² − tr(A) λ + det(A) = 0
tr(A)  = −(UA + H)/Ca − H/Cm
det(A) = UA·H / (Ca·Cm)
λ = tr/2 ± sqrt( tr²/4 − det )                                     (13)
```

Both roots are real and negative, because tr² > 4 det for any positive figures: the house never rings. Since det ≪ tr², the roots are well approximated by:

<!-- form:g37 -->

!html(hearth-soak/form/g37.html)

<!-- /form:g37 -->

```
λ_fast ≈ tr                 τ_fast ≈ Ca / (UA + H)                   (14)
λ_slow ≈ det / tr           τ_slow ≈ (Ca + Cm)/UA + Cm/H             (15)
```

So the walls' clock is their capacity seen through the house's loss, plus the time to fill them through H.

The numbers:

```
a11 = −(63.65 + 335.73) / 11.316 × 10⁶ = −399.38 / 11.316 × 10⁶ = −3.529 × 10⁻⁵ s⁻¹
a12 =  335.73 / 11.316 × 10⁶                                    =  2.967 × 10⁻⁵ s⁻¹
a21 =  335.73 / 162.97 × 10⁶                                    =  2.060 × 10⁻⁶ s⁻¹
a22 = −2.060 × 10⁻⁶ s⁻¹
tr  = −3.529 × 10⁻⁵ − 2.060 × 10⁻⁶ = −3.735 × 10⁻⁵ s⁻¹
det = 63.65 × 335.73 / (11.316 × 10⁶ × 162.97 × 10⁶) = 21,369 / 1.8442 × 10¹⁵ = 1.159 × 10⁻¹¹ s⁻²
tr²/4 = 3.488 × 10⁻¹⁰;   tr²/4 − det = 3.372 × 10⁻¹⁰;   sqrt = 1.836 × 10⁻⁵
λ_fast = −1.868 × 10⁻⁵ − 1.836 × 10⁻⁵ = −3.704 × 10⁻⁵ s⁻¹   τ_fast = 27,000 s = 7.50 h
λ_slow = −1.868 × 10⁻⁵ + 1.836 × 10⁻⁵ = −3.128 × 10⁻⁷ s⁻¹   τ_slow = 3.197 × 10⁶ s = 888 h = 37.0 days
by (14): τ_fast ≈ 11.316 × 10⁶ / 399.38 = 28,330 s = 7.9 h
by (15): τ_slow ≈ 174.29 × 10⁶ / 63.65 + 162.97 × 10⁶ / 335.73 = 2.738 × 10⁶ + 0.485 × 10⁶ s = 896 h
```

<!-- form:g38 -->

!html(hearth-soak/form/g38.html)

<!-- /form:g38 -->

**The modes.** Each root has a shape v, with (A − λI) v = 0, so v2/v1 = −a21 / (a22 − λ):

```
fast:  v2/v1 = −2.060 × 10⁻⁶ / (−2.060 × 10⁻⁶ + 3.704 × 10⁻⁵) = −0.059      (room 1.00, walls −0.06)
slow:  v1/v2 = −a12 / (a11 − λ_slow) = −2.967 × 10⁻⁵ / (−3.498 × 10⁻⁵) = 0.85   (room 0.85, walls 1.00)
```

<!-- form:g39 -->

!html(hearth-soak/form/g39.html)

<!-- /form:g39 -->

!html(hearth-soak/d-019.html)

*Fig. 19 (animated). The two stores' two modes: the fast one where the room moves alone, the slow one where room and walls move together.*

In the fast mode the room moves alone toward the walls, and the move is gone in a day. In the slow mode room and walls move together, over weeks. Last night was mostly the fast mode: the room fell toward the walls' 26.8 °C and the outside's pull together.

<!-- form:s24 -->

!html(hearth-soak/form/s24.html)

<!-- /form:s24 -->

### G. Ten minutes at a time: the matrix exponential

Over one ten-minute line the inputs are held, and (12) has the exact solution:

```
x(t + Δt) = x_ss + e^(A Δt) (x(t) − x_ss)                          (16)
```

Here x_ss = (T_ss, T_ss). For a 2×2 matrix with distinct roots, Sylvester's formula gives the exponential exactly [8]:

```
e^(A Δt) = [ e^(λ1 Δt) (A − λ2 I) − e^(λ2 Δt) (A − λ1 I) ] / (λ1 − λ2)       (17)
```

<!-- form:g40 -->

!html(hearth-soak/form/g40.html)

<!-- /form:g40 -->

The numbers, for Δt = 600 s: e^(λ_fast·600) = e^(−0.02222) = 0.97802, and e^(λ_slow·600) = e^(−0.000188) = 0.99981, so

```
e^(A·600) = [ 0.97906   0.01760 ]
            [ 0.00122   0.99878 ]
```

<!-- form:g41 -->

!html(hearth-soak/form/g41.html)

<!-- /form:g41 -->

In one line the room keeps 97.9% of its distance from steady and takes 1.8% of the walls' distance. The walls take 0.12% of the room's. The filter (`kf2` in `hearth_soak.py`) uses (16) as its prediction step and the probes as its measurement of Ti alone. The walls are never measured: they are carried.

<!-- form:s25 -->

!html(hearth-soak/form/s25.html)

<!-- /form:s25 -->

### H. This morning's climb

One store, by (3) solved for the time to go from T0 to T1 toward T_ss:

```
t = τ ln[ (T_ss − T0) / (T_ss − T1) ]                               (18)
```

The numbers, the morning's mean P = 1,142 W, sun = 0.158, To = 3.90 °C:

```
T_ss = 3.90 + (1,142 + 172.4 + 1,277 × 0.158) / 63.65 = 3.90 + 1,516.2 / 63.65 = 27.72 °C
ln[ (27.72 − 25.85) / (27.72 − 26.70) ] = ln( 1.87 / 1.02 ) = 0.606
Orrery's τ 29.9 h:      t = 0.606 × 29.9 = 18.1 h
the night's τ 51.6 h:   t = 0.606 × 51.6 = 31.3 h
measured:               4.83 h  →  τ = 4.83 / 0.606 = 7.97 h,  C = 7.97 × 3,600 × 63.65 = 1.83 MJ/°C
```

<!-- form:s26 -->

!html(hearth-soak/form/s26.html)

<!-- /form:s26 -->

The room alone against walls held at 26.84 °C, by (10) with Tm fixed:

```
Ti_ss' = (Φ + UA·To + H·Tm) / (UA + H) = (1,516.2 + 248.2 + 9,010.9) / 399.38 = 26.98 °C
τ' = Ca / (UA + H) = 7.87 h;   t = 7.87 × ln[ (26.98 − 25.85) / (26.98 − 26.70) ] = 7.87 × 1.395 = 11.0 h
```

<!-- form:g42 -->

!html(hearth-soak/form/g42.html)

<!-- /form:g42 -->

**No model gives 4.83 hours from these figures.** The morning's three parts, each with the balance (1) at the measured room, the walls' give-back H (Tm − Ti), and what Ca's rise needed, Ca·ΔT/Δt:

<!-- form:g43 -->

!html(hearth-soak/form/g43.html)

<!-- /form:g43 -->

| | Hours | Room | Balance | Walls | Ca needs | Short |
|---|---|---|---|---|---|---|
| The rise, 06:45 to 09:25 | 2.67 | 25.85 → 26.40 | −60 W | +259 W | +648 W | **+449 W** |
| Flat, 09:25 to 10:45 | 1.33 | 26.40 → 26.35 | +211 W | +161 W | −118 W | **−490 W** |
| The sun, 10:45 to 11:35 | 0.83 | 26.35 → 26.70 | +407 W | +94 W | +1,320 W | **+819 W** |

The rise had about 450 W more than the balance counts. The flat hour and a third lost about 490 W the balance does not count: something open, perhaps, though the fit marks no event. The last climb, in the sun, had about 820 W more: the sun's index at this low December angle may undercount what comes through the windows.

<!-- form:g44 -->

!html(hearth-soak/form/g44.html)

<!-- /form:g44 -->

<!-- form:b12 -->

!html(hearth-soak/form/b12.html)

<!-- /form:b12 -->

Over the whole morning, run from 06:45, a steady extra heat ends each model at the room's 26.70 °C:
- two stores need +270 W;
- Orrery's one store needs +248 W;
- one store at 12.3 needs +519 W.

<!-- form:g45 -->

!html(hearth-soak/form/g45.html)

<!-- /form:g45 -->

**THE MORNING SAYS LESS ABOUT HEAT CAPACITY THAN ABOUT A WAKING HOUSE.** P0 is a twenty-day average, 172 W. A Sunday morning has more.

<!-- form:g46 -->

!html(hearth-soak/form/g46.html)

<!-- /form:g46 -->

### I. Fitting: ten minutes against the hours

**Orrery's fit** [9] chooses θ = (C, UA, P0, S, q) to minimize, over every ten-minute line k, the Huber-weighted [5] negative log likelihood of the filter's one-step surprise ε_k = y_k − ŷ_(k|k−1), with variance S_k [1], [2], [4]:

```
J_10min(θ) = Σ_k [ ρ_Huber( ε_k / sqrt(S_k) ) + ½ ln S_k ]          (19)
```

<!-- form:g47 -->

!html(hearth-soak/form/g47.html)

<!-- /form:g47 -->

That weighs what happens in ten minutes: the air after a door, the probes' steps.

<!-- form:b13 -->

!html(hearth-soak/form/b13.html)

<!-- /form:b13 -->

**This report keeps UA, P0 and S** (the steady balance the long record fixes) and chooses the capacities to minimize the miss at each of the twelve horizons. Every second hour s, the filter's state is taken and the model is run open loop with the record's inputs:

```
J_hours(θ) = Σ_(h=1..12)  mean_s [ y_(s+h) − ŷ_(s+h|s)(θ) ]²         (20)
```

<!-- form:g48 -->

!html(hearth-soak/form/g48.html)

<!-- /form:g48 -->

The minimizer is Nelder–Mead [7] on log-parameters, from two starts.

For two stores the filter's noise on the walls needs care:
- **Tied** to the room's (a tenth of it), it lets the walls' state jump at each event. Cm then comes out at 59 MJ/°C and τ_slow at 15 days.
- **Held** at 10⁻⁸ °C² a second (the walls cannot jump), Cm comes out at 163 MJ/°C and τ_slow at 37 days.

<!-- form:g49 -->

!html(hearth-soak/form/g49.html)

<!-- /form:g49 -->

The room's Ca is 11.1 against 11.3 either way. Ca is well fixed; **Cm is not.** Section IX says so.

<!-- form:s27 -->

!html(hearth-soak/form/s27.html)

<!-- /form:s27 -->

### J. Specific heats: what each capacity weighs

A heat capacity is a sum, C = Σ m_i c_i, of each mass times its specific heat. Taking water at 4,186 J/(kg·K), concrete at about 880 [11] and air at 1,005 at 1.2 kg/m³:

```
m_water    = C / 4,186
m_concrete = C /   880
V_air      = C / (1,005 × 1.2)                                     (21)
```

<!-- form:g50 -->

!html(hearth-soak/form/g50.html)

<!-- /form:g50 -->

!html(hearth-soak/d-020.html)

*Fig. 20. What each heat capacity weighs in water and in concrete.*

| | MJ/°C | Water | Concrete |
|---|---|---|---|
| Orrery's one store | 6.85 | 6.851 × 10⁶ / 4,186 = 1,637 kg | 7.8 t |
| One store for the hours | 13.24 | 3,160 kg | 15.0 t |
| Two stores: the room, Ca | 11.32 | 2,700 kg | 12.9 t |
| Two stores: the walls, Cm | 163 (59) | 38,900 kg | 185 t (67 t) |

The air of a 60 m³ room holds 60 × 1.2 × 1,005 = 0.072 MJ/°C, 0.6% of Ca. **The room's store is its furnishings and the faces of its walls: about 13 tonnes of concrete's worth, or 2.7 tonnes of water.** The walls' 67 to 185 tonnes is more than a flat's own finishes. If it is real, it is the slab and the building around the flat.

<!-- form:s28 -->

!html(hearth-soak/form/s28.html)

<!-- /form:s28 -->

### K. What it means for the hold

The hold's budget [10] is the watts that would stop the room's slope and close its error to the target T*, clamped at ±600 W:

```
budget = −[ UA (T − T*) + C dT/dt ]                                (22)
```

<!-- form:g51 -->

!html(hearth-soak/form/g51.html)

<!-- /form:g51 -->

!html(hearth-soak/d-021.html)

*Fig. 21 (animated). The hold's slope term at two moments of its own log, with each heat capacity.*

At 01:04 last night the room was 26.85 °C, 0.15 over its target, falling 0.29 °C/h:

```
UA term:   63.65 × 0.15                      =    9.5 W
C term, Orrery's:  6.851 × 10⁶ × (−0.29) / 3,600 = −551.9 W   → budget = −(9.5 − 551.9) = +542 W
C term, Ca:        11.32 × 10⁶ × (−0.29) / 3,600 = −911.6 W   → budget = +902 W, held at +600 W
C term, the hours: 13.24 × 10⁶ × (−0.29) / 3,600 = −1,066.7 W → budget = +1,057 W, held at +600 W
```

<!-- form:s29 -->

!html(hearth-soak/form/s29.html)

<!-- /form:s29 -->

At 11:17 this morning the room was 26.55 °C, 0.15 under, rising 0.37 °C/h with the sun out:

```
C term, Orrery's:  6.851 × 10⁶ × 0.37 / 3,600 = 704.1 W   → budget = −(−9.5 + 704.1) = −695 W, held at −600 W
C term, Ca:        11.32 × 10⁶ × 0.37 / 3,600 = 1,163 W   → budget = −1,154 W, held at −600 W
C term, the hours: 13.24 × 10⁶ × 0.37 / 3,600 = 1,361 W   → budget = −1,351 W, held at −600 W
```

<!-- form:g52 -->

!html(hearth-soak/form/g52.html)

<!-- /form:g52 -->

<!-- form:b14 -->

!html(hearth-soak/form/b14.html)

<!-- /form:b14 -->

A larger C makes the hold answer the room's slope harder. At 01:04 it would have added the full 600 W where it added 542; at 11:17 it was at the clamp already.

<!-- form:g53 -->

!html(hearth-soak/form/g53.html)

<!-- /form:g53 -->

The risk runs the other way too. In a two-store house the slope is partly the room settling toward the walls, which stops by itself. A hold that answers all of it at C = 13 will overshoot more often than one at C ≈ 9 to 11, which is the scan's best at the hold's own horizon of one to three hours (Fig. 16) and the two stores' Ca.

<!-- form:g54 -->

!html(hearth-soak/form/g54.html)

<!-- /form:g54 -->

## VI. The New Orrery Values

<!-- form:map6 -->

!html(hearth-soak/form/map6.html)

<!-- /form:map6 -->

!html(hearth-soak/d-022.html)

*Fig. 22. The values: Orrery's now, the one store for the hours, and the two stores. \* The walls' figures change with the noise allowed them (section V.I).*

**In Orrery now,** from the daily fit of 6 December 09:24, unchanged by this report and used by the hold:
- C 6.85 MJ/°C;
- UA 63.65 W/°C;
- P0 172 W;
- the sun 1,277 W an index;
- τ 29.9 h;
- the door's air 34 min.

<!-- form:g55 -->

!html(hearth-soak/form/g55.html)

<!-- /form:g55 -->

<!-- form:b15 -->

!html(hearth-soak/form/b15.html)

<!-- /form:b15 -->

The live screens, taken after the label fix:

![](hearth-soak/live/heat-diagram.png)

*Fig. 23. Heat > Diagram at 13:34. The weather line now names Boeing Field, the station the hold has read since 27 November. Its ledger at that minute is this report's morning in small. The room is rising 0.40 °C an hour; C 6.9 counts 756 W soaking up; and the balance infers 986 W of other heat, where P0 and the sun allow about 640 W at a clear noon.*

![](hearth-soak/live/heat-hearth.png)

*Fig. 24. Heat > Hearth at 13:34: mode act, target 26.7 °C, ceiling 27.2 °C. The hold's law is acting with UA 64 W/°C and C 6.9 MJ/°C. The room is 26.75 °C, rising 0.40 °C an hour, and its budget is held at −600 W.*

**Proposed for the hours**, not applied:
- a one-store C of **12.3 MJ/°C** (τ 54 h), or between 9 and 11 for the hold's slope term (section V.K);
- or **two stores**: Ca 11.3 MJ/°C, Cm 163 MJ/°C (59 to 163), H 336 W/°C.

<!-- form:s30 -->

!html(hearth-soak/form/s30.html)

<!-- /form:s30 -->

## VII. What Changed in Orrery

<!-- form:map7 -->

!html(hearth-soak/form/map7.html)

<!-- /form:map7 -->

1. **The Diagram's weather line** (`src/heat.rs`). It printed "SeaTac airport" as a fixed string, nine days after the hold moved to Boeing Field.
   - A new function, `outside_place`, takes the place from the plan's `outside_from` and its probe list.
   - It falls back to the probe's key, and then to "the outside".
   - The Hearth panel uses it too.
   - The heat tests have three new claims: the Boeing Field place, a bare key, and nothing named.
   - The release build passes, and the 11 heat tests pass.
   - The binary was rebuilt and shot (Fig. 23). It is **not installed** and **not committed**.
2. **`tools/report/hearth_soak.py`**, new. It computes every number here from `docs/hearth-soak/`: the hand methods, the one- and two-store fits by (20), the probe-started scan, the predictions, the walls, the morning, the roots and the hold's terms. It runs in about 45 s.
3. **`tools/report/soak_diagrams.py`**, new. The twenty-two pictures, from `soak.json` and `curves.tsv`.
4. **`tools/report/hearth-soak-shots.list`**, new. The two live shots, for `double-shots.sh`.

<!-- form:s31 -->

!html(hearth-soak/form/s31.html)

<!-- /form:s31 -->

The hold, its mode, its figures and its target are as they were. Nothing here commands the fleet.

<!-- form:g56 -->

!html(hearth-soak/form/g56.html)

<!-- /form:g56 -->

## VIII. For Paul to Decide

<!-- form:map8 -->

!html(hearth-soak/form/map8.html)

<!-- /form:map8 -->

1. **The hold's C.** There are three choices:
   - **(a)** Keep 6.85 MJ/°C, as the daily fit sets it.
   - **(b)** Set the slope term's C to about 10 MJ/°C: the one-store best at one to three hours, and close to the two stores' room. This is the smallest change that follows the evidence.
   - **(c)** Set it to 12.3 to 13.2, the best for twelve hours. That answers slopes hardest and risks overshoot (section V.K).
   - A change to (b) or (c) is one figure in the hold, or a rule that the daily fit's C be scored on (20) instead of (19).
2. **Two stores in the hold.** The hold would carry the walls' temperature as the filter does, and its budget would gain the walls' pull, H (Tm − Ti). It would know at dawn that 333 W is coming free, and at the end of a hot day that the walls will keep drinking. This is a larger change and has no proof yet: write its claims first (HT5).
3. **The weather lag.** The hold weighs the outside over its τ: 29.9 h today, 54 h for the hours.
4. **More heat in the mornings.** P0 is one figure for day and night. The morning needed about 270 W more. A morning P0, or the flat's own meter (HT1), would separate a waking house from a heat capacity.

<!-- form:s32 -->

!html(hearth-soak/form/s32.html)

<!-- /form:s32 -->

## IX. What Is Not Settled

<!-- form:map9 -->

!html(hearth-soak/form/map9.html)

<!-- /form:map9 -->

- **UA against P0.** Kept from Orrery's fit, so every capacity here inherits them. Full tilt's night alone says UA 74 with P0 as it is, the same ridge [9] found. A wrong UA moves C in proportion.
- **The watts are a model.** If the fleet draws 10% more than `power.json` says, every capacity is about 10% larger.
- **The walls' capacity is weakly fixed:** 59 or 163 MJ/°C, 15 or 37 days, by the noise allowed. The room's 11.1 to 11.3 is not.
- **The test is short.** The night and morning are 13 starts and one event each of cooling and warming. A second cut, planned, would test (20)'s figures properly.
- **The morning's extra heat** is inferred, not read: 450 W in, 490 W out, 820 W in, in three parts. A thermometer in the rest of the flat, or its meter, would say what it was.
- **The hold made the data.** It shed because the room was hot and added because it was cold, so the watts are not independent of the room [4]. The held-out prediction is the check that matters.
- **One room.** Both probes are on saskatchewan, in one place.

<!-- form:s33 -->

!html(hearth-soak/form/s33.html)

<!-- /form:s33 -->

## X. Method

<!-- form:map10 -->

!html(hearth-soak/form/map10.html)

<!-- /form:map10 -->

1. The record: `hearth-fit.py QUEUE --record docs/hearth-soak/record.tsv --out docs/hearth-soak/fit-now.json`, to 13:15. The hold's figures were copied from `QUEUE/hearth/fit.json` (09:24) as `fit-orrery.json`.
2. `python3 tools/report/hearth_soak.py` writes `docs/hearth-soak/soak.json` and `curves.tsv`.
3. `python3 tools/report/soak_diagrams.py` writes `docs/hearth-soak/d-001.html` to `d-022.html`.
4. The live shots: `SHOTS=tools/report/hearth-soak-shots.list OUT=docs/hearth-soak/live SIZE=1600x1000 sh tools/report/double-shots.sh QUEUE`.
5. The page: `tools/report/all.sh`, line `hearth-soak`.

<!-- form:s34 -->

!html(hearth-soak/form/s34.html)

<!-- /form:s34 -->

Every picture was checked in headless Chrome, still and in motion, as a contact sheet.

<!-- form:g57 -->

!html(hearth-soak/form/g57.html)

<!-- /form:g57 -->

<!-- form:data -->

## Test Data and Simulations

Everything comes from the record, docs/hearth-soak/record.tsv: one line every ten minutes from 16 November 14:05 to 6 December 13:15, 479 hours and 2,876 lines, 2,456 of them with the room read. Each line holds the room, the median of the two Geiger counters' thermometers on saskatchewan, read in tenths; the fleet's watts by the power model, a model and not a meter; and the outside air at Boeing Field. Six events, a window or a door, are left out of every score. The fits used the record before 08:00 on 5 December, 191 starts every second hour, scored on their predictions 1 to 12 hours ahead; last night and this morning were predicted from 20:25 by figures that never saw them. tools/report/hearth_soak.py computes every number from that folder and commands nothing.

| Measured | The house did | Orrery's one store says | Asked again for the hours |
|---|---|---|---|
| Full tilt's night, 22:35 to 06:35 | −0.008 ± 0.003 °C an hour | +0.106 °C an hour, 0.85 °C in 8 h | the walls took 284 W |
| Last night, 23:10 to 02:30 | −0.256 ± 0.009 °C an hour | −0.454 °C an hour | C 11.6 to 12.2 MJ/°C by hand; τ 50.5 h |
| This morning, 25.85 to 26.70 °C | 4.83 h | 18.1 h | no model; about 270 W more heat |
| Night and morning from 20:25, unseen |  | miss 0.87 °C rms | one store 0.35; two stores 0.13 |
| The whole record, 12 h ahead | 201 starts | miss 0.76 °C rms | one store 0.63; two stores 0.49 |
| Heat capacity |  | 6.85 MJ/°C, τ 29.9 h | 12.3 MJ/°C, τ 54 h; two stores 11.3 and 163 |

!html(hearth-soak/form/data.html)

Fig. T2 is a simulation: equation (3), T(t) = T_ss + (T(0) − T_ss) e^(−t / τ), run forward over last night's three clean hours, where T(t) is the room t hours after 23:15, T(0) = 27.40 °C, T_ss = 13.41 °C is where the room was heading with 360 W in and 5.05 °C outside, and τ is the time constant. With Orrery's τ of 29.9 hours it ends at 25.99 °C at 02:25; with the night's τ of 50.5 hours it ends at the 26.55 °C the probes read, which is how that τ was found (Section V.B). Fig. T1 is a replay of the measured misses in the abstract's table and Section IV.F.

<!-- /form:data -->

## References

[1] R. E. Kalman, "A new approach to linear filtering and prediction problems," *Trans. ASME, J. Basic Eng.*, vol. 82, no. 1, pp. 35–45, 1960.

[2] H. Madsen and J. Holst, "Estimation of continuous-time models for the heat dynamics of a building," *Energy and Buildings*, vol. 22, no. 1, pp. 67–79, 1995.

[3] P. Bacher and H. Madsen, "Identifying suitable models for the heat dynamics of buildings," *Energy and Buildings*, vol. 43, no. 7, pp. 1511–1522, 2011.

[4] L. Ljung, *System Identification: Theory for the User*, 2nd ed. Upper Saddle River, NJ, USA: Prentice Hall, 1999.

[5] P. J. Huber, "Robust estimation of a location parameter," *Ann. Math. Statist.*, vol. 35, no. 1, pp. 73–101, 1964.

[6] M. F. Fels, "PRISM: An introduction," *Energy and Buildings*, vol. 9, no. 1–2, pp. 5–18, 1986.

[7] J. A. Nelder and R. Mead, "A simplex method for function minimization," *Comput. J.*, vol. 7, no. 4, pp. 308–313, 1965.

[8] C. Moler and C. Van Loan, "Nineteen dubious ways to compute the exponential of a matrix, twenty-five years later," *SIAM Rev.*, vol. 45, no. 1, pp. 3–49, 2003.

[9] P. Richeson, "The House, Measured: ten days of the fleet's heat, the doors and the oven taken out, and the figures the hold now uses," Orrery lab report, `docs/hearth-house-lab-report.md`, 27 Nov. 2026.

[10] P. Richeson, "Keeping the Room: how to use, read and look after the thermal regulation," Orrery lab report, `docs/hearth-regulation-lab-report.md`, Nov. 2026.

[11] *ASHRAE Handbook—Fundamentals*. Atlanta, GA, USA: ASHRAE, 2021, material properties of building assemblies.

[12] P. Richeson, "The Room Turns: a step of 428 W, the room's answer," Orrery lab report, `docs/hearth-response-lab-report.md`, 17 Nov. 2026.
