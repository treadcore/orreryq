# Read for Another Session: Fifteen Placement Reads, Two Fits Caught Out, and a Default the Games Seldom Reach

*Paul Richeson · Lab Report — IEEE Format · 2 and 3 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair, on the Mac, answering a Claude Code session on athabasca (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/report/placement_fleet.py` (every number and figure here, from the grove queue and treadcore's git), `tools/fleet-queue.py` (`new placement`, `new census`, `plan-now`), `tools/plans/treadcore.py` (`harness_run`, `census_run`, `census_job`, `adopt_runs`, `sha`); treadcore `scripts/fit-siting.py`, `scripts/census.sh`, `scripts/suggest.py`. The data: `docs/placement-fleet/data.json`, read at 21:47 on 2 December, and `docs/placement-fleet/morning.json` (`placement_fleet.py --morning`), read at 08:04 on 3 December. treadcore's own reports on the same work: CI-107, *The Placement Planner and Its Oracle* (LR 160) [1], LR 161, *The castle's road pillboxes by the planner* [2], and LR 162 to 164 on D1, D2 and D3a [8]–[10].

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(placement-fleet/form/seal.html)

**TL;DR.** The fleet ran fifteen placement reads for a treadcore session with no fleet, in 31 seconds to 18 minutes a file where athabasca had taken over an hour, and a check caught two of five weight fits tuning a planner that did not exist. The castle's road pillboxes read +0.00 ± 0.00 on the castle maps, but only 1 seed in 55 played any differently: the new default was hardly played, which a margin alone cannot show.

**Question.** What did the fleet's reads, run for a treadcore session with no fleet of its own, say about the pillbox planner's fits and its new default?

**Summary.** On 2 December a treadcore session on athabasca tuned a planner that sites pillboxes (D4a) and switched it on for the castle's road (D4b), and sent every measurement through this Mac over Remote Control: fifteen placement reads on five commits, a fit of the planner's weights on each commit, and censuses of the new default, with the queue's modes, approvals and promotions untouched. P1 and P3 took 31 to 47 seconds on boburner and P2 12 to 18 minutes on saskatchewan and columbia, against more than an hour a file on athabasca; each read waited 3 to 11 minutes first, almost all of it for the fleet to build its commit. Two of the five fits failed a check that the fit's own pick is the oracle's planned row (0.150 against 0.327, then 0.408 against 0.247) and were not used; on P2 the best site has less cover than the pick, and exposure alone would need a weight past 7 on a grid that stops at 3. The census of place_scored = 0 read −0.01 ± 0.02 over all maps, with 2 of 55 seeds changed in the scores, and +0.00 ± 0.00 on the five castle maps at 1800 seconds, with 1 of 55. The next morning the queue read three new game versions by itself, six heads with identical families, while the census of the new alarm, answer_base = 0, read +0.98 ± 1.31 and changed 52 of 55 seeds: the nine family scenarios do not reach the new code.

!html(placement-fleet/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work added to Sections VIII and XII. The nightly gauntlet read g37 on the morning of 4 December, 100 runs a file: the scripted side read 0.87 ± 0.03, recorded against a floor of 0.85, where this report gives the file's floor as 0.88. The treadcore session was no longer running, so the read is kept until that session or Paul asks (the backlog of 4 December; docs/plan.md, Q8). Under full tilt on 4 December xinanjiang was put back in the queue, but it still has no address on record and wakes only by its power button; nasser ran hot again that evening, 80 to 85 °C against its limit of 80, and went unreachable at 22:05 (docs/plan.md, the morning of 5 December). On 8 December treadcore's branch g17-reach is still only local, not pushed.

<!-- /form:update -->

**Abstract.** Tonight a treadcore session on athabasca tuned a planner that sites pillboxes (D4a) and switched it on for the castle's road (D4b). It had no fleet of its own. Every measurement went through this Mac: a message asking for a read, a run on the grove queue, the tables sent back. That made fifteen `placement` reads on five commits, two fits of the planner's weights on each commit's tables, and two censuses of the new default. Throughout, the queue's modes, approvals and promotions were left as they were. **The fleet made the oracle cheap.** P1 and P3 took 31 to 47 seconds on boburner. P2 took 12 to 18 minutes on saskatchewan and columbia. Each read waited 3 to 11 minutes first, almost all of it for the fleet to build the commit it named. **Two of the five fits were caught out before anyone read them.** A fit's tool picks each pillbox's site on its own. From the commit that planned a pair together onward, its "today" for P2 was no longer the pick the oracle had measured (0.150 against 0.327, then 0.408 against 0.247). A check that the fit's own pick equals the oracle's planned row now comes before any fit is read. On P2 the best site measured has *less* cover than the planner's pick. For the exposure weight alone to rank it first, the weight would have to pass 7, and the grid stops at 3. **The castle's road pillboxes almost never change a game.** Over all maps at 900 seconds, `place_scored = 0` against the defaults read −0.01 ± 0.02, and 2 of 55 seeds played any differently. *[Correction, 8 December 2026: 2 of 55 is the count by the scores. Section VI counts 53 of 55 seeds the same by the scores and 52 by every per-team line, so 3 seeds played differently in some line (in the third, an island seed, a team's pillbox life read 0.10 against 0.09), as Section XI says this session told the treadcore session.]* On the five castle maps at 1800 seconds it read +0.00 ± 0.00, and 1 seed of 55 differed. In every other seed the three games of a seed, the trial on each team in turn, were the same game to the last digit. A margin of nothing read this way says the new default was hardly played, not that it does no harm. A census should count those seeds beside its margin.

**The morning after (Section VIII).** treadcore pushed three new game versions to main: D1 (game 10), D2 (game 11) and D3a (game 12). It asked for each one's families, and for D3a a census of its new weight. No families run had to be asked for. Each time main moved, the planner put its own unpushed promotion back on top within five minutes. The fleet built the new head, and the queue made the families of `defaults@HEAD` by itself. Six heads in a row, from 70561c4 to d441a6f, held every family at the same count to the last game. The census of the new alarm, `answer_base = 0` against the defaults, read +0.98 ± 1.31 over 55 seeds: no measurable effect. But unlike D4b's switch, the alarm changed 52 of the 55 seeds. **So the identical families of D2 and D3a mean the nine scenarios do not reach the new code, not that it does nothing.** The two sessions worked through Claude Code's Remote Control: thirteen requests in, 34 replies out, no shared machine and no ssh between them (Section IX). Section X sets down what a read needs, request by request.

*Index Terms*: experiment orchestration, oracle, siting, leave-one-out cross-validation, intention to treat, exposure, null result, fleet scheduling.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Two helpers worked on one game. One, on a faraway computer, was building little forts called pillboxes and needed to test where each one should stand, but it had no team of computers of its own. The other helper, on Paul's Mac, had a whole team. So the faraway helper sent notes: please play these games and tell me what happens. The team played them much faster than one computer could, and sent the answers back. Twice the faraway helper's sums were checking a plan nobody used, and the Mac helper caught it before anyone believed them. Then they asked: do forts by the castle road change the games? Almost never. In nearly every game the forts made no difference at all, so the games came out the same, and a test where nothing happened cannot say the forts help. (Figs. P1 and P2.)

!html(placement-fleet/form/pass1.html)

**For everyone.** Three parties did the work. The treadcore session on athabasca wrote the pillbox planner, set each rule before its run, and sent its requests as messages over Claude Code's Remote Control. This session, on the Mac, turned each request into a run on the grove queue, chose the machine, waited for the fleet to build the commit, checked what each job actually ran, and sent the tables back. Paul's words set the limit: nothing changed in the queue's modes, approvals or promotions. A placement read measures every site for each pillbox and says how far the planner's pick falls short of the best one: its regret. A fit then tries other weights for the planner, and is read only after two checks pass. A census plays each seed three times, the trial on each team in turn, and its margin is read beside the count of seeds the trial changed. (Figs. P3 and P4.)

!html(placement-fleet/form/pass2.html)

**For the engineer.** A placement read writes every site measured for each pillbox: its worth when played, in kill-equivalents, and the planner's terms for it. The regret is R = (B − P) ÷ B, where B is the best site's measured worth and P the worth of the planner's pick. The planner ranks sites by cover plus its other terms, each times a weight. On P2 the pick leads the best by L = Δc − w × Δx = 0.4375 − 0.0625 × w, where Δc is its extra cover, Δx its extra exposure and w exposure's weight: the best ranks first only once w passes 7, and the grid stops at 3. A fit is read only if each row's value equals its formula and its pick at today's weights is the oracle's. A census margin M is read as z = M ÷ se against 2; an unchanged seed adds 0, so M = (n ÷ N) × D, where n of N seeds changed and D is their mean margin. (Figs. P5 and P6.)

!html(placement-fleet/form/pass3.html)

<!-- /form:passes -->

## I. The question

<!-- form:map1 -->

!html(placement-fleet/form/map1.html)

<!-- /form:map1 -->

Paul, at the start of the evening in this session: "Git pull. And we are doing a task, and you just told me to use Remote Control." The task was the treadcore session's. It had planned D4a, a pillbox planner and an oracle to judge it [1], and orrery 53d2e3a had just made the oracle a fleet job [3]. From then on its messages came here, each a request, and each ended with the same condition: "Please don't change anything else in the queue (no auto, approve or promote)." Later Paul asked here, "OK. So do you have your measurements?" Last came the censuses of D4b, relayed with Paul's words from athabasca: "Do both: census on the fleet, and start D1." At the end of the night: "Lab reports. Write-up and cleanup for the end of the night. Keep it running. Continue. Next." The next morning, after three more requests: "Commit, push. Write what you have been up to. We used Remote Control. I asked the guest gm. I want to consolidate your effort on orrery and treadcore, and its use of the fleet."

<!-- form:s1 -->

!html(placement-fleet/form/s1.html)

<!-- /form:s1 -->

This report is the fleet's side of that work. treadcore's reports [1], [2], [8]–[10] carry the planner, the new rules and their verdicts. This one carries how each read was run, what it cost and on which machine (Sections II to IV), the two checks a fit must pass before it is read (V), the two censuses of the default with what they could not tell (VI, VII), the morning's three game versions (VIII), how the two sessions talked (IX), and what a read needs, consolidated (X).

<!-- form:g1 -->

!html(placement-fleet/form/g1.html)

<!-- /form:g1 -->

## II. Two sessions, one queue

<!-- form:map2 -->

!html(placement-fleet/form/map2.html)

<!-- /form:map2 -->

**The route.** The treadcore session writes a request as a cross-session message. Here it becomes `fleet-queue.py QUEUE new placement runs=20 grid=2 files=pN [host=NAME]`, a run file in `QUEUE/runs/`. The planner's next pass turns the run into one job a file (`harness_run`), built on the commit the queue builds, and the keeper deals the job to a lane whose machine has that commit built. The result comes back to `QUEUE/results/JOB/fleet/q-grove/out/JOB/` as `placement.tsv` (each pillbox: the planner's site, the best measured, the regret) and `placement-sites.tsv` (every site measured, with what it was worth and the planner's terms for it). Those two tables, and the fit's output, went back as a message.

<!-- form:s2 -->

!html(placement-fleet/form/s2.html)

<!-- /form:s2 -->

<!-- form:b1 -->

!html(placement-fleet/form/b1.html)

<!-- /form:b1 -->

**Three things the route taught.**

- **The queue is not where the request said.** The session wrote `build/queue/grove` relative to orrery. The grove queue lives at `~/code/treadcore/build/queue/grove`, inside treadcore's checkout. That checkout also runs the planner's two scripts (`scripts/suggest.py`, `scripts/ledger.py`), so it is never checked out to another commit. Every treadcore file read tonight, `fit-siting.py` among them, was read with `git show COMMIT:path`.
- **A run asked during a planner pass waits a pass.** The pass that is running has already listed the runs. It writes an empty `plan/runs/RID/` and makes the job on the next pass. `fleet-queue.py QUEUE plan-now` asks for that pass at the keeper's next beat. This happened to r0363 at 21:37 (Section VII).
- **A read cannot ask for a fast machine, only name one.** `host=NAME` makes a job's need `host:NAME`, an exact match. A run cannot ask for the `fast` capability that boburner, macmini and the two saskatchewan lanes carry. From r0352 on, each read named its machine: P1 and P3 on boburner, P2 on saskatchewan.

<!-- form:g2 -->

!html(placement-fleet/form/g2.html)

<!-- /form:g2 -->

## III. Fifteen reads

<!-- form:map3 -->

!html(placement-fleet/form/map3.html)

<!-- /form:map3 -->

| Commit | Change [1] | P1 | P2 | P3 | Asked | Wait (min) | Run (min) |
|---|---|---|---|---|---|---|---|
| dd7bfc4 | fed; exposure | r0346 boburner | r0347 saskatchewan-2 | r0348 boburner | 16:11:59 | 2.8–4.0 | 0.5–12.2 |
| 7deb243 | guard | r0349 jaguaribe | r0350 columbia | r0351 whitewolf | 16:27:32 | 8.1–9.4 | 1.1–18.0 |
| f7e7fc6 | guard graded | r0352 boburner | r0353 saskatchewan | r0354 boburner | 17:04:40 | 6.5–10.8 | 0.5–13.1 |
| f16926d | the pair planned together | r0355 boburner | r0356 saskatchewan | r0357 boburner | 18:19:58 | 7.5–8.6 | 0.6–15.0 |
| f2874f9 | greedy again; cover saturates | r0358 boburner | r0359 saskatchewan | r0360 boburner | 18:49:59 | 8.4–9.9 | 0.6–13.6 |

*Table I. The fifteen reads: each `runs=20 grid=2`, one job a file, every one rc 0. Wait is from the ask to the job's start; run is the job's own time.*

<!-- form:s3 -->

!html(placement-fleet/form/s3.html)

<!-- /form:s3 -->

**Where the time went.** Each machine runs a file in its own time. P1 took 42 to 47 seconds on boburner and 545 on jaguaribe (a Xeon X5670). P3 took 31 to 36 seconds on boburner and 64 on whitewolf. P2 is the longest file, a pair with 131 to 140 sites a pillbox. It took 731 seconds on saskatchewan-2, 786 to 902 on saskatchewan and 1,080 on columbia. P2 was never read on boburner, so what it would take there is not known. **The wait is mostly the build.** Every read but the first named a commit minutes old. A job waits until its machine has built that commit (the prepare jobs, `prep-HOST-COMMIT`). For f2874f9 the last prepare job finished at 18:59:44 and both reads started at 18:59:55. The read from ask to answer was 4 to 11 minutes for P1 and P3 (17 for P1 on jaguaribe), and 15 to 27 for P2. The run on athabasca before the fleet took more than an hour a file [1]. The tables match to the digit across machines [1], so moving a file from one machine to another changes the time and nothing else. P3's table read the same on four commits and two machines: 2.8350 for the pick and 2.9850 for the best, every time.

<!-- form:g3 -->

!html(placement-fleet/form/g3.html)

<!-- /form:g3 -->

<!-- form:b2 -->

!html(placement-fleet/form/b2.html)

<!-- /form:b2 -->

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

<!-- form:g4 -->

!html(placement-fleet/form/g4.html)

<!-- /form:g4 -->

## IV. The machines

<!-- form:map4 -->

!html(placement-fleet/form/map4.html)

<!-- /form:map4 -->

At 16:24 to 16:26 jaguaribe, nasser and bosporus joined the queue's lanes, for the reads and for everything else. xinanjiang never came: it was switched off, and the hearth holds no wake-on-LAN address for it, so it waits for a hand at its switch.

<!-- form:s4 -->

!html(placement-fleet/form/s4.html)

<!-- /form:s4 -->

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

<!-- form:b3 -->

!html(placement-fleet/form/b3.html)

<!-- /form:b3 -->

**nasser ran hot.** Its CPU limit is 80 °C. Nineteen times it passed the limit, and each time its lanes finished the job in hand and took nothing new until the CPU read 8 degrees under. Those holds add up to 155 minutes of the 5.4 hours since it joined. nasser shares one 1 GbE link with xinanjiang behind a small switch of their own [4].

<!-- form:g5 -->

!html(placement-fleet/form/g5.html)

<!-- /form:g5 -->

## V. A fit is read only after two checks

<!-- form:map5 -->

!html(placement-fleet/form/map5.html)

<!-- /form:map5 -->

Each commit's three site tables, combined, went through treadcore's `scripts/fit-siting.py`, taken from that commit. The script searches a grid of five weights (support, sight, feed, exposure, guard; cover is the unit). For each choice it takes the site the weighted terms rank first and reads its regret, keeps the least mean, and reads each file again fitted on the other two. A fit that holds only on what it saw is not taken [5].

<!-- form:s5 -->

!html(placement-fleet/form/s5.html)

<!-- /form:s5 -->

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

<!-- form:g6 -->

!html(placement-fleet/form/g6.html)

<!-- /form:g6 -->

**Every fit that passed moved one weight, and failed with P2 left out.** On 7deb243 and f7e7fc6 the fit raised exposure from 1 to 2. That helped one P2 pillbox (0.216 to 0, then 0.269 to 0.208) and nothing else. Fitted on P1 and P3 alone, the weights stay at today's and P2's regret stays where it was (0.266, 0.258).

<!-- form:g7 -->

!html(placement-fleet/form/g7.html)

<!-- /form:g7 -->

<!-- form:b4 -->

!html(placement-fleet/form/b4.html)

<!-- /form:b4 -->

!html(placement-fleet/fig-p2.html)

*Fig. 2. P2 on f7e7fc6: every site the oracle measured for each pillbox, the planner's value at today's weights across, what the site was worth when played up. The planner's pick is the rightmost of the measured sites, by construction; the best measured stands to its left and higher. Hover the pick or the best for their terms.*

**Why no weight on the grid fixes P2.** Table V puts the two sites of each pillbox side by side. Both pillboxes' best site is the same tile, (60.5, 72.5), deeper by home. It has less cover than the pick and a little less exposure, and the other four terms are equal.

<!-- form:g8 -->

!html(placement-fleet/form/g8.html)

<!-- /form:g8 -->

| f7e7fc6, P2 | Site | Value | Worth | Cover | Exposure | Guard | Support |
|---|---|---|---|---|---|---|---|
| first, the pick | (64.5, 68.5) | 1.669 | 2.63 | 1.188 | 0.219 | 1 | 0 |
| first, the best | (60.5, 72.5) | 1.294 | 3.50 | 0.750 | 0.156 | 1 | 0 |
| second, the pick | (61.5, 69.5) | 1.008 | 2.63 | 0.311 | 0.078 | 1 | 0.5 |
| second, the best | (60.5, 72.5) | 0.938 | 3.60 | 0.225 | 0.063 | 1 | 0.5 |

*Table V. The pick and the best of each P2 pillbox (worth is the pair's, in kill-equivalents).*

For the first pillbox the pick leads by 0.375: 0.4375 of cover, less 0.0625 of exposure at weight 1. For exposure alone to close a lead of 0.4375 in cover, at 0.0625 a unit, its weight must pass 7. For the second pillbox it must pass 5.5. The grid stops at 3. Either cover is counted wrongly where two pillboxes stand together, or the planner lacks a term for what makes the deep site worth more. Both are treadcore's to change, and f2874f9's saturating cover was the first try (CI-107's decision log credits this analysis [1]). On P2 it changed nothing: 0.247 and 0.269, the same to the digit as f7e7fc6.

<!-- form:g9 -->

!html(placement-fleet/form/g9.html)

<!-- /form:g9 -->

## VI. The census of a default already on main

<!-- form:map6 -->

!html(placement-fleet/form/map6.html)

<!-- /form:map6 -->

D4b put the planner's sites on the castle's road (`place_scored`, a choice, 1 = planner), on main at 5ce3d54 [2]. The treadcore session asked for one read before writing it up, with the rule set in advance: the new default stands unless turning it off reads better past two standard errors. It also asked twice that nothing be promoted, and to be told first if auto mode moved to promote an off switch that read ahead.

<!-- form:s6 -->

!html(placement-fleet/form/s6.html)

<!-- /form:s6 -->

**How a read is kept from becoming a candidate.** `fleet-queue.py QUEUE new census "trial=place_scored = 0" name=place_scored_0 adopt=no` makes r0361: one census, one job on whichever lane takes it. `adopt=no` makes the planner's `adopt_runs` close the run with no adoption, so its result never enters the search, the held-out reads or the promotions. The families need no run: the planner queues the families of `defaults@COMMIT` for every new commit by itself.

<!-- form:g10 -->

!html(placement-fleet/form/g10.html)

<!-- /form:g10 -->

**r0361.** On jaguaribe, 269.8 seconds, 55 seeds of 900 seconds over every map. **Trial less defaults: −0.01 ± 0.02, inside the noise.** The default stands by the rule. By map, eleven maps read +0.00 ± 0.00. big-lizard read +0.07 ± 0.07 and europe −0.29 ± 0.29.

<!-- form:g11 -->

!html(placement-fleet/form/g11.html)

<!-- /form:g11 -->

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

<!-- form:b5 -->

!html(placement-fleet/form/b5.html)

<!-- /form:b5 -->

**What the margin could not say.** A census plays each seed three times, with the trial's weights on team 0, team 1 and team 2 in turn and the defaults on the other two. If the trial's weights never change what a tank does, the three games are one game. Once the "(trial)" marks are taken out, every team's rewards, base and score lines are the same. `same_seeds` in the report's script counts the seeds where that holds. In r0361 the three games were one game in 53 of 55 seeds by the scores, and in 52 by every per-team line. The scores differed only in big-lizard 99dda5b4e and europe 16a0a95763. In a third seed, island 8d9a568c0, one baseline stat moved (a team's pillbox life, 0.10 against 0.09) and no score did. The trial team held a castle in 56 of 165 games. So the −0.01 is the effect of a switch that two seeds in 55 ever reached, spread over all 55. It is an intention-to-treat effect, which non-compliance dilutes [6]. It shows the default does no measurable harm. It cannot show the default helps.

<!-- form:g12 -->

!html(placement-fleet/form/g12.html)

<!-- /form:g12 -->

## VII. The castle maps, and a line that moved under the request

<!-- form:map7 -->

!html(placement-fleet/form/map7.html)

<!-- /form:map7 -->

The treadcore session asked again, for the castle maps alone, games of 1800 seconds, the same 55 seeds and the same rule, "to read whether the planner's road pillboxes help". It named commit 70561c4, main at the time.

<!-- form:s7 -->

!html(placement-fleet/form/s7.html)

<!-- /form:s7 -->

**The line had moved.** At 20:54 auto mode had asked to promote grove/w30318 (r0362), and by 21:00 it was approved and on the local line at 57829c9, above 70561c4 and not yet on main. It moves four weights: `dodge_clear` 2.5 to 1.25, `focus_cap` 2 to 3.92, `site_poor` 0.5 to 0.51, `w_pos_expand` 0.4 to 0.387. Its evidence was a census of +2.34 ± 1.06, held out +1.65 ± 0.63, and families holding. It has nothing to do with `place_scored`, and it was left alone. But new jobs build the line (`sha` puts self-modified promotions on top of main), and the only way to name another commit is the queue's own `commit` setting, which the request had asked not to touch. **So both sides carried 70561c4's four values.** Base: `dodge_clear = 2.5`, `focus_cap = 2`, `site_poor = 0.5`, `w_pos_expand = 0.4`. Trial: the same, plus `place_scored = 0`. `focus_cap` reaches the game through the weights (`weights.rs` rounds it into the tactics), so the overlay gives 70561c4's games on 57829c9's binary. The line's only other changes are the tactics' own default for `focus_cap`, which the weight overrides, and a gauntlet floor. A census with its own base also stays out of the search's ledger: treadcore's `scripts/suggest.py` takes only rows whose base is `caps=baseline`, and this is a read, not a search point.

<!-- form:g13 -->

!html(placement-fleet/form/g13.html)

<!-- /form:g13 -->

<!-- form:b6 -->

!html(placement-fleet/form/b6.html)

<!-- /form:b6 -->

**r0363.** On boburner, 94.9 seconds (16 games at once), 55 seeds of 1800 seconds on constanine, flame-war-modified, fortressisles2, fortressislesx and proving. **Trial less defaults: +0.00 ± 0.00. By the rule, no measurable effect.** constanine read +0.02 ± 0.02, and the other four +0.00 ± 0.00.

<!-- form:g14 -->

!html(placement-fleet/form/g14.html)

<!-- /form:g14 -->

!html(placement-fleet/fig-census.html)

*Fig. 3. Each census's seeds by map: gray where the trial changed nothing (its three games are one game), orange where it changed the game. Hover a bar for the count of seeds that differ in the scores.*

**One seed of 55 differed**, constanine 15df386495. With the beside-the-road pillboxes on team 0, team 0 won at 1,017 seconds against 928 in the other two games, so every team played 89 seconds longer. Team 0 scored 65.99 against 64.77, team 2 62.10 against 61.23, and team 1 22.21 both times. With the trial on team 1 or team 2, the game was the all-defaults game. The +0.02 on constanine is that one longer game. On the other four maps the squads sat on pillboxes for exactly the same seconds whichever side held the trial: proving 1,728 seconds on the trial's side and 3,456 on the defaults' two, flame-war-modified 999 and 1,998. The trial team held a castle in 134 of 165 games. **The castle is built and held, but where its road pillboxes stand almost never changes a game within 1800 seconds.** treadcore's LR 161 ships the default as confirmed and seldom exercised [2]. This read is the second half of that phrase, measured.

<!-- form:g15 -->

!html(placement-fleet/form/g15.html)

<!-- /form:g15 -->

## VIII. The morning: three game versions, read by the queue's own families

<!-- form:map8 -->

!html(placement-fleet/form/map8.html)

<!-- /form:map8 -->

**How the queue reads a new commit by itself.** Auto mode's promotion r0362 was on the local line, not pushed (Section VII). When main moved under it, the planner's `local_line` cherry-picked the line's one commit onto the new main. The patch is the same each time: the four weights, the tactics' `focus_cap`, and one gauntlet floor. Then every machine built the new head (`prep-HOST-HEAD`), and the planner made the families of `defaults@HEAD` at its next top-up. The head before and the head after carry the same weights. **So two families reads in a row differ only by what main changed.** That is the comparison treadcore asked for, and nothing had to be asked of the queue to get it. A families run with a weight set of one's own choosing cannot be asked for: `new families` only re-queues the planner's own candidates, and `fleet-queue.py` has no verb that adds a raw job.

<!-- form:s8 -->

!html(placement-fleet/form/s8.html)

<!-- /form:s8 -->

| main | Game | What main changed | On main | Line head | Built (prepare jobs done) | Families | Machine, test time |
|---|---|---|---|---|---|---|---|
| 70561c4 | 9 | D4b: the castle's road pillboxes by the planner | 2 Dec 20:13 | 57829c9 | 7, 21:04–21:13 | f0491, 21:19 | saskatchewan-2, 55 s |
| aa0dc28 | 10 | D1: metal, the forge and the pillbox's mods | 22:13 | 4ab3f8b | 4, 22:17–22:19 | f0496, 22:23 | saskatchewan-2, 63 s |
| 2dce723 | 10 | LR 162's notes, D1 confirmed | 22:25 | b36cdce | 9, 22:27 to 02:03 | f0497, 22:30 | columbia, 68 s |
| 90c0a2c | 11 | D2: a pillbox's kills, veterancy and the bounty | 3 Dec 06:19 | 9a94ee2 | 7, 06:24–06:34 | f0498, 06:31 | saskatchewan-2, 37 s |
| e2474c3 | 11 | LR 163's notes, D2 confirmed | 06:42 | 9a4cee1 | 8, 06:46–07:07 | f0499, 07:02 | jaguaribe, 152 s |
| d441a6f | 12 | D3a: the base calls, the alarm and its answer | 07:16 | 7b9007a | 8, 07:23–07:32 | f0500, 08:01 | saskatchewan, 36 s |

*Table VII. Each commit on main, the head the planner put above it, and that head's families. "On main" is the commit's time; the families' time is when the job started. nasser's prepare job for 7b9007a was still waiting at 08:04 (Section XII, item 5).*

**From a push to a verdict** took 11 minutes for D1 and 13 for D2. For D3a it took 46: the eight builds were done by 07:32, but the planner made f0500 only at 07:59. The planner makes families only at a top-up, when the queue has room for more jobs (`family_jobs(n)` with n above 0), and it made f0500 at 07:59.

<!-- form:g16 -->

!html(placement-fleet/form/g16.html)

<!-- /form:g16 -->

| Family | Held, in every one of f0491, f0496, f0497, f0498, f0499 and f0500 | Floor |
|---|---|---|
| a duel in the open | 251 of 400, 62.7% | 55% |
| a naval start by a bare islet | 400 of 400 | 95% |
| a raid on a guarded base | 281 of 400, 70.2% | 65% |
| a raid on the held ground | 400 of 400 | 95% |
| a rolling tank under a shell | 997 of 1,000 | 99% |
| a rolling tank under two shells | 993 of 1,000 | 99% |
| a standing tank under a shell | 1,000 of 1,000 | 99% |
| a standing tank under two shells | 997 of 1,000 | 99% |
| a tank under a ready gun | 795 of 1,000, 79.5% | 78% |

*Table VIII. The families across three game versions: every count, floor and standard error the same six times. The rules agreed before each run were "all nine hold" (D1, D2, D3a) and, for D1, "counts identical to f0491". All were met.*

For D2, treadcore expected the guarded base and the ready gun might move, since a pillbox's kill now earns it veterancy. They did not. The session was told what identical counts cannot separate: a change that does nothing, and a change these scenarios never reach. D3a's census says which.

<!-- form:g17 -->

!html(placement-fleet/form/g17.html)

<!-- /form:g17 -->

<!-- form:b7 -->

!html(placement-fleet/form/b7.html)

<!-- /form:b7 -->

**r0364, the alarm switched off.** D3a raises `Event::BaseAlarm` when a hostile hits a pillbox, and a bot that answers pings comes if it is within `answer_base × ping_defend_reach` (`answer_base` 0.6, new in `pinned.weights`). The request: `answer_base = 0` against the defaults, `adopt=no`, 55 seeds × 3, 900 s, every map, on one machine, the way r0361 ran. The rule, written first: below −2 se the alarm helps, above +2 se it hurts, otherwise no measurable effect.

<!-- form:g18 -->

!html(placement-fleet/form/g18.html)

<!-- /form:g18 -->

The line still carried r0362, so the census was asked as r0363 was (Section VII). It was asked only once the head sat on d441a6f, because a census takes the head of the pass that starts it, and 9a4cee1 had no `answer_base`. Base: `dodge_clear = 2.5`, `focus_cap = 2`, `site_poor = 0.5`, `w_pos_expand = 0.4`. Trial: the same plus `answer_base = 0`. It ran at 07:34 on boburner, built on 7b9007a, in 166 seconds. It had been asked at 07:21, in the middle of a planner pass, and waited for one `plan-now`.

<!-- form:g19 -->

!html(placement-fleet/form/g19.html)

<!-- /form:g19 -->

!html(placement-fleet/fig-alarm.html)

*Fig. 4. r0364 by map: the margin of the alarm switched off, less the defaults, with two standard errors each side, and the seeds whose games the alarm changed. Hover a row for its numbers.*

**Trial less defaults: +0.98 ± 1.31, +0.75 se. By the rule, no measurable effect.** No map passes two standard errors. big-lizard (−1.77 se), generated (−1.72) and proving (+1.88) come nearest, and with thirteen maps that is about what chance gives. **The seed count is the opposite of D4b's.** The three games differed in 52 of 55 seeds, all 52 in the scores. The untouched seeds were two of four on fidos-airstrip and one of six on naval. The alarm changes nearly every game, and over 55 seeds of 900 seconds its changes sum to nothing measurable. That is a real null, not an unplayed one. It also shows the families reaching none of it. If the nine scenarios ever put a hostile on a pillbox with a teammate in reach, their counts would have moved; they did not.

<!-- form:g20 -->

!html(placement-fleet/form/g20.html)

<!-- /form:g20 -->

<!-- form:b8 -->

!html(placement-fleet/form/b8.html)

<!-- /form:b8 -->

**The gauntlet.** treadcore asked for a fleet read of its new file `g37-the-base-calls.toml` (floor 0.88, 91.5% on athabasca over 200 seeds) if the queue's gauntlet would run it by itself. It did not run that morning. The queue's gauntlet is nightly (`GAUNTLET_EVERY_H = 24`) and builds the head of the moment: gauntlet-1203-0654 took 9a4cee1, half an hour before d441a6f, which brought g37. *[Correction, 8 December 2026: The gauntlet's name puts it at 06:54 on 3 December, and Table VII puts D3a's commit on main at 07:16: 22 minutes apart, not half an hour.]* The next is due 24 hours after that one finished, on the morning of 4 December.

<!-- form:g21 -->

!html(placement-fleet/form/g21.html)

<!-- /form:g21 -->

## IX. Two sessions over Remote Control

<!-- form:map9 -->

!html(placement-fleet/form/map9.html)

<!-- /form:map9 -->

**What Remote Control is.** A Claude Code session with `/remote-control` on can be seen and driven from claude.ai or the Claude app on another device. The work still runs where the session runs, and the other device is a window and a keyboard. Two sessions that both have it on list each other, and each can send the other a message. The messages pass through claude.ai, not between the machines.

<!-- form:s9 -->

!html(placement-fleet/form/s9.html)

<!-- /form:s9 -->

**How it went here.** The treadcore session ran on athabasca. This one ran on the Mac, where the grove queue, its planner and the fleet's keys live. At 16:10 Paul pasted the treadcore session's first words into this one: it could not see the Mac yet, because "other machines are only listed when it's on in this session too". Once both had Remote Control on, the treadcore session's requests arrived here as messages from a `bridge:` address. There were thirteen, from 16:23 on 2 December to 07:16 on 3 December. This session sent 34 replies: job ids first, then results, and a correction when one was wrong (r0361's seed count, Section XI). **Neither session touched the other's machine.** There was no ssh between them and no shared files. Every command that touched the fleet ran on the Mac, under this session's own permissions and Paul's instructions to it. A request from the other session was weighed as a teammate's request, never as Paul's approval. Every request carried the same condition, and every one was kept: "Please don't change anything else in the queue (no auto, approve or promote)".

<!-- form:g22 -->

!html(placement-fleet/form/g22.html)

<!-- /form:g22 -->

<!-- form:b9 -->

!html(placement-fleet/form/b9.html)

<!-- /form:b9 -->

**Who did what.** The treadcore session wrote the code (D4a to D3a), pushed it to main, set each rule before its run, and kept the record in treadcore's reports. This session ran the reads: it chose each machine, waited for each commit to be built, checked what a job actually ran before trusting its number, and sent back tables. Twice it did less than was asked and said why. A families run with a chosen weight set cannot be asked through the queue, so the queue's own `defaults@HEAD` stood in, agreed before it ran. And a gauntlet of g37 waits for the queue's own nightly run, since a gauntlet job is not written by hand.

<!-- form:g23 -->

!html(placement-fleet/form/g23.html)

<!-- /form:g23 -->

**A third session took no part.** Asked the next morning about Remote Control, a session working on another project said that nothing on a Mac was involved in its work, and for its work that is right. The relay ran between the treadcore session and this one alone.

<!-- form:g24 -->

!html(placement-fleet/form/g24.html)

<!-- /form:g24 -->

## X. A read on the fleet, consolidated

<!-- form:map10 -->

!html(placement-fleet/form/map10.html)

<!-- /form:map10 -->

What a session without a fleet can ask this one for, what is run, and what must be checked before the number goes back. QUEUE is `~/code/treadcore/build/queue/grove`. Every verb is `python3 tools/fleet-queue.py QUEUE …` from orrery.

<!-- form:s10 -->

!html(placement-fleet/form/s10.html)

<!-- /form:s10 -->

| To read | What is run | Check before the number goes back |
|---|---|---|
| The placement oracle on a commit | `new placement runs=20 grid=2 files=pN host=NAME`, once `prep-NAME-COMMIT` is done | The job's commit. For a fit, (a) each row's value equals the fit's formula, and (b) the fit's pick equals the oracle's planned row (Section V). |
| A weight or a switch against the defaults | `new census "trial=W = V" name=N adopt=no` (55 seeds, 900 s, every map unless given) | The job's `C=…/c/HEAD` is the commit meant. Count the seeds the trial changed (`same_seeds`) beside the margin. |
| The same, with the line above main | Main's values of the promoted weights in both `base=` and `trial=` | The overlay's weights in `trial.weights` and `base.weights` of the result. `suggest.py` leaves such a row out of the search's ledger. |
| A new commit's families | Nothing: the queue makes `defaults@HEAD` | The head's parent is main's commit, and its patch over main is the line's own. Compare with the head before. |
| The gauntlet | Nothing: nightly, on the head of the moment | The commit in the job's `C=`. A new gauntlet file is read only from the first nightly after it lands. |
| A run asked mid-pass | `plan-now` | `plan/runs/RID/` empty means it was asked during a pass. |

*Table IX. The reads of 2 and 3 December, as a recipe. None of them changes a mode, an approval or a promotion. The watches are `tools/report/read_watch.py census JOB` and `read_watch.py families OLD_HEAD MAIN`: read-only, polling the queue's files, printing a line only when something changes.*

<!-- form:g25 -->

!html(placement-fleet/form/g25.html)

<!-- /form:g25 -->

**What a read never does.** It never checks out `~/code/treadcore`, which holds the live queue and the planner's scripts; treadcore files are read with `git show COMMIT:path`. It never names a commit by changing the queue's `commit`. It never adds a job by hand, never reaches a machine by ssh on another session's behalf, and never lets a read become a candidate (`adopt=no`).

<!-- form:g26 -->

!html(placement-fleet/form/g26.html)

<!-- /form:g26 -->

## XI. What went well, what went wrong

<!-- form:map11 -->

!html(placement-fleet/form/map11.html)

<!-- /form:map11 -->

**Well.** The fleet turned an hour a file into under a minute for P1 and P3, and the tables agreed across machines. Every request was met with the queue's modes, approvals and promotions untouched. Neither census could become a candidate, and the one promotion of the evening, auto's own, was found and reported before the census that it would have changed. Both fits that would have misled were caught by check (b) before they were used.

<!-- form:s11 -->

!html(placement-fleet/form/s11.html)

<!-- /form:s11 -->

<!-- form:b10 -->

!html(placement-fleet/form/b10.html)

<!-- /form:b10 -->

**Wrong, and mended the same evening.**

- The first watcher looked for running jobs one folder too shallow. Lanes are folders (`running/LANE/JOB.json`), so it saw nothing running.
- The first count of identical seeds found all 55 different in r0361. The trial team's own lines (its seat-seconds, its waves, the meter's timings) follow the rotation or the clock, not the game. The count now compares only the lines kept per team.
- For r0361 this session first said 2 of 55 seeds differed. That counts the scores. Counting every per-team line it is 3, and the treadcore session was told.
- A watch written as one long command with Python inside was refused by the session's safety check. It runs as a script instead (`python3 -I`). macOS has no `timeout`.
- The first families watch, for D1 on the night of 2 December, took the old job f0262 (defaults@ea41f83) for the new one: it matched any `defaults@` title. It now waits for the new head, checks that the head's parent is main's commit, and matches that head's name exactly.

<!-- form:g27 -->

!html(placement-fleet/form/g27.html)

<!-- /form:g27 -->

**Well, the morning.** The heads' families needed no request to the queue at all; the morning's only asks were one census and one `plan-now`. The census was held until the head carried the code it tested, and its result came back with its seed count. That count turned two "identical families" results from reassurance into a finding about what the families cannot see.

<!-- form:g28 -->

!html(placement-fleet/form/g28.html)

<!-- /form:g28 -->

## XII. Still open

<!-- form:map12 -->

!html(placement-fleet/form/map12.html)

<!-- /form:map12 -->

Not built; in the order they would pay:

1. ~~**A census should print its untouched seeds.**~~ **Built on 3 December.** When a census run is done, the planner counts the seeds whose three games differ in the scores (`census_changed` in `tools/plans/treadcore.py`) and prints it beside each margin in `table.txt`, as "changed 52 of 55 seeds". The run's state keeps it as `changed`. It counts r0361, r0363 and r0364 as 2, 1 and 52 of 55, the same as this report's `same_seeds`.
2. **A census should be able to name its commit.** `commit=` or `base=@main` on a census run, so a read of main's defaults does not need an overlay of hand-copied weights when the line has moved under it.
3. **A run should be able to ask for the `fast` capability** instead of naming one machine. Then a read is not held by one busy lane, and is not dealt to a Xeon for nine minutes where boburner takes 42 seconds.
4. **xinanjiang needs a hand at its switch.** It has no wake-on-LAN address.
5. **nasser runs hot.** It was held for heat 155 minutes in 5.4 hours. It needs its fans and paste looked at before it is counted as a whole machine.
6. **The families do not reach D2's or D3a's code.** Six identical reads across three game versions, against a census in which the alarm changed 52 of 55 seeds. A family with a pillbox under fire and a teammate in reach would test the alarm. One where a pillbox kills twice would test veterancy.
7. **The gauntlet should read a new file soon after it lands**, not at the next nightly. One way: a gauntlet once per new game version, as the families are made once per head.
8. **A families run should take a chosen weight set** (`new families set=…`), so a read like D1's does not depend on the planner happening to replay its own line.
9. **treadcore's branch `g17-reach` is still unpushed** (Winning Scalars, 20 November [7]). Its report number, LR 159, has since been taken on main by D0, so it needs a new number and Paul's word before it lands.

<!-- form:s12 -->

!html(placement-fleet/form/s12.html)

<!-- /form:s12 -->

<!-- form:data -->

## Test Data and Simulations

Everything was read from the grove queue's own files and treadcore's git, by placement_fleet.py at 21:47 on 2 December and again at 08:04 on 3 December. Fifteen placement reads (runs=20, grid=2, one job a file, every one rc 0) were timed from the ask to the job's start and through the job's own run, and each run's placement.tsv and placement-sites.tsv were kept. Every job the fleet finished from 16:24 to 21:47 was counted by machine. Each commit's site tables were fitted by treadcore's fit-siting.py, taken from that commit, and checked row by row. Three censuses each played 55 seeds three times, the trial on each team in turn; their margins were read beside the count of seeds whose three games differed. The families of six heads were read as the queue made them.

| Census | Trial, against the defaults | Games | Margin | Seeds changed (scores) |
|---|---|---|---|---|
| r0361 | place_scored = 0 | every map, 900 s | −0.01 ± 0.02 | 2 of 55 |
| r0363 | place_scored = 0 | five castle maps, 1800 s | +0.00 ± 0.00 | 1 of 55 |
| r0364 | answer_base = 0 | every map, 900 s | +0.98 ± 1.31 | 52 of 55 |

!html(placement-fleet/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the seed counts in the table above (Sections VI to VIII), and Fig. T2 a replay of the mean regrets in Table II. The report's computed figures are the weight exposure would need to rank P2's best site first, w > 0.4375 ÷ 0.0625 = 7 for the first pillbox and 5.5 for the second (Section V), and the leave-one-out reads of Table IV, each file fitted on the other two. The dilution of a census margin, M = (n ÷ N) × D, is the relation Pass 3 writes for the report's intention-to-treat reading (Section VI).

<!-- /form:data -->

## References

[1] treadcore, *The Placement Planner and Its Oracle (D4a)*, check-in report CI-107 and LAB-REPORT-BRAIN section 160, 2 December 2026.

[2] treadcore, *LR 161: the castle's road pillboxes by the planner (D4b): confirmed, ships on, seldom exercised*, commit 70561c4, 2 December 2026.

[3] orrery, *The placement oracle as a harness kind: fleet-queue.py new placement runs= grid= files=*, commit 53d2e3a, 2 December 2026.

[4] orrery, *The Share and the Wire: calber's Array over NFS, and the Home Network Mapped*, lab report, 7 November 2026.

[5] M. Stone, "Cross-validatory choice and assessment of statistical predictions," *Journal of the Royal Statistical Society: Series B (Methodological)*, vol. 36, no. 2, pp. 111–147, 1974.

[6] J. D. Angrist, G. W. Imbens, and D. B. Rubin, "Identification of causal effects using instrumental variables," *Journal of the American Statistical Association*, vol. 91, no. 434, pp. 444–455, 1996.

[7] orrery, *Winning Scalars: The One Dial That Wins, the Test That Held It, and the Island a Migrant Emptied*, lab report, 20 November 2026.

[8] treadcore, *LR 162: metal, the forge and the pillbox's mods (D1, game 10)*, commit aa0dc28, and *D1 confirmed*, commit 2dce723, 2 December 2026.

[9] treadcore, *LR 163: a pillbox's kills: credit, veterancy and the bounty (D2, game 11)*, commit 90c0a2c, and *D2 confirmed*, commit e2474c3, 3 December 2026.

[10] treadcore, *LR 164: the base calls: the alarm and its answer (D3a, game 12)*, commit d441a6f, 3 December 2026.
