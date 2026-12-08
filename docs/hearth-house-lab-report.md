# The House, Measured: Ten Days of the Fleet's Heat, the Doors and the Oven Taken Out, and the Figures the Hold Now Uses

*Paul Richeson · Lab Report — IEEE Format · 27 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery.

Companions: `tools/hearth-fit.py` (the fit: every number in sections III to IX, and what the hold adopts); `tools/hearth-fit-check.py` (its proof on a made-up house, 23 claims); `tools/hearth_regulator.py` (the hold, which takes the fit's figures); `tools/hearth-hold-check.py` (the hold's proof, 63 claims, six of them new); `tools/report/hearth_house_figs.py` (every picture here, drawn from `docs/hearth-house/`); `docs/hearth-response-lab-report.md` and `docs/hearth-regulation-lab-report.md` (the two reports whose figures this one replaces).

The film of this report: [The House, Measured, on film](hearth-house-film.html) (7:44, slides, no sound; `tools/report/hearth-house_film.py`, `docs/hearth-house/storyboard.json`).

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(hearth-house/form/seal.html)

**TL;DR.** Ten days of the fleet's heat give the house a heat capacity of 6.25 MJ/°C, a loss of 63 W/°C, 154 W of heat nothing reads plus the sun, and a time constant of 27.5 hours. On hours they had not seen, the new figures miss the room by 0.76 °C six hours ahead, where the figures in use until then missed by 1.28 °C.

**Question.** What are the house's heat capacity, its loss a degree, its other heat, and its time constants, from all of the record and not one afternoon of it?

**Summary.** The fleet has been the house's only heater since the evening of 16 November. Ten days and eighteen hours of record (1,552 ten-minute lines of the room's two probes, the fleet's watts and the outside air at Boeing Field) were fitted as one store of heat with a Kalman filter and Huber's robust loss; 26 stretches the balance could not describe, 18 cold (mostly the morning door) and 8 warm (mostly the kitchen), were taken out and the fit made again. It gives a heat capacity of 6.25 MJ/°C, a loss of 63 W/°C, 154 W of heat nothing reads and the sun up to 540 W at a clear noon, a time constant of 27.5 hours, and about 33 minutes for the air after a door. Each half of the record, fitted alone, predicts the other with a miss of 0.76 °C six hours ahead and 1.21 °C twelve hours ahead, against 1.28 and 2.11 °C for the figures in use until then; the days' own balance gives UA 64 ± 12 W/°C. Boeing Field's air fits better than SeaTac's by 51 in the log likelihood. The hold took the new figures at 08:36 on 27 November. Not settled: the two halves disagree on UA (69 against 90 W/°C), and over days the room wanders about two degrees from any constant balance.

