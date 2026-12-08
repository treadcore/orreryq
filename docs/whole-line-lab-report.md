# The Whole Line: How the Fleet's Work Reaches treadcore, and What Stops It

*Paul Richeson · Lab Report — IEEE Format · 1 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: [`difficulty-lab-report`](difficulty-lab-report.html) (the bars), [`algorhythm-lab-report`](algorhythm-lab-report.html) (the transform), [`cuda-hybrid-lab-report`](cuda-hybrid-lab-report.html) (crucible), [`analysis-lab-report`](analysis-lab-report.html) (the figures in Results), [`brain-versions-lab-report`](brain-versions-lab-report.html) (A/B). In treadcore: [CENSUS.md](https://github.com/treadcore/treadcore/blob/main/documentation/CENSUS.md), [LEARNING-DESIGN.md](https://github.com/treadcore/treadcore/blob/main/documentation/LEARNING-DESIGN.md), [BRAIN-MAP.md](https://github.com/treadcore/treadcore/blob/main/documentation/BRAIN-MAP.md).

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(whole-line/form/seal.html)

**TL;DR.** Of the fleet's nine training methods, only the dial search and A/B reach treadcore today, through the numbers in weights.rs. Half of all promotions ever requested, 7 of 14, failed at the brain's unit tests and none at a family; a patch to six tests, now on treadcore's main, let the next candidate through.

**Question.** How does each of the fleet's training methods connect back to treadcore, and what stops its work from reaching the game?

**Summary.** The grove fleet runs about 114 machine-hours of work a day across nine training methods, 105 of them on the dial search and A/B, and only those two reach the game: treadcore's rules read about 120 numbers and 18 switches from weights.rs, the fleet's one road in. The transform stops at a file the game cannot read; crucible's GPU islands, 7.5 hours a day, evolve nets of 32 inputs and 3 outputs that have no road to treadcore's 143 senses; imitation nets play only in the census, because the client never loads a net. Half of all promotions ever requested, 7 of 14, failed at the brain's unit tests and none at a family: tests that asserted a default the fleet had moved. A patch to six tests in three files, with which all 134 pass, went to treadcore's main, and w4540 then passed the tests that had stopped it. The red bar of 2,429 "failed or stopped" jobs was mostly 2,124 jobs retired before they ran, and no family job has ever failed. The difficulty now lives in thirteen values; a simulation calibrated to the run (86 trials an hour against 85 measured) set the ease at 2.6, a held-out z of 0.40, about one generation every 37 minutes for +4.6 a day, under a ceiling of 2.75. The anchors show three promotions' work: the defaults from before r0060 read -5.87 +/- 0.66 against today's. The whole record, 3.82 GB in 173,018 files, packed into one 393 MB pack, 9.7 to 1, and read back with 0 differences.

!html(whole-line/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. The same day, 1 November, *Eight Named Minds* built two pieces that Sections VI, VII and XI found missing: the game now reads a transform, so a learned override can ship and moving the patch slider no longer stops a game; and a champion from crucible's GPU islands plays in real matches, through an adapter that builds its 35 inputs from what a tank can see, rather than through the clone Section VI-E proposed. *The Double Report*, also of 1 November, records that generations 1 to 4 were then undone by an anchor read on noise, after which an anchor must clear the proof's z of 3. On 2 November, *The Day's Difference* added a lint that fails any brain test asserting on the defaults without setting a weight by name, so the commonest promotion failure of Section IV-A cannot recur unnoticed, and a flag with which the game seats a learned net from a file as its bots. On 13 November, *Always Forward* found that the line had not gained since 6 November, and *Old Decisions, Reopened* set the ease and its ceiling both to 0.5, a held-out bar of z 2.5, so the ease no longer moves; made the first read 150 seeds instead of 55; and replaced the anchor reads with the yardstick.

<!-- /form:update -->

**Abstract.** The grove fleet runs about 114 machine-hours of work a day across nine training methods, and the person who owns it could not say how they connect to the game. This report draws the connection, stage by stage, with what each stage takes, gives, simulates and adds to treadcore. Only the dial search and A/B reach the game today. The transform stops at a file the game cannot read. Crucible's GPU islands stop earlier: their nets have different senses and outputs, and no road leads from them to treadcore. Imitation nets play only in the census, because the client never loads a net.

<!-- form:g1 -->

!html(whole-line/form/g1.html)

<!-- /form:g1 -->

<!-- form:b1 -->

!html(whole-line/form/b1.html)

<!-- /form:b1 -->

The history answers a question nobody had asked. Half of all promotions ever requested (7 of 14) failed, every one at the brain's unit tests and none at a family. The last two were passes under the new ratchet, stopped by tests that read defaults they were meant to be independent of. A patch to six tests fixed them, on main as treadcore `1b14192`, and the first candidate it freed then passed its tests. No family job has ever failed. The red segment on the Queue page that reads like failure was 96% retired jobs, nearly all of which never ran. *[Correction, 7 December 2026: The table in Section IV-B does not give 96%. The jobs stopped with an overtaken generation, which never ran, are 2,124 of the bar's 2,429, which is 87%; all 2,270 stopped jobs (2,124 + 146) are 93%; and no group of the table's rows comes to 96%.]*

<!-- form:g2 -->

!html(whole-line/form/g2.html)

<!-- /form:g2 -->

We moved the difficulty into thirteen values a person can change, simulated what they buy, and applied two to the live run: ease 2.6 (held z 0.40) and a ceiling of 2.75. Every screen now explains itself in a panel collapsed by default, the queue says why each job is there, and a new Flow, Timeline, Queued and Values sit in the Queue chapter's column. Every generation now writes its own record, and the raw record packs for disc or release. A trial that passed on the defaults a generation replaces now gets another read rather than being thrown away.

<!-- form:g3 -->

!html(whole-line/form/g3.html)

<!-- /form:g3 -->

**Index Terms:** data flow, sequential testing, generational search, heuristic evaluation, training records, residual learning.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Lots of computers in the house play a tank game against each other all day. They are looking for better ways for the game's tanks to play. Many helpers have ideas, but only one kind of idea can get into the real game today: new numbers for the rules the tanks follow. Each idea must win many games against the way the tanks play now, and then win again on games it has never seen. Then the game's own checks must say yes. Half of the ideas that won were stopped anyway, by checks that only looked for an old number, like a teacher marking an answer wrong because it is not the one in the book. We fixed those checks, and the next good idea went through. Some helpers, like the very fast cards that run tiny tank battles, still have no road into the game. (Figs. P1 and P2.)

!html(whole-line/form/pass1.html)

**For everyone.** The grove fleet spends about 114 machine-hours a day on nine training methods. Treadcore's bots play by hand-written rules that read about 120 numbers and 18 switches from one file, weights.rs: the fleet's only road into the game. The dial search proposes new numbers; A/B flips switches. The census plays each proposal against today's defaults on seeds, starting worlds played three times so that each team takes the trial seat once. A cheap first read comes first; a strong trial is read on, then once more on seeds no search saw, the held-out read. A pass must then clear the brain's unit tests and the families, short set pieces with floors, before every machine builds it. Half of all promotions ever asked for, 7 of 14, failed at those unit tests, none at a family. The transform, crucible's GPU islands and the imitation nets have no road yet: the game cannot load a net. (Figs. P3 and P4.)

!html(whole-line/form/pass2.html)

**For the engineer.** A seed is one world played three times; its reading is dᵢ = aᵢ − bᵢ, where aᵢ is the trial team's score a seat on seed i and bᵢ the baseline's. Over n seeds, a read's mean is m = Σdᵢ ÷ n and its standard error se ≈ σ ÷ √n, where σ is a seed's swing, about 9.5 a seat; its z = m ÷ se, so w4602's first read, 2.58 ± 1.51, is z 1.71. Section V's table obeys h = 3.0 − E, where h is the held-out z bar and E the ease; E = 2.6 gives h = 0.40, and each generation takes 0.05 off E. The simulator draws a trial's true worth from a normal distribution of mean μ = −0.65 and spread τ = 0.45, at 9,000 seeds an hour: 86 trials an hour against 85 measured. A pass then needs all 134 brain tests and every family floor. (Figs. P5 and P6.)

!html(whole-line/form/pass3.html)

<!-- /form:passes -->

## I. What was asked

<!-- form:map1 -->

!html(whole-line/form/map1.html)

<!-- /form:map1 -->

Paul, 1 November, quoted because each clause became a section:

> "We want to write reports about each of our training methods. Specifically, I want to streamline, to unify the approach of all the features in this fleet ... I want to store all this training information: GitHub, or maybe burned compressed media. I want snapshots and generations. I specifically want to conceptualize the idea of data flow from each of the modules. I don't understand how they all connect back to treadcore ... We should see diagrams and Gantt-style scheduling, connecting back to a timeline for the past and a Gantt chart of scheduled tasks. Also, on the queue, write a blurb about why the item is in the queue ... We have way too many screens, or at least, I need an explanation on each screen (collapsed by default) ... We want full heuristic analysis."

<!-- form:s1 -->

!html(whole-line/form/s1.html)

<!-- /form:s1 -->

<!-- form:b2 -->

!html(whole-line/form/b2.html)

<!-- /form:b2 -->

And while this was being written:

> "I see the Crucible, GPU islands, is its own thing. How can we improve the generations? Perhaps the Crucible is like the Families? Is there a difficulty adjustor that we can use to make it so families can be at an optimal or greater frequency? ... I'm seeing lots of families fail in the history ... Is its NetBrain used as optional imported net weights into treadcore? ... We can also run multiple and mix, or alternate between using sources of instructions, by computing both."

<!-- form:g4 -->

!html(whole-line/form/g4.html)

<!-- /form:g4 -->

The answers, in order: Section II, the connection. Section III, a report on each method. Section IV, what the history says. Section V, the values. Section VI, families and crucible. Section VII, one approach, check-ins and netlets, and mixing brains. Section VIII, storage. Section IX, the screens and the heuristic analysis.

<!-- form:g5 -->

!html(whole-line/form/g5.html)

<!-- /form:g5 -->

## II. How the pieces connect

<!-- form:map2 -->

!html(whole-line/form/map2.html)

<!-- /form:map2 -->

Treadcore's bots play by rules: `commander.rs`, `tactics.rs`, `crew.rs`, `fleet.rs`. Those rules read about 120 numbers and 18 switches from `weights.rs`, and that file is the fleet's only way into the game today. Everything else is either a way of choosing those numbers or a thing that has not got a road yet.

<!-- form:s2 -->

!html(whole-line/form/s2.html)

<!-- /form:s2 -->

!html(whole-line/fig-flow.html)

**Read it as a loop.** The fit proposes a set of dials. The census plays it against today's defaults. If it survives the reads, its numbers become a commit, every machine builds it, and that commit becomes the baseline the next trial is read against. Nothing here trains a net: the search is a Monte Carlo experiment on a hand-written program.

<!-- form:g6 -->

!html(whole-line/form/g6.html)

<!-- /form:g6 -->

<!-- form:b3 -->

!html(whole-line/form/b3.html)

<!-- /form:b3 -->

**The census is the instrument.** One seed is one starting world, played three times so that each team takes the trial seat once. Every bot is a full brain and no person plays: 15 minutes of game time, three respawns, on eleven maps. The reading is the trial team's score a seat less the baseline's, and both meet the same start, so most of a map's luck cancels. A seed still swings about 9.5 a seat, which is why every later stage exists.

<!-- form:g7 -->

!html(whole-line/form/g7.html)

<!-- /form:g7 -->

!html(whole-line/stages.html)

### A. One trial, moving

The Flow page on the Queue chapter shows these numbers live. A trial called w4602 went like this at 09:32 to 10:31 on 1 November: a draw from the fit that moved many dials; first read on macmini, +2.58 +/- 1.51, z +1.71; three reads on, on saskatchewan, calber and boburner, the pool holding near z 2; then 400 unseen seeds on jaguaribe, -0.22 +/- 0.49. It looked strong for 187 seeds and was nothing. That is the reason for a held-out read.

<!-- form:s3 -->

!html(whole-line/form/s3.html)

<!-- /form:s3 -->

!html(whole-line/fig-traces.html)

### B. The past and the schedule

!html(whole-line/fig-timeline.html)

!html(whole-line/fig-board.html)

The fine stripes on the left are the 90-second first reads. Long orange bars are held-out reads, at about 13 minutes each. The pink ones are the line's proof. The gap near 07:15 is the keeper's restart for the ratchet.

<!-- form:s4 -->

!html(whole-line/form/s4.html)

<!-- /form:s4 -->

## III. A report on each training method

<!-- form:map3 -->

!html(whole-line/form/map3.html)

<!-- /form:map3 -->

Each is a proposer of something the game might use. The verdict at the end of each is what it adds to treadcore today.

<!-- form:s5 -->

!html(whole-line/form/s5.html)

<!-- /form:s5 -->

### A. The dial search

**Method.** `suggest.py` fits the ledger of every census and draws from what the fit does not yet know, keeping each number inside `RANGES`. The sequential census reads it. **Conditions.** Whole matches of bots, on all eleven maps. **Spend.** 105 of the day's 114 hours, with A/B. **Result.** First reads since the current defaults average z +0.18, with 59% at or above zero. **Report:** [difficulty](difficulty-lab-report.html). **Adds:** the numbers in `weights.rs` and `tactics.rs`, and so how every bot plays. *Reaches the game.*

<!-- form:s6 -->

!html(whole-line/form/s6.html)

<!-- /form:s6 -->

### B. A/B versions

**Method.** Every switch flipped and every choice's other versions, each generation: 37 today. **Conditions.** The same census. **Result.** A/B reads worse at first, z -0.80 with 30% above zero, because most switches are on for a reason. But it has passed every real held-out read it reached since 31 October, three of three. The single-change trials also make the cleanest commits: w4399 and w2087, the last two generations, each changed one thing. **Report:** [brain versions](brain-versions-lab-report.html). **Adds:** which functions run. *Reaches the game.*

<!-- form:s7 -->

!html(whole-line/form/s7.html)

<!-- /form:s7 -->

### C. Families

**Method.** Set pieces, not matches: a duel in the open, a raid on a guarded base, a rolling tank under two shells. Nine families, 6,600 runs, 33 seconds in all, each with a floor. **Result.** See Section VI. **Adds:** a veto, so that the average cannot rise by trading away a skill. *Reaches the game by what it refuses.*

<!-- form:s8 -->

!html(whole-line/form/s8.html)

<!-- /form:s8 -->

### D. Anchors and the proof

**Method.** After a generation, the defaults from three generations back are read as a trial. Each hour, main's values are read against the line. **Result.** The clearest good news in this report. The defaults before r0060 read -5.87 +/- 0.66 and -5.40 +/- 0.67 against today's; those before r0062 read -4.08 +/- 0.66 and -3.42 +/- 0.64. Those gaps are three promotions' work, measured on seeds no search saw, and they are a far larger signal than any single generation's read. The proof, by contrast, reads the one carried generation at -0.14 +/- 0.16 against main: no difference yet. **Adds:** the correction and the gate. *Decides what reaches the game.*

<!-- form:s9 -->

!html(whole-line/form/s9.html)

<!-- /form:s9 -->

### E. The transform

**Method.** A residual net over the rules' Move: it reads the senses, the biorhythm and the rules' own answer, and may move the point if it is confident. All zeros is the brain as it was. SPSA moves all 942 numbers by one noisy census a step. **Conditions.** The census with the patch switched on. **Spend.** About half an hour a day. **Result.** Six steps today read between -3.72 and +4.97 with errors near 2: noise, as expected this early. **Report:** [Algorhythm](algorhythm-lab-report.html). **Adds:** nothing yet. *The census reads the slot; the game has no file for it.*

<!-- form:s10 -->

!html(whole-line/form/s10.html)

<!-- /form:s10 -->

### F. Crucible's GPU islands

**Method.** 2,048 small nets per island duel on the card, 128 episodes and 100 generations a segment, with champions passed between islands. **Conditions.** Its own arena: 64 x 64, six pillars, twelve rays, one shell each. A net of 32 inputs and 3 outputs. **Spend.** 7.5 hours a day today, on cards that do 400 to 580 million tank-steps a second. **Report:** [one source, two CUDAs](cuda-hybrid-lab-report.html). **Adds:** nothing. *No road.* See Section VI.

<!-- form:s11 -->

!html(whole-line/form/s11.html)

<!-- /form:s11 -->

### G. Imitation: record, train, school, gauntlet

**Method.** Recorded rule-brain matches teach a net of about 16,000 numbers, then it is examined. **State.** Dormant since 30 October: the rotation now holds only the transform. **Result.** The learned tank is about 20 a seat behind the rules. **Report:** [a CUDA node](cuda-node-lab-report.html), [LEARNING-DESIGN](https://github.com/treadcore/treadcore/blob/main/documentation/LEARNING-DESIGN.md). **Adds:** `nets/bc2.bin`, seated by the census. *The client never loads a net.*

<!-- form:s12 -->

!html(whole-line/form/s12.html)

<!-- /form:s12 -->

### H. Whole-brain sweeps

Switches, parts, a census of the best, round robin: each part alone against the defaults. **State.** Dormant since 29 October, with the A/B doing the same job continuously. **Adds:** readings the fit can use through the ledger.

<!-- form:s13 -->

!html(whole-line/form/s13.html)

<!-- /form:s13 -->

### I. Older searches

SPSA and `tune` over a chosen few dials. **State.** Dormant since 29 October. They are duplicates of the fit in purpose, and the fit has the better record. **Adds:** nothing the fit does not. They should stay asleep, and their runs stay available by hand.

<!-- form:s14 -->

!html(whole-line/form/s14.html)

<!-- /form:s14 -->

### J. Duplication, plainly

There is one real duplication left: three dormant ways of searching dials. The live methods do not overlap. But the CPU lanes and the GPU lanes are not one brain. The CPU search is a hand-written program being tuned, and the GPU search is a different creature in a different world.

<!-- form:s15 -->

!html(whole-line/form/s15.html)

<!-- /form:s15 -->

!html(whole-line/fig-hours.html)

## IV. What the history says

<!-- form:map4 -->

!html(whole-line/form/map4.html)

<!-- /form:map4 -->

!html(whole-line/fig-promotions.html)

<!-- form:s16 -->

!html(whole-line/form/s16.html)

<!-- /form:s16 -->

### A. Half of all promotions stopped at a test

| Asked | Candidate | Ended | Why |
| --- | --- | --- | --- |
| 28 Oct 10:12 | @strongest | failed | `default_weights_are_todays_constants` |
| 29 Oct 14:06, 16:19 | w1198, twice | failed | the tests; `the_square_law` |
| 29 Oct 14:17 | w1266 | failed | `a_capped_castle_fills_then_lines_the_road` |
| 30 Oct 12:57 | w1656 | failed | `a_switch_comes_back_and_a_slider_keeps_the_target` |
| 1 Nov 09:54 | w4540 | failed | `with_bio_off_there_is_no_wave_at_all` |
| 1 Nov 10:31 | w4616 | failed | `a_slider_steps_and_steps_back`, `smooth_is_a_weight_...` |

*[Correction, 7 December 2026: Fig. 6, above, counts 8 promotions that became generations and 8 that failed, 16 asked; this table, the abstract and Section VIII count 7 failures of 14 asked, and seven generations. The two counts disagree.]*

<!-- form:s17 -->

!html(whole-line/form/s17.html)

<!-- /form:s17 -->

These tests are not catching bad brains. They call `Settings::default()` and then assert a number, so when the fleet moves that default the test fails. [brains.md](brains.md) already gives the rule: "If an existing test pins a number the choice moves, give that test the number it was written for." The last failures break that rule. **Any trial that moves `alpha` cannot promote, and 65 of the last 177 fit draws (37%) move it.** The seven failures hit six different tests, so fixing them one failure at a time is slow: each costs a passed candidate. *[Correction, 7 December 2026: The table above names seven different tests across the seven failures, not six: one in each of five rows, and two in the row for w4616.]*

<!-- form:g8 -->

!html(whole-line/form/g8.html)

<!-- /form:g8 -->

<!-- form:b4 -->

!html(whole-line/form/b4.html)

<!-- /form:b4 -->

The patch is small edits to tests alone, in [`whole-line/treadcore-test-pins.patch`](whole-line/treadcore-test-pins.patch). We applied it to a scratch copy of 9d438c8 with both failed candidates' values and ran the brain's tests: 134 passed, 0 failed.

<!-- form:g9 -->

!html(whole-line/form/g9.html)

<!-- /form:g9 -->

Because the failures keep finding new tests, we then looked for all of them at once: every number that the search may move, 107 of them, moved 7% together, inside `RANGES`. That found three more pinned tests before they could stop a candidate: `the_posture_leans_the_ladder`, `a_fleet_crosses_a_bridge_in_file` and `a_switch_comes_back_and_a_slider_keeps_the_target`. *[Correction, 7 December 2026: The last of these three is also the test the table in Section IV-A shows stopping w1656 on 30 October, so it had already stopped a candidate.]* The patch fixes those too, six tests in three files, and with it all 134 pass at +7% and with both candidates' values. Moving everything together by -40% or +50% still fails 5 and 3 tests, among them `every_scenario_holds`. We left those alone: a brain with every dial that far out may really be a different brain, and that is what those tests are for.

<!-- form:g10 -->

!html(whole-line/form/g10.html)

<!-- /form:g10 -->

**Applied, 1 November, at Paul's word ("Commit. Push. Implement."), as treadcore `1b14192`.** Main moving did the rest with no hand on it: the planner replayed the line on top of it as 62f5a00 and retried both stopped candidates, and `w4540` went through the tests that had stopped it. A failure like these can still come from a test nobody has found, so the Board now marks any stopped promotion as blocked and next essential.

<!-- form:g11 -->

!html(whole-line/form/g11.html)

<!-- /form:g11 -->

### B. Why the red bar looked like failure

The Queue page drew "2,429 failed or stopped" in one red bar. Here is what it held:

| | Jobs | Hours spent | What it is |
| --- | --- | --- | --- |
| Stopped, first reads and reads on | 2,124 | 0.2 | queued for a generation that was overtaken: they never ran |
| Stopped, other | 146 | 13.5 | builds, held-out reads, whole runs, and what a person or a restart stopped |
| Failed, first reads and reads on | 112 | 4.2 | the job exited 0 on nearly all; 108 of the fleet's failures are on saskatchewan and columbia, where SSH penalties hit, so most likely results that could not be fetched |
| Failed, GPU segments | 40 | 0.1 | no machine named on nearly all: not started or stopped with the queue |
| Failed, promotions | 7 | 0.1 | Section IV-A |
| **Failed, families** | **0** | 0 | |

The bar now draws retired apart from failed, in gray.

<!-- form:s18 -->

!html(whole-line/form/s18.html)

<!-- /form:s18 -->

### C. What a generation throws away

Each generation discards every read on the old defaults. When r0069 landed at 08:18, two held-out reads in progress would have passed: w4398 at z 0.83 and w4424 at z 1.07. The 2,124 retired jobs above are the same effect, cheaply. It matters more the faster generations come: at one every 30 minutes, a trial that needs 25 minutes of reads rarely finishes. **This limits the pace, and the simulation in Section V does not model it,** so its pace figures are optimistic.

<!-- form:s19 -->

!html(whole-line/form/s19.html)

<!-- /form:s19 -->

<!-- form:b5 -->

!html(whole-line/form/b5.html)

<!-- /form:b5 -->

So a generation now carries what it would have lost. `carry_passes` takes up to three trials that passed on the defaults the last generation replaced, strongest first, and gives each one read on the new ones, ahead of the search. Only one generation back, because a read says less as the defaults drift. Run against the live queue, it chose exactly `w4424` and `w4398`.

<!-- form:g12 -->

!html(whole-line/form/g12.html)

<!-- /form:g12 -->

### D. The funnel, at the current defaults

In the 2.5 hours from 08:20: 212 first reads, 139 reads on, 10 held-out reads. Of 121 trials decided, 113 were dropped and 8 passed the read-on bars. Of the real held-out reads, 2 passed, and tests stopped both. No generation was carried in that time. Without the test failures, the same passes would have come 98 and 37 minutes apart.

<!-- form:s20 -->

!html(whole-line/form/s20.html)

<!-- /form:s20 -->

## V. The values

<!-- form:map5 -->

!html(whole-line/form/map5.html)

<!-- /form:map5 -->

Every number that sets the difficulty, and how much is carried, now lives in one table, [`tools/plans/line.json`](../tools/plans/line.json), and is changed by the Values page, by `tools/fleet-tune.py QUEUE KEY VALUE`, or by hand in `QUEUE/tuning.json`. A change is live at the next plan, about a minute, and restarts nothing. Each is held to its range at the button, in the tool and in the planner. A broken file means the defaults, never a stopped plan.

<!-- form:s21 -->

!html(whole-line/form/s21.html)

<!-- /form:s21 -->

!html(whole-line/values.html)

### A. What they buy

`tools/plans/difficulty-sim.py` now takes this game's noise and the read-on limit. The prior had to be calibrated, because fitting it to first reads (N(-0.14, 1.03)) gave one generation every 11 minutes, which the run plainly does not do: outliers such as the anchors inflate the spread. N(-0.65, 0.45) at 9,000 seeds an hour reproduces 86 trials an hour against the 85 measured, and a pass rate of 7% against 6%; it gives 20% at the held-out read against two of five measured, a handful.

<!-- form:s22 -->

!html(whole-line/form/s22.html)

<!-- /form:s22 -->

!html(whole-line/fig-sim.html)

| Ease | Held z | One every | Truly worse | Gain a day |
| --- | --- | --- | --- | --- |
| 2.0 | 1.00 | 86 min | 25% | +3.8 |
| 2.2 | 0.80 | 65 min | 29% | +4.0 |
| 2.4 | 0.60 | 48 min | 35% | +3.7 |
| 2.5 | 0.50 | 44 min | 42% | +2.6 |
| **2.6** | **0.40** | **37 min** | **37%** | **+4.6** |
| 2.75 | 0.25 | 34 min | 45% | +2.1 |
| 3.0 | 0.00 | 26 min | 49% | +1.1 |

The Monte Carlo error on these is large enough that 2.5 and 2.6 are not really different. The shape is what to trust: the gain holds to about 2.6, then falls.

<!-- form:g13 -->

!html(whole-line/form/g13.html)

<!-- /form:g13 -->

Raising the read-on limit from 0.5 to 0.75 or 1.0 bought no gain at any ease, so it stays at 0.5.

<!-- form:g14 -->

!html(whole-line/form/g14.html)

<!-- /form:g14 -->

### B. What was applied to the run

Applied at about 10:40 and read back from the planner's own state:

- **Ease now 2.6**, held z 0.40. This is the fastest setting that gives up no gain. From here each generation takes 0.05 off.
- **Ease ceiling 2.75**, down from 3.0. At 3.0, a generation can pass on no evidence at all, and half are truly worse.

<!-- form:s23 -->

!html(whole-line/form/s23.html)

<!-- /form:s23 -->

Everything else stays where you set it: 0.05 harder each generation, and four hours dry before easing.

<!-- form:g15 -->

!html(whole-line/form/g15.html)

<!-- /form:g15 -->

<!-- form:b6 -->

!html(whole-line/form/b6.html)

<!-- /form:b6 -->

**About half an hour is not reachable through the bars alone.** The simulation reaches 30 minutes only at an ease near 2.75 with the read-on limit raised, where gain falls to +1.2 a day. The honest expectation is 35 to 50 minutes, and whether the carry improves on it is not yet measured.

<!-- form:g16 -->

!html(whole-line/form/g16.html)

<!-- /form:g16 -->

## VI. Families and crucible

<!-- form:map6 -->

!html(whole-line/form/map6.html)

<!-- /form:map6 -->

<!-- form:s24 -->

!html(whole-line/form/s24.html)

<!-- /form:s24 -->

### A. Are families failing?

No. Across 130 family verdicts on record, 2 were UNDER, both on the defaults and both one family, a raid on a guarded base at 70.2% against a floor of 75%. You lowered that floor to 65% on 30 October. All 62 of the fleet's candidates hold every floor. What looked like family failure was the tests and the red bar of Section IV.

<!-- form:s25 -->

!html(whole-line/form/s25.html)

<!-- /form:s25 -->

| Family | Mean held | Floor | Margin in errors |
| --- | --- | --- | --- |
| a duel in the open | 85.5% | 55% | 16 |
| a raid on a guarded base | 71.6% | 65% | 3.5 |
| a tank under a ready gun | 81.4% | 80% | 1.2 |
| a rolling tank under two shells | 99.3% | 99% | 1.0 |
| five others | 99.8 to 100% | 95 to 99% | 3.5 or more |

### B. Should families have a difficulty adjustor?

**No, and none was built.** An adjustor would make floors easier to pass, and the floors are not what stops anything. It would save nothing: all nine families together cost 33 seconds, about 0.1 hours a day (Fig. 5). The floors are also your decision, in the scenario files. Two sit close, a ready gun and two shells, and those are the first to watch if a family ever does begin to fail.

<!-- form:s26 -->

!html(whole-line/form/s26.html)

<!-- /form:s26 -->

### C. Can the beginning success rate improve?

Yes, and the bars are the wrong lever, because Section V shows the read-on limit buys nothing. In order of what each would buy:

1. **The test patch, done.** More than a third of fit draws became promotable at once.
2. **Carry a pass across a generation, done.** A trial that passed on the replaced defaults gets a held-out read on the new baseline. It covers held-out passes only: a trial still in its reads on when a generation lands is still dropped. Its gain is not yet measured.
3. **Test before the long read.** Running the tests before a 13-minute held-out read would save a read each time they fail. After the patch they should rarely fail, so this comes after it.
4. **Keep the proposers as they are.** Fit draws lead at first read and A/B leads at held-out read, so neither should crowd out the other. Moving families earlier would save nothing, since they almost never fail.

<!-- form:s27 -->

!html(whole-line/form/s27.html)

<!-- /form:s27 -->

### D. Is crucible like the families?

They are opposite in role, and the difference is useful. A family is a **veto**: a cheap fixed test on the game's own simulation that can only say no. Crucible is a **proposer**: an enormously fast search in another world that cannot yet say anything about this one.

<!-- form:s28 -->

!html(whole-line/form/s28.html)

<!-- /form:s28 -->

<!-- form:b7 -->

!html(whole-line/form/b7.html)

<!-- /form:b7 -->

The likeness points to the way to join them. A family is a short scene on the real simulation with a pass rate, so **the families are the natural exam for a bridged net,** and later the natural curriculum. Dueling skill from crucible, cloned into a net with treadcore's senses, could be read first against `a-duel-in-the-open` and the shell families, in 33 seconds, long before it faces a census. That is a far cheaper first read than any it has now.

<!-- form:g17 -->

!html(whole-line/form/g17.html)

<!-- /form:g17 -->

### E. Is crucible's net an optional import for treadcore?

**No, and it cannot be yet.** The two have nothing in common but the word:

| | crucible's net | treadcore's `Net` |
| --- | --- | --- |
| Reads | 32: twelve rays, bearing, speed, hit points, reload | 143 senses of the real game |
| Decides | 3: turn, throttle, fire | 42 scores across seven action heads |
| World | an empty arena, a duel | bases, drones, depots, mines, teams |
| Used by | crucible | `NetBrain`, in the census, the tests and the trainer |

Treadcore's own `NetBrain` is not an option for players either: the client has no way to load a net. **So the sliders move dials today, not brains.** The `model` and `patch` rows do appear in the `U` page, as every weight does, and that looks like a bug to fix: from reading `patch.rs`, moving `patch` above 0 asks for `CENSUS_PATCHES`, which a player's machine does not have, and it panics. We read this and did not run it. The design in [brains.md](brains.md) is a bridge: play a champion as a teacher inside an arena with treadcore's senses, and clone it into a treadcore net (behavior cloning, as `bc1` was made). The result goes in slot 7 and is read like anything else.

<!-- form:s29 -->

!html(whole-line/form/s29.html)

<!-- /form:s29 -->

Expect little at first. A clone learns to duel, and the census scores a whole game. Its likeliest use is a patch or a role rather than a whole brain.

<!-- form:g18 -->

!html(whole-line/form/g18.html)

<!-- /form:g18 -->

## VII. One approach

<!-- form:map7 -->

!html(whole-line/form/map7.html)

<!-- /form:map7 -->

<!-- form:s30 -->

!html(whole-line/form/s30.html)

<!-- /form:s30 -->

### A. Every method is a proposer

!html(whole-line/fig-unified.html)

The unification is one sentence: **a method's only job is to produce something the census can seat, and the same road judges all of them.** The dials already work this way. The transform and the nets become the same once the game can load a slot. The rule costs no new process, and it makes the GPU question precise: not "how do we use the GPUs" but "what can crucible hand to the check-in?"

<!-- form:s31 -->

!html(whole-line/form/s31.html)

<!-- /form:s31 -->

### B. Check-ins and netlets

A **check-in** is one proposal entering the road, one record: what it is (a weights file or a slot), its hash, who proposed it (fit, A/B, SPSA, crucible segment), its parent generation, each read, and how it ended. Today those facts are spread across the job, the `results/` directory and the run's state. `plan/pipeline.json`'s `traces` assembles them for the last eight, and the generation record keeps them for what is promoted. The step left is to write one for every trial at its end.

<!-- form:s32 -->

!html(whole-line/form/s32.html)

<!-- /form:s32 -->

<!-- form:b8 -->

!html(whole-line/form/b8.html)

<!-- /form:b8 -->

A **netlet** is a small learned part with one job: a slot file and a manifest naming its inputs, outputs, parent and evidence. The transform is the first: 942 numbers, all zeros meaning the brain as it was. The rule that makes netlets safe to keep adding is the transform's own: **a netlet that does nothing costs nothing and changes nothing,** so the census can read it as it reads any dial. One could steer retreats, another aim mortars. Each is promoted or dropped alone.

<!-- form:g19 -->

!html(whole-line/form/g19.html)

<!-- /form:g19 -->

### C. Mixing brains: computing both

!html(whole-line/fig-mix.html)

Your idea fits the house rule, "either/or is a scalar". There are four ways to do it, cheapest and most honest first:

- **C, override when sure, is built:** the patch. The rules decide and a net may move their point past a confidence bar. Since the net can only be worse by moving something, the census reads the risk directly.
- **A, by seat, is built for the census:** `roles` and `model` choose per team. It wants one more step to choose per tank, and no game path yet.
- **B, alternate,** a tank following one source and then the other on a slow clock, is new. The biorhythm's clock would serve. It is cheap to compute and gives the game some variety, which a person may enjoy even where the census shows no gain.
- **D, blend,** is new and has a limit. The rules produce a decision and the net produces 42 scores, so they cannot be averaged before the choice. They can be averaged afterward, at the Move's point, which is where the patch already acts. It does not apply to firing or building, which are yes or no.

<!-- form:s33 -->

!html(whole-line/form/s33.html)

<!-- /form:s33 -->

A net decision takes about 10 microseconds, so computing both costs little. Each needs a game-side slot first, which is the same gap again: **the game reading a slot is the one piece of work that unblocks netlets, mixing, the bridge, and player-selectable brains together.**

<!-- form:g20 -->

!html(whole-line/form/g20.html)

<!-- /form:g20 -->

### D. The order

1. The test patch. Done: treadcore `1b14192`.
2. Carry a pass across a generation. Done.
3. A game-side slot: the client loads a patch or net from a file, off by default. This is what makes the transform shippable.
4. The bridge from crucible to slot 7, with the families as its exam.
5. Mixing modes B and D as weights, then player sliders for them.

<!-- form:s34 -->

!html(whole-line/form/s34.html)

<!-- /form:s34 -->

## VIII. Storing the record

<!-- form:map8 -->

!html(whole-line/form/map8.html)

<!-- /form:map8 -->

!html(whole-line/fig-storage.html)

**Generations go in git.** `tools/fleet-archive.py QUEUE snapshot` writes one directory per generation with its values, evidence, families and commit, plus a list of every promotion including the failures. The planner now runs it whenever a promotion finishes. The seven generations so far, with the settings and ledgers, come to 1.2 MB, so years of this fit comfortably in a git repository.

<!-- form:s35 -->

!html(whole-line/form/s35.html)

<!-- /form:s35 -->

**Raw packs go on an SSD, then on release assets or disc.** `fleet-archive.py QUEUE pack bd25` writes what no earlier pack holds to `PACK-NNN.tar.xz`, closing each below a disc's size, with `MANIFEST.tsv` holding every file's sha256. `verify` reads every file back out and checks it.

<!-- form:g21 -->

!html(whole-line/form/g21.html)

<!-- /form:g21 -->

The whole record so far was packed and checked: **3.82 GB and 173,018 files went into one 393 MB pack, 9.7 to 1, in 25 minutes at low priority. Reading every file back found 0 differences.** It sits at `QUEUE/archive/packs/`, on this Mac only. The record grows by about 0.9 GB a day raw, or about 95 MB a day packed.

<!-- form:g22 -->

!html(whole-line/form/g22.html)

<!-- /form:g22 -->

<!-- form:b9 -->

!html(whole-line/form/b9.html)

<!-- /form:b9 -->

**GitHub or disc: both, for different things.** My recommendation:

| | Git repo | GitHub release asset | BD-R or M-DISC |
| --- | --- | --- | --- |
| Holds | generations, ledgers | packs | packs |
| Good at | diffing, searching, linking from reports | offsite copy, one link | a copy nothing can change, off any network |
| Limit | 100 MB a file; repos should stay small | 2 GB a file | 25 GB a disc; a person's time |
| Risk | a large repo is slow forever | a host's terms | a burner, and shelf life |

Those GitHub limits are as I know them; check them before relying on them. Both orrery and treadcore are **public** repositories, and the raw logs hold machine names, user names, addresses and paths. So the record belongs in a separate **private** repository, and packs should not be published as they stand. Nothing has been sent anywhere.

<!-- form:g23 -->

!html(whole-line/form/g23.html)

<!-- /form:g23 -->

The manifest is what makes a disc trustworthy decades on: it needs only `tar` and `sha256sum`. At this rate a 25 GB BD-R holds about eight months, and today's pack would fit on a CD.

<!-- form:g24 -->

!html(whole-line/form/g24.html)

<!-- /form:g24 -->

## IX. The screens

<!-- form:map9 -->

!html(whole-line/form/map9.html)

<!-- /form:map9 -->

<!-- form:s36 -->

!html(whole-line/form/s36.html)

<!-- /form:s36 -->

### A. What changed

**Explanations.** Every screen has an "About this screen" bar. Shut, it is one line saying what the screen does. Open, it answers six questions: what it does, where it ties in, why it is drawn this way, what to look for, what is being simulated, and why it helps the brain. It closes when you leave. A test fails if any screen is missing an answer, or if a word has a character the fonts cannot draw. All the words live in `line.json`, the same table the planner and this report read.

<!-- form:s37 -->

!html(whole-line/form/s37.html)

<!-- /form:s37 -->

<!-- form:b10 -->

!html(whole-line/form/b10.html)

<!-- /form:b10 -->

**The queue says why.** Queue, Queued lists what is running and waiting, in order, each with a line on why it is there. A held-out read adds the bar it must pass. The `upcoming` list had been collected and never drawn.

<!-- form:g25 -->

!html(whole-line/form/g25.html)

<!-- /form:g25 -->

**The data has a picture.** Queue, Flow draws the road with one real trial traced beneath; Queue, Timeline draws past and forecast by machine; Queue, Values holds the buttons.

<!-- form:g26 -->

!html(whole-line/form/g26.html)

<!-- /form:g26 -->

**A rearrangement.** The Pipeline had no key in the Queue's column, and the only way there was a menu. One chapter now has one column: Fleet, Runs, Board, Flow, Timeline, Queued, Values.

<!-- form:g27 -->

!html(whole-line/form/g27.html)

<!-- /form:g27 -->

### B. Too many screens?

There are 27 faces, counting pages and tabs. By what they answer, they fall into five groups, and only one is about the line:

<!-- form:s38 -->

!html(whole-line/form/s38.html)

<!-- /form:s38 -->

| Question | Screens | Count |
| --- | --- | --- |
| Is the line moving, and why not? | Fleet, Board, Flow, Timeline, Queued, Values, Candidates, Flags, Keeper | 9 |
| What did it find, and what is in the brain? | Found, Commits, Algorhythm (6 tabs), Net | 9 |
| What are the machines? | Machines, Media, Storage, Projects | 4 |
| Touch a machine | Lab, Sessions, Orchestrate, Chat | 4 |
| Ask for something by hand | Runs | 1 |

We removed none. Each still has a job, and removing one is your call. These are the merges I would make next, in order: Algorhythm's Fleet tab goes (Flow replaces it, with more). Net folds into Algorhythm's Matrices, since it shows the same net. Flags and Keeper's alerts become one list. That takes 27 to 24, and the next bigger saving would be moving Media and Chat behind menus, since neither touches the line.

<!-- form:g28 -->

!html(whole-line/form/g28.html)

<!-- /form:g28 -->

### C. Heuristic analysis

Nielsen's ten usability heuristics, applied to the console as it stood this morning:

<!-- form:s39 -->

!html(whole-line/form/s39.html)

<!-- /form:s39 -->

| Heuristic | Finding | Severity | Now |
| --- | --- | --- | --- |
| Visibility of status | Red bar mixed retired with failed, and read as failure | high | fixed |
| Visibility of status | A passed candidate stopped by tests showed nowhere as stopped | high | fixed: blocked, next essential |
| Match to the real world | "Ease", "held z", "stage" are this project's own words | medium | explained on Values and in About |
| User control | No way to move the difficulty without editing code | high | fixed: Values, with Default |
| Consistency | Queue's column dropped the chapter's second view | medium | fixed |
| Error prevention | Values could be set past where they were simulated | medium | fixed: ranges, three places |
| Recognition over recall | The queue's order and reasons existed only in the planner's head | high | fixed: Queued |
| Flexibility | Frequent paths need several clicks; `Command-digit` reaches chapters only | low | open |
| Minimalism | 27 faces, and eight are not about the line at all | medium | explained; merges proposed |
| Recover from errors | Expired certificate caused silent network penalties | high | fixed 1 November; no warning before expiry yet |
| Help | Nothing said what a screen was for | high | fixed |

The search has heuristics of its own, and this is how they held up:

<!-- form:g29 -->

!html(whole-line/form/g29.html)

<!-- /form:g29 -->

| Heuristic | Held? | Evidence |
| --- | --- | --- |
| Cheap reads first | Yes | Half of all trials stop at 55 seeds |
| Selected reads must be read again unseen | Yes | w4602: z 1.9 pooled, then -0.45 unseen |
| Cheap checks before expensive ones | **No** | Tests run after a 13-minute read and stopped 7 of 14 |
| Fix what stops the most | **Was no** | The Board's essential was "not built" while the line stood stopped; now fixed |
| One lower bar with one high gate | Too early | One generation on the line; proof reads -0.14 +/- 0.16 |
| Generations add up | Yes | Anchors: +3.4 to +5.9 over three promotions, unseen seeds |
| Lower bars give more | Only to a point | Fig. 7, and no gain at all from the read-on limit |

### D. Every screen

!html(whole-line/screens.html)

## X. Threats to validity

<!-- form:map10 -->

!html(whole-line/form/map10.html)

<!-- /form:map10 -->

The simulation is a rough model. Its prior was fitted to the funnel rather than measured, it matches first reads and passes better than it matches held-out reads, and it ignores what a new generation discards. The funnel since the ratchet covers only 2.5 hours and two passes: too small to say whether 2.6 will give the cadence shown. The anchor gains include several promotions, and we did not separate how much each gave. The run moves while this is written, so its numbers are as of about 10:55 on 1 November, and the figures can be redrawn by `tools/report/whole-line.py`.

<!-- form:s40 -->

!html(whole-line/form/s40.html)

<!-- /form:s40 -->

## XI. Still open

<!-- form:map11 -->

!html(whole-line/form/map11.html)

<!-- /form:map11 -->

- A trial still in its reads on when a generation lands is still dropped, and the carry's gain is unmeasured.
- The game has no slot, so neither the transform, the nets nor any mix can ship.
- No check-in record is written per trial yet, only per generation.
- The Timeline and Flow pages need the new build: the running Orrery is the old one until it is reopened.
- The raw record is on this Mac alone. No disc is burned and nothing is uploaded.
- The `patch` row on treadcore's `U` page looks able to crash a player's game (Section VI-E): read, not run.
- This report's figures are one moment of the run. The screens are live.

<!-- form:s41 -->

!html(whole-line/form/s41.html)

<!-- /form:s41 -->

## XII. Reproducing this

<!-- form:map12 -->

!html(whole-line/form/map12.html)

<!-- /form:map12 -->

```sh
Q=~/code/treadcore/build/queue/grove
python3 tools/fleet-tune.py $Q                 # the values as they are
python3 tools/fleet-tune.py $Q ease_now 2.6    # move one
python3 tools/plans/difficulty-sim.py --mu -0.65 --tau 0.45 --rate 9000 --keep 0.5
python3 tools/fleet-archive.py $Q snapshot     # generations
python3 tools/fleet-archive.py $Q pack bd25    # raw, for a disc
python3 tools/fleet-archive.py $Q verify
python3 tools/report/whole-line.py $Q && sh tools/report/all.sh
```

<!-- form:g30 -->

!html(whole-line/form/g30.html)

<!-- /form:g30 -->

<!-- form:data -->

## Test Data and Simulations

Every number was read from the grove queue as the run moved, as of about 10:55 on 1 November; the report's figures can be redrawn from it by tools/report/whole-line.py. The history of promotions covers all 14 ever requested. The red bar's 2,429 jobs were sorted by kind, by the hours each spent, and by whether it ran. The funnel counts the 2.5 hours from 08:20, after r0069 landed. The anchors read the defaults from three generations back against today's, on seeds no search saw; the proof reads main's values against the line each hour. The family verdicts are all 130 on record. The whole record was packed and then read back, file by file, against its manifest. The test patch was run on a scratch copy of the brain with both failed candidates' values.

| Measurement | Value | Section |
|---|---|---|
| Fleet work a day | about 114 machine-hours; 105 to the dial search and A/B | III-A |
| Promotions requested, failed | 14, 7: every one at the unit tests, none at a family | IV-A |
| The red bar, "failed or stopped" | 2,429 jobs; 2,124 stopped before they ran | IV-B |
| The funnel, 2.5 hours from 08:20 | 212 first reads, 139 reads on, 10 held-out reads | IV-D |
| Anchors, the defaults before r0060 | -5.87 +/- 0.66 and -5.40 +/- 0.67 | III-D |
| The proof, the carried generation | -0.14 +/- 0.16 against main | III-D |
| Family verdicts | 130 on record, 2 UNDER; no family job failed | VI-A |
| The whole record, packed | 3.82 GB, 173,018 files into 393 MB, 9.7 to 1; 0 differences | VIII |

!html(whole-line/form/data.html)

Fig. T1 is a simulation. The report's simulator, tools/plans/difficulty-sim.py, runs the line forward at each ease with this game's noise and the read-on limit of 0.5, drawing each trial's true worth from a normal prior of mean −0.65 and spread 0.45, at 9,000 seeds an hour. The prior was calibrated to the run rather than measured: it gives 86 trials an hour against the 85 measured, and a pass rate of 7% against 6%. Its Monte Carlo error makes 2.5 and 2.6 no different; the shape is what to trust, and since it ignores what a new generation discards, its pace is optimistic. Fig. T2 is not a simulation: it is a replay of the measured job counts in the table of Section IV-B.

<!-- /form:data -->

