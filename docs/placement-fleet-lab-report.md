# Read for Another Session: Fifteen Placement Reads, Two Fits Caught Out, and a Default the Games Seldom Reach

*Paul Richeson · Lab Report — IEEE Format · 2 December 2026*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac, answering a Claude Code session on athabasca. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/report/placement_fleet.py` (every number and figure here, from the grove queue and treadcore's git), `tools/fleet-queue.py` (`new placement`, `new census`, `plan-now`), `tools/plans/treadcore.py` (`harness_run`, `census_run`, `census_job`, `adopt_runs`, `sha`); treadcore `scripts/fit-siting.py`, `scripts/census.sh`, `scripts/suggest.py`. The data: `docs/placement-fleet/data.json`, read at 21:47 on 2 December. treadcore's own reports on the same work: CI-107, *The Placement Planner and Its Oracle* (LR 160) [1], and LR 161, *The castle's road pillboxes by the planner* [2].

## Abstract

Tonight a treadcore session on athabasca tuned a planner that sites pillboxes (D4a) and switched it on for the castle's road (D4b). It had no fleet of its own. Every measurement went through this Mac: a message asking for a read, a run on the grove queue, the tables sent back. That made fifteen `placement` reads on five commits, two fits of the planner's weights on each commit's tables, and two censuses of the new default. Throughout, the queue's modes, approvals and promotions were left as they were. **The fleet made the oracle cheap.** P1 and P3 took 31 to 47 seconds on boburner. P2 took 12 to 18 minutes on saskatchewan and columbia. Each read waited 3 to 11 minutes first, almost all of it for the fleet to build the commit it named. **Two of the five fits were caught out before anyone read them.** A fit's tool picks each pillbox's site on its own. From the commit that planned a pair together onward, its "today" for P2 was no longer the pick the oracle had measured (0.150 against 0.327, then 0.408 against 0.247). A check that the fit's own pick equals the oracle's planned row now comes before any fit is read. On P2 the best site measured has *less* cover than the planner's pick. For the exposure weight alone to rank it first, the weight would have to pass 7, and the grid stops at 3. **The castle's road pillboxes almost never change a game.** Over all maps at 900 seconds, `place_scored = 0` against the defaults read −0.01 ± 0.02, and 2 of 55 seeds played any differently. On the five castle maps at 1800 seconds it read +0.00 ± 0.00, and 1 seed of 55 differed. In every other seed the three games of a seed, the trial on each team in turn, were the same game to the last digit. A margin of nothing read this way says the new default was hardly played, not that it does no harm. A census should count those seeds beside its margin.

*Index Terms*: experiment orchestration, oracle, siting, leave-one-out cross-validation, intention to treat, exposure, null result, fleet scheduling.

## I. The question

Paul, at the start of the evening in this session: "git pull. and we are doing a task and you just told me to use remote- control." The task was the treadcore session's. It had planned D4a, a pillbox planner and an oracle to judge it [1], and orrery 53d2e3a had just made the oracle a fleet job [3]. From then on its messages came here, each a request, and each ended with the same condition: "Please don't change anything else in the queue (no auto, approve or promote)." Later Paul asked here, "ok. so do you have your measurements." Last came the censuses of D4b, relayed with Paul's words from athabasca: "do both, census on the fleet and start D1." At the end of the night: "lab reports . writeup and cleanup for the end of the night. keep it running. continue. next."

This report is the fleet's side of that work. treadcore's reports [1], [2] carry the planner, its terms and its verdict. This one carries how each read was run, what it cost and on which machine (Sections II to IV), the two checks a fit must pass before it is read (V), and the two censuses of the default with what they could not tell (VI, VII).

## II. Two sessions, one queue

**The route.** The treadcore session writes a request as a cross-session message. Here it becomes `fleet-queue.py QUEUE new placement runs=20 grid=2 files=pN [host=NAME]`, a run file in `QUEUE/runs/`. The planner's next pass turns the run into one job a file (`harness_run`), built on the commit the queue builds, and the keeper deals the job to a lane whose machine has that commit built. The result comes back to `QUEUE/results/JOB/fleet/q-grove/out/JOB/` as `placement.tsv` (each pillbox: the planner's site, the best measured, the regret) and `placement-sites.tsv` (every site measured, with what it was worth and the planner's terms for it). Those two tables, and the fit's output, went back as a message.

**Three things the route taught.**

- **The queue is not where the request said.** The session wrote `build/queue/grove` relative to orrery. The grove queue lives at `~/code/treadcore/build/queue/grove`, inside treadcore's checkout. That checkout also runs the planner's two scripts (`scripts/suggest.py`, `scripts/ledger.py`), so it is never checked out to another commit. Every treadcore file read tonight, `fit-siting.py` among them, was read with `git show COMMIT:path`.
- **A run asked during a planner pass waits a pass.** The pass that is running has already listed the runs. It writes an empty `plan/runs/RID/` and makes the job on the next pass. `fleet-queue.py QUEUE plan-now` asks for that pass at the keeper's next beat. This happened to r0363 at 21:37 (Section VII).
- **A read cannot ask for a fast machine, only name one.** `host=NAME` makes a job's need `host:NAME`, an exact match. A run cannot ask for the `fast` capability that boburner, macmini and the two saskatchewan lanes carry. From r0352 on, each read named its machine: P1 and P3 on boburner, P2 on saskatchewan.

## III. Fifteen reads

| Commit | Change [1] | P1 | P2 | P3 | Asked | Wait (min) | Run (min) |
|---|---|---|---|---|---|---|---|
| dd7bfc4 | fed; exposure | r0346 boburner | r0347 saskatchewan-2 | r0348 boburner | 16:11:59 | 2.8–4.0 | 0.5–12.2 |
| 7deb243 | guard | r0349 jaguaribe | r0350 columbia | r0351 whitewolf | 16:27:32 | 8.1–9.4 | 1.1–18.0 |
| f7e7fc6 | guard graded | r0352 boburner | r0353 saskatchewan | r0354 boburner | 17:04:40 | 6.5–10.8 | 0.5–13.1 |
| f16926d | the pair planned together | r0355 boburner | r0356 saskatchewan | r0357 boburner | 18:19:58 | 7.5–8.6 | 0.6–15.0 |
| f2874f9 | greedy again; cover saturates | r0358 boburner | r0359 saskatchewan | r0360 boburner | 18:49:59 | 8.4–9.9 | 0.6–13.6 |

*Table I. The fifteen reads: each `runs=20 grid=2`, one job a file, every one rc 0. Wait is from the ask to the job's start; run is the job's own time.*

**Where the time went.** Each machine runs a file in its own time. P1 took 42 to 47 seconds on boburner and 545 on jaguaribe (a Xeon X5670). P3 took 31 to 36 seconds on boburner and 64 on whitewolf. P2 is the longest file, a pair with 131 to 140 sites a pillbox. It took 731 seconds on saskatchewan-2, 786 to 902 on saskatchewan and 1,080 on columbia. P2 was never read on boburner, so what it would take there is not known. **The wait is mostly the build.** Every read but the first named a commit minutes old. A job waits until its machine has built that commit (the prepare jobs, `prep-HOST-COMMIT`). For f2874f9 the last prepare job finished at 18:59:44 and both reads started at 18:59:55. The read from ask to answer was 4 to 11 minutes for P1 and P3 (17 for P1 on jaguaribe), and 15 to 27 for P2. The run on athabasca before the fleet took more than an hour a file [1]. The tables match to the digit across machines [1], so moving a file from one machine to another changes the time and nothing else. P3's table read the same on four commits and two machines: 2.8350 for the pick and 2.9850 for the best, every time.

!html(placement-fleet/fig-regret.html)

*Fig. 1. What the fifteen reads measured: the regret of each case, (best measured − the planner's pick) / best measured, on each commit. treadcore's verdict on these is its own [1]. Hover a mark for its run and machine.*

| Case | dd7bfc4 | 7deb243 | f7e7fc6 | f16926d | f2874f9 |
|---|---|---|---|---|---|
| P1 | 0.156 | 0.156 | 0.044 | 0.047 | 0.044 |
| P2 first | 0.245 | 0.315 | 0.247 | 0.327 | 0.247 |
| P2 second | 0.334 | 0.216 | 0.269 | 0.351 | 0.269 |
| P3 | 0.050 | 0.050 | 0.050 | 0.050 | 0.045 |
| mean | 0.196 | 0.184 | 0.153 | 0.194 | 0.151 |

*Table II. Fig. 1 as numbers, from each run's `placement.tsv`.*

## IV. The machines

At 16:24 to 16:26 jaguaribe, nasser and bosporus joined the queue's lanes, for the reads and for everything else. xinanjiang never came: it was switched off, and the hearth holds no wake-on-LAN address for it, so it waits for a hand at its switch.

| Machine | Jobs done, 16:24 to 21:47 | Lane-hours |
|---|---|---|
| macmini | 143 | 3.85 |
| boburner | 100 | 4.69 |
| saskatchewan, saskatchewan-2 | 67, 67 | 4.80, 4.95 |
| jaguaribe | 40 | 4.89 |
| bosporus | 35 | 4.91 |
| whitewolf | 33 | 4.82 |
| columbia | 29 | 4.93 |
| nasser | 11 | 4.22 |
| whitewolf-cuda, boburner-cuda | 8, 7 | 5.42, 5.52 |

*Table III. Every job the fleet finished from the moment the three machines joined until the data was read, by the machine that ran it. A lane-hour is an hour of jobs, summed.*

**nasser ran hot.** Its CPU limit is 80 °C. Nineteen times it passed the limit, and each time its lanes finished the job in hand and took nothing new until the CPU read 8 degrees under. Those holds add up to 155 minutes of the 5.4 hours since it joined. nasser shares one 1 GbE link with xinanjiang behind a small switch of their own [4].

## V. A fit is read only after two checks

Each commit's three site tables, combined, went through treadcore's `scripts/fit-siting.py`, taken from that commit. The script searches a grid of five weights (support, sight, feed, exposure, guard; cover is the unit). For each choice it takes the site the weighted terms rank first and reads its regret, keeps the least mean, and reads each file again fitted on the other two. A fit that holds only on what it saw is not taken [5].

| Commit | Sites | Oracle's mean | Fit's "today" | Fitted mean | Fitted weights | P2 left out | Check (b) |
|---|---|---|---|---|---|---|---|
| dd7bfc4 | 533 | 0.196 | 0.196 | 0.196 | today's | 0.290 | holds |
| 7deb243 | 534 | 0.184 | 0.184 | 0.130 | exposure 2 | 0.266 | holds |
| f7e7fc6 | 534 | 0.153 | 0.153 | 0.138 | exposure 2 | 0.258 | holds |
| f16926d | 536 | 0.194 | **0.125** | 0.049 | exposure 3, support 0, feed 0, guard 0.25 | 0.202 | **P2 first and second fail** |
| f2874f9 | 538 | 0.151 | **0.192** | 0.146 | exposure 3, support 0, guard 0.25 | 0.338 | **P2 first fails** |

*Table IV. Each commit's fit. "Oracle's mean" is the mean of the reads' own regrets (Table II); "Fit's 'today'" is the fit tool's regret at today's weights on the same rows. Check (b) is described below.*

**Two checks, before a word of a fit is read.**

- **(a) The rows are what the fit thinks they are.** Every row's planner value must equal the fit's formula at today's weights on that row's own terms. On all 2,675 rows of the five commits it does, to within 0.00001.
- **(b) The fit's "today" is the planner's today.** At today's weights the fit's pick in each case must be the row the oracle marked planned. If it is not, the fit is tuning a planner that does not exist. On f16926d the planner chose the pair together. The fit picks each pillbox's site alone, so its "today" for P2 read 0.150 and 0.253, where the oracle had measured 0.327 and 0.351, and its fitted 0.049 is a gain over a pick nobody makes. On f2874f9 the planner was greedy again, but the oracle wrote P2's first pillbox's terms with the second already standing (support 0.5, cover saturated by it), not as the greedy first pick saw them. The fit's "today" for that case read 0.408 against the oracle's 0.247. Both fits were sent back marked as failing (b), and neither was used.

**Every fit that passed moved one weight, and failed with P2 left out.** On 7deb243 and f7e7fc6 the fit raised exposure from 1 to 2. That helped one P2 pillbox (0.216 to 0, then 0.269 to 0.208) and nothing else. Fitted on P1 and P3 alone, the weights stay at today's and P2's regret stays where it was (0.266, 0.258).

!html(placement-fleet/fig-p2.html)

*Fig. 2. P2 on f7e7fc6: every site the oracle measured for each pillbox, the planner's value at today's weights across, what the site was worth when played up. The planner's pick is the rightmost of the measured sites, by construction; the best measured stands to its left and higher. Hover the pick or the best for their terms.*

**Why no weight on the grid fixes P2.** Table V puts the two sites of each pillbox side by side. Both pillboxes' best site is the same tile, (60.5, 72.5), deeper by home. It has less cover than the pick and a little less exposure, and the other four terms are equal.

| f7e7fc6, P2 | Site | Value | Worth | Cover | Exposure | Guard | Support |
|---|---|---|---|---|---|---|---|
| first, the pick | (64.5, 68.5) | 1.669 | 2.63 | 1.188 | 0.219 | 1 | 0 |
| first, the best | (60.5, 72.5) | 1.294 | 3.50 | 0.750 | 0.156 | 1 | 0 |
| second, the pick | (61.5, 69.5) | 1.008 | 2.63 | 0.311 | 0.078 | 1 | 0.5 |
| second, the best | (60.5, 72.5) | 0.938 | 3.60 | 0.225 | 0.063 | 1 | 0.5 |

*Table V. The pick and the best of each P2 pillbox (worth is the pair's, in kill-equivalents).*

For the first pillbox the pick leads by 0.375: 0.4375 of cover, less 0.0625 of exposure at weight 1. For exposure alone to close a lead of 0.4375 in cover, at 0.0625 a unit, its weight must pass 7. For the second pillbox it must pass 5.5. The grid stops at 3. Either cover is counted wrongly where two pillboxes stand together, or the planner lacks a term for what makes the deep site worth more. Both are treadcore's to change, and f2874f9's saturating cover was the first try (CI-107's decision log credits this analysis [1]). On P2 it changed nothing: 0.247 and 0.269, the same to the digit as f7e7fc6.

## VI. The census of a default already on main

D4b put the planner's sites on the castle's road (`place_scored`, a choice, 1 = planner), on main at 5ce3d54 [2]. The treadcore session asked for one read before writing it up, with the rule set in advance: the new default stands unless turning it off reads better past two standard errors. It also asked twice that nothing be promoted, and to be told first if auto mode moved to promote an off switch that read ahead.

**How a read is kept from becoming a candidate.** `fleet-queue.py QUEUE new census "trial=place_scored = 0" name=place_scored_0 adopt=no` makes r0361: one census, one job on whichever lane takes it. `adopt=no` makes the planner's `adopt_runs` close the run with no adoption, so its result never enters the search, the held-out reads or the promotions. The families need no run: the planner queues the families of `defaults@COMMIT` for every new commit by itself.

**r0361.** On jaguaribe, 269.8 seconds, 55 seeds of 900 seconds over every map. **Trial less defaults: −0.01 ± 0.02, inside the noise.** The default stands by the rule. By map, eleven maps read +0.00 ± 0.00. big-lizard read +0.07 ± 0.07 and europe −0.29 ± 0.29.

| Family (defaults@5ce3d54, job f0488) | Held | Floor |
|---|---|---|
| a duel in the open | 244 of 400, 61.0% | 55% |
| a naval start by a bare islet | 400 of 400 | 95% |
| a raid on a guarded base | 281 of 400, 70.2% | 65% |
| a raid on the held ground | 400 of 400 | 95% |
| a rolling tank under a shell | 996 of 1,000 | 99% |
| a rolling tank under two shells | 994 of 1,000 | 99% |
| a standing tank under a shell | 1,000 of 1,000 | 99% |
| a standing tank under two shells | 999 of 1,000 | 99% |
| a tank under a ready gun | 796 of 1,000, 79.6% | 78% |

*Table VI. The families of the new default: all nine hold, the same counts as the commit before it. None of them builds a castle, so they say only that nothing else was harmed.*

**What the margin could not say.** A census plays each seed three times, with the trial's weights on team 0, team 1 and team 2 in turn and the defaults on the other two. If the trial's weights never change what a tank does, the three games are one game. Once the "(trial)" marks are taken out, every team's rewards, base and score lines are the same. `same_seeds` in the report's script counts the seeds where that holds. In r0361 the three games were one game in 53 of 55 seeds by the scores, and in 52 by every per-team line. The scores differed only in big-lizard 99dda5b4e and europe 16a0a95763. In a third seed, island 8d9a568c0, one baseline stat moved (a team's pillbox life, 0.10 against 0.09) and no score did. The trial team held a castle in 56 of 165 games. So the −0.01 is the effect of a switch that two seeds in 55 ever reached, spread over all 55. It is an intention-to-treat effect, which non-compliance dilutes [6]. It shows the default does no measurable harm. It cannot show the default helps.

## VII. The castle maps, and a line that moved under the request

The treadcore session asked again, for the castle maps alone, games of 1800 seconds, the same 55 seeds and the same rule, "to read whether the planner's road pillboxes help". It named commit 70561c4, main at the time.

**The line had moved.** At 20:54 auto mode had asked to promote grove/w30318 (r0362), and by 21:00 it was approved and on the local line at 57829c9, above 70561c4 and not yet on main. It moves four weights: `dodge_clear` 2.5 to 1.25, `focus_cap` 2 to 3.92, `site_poor` 0.5 to 0.51, `w_pos_expand` 0.4 to 0.387. Its evidence was a census of +2.34 ± 1.06, held out +1.65 ± 0.63, and families holding. It has nothing to do with `place_scored`, and it was left alone. But new jobs build the line (`sha` puts self-modified promotions on top of main), and the only way to name another commit is the queue's own `commit` setting, which the request had asked not to touch. **So both sides carried 70561c4's four values.** Base: `dodge_clear = 2.5`, `focus_cap = 2`, `site_poor = 0.5`, `w_pos_expand = 0.4`. Trial: the same, plus `place_scored = 0`. `focus_cap` reaches the game through the weights (`weights.rs` rounds it into the tactics), so the overlay gives 70561c4's games on 57829c9's binary. The line's only other changes are the tactics' own default for `focus_cap`, which the weight overrides, and a gauntlet floor. A census with its own base also stays out of the search's ledger: treadcore's `scripts/suggest.py` takes only rows whose base is `caps=baseline`, and this is a read, not a search point.

**r0363.** On boburner, 94.9 seconds (16 games at once), 55 seeds of 1800 seconds on constanine, flame-war-modified, fortressisles2, fortressislesx and proving. **Trial less defaults: +0.00 ± 0.00. By the rule, no measurable effect.** constanine read +0.02 ± 0.02, and the other four +0.00 ± 0.00.

!html(placement-fleet/fig-census.html)

*Fig. 3. Each census's seeds by map: grey where the trial changed nothing (its three games are one game), orange where it changed the game. Hover a bar for the count of seeds that differ in the scores.*

**One seed of 55 differed**, constanine 15df386495. With the beside-the-road pillboxes on team 0, team 0 won at 1,017 seconds against 928 in the other two games, so every team played 89 seconds longer. Team 0 scored 65.99 against 64.77, team 2 62.10 against 61.23, and team 1 22.21 both times. With the trial on team 1 or team 2, the game was the all-defaults game. The +0.02 on constanine is that one longer game. On the other four maps the squads sat on pillboxes for exactly the same seconds whichever side held the trial: proving 1,728 seconds on the trial's side and 3,456 on the defaults' two, flame-war-modified 999 and 1,998. The trial team held a castle in 134 of 165 games. **The castle is built and held, but where its road pillboxes stand almost never changes a game within 1800 seconds.** treadcore's LR 161 ships the default as confirmed and seldom exercised [2]. This read is the second half of that phrase, measured.

## VIII. What went well, what went wrong

**Well.** The fleet turned an hour a file into under a minute for P1 and P3, and the tables agreed across machines. Every request was met with the queue's modes, approvals and promotions untouched. Neither census could become a candidate, and the one promotion of the evening, auto's own, was found and reported before the census that it would have changed. Both fits that would have misled were caught by check (b) before they were used.

**Wrong, and mended the same evening.**

- The first watcher looked for running jobs one folder too shallow. Lanes are folders (`running/LANE/JOB.json`), so it saw nothing running.
- The first count of identical seeds found all 55 different in r0361. The trial team's own lines (its seat-seconds, its waves, the meter's timings) follow the rotation or the clock, not the game. The count now compares only the lines kept per team.
- For r0361 this session first said 2 of 55 seeds differed. That counts the scores. Counting every per-team line it is 3, and the treadcore session was told.
- A watch written as one long command with Python inside was refused by the session's safety check. It runs as a script instead (`python3 -I`). macOS has no `timeout`.

## IX. Still open

Not built; in the order they would pay:

1. **A census should print its untouched seeds.** Beside `d ± se`, `table.txt` (and `pooled.txt`) should say how many seeds' three games were one game. A margin of nothing over 54 untouched seeds and a margin of nothing over 54 played seeds are different findings, and today they print the same.
2. **A census should be able to name its commit.** `commit=` or `base=@main` on a census run, so a read of main's defaults does not need an overlay of hand-copied weights when the line has moved under it.
3. **A run should be able to ask for the `fast` capability** instead of naming one machine. Then a read is not held by one busy lane, and is not dealt to a Xeon for nine minutes where boburner takes 42 seconds.
4. **xinanjiang needs a hand at its switch.** It has no wake-on-LAN address.
5. **nasser runs hot.** It was held for heat 155 minutes in 5.4 hours. It needs its fans and paste looked at before it is counted as a whole machine.
6. **treadcore's branch `g17-reach` is still unpushed** (Winning Scalars, 20 November [7]). Its report number, LR 159, has since been taken on main by D0, so it needs a new number and Paul's word before it lands.

## References

[1] treadcore, *The Placement Planner and Its Oracle (D4a)*, check-in report CI-107 and LAB-REPORT-BRAIN section 160, 2 December 2026.

[2] treadcore, *LR 161: the castle's road pillboxes by the planner (D4b): confirmed, ships on, seldom exercised*, commit 70561c4, 2 December 2026.

[3] orrery, *The placement oracle as a harness kind: fleet-queue.py new placement runs= grid= files=*, commit 53d2e3a, 2 December 2026.

[4] orrery, *The Share and the Wire: calber's Array over NFS, and the Home Network Mapped*, lab report, 7 November 2026.

[5] M. Stone, "Cross-validatory choice and assessment of statistical predictions," *Journal of the Royal Statistical Society: Series B (Methodological)*, vol. 36, no. 2, pp. 111–147, 1974.

[6] J. D. Angrist, G. W. Imbens, and D. B. Rubin, "Identification of causal effects using instrumental variables," *Journal of the American Statistical Association*, vol. 91, no. 434, pp. 444–455, 1996.

[7] orrery, *Winning Scalars: The One Dial That Wins, the Test That Held It, and the Island a Migrant Emptied*, lab report, 20 November 2026.
