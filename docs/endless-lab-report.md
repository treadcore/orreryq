# The Endless Siege: Pillboxes That Rise Again, a Learner That Rises Too, and Crates in the Game

*Paul Richeson · Lab Report — IEEE Format · 3 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair, on the Mac (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: treadcore branch `crates-endless` (d8260ad; pull request #2, stacked on #1): game 13 in `treadcore-sim` and `treadcore-brain`, the client's crate, and crucible's `endless` and `drops`; treadcore's own record LR 165, check-in CI-112, journal 0140. orrery `tools/report/trial/p5-the-endless-siege.toml`, `tools/montage.py` (the trace reader), `tools/report/endless.py` (this report's figures). The data: `docs/endless/data.json`. The report before it: *Taking the House*.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(endless/form/seal.html)

**TL;DR.** On crucible's endless file P5, a learner that rises at its depot when it falls, and mends there under 40% armor, took 32 pillboxes in 96 runs against 15, up to four in a run. In treadcore's game 13 a fallen tank drops a crate: eight bot matches left 18 to 29 crates each and moved 97 to 278 shells, most to the fallen tank's own side.

**Question.** Can a pillbox rise again without end and the learner go on taking them, and what happens when a fallen tank's resources lie as crates in treadcore's game?

**Summary.** Paul asked for two things, and both are built. In crucible a file may now be endless: once its stages are done, each pillbox taken stays the learner's and pays 2, half the house's 4, and the next rises at the next of the file's sites (P5 has six) with its guard beside it. The first endless trace, trial 0021, took 15 pillboxes in 96 runs and never two in a run: the learner came out of the house at 10 armor, drove at the fresh guard and fell, and a fallen learner's run ended. With the learner raised at its depot whenever it falls, and sent to mend there under 40% armor until 90%, trial 0022 took 32, up to four in a run: M0054 and M0082 took 8 each and M0079 6, while the five generations that never take the house take nothing after it. In treadcore's game 13 a tank destroyed on land leaves a crate of its shells and its squad's material, ore and oil, which any tank within 1.2 tiles takes for 60 s. Eight bot matches killed 28 to 39 tanks and left 18 to 29 crates; 10 to 31 takes a match went to the fallen tank's own side, against 1 to 9 by another, and 97 to 278 shells moved. Turning the Commander's crate detour off read +2.71 ± 1.73 over 55 seeds, inside the noise. All 24 of crucible's gauntlet files read as main's to the bit, and the sim's 76 tests, the brain's 203 and the client's 34 pass.

!html(endless/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work changed parts of this story. *Ready before the Fight*, also of 3 December, replaced the endless file's mend under 40% with READY, which sends the learner home to rearm as well as mend: on P5 the house falls in the same 15 runs, and the generations then take 68 pillboxes against 32, M0082 23 against 8. The weight `crate_reach` did not stay 10: orrery's auto mode promoted 2.5 on 3 December, its census reading +2.64 ± 1.00, while the backlog listed it as Paul's, and *Where the Tank Looks* (4 December) and the plan's D6 still ask him to confirm 2.5, keep 10, set 0, or ask for a wider census. P5 is not yet in training: the plan's D9 moves P1 to P5 into crucible's `gauntlet/` after G1.

<!-- /form:update -->

**Abstract.** Paul asked for two things. **On the maze, no end:** when a pillbox is taken, another appears somewhere else, without end, and the tank goes on taking pillboxes and collecting crates. **In treadcore's game, crates:** a tank that is killed drops what it carried. Both are built. In crucible a file may now be `endless`: once its stages are done, each pillbox taken stays the learner's and pays, and the next rises at the next of the file's sites with its guard beside it. The first endless trace showed that no run ever took a second pillbox: the learner came out of the house at 10 armor, drove at the fresh guard and fell, and a fallen learner's run ended. An endless file now raises the learner at its depot whenever it falls, and sends it to mend there under 40% armor. With that, the runs that take the house play to the end and take up to four pillboxes; the generations took 32 in 96 runs, against 15. In the game, game 13: a tank destroyed on land leaves a crate of its shells and its squad's material, ore and oil, which any tank takes in passing for a minute, and the Commander goes for one it can see. In eight bot matches 18 to 29 crates a match moved 97 to 278 shells, most of them to the fallen tank's own side. Every one of crucible's 24 gauntlet files reads as main's to the bit.

*Index Terms*: neuroevolution, open-ended tasks, respawn, loot, game rules, reward shaping.

!html(endless/films.html)

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** A little tank in a maze game learns to capture a fort called a pillbox. Before, once it took the pillbox, its game was over, so it learned nothing after that. Now, each time a pillbox is taken, a new one pops up somewhere else, with a guard beside it, again and again, without end. At first the tank still stopped after one: it came out of the fight badly hurt, drove at the new guard and was knocked out, and that was the end of its game. So now, when it is knocked out, it comes back at its home base, and when it is badly hurt it goes home to mend first. Then it took about twice as many. And in the big game, a tank that is knocked out drops a box of what it carried, for any tank driving past to pick up. (Figs. P1 and P2.)

!html(endless/form/pass1.html)

**For everyone.** Two programs changed. In crucible, where the learners train on small maps, a file may now be endless: after its stages (arm, deliver, take the house), each pillbox the learner takes stays its own and pays 2, and the next rises at the next of the file's sites with its guard beside it. The first trace, twelve generations on the map P5, took 15 pillboxes in 96 runs and never two in a run: the learner left the house at 10 armor, drove at the fresh guard and fell, and its run ended. Now a fallen learner rises at once at its depot, and under 40% armor it mends there first. The same twelve took 32. In treadcore's game 13, a tank destroyed on land leaves a crate; any tank takes from it in passing for a minute, and the Commander, the game's scripted brain, goes for one it can see. The gauntlet shows that nothing else moved. (Figs. P3 and P4.)

!html(endless/form/pass2.html)

**For the engineer.** After the stages, the k-th pillbox to rise, from k = 0, stands at site s = k mod n, where n is the file's number of sites; each take pays p = take_pay = 2, half the house's 4. The learner turns home to mend when a < 0.4 A and goes on when a ≥ 0.9 A, where a is its armor and A its full armor; fallen, it rises whole at its depot with the file's load of shells. In game 13 a crate lies at most t = 60 s, its life, and a tank within r = 1.2 tiles, its reach, takes what it has room for; the Commander detours to a crate in sight within d = crate_reach = 10 tiles. The census of crate_reach = 0 read a gain Δ = +2.71 with standard error se = 1.73, so z = Δ ÷ se ≈ 1.6, under two errors: inside the noise. (Figs. P5 and P6.)

!html(endless/form/pass3.html)

<!-- /form:passes -->

## I. What was asked

<!-- form:map1 -->

!html(endless/form/map1.html)

<!-- /form:map1 -->

Paul, 3 December, after *Taking the House*: "On the gauntlet and maze, when the pillbox is taken down, a second appears somewhere else, infinitely. And at that point, the tank should continue to try to take the pillboxes and collect crates. Also, crates need to exist in the treadcore world, as in: when a tank is killed, its resources are dropped on the map like crates."

<!-- form:s1 -->

!html(endless/form/s1.html)

<!-- /form:s1 -->

## II. Where this stands in the plan

<!-- form:map2 -->

!html(endless/form/map2.html)

<!-- /form:map2 -->

The backlog's first item is still taking the house; this extends it. A maze with one house teaches one capture, and a run that ends at the capture teaches nothing after it. An endless file keeps the lesson going: capture, the next target, the guard, the crates. Game 13 is the game's half of the same idea, and keeps the rule "crucible plays treadcore's rules" (*One Net, Two Targets*): crucible's `drops` and the game's crates leave the same thing where a tank falls.

<!-- form:s2 -->

!html(endless/form/s2.html)

<!-- /form:s2 -->

## III. The values, and why

<!-- form:map3 -->

!html(endless/form/map3.html)

<!-- /form:map3 -->

| Value | Now | Why |
|---|---|---|
| `endless` | a file switch (P5 has it) | the stages done, the run goes on to its time |
| `[[site]] offset` | up to 8 places; P5 has six round the maze | where the next pillbox rises, in turn, so every generation meets the same sequence |
| `take_pay` | 2 a take | half the house's 4: the first take is the hard one; less than two stages, so a take never pays more than the camp |
| the guard | rises with each pillbox, whole if it fell | a pillbox alone is a target; with its guard it is the siege again |
| the rise | at the learner's depot, at once, whole, the file's load of shells | the first trace ended every run at the second pillbox, the learner having fallen |
| `MEND_LOW` / `MEND_FULL` | under 40% armor, to the depot until 90% | the same trace: the learner left the house at 10 armor; treadcore's Commander goes home to mend the same way |
| `drops` | a fallen tank's shells (and the learner's ore) in a crate where it fell | Paul's crates, in crucible as in the game |
| a trace's step | 40 floats: the 22 of before, the pillboxes' places, three crates, the takes | the pillboxes now move and crates lie; orrery reads both widths |

*Table I. crucible's endless file (off unless a file names it).*

<!-- form:s3 -->

!html(endless/form/s3.html)

<!-- /form:s3 -->

<!-- form:b1 -->

!html(endless/form/b1.html)

<!-- /form:b1 -->

| Value | Now | Why |
|---|---|---|
| what a crate holds | the tank's shells, and its squad's material, ore and oil | "its resources": what it carries to use or deliver; its drones are its bay, its fuel its tank |
| the wreck | keeps nothing; a tank revived from it comes back empty | otherwise the resources would be in two places |
| who takes | any living tank of any side within `CRATE_RADIUS`, 1.2 tiles, what it has room for | a crate on the ground is anyone's, as a worker on the road is |
| how long | `CRATE_TICKS`, 60 s | a map of old crates would be clutter |
| at sea | none | the water takes a sunk tank |
| `crate_reach` | 10 tiles (range 0 to 30) | a weight, as treadcore's rule asks of an either/or: a crate in sight within it, with something the tank has room for, and no fight near, is taken before the road home; 0 never |
| `GAME_VERSION` | 13 | a rule change, so the fleet does not count game 12's reads as game 13's |

*Table II. Game 13 in treadcore.*

<!-- form:g1 -->

!html(endless/form/g1.html)

<!-- /form:g1 -->

## IV. The loop, and what the rise changed

<!-- form:map4 -->

!html(endless/form/map4.html)

<!-- /form:map4 -->

!html(endless/fig-loop.html)

*Fig. 1. The endless file: the stages, then take, the next rises, and when a tank falls, its crate lies and the learner rises at its depot, mends, and goes on.*

<!-- form:s4 -->

!html(endless/form/s4.html)

<!-- /form:s4 -->

!html(endless/fig-takes.html)

*Fig. 2. Each generation's pillboxes taken in its 8 runs of 300 s on P5: before the rise (hollow, trial 0021), and with it (filled, 0022).*

Before the rise, a run's takes stopped at the house: 15 in 96 runs, never two in a run. With the rise and the mend, M0054 and M0082 took 8 each, M0079 6, and 32 in all, up to four in a run. The generations that never take the house (M0020, M0031, M0043, M0080, M0081) take nothing after it either: the endless loop begins only where the stages end.

<!-- form:g2 -->

!html(endless/form/g2.html)

<!-- /form:g2 -->

<!-- form:b2 -->

!html(endless/form/b2.html)

<!-- /form:b2 -->

![The endless siege at 4x: the house the learner's, the next pillbox risen at a site to the east with its guard, crates where tanks fell](endless/still-endless.png)

*Fig. 3. P5, from the trial film (output/treadcore-trial-0022.mp4).*

## V. Crates in the game

<!-- form:map5 -->

!html(endless/form/map5.html)

<!-- /form:map5 -->

!html(endless/fig-crates.html)

*Fig. 4. Eight matches of naval, sixteen bots in three teams, three respawns, eight minutes (treadcore-brain's `crate_count`): crates dropped, takes by the fallen tank's own side and by another, and the shells moved.*

<!-- form:s5 -->

!html(endless/form/s5.html)

<!-- /form:s5 -->

A match kills 28 to 39 tanks and leaves 18 to 29 crates (a tank with nothing aboard leaves none). Most crates go to the fallen tank's own side, 10 to 31 takes a match against 1 to 9 by another side. The likely reason is the revive: an ally drives onto the wreck to mend it and stands on its crate, so the rescuer leaves full and the rescued tank comes back empty and drives home. Paul has decided that this is the rule: first to the wreck gets it. Whether `crate_reach` helps was the census's question, with `crate_reach = 0` as its control (run r0365: 55 seeds, 900 s, every map, three respawns, on whitewolf). Turning the detour off scored +2.71 ± 1.73 over the default of 10, inside the noise. So the census shows no gain from `crate_reach`. Six maps read outside the noise, five of them for 0 (europe +14.0, fortressislesx +14.2, fortressisles2 +10.5, proving +9.4, generated +4.5) and atlantic for 10 (−9.4), but each over only three or four seeds. The weight stays 10, because only Paul changes it (see VII).

<!-- form:g3 -->

!html(endless/form/g3.html)

<!-- /form:g3 -->

## VI. What the gauntlet says

<!-- form:map6 -->

!html(endless/form/map6.html)

<!-- /form:map6 -->

crucible's 24 gauntlet files name none of the new switches, and the gauntlet A/B (main's crucible against the branch's, 256 runs a file, calber) read them all the same as main to the bit, before the rise and after it. P4, which names none of them either, reads as trial 0018 run for run. treadcore's workspace passes: the sim's 76 tests (two new), the brain's 203 (one new, and `crate_count` ignored), the client's 34.

<!-- form:s6 -->

!html(endless/form/s6.html)

<!-- /form:s6 -->

## VII. Paul's to decide

<!-- form:map7 -->

!html(endless/form/map7.html)

<!-- /form:map7 -->

1. ~~**Merge treadcore PR #1, then PR #2.**~~ **Done, 3 December** (Paul: "Do it. Merge. In order."): #1 as 9c9cf9a, #2 as 42ba12d; treadcore main is game 13. The planner replayed the CPU line's promotion onto it (ba13ccf); the nine game-12 weights jobs still queued went to `stopped/`; the census `crate_reach = 0` against the defaults is r0365 (55 seeds × 3, 900 s, every map, read only); the families read `defaults@ba13ccf` at the planner's next top-up. Version brain-2 saw b217fff on main and began draining the GPU islands at 14:01. It finished at 16:02: M0083 stood as the old home's last generation, and the three islands built the NEAR home at 42ba12d, held all 24 gauntlet files at their floors (mean shares 0.823 to 0.844), and train in it again.
2. **P5 into training.** An endless file teaches the islands the loop. It goes in crucible's `gauntlet/` as a training task now that brain-2 is running.
4. **`crate_reach`.** The census (r0365) shows no gain from the detour at 10. Turning it off read +2.71 ± 1.73 over 55 seeds, inside the noise, and leaning toward 0. You can keep 10, set it to 0, or ask for a wider census (more seeds on the six maps that read outside the noise, or 20 against 10).
3. ~~**The revive's price.**~~ **Decided, 3 December** (Paul: "First to the wreck gets it."): as built, the first tank to reach the wreck takes its crate, the reviver too, and the revived tank comes back with nothing. Recorded in treadcore's LR 165 and CI-112 (pull request #3, documentation only).

<!-- form:s7 -->

!html(endless/form/s7.html)

<!-- /form:s7 -->

<!-- form:data -->

## Test Data and Simulations

Two kinds of run were measured. On orrery's map P5, the endless siege, the same twelve generations played 8 runs of 300 s each: trial 0021 before the rise, when a fallen learner's run ended, and trial 0022 with the rise and the mend; each run's takes were read from its trace. In treadcore, treadcore-brain's crate_count played eight bot matches of naval, sixteen bots in three teams, three respawns, eight minutes each, and counted the tanks killed, the crates dropped, the takes by the fallen tank's own side and by another, and the shells moved. The census r0365 read crate_reach = 0 against the default of 10 over 55 seeds of 900 s on every map, on whitewolf; the gauntlet A/B ran main's crucible against the branch's on all 24 files, 256 runs a file, on calber.

| What was measured | Read | Over |
|---|---|---|
| Pillboxes taken on P5 before the rise (trial 0021) | 15, never two in a run | 96 runs of 300 s |
| Pillboxes taken on P5 with the rise and the mend (trial 0022) | 32, up to four in a run | 96 runs of 300 s |
| The most by one generation, with the rise | M0054 and M0082 8 each, M0079 6 | 8 runs each |
| Tanks killed and crates left, a match | 28 to 39 killed; 18 to 29 crates | 8 bot matches |
| Takes a match, by side | 10 to 31 by the fallen tank's own side; 1 to 9 by another | 8 bot matches |
| Shells moved by crates, a match | 97 to 278 | 8 bot matches |
| crate_reach = 0 against 10, census r0365 | +2.71 ± 1.73, inside the noise | 55 seeds of 900 s |
| crucible's gauntlet, main against the branch | 24 of 24 files the same to the bit | 256 runs a file |

!html(endless/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the measured takes of trial 0022, the numbers Fig. 2 draws, for the seven generations that take the house, with trial 0021's count in each note; the five that never take the house take none in either trial. Fig. T2 is a replay of the shells moved in the eight matches of Fig. 4. No model was run forward for this report.

<!-- /form:data -->

## References

[1] orrery, *Taking the House*, lab report, 3 December 2026.

[2] treadcore, LR 165, CI-112, journal 0140; pull requests #1 and #2, 3 December 2026.

[3] K. O. Stanley, J. Lehman, and L. Soros, "Open-endedness: the last grand challenge you've never heard of," *O'Reilly Radar*, 2017.

[4] A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: theory and application to reward shaping," *Proc. ICML*, pp. 278–287, 1999.
