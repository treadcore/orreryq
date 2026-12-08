# Waves, Width and Waiting

*Paul Richeson · Lab Report — IEEE Format · 1 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

*Paul, 1 November: "Can we describe how we can connect biorhythms to the output temperament? What does it take to correlate these with the matrix?"; "Yes. Both."; "Do we need to expand its dimensions?"; "Can these be set up in a way to achieve this in many generations in the future? Add the options in the Settings page."; "Are there any consistent bottlenecks? ... Just trying to speed it all up."*

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(waves/form/seal.html)

**TL;DR.** The waves reach behavior: a matrix of twelve dials moves a stance on its own wave by up to 18 points of fights, with no sign yet that it wins, and a net of 128 beats 64 by only 0.85 points of agreement, under the bar of 1.0. The line was held up by waiting in the queue, not by the machines: with read-ons first, a winner's first read to pass fell from 57 minutes to 25.

**Question.** Do the slow waves reach what the tanks do, does the net need to be wider, and what holds up the line: the machines or the queue?

**Summary.** Three questions were measured on the evening of 1 November. A census log now folds what the trial team does into eight bins of each wave's phase, read less a control in which the waves drive nothing (+0.00 ± 0.00 over 400 seeds). The mood at full strength makes a tank more careful at its high, not bolder: massing rises by 3.8 to 5.9 points of fights. A matrix of twelve dials, three waves by four dials, moves the stance it should on its own wave, and the entry's sign flips the effect: temper_press_3 reads −18.6 at +0.5 and +16.7 at −0.5. Whether it wins is not shown: scored over 400 seeds, the mood reads −0.58 ± 0.44 at 0.25 and +0.38 ± 0.46 at 1. On 52 million samples, a net 128 wide agrees 0.85 points more than one 64 wide, under the bar of 1.0 set before reading. The lanes were never idle; read-ons waited a median 10.2 minutes behind new trials. With read-ons first and long reads on fast machines, a read-on's wait fell to 0.7 minutes and a winner's first read to pass from 57 minutes to 25, on three winners. A proof passed at z 3.51 (+1.43 ± 0.41 over 800 seeds), and main moved for the first time since the line began, carrying w_pos_fortify 1.5. Later that evening, three rules cut noisy generations (of the day's thirteen, four would have landed), and that night two building dials together built 3.16 more a team and laid 2.14 more road.

!html(waves/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. On 2 November, *The Day's Difference* reports that the width watch became a shape watch, adding a net of three layers of 64 to the widths 32, 64 and 128. On 13 November, *Old Decisions, Reopened* reports that the temperament rounds were turned off (temper_every 0) after three rounds, 24 settings and 9,869 seeds, none past z 2 upward and one, temper_engage_3 at +0.5, at −1.37 ± 0.43; *The First Morning*, the same day, records the new defaults: the held-out bar at z 2.5, and the rule of a dial moved again and the temperament rounds off. *Always Forward*, also 13 November, counts the building switches cycle_all and crew_stay (+3.16 built) among the first week's real gains.

<!-- /form:update -->

**Abstract.** Three questions, measured the same evening. **Do the waves reach behavior? Yes.** A new census log folds what tanks do over each wave's phase, and a new matrix of twelve dials moves stances along the one wave it should, by up to 18 points of fights. **Whether that wins is not shown:** kills, deaths and score show nothing clear. **Does the net need to be wider? Not yet.** On the data it was trained on, 128 beats 64 by 0.85 points of agreement, under the bar of 1.0. **What holds up the line? Waiting in the queue, not machine capacity.** A winning trial took 57 minutes with 20 of work. Read-ons now go first and long reads go to fast machines, and the first few winners took 25 minutes. Meanwhile a proof passed at z 3.51 and **main moved for the first time since the line began**, carrying `w_pos_fortify` 1.5. All of it repeats by itself, with options on Settings, Long run.

**Index Terms:** phase folding, negative controls, capacity tests, queueing, critical paths.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our toy tanks have moods that rise and fall slowly, like three waves at the beach, each a different length. We wanted to know three things. First, do the waves change what a tank does? Yes. We added twelve little knobs: turn one, and a tank charges more, or less, when its own wave is high. The mood itself made tanks more careful, not braver. But nobody can tell yet whether any of it helps a tank win. Second, does the tank's brain need to be bigger? Not yet: a brain twice as wide copied its teacher only a tiny bit better. Third, why was everything slow? The computers were never resting; the good ideas were standing in line behind ideas that had shown nothing. Now the good ideas go first, and they are answered more than twice as fast. (Figs. P1 and P2.)

!html(waves/form/pass1.html)

**For everyone.** Treadcore's tanks run on rules with dials, and three slow waves, of 60, 73 and 86 seconds, can swing those dials over a match. Three things were built and measured on 1 November. A census log folds what the trial team does over each wave's phase, read less a control in which the waves drive nothing. A matrix of twelve dials, three waves by four dials (engaging, pressing, retreating and long shots), ties each wave to each dial; all start at zero, and the Temper tab shows the grid. The width test trained the imitation net at 32, 64 and 128 on the same 52 million samples and asked how often each agrees with the moves it learned from. And the queue's own log showed where a winning trial's 57 minutes went: ten-minute waits before each read-on. Read-ons now go first, long reads go to fast machines, and a proof moved main at z 3.51. (Figs. P3 and P4.)

!html(waves/form/pass2.html)

**For the engineer.** Each matrix row sets its dial as d′ = d × (1 + Σ (mᵢ × wᵢ)), held between d ÷ 4 and 4d, where d is the dial's value, mᵢ the entry for wave i and wᵢ that wave's value. A cell reads c = (H − L) − C, where H and L are a behavior at the wave's high and low, and C the control's reading. The sign flips the effect: temper_press_3 reads −18.6 at m = +0.5 and +16.7 at m = −0.5. For width, Δ = (Δd + Δg) ÷ 2 = (1.0 + 0.7) ÷ 2 = 0.85, under the bar of 1.0, with Δd and Δg the gains on drive and gun. A winner's time is T = Σ (Wᵢ + Rᵢ), over its reads' waits W and runs R: a read-on's median W was 10.2 minutes, its R 1.5. The proof read z = μ ÷ se, with μ +1.43 and se 0.41: z 3.51. (Figs. P5 and P6.)

!html(waves/form/pass3.html)

<!-- /form:passes -->

## I. The waves and temperament

<!-- form:map1 -->

!html(waves/form/map1.html)

<!-- /form:map1 -->

<!-- form:s1 -->

!html(waves/form/s1.html)

<!-- /form:s1 -->

### A. What was built

| Part | What it does |
|---|---|
| **The census log** | With waves on, each seed prints what the trial team did in eight bins of each wave's phase: seconds alive, in a fight, each stance, shells, kills, deaths. It changes nothing a tank does |
| **The control** | `bio` on, `bio_amount` 0. Read over 400 seeds: **+0.00 +/- 0.00**. The same games, so it shows what chance looks like |
| **The matrix** | Three waves by four dials: `engage_odds`, `press_odds`, `retreat_armor`, `longshot_every`. Each row is its dial x (1 + the sum of entry x wave), held to a quarter or four times. Twelve dials, all 0, so nothing plays differently. `bio_amount` stays as it was |
| **The Temper tab** | Results, Algorhythm, Temper: a grid of waves by behaviors, each read less the control |

<!-- form:s2 -->

!html(waves/form/s2.html)

<!-- /form:s2 -->

Periods are unchanged, at 60, 73 and 86 s: Paul confirmed those.

<!-- form:g1 -->

!html(waves/form/g1.html)

<!-- /form:g1 -->

### B. Why two rows moved

The first draft had `mass_for` and `kite_margin`. **A tank takes a stance in about 3% of its live seconds across all eleven maps, 1.4% on the one map where I first measured it,** so anything hung on a stance has little to swing. That may be why the mood has read nothing. Two rows moved to going home and firing, which apply outside fights. Each row was checked to change games.

<!-- form:s3 -->

!html(waves/form/s3.html)

<!-- /form:s3 -->

!html(waves/fig1.html)

### C. What it found

Each cell is a wave's high less its low, less the control. Errors in brackets.

<!-- form:s4 -->

!html(waves/form/s4.html)

<!-- /form:s4 -->

| Read | Plays | Pressing, on its own wave | Massing, on its own wave |
|---|---:|---:|---:|
| Mood as it stands, 0.25 | 2,544 | | +1.4 (+2.3), +1.4 (+2.3), +1.3 (+2.0) |
| Mood at 1 | 1,200 | | **+4.8 (+7.0), +5.9 (+8.1), +3.8 (+4.9)** |
| `temper_engage_1` +0.5 | 165 | | **+9.0 (+6.6)** |
| `temper_press_1` +0.5 / -0.5 | 165 | **-14.0 (-6.3) / +17.5 (+8.7)** | |
| `temper_press_2` +0.5 / -0.5 | 165 / 246 | **-15.1 (-8.0) / +16.1 (+10.1)** | |
| `temper_press_3` +0.5 / -0.5 | 165 / 372 | **-18.6 (-9.2) / +16.7 (+11.5)** | |

**It does what it was built to do.** The sign flips with the entry's sign, and the large effect is on that entry's own wave.

<!-- form:g2 -->

!html(waves/form/g2.html)

<!-- /form:g2 -->

**It also shows two things I had wrong or did not know.** The mood makes a tank more careful at its high, not bolder, though earlier reports wrote "how bold". And a smaller effect on neighboring waves appears in several rows, about 4 to 7 points, which the design did not ask for. It may be that the waves' overlap is not even over a match; I have not tested that.

<!-- form:g3 -->

!html(waves/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(waves/form/b1.html)

<!-- /form:b1 -->

**Whether it wins is a different question, and the answer so far is no sign of it.** Kills and deaths have no pattern a reader should trust: some cells pass two errors, as one in twenty will. Scored over 400 seeds, the mood at 0.25 reads -0.58 +/- 0.44 and at 1 reads +0.38 +/- 0.46. The retreat and trigger rows show no clear behavior change yet, on few reads, and the retreat row is damped: `w_smooth` at 0.05 lets through only 5% of `retreat_armor`.

<!-- form:g4 -->

!html(waves/form/g4.html)

<!-- /form:g4 -->

### D. The transform

It reads the waves but cannot express temperament: its outputs are a move and a confidence. Its wave columns are 18 of 942 numbers, and only 18 of 106 training reads had waves on. So the matrix came first. Adding a boldness output would need a new file format and retraining, and is not built.

<!-- form:s5 -->

!html(waves/form/s5.html)

<!-- /form:s5 -->

## II. The width

<!-- form:map2 -->

!html(waves/form/map2.html)

<!-- /form:map2 -->

Same data as `bc2`, 52 million samples from 1,260 seeds, held-out seeds 9001140 to 9001259, one training each, on calber:

<!-- form:g5 -->

!html(waves/form/g5.html)

<!-- /form:g5 -->

| Width | Drive | Gun | Mortar | Time |
|---:|---:|---:|---:|---:|
| 32 | 67.1% | 64.6% | 89.0% | 6 min |
| **64, as it is** | 67.7% | 65.7% | 90.0% | 6 min |
| 128 | 68.7% | 66.4% | 90.4% | 8 min |

128 over 64 is +1.0 on drive and +0.7 on gun, **+0.85 together, under the bar of 1.0**, set before reading. A small steady gain, no sharp knee. Each is one training: how much a second training at the same width would differ was not measured, so 0.85 should not be read closely. **The test is about copying.** The Scholar trails Fleet by about 57 points a seat, and one point of agreement will not close that.

<!-- form:s6 -->

!html(waves/form/s6.html)

<!-- /form:s6 -->

This data is from an older game. Future tests record new matches.

<!-- form:g6 -->

!html(waves/form/g6.html)

<!-- /form:g6 -->

## III. The bottleneck

<!-- form:map3 -->

!html(waves/form/map3.html)

<!-- /form:map3 -->

| Class, from 08:00 | Jobs | Wait, median | Run, median | Lane-hours |
|---|---:|---:|---:|---:|
| New trials | 869 | 10.1 min | 2.0 min | 36.8 |
| Read-ons | 489 | **10.2 min** | 1.5 min | 16.4 |
| Held-out reads | 70 | 0.6 | 9.7, p90 33 | 17.1 |
| Builds | 124 | 5.8, p90 15 | 0.4 | 1.1 |

<!-- form:s7 -->

!html(waves/form/s7.html)

<!-- /form:s7 -->

**The lanes were never idle, so depth was all waiting.** A winner passes through several read-ons, and each sat ten minutes behind trials that had shown nothing. **The fix is order, not ratio.** Changing the share of trial kinds would not have helped: the queue's order was first come.

<!-- form:g7 -->

!html(waves/form/g7.html)

<!-- /form:g7 -->

<!-- form:b2 -->

!html(waves/form/b2.html)

<!-- /form:b2 -->

Machine speed differs 4.5 times, 1.4 s a seed on macmini against 6.2 on columbia, and any machine took a long read. A 400-seed job on columbia took 38 minutes, and a slow machine in a long read was the last to build a new commit, holding up the proof.

<!-- form:g8 -->

!html(waves/form/g8.html)

<!-- /form:g8 -->

| Change | Before | First 45 minutes after |
|---|---:|---:|
| Read-ons go ahead of new trials: read-on wait | 10.2 min | **0.7 min** |
| Long reads on macmini, saskatchewan, boburner: held-out run p90 | 33 min | **about 10 min** |
| A winner with read-ons, first read to pass | 57 min (17) | **25 min (3)** |
| All machines built, added to done | up to 29 min | 10 min (1) |
| Queue depth, 4 to 2 a machine; CPU jobs an hour | 119 | 115 |

**Those after-numbers are few, and from under an hour.** Throughput is within noise of before. **New trials still wait 10 minutes,** since read-ons now go past them, and that is the point: what has shown something goes first.

<!-- form:g9 -->

!html(waves/form/g9.html)

<!-- /form:g9 -->

<!-- form:b3 -->

!html(waves/form/b3.html)

<!-- /form:b3 -->

**One real waste is not a queue:** `boburner-cuda`, a GTX 1070 Ti, has done nothing since 07:55, because Crucible is switched off on that machine. It is a setting, not a fault, and I left it for a person.

<!-- form:g10 -->

!html(waves/form/g10.html)

<!-- /form:g10 -->

## IV. Main moved

<!-- form:map4 -->

!html(waves/form/map4.html)

<!-- /form:map4 -->

At 20:07 the line at `286338b` read **+1.43 +/- 0.41 over 800 seeds, z 3.51**, and the fix to a passed proof landed it. Proofs that evening read +1.97, -0.07, +0.24, +1.43. Main now has `w_pos_fortify` 1.5 and `base_r` 6.15. The line has moved on to 0.75, a find the fit's new memory pointed at, read by the ordinary road at +1.34 +/- 0.63.

<!-- form:s8 -->

!html(waves/form/s8.html)

<!-- /form:s8 -->

## V. Over many generations

<!-- form:map5 -->

!html(waves/form/map5.html)

<!-- /form:map5 -->

Settings, Long run. Each is live at the next plan.

<!-- form:s9 -->

!html(waves/form/s9.html)

<!-- /form:s9 -->

!html(waves/fig2.html)

| Part | Every | Does |
|---|---|---|
| Temperament | 12 generations | Reads each entry each way, with three reads of 400 seeds to fold |
| Width | 20 generations, counted from today | Records 240 seeds, trains 32, 64 and 128, and flags a person past the bar. **It changes no net** |
| Far read | each new game | Each dial at a quarter and four times |
| The fit's memory | always | Older reads, trusted less with drift |
| Long reads on fast machines | always | With a switch |

## VI. Threats and what is open

<!-- form:map6 -->

!html(waves/form/map6.html)

<!-- /form:map6 -->

**A matrix entry can promote itself,** by the ordinary road. `w5490`, `temper_retreat_1` at -0.5, passed its held-out reads at +0.13 with the bar at z 0.95. If it lands, it turns `bio` on across the line, and only the proof stands behind that. **Generations were landing on small reads,** and that is now tightened (Section VIII). **The plan was live before the fleet had the dials:** for about two minutes it asked for trials a binary could not read. One was caught in the queue and removed, and a guard now prevents it. **The width watch's 240 seeds lean narrow:** a wide net needs more data than that. **The scheduled watch has not run through once:** its parts have, by hand, on a real GPU, and in checks.

<!-- form:s10 -->

!html(waves/form/s10.html)

<!-- /form:s10 -->

<!-- form:b4 -->

!html(waves/form/b4.html)

<!-- /form:b4 -->

**Not done:** reading the rest of the first round's trials, a boldness output on the transform, and the two flaky `sftp` tests, which still fail in about one run in three.

<!-- form:g11 -->

!html(waves/form/g11.html)

<!-- /form:g11 -->

## VIII. Less noise (added the same evening)

<!-- form:map7 -->

!html(waves/form/map7.html)

<!-- /form:map7 -->

Paul: "Can we get a little less noise in promotions?" The day's thirteen generations held a switch off at +0.10 and back on at +0.08, and `base_r` going 16, 32, 8, 6.15. Three changes, each a value on Queue, Values:

<!-- form:g12 -->

!html(waves/form/g12.html)

<!-- /form:g12 -->

| Rule | Why |
|---|---|
| **A gain of at least 0.25 a seat** | A change that barely plays differently has a tiny error, so +0.08 +/- 0.04 clears a bar in errors and is worth nothing |
| **A dial moved in the last 2 generations moves again only at z 3** | So nothing wanders on luck |
| **The generation bar never under z 1.5,** ease and its ceiling both 1.5 | It stood at z 0.95, and four dry hours would have eased it toward z 0.25 |

Replayed against the day's thirteen, these keep four: `mine_plan` at +2.25, the `w4749` set at +0.82, `w_pos_fortify` 1.5 at +1.06, and `base_r` with `advance_band` at +0.30. **It also holds back something good:** `w_pos_fortify` 0.75 at +1.34 would have waited, because its dial had just moved. That is a delay, since a candidate stays a candidate, but it is a cost. **A replay is only a guide:** later generations would have stood on different defaults. The simulator gave no help here: the far read's extreme trials spread its measured trials to N(-0.01, 1.42), which no longer describes the search, and it says every bar is about the same.

<!-- form:s11 -->

!html(waves/form/s11.html)

<!-- /form:s11 -->

<!-- form:b5 -->

!html(waves/form/b5.html)

<!-- /form:b5 -->

Commit messages now say what changed against the line, not against main's checkout: no more "no change" for a switch flipped, or "16 -> 8" for a step from 32. Candidates kept back stay candidates, and a flag says why.

<!-- form:g13 -->

!html(waves/form/g13.html)

<!-- /form:g13 -->

**A `bio` trial lands by the same rules,** so the waves stay off until one gains 0.25 a seat.

<!-- form:g14 -->

!html(waves/form/g14.html)

<!-- /form:g14 -->

## IX. The desire to build (added the same night)

<!-- form:map8 -->

!html(waves/form/map8.html)

<!-- /form:map8 -->

Paul: "Maybe we need to focus on fixing the desire to build." A temporary count, 198 plays on all eleven maps:

<!-- form:g15 -->

!html(waves/form/g15.html)

<!-- /form:g15 -->

| Measure | Reading |
|---|---|
| Material a tank holds | Rises to about **6 of 8 by minute 5, and stays there to the end** |
| Squad time on construction | **6%**, against 13% going home |
| Built a minute, a team | 2.4 at its best, about 1.0 late on |
| Pillboxes built a minute | 0.56 in the first minute, about 0.05 late on |

**Material was not the limit. Nothing was asking for it.** Two reasons in the code: the base cycle, written for Paul's "after they fill up on base resources", ran only for a leader and a guard; and a wingman built only while its leader stood at the fort, and a guard not at all. So a low `w_pos_fortify` sends the leader forward and the crews follow.

<!-- form:s12 -->

!html(waves/form/s12.html)

<!-- /form:s12 -->

<!-- form:b6 -->

!html(waves/form/b6.html)

<!-- /form:b6 -->

Two dials, read at 400 seeds on the line with `w_pos_fortify` 0.375:

<!-- form:g16 -->

!html(waves/form/g16.html)

<!-- /form:g16 -->

| Trial | Built, team | Road, team | Kills less deaths, a seat | Score |
|---|---:|---:|---:|---:|
| `crew_stay` guard | +0.22 +/- 0.25 | +0.07 +/- 0.13 | **-0.15 +/- 0.05** | +0.11 +/- 0.41 |
| `cycle_all` every tank | **+1.53 +/- 0.27** | **+1.50 +/- 0.16** | +0.14 +/- 0.05 | -0.44 +/- 0.43 |
| **Both** | **+3.16 +/- 0.35** | **+2.14 +/- 0.20** | **+0.19 +/- 0.06** | -0.26 +/- 0.46 |

**Both together build 18% more, lay 34% more road, and trade better in fights, which is the weakness that held 0.4 back. The score does not show a gain.** A person's decision took the pair to the line, past the 0.25 floor it would not have cleared: the proof still stands before main. `crew_stay` alone reads worse in fights and together better, which I cannot explain. `w5525` (`w_pos_fortify` 0.375) was promoted at Paul's word by the ordinary road once its test named its own dial, and the same count on the line reads about 18 built against 22 before it: **low fortify costs building, about 4 a team, and this pair gives most of that back.** Those figures come from different builds of the line, so read that as a rough size.

<!-- form:g17 -->

!html(waves/form/g17.html)

<!-- /form:g17 -->

## VII. Reproducing this

<!-- form:map9 -->

!html(waves/form/map9.html)

<!-- /form:map9 -->

```sh
Q=~/code/treadcore/build/queue/grove
python3 -I tools/temperament.py $Q         # every grid
python3 -I tools/plans/board-check.py      # the rounds, the watch, long reads
python3 tools/fleet-tune.py $Q width_every 0   # any option, as the page does
```

<!-- form:g18 -->

!html(waves/form/g18.html)

<!-- /form:g18 -->

<!-- form:data -->

## Test Data and Simulations

Everything was read on the evening of 1 November from the fleet's own records. For the waves, the census log folded what the trial team did into eight bins of each wave's phase (seconds alive, in a fight, in each stance, shells, kills and deaths); each cell is a wave's high less its low, less a control with bio_amount 0 read over 400 seeds. The mood was read at 0.25 over 2,544 plays and at 1 over 1,200; each matrix entry at +0.5 and −0.5, 165 to 372 plays a read. The width test trained the imitation net once at each width, 32, 64 and 128, on bc2's 52 million samples from 1,260 seeds, on calber, and read its agreement on held-out seeds 9001140 to 9001259. The queue was read from its log from 08:00, by class of job, and again over the first 45 minutes after the change.

| Measure | Reading | Read over |
|---|---|---|
| The control, waves driving nothing | +0.00 ± 0.00 | 400 seeds |
| Mood at 1, massing on each wave | +4.8, +5.9, +3.8 | 1,200 plays |
| temper_press_3 at +0.5 / −0.5, pressing | −18.6 / +16.7 | 165 / 372 plays |
| Score, mood at 0.25 / at 1 | −0.58 ± 0.44 / +0.38 ± 0.46 | 400 seeds |
| Width 128 over 64, drive and gun | +0.85 points (bar 1.0) | one training each |
| A read-on's wait, median | 10.2 min → 0.7 min | first 45 minutes after |
| A winner's first read to pass | 57 min (17) → 25 min (3) | first 45 minutes after |
| The proof that moved main | +1.43 ± 0.41, z 3.51 | 800 seeds |

!html(waves/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the measured minutes in Section III's two tables, before the change and in its first 45 minutes; Fig. T2 is a replay of the massing column of Section I.C's table. The one thing the report ran forward is in Section VIII: the three new rules replayed against the day's thirteen generations, which keep four, and which the report calls only a guide, since later generations would have stood on different defaults.

<!-- /form:data -->

