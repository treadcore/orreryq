# A Stale Dial: What We Measured, What Changed, and What We Refused

*Paul Richeson · Lab Report — IEEE Format · 1 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: [Eight Named Minds](bot-styles-lab-report.html), which found the lead; [the Double Report](double-lab-report.html), which explains the road. In treadcore: [CENSUS.md](https://github.com/treadcore/treadcore/blob/main/documentation/CENSUS.md).

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(fortify/form/seal.html)

**TL;DR.** Lowering the stale fortify dial, `w_pos_fortify`, from 6.0 to 0.4 read +3.65 ± 0.62 a seat over 400 seeds (z 5.9), but tiles advanced and advance stages pay all of it: without going forward it reads −0.30 ± 0.41, and it kills less, so our rules held it. 1.5, at +1.34 ± 0.37 with combat unchanged, went on the line.

**Question.** Was the fortify dial's 6.0 a fault, and is lowering it to 0.4 a real gain, or only the score paying for walking?

**Summary.** A hand-written style read +18 points a seat on one map, and tracing it led to one number, `w_pos_fortify`, promoted at 6.0 under a game that no longer exists. Lowered to 0.4 it read +3.65 ± 0.62 over 400 seeds on all eleven maps, z 5.9, nearly four doublings away from 6.0, where the search could not reach. Paul said to do it and to document what we were measuring, so the rules for accepting it were written before its breakdown was read. 1.5 passed the road and is on the line as generation 7: +1.34 ± 0.37 pooled over 620 seeds, with kills less deaths unchanged (−0.05 ± 0.05). 0.4 is held by those rules: of its itemized +3.42, tiles advanced pay +2.89 and advance stages +0.66; without going forward it reads −0.30 ± 0.41 (R3 failed), and kills less deaths fall to −0.17 ± 0.05 (R4). Its teams spend 64% of their time expanding, against 48% at 1.5, and build 7.8 fewer works a team. `connect_idle = 0` read +0.32 ± 0.22 and stays at 1. The work also found and fixed four faults in the run, one of which had silently stranded two jobs. Whether forward play is what the game should reward is Paul's call.

!html(fortify/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work moved this story on. The same evening, *Waves, Width and Waiting* records that the line at 286338b read +1.43 ± 0.41 over 800 seeds, z 3.51, and that the fix to a passed proof (Section VI) landed it: main then had `w_pos_fortify` 1.5, and the line had moved on to 0.75, the value the fit's new memory pointed at, read by the ordinary road at +1.34 ± 0.63. On 13 November, *Old Decisions, Reopened* emptied the hold on 0.4: the game was at version 9, the score had counted building since `SCORE_VERSION` 1, and the default had moved to 0.0249 by other roads, so the hold guarded a question no longer asked. On 20 November, *Winning Scalars* credits `w_pos_fortify`'s whole walk, from 3 to 6 on 28 October and then down in six steps to 0.025, with +4.43 in all.

<!-- /form:update -->

**Abstract.** A hand-written style read +18 points a seat on one map, and tracing it led to one number: `w_pos_fortify`, promoted at 6.0 under a game that no longer exists. Lowered to 0.4 it reads +3.65 +/- 0.62 over 400 seeds on all eleven maps, z 5.9, and the search could not have reached it. Paul said to do it, and to document what we were measuring. So the rules for accepting it were written before its breakdown was read. **The result is a change made and a change refused.** `w_pos_fortify = 1.5` is on the line: +1.34 +/- 0.37 pooled, with kills less deaths unchanged. **0.4 is held, by our own rules:** its whole gain is the reward for tiles walked, and with those rewards taken out it reads -0.30 +/- 0.41. Meanwhile it kills less, past two errors. Whether that trade is what the game should reward is Paul's call. The work also found and fixed four faults in the run, including one that had silently stranded two jobs.

**Index Terms:** pre-registration, sequential testing, reward design, parameter search, game AI.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Little tanks play a game on a computer, in teams, and a number tells each team how much it should love building its castle before it goes out. That number was set very high long ago, for an older game, so the teams stayed home and built. When we turned the number way down, the teams went out more and scored many more points. But the game gives points for every step a tank walks forward, and when we looked closely, almost all the new points were for walking, not for winning fights. Those tanks even won a few fewer fights. So we kept a smaller, safe change, and we held the big one back. We wrote down our rules for what counts before we looked, so we could not fool ourselves. Whether walking should earn so many points is for Paul to decide. (Figs. P1 and P2.)

!html(fortify/form/pass1.html)

**For everyone.** Treadcore's bots choose between postures, and one dial, `w_pos_fortify`, sets how much the fortify posture, building the castle first, is worth. At 6.0 it was set under a game that no longer exists, and a hand-written style led to it. The fleet then read lower values in censuses: each plays a seed three times, with one team on the trial value, and reads that team's score a seat less the other teams', on all eleven maps. Before the breakdown was read, five rules were written down: join the line only by the ordinary road (R1); reach main only at z 3 over 800 unseen seeds (R2); show a gain beyond the reward for walking (R3); take it back if combat is clearly worse (R4); and judge the Connect dial the same way (R5). 1.5 passed and is on the line. 0.4 scored more but failed R3 and R4, so it is held, and the trade is Paul's to judge. (Figs. P3 and P4.)

!html(fortify/form/pass2.html)

**For the engineer.** A census plays each seed three times and reads d = a − b, where a is the trial team's mean score a seat and b the other teams' mean. Over n seeds, m is the mean of d, se = s ÷ √n, where s is the spread of d from seed to seed, and z = m ÷ se. At 0.4, m = 3.65, se = 0.62 and n = 400: z ≈ 5.9. The score is a sum, so m = Σ wᵢ·Δxᵢ, where Δxᵢ is the measured change in reward i and wᵢ what the score pays for it, 0.25 a tile advanced: tiles give +2.89 and advance stages +0.66, together +3.55 of an itemized +3.42. R3 asks that what is left exceed two errors; it read −0.30 ± 0.41. R4 takes a value back if kills less deaths fall past two errors; they read −0.17 ± 0.05. The fit reaches one doubling, and 0.4 lies log₂ of (6.0 ÷ 0.4) ≈ 3.9 doublings from 6.0. (Figs. P5 and P6.)

!html(fortify/form/pass3.html)

<!-- /form:passes -->

## I. What was asked

<!-- form:map1 -->

!html(fortify/form/map1.html)

<!-- /form:map1 -->

Paul, 1 November, on being told of the dial and that it changes how bots play:

> "Yes. Please follow the recommendations. Do it. Document what you are measuring. A lab report about the conclusions and changes."

<!-- form:s1 -->

!html(fortify/form/s1.html)

<!-- /form:s1 -->

## II. What we are measuring, and the rules set before the results

<!-- form:map2 -->

!html(fortify/form/map2.html)

<!-- /form:map2 -->

Treadcore's working rule is "the rule before the run": write down what would confirm a change before reading it. These rules were written at about 14:20 on 1 November, while the held-out reads of `w4970` (`w_pos_fortify = 0.4`) were still running. They are copied here unchanged, and the results follow in Section IV.

<!-- form:s2 -->

!html(fortify/form/s2.html)

<!-- /form:s2 -->

### A. The instrument

| Measure | What it is | Where it comes from |
| --- | --- | --- |
| **d** | Trial team's mean score a seat, less the other teams', per seed. A paired reading, so a map's luck mostly cancels | `g-*.log`, one seed played three times |
| **se** | Its standard error over seeds | `pool.sh` |
| **z** | d / se. How many errors from no difference | `pooled.txt` |
| **Held-out read** | The census on seeds from 60,000,000 up, never used to choose a trial | job `h####` |
| **Proof** | The line against main, 800 seeds from 700,000,000 up | job `pv####` |
| **Family** | A set piece with a floor: nine of them, 6,600 runs | `every_family_holds_its_floor` |

<!-- form:s3 -->

!html(fortify/form/s3.html)

<!-- /form:s3 -->

A seat's score is a sum, and one thing we want to know is which part moved:

<!-- form:g1 -->

!html(fortify/form/g1.html)

<!-- /form:g1 -->

| Part | In the score | Why it matters here |
| --- | --- | --- |
| **Combat** | kills less deaths, a win, direct hits, pillbox damage | Does it fight better? |
| **Ground** | ground held, pillboxes and depots taken, defends | Does it hold more? |
| **Going forward** | tiles advanced (0.25 each), advance stages, tows | **What this dial pays most, and what we must not mistake for skill** |
| **Works** | built, road, bridges, castle time | **What this dial may cost** |

And the behavior itself: seconds a team spends on each rung of the Auto ladder (fortify, turrets, hunt, expand), and the share of posture picks in each posture. These logs now name each reward, which they did not when this began.

<!-- form:g2 -->

!html(fortify/form/g2.html)

<!-- /form:g2 -->

### B. The rules

**R1, to join the line.** `w_pos_fortify = 0.4` joins by the ordinary road or not at all: past its held-out bar for that hour, every family at or above its floor, and all the brain's unit tests passing. **No exception by hand,** however good the earlier read.

<!-- form:s4 -->

!html(fortify/form/s4.html)

<!-- /form:s4 -->

**R2, to reach main.** The line must read z 3 past main, 800 unseen seeds, no map two errors under. Main does not move on anything less.

<!-- form:g3 -->

!html(fortify/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(fortify/form/b1.html)

<!-- /form:b1 -->

**R3, to count as a real gain beyond the reward for walking.** With tiles advanced and advance stages taken out of the score, 0.4 should still be above Fleet on all maps by more than two errors. **If it is not, the honest conclusion is that this dial mostly collects a reward, and the report must say so,** even with the change standing.

<!-- form:g4 -->

!html(fortify/form/g4.html)

<!-- /form:g4 -->

**R4, what would make us take it back.** Any of: a family under its floor; the line reading two errors under main at its proof; or combat clearly worse (kills less deaths past two errors below). Then it goes back by a person's hand or by an anchor at z 3.

<!-- form:g5 -->

!html(fortify/form/g5.html)

<!-- /form:g5 -->

**R5, the Connect dial.** `connect_idle = 0` goes by the same road. Before it was measured here on two maps it read inside the noise. It is judged on all eleven at 400 seeds; it need only not lose, since it removes a score for work nobody can do. Below two errors, it stays at 1.

<!-- form:g6 -->

!html(fortify/form/g6.html)

<!-- /form:g6 -->

<!-- form:b2 -->

!html(fortify/form/b2.html)

<!-- /form:b2 -->

**Not measured, and said now:** whether the game is more fun or looks better. Bots that build less early are a change of character, and only a person playing can judge that.

<!-- form:g7 -->

!html(fortify/form/g7.html)

<!-- /form:g7 -->

**One honest note on the timing.** When these rules were written, the 400-seed total of +3.65 was already known; that is why the rules exist. Its breakdown into combat, ground and going forward was not, and no log yet itemized going forward. R3 and R4 were written blind to what they would find.

<!-- form:g8 -->

!html(fortify/form/g8.html)

<!-- /form:g8 -->

## III. How it was run

<!-- form:map3 -->

!html(fortify/form/map3.html)

<!-- /form:map3 -->

| Read | Trial | Against | Seeds | Purpose |
| --- | --- | --- | --- | --- |
| `r0090` | 0.4 | 6.0 | 400 | The total on every map |
| `r0091` | 1.5 | 6.0 | 400 | A nearer step |
| `h0351`, `h0352` | 0.4 | 6.0 | 400 each, held out | Its own unseen reads, by the road |
| `h0349`, `h0350` | 1.5 | 6.0 | 400 each, held out | The same for 1.5 |
| `r0097` | 0.4 | 6.0 | 220, itemized | R3 and R4 |
| `r0098` | 1.5 | 6.0 | 220, itemized | R3 and R4 |
| `h0354` | 0.4 | 1.5 | 400, held out | 0.4 carried onto the new baseline |
| `r0096` | `connect_idle` 0 | 1 | 400 | R5 |

<!-- form:s5 -->

!html(fortify/form/s5.html)

<!-- /form:s5 -->

Each is the census of Section II-A, on all eleven maps, on the fleet's machines. The itemized reads are the first with each reward named in the log, added for this report.

<!-- form:g9 -->

!html(fortify/form/g9.html)

<!-- /form:g9 -->

## IV. Results

<!-- form:map4 -->

!html(fortify/form/map4.html)

<!-- /form:map4 -->

<!-- form:s6 -->

!html(fortify/form/s6.html)

<!-- /form:s6 -->

### A. The dial's effect

!html(fortify/dose.html)

| | 1.5 against 6.0 | 0.4 against 6.0 | 0.4 against 1.5 |
| --- | --- | --- | --- |
| The score, by census | **+1.34 +/- 0.37** (pooled, 620 seeds) | **+3.58 +/- 0.52** (pooled, 620 seeds) | +3.05 +/- 0.69 |
| Held-out reads | +1.06 +/- 0.50 and +0.22 +/- 0.48 | +3.80 +/- 0.67 and +3.64 +/- 0.62 | +3.05 +/- 0.69 |
| **Without going forward** | **+0.36 +/- 0.31** | **-0.30 +/- 0.41** | +0.25 +/- 0.30 |
| Kills less deaths, a seat | -0.05 +/- 0.05 (pooled) | **-0.17 +/- 0.05** (pooled) | +0.03 +/- 0.07 |
| Built, team | -3.4 | -7.8 | -4.5 |
| Road, team | -1.5 | -2.2 | -0.8 |
| Ground held | +0.10 | +0.14 | +0.11 |
| Tiles advanced, team | +9 | +58 | +43 |

<!-- form:s7 -->

!html(fortify/form/s7.html)

<!-- /form:s7 -->

Fleet teams built about 15 on `naval` and 21 on `europe`, so 0.4 gives up something like half their works. Note 1.5's second held-out read: it is a modest change, and its gain is the less certain of the two.

<!-- form:g10 -->

!html(fortify/form/g10.html)

<!-- /form:g10 -->

### B. Where 0.4's points came from

Multiply each measured change by what the score pays for it, per seat:

!html(fortify/waterfall.html)

<!-- form:s8 -->

!html(fortify/form/s8.html)

<!-- /form:s8 -->

**Tiles advanced alone pay +2.89, and advance stages +0.66: together +3.55 of a +3.42 gain.** Everything else nets to about nothing. Teams with 0.4 walk further, take a few more pillboxes, hold a little more ground, kill less and build far less.

<!-- form:g11 -->

!html(fortify/form/g11.html)

<!-- /form:g11 -->

### C. By map

!html(fortify/maps.html)

<!-- form:s9 -->

!html(fortify/form/s9.html)

<!-- /form:s9 -->

`europe` still shows most, and without going forward it remains +4.6: on that one map a real part of the gain survives. It is 20 seeds of noise on each bar, so this is a lead, not a result.

<!-- form:g12 -->

!html(fortify/form/g12.html)

<!-- /form:g12 -->

### D. The behavior

| Share of a trial team's time on Auto's rungs | 1.5 | 0.4 |
| --- | --- | --- |
| Expand | 48% | **64%** |
| Fortify | 24% | **11%** |
| Turrets | 6% | 3% |
| Defend the base | 18% | 16% |

<!-- form:s10 -->

!html(fortify/form/s10.html)

<!-- /form:s10 -->

From the itemized reads. So 0.4 does what it says: less castle, more going out.

<!-- form:g13 -->

!html(fortify/form/g13.html)

<!-- /form:g13 -->

### What it looks like

Everything above is read from logs. On 1 November the game ran in a window on `treadcore-vm`, from main at `5c599f7`, where the dial is still 6.0. One tank's goal line over the first six minutes on Europe, a team of Duelists against Raiders, from nine frames:

<!-- form:g14 -->

!html(fortify/form/g14.html)

<!-- /form:g14 -->

| Seconds | The goal line |
| --- | --- |
| 42 | `fortify: the squad is building: pillboxes 0/4, wall 4/8, road 0/5` |
| 125 | `fortify: the castle stands: pillboxes 2/2, wall 0/0, road 0/2` |
| 165, 205 | `turrets: waiting for the squad` |
| 245 | `defend base: BASE UNDER THREAT` |
| 285 | `expand: taking the depot: 99%` |
| 325, 365 | `expand: gathering the fleet` |

(At 85 seconds the autopilot lamp read off and there was no goal line.) **This is the ladder of one tank, not the posture dial,** so it does not measure the dial. It shows, in this one match, what the words "until the castle stands" look like to a person watching: about two minutes of building, and nearly five before this tank's goal turns to taking ground.

<!-- form:s11 -->

!html(fortify/form/s11.html)

<!-- /form:s11 -->

!html(fortify/play.html)

## V. Conclusions, rule by rule

<!-- form:map5 -->

!html(fortify/form/map5.html)

<!-- /form:map5 -->

| Rule | `w_pos_fortify` 1.5 | `w_pos_fortify` 0.4 |
| --- | --- | --- |
| R1, held-out, families, tests | **Passed:** the road carried it as `r0092` | Reads and families passed. Stopped by hand before the tests |
| R2, line z 3 past main | `94a99be`, which holds 1.5, read **+1.97 +/- 0.41, z 4.82** over 800 seeds, and main did not move, for a fault in the planner: see Section VI. An hour later `d4002e5`, the same values but for `base_r` 8, read **-0.07 +/- 0.41** | Not met by the line as it stands. Main has not moved |
| R3, a gain beyond walking | **Not shown:** +0.36 +/- 0.31, inside the noise | **Failed:** -0.30 +/- 0.41 |
| R4, combat clearly worse | **No:** -0.05 +/- 0.05 | **Yes:** -0.17 +/- 0.05, z -3.1 |

<!-- form:s12 -->

!html(fortify/form/s12.html)

<!-- /form:s12 -->

**1.5 stands,** with a caveat: most of its gain is also rewards. **0.4 is held.** R4 says take it back and R3 says it mostly collects a reward, so the rule written first decides, however good +3.65 looked.

<!-- form:g15 -->

!html(fortify/form/g15.html)

<!-- /form:g15 -->

<!-- form:b3 -->

!html(fortify/form/b3.html)

<!-- /form:b3 -->

**The Connect dial stays at 1.** `connect_idle = 0` read +0.32 +/- 0.22: it did not lose, but it did not pass the road's first bar and it was not adopted. Kills less deaths read -0.07 +/- 0.03. So the road left it where it was. Teams still do not fill pillbox slots; this dial only changes what the posture thinks of that.

<!-- form:g16 -->

!html(fortify/form/g16.html)

<!-- /form:g16 -->

**So was it a fault?** Partly. The number was set for an older game, and Fleet does sit on its castle longer than today's game pays for. But **most of the +18 we chased was the score paying for walking, on the map with the most to walk.** The search was not hiding a much better brain. It was hiding a different trade.

<!-- form:g17 -->

!html(fortify/form/g17.html)

<!-- /form:g17 -->

### The question this leaves for Paul

You asked for this reward: "Reward massively the forward advancement." So by the score you chose, 0.4 is better by more than three points a seat, past any bar we have. By kills and works it is worse. **Our rules refused it, and they are ours to change:** they say what we would accept as evidence, and only you can say what the game should reward. Three choices, each one number:

<!-- form:s13 -->

!html(fortify/form/s13.html)

<!-- /form:s13 -->

1. **Stay at 1.5.** The safe choice, and where the run now stands.
2. **Choose 0.4 anyway,** because forward play is what you want. Remove the line from `QUEUE/hold.json`, and the road does the rest.
3. **Reprice the walk.** If 0.25 a tile is too generous now that the rest of the game has moved, change it, bump `GAME_VERSION`, and read everything again. Then this dial will find its own level.

<!-- form:g18 -->

!html(fortify/form/g18.html)

<!-- /form:g18 -->

<!-- form:b4 -->

!html(fortify/form/b4.html)

<!-- /form:b4 -->

A playtest answers this better than any census:

<!-- form:g19 -->

!html(fortify/form/g19.html)

<!-- /form:g19 -->

```sh
printf 'w_pos_fortify = 0.4\n' > /tmp/fort.weights
treadcore --solo --autopilot --weights /tmp/fort.weights
```

## VI. What changed

<!-- form:map6 -->

!html(fortify/form/map6.html)

<!-- /form:map6 -->

**In the run, live now:**

| Change | Where | Why |
| --- | --- | --- |
| `w_pos_fortify` 6.0 to **1.5**, as generation 7 (`r0092`) | the line | Passed the road and R4 |
| `w_pos_fortify = 0.4` **held** | `QUEUE/hold.json` | Failed R3 and R4; its reads go on, it does not promote or carry |

<!-- form:s14 -->

!html(fortify/form/s14.html)

<!-- /form:s14 -->

**In orrery's planner:**

<!-- form:g20 -->

!html(fortify/form/g20.html)

<!-- /form:g20 -->

| Fault found | Fix |
| --- | --- |
| **A by-hand census could be stranded.** A generation retired the build it waited on, and it sat high in the queue forever, with health saying "every queued job has a machine". `r0093` and `r0094` lost 20 minutes this way | A build a queued job waits on is kept |
| **A named style could promote itself.** A census of `bot_style = 1` that passed was adopted, and could have replaced every bot's brain. Two were adopted; neither reached a candidate | Named styles are never adopted, carried or promoted |
| **An anchor could undo generations on noise** (found the same day) | An anchor must clear z 3 |
| **By-hand censuses on macmini read one map** (the same) | The paste fix now covers them |
| A read taken to measure was adopted as if to promote | `adopt=no` on a census |
| **A passed proof could go nowhere.** A proof takes a quarter of an hour, and at this pace a generation lands inside it. `94a99be` read z 4.82, two more generations had landed, and the planner looked at the line's head, which had not been read, and pushed nothing | A passed proof puts on main the commit it read, and what came after waits for its own proof |

**In treadcore (`fcaadc3`):**

- The census log names every reward, so the next +18 explains itself.
- The dial `connect_idle`, at 1 as built: no default moved.

<!-- form:g21 -->

!html(fortify/form/g21.html)

<!-- /form:g21 -->

## VII. What this says about the search

<!-- form:map7 -->

!html(fortify/form/map7.html)

<!-- /form:map7 -->

**It cannot see far.** The fit's reach is one doubling, two when stalled. 0.4 was nearly four away, and it took hand-written styles from another week to point at it. After a game change, each dial should be read at a quarter and four times today. **Nor does it look past the total:** a gain made of one reward reads the same as a gain made of everything, and z 5.9 was reassuring right up until it was broken down. The new log makes this possible, and a candidate's report could carry it automatically.

<!-- form:s15 -->

!html(fortify/form/s15.html)

<!-- /form:s15 -->

### What was built from this, the same evening

Paul said, "Continue implementing." Four changes, all in the planner and the fit, none in the game. Each is a number on Queue, Values, and each has a setting that returns to how it was.

<!-- form:s16 -->

!html(fortify/form/s16.html)

<!-- /form:s16 -->

| Change | Before | Now | What was checked |
| --- | --- | --- | --- |
| **The fit remembers** | Only reads on today's defaults: of 42 hours, the fit could use the last 0.4 | Older reads count as what they are, the trial's value less the value of its day, with error growing 0.5 a doubling of drift. Up to 6 doublings back, never across a game | Fit rows 65 to 400, live. Back-test below |
| **One generation a half hour** | Each as it passed, some 15 minutes apart | Not sooner than 30 minutes; what passes meanwhile lands together, each moving what the others do not | Checks only. It has not landed a batch yet |
| **Looks far** | One doubling, two when stalled | Under each new game, each of 118 dials at a quarter and four times, a quarter of each top-up: 236 trials, by the ordinary road | Started live under game 4 |
| **No rebuild for documents** | Each commit made seven machines build, and voided a running proof | Reports, docs, `*.md` and the two scripts that run only here go on main with nothing rebuilt or replayed. Builds go ahead of the queue | A real push of `suggest.py` left the fleet's commit where it was. Checks on real git for landing on main's documents |

**What the memory said at once.** With 65 rows, the fit's best was `alpha` at +1.19. With 400, `alpha` falls to +0.23, and the best is `w_pos_fortify` at 0.75, +0.78 +/- 0.27, and `base_r` back at 16, +0.16 +/- 0.11. This is a fit's opinion and not a read. **The hold is on 0.4 exactly,** so a trial near it goes by the ordinary road.

<!-- form:g22 -->

!html(fortify/form/g22.html)

<!-- /form:g22 -->

<!-- form:b5 -->

!html(fortify/form/b5.html)

<!-- /form:b5 -->

**The back-test.** The rule, before reading it: at each set of defaults with 20 rows or more, fit only older rows under the same game, and predict that set's rows. The memory earns its place if it beats saying nothing. It does, and it beats older rows taken uncorrected:

<!-- form:g23 -->

!html(fortify/form/g23.html)

<!-- /form:g23 -->

| Fit from older rows, 2,192 rows predicted | Weighted squared error left, of predicting zero |
| --- | --- |
| Corrected, the memory, at 0.5 a doubling | **0.44** |
| The same rows uncorrected | 0.47, and on one generation 2.6 times worse than predicting zero |

**It is not a large gain where it matters.** Most of that is big losses staying big: a dial that was terrible stays terrible. On the last six generations alone, it explained between -13% and +31% of what predicting zero left, near nothing on most. So it should mostly save the fit from re-reading what is known bad and from chasing a few rows, and I would not expect it to predict small gains well.

<!-- form:g24 -->

!html(fortify/form/g24.html)

<!-- /form:g24 -->

## VIII. Threats and what is open

<!-- form:map8 -->

!html(fortify/form/map8.html)

<!-- /form:map8 -->

**Pooled reads mix builds,** since the line moved between them: `r0090` and `h0351` on one commit, `r0097` and `r0098` on another, each with the base set to 6.0 by hand in the later ones. **The behavior table has no column for 6.0,** since the census logs a trial team's rungs and not the baseline's. **R3 rests on 220 seeds,** so its error is larger than the 400-seed reads'. **Per-map bars are 20 seeds each.** **R2 has one read of the line with 1.5.** The proof before these generations read +0.54 +/- 0.35. **Nothing has reached main at this writing,** so the pictures show 6.0. **The last two proofs disagree, and I cannot say why.** They differ by 2.04 +/- 0.58, z 3.5, lower on all eleven maps, and only `base_r` changed between them. Read directly, `base_r` 16 against the line is +0.03 +/- 0.39 over 400 seeds (`r0102`, on the line with `escort` off as well), so it does not explain the fall. Each proof's two jobs agree with each other, so the error within a proof looks honest. Either one read was lucky or something differs between them that I have not found. The four jobs pooled read +0.94 +/- 0.29. **Do not quote +1.97 as the gain.** **1.5 landed before its R3 and R4 reads were back,** because the road moved first; had it failed R4, it would have been taken back by hand.

<!-- form:s17 -->

!html(fortify/form/s17.html)

<!-- /form:s17 -->

<!-- form:b6 -->

!html(fortify/form/b6.html)

<!-- /form:b6 -->

**Open:**

- Teams never fill pillbox slots: a tank must own the pillbox it carries, and the commander holding the plan rarely does. The real mend gives the job to the owner.
- The hold is a file with no button: Queue, Values could show it.

<!-- form:g25 -->

!html(fortify/form/g25.html)

<!-- /form:g25 -->

## IX. Reproducing this

<!-- form:map9 -->

!html(fortify/form/map9.html)

<!-- /form:map9 -->

```sh
Q=~/code/treadcore/build/queue/grove
python3 tools/fleet-queue.py $Q new census "trial=w_pos_fortify = 0.4" "base=w_pos_fortify = 6.0" name=x seeds=220 adopt=no
python3 tools/report/fortify.py $Q r0097-00         # what its gain is made of
cat $Q/hold.json                                    # what a person holds
```

<!-- form:s18 -->

!html(fortify/form/s18.html)

<!-- /form:s18 -->

<!-- form:data -->

## Test Data and Simulations

Every read is a census of treadcore on all eleven maps, run on the fleet's machines: one seed played three times, the trial team's mean score a seat less the other teams', pooled over seeds into a mean and its standard error. 0.4 and 1.5 were each read against 6.0 at 400 seeds (r0090, r0091), twice more each on held-out seeds from 60,000,000 up (h0351 and h0352, h0349 and h0350), and once each at 220 seeds with every reward named in the log (r0097, r0098); 0.4 was read once against 1.5 (h0354), and `connect_idle = 0` at 400 seeds (r0096). The line's proof is 800 seeds from 700,000,000 up. The behavior is the share of a trial team's time on each of Auto's rungs, from the itemized reads. The fit's memory was back-tested on 2,192 rows.

|  | 1.5 against 6.0 | 0.4 against 6.0 | 0.4 against 1.5 |
|---|---|---|---|
| The score, by census | +1.34 ± 0.37 (pooled, 620 seeds) | +3.58 ± 0.52 (pooled, 620 seeds) | +3.05 ± 0.69 |
| Held-out reads | +1.06 ± 0.50 and +0.22 ± 0.48 | +3.80 ± 0.67 and +3.64 ± 0.62 | +3.05 ± 0.69 |
| Without going forward | +0.36 ± 0.31 | −0.30 ± 0.41 | +0.25 ± 0.30 |
| Kills less deaths, a seat | −0.05 ± 0.05 (pooled) | −0.17 ± 0.05 (pooled) | +0.03 ± 0.07 |
| Built, team | −3.4 | −7.8 | −4.5 |
| Road, team | −1.5 | −2.2 | −0.8 |
| Ground held | +0.10 | +0.14 | +0.11 |
| Tiles advanced, team | +9 | +58 | +43 |

!html(fortify/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the pooled scores in the table above, with and without going forward, and 6.0 at zero because it is read against itself; Fig. T2 is a replay of its tiles advanced. The report's computed figure is the breakdown of Section IV-B: each measured change multiplied by what the score pays for it, m = Σ wᵢ·Δxᵢ (Pass 3), which puts +2.89 on tiles advanced and +0.66 on advance stages, together +3.55 of the itemized +3.42. Its other computation is the back-test of the fit's memory in Section VII: fitted only on older rows, the corrected memory left 0.44 of the weighted squared error of predicting zero, and the same rows uncorrected 0.47.

<!-- /form:data -->

