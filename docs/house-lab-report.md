# Taking the House: Shells on the Road, the Guard Fought First, a Watchdog on the Gate, and a Fleet That Changes Version

*Paul Richeson · Lab Report — IEEE Format · 3 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair, on the Mac (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: treadcore branch `crucible-ammo` (crucible's crates, `ammo_pay`, `smelt`, `GUARD_FIRST` and `ANTI_SPIN`; `treadcore-brain`'s `onenet_route.rs` and `onenet_brain.rs` the same), waiting in treadcore's pull request #1 as Section VIII says *[Correction, 8 December 2026: Section VIII says Paul merged pull request #1 on 3 December, as 9c9cf9a, and Section VII says at 14:01: by the end of this report the branch was no longer waiting.]*; orrery `tools/report/trial/p3-the-empty-gun.toml` and `p4-the-siege.toml` (the maps), `tools/report/gen_trial.py` (the trials and their films), `tools/report/house.py` (this report's numbers and figures), `tools/plans/treadcore.py` and `tools/fleet-verbs.py` (the version change). The data: `docs/house/data.json`. The plan this belongs to: `docs/one-net-plan.md` and *Halfway to One Net*.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(house/form/seal.html)

**TL;DR.** With crates of shells, pay for every shell, the guard fought first and a watchdog that shuts the net's gate when its spin holds the tank still, seven generations of twelve took the siege's house, in 15 runs, where one had, in 2. A version change, brain-2, then stopped the GPU islands at a milestone, recompiled them and set them training again, with no one touching it after Paul's merge.

**Question.** What kept every generation of the maze home from taking the house, and what does it take for them to take it?

**Summary.** On orrery's trial maps P3, the empty gun, and P4, the siege, every generation of the GPU's maze home armed at its depot and stopped short of the house. crucible gained crates of shells on the roads (four crates of 6 on P3, 24 shells on its routes), 0.03 of pay for every shell gained, and a smelter that turns delivered ore into the depot's stock, so the depot rearms at 2 shells a second instead of 1. With a pillbox for its goal, a tank now fights a live enemy within 10 tiles in a clear line first. The trial showed the nets spinning on the spot; a watchdog now holds the gate shut for 2 s once the net's own spin has held the tank still for 1.5 s, armed only after the tank has driven 2 tiles. Twelve generations, 8 runs of 180 s on each map: on the empty gun every one now passes three stages in every run, where eight stopped after arming, and the stalled ones' pay rose from about 1.6 to about 8.2; none takes the house there yet. On the siege seven generations took the house in 15 runs, where one had, in 2; with the guard off, three took it in 4 runs of 96. The watchdog's first form broke one gauntlet file, T3 (1.00 to 0.00, mean share 0.803); armed by 2 tiles driven, all 24 files hold at main's 0.844. Version brain-2 began at 12:57 and waited for Paul's merge at 14:01; the passes drained the islands by 15:36, kept M0083 as the maze home's last generation, built the NEAR home (71 inputs) in 404 to 592 s an island, with mean shares of 0.823 to 0.844, and the islands trained again at 16:02.

