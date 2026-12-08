# Ready before the Fight: the Empty Gun's House Taken

*Paul Richeson · Lab Report — IEEE Format · 3 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair, on the Mac (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: treadcore branch `crucible-ready` (13e1f07 and 1649cb9; pull request #4, stacked on #3): crucible's `READY`, and `OneNetBrain::ready_goal` in `treadcore-brain`; treadcore's own record LR 166, check-in CI-113, journal 0141, roadmap 106. orrery `tools/report/gen_trial.py` (the trials, and `--home` for a home other than the planner's), `tools/report/ready.py` (this report's numbers and figures). The data: `docs/ready/data.json`. The reports before it: *Taking the House*, *The Endless Siege*.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(ready/form/seal.html)

**TL;DR.** On P3, the empty gun, no generation took the house: each left its delivery with 40 armor and fell to the castle's first shell of 45. With READY, which sends the learner home to mend and rearm before a standing pillbox but never from a fight, eleven of twelve generations take it, in 80 runs of 96.

**Question.** Why did no generation take the empty gun's house, and can a rule that sends the learner home to get ready first take it?

**Summary.** On orrery's trial map P3, the empty gun, every one of the GPU maze home's twelve generations armed, fetched the refugees and delivered its ore, and none took the house. Trial 0018's trace of 96 runs showed why: every run delivered its ore 2.6 to 3 tiles from its depot, too far to mend; 87 left with 40 armor, and the castle, whose shell does 45, fired first; raised by the file's last chance with no shells, the learner fired an empty gun, and the castle was hurt in only 14 runs. crucible's READY now sends a learner going for a standing pillbox home to its depot when the guard's one shell would end it or it has 4 shells or fewer, until it has 90% of its armor and a full gun of 24, and never from a fight. Two earlier forms failed: home whenever low took P4's house in no run, against 15; never from a fight took it in 12, three learners going home from rubble. As built, P3's house falls in 80 runs of 96 by eleven of twelve generations, P4's in the same 15 runs, and P5's endless pillboxes 68 times against 32. All 24 gauntlet files read as main's to the bit. On the way, the islands' training was found to have slowed about fourfold since the crucible-pac merge, most of it the hull's route, CLEARANCE; treadcore pull request #5 cut a generation's time by 44%, with every answer the same.

!html(ready/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work changed parts of this story. treadcore's pull requests #3, #4 and #5 were merged on the morning of 4 December (main at f45bf75). Each segment then still shipped the live crucible source, so READY and the route's speedup reached the islands that morning without the version change of Section X; later that day, on Paul's decision D3, brain-3 was made the pin of the islands' crucible source, so a change on main now reaches them only by a version change: see *Where the Tank Looks*, 4 December 2026. The route's cost is not all gone: the plan's RT1 (`docs/plan.md`) records a generation on whitewolf at 90.5 s against 49.6 s without CLEARANCE, and a best-first route that answered the same was dropped as 14% slower on the card. P1 to P5 are not yet in training: the plan's D9 moves them into crucible's `gauntlet/` after G1, Paul's decision on the ATTEND trial. The backlog cited in Section I, `docs/prompt-backlog.md`, was folded into `docs/plan.md` on 4 December and removed.

<!-- /form:update -->

**Abstract.** On orrery's P3, the empty gun, every generation of the GPU's maze home armed at its depot, fetched the refugees and delivered its ore, and none took the house. A trace of every run from the delivery to the end showed why. The learner left the delivery with 40 armor, and the castle's first shell, 45, ended it before it fired. Its last chance rose with the file's load, which is no shells, and drove back to the gate with an empty gun. treadcore's Commander already goes home when it is low; crucible's rules did not. crucible's `READY` now sends the learner going for a standing pillbox home to its depot first, when the living guard's one shell would end it or it has 4 shells or fewer, until it has 90% of its armor and a full gun. It goes out of a fight, never from one. Two earlier forms failed, and the traces said why. As built, P3's house is taken in 80 runs of 96 by eleven of twelve generations, P4's in the same 15 runs as before, and P5's endless pillboxes 68 times against 32. Every gauntlet file reads as main's to the bit. On the way, the islands' training was found to have slowed fourfold since this morning's crucible-pac merge, most of it the hull's route.

*Index Terms*: neuroevolution, hybrid control, resupply, attrition, reward shaping.

!html(ready/films.html)

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** A little tank plays a game inside a computer. Its job is to carry ore home, then take a small fort, the house, which a big tank, the castle, guards. Every time, the little tank brought the ore home and drove straight at the castle, already hurt. The castle fired first and knocked it out. It came back with no shots at all, and the castle knocked it out again. Real players go home to fix their tank and fill their gun before a fight. So the game's rules learned the same habit: when the tank is badly hurt or nearly out of shots, and nobody is fighting it, go home first and get ready. Never run away in the middle of a fight. Now the little tank takes the house in almost every game. (Figs. P1 and P2.)

!html(ready/form/pass1.html)

**For everyone.** crucible is the GPU program in which the tank nets learn by playing trial maps; hand-written rules and a net share the driving. On P3, the empty gun, the learner arms at its depot, fetches the refugees and delivers its ore, then must take the house, guarded by the castle, a tank whose shell does 45. A trace of all 96 runs, twelve generations of 8, showed why none did: each delivered too far from its depot to mend, left with 40 armor, and fell to the castle's first shell; risen with no shells, it fired an empty gun. READY is a new rule: a learner going for a standing pillbox, out of a fight, that one shell would end or that has 4 shells or fewer goes home first, until it has 90% of its armor and a full gun. With it, the house falls in 80 runs of 96, and the 24 gauntlet files read as before. (Figs. P3 and P4.)

!html(ready/form/pass2.html)

**For the engineer.** READY is asked every step of 0.1 s, in crucible and in treadcore's game. The route turns home when P and D and not F, and either a ≤ d or s ≤ 4, where P says the learner is going for a standing pillbox, D that the file gives it a depot, F that it is in a fight, a is its armor, s its shells, and d = 45, the guard's one shell. It is ready when a ≥ 0.9 × A and s = 24, where A is its full armor. Only the route's goal moves; progress is measured to the pillbox. On P3, a = 40 after the delivery, so a ≤ d: one shell ended it. The cost is r = t₁ ÷ t₀, where t₁ is a generation's play time with CLEARANCE and t₀ without: 90.8 / 31.7 ≈ 2.9. Pull request #5 took 1 − 108.1 / 194.3 ≈ 0.44 of a generation's time off. (Figs. P5 and P6.)

!html(ready/form/pass3.html)

<!-- /form:passes -->

## I. What was asked

<!-- form:map1 -->

!html(ready/form/map1.html)

<!-- /form:map1 -->

The backlog's first item (`docs/prompt-backlog.md`): the empty gun's fourth stage, the house that no generation takes. Paul, 3 December, read the plan for it ("Say go and I'll start on P3") and answered: "OK. Right, it seems they are computing." The order of work is the one the house set: read a trace first, then a change behind a switch, the trial, and the 24-file gauntlet against main.

<!-- form:s1 -->

!html(ready/form/s1.html)

<!-- /form:s1 -->

## II. Where this stands in the plan

<!-- form:map2 -->

!html(ready/form/map2.html)

<!-- /form:map2 -->

*Taking the House* gave the learner the means: crates of shells, pay for each shell, the smelter, the guard first, and the gate's watchdog. On P4, the siege, seven generations took the house. On P3 every generation reached its fourth stage, the house, and stopped. This report is that fourth stage. It is the last piece the trial maps need before Paul decides whether P1 to P5 go into training.

<!-- form:s2 -->

!html(ready/form/s2.html)

<!-- /form:s2 -->

## III. Why no generation took the house

<!-- form:map3 -->

!html(ready/form/map3.html)

<!-- /form:map3 -->

!html(ready/fig-lives.html)

*Fig. 1. M0082's run 0 on P3, from 5 s before its delivery to its end: its armor (blue, broken where it fell and rose at its depot) and the castle's (orange, dashed). Above, READY off (trial 0023); below, as built (trial 0028).*

<!-- form:s3 -->

!html(ready/form/s3.html)

<!-- /form:s3 -->

Trial 0018 traced twelve generations, M0020 to M0083, 8 runs each. Every run delivered its eighth ore at the learner's depot between 71 and 167 s. Every one did so from 2.6 to 3 tiles away: inside the smelter's 3, outside the depot's 2. So no run mended there. It left with 40 armor in 87 runs of 96 (25 or 10 in the rest) and 14 to 24 shells, and the rules' errand drove it for the house. At the gate the castle, a tank whose shell does 45, fired first, and the learner fell, mostly without hurting it. The file's last chance raised it where the stage began, with the file's load of shells, which for P3 is none. The errand went for the house all the same. It parked at the gate's east corner, within the gun's reach of the pillbox and outside its ring, and fired an empty gun until the castle shot it dead. In 96 runs the castle was hurt in 14, never more than once.

<!-- form:g1 -->

!html(ready/form/g1.html)

<!-- /form:g1 -->

## IV. The rule, the values, and why

<!-- form:map4 -->

!html(ready/form/map4.html)

<!-- /form:map4 -->

!html(ready/fig-rule.html)

*Fig. 2. The rule each step of 0.1 s, in crucible's `decide` and in `OneNetBrain::ready_goal`.*

<!-- form:s4 -->

!html(ready/form/s4.html)

<!-- /form:s4 -->

| Value | Now | Why |
|---|---|---|
| `READY` | on; `R_READY=0` as before | a switch, so the old crucible is one flag away, and the gauntlet proves it is untouched |
| when | going for a pillbox that stands: a `take` or `destroy` stage, or an endless file's next one; and the file gives the learner a depot | a felled pillbox is taken by driving onto it, which needs no shells (Section V) |
| armor | at or under `DAMAGE`, 45, while the guard lives | the guard's one shell; a pillbox's is 15 and does not end a tank. The Commander's `LOW_ARMOR` is 35, under one shell |
| shells | at or under 4 (`READY_SHELLS`) | treadcore's Commander's `LOW_SHELLS`; a risen learner on P3 had none |
| ready | 90% of its armor (while the guard lives) and a full gun, 24 | the endless mend's `MEND_FULL`; the Commander's full gun |
| in a fight | the guard alive, in the gun's reach, seen, in a clear line: stay | where `GUARD_FIRST` fights it; Section V |
| what goes home | the route only; a run's progress is still measured to the pillbox | the shaping pays the way to the goal, not to the depot |
| endless files | READY replaces the mend under 40% | one rule for going home ready |

*Table I. crucible's `READY`. In treadcore's game the Commander already goes home this way (`needs_home`). `OneNetBrain`, which plays a crucible net in the game, now does the same before a pillbox.*

<!-- form:g2 -->

!html(ready/form/g2.html)

<!-- /form:g2 -->

## V. Two forms that failed

<!-- form:map5 -->

!html(ready/form/map5.html)

<!-- /form:map5 -->

!html(ready/fig-forms.html)

*Fig. 3. The three trial maps under each form of the rule: twelve generations, 8 runs each, the same seed.*

<!-- form:s5 -->

!html(ready/form/s5.html)

<!-- /form:s5 -->

**Home whenever low** (trial 0024). On P3 the learner now went home after the delivery, but the house still fell in no run. On P4 it fell in none, against 15. The P4 trace: the learner reached the castle at 85 armor, having taken a road tower's shot, and took the castle's first shell. That left it at 40, so it turned for home before it fired back. Every trip ended the same way, and the castle stood at 100. In the runs traced that took the house without READY, the first life had traded the castle down and the second had finished it. Turning home at the first hit threw that away.

<!-- form:g3 -->

!html(ready/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(ready/form/b1.html)

<!-- /form:b1 -->

**Never from a fight** (trial 0027). The learner now stays in a fight it is in. P3's house fell in 80 runs. P4's fell in 12, and the three runs lost were all one ending. The learner felled the castle and then the house's pillbox, was left with 4 shells, and READY sent it home before it drove the last tiles onto the rubble to take it. With 10 armor, it fell on the way. A pillbox felled is not a fight, so the rule now asks that the pillbox stand.

<!-- form:g4 -->

!html(ready/form/g4.html)

<!-- /form:g4 -->

## VI. What it changed

<!-- form:map6 -->

!html(ready/form/map6.html)

<!-- /form:map6 -->

!html(ready/fig-gens.html)

*Fig. 4. Each generation's runs of 8 that took P3's house: READY off (trial 0023) and as built (trial 0028).*

<!-- form:s6 -->

!html(ready/form/s6.html)

<!-- /form:s6 -->

On P3, eleven generations take the house, seven or eight runs of eight but M0020 (three). The twelfth, M0054, delivers its ore at 138 s and is rearming for its second trip when the 180 s end. The house falls a life at a time, as Fig. 1 shows for M0082:
1. Home after the delivery: by 85 s it has 76 armor and 24 shells.
2. At the gate it and the castle trade shells down to 10 armor each, and it falls.
3. It rises with no shells, rearms at its depot by 135 s, and returns.
4. The castle, which has no depot and does not mend, falls to one shell at 151 s.
5. The pillbox follows, and the house is taken at 163 s.

<!-- form:g5 -->

!html(ready/form/g5.html)

<!-- /form:g5 -->

<!-- form:b2 -->

!html(ready/form/b2.html)

<!-- /form:b2 -->

On P4 the house falls in the same 15 runs, stage for stage; one run is a second sooner. On P5, the endless siege, the house falls in the same 15 runs, and the generations then take 68 pillboxes against 32. M0082 takes 23 against 8, because the endless learner now rearms as well as mends. With `R_READY=0` every trial replays the one before it run for run: 0023 is 0018, and 0025 is 0022.

<!-- form:g6 -->

!html(ready/form/g6.html)

<!-- /form:g6 -->

## VII. What the gauntlet says

<!-- form:map7 -->

!html(ready/form/map7.html)

<!-- /form:map7 -->

None of crucible's 24 gauntlet files gives the learner a depot, so READY cannot act in any of them. The A/B of main's crucible against the branch's (M0083, 256 runs a file, calber) read every file the same to the bit, mean share 0.843 both, for the first form and as built. treadcore's workspace passes: the brain's 204 tests (one new: `a_maze_net_short_of_armour_or_shells_goes_home_before_a_pillbox`), the sim's 76 and the client's 34.

<!-- form:s7 -->

!html(ready/form/s7.html)

<!-- /form:s7 -->

<!-- form:b3 -->

!html(ready/form/b3.html)

<!-- /form:b3 -->

The GPU islands have trained in the NEAR home since version brain-2 (16:02), and it has no generations of its own yet. So every trial here used the maze home's twelve with `gen_trial.py --home crucible-world-hybrid-forest-nav`, the build trial 0018 used.

<!-- form:g7 -->

!html(ready/form/g7.html)

<!-- /form:g7 -->

## VIII. A cost found on the way

<!-- form:map8 -->

!html(ready/form/map8.html)

<!-- /form:map8 -->

The islands' first segments in the NEAR home ran 80 minutes and more, against 29 to 46 before. Each island's own log (`gens.tsv`) gives the play time of every generation. On calber it was 14.1 to 14.8 s in segments 4300 to 4315, then 79.7 s in segment 4316 and 55 to 85 s in 4322. The jump came at 11:40, on all three islands at once and four hours before brain-2. That was the first segment to receive the crucible source of the crucible-pac merge (185,339 bytes, against 155,081). To divide the cost, one generation of the islands' own run was played on calber's card, beside its training segment:
- the maze home's population from its `island.state`;
- its ladder, its 24 tasks, `--eps 256`;
- nothing saved.

<!-- form:s8 -->

!html(ready/form/s8.html)

<!-- /form:s8 -->

| Build | Play, s |
|---|---|
| before crucible-pac (ab615a8), the islands' build until 11:40 | 30.9 |
| main (42ba12d), `R_CLEARANCE=0` | 31.7 |
| main, `CLEARANCE` on: the islands' build 11:40 to 15:48 | 90.8 |
| main, `CLEARANCE` on, `NEAR`: the islands' build since 16:02 | 118.9 |

*Table II. One generation's play time, calber, shared with the island's own segment (so slower than alone; the ratios are the measure).*

The hull's route, `CLEARANCE`, triples a generation's cost. It asks `hull_clear` along the field's path and over the cells in sight every third step. NEAR adds about a third more, mostly a second `route_from` for the bend. The ammo work and game 13 cost nothing measurable (main without CLEARANCE plays as the old build). *Halfway to One Net* measured what CLEARANCE bought: 69 s of 120 pressed on walls on the pac-maze fell to 7.7. It did not measure what it costs: the islands have trained at about a quarter of the rate since 11:40.

<!-- form:g8 -->

!html(ready/form/g8.html)

<!-- /form:g8 -->

<!-- form:b4 -->

!html(ready/form/b4.html)

<!-- /form:b4 -->

**Fixed, the same night** (Paul: "Yes, continue. Fix the speed"; treadcore pull request #5, LR 167). A counting build showed where the time went: 694 million hull tests a generation, 20.9 billion samples, each sample checked against every obstacle on the map. Now:
- the hull's test asks each wall, pillar and grove only along its own stretch of the line, and the arena's edge at the ends;
- the arcs and whiskers ask only what is in their reach;
- NEAR's bend is worked out again only when it can have changed.

<!-- form:g9 -->

!html(ready/form/g9.html)

<!-- /form:g9 -->

Every answer is main's byte for byte: the 24 gauntlet files, and the pac-maze's and fast lap's traces. One generation of the islands' own run takes 44% less time (boburner 194.3 s to 108.1 s, whitewolf 160.3 s to 90.5 s). A route kept between readings went further, to 81.3 s, but slowed the tanks through the pac-maze's turns (fitness 1.51 to 0.90) and was dropped.

<!-- form:g10 -->

!html(ready/form/g10.html)

<!-- /form:g10 -->

## IX. What went where

<!-- form:map9 -->

!html(ready/form/map9.html)

<!-- /form:map9 -->

**treadcore**: branch `crucible-ready`, 13e1f07 (READY) and 1649cb9 (the route's cost, in LR 166), in pull request #4, stacked on #3 (the crate's decision and the census, documentation only). It is Paul's to merge, #3 first.

<!-- form:s9 -->

!html(ready/form/s9.html)

<!-- /form:s9 -->

**orrery**: `tools/report/gen_trial.py` (`--home`), `tools/report/ready.py`, this report with its figures and films.

<!-- form:g11 -->

!html(ready/form/g11.html)

<!-- /form:g11 -->

## X. Paul's to decide

<!-- form:map10 -->

!html(ready/form/map10.html)

<!-- /form:map10 -->

1. **Merge treadcore PR #3, then PR #4.** Once #4 is on main, a version change (`crucible version begin brain-3 pull need=13e1f07`) carries READY to the islands the way brain-2 carried the NEAR home. It is not begun.
2. **P1 to P5 into training.** With READY every trial map can be finished: P3 and P4 end in the house, and P5 goes on. They teach the islands only once they are in crucible's `gauntlet/`.
3. **The castle that does not mend.** The house falls by attrition because the trial maps' castle has no depot. A guard that mends would need more than READY: two tanks, or a learner that outshoots it.
4. **The route's cost** (Section VIII): fixed in pull request #5, the same answers in 44% less time; merge #3, #4, #5 in order, then the islands' checkout is pulled. The three ways it was weighed:
   - keep it, at a quarter of the generations;
   - make it cheaper, recommended: work the hull's route out again only when the tank has moved to another cell or reached its waypoint, and the bend only when the waypoint changes. That is a crucible change behind a switch, read on the gauntlet and the pac-maze's walls against main;
   - train with `R_CLEARANCE=0` and play with it on, which would teach the nets a route they will not drive.

<!-- form:s10 -->

!html(ready/form/s10.html)

<!-- /form:s10 -->

<!-- form:data -->

## Test Data and Simulations

The trials ran in orrery's gen_trial.py on the GPU maze home's twelve generations, M0020 to M0083, 8 runs each, the same seed, with --home naming the build trial 0018 used. Each form of the rule was its own trial on P3, the empty gun, and P4, the siege: READY off (trial 0023), home whenever low (0024), never from a fight (0027), and as built (0028); on P5, the endless siege, a run also counts the pillboxes taken after the house. Trial 0018 traced every run from the delivery to its end. The A/B of main's crucible against the branch's played M0083, 256 runs a file, on calber, on all 24 gauntlet files. The route's cost was measured as one generation of the islands' own run played on calber's card beside its training segment (so the ratios are the measure), and pull request #5 as one generation on boburner and on whitewolf.

| Measure | Before | As built |
|---|---|---|
| P3's house taken, runs of 96 (READY off, trial 0023; as built, 0028) | 0 | 80 |
| P3, generations that take the house | 0 of 12 | 11 of 12 |
| P4's house taken, runs of 96 | 15 | 15 |
| P5's pillboxes taken after the house | 32 | 68 |
| M0082's pillboxes on P5 | 8 | 23 |
| Gauntlet, mean share (M0083, 256 runs a file) | 0.843 | 0.843 |
| One generation, boburner, before and after pull request #5 | 194.3 s | 108.1 s |

!html(ready/form/data.html)

The trials are themselves simulations: crucible plays each map on the GPU, 8 runs for each of twelve generations on one seed. Neither chart is a new run. Fig. T1 is a replay of the trials' counts in Sections V and VI (Fig. 3), and Fig. T2 a replay of the measured play times in Table II. The report's computed figures are ratios of those times: CLEARANCE's 90.8 / 31.7 ≈ 2.9, NEAR's 118.9 / 90.8 ≈ 1.3, and pull request #5's 1 − 108.1 / 194.3 ≈ 0.44.

<!-- /form:data -->

## References

[1] orrery, *Taking the House*, lab report, 3 December 2026.

[2] orrery, *The Endless Siege*, lab report, 3 December 2026.

[3] treadcore, LR 166, CI-113, journal 0141; pull request #4, 3 December 2026.

[4] A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: theory and application to reward shaping," *Proc. ICML*, pp. 278–287, 1999.
