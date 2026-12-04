# The Endless Siege: Pillboxes That Rise Again, a Learner That Rises Too, and Crates in the Game

*Paul Richeson · Lab Report — IEEE Format · 3 December 2026*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: treadcore branch `crates-endless` (d8260ad; pull request #2, stacked on #1): game 13 in `treadcore-sim` and `treadcore-brain`, the client's crate, and crucible's `endless` and `drops`; treadcore's own record LR 165, check-in CI-112, journal 0140. orrery `tools/report/trial/p5-the-endless-siege.toml`, `tools/montage.py` (the trace reader), `tools/report/endless.py` (this report's figures). The data: `docs/endless/data.json`. The report before it: *Taking the House*.

## Abstract

Paul asked for two things. **On the maze, no end:** when a pillbox is taken, another appears somewhere else, without end, and the tank goes on taking pillboxes and collecting crates. **In treadcore's game, crates:** a tank that is killed drops what it carried. Both are built. In crucible a file may now be `endless`: once its stages are done, each pillbox taken stays the learner's and pays, and the next rises at the next of the file's sites with its guard beside it. The first endless trace showed that no run ever took a second pillbox: the learner came out of the house at 10 armour, drove at the fresh guard and fell, and a fallen learner's run ended. An endless file now raises the learner at its depot whenever it falls, and sends it to mend there under 40% armour. With that, the runs that take the house play to the end and take up to four pillboxes; the generations took 32 in 96 runs, against 15. In the game, game 13: a tank destroyed on land leaves a crate of its shells and its squad's material, ore and oil, which any tank takes in passing for a minute, and the Commander goes for one it can see. In eight bot matches 18 to 29 crates a match moved 97 to 278 shells, most of them to the fallen tank's own side. Every one of crucible's 24 gauntlet files reads as main's to the bit.

*Index Terms*: neuroevolution, open-ended tasks, respawn, loot, game rules, reward shaping.

!html(endless/films.html)

## I. What was asked

Paul, 3 December, after *Taking the House*: "on the gaunlet and maze, when the pillbox is taken down, a second appears somewhere else. infinatly. and at the point, the tank should continue to try to take the pillboxes and colelct crates. also crates need to exsit in thetreadcore world. as in. when a tank is killed. its resources are dropped on the map like crates."

## II. Where this stands in the plan

The backlog's first item is still taking the house; this extends it. A maze with one house teaches one capture, and a run that ends at the capture teaches nothing after it. An endless file keeps the lesson going: capture, the next target, the guard, the crates. Game 13 is the game's half of the same idea, and keeps the rule "crucible plays treadcore's rules" (*One Net, Two Targets*): crucible's `drops` and the game's crates leave the same thing where a tank falls.

## III. The values, and why

| Value | Now | Why |
|---|---|---|
| `endless` | a file switch (P5 has it) | the stages done, the run goes on to its time |
| `[[site]] offset` | up to 8 places; P5 has six round the maze | where the next pillbox rises, in turn, so every generation meets the same sequence |
| `take_pay` | 2 a take | half the house's 4: the first take is the hard one; less than two stages, so a take never pays more than the camp |
| the guard | rises with each pillbox, whole if it fell | a pillbox alone is a target; with its guard it is the siege again |
| the rise | at the learner's depot, at once, whole, the file's load of shells | the first trace ended every run at the second pillbox, the learner having fallen |
| `MEND_LOW` / `MEND_FULL` | under 40% armour, to the depot until 90% | the same trace: the learner left the house at 10 armour; treadcore's Commander goes home to mend the same way |
| `drops` | a fallen tank's shells (and the learner's ore) in a crate where it fell | Paul's crates, in crucible as in the game |
| a trace's step | 40 floats: the 22 of before, the pillboxes' places, three crates, the takes | the pillboxes now move and crates lie; orrery reads both widths |

*Table I. crucible's endless file (off unless a file names it).*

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

## IV. The loop, and what the rise changed

!html(endless/fig-loop.html)

*Fig. 1. The endless file: the stages, then take, the next rises, and when a tank falls, its crate lies and the learner rises at its depot, mends, and goes on.*

!html(endless/fig-takes.html)

*Fig. 2. Each generation's pillboxes taken in its 8 runs of 300 s on P5: before the rise (hollow, trial 0021), and with it (filled, 0022).*