!html(hearth-house/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work changed parts of this story. The fit runs once a day, and its figures moved: at 09:24 on 6 December it gave a heat capacity of 6.85 MJ/°C, a loss of 63.65 W/°C, 172 W of heat nothing reads, the sun 1,277 W an index, and a time constant of 29.9 hours. That day *The Soak* asked the one store again, scored one to twelve hours ahead instead of ten minutes ahead, and found a heat capacity of 12.3 MJ/°C; two stores, the room at 11.3 MJ/°C and the walls at 163 MJ/°C, predicted hours they had not seen to 0.13 °C, against 0.87 °C for the one store. It says the two-store fit of Section VI was scored ten minutes ahead, which rewards the doors' half hour, on a record without full tilt's hot day and the cut that followed. On Paul's word that evening, the hold's budget uses a heat capacity of 10 MJ/°C in its slope term (`hearth.py QUEUE set c 10`), while its bound on a warming probe keeps the fit's C (docs/plan.md, HT9). The Heat Diagram's weather line still said "SeaTac airport" nine days after the move to Boeing Field; since 6 December it reads the station from the plan. And `tools/hearth-check.sh`, which Section XI says passes, was found on 6 December to fail on the committed code: it still expects SeaTac's probe (docs/plan.md, HT11).

<!-- /form:update -->

**Abstract.** Paul, 27 November 2026: "Look at the Orrery logs. We have now been seeing a week of heating activity. Can we find better, more fitting values for heat capacity and thermal mass, and thermal rate measurements and time constants? Sometimes we open the door, and sometimes we bake, so there are data inconsistencies, but in general we have the delta T to the outside. Now that we have more and longer data, calculate new, updated values, adjust, implement, and write a lab report." And, while the work was under way: "A more accurate temperature source is KBFI (Boeing Field), the nearest ASOS."

The fleet has been the house's only heater since the evening of 16 November. Ten days and eighteen hours of record were read: the room's two probes, the fleet's watts and the outside air, ten minutes a line, 1,552 lines. The house was fitted as one store of heat warmed by the fleet, by heat nothing reads, and by the sun, and losing heat through its walls. A Kalman filter carried the room from line to line, and a robust loss stopped the doors, the oven and the probes' own faults from pulling the figures. Then the stretches the balance could not describe were taken out and the fit was made again.

| | Until today | Now |
|---|---|---|
| Heat capacity C | 4.2 MJ/°C (one step's first three hours) | **6.25 MJ/°C** |
| Loss a degree UA | 66 W/°C (the steady stretches' line) | **63 W/°C** |
| Heat nothing reads P0 | 37 W | **154 W**, and the sun up to **540 W** at a clear noon |
| Time constant τ = C/UA | 9.7 h in the hold's weather lag | **27.5 hours** |
| The air's own time constant | not measured | **about 33 minutes** after a door |
| The outside air | SeaTac (KSEA) | **Boeing Field (KBFI)** |

*[Correction, 8 December 2026: The row says τ = C/UA, but this column's own figures, C 4.2 MJ/°C and UA 66 W/°C, give 4.2 million joules a degree over 66 watts a degree = 63,600 seconds, 17.7 hours, not 9.7. The 9.7 hours is what the code's figures until 18 November give (Section VII), C 4.2 and UA 120: 4.2 million over 120 = 35,000 seconds, 9.7 hours.]*

The new figures were tested on hours they had not seen: each half of the record was fitted alone and made to predict the other. Six hours ahead they miss the room by 0.76 °C (root mean square); the figures in use until today missed by 1.28 °C, and always low, because they left out about 150 W of heat the house has. Twelve hours ahead: 1.21 °C against 2.11 °C. The days' own balance, which needs no filter, gives UA 64 ± 12 W/°C, the same.

The hold took the new figures at 08:36 today and has used them since; it reads Boeing Field. The fit runs again by itself once a day and is taken only if it passes the same test. Not settled: the two halves disagree on UA (69 against 90 W/°C), because a leaky house with more hidden heat fits nearly as well as a tight one with less; and over days the room wanders about two degrees from any constant balance, as heat nothing reads comes and goes.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** The house's own heater is switched off, so the computers warm it: computers get warm while they work. A helper decides how many of them run, to keep the room just right, and to do that well it has to know the house. How much warmth can the house soak up, like a big sponge? How fast does warmth leak out through the walls? How slowly does the room change? So we watched the room, the computers and the air outside for ten days. Sometimes someone opened the door and the room went cold for a little while; sometimes someone baked and it went warm. Those times were set aside, because they are not the house. What was left showed a bigger sponge than we thought, and more warmth from people and the sun. With the new numbers, the helper's guesses come closer. (Figs. P1 and P2.)

!html(hearth-house/form/pass1.html)

**For everyone.** Since 16 November the fleet of computers has been the house's only heater, and Orrery's hold decides how many watts it runs to keep the room at its target. The hold needs four figures for the house: the heat it stores for each degree, the watts it loses for each degree over the outside, the heat it gets that nothing reads (people, the kitchen, the sun), and how slowly it answers. Ten days of record were read: the room's two thermometers, the fleet's watts and the air at Boeing Field, the nearest airport. A first fit found the figures that best explain the room and marked 26 stretches they could not: 18 cold, mostly the morning door, and 8 warm, mostly the kitchen. Those were taken out and the fit made again. Then each half of the record predicted the other: six hours ahead, the new figures miss by 0.76 °C, the old ones by 1.28 °C. (Figs. P3 and P4.)

!html(hearth-house/form/pass2.html)

**For the engineer.** The room is one store of heat: C dT/dt = P + P₀ + S·sun − UA (T − T_out), where T is the room, T_out the outside air, P the fleet's watts, P₀ the heat nothing reads, sun an index of the sun's height and cloud, S the watts one unit of it brings, UA the watts lost per degree over the outside, and C the joules per degree. A Kalman filter carries T every ten minutes; a simplex search moves C, UA, P₀ and S to shrink the filter's surprises, each counted by Huber's loss: squared up to 1.5 standard deviations, in proportion beyond. A line whose surprise passes four times the typical one is an event and is left out. The fit gives C = 6.25 MJ/°C, UA = 63.0 W/°C, P₀ = 154 W and S = 1,456 W, so τ = C/UA = 27.5 hours. Whole days, summed, give UA = 63.8 ± 12.4 W/°C. (Figs. P5 and P6.)

!html(hearth-house/form/pass3.html)

<!-- /form:passes -->

## I. The questions

<!-- form:map1 -->

!html(hearth-house/form/map1.html)

<!-- /form:map1 -->

1. What are the house's heat capacity, its loss a degree, its other heat, and its time constants, from all of the record and not one afternoon of it?
2. How are the doors, the oven and the probes' faults kept out of those figures?
3. Is Boeing Field's air better than SeaTac's for this?
4. Are the new figures better? Better at what, by how much, and how is that known?
5. What changes in Orrery, and what does the hold now do differently?

<!-- form:s1 -->

!html(hearth-house/form/s1.html)

<!-- /form:s1 -->

## II. What the reader needs

<!-- form:map2 -->

!html(hearth-house/form/map2.html)

<!-- /form:map2 -->

**The balance.** The room is one store of heat:

    C dT/dt = P + P0 + S·sun − UA (T − To)                            (1)

T is the room and To the outside; P is the fleet's watts; P0 every other watt the house gets that nothing reads (people, the kitchen, the rest of the flat); S·sun the sun through the windows, with sun an index made from the sun's height and the airport's cloud (0 at night or under full overcast, about 0.37 at a clear November noon here); UA the watts lost for each degree the room stands over the outside; C the joules that warm the room a degree. Every symbol but C, UA, P0 and S is recorded.

<!-- form:s2 -->

!html(hearth-house/form/s2.html)

<!-- /form:s2 -->

**Heat capacity and thermal mass are one thing said two ways.** C is the thermal mass counted in joules a degree. 6.25 MJ/°C is the heat of 1,500 kg of water, or about six tonnes of wood, plaster and brick, warmed a degree. The air of a room of 60 m³ holds 0.07 MJ/°C; the rest is the walls, the floor and the furniture.

<!-- form:g1 -->

!html(hearth-house/form/g1.html)

<!-- /form:g1 -->

**The thermal rate.** UA is a conductance, in watts a degree. Its inverse, 1/UA, is the house's thermal resistance: 0.016 °C a watt.

<!-- form:g2 -->

!html(hearth-house/form/g2.html)

<!-- /form:g2 -->

<!-- form:b1 -->

!html(hearth-house/form/b1.html)

<!-- /form:b1 -->

**The time constant.** With nothing changing, the room approaches the temperature it settles at,

    T_ss = To + (P + P0 + S·sun) / UA                                 (2)

by an exponential with time constant τ = C/UA. After a change it has gone 63% of the way in one τ, 95% in three.

<!-- form:g3 -->

!html(hearth-house/form/g3.html)

<!-- /form:g3 -->

**The filter.** A Kalman filter [1] holds a guess of the room and how sure it is. Each ten minutes it moves the guess by (1), then compares the probes with it. The difference is its *surprise*. The four unknowns are moved until the surprises are as small as they can be made: the prediction-error method [2], [3], [4]. A surprise counts by its square up to 1.5 standard deviations and in proportion beyond, Huber's loss [5], so one wild ten minutes cannot drag the answer.

<!-- form:g4 -->

!html(hearth-house/form/g4.html)

<!-- /form:g4 -->

## III. The record

<!-- form:map3 -->

!html(hearth-house/form/map3.html)

<!-- /form:map3 -->

![The room, the outside at both airports, and the fleet's watts, 16 to 27 November](hearth-house/week.png)

*Fig. 1. The record. Blue bands are cold events, orange warm ones, gray the probe machine starting.*

<!-- form:s3 -->

!html(hearth-house/form/s3.html)

<!-- /form:s3 -->

| | |
|---|---|
| From, to | 16 November 14:05 to 27 November 08:35, 258.5 hours |
| Lines | 1,552, ten minutes each |
| The room | the two Geiger counters' thermometers on saskatchewan (probes 7F7E and C2EA), each line's median, each probe set at its usual place against the other |
| The fleet | 185 to 1,383 W, by the power model (`tools/plans/power.json`); a model, not a meter |
| The outside | Boeing Field (KBFI), 385 observations, −0.5 to 16.1 °C |
| The house's own heating | off throughout |

**What was left out before any fit.** saskatchewan restarted three times (16, 18 and 24 November). Each time its counters read the room cold and warmed with the machine, so its first three hours after each start, 59 lines, are not read. Three lines had no watts or no probe. **Probe C2EA jumps about 0.8 °C by itself every four hours and twenty minutes**, for one line, and the other probe does not. A probe that stands 0.35 °C from its own neighbors of the half hour either side while the other does not is left out of that line, and the room is read from the other (94 lines). When both probes move together, the room moved.

<!-- form:g5 -->

!html(hearth-house/form/g5.html)

<!-- /form:g5 -->

## IV. The outside: Boeing Field and SeaTac

<!-- form:map4 -->

!html(hearth-house/form/map4.html)

<!-- /form:map4 -->

![Boeing Field less SeaTac by hour of day](hearth-house/stations.png)

*Fig. 2. Boeing Field less SeaTac, the mean of each hour's pair of observations.*

Over 328 hours in which both airports reported, Boeing Field was 0.12 °C warmer on average. In a given hour the two stood 0.91 °C apart (standard deviation), and as much as 2.8 °C either way. Boeing Field runs up to 0.8 °C warmer from noon to four. The archive's Boeing Field matches the weather service's own feed of it to 0.04 °C.

<!-- form:s4 -->

!html(hearth-house/form/s4.html)

<!-- /form:s4 -->

The whole fit was made once on each airport's air, with everything else the same:

| | KBFI | KSEA |
|---|---|---|
| C, MJ/°C | 6.25 | 6.52 |
| UA, W/°C | 63.0 | 62.8 |
| P0, W | 154 | 146 |
| τ, hours | 27.5 | 28.8 |
| −log likelihood | **−5,626** | −5,576 |

The figures hardly change. The fit does: on Boeing Field's air the filter's surprises are smaller by 51 in the log likelihood, with fewer events (26 against 28). Paul was right that it is the better air for this house. The hold has read it since its pass of 08:36 today (`hearth.py QUEUE station KBFI`), and SeaTac's probe has left the registry, so the two are never averaged.

<!-- form:g6 -->

!html(hearth-house/form/g6.html)

<!-- /form:g6 -->

<!-- form:b2 -->

!html(hearth-house/form/b2.html)

<!-- /form:b2 -->

**Where the weather comes from now.** The weather service keeps about a week of a station's observations, which is why `hearth-house.py` had to be run weekly. The Iowa Environmental Mesonet keeps every ASOS report for years [10]. The fit asks it for the station's whole history at each run, keeps what it gets in `QUEUE/hearth/weather-KBFI.tsv`, and fills the last hour from the hold's own observations. The request carries the station's code and a generic client name, nothing of this house.

<!-- form:g7 -->

!html(hearth-house/form/g7.html)

<!-- /form:g7 -->

## V. The doors and the oven

<!-- form:map5 -->

!html(hearth-house/form/map5.html)

<!-- /form:map5 -->

![Events by the hour they began](hearth-house/hours.png)

*Fig. 3. The 26 stretches the balance does not describe, by the hour each began.*

The first fit is made on everything (restarts and gaps aside). Its surprises are then read: the typical one is 0.63 of the filter's own standard deviation, and **a line whose surprise is more than four times that, with twenty minutes either side, is an event.** An event is *cold* if the room first fell under the filter's expectation and *warm* if it rose over it.

<!-- form:s5 -->

!html(hearth-house/form/s5.html)

<!-- /form:s5 -->

<!-- form:b3 -->

!html(hearth-house/form/b3.html)

<!-- /form:b3 -->

There are 26, covering 190 lines (12% of the record):

- **18 cold, 11 of them beginning between 07:00 and 10:00.** The morning door. The largest took the room from 26 °C to about 21.5 °C in ten to twenty minutes, on 18, 21 and 23 November; the one on 18 November at 13:45 came forty minutes before saskatchewan restarted and may be partly the machine.
- **8 warm, 5 of them beginning between 17:00 and 22:00.** The kitchen. The largest is 17:20 to 19:00 on 18 November, the room 26.5 to 27.75 °C, a degree and a quarter in an hour and a half with the fleet's watts unchanged.

<!-- form:g8 -->

!html(hearth-house/form/g8.html)

<!-- /form:g8 -->

The second fit is made with the events taken out. The filter does not read the probes through an event: it carries the room by the balance alone, which is also where the room *would* be without the door.

<!-- form:g9 -->

!html(hearth-house/form/g9.html)

<!-- /form:g9 -->

## VI. The fit

<!-- form:map6 -->

!html(hearth-house/form/map6.html)

<!-- /form:map6 -->

![The house as the fit has it](hearth-house/house.png)

*Fig. 4. The house as the fit has it.*

<!-- form:s6 -->

!html(hearth-house/form/s6.html)

<!-- /form:s6 -->

| | With the sun | Without |
|---|---|---|
| C | **6.25 MJ/°C** | 6.42 MJ/°C |
| UA | **63.0 W/°C** | 69.4 W/°C |
| P0 | **154 W** | 313 W |
| S | **1,456 W an index**, about 540 W at a clear noon now | — |
| τ = C/UA | **27.5 hours** | 25.7 hours |
| The room's own wander (q) | 5.1 × 10⁻⁶ °C² a second, 0.13 °C an hour | |

*[Correction, 8 December 2026: A wander of 5.1 millionths of a degree squared a second is 5.1 millionths times 3,600 = 0.0184 degrees squared in an hour, whose square root is 0.136 °C: 0.14 to two places, not 0.13.]*

The sun's term is worth 27.7 in the log likelihood for one figure more. Without it, the day's own warmth goes into P0 and UA. Its size is not to be trusted far. The index is zero at night and largest at midday, and so is everything people do. 540 W at a clear noon is the sun and the day's own activity together, and this record cannot part them.

<!-- form:g10 -->

!html(hearth-house/form/g10.html)

<!-- /form:g10 -->

<!-- form:b4 -->

!html(hearth-house/form/b4.html)

<!-- /form:b4 -->

*A note on what one store is.* The house is not one store: the air answers a door in half an hour (section IX) and the walls take days. One store with τ = 27.5 hours is the best single description of the hours between, which are the hours the hold acts in. A model with two stores was fitted while this report was being made. The extra store went to the doors' half hour, not to the walls, and it predicted the held-out hours no better, so it was not kept.

<!-- form:g11 -->

!html(hearth-house/form/g11.html)

<!-- /form:g11 -->

## VII. Are they better?

<!-- form:map7 -->

!html(hearth-house/form/map7.html)

<!-- /form:map7 -->

![The miss at 1, 3, 6 and 12 hours ahead, for four sets of figures](hearth-house/predict.png)

*Fig. 5. The room predicted from each hour of the record, the watts and weather taken as they were, scored against the probes. Events and restarts are not scored.*

A figure that describes the record is not yet a figure that predicts the room. So the record was cut at its middle, each half fitted alone, and each made to predict the half it had not seen, from every hour, 1, 3, 6 and 12 hours ahead. The figures in use until today predicted the same hours.

<!-- form:s7 -->

!html(hearth-house/form/s7.html)

<!-- /form:s7 -->

| Miss, °C (rms, and the mean: + the room warmer than said) | 1 h | 3 h | 6 h | 12 h |
|---|---|---|---|---|
| The guess in the code until 18 November: C 4.2, UA 120, P0 0 | 1.07 (+1.04) | 2.84 (+2.78) | 4.93 (+4.84) | 7.59 (+7.47) |
| The hold's until today: C 4.2, UA 66, P0 37 | 0.30 (+0.20) | 0.71 (+0.53) | 1.28 (+1.01) | 2.11 (+1.80) |
| The step of 17 November: C 4.2, UA 121, P0 1,289 | 0.26 (−0.01) | 0.55 (−0.04) | 0.93 (−0.05) | 1.34 (−0.04) |
| **This fit, each half predicting the other** | **0.22 (+0.02)** | **0.44 (+0.04)** | **0.76 (+0.12)** | **1.21 (+0.25)** |
| This fit, the whole record (it has seen these hours) | 0.20 (+0.01) | 0.36 (−0.01) | 0.55 (+0.02) | 0.76 (+0.05) |

Four things are in that table.

- **The figures the hold used until today said the room would be colder than it was, at every horizon,** by a degree at six hours and nearly two at twelve. They had 37 W of other heat where the house has 150 and more, and the sun.
- **The new figures, on hours they had not seen, are the best at every horizon:** 40% less miss than the hold's at six hours, 43% less at twelve.
- **The step of 17 November did better than the hold's figures** and is close to the new ones at twelve hours. Its UA of 121 and other heat of 1,289 W lie on the same ridge as 63 and 154 (section VIII): both give about the same loss at the room's usual height over the weather. They part where the weather is far from usual, and the days say which is right.
- **The two halves do not agree with each other on UA.** Fitted on the first half: C 5.15, UA 69, P0 343. On the second: C 6.59, UA 90, P0 565. Each predicts the other well; neither predicts it as well as the whole fit describes it. More other heat and more loss, or less of both, fit nearly as well.

<!-- form:g12 -->

!html(hearth-house/form/g12.html)

<!-- /form:g12 -->

<!-- form:b5 -->

!html(hearth-house/form/b5.html)

<!-- /form:b5 -->

![The miss twelve hours ahead from every hour](hearth-house/example.png)

*Fig. 6. The room less the prediction of twelve hours before, by the hour the prediction began. The fit's line is each half's fit predicting the other half.*

Fig. 6 shows what is left. **The two lines wander together.** Both read about two degrees high on 17 and 19 November and the fit's reads two low on 22 November. That is no error in C or UA, which would show as a steady lean. It is heat that nothing reads, coming and going over days: the rest of the flat cooling since its heating went off, the neighbors, the weather beyond what one thermometer at an airport says. A model whose other heat was allowed to drift was fitted and tested. It followed the wander after the fact and predicted no better, so it was not kept.

<!-- form:g13 -->

!html(hearth-house/form/g13.html)

<!-- /form:g13 -->

## VIII. The days' own balance

<!-- form:map8 -->

!html(hearth-house/form/map8.html)

<!-- /form:map8 -->

![A day a point](hearth-house/days.png)

*Fig. 7. Nine whole days: the fleet's watts with the heat the room stored and the sun brought, against the room's mean height over the outside.*

<!-- form:s8 -->

!html(hearth-house/form/s8.html)

<!-- /form:s8 -->

Over a whole day the room hardly changes, so (1) summed over the day needs no filter and no time constant:

    P̄ + C ΔT/Δt + S·sun̄ = UA (T − To)‾ − P0                            (3)

a day a point, a straight line through them. Its slope is UA and its foot is the other heat: the energy signature of a building [6]. Nine days have nine lines in ten read:

<!-- form:g14 -->

!html(hearth-house/form/g14.html)

<!-- /form:g14 -->

| | |
|---|---|
| UA | **63.8 ± 12.4 W/°C** |
| P0 | 167 ± 225 W |
| Days | 17, 19 to 26 November (18 November lost to a restart) |

It agrees with the fit to a watt a degree. It also shows why the step of 17 November could not decide UA. That day's point, 18 °C over the outside, lies near its line and near this one alike. Only the warm days, 23 to 26 November (13 to 16 °C over), part them, and they fall near the line of 64 and 300 W and more above the step's.

<!-- form:g15 -->

!html(hearth-house/form/g15.html)

<!-- /form:g15 -->

## IX. The fast time constant: a door

<!-- form:map9 -->

!html(hearth-house/form/map9.html)

<!-- /form:map9 -->

![Three doors, and the way back](hearth-house/doors.png)

*Fig. 8. How far under the filter's expectation the room stood, from the lowest line on, with each way back fitted as an exponential.*

The one store has no answer for a door. The room falls four or five degrees in ten or twenty minutes and is back within the hour, while 6.25 MJ/°C could not lose or regain that in a day. What falls is the air, and what warms it back is the walls and the furniture, which held their heat through the few minutes the door stood open. The way back is measured against where the filter says the room would be without the door. (Measured against the room before the door, it counted the hold's own changes too, and on the made-up house of the proof it gave 17 to 47 minutes for a true 25.)

<!-- form:s9 -->

!html(hearth-house/form/s9.html)

<!-- /form:s9 -->

<!-- form:b6 -->

!html(hearth-house/form/b6.html)

<!-- /form:b6 -->

| Door | Fell | In | Back with τ |
|---|---|---|---|
| Saturday 21 November, 12:55 | 26.1 to 21.4 °C | 10 min | 38 min |
| Monday 23 November, 09:15 | 26.2 to 21.8 °C | 20 min | 33 min |
| Wednesday 25 November, 09:45 | 26.6 to 24.2 °C | 30 min | 31 min |

**The air's own time constant is about half an hour (33 minutes, the median).** On the made-up house the same measurement reads 26 to 31 minutes for a true 25, so it reads a few minutes long; call it 25 to 35.

<!-- form:g16 -->

!html(hearth-house/form/g16.html)

<!-- /form:g16 -->

## X. Every clock in the house

<!-- form:map10 -->

!html(hearth-house/form/map10.html)

<!-- /form:map10 -->

| What | Time constant | From |
|---|---|---|
| A CPU's die | 20 s to 2 min | step fits, `tools/thermal.py` [8] |
| A card | 75 s to 6 min | the same |
| A drive | about 30 min | the step of 17 November [7] |
| **The room's air, after a door** | **about 33 min** | section IX |
| **The room** | **27.5 hours** | section VI |

<!-- form:s10 -->

!html(hearth-house/form/s10.html)

<!-- /form:s10 -->

The room's τ was 9.7 hours in the hold's weather lag. At 9.7 hours the hold took a stretch of still room as standing against the last half day's weather; at 27.5 hours it is the last day and a half.

<!-- form:g17 -->

!html(hearth-house/form/g17.html)

<!-- /form:g17 -->

## XI. What changed in Orrery

<!-- form:map11 -->

!html(hearth-house/form/map11.html)

<!-- /form:map11 -->

| | |
|---|---|
| `tools/hearth-fit.py` | new. The fit of sections III to IX, in pure Python with no libraries (the filter, a simplex search [9], the sun's height by the almanac's short formulas [11]); 15 to 20 seconds on this Mac. It writes `QUEUE/hearth/fit.json` with a verdict. **Believed** means four days of record, every figure inside sane bounds, and each half fitted alone missing the other by no more than 1.0 °C six hours ahead. Where the figures in use are not themselves a fit of this record, each half must also beat them. (A fit of the same record has seen the test's hours, and losing to it is no reason: the first run after the hold took a fit refused the next one for exactly that, at 08:37, and the rule was mended.) `--out` writes elsewhere, which the hold does not read. |
| `tools/hearth_regulator.py` | the hold takes C and UA from the week's fit when it is believed and less than eight days old. A person's `set ua` still comes first, and the steady stretches' line after the fit. Without a fit the figures in the code are today's, 6.25 MJ/°C and 63 W/°C, and are said to be a measurement. The weather lag uses the fit's τ. The plan carries `c_from`, and `house` with the other heat, the sun, τ, the station and the door's half hour. |
| `tools/telemetry.py` | the fit runs once a day from the telemetry pull, in the background. |
| `tools/hearth.py` | Boeing Field is the default station; `station` takes the station before out of the probe registry. |
| `tools/hearth-house.py`, `tools/hearth-response.py` | read the station in use. `hearth-house.py` no longer drops other stations' lines when it rewrites its history. |
| `src/heat.rs` (Heat > Diagram) | the tank says where C is from. Zone 2's other heat shows the week's fit, "154 W + the sun (539 W a clear noon)", beside the implied figure, where it was the warning "As wrong as UA is" before. |
| Proofs | `tools/hearth-fit-check.py`, 23 claims on a made-up house of eight days. It has known figures, a hold, four doors, an oven, a probe that jumps by itself and a restart. The fit must find C within 15%, UA within 12%, P0 within 120 W and each door's way back near its 25 minutes; it finds 6.20 for 6.00, 66.1 for 65, 217 for 200, and 26 to 31. `tools/hearth-hold-check.py`, 63 claims, six new: a believed fresh fit is taken; an unbelieved one, one nine days old, or one whose C is not a room's is not; a person's UA comes first; with no fit, today's figures. Both pass, as does the ladder's `hearth-check.sh` and the Heat page's Rust tests. |

<!-- form:s11 -->

!html(hearth-house/form/s11.html)

<!-- /form:s11 -->

**Live.** The fit was first run at 08:29. The hold's pass at 08:36 took it: "UA 63.0, from the week's fit of 2026-11-27 (11 days, KBFI), C 6.25". It has used those figures since.

<!-- form:g18 -->

!html(hearth-house/form/g18.html)

<!-- /form:g18 -->

## XII. Six calculations with the new figures

<!-- form:map12 -->

!html(hearth-house/form/map12.html)

<!-- /form:map12 -->

**1. The budget, at 08:41 today.** The room 26.95 °C, its target 26.70, rising 0.43 °C an hour:

    budget = −( UA (T − T*) + C dT/dt )
           = −( 63.0 × 0.25  +  6.25 × 10⁶ × 0.43 / 3600 )
           = −( 16 + 747 ) = −763 W,  held at −600 W

<!-- form:s12 -->

!html(hearth-house/form/s12.html)

<!-- /form:s12 -->

With the old figures the same moment was −(16.6 + 502) = −518 W. **A moving room now asks for half as much again.** Before, the hold under-reacted to the room's own slope by the ratio 4.2 to 6.25. Its UA term is almost unchanged.

<!-- form:g19 -->

!html(hearth-house/form/g19.html)

<!-- /form:g19 -->

<!-- form:b7 -->

!html(hearth-house/form/b7.html)

<!-- /form:b7 -->

**2. Where the room settles.** The fleet at 1,250 W, the outside at 5 °C, at night:

    T_ss = 5 + (1,250 + 154) / 63.0 = 5 + 22.3 = 27.3 °C

reached two-thirds of the way in 27.5 hours.

<!-- form:g20 -->

!html(hearth-house/form/g20.html)

<!-- /form:g20 -->

**3. The coldest weather the fleet can hold 80 °F in.** At its most, about 1,350 W, at night:

    To = 26.7 − (1,350 + 154) / 63.0 = 26.7 − 23.9 = 2.8 °C

The 17 November guess put this near 6 °C. The nights of 20 and 21 November, at 1 to 3 °C outside, saw the room fall to 25.0 °C with every machine working, as this says they would.

<!-- form:g21 -->

!html(hearth-house/form/g21.html)

<!-- /form:g21 -->

<!-- form:b8 -->

!html(hearth-house/form/b8.html)

<!-- /form:b8 -->

**4. A day's heat.** 24 November: the fleet 776 W, the room 15.3 °C over the outside:

    through the walls   63.0 × 15.33           =  966 W
    from the fleet                                776 W
    from the rest, by the day's balance      966 − 776 =  190 W   (P0 154, and the sun)

<!-- form:g22 -->

!html(hearth-house/form/g22.html)

<!-- /form:g22 -->

**5. The time constant from its parts.** τ = C/UA = 6.25 × 10⁶ / 63.0 = 99,200 s = 27.6 hours (27.5 from the unrounded figures). A change of 300 W in the fleet's watts moves the room 300/63 = 4.8 °C in the end, 63% of it (3.0 °C) a day and three hours later, and 300 × 3,600 / 6.25 × 10⁶ = 0.17 °C in the first hour.

<!-- form:g23 -->

!html(hearth-house/form/g23.html)

<!-- /form:g23 -->

**6. The probes warming are not the room.** The hold caps a rise it believes at what the heat could make with nothing lost: (P + 1,000 W) / C. At 1,000 W that is 2,000 / 6.25 × 10⁶ × 3,600 = **1.15 °C an hour**, where it was 1.71. A restarted counter's climb is caught sooner.

<!-- form:g24 -->

!html(hearth-house/form/g24.html)

<!-- /form:g24 -->

## XIII. What is not settled

<!-- form:map13 -->

!html(hearth-house/form/map13.html)

<!-- /form:map13 -->

- **UA against P0.** The whole record and the days say 63 to 64 W/°C with 150 to 170 W of other heat. The halves alone say 69 and 90, with 343 and 565. A meter on the flat's own electricity at night would make P0 a reading and end it.
- **The wander.** Over days the room departs about two degrees from any constant balance (Fig. 6). That bounds what twelve hours of prediction can do until the heat nothing reads is read: a thermometer in the rest of the flat (zone 2 still has none), or the flat's meter.
- **The sun's term is the sun and the day together.** People are about in the daytime too.
- **The watts are a model.** If the fleet draws 10% more than `power.json` says, UA, P0 and C are all 10% larger. A meter at the wall corrects it.
- **The hold made the data.** It changes the watts because the room moved, so the watts are not independent of what else moved the room. The prediction-error method is consistent under feedback when the noise is described [4], and the held-out test is the check that matters. Even so, steps chosen by a person (a machine on for a day at a time) would separate C and UA more cleanly than the hold's.
- **Both probes are on saskatchewan,** inside the counters' cases, in one corner of the room. Probe C2EA's four-hourly jump is unexplained.
- **The air's half hour is measured on three doors.** The doors' own lengths are not known, and so the heat lost to each is not known.
- **The fit adopts itself.** Once a day it may replace the hold's figures without a person, if it passes its test. Delete `hearth/fit.json`, or `set ua N`, to stop it; the hold then uses the figures in the code.
- **The Mesonet is a new outside service.** If it fails, the fit uses what it kept and says so.
- The film was checked as a still of every kind of slide and as seven frames cut from the encoded file; nobody has watched it play. It has no sound.

<!-- form:s13 -->

!html(hearth-house/form/s13.html)

<!-- /form:s13 -->

## XIV. Method

<!-- form:map14 -->

!html(hearth-house/form/map14.html)

<!-- /form:map14 -->

Everything is from records already kept: each machine's five-second telemetry, radbeeper's reading of the two counters in saskatchewan's, and the two airports' observations from the Mesonet's archive. `tools/hearth-fit.py` builds ten-minute lines, cleans the probes, fits (1) by the filter's Huber-weighted prediction error with a simplex search from three starting points, marks the events and fits again, cuts the record at its middle for the test, and fits the days' line (3). It was run at 08:29 and 08:37 on 27 November; `docs/hearth-house/fit.json` is the second run's output and `record.tsv` its cleaned record, and every picture is drawn from them by `tools/report/hearth_house_figs.py`. The fits with two stores and with a drifting P0 were made in a scratch folder and are described but not kept. The hold commanded the fleet as usual throughout; nothing here commanded it.

<!-- form:s14 -->

!html(hearth-house/form/s14.html)

<!-- /form:s14 -->

<!-- form:data -->

## Test Data and Simulations

The record ran from 14:05 on 16 November to 08:35 on 27 November, 258.5 hours in 1,552 ten-minute lines: the room from the two Geiger counters' thermometers on saskatchewan, the fleet's watts from the power model, and the outside air at Boeing Field from the Iowa Environmental Mesonet's archive. To test the figures, the record was cut at its middle; each half was fitted alone and made to predict the other half from every hour, 1, 3, 6 and 12 hours ahead, with the watts and the weather as they were, and scored against the probes, events and restarts not scored. The figures in use before predicted the same hours.

| Miss, °C (root mean square) | 1 h ahead | 3 h ahead | 6 h ahead | 12 h ahead |
|---|---|---|---|---|
| The code's guess until 18 November: C 4.2, UA 120, P0 0 | 1.07 | 2.84 | 4.93 | 7.59 |
| The hold's until 27 November: C 4.2, UA 66, P0 37 | 0.30 | 0.71 | 1.28 | 2.11 |
| The step of 17 November: C 4.2, UA 121, P0 1,289 | 0.26 | 0.55 | 0.93 | 1.34 |
| This fit, each half predicting the other | 0.22 | 0.44 | 0.76 | 1.21 |
| This fit, the whole record (hours it has seen) | 0.20 | 0.36 | 0.55 | 0.76 |

!html(hearth-house/form/data.html)

Fig. T2 is a simulation: the one store of equation (1) run forward after a step of 300 W in the fleet's watts, everything else held, ΔT(t) = (300 / UA)(1 − e^(−t / τ)), where ΔT is the room's rise, t the hours since the step, UA the loss a degree and τ = C/UA. With the new figures (UA 63.0 W/°C, τ 27.5 hours) it gives Section XII's own numbers: 0.17 °C in the first hour, 3.0 °C at 27.5 hours and 4.8 °C in the end. With the hold's figures until 27 November (C 4.2 MJ/°C and UA 66 W/°C, so τ = 17.7 hours) the room was expected to answer faster than it does. Fig. T1 is a replay of the measured misses six hours ahead in the table above, from Section VII.

<!-- /form:data -->

## References

[1] R. E. Kalman, "A new approach to linear filtering and prediction problems," *Transactions of the ASME, Journal of Basic Engineering*, vol. 82, no. 1, pp. 35–45, 1960.

[2] H. Madsen and J. Holst, "Estimation of continuous-time models for the heat dynamics of a building," *Energy and Buildings*, vol. 22, no. 1, pp. 67–79, 1995.

[3] P. Bacher and H. Madsen, "Identifying suitable models for the heat dynamics of buildings," *Energy and Buildings*, vol. 43, no. 7, pp. 1511–1522, 2011.

[4] L. Ljung, *System Identification: Theory for the User*, 2nd ed. Upper Saddle River, NJ: Prentice Hall, 1999.

[5] P. J. Huber, "Robust estimation of a location parameter," *The Annals of Mathematical Statistics*, vol. 35, no. 1, pp. 73–101, 1964.

[6] M. F. Fels, "PRISM: An introduction," *Energy and Buildings*, vol. 9, no. 1–2, pp. 5–18, 1986.

[7] P. Richeson, "The Room Turns: A Step of 428 W, the Room's Answer, and Every Disk and CPU Beside It," Orrery lab report, 17 November 2026. `docs/hearth-response-lab-report.md`

[8] P. Richeson, "Keeping the Room: How to Use, Read and Look After Orrery's Thermal Regulation," Orrery lab report, 18 November 2026. `docs/hearth-regulation-lab-report.md`

[9] J. A. Nelder and R. Mead, "A simplex method for function minimization," *The Computer Journal*, vol. 7, no. 4, pp. 308–313, 1965.

[10] Iowa Environmental Mesonet, "ASOS-AWOS-METAR data download," Iowa State University. https://mesonet.agron.iastate.edu/request/download.phtml

[11] J. J. Michalsky, "The Astronomical Almanac's algorithm for approximate solar position (1950–2050)," *Solar Energy*, vol. 40, no. 3, pp. 227–235, 1988.

[12] US National Weather Service, "API Web Service: station observations." https://api.weather.gov/stations/KBFI/observations