!html(house/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work moved this story on. Paul merged pull request #2 after #1 the same day, the merge brain-2's switch fast-forwarded to; it brought crates into treadcore's game (game 13): see *The Endless Siege*, 3 December 2026. With crucible's READY, which sends the learner home to mend and rearm before the fight, the empty gun's house, which no generation took here, was taken in 80 runs of 96 by eleven generations of twelve, and the siege's in the same 15 runs; that report also found that the islands' first segments in the NEAR home ran 80 minutes and more, against 29 to 46 before, a slowing that began at 11:40 with the crucible-pac merge's source, four hours before brain-2: see *Ready before the Fight*, 3 December 2026. On 4 December, version brain-3 pinned crucible.cu for the islands, so a segment no longer ships the live source: see *Where the Tank Looks*, 4 December 2026. The plan this report belongs to, docs/one-net-plan.md, was folded into docs/plan.md on 4 December (Section 3B, "The one net: unification"), where moving the trial maps into training is still Paul's to decide, as D9.

<!-- /form:update -->

**Abstract.** On the pac-maze's empty gun and its siege, every generation of the GPU's maze home armed at a depot and then stopped short of the house: the castle beside its pillbox shot back and took every shell. Paul asked for a way to get ammunition and for the reward to count it a shell at a time. **Ammo.** crucible's files may now lay crates of shells on the roads (`[[ammo]]`), pay for every shell gained (`ammo_pay`), and turn the ore a tank delivers into its depot's stock, so a harvest rearms the tank twice as fast (`smelt`). **The guard first.** With a pillbox for its goal, a tank that sees a live enemy within its gun's reach in a clear line now fights it before the pillbox (`GUARD_FIRST`), and no gauntlet file is worse for it. **The watchdog.** The trial showed why the house still stood: on the empty gun M0083 opened its gate and asked a full turn every step for 150 seconds, and the tank spun on one spot; treadcore's game showed the same. A watchdog now holds the gate shut for two seconds when the net's own correction has spun the tank on the spot for one and a half while the rules wanted to go (`ANTI_SPIN`). Its first form broke one gauntlet file, T3, by counting a tank that holds its ground as one that spins; narrowed to the net's own spin, it holds every gauntlet file to main's share, and on the empty gun every generation now arms, reaches the refugees and delivers its ore in every run, where most stopped after arming, while on the siege seven generations of twelve take the house where one did. **A fleet that changes version.** Paul asked that training stop at milestones and the fleet's task be recompiled as a major version, with Orrery saying who is available. `crucible version begin NAME` now drains the GPU islands, elects the window's best as the old version's last generation, switches crucible's source and settings, compiles and plays the new one on every island, and lets them train again; `crucible version` says where it stands and who must be on. Version brain-2 (the NEAR home, 71 inputs, with everything above) is the first.

*Index Terms*: neuroevolution, hybrid control, reward shaping, watchdog timers, deployment, staged rollout.

!html(house/films.html)

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Little tanks are learning to drive through a maze. At the end of the maze stands a house, with a guard tank beside it. The tanks kept running out of shells far from home, and they shot at the house while the guard shot back, so the house never fell. So we put boxes of shells along the roads, and gave a tank a small prize for every shell it picks up. We taught it to fight the guard first. And when a tank's little brain made it spin round and round in one spot, a watchdog now tells the brain to wait a moment, and the simple driving rules take the tank on its way. After that, many more tanks took the house. Last, the computers that teach the tanks learned to stop together, take in the new lessons, and start again. (Figs. P1 and P2.)

!html(house/form/pass1.html)

**For everyone.** The trainer, crucible, on the fleet's GPU islands, breeds generations of a hybrid driver: rules choose the turn, the speed and when to fire, and a small net adds a correction through a gate. On two trial maps, P3, the empty gun, and P4, the siege, every generation armed and stopped short of the house. Four changes went in: crates of shells on the roads, pay for every shell gained, ore delivered turned into shells at the depot, and the guard fought before the pillbox. The trial films showed nets spinning on the spot, so a watchdog now shuts the gate when the net's own spin holds the tank still. Every form was tested on the 24 gauntlet files first; one broke T3 and was mended. Then seven generations of twelve took the siege's house, where one had. Last, a version change stops the islands at a milestone and recompiles their task, and Orrery says who must be on. (Figs. P3 and P4.)

!html(house/form/pass2.html)

**For the engineer.** Each step, the rules answer r and the net adds a correction c through its gate g, its fourth output: the command is a = r + g·c, where g is 1 open and 0 shut. The driver reads the turn u as a heading error e = π·u: past 0.6 radians it slows; past 2 radians, a turn over 0.64, it pivots in place. Once the distance driven, d, is 2 tiles or more, the watchdog counts a spin while the turn is over 0.6, the speed v under 1 tile a second and the rules want to go; after 1.5 s it holds g = 0 for 2 s. Shell pay is R = 0.03·n for n shells gained: a full load, n = 24, pays 0.72, under a stage's 1. The gauntlet's mean share is m = Σsᵢ ÷ 24, sᵢ being file i's share: T3 falling from 1 to 0 cost 1 ÷ 24, about 0.042, so m fell from 0.844 to 0.803. (Figs. P5 and P6.)

!html(house/form/pass3.html)

<!-- /form:passes -->

## I. What was asked

<!-- form:map1 -->

!html(house/form/map1.html)

<!-- /form:map1 -->

Paul, 3 December, after the trial films: "In treadcore: P3, and many of them with the maze, can the tanks have some way to get resources and ammo, such that they could possibly take out the inner pillbox and base? This is solvable. Modify the rewards to also include ammo one at a time, thus allowing taking the base, and refilling faster, using harvesting, and/or getting enough to take out the pillbox. It's almost complete." Then, told the nets spin on the spot: "Yes, continue. Build the anti-spin. Commit, push. For each thing, can you write a report and video explaining the values changed and why? What part of the full plan are we building? Create diagrams, and implement as well. Use the newest info; you can rebuild and deploy on the Orrery fleet right now, and ask me to turn more machines on ... We are stopping all training at your discretion to create milestone generations, where we stop compute and move to a major-version-type recompile of the fleet task. We want to be able to allow Orrery to communicate availability and arrange this."

<!-- form:s1 -->

!html(house/form/s1.html)

<!-- /form:s1 -->

## II. Where this stands in the whole plan

<!-- form:map2 -->

!html(house/form/map2.html)

<!-- /form:map2 -->

The plan is *One Net, Two Targets* (`docs/one-net-plan.md`): one spec, one weights file, two targets, one election. Its first half is done and merged (treadcore main 868bb6d, the brain's version 2 declared). This report's work sits beside it, on the backlog's first item, "Taking the house": the maze is where the hybrid net learns to navigate, and a maze whose last stage nobody reaches teaches nothing about the last stage. It also gives the fleet what the plan's U6 will need (one line trained by both trainers): a way to stop the GPU's training at a generation, change what it trains, and start again from that generation.

<!-- form:s2 -->

!html(house/form/s2.html)

<!-- /form:s2 -->

!html(house/fig-plan.html)

*Fig. 1. The road, as it stands at this report: done, running, next, and Paul's to decide.*

## III. The values changed, and why

<!-- form:map3 -->

!html(house/form/map3.html)

<!-- /form:map3 -->

<!-- form:s3 -->

!html(house/form/s3.html)

<!-- /form:s3 -->

### A. Shells on the road

| Value | Was | Now | Why |
|---|---|---|---|
| `[[ammo]] offset shells` | none | a crate: 6 shells (at most 8), at most 8 crates | a tank with an empty gun far from its depot had no way to arm but the long road back |
| crate reach `AMMO_R` | | 1.2 tiles | a little wider than a pellet's 1.0: a crate is driven over, not stopped at |
| taken when | | the gun has room; once a run | a full tank leaves it for later, as a pellet is eaten only once |
| `ammo_pay` | 0 | 0.03 a shell gained, from a crate or a depot | Paul's "ammo one at a time": every shell counts; a full load from empty (24) pays 0.72, under one stage's reward of 1, so gathering never pays more than the goal |
| `smelt` | off | ore delivered becomes the learner's depot's stock, one ore one shell | treadcore's smelter makes a shell a second into its side's depot; Paul's "refilling faster, using harvesting" |
| the depot's rearm | 1 shell a second (every other 0.5 s tick) | 2 a second while it has stock (the odd ticks too) | the harvest's pay-off is speed, as in the game |

*Table I. The ammunition, in crucible's files (a file that names none of it plays as before).*

<!-- form:s4 -->

!html(house/form/s4.html)

<!-- /form:s4 -->

### B. The maps

| Map | Change | Why |
|---|---|---|
| P3, the empty gun | four crates of 6 (the refugees' pocket, the two gaps to the middle, the south road); `ammo_pay` 0.03; `smelt` | 24 shells on the routes, one full load, without the walk back |
| P4, the siege (new) | the pac-maze's walls; the learner's depot just south of the house's gate, a deposit of 16 beside it, crates of 8, 8 and 6 on the way in; starts with 6 shells; stages arm 12 (15 s quick), deliver 4 ore (30 s), take the house's pillbox (reward 4, 90 s); 180 s; vest 60 | built to be taken: everything the siege needs is within a few tiles of the gate, so a failure is the net's, not the map's |

*Table II. Orrery's trial maps (not training files: `tools/report/trial/`).*

<!-- form:s5 -->

!html(house/form/s5.html)

<!-- /form:s5 -->

### C. The guard first

| Value | Was | Now | Why |
|---|---|---|---|
| `GUARD_FIRST` | the errand went for its goal pillbox whatever stood beside it | on: with a pillbox for goal, a live enemy seen within `GUN_RANGE` (10 tiles), not hidden in the trees, in a clear line, is fought first: the rules' own answer stands | every generation shelled the house's pillbox while the castle tank beside it shot back and took the shells; a pillbox at 60 armor never fell |
| in `treadcore-brain` | `errand` | `errand_with(me, goal, guard, rules)`: the brain passes the nearest enemy in `DIRECT_RANGE` with a clear shot | the one net plays the same on both targets |

*Table III. The guard.*

<!-- form:s6 -->

!html(house/form/s6.html)

<!-- /form:s6 -->

### D. The gate's watchdog

The hybrid net does not drive alone: the rules answer every step (turn, speed, fire), and the net adds a correction through a gate, its fourth output (Fig. 2). Open, rules plus correction; shut, the rules alone. The driver reads the turn as a heading error, turn times pi: past 0.6 radians it slows, and past 2 radians (a turn of 0.64) it pivots where it stands. A correction that holds the turn past the pivot forever holds the tank still forever: the error never closes.

<!-- form:s7 -->

!html(house/form/s7.html)

<!-- /form:s7 -->

!html(house/fig-watchdog.html)

*Fig. 2. The rules and the net meet at the gate; the watchdog reads the driver and may hold the gate shut.*

<!-- form:b1 -->

!html(house/form/b1.html)

<!-- /form:b1 -->

| Value | Now | Why this number |
|---|---|---|
| `SPIN_TURN` | 0.6 (1.88 rad of heading error) | just under the pivot (2 rad = 0.64): the driver is at its crawl or still |
| `SPIN_V` | 1 tile a second | a quarter of the tank's top speed, 4: no way made |
| `SPIN_S` | 1.5 s (15 steps) | a turn right round at 3 rad a second takes 1.05 s; a spin half as long again is not a turn |
| `SPIN_HOLD_S` | 2 s (20 steps) | the rules turn the tank onto its route (1 s) and bring it up to speed (4 tiles/s at 4 tiles/s², 1 s); then the net has its say again |
| `SPIN_GO` | the rules' speed past 0.3 | only while the rules want the tank to move, and only when their own turn would not pivot (0.6 or less): a turn the rules ask for is not the net's spin |
| `SPIN_WENT` | armed once the tank has driven 2 tiles since it was set down | **the fix for T3** (Section VI): a tank that has not set out is not stalled; armed by speed alone, a half tile's roll at the start woke it |
| `ANTI_SPIN` | on (=0: as before) | proved against main on every gauntlet file before it reached main (Section VI) |

*Table IV. The watchdog, in crucible and in `treadcore-brain`'s `OneNetBrain` alike (a test holds it: a net that asks a full turn always from a standing start, or after half a tile's nudge, is left alone; once the tank has driven 2 tiles it is held shut after 1.5 s, and the rules' quarter turn drives for 2 s).*

<!-- form:g1 -->

!html(house/form/g1.html)

<!-- /form:g1 -->

## IV. The empty gun and the siege, before and after

<!-- form:map4 -->

!html(house/form/map4.html)

<!-- /form:map4 -->

The same twelve generations of the maze home (six old, M0020 to M0077; six new, M0078 to M0083), from the same starts, 8 runs each of 180 s, on boburner (`gen_trial.py trace`). Trial 0010 has the crates, the smelter and the guard first; trial 0018 adds the watchdog as merged.

<!-- form:s8 -->

!html(house/form/s8.html)

<!-- /form:s8 -->

!html(house/fig-house.html)

*Fig. 4. Left: the empty gun's stages reached (arm, reach the refugees, deliver 8 ore, take the house), the mean of 8 runs. Right: the siege's runs that took the house. Hollow: before the watchdog; filled: with it.*

**The empty gun.** Before the watchdog, eight of the twelve armed at the depot and went no further in any run; M0031 and M0043 reached three stages, M0080 and M0081 between one and three. With it, every generation passes three stages in every run, and the camp's pay rises from about 1.6 to about 8.2 for those that had stalled (M0083: 1.61 to 8.17). No generation takes the house on the empty gun yet: that is the fourth stage, from the depot through the gate.

<!-- form:g2 -->

!html(house/form/g2.html)

<!-- /form:g2 -->

<!-- form:b2 -->

!html(house/form/b2.html)

<!-- /form:b2 -->

**The siege.** Before the watchdog, one generation took the house (M0054, 2 runs of 8). With it, seven do, in 15 runs: M0082 in 5, M0079 in 3, M0054 and M0077 in 2 each, M0066, M0078 and M0083 in one. In all 15 the castle's tank was dead before the house fell, at 68 to 130 seconds. M0066 and M0080 had spent 132 and 152 seconds of a run pressed on a wall; with the watchdog, 13 and 10 (Fig. 5).

<!-- form:g3 -->

!html(house/form/g3.html)

<!-- /form:g3 -->

!html(house/fig-stuck.html)

*Fig. 5. The siege: seconds of a 180 s run pressed on a wall, before and after the watchdog.*

![The siege at 3x speed, 30 seconds left: M0082 (green) inside the house, its castle's tank dead; the followed net's senses, layers and decisions on the left](house/still-siege.png)

*Fig. 6. The siege, from the trial film (output/treadcore-trial-0018.mp4).*

## V. The guard, alone

<!-- form:map5 -->

!html(house/form/map5.html)

<!-- /form:map5 -->

The same siege, the watchdog on in both, with the guard switched off (`R_GUARD_FIRST=0`, trial 0020) against it first (0018): with the guard off, three generations took the house, in 4 runs of 96, and the castle's tank died in 6; with the guard first, seven took it, in 15 runs, and the castle's tank died in 15 (Fig. 7). Without the guard the tanks shell the pillbox while its guard shoots back; the few houses taken without it were taken when the guard came out to them.

<!-- form:s9 -->

!html(house/form/s9.html)

<!-- /form:s9 -->

!html(house/fig-guard.html)

*Fig. 7. The siege with the guard off (hollow) and first (filled): runs in which the castle's tank died, and runs that took the house.*

<!-- form:b3 -->

!html(house/form/b3.html)

<!-- /form:b3 -->

**A switch that is not passed is not off.** The first run of this comparison read the same to the bit with the guard on and off. crucible's Makefile turns only `R_`-named variables into the compiler's defines; `GUARD_FIRST=0` was dropped without a word. The trial was deleted and run again with `R_GUARD_FIRST=0`, and the build's own copy of the source was read to see that the switch was in it.

<!-- form:s10 -->

!html(house/form/s10.html)

<!-- /form:s10 -->

## VI. What the gauntlet caught

<!-- form:map6 -->

!html(house/form/map6.html)

<!-- /form:map6 -->

Each form of the watchdog was played against main on all 24 gauntlet files, 256 runs each, before anything went further (Table VI).

<!-- form:s11 -->

!html(house/form/s11.html)

<!-- /form:s11 -->

| Read | Against main | T3 (take the ground and hold it) | Mean share |
|---|---|---|---|
| the guard first, no watchdog (whitewolf) | 0 of 24 worse | 1.00 | 0.844 against 0.844 |
| + the first watchdog (calber) | 1 of 24 worse | **1.00 to 0.00** | 0.803 |
| + only the net's spin (`SPIN_GO`, calber) | 1 of 24 worse | **1.00 to 0.00** | 0.803 |
| + armed by 2 tiles driven (`SPIN_WENT`, calber), merged | 0 of 24, none changed | 1.00 | 0.844 against 0.844 |

*Table VI. The gauntlet A/B (scratch reads, `docs/house/gauntlet-*.txt`).*

<!-- form:s12 -->

!html(house/form/s12.html)

<!-- /form:s12 -->

**Why T3 fell.** The first guess was that a tank holding its ground looks like a spinning one, so the watchdog was narrowed to the net's own spin: the rules wanting to go, and not asking the turn themselves. T3 stayed at 0, and the guess was wrong. The traces told it (Table VII). With no watchdog, the two newest generations turn on their spawn for sixteen seconds and never fire; the raider comes to the pillbox at the center, and the pillbox, theirs, kills it. Held shut at 1.5 seconds, the rules fired at the raider 25 tiles off; the shells die at 10 tiles, and 9 tiles off stood their own pillbox, which fell. A tank that has not set out is not stalled, so the watchdog was armed only once the tank had made way. One run in eight still failed: a half tile's roll at the start had passed 1 tile a second. Armed by 2 tiles driven, T3 holds 8 of 8.

<!-- form:g4 -->

!html(house/form/g4.html)

<!-- /form:g4 -->

| T3, the two newest generations, 8 runs each | M0082 | M0083 |
|---|---|---|
| no watchdog (0015) | 8 | 8 |
| the narrowed watchdog (0014) | 0 | 0 |
| armed by speed, 1 tile a second (0017) | 7 | 7 |
| armed by 2 tiles driven (0019), merged | 8 | 8 |

*Table VII. T3 held, runs of 8.*

<!-- form:b4 -->

!html(house/form/b4.html)

<!-- /form:b4 -->

**What the arming costs.** On the siege, M0081 turns on its spawn as M0083 does on T3; the first watchdog set it going in every run (trial 0011); armed, it does in 2 of 8, and with no watchdog in none (0010). The houses taken are the same 15. On the empty gun nothing changed. **And a finding for the game's rules**: a tank's shell kills its own side's pillbox in crucible. Whether it should in treadcore is the game's question.

<!-- form:g5 -->

!html(house/form/g5.html)

<!-- /form:g5 -->

## VII. A fleet that changes version

<!-- form:map7 -->

!html(house/form/map7.html)

<!-- /form:map7 -->

**Why a version change.** The GPU islands train in a home: crucible built with one set of flags, a population, a ladder of milestones. A new sense (NEAR's seven, 71 inputs), a new rule (the watchdog) or a new reward changes what the islands train. Until today a change reached them by accident of timing: the planner sends `crucible.cu` from treadcore's checkout with every segment, so the next segment to start rebuilt, while two others still ran the old one, and the line of milestones mixed the two. Paul asked for the other way: stop at a milestone, recompile, start again.

<!-- form:s13 -->

!html(house/form/s13.html)

<!-- /form:s13 -->

!html(house/fig-version.html)

*Fig. 3. The version change, stage by stage, and who must be there for each. Under it, the live one's record.*

| Stage | What the planner does | Ends when |
|---|---|---|
| drain | the islands' queued segments go to `stopped/` (a person's stop, never a fault); none is added | no island segment is queued or running |
| elect | asks the forced election (`plan/crucible-elect`): the window's best candidate that held every floor and stepped forward becomes a milestone, the old version's last generation | a new milestone; or, after two passes and 10 minutes with no candidate, the newest milestone stands as the last |
| switch | `pull`: treadcore's checkout fast-forwarded to origin/main; plan.json's crucible keys set (`near=1` makes the NEAR home, begun from the maze home's milestones, widened); the version recorded in the planner's state | at once; a failed pull holds here and says why |
| build | a job an island, `v-NAME-ISLAND`: make with the segments' own flags in the new home, two generations from the parent's population (widened to 71 inputs) and 8 runs of every gauntlet file | every build done; a failed one holds until `crucible version go` |
| done | segments are queued again, in the new home | |

*Table V. The stages (`tools/plans/treadcore.py`, `version_change`), a stage a planner pass. The planner alone writes `plan/version-change.json`; the verb writes requests beside it.*

<!-- form:s14 -->

!html(house/form/s14.html)

<!-- /form:s14 -->

**Orrery says who is available.** `fleet-queue.py QUEUE crucible version` prints the change's log and the fleet as it stands to it: each island's segment in hand and about when it ends (from its last six segments' lengths), every other machine's lanes, the bench machines asked over ssh whether they answer, and what a person could turn on. Each stage is also a flag of kind "version", so Orrery's notices tell it without a terminal. At this report's writing the islands' segments take 29 to 46 minutes, every machine in the queue is on, and xinanjiang, on the bench, does not answer.

<!-- form:g6 -->

!html(house/form/g6.html)

<!-- /form:g6 -->

**brain-2, live.** Begun at 12:57 with `crucible version begin brain-2 near=1 pull need=b217fff`. Pushing to treadcore's main is a person's word (Orrery's auto mode refused it), so `crucible-ammo` waits in treadcore's pull request #1, and the version gained a stage for it: **wait**, in which the islands train on as before and the planner looks for the commit on origin/main every five minutes. Once it is merged, the passes that follow drain the islands, elect the maze home's last generation, switch to the NEAR home (71 inputs: the maze's 64 and NEAR's seven, widened with zeros so the population plays as it did), build and play it on whitewolf, boburner and calber, and let them train, with no one starting it. Its record is drawn under Fig. 3 as it stands when this page was built.

<!-- form:g7 -->

!html(house/form/g7.html)

<!-- /form:g7 -->

<!-- form:b5 -->

!html(house/form/b5.html)

<!-- /form:b5 -->

**brain-2, done.** Paul merged pull request #1 at 14:01, and the passes did the rest. The drain took until 15:36: whitewolf's and boburner's last segments ran long, sharing their cards with this report's test runs. No candidate held every floor with a step forward, so the newest milestone, M0083-boburner-cuda-g177700, stood as the maze home's last generation (15:48). The switch fast-forwarded treadcore to 42ba12d and made the NEAR home. The builds took 404 to 592 s an island, and each champion held all 24 gauntlet files at their floors, with mean shares of 0.823 (calber), 0.839 (boburner) and 0.844 (whitewolf). At 16:02 the islands trained again in `crucible-world-hybrid-forest-nav-near`, the first segments in hand by 16:07. No one touched it between the merge and the first segment.

<!-- form:g8 -->

!html(house/form/g8.html)

<!-- /form:g8 -->

## VIII. What went to main

<!-- form:map8 -->

!html(house/form/map8.html)

<!-- /form:map8 -->

**orrery** (on main): ee1daaa (P3's crates, P4, the crates in the trial film), de8107b (the version change, the NEAR home, the availability), b137ac8 (the wait for a commit), and this report with its figures, film and `tools/report/house.py`.

<!-- form:s15 -->

!html(house/form/s15.html)

<!-- /form:s15 -->

**treadcore**: the branch `crucible-ammo`, 1245996 (crates, `ammo_pay`, `smelt`, `GUARD_FIRST`) and b217fff (`ANTI_SPIN`, the README and the changelog), was a fast-forward of main; Paul merged pull request #1 on 3 December as 9c9cf9a. treadcore-brain's 202 tests passed on it.

<!-- form:g9 -->

!html(house/form/g9.html)

<!-- /form:g9 -->

## IX. Paul's to decide

<!-- form:map9 -->

!html(house/form/map9.html)

<!-- /form:map9 -->

1. **xinanjiang**: on the bench and silent. Turned on, `machine xinanjiang add` brings it back; the Raspberry Pis join the same way (Machines, Join, then add) once their cards boot.
2. **P1 to P4 into training**: the trial maps teach the house only if the islands train on them (crucible's `gauntlet/`). brain-2 is running; recommended once its first generations hold the gauntlet.
3. **The reward in the game**: the worth ledger, vesting and the city's win rate change treadcore's rules and its game version.

<!-- form:s16 -->

!html(house/form/s16.html)

<!-- /form:s16 -->

<!-- form:data -->

## Test Data and Simulations

The trials were played on boburner by gen_trial.py: the same twelve generations of the maze home, M0020 to M0083, from the same starts, 8 runs of 180 s each on P3 and P4; with the crates, the smelter and the guard first (trial 0010), with the watchdog as merged (0018), and with the guard switched off (0020, built with R_GUARD_FIRST=0). The seconds pressed on a wall were read from the same traces. Each form of the watchdog was played against main on all 24 gauntlet files, 256 runs each, on whitewolf and calber, and T3 was traced for the two newest generations, 8 runs each, in four forms. The version change's times come from its own record.

| Measure | Before | After |
|---|---|---|
| Empty gun: generations that stopped after arming | 8 of 12 | 0 of 12 |
| Empty gun: M0083's camp pay | 1.61 | 8.17 |
| Siege: generations that took the house | 1 (M0054, 2 runs of 8) | 7, in 15 runs |
| Siege: seconds pressed on a wall, M0066 and M0080 | 132 and 152 | 13 and 10 |
| Siege, watchdog on: runs that took the house | 4 of 96, guard off | 15 of 96, guard first |
| Gauntlet: T3 and mean share, first watchdog and as merged | 0.00 and 0.803 | 1.00 and 0.844 |
| T3 held by M0082 and M0083: armed by speed, then by 2 tiles | 7 and 7 of 8 | 8 and 8 of 8 |

!html(house/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the siege's runs counted in Section IV, and Fig. T2 a replay of the mean shares in Table VI. The report's computed figures are the pay of a full load, 0.03 × 24 = 0.72; the heading error at the watchdog's turn, 0.6 × π, about 1.88 radians; and a turn right round at 3 radians a second, π ÷ 3, about 1.05 s.

<!-- /form:data -->

## References

[1] orrery, *Halfway to One Net*, lab report, 3 December 2026.

[2] orrery, *One Net, Two Targets*, plan (`docs/one-net-plan.md`), 3 December 2026.

[3] treadcore, branch `crucible-ammo`, 3 December 2026; orrery ee1daaa (the maps), de8107b (the version change).

[4] A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: theory and application to reward shaping," *Proc. ICML*, pp. 278–287, 1999.

[5] M. Barr, "Introduction to watchdog timers," *Embedded Systems Programming*, vol. 14, no. 10, 2001.

[6] J. Humble and D. Farley, *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation*. Addison-Wesley, 2010.