Before the rise, a run's takes stopped at the house: 15 in 96 runs, never two in a run. With the rise and the mend, M0054 and M0082 took 8 each, M0079 6, and 32 in all, up to four in a run. The generations that never take the house (M0020, M0031, M0043, M0080, M0081) take nothing after it either: the endless loop begins only where the stages end.

![The endless siege at 4x: the house the learner's, the next pillbox risen at a site to the east with its guard, crates where tanks fell](endless/still-endless.png)

*Fig. 3. P5, from the trial film (output/treadcore-trial-0022.mp4).*

## V. Crates in the game

!html(endless/fig-crates.html)

*Fig. 4. Eight matches of naval, sixteen bots in three teams, three respawns, eight minutes (treadcore-brain's `crate_count`): crates dropped, takes by the fallen tank's own side and by another, and the shells moved.*

A match kills 28 to 39 tanks and leaves 18 to 29 crates (a tank with nothing aboard leaves none). Most crates go to the fallen tank's own side, 10 to 31 takes a match against 1 to 9 by another side. The likely reason is the revive: an ally drives onto the wreck to mend it and stands on its crate, so the rescuer leaves full and the rescued tank comes back empty and drives home. Paul has decided that this is the rule: first to the wreck gets it. Whether `crate_reach` helps was the census's question, with `crate_reach = 0` as its control (run r0365: 55 seeds, 900 s, every map, three respawns, on whitewolf). Turning the detour off scored +2.71 ± 1.73 over the default of 10, inside the noise. So the census shows no gain from `crate_reach`. Six maps read outside the noise, five of them for 0 (europe +14.0, fortressislesx +14.2, fortressisles2 +10.5, proving +9.4, generated +4.5) and atlantic for 10 (−9.4), but each over only three or four seeds. The weight stays 10, because only Paul changes it (see VII).

## VI. What the gauntlet says

crucible's 24 gauntlet files name none of the new switches, and the gauntlet A/B (main's crucible against the branch's, 256 runs a file, calber) read them all the same as main to the bit, before the rise and after it. P4, which names none of them either, reads as trial 0018 run for run. treadcore's workspace passes: the sim's 76 tests (two new), the brain's 203 (one new, and `crate_count` ignored), the client's 34.

## VII. Paul's to decide

1. ~~**Merge treadcore PR #1, then PR #2.**~~ **Done, 3 December** (Paul: "do it. merge. in order."): #1 as 9c9cf9a, #2 as 42ba12d; treadcore main is game 13. The planner replayed the CPU line's promotion onto it (ba13ccf); the nine game-12 weights jobs still queued went to `stopped/`; the census `crate_reach = 0` against the defaults is r0365 (55 seeds × 3, 900 s, every map, read only); the families read `defaults@ba13ccf` at the planner's next top-up. Version brain-2 saw b217fff on main and began draining the GPU islands at 14:01. It finished at 16:02: M0083 stood as the old home's last generation, and the three islands built the NEAR home at 42ba12d, held all 24 gauntlet files at their floors (mean shares 0.823 to 0.844), and train in it again.
2. **P5 into training.** An endless file teaches the islands the loop. It goes in crucible's `gauntlet/` as a training task now that brain-2 is running.
4. **`crate_reach`.** The census (r0365) shows no gain from the detour at 10. Turning it off read +2.71 ± 1.73 over 55 seeds, inside the noise, and leaning toward 0. You can keep 10, set it to 0, or ask for a wider census (more seeds on the six maps that read outside the noise, or 20 against 10).
3. ~~**The revive's price.**~~ **Decided, 3 December** (Paul: "first to the wreck gets it."): as built, the first tank to reach the wreck takes its crate, the reviver too, and the revived tank comes back with nothing. Recorded in treadcore's LR 165 and CI-112 (pull request #3, documentation only).

## References

[1] orrery, *Taking the House*, lab report, 3 December 2026.

[2] treadcore, LR 165, CI-112, journal 0140; pull requests #1 and #2, 3 December 2026.

[3] K. O. Stanley, J. Lehman, and L. Soros, "Open-endedness: the last grand challenge you've never heard of," *O'Reilly Radar*, 2017.

[4] A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: theory and application to reward shaping," *Proc. ICML*, pp. 278–287, 1999.
