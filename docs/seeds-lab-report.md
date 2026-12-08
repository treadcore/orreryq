# Where the Seeds Went: A Proof Held by One Map, Trials That Read as Noise, a First Bar at Zero, and a Net Shipped on One Read

*Paul Richeson · Lab Report — IEEE Format · 13 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Fable 5.2) as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/plans/treadcore.py` (`line_proof`'s map flag, `_pool`'s maps, `KEEP_EASE`, `WIDE`, `BRIDGE_CONFIRM`, `bridge_jobs`, `reread_older`), `tools/bridge.py` (`WORLD_SHAPES`, `--dry`), `tools/report/seeds.py` (the figures and numbers here). The data: `docs/seeds/data.json`, read at 13:01 on 13 November from the live queue.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(seeds/form/seal.html)

**TL;DR.** The day's one real gain, w_smooth = 0.525, was proved at +3.91 ± 0.11 a seat on 9,600 seeds but held off main by one map of thirteen, without a word. The 2,667 sample and wide trials read exactly as noise (mean first z 0.00 and −0.07, spread 1.02 and 1.00), and a GPU net, M0030, shipped on one read of +2.28 ± 0.98.

**Question.** Where did the fleet's seeds go on 13 November, and what did they buy?

**Summary.** The report reads what the fleet's seeds bought, trial by trial, from the live queue at 13:01 on 13 November, and finds four things. The line, main with w_smooth = 0.525, read +3.91 ± 0.11 a seat over main on 9,600 seeds, 34 errors clear, and won on twelve maps of thirteen; on flame-war-modified it lost 1.96 ± 0.40, 4.9 errors under, and a guard written for 400-seed reads held the whole line off main and said nothing. It is now a flag, and the decision is Paul's. The 2,667 sample and wide trials since w17000, on 326,324 seeds, read as trials that do nothing read: a mean first z of 0.00 and −0.07 and a spread of 1.02 and 1.00, where no effect gives 0 and 1; only the A/B trials spread wider, at 1.61. The first read-on bar stood at z 0, so the 267 trials that began between 0 and 0.25 cost 21,108 seeds and 16 held-out reads and made no candidate; the bar is now z 0.25. And M0030 shipped on one read, +2.28 ± 0.98 on 192 seeds, by a dry run that was not dry, while its two successors read −0.68 and −0.93; a second read on 576 fresh seeds now decides. Section V lists twelve rules changed, all live.

!html(seeds/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** w_smooth = 0.525 reached main. *The Orrery Q Process* (19 November) reads the yardstick with this report's line as the defaults of 14 November, +7.83 a seat over 28 October's main, and *Winning Scalars* (20 November) counts w_smooth's walk on main from 0.05 to 0.525 and then to 0.7625. The map guard stayed: in *The Orrery Q Process* a later proof's second round was held by one map. M0030 stayed the net the game ships: on 15 November the game refused M0049, 8.84 ± 1.22 a seat worse than M0030 (*The Orrery Q Process*), and *Where the Tank Looks* (4 December) and *The Net, Explained* (7 December) still name M0030 the Gladiator. No later report gives bridge 23's verdict.

<!-- /form:update -->

**Abstract.** Paul, at midday on 13 November, after five reports in a morning [1]–[5]: "Another analysis. Additional improvements." This one reads what the fleet's seeds bought, trial by trial, and finds four things. **First, the day's one real gain is proved and is not on main.** `w_smooth = 0.525` read +3.91 ± 0.11 a seat over main on 9,600 seeds, 34 errors clear, and wins on twelve maps of thirteen; on the thirteenth, flame-war-modified, it loses 1.96 ± 0.40, and a guard written for 400-seed reads holds the whole line off main for that, and said nothing. It is now a flag, and the decision is Paul's. **Second, the fit's sample trials and the wide trials read exactly as trials that do nothing read**: 2,667 of them since w17000, 326,324 seeds, a mean first read of z 0.00 and −0.07 and a spread of 1.02 and 1.00, where no effect at all gives 0 and 1. **Third, the first read-on bar stood at z 0**, so half of all such trials read on; the 267 that began between 0 and 0.25 cost 21,108 seeds and 16 held-out reads and made no candidate. **Fourth, a GPU net shipped on one read**: M0030, +2.28 ± 0.98 on 192 seeds, its two successors reading −0.68 and −0.93; and it shipped at 11:39 today by a mistake of the pair's, a dry run that was not dry, which moved main and cost the proof 2,400 seeds. Nine changes follow, all live: the map flag; the first bar at 0.25; no wide trials; a second read before any net ships, and a ship that waits for the line; a dry run that is one; and no re-read of a candidate that asks for today's own values. *[Correction, 8 December 2026: Section V's table lists twelve rules changed, not nine. The first nine are these; the last three (a share of their own for the plain CPU lanes, a proved line a map holds decided, and a stale held-out piece retired) are the fixes Section V tells of after five lanes stood idle from 13:07.]*

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Picture a room full of computers playing a tank game again and again, to find a better way to play. Each game starts from a seed, a number that sets its luck. Someone has an idea, the computers play games with it, and they count who did better. Today we counted where all those games went. One idea was truly better on twelve maps of thirteen, but a little worse on one, and an old rule quietly kept it out without telling anyone. Now it raises its hand and asks Paul. Most other ideas were like coin flips: they only looked good by luck. The first gate let half the coin flips through, so it is a little higher now. And one tank brain was sent to the real game after one lucky look; now it must win twice. (Figs. P1 and P2.)

!html(seeds/form/pass1.html)

**For everyone.** The fleet tests trials, small changes to the brain's dials, against the defaults, one game a seed. A trial's first read is 55 seeds; if it looks good it reads on in stages, then on held-out seeds it never saw, and if it passes it joins the line, which a proof reads against main before it lands. A second road brings nets grown on the GPU islands: the bridge plays each in the real game and ships it if it wins. On 13 November this report read the live queue and found four things. The line with w_smooth = 0.525 was proved, but held off main by one map, flame-war-modified, and nobody was told. The fit's sample trials and the wide trials read exactly as noise. The first read-on bar sat at zero, so half of the trials that do nothing read on. And the bridge shipped M0030 on one read, through a dry run that was not dry. (Figs. P3 and P4.)

!html(seeds/form/pass2.html)

**For the engineer.** A read's gain d has a standard error se, and z = d / se. A trial that does nothing reads a first z from a bell of mean 0 and spread 1; if true effects spread by τ errors, first reads spread by s = √(1 + τ²). The samples read s = 1.024, leaving τ at most about 0.3; the A/B trials read 1.61, so τ = √(1.61² − 1) ≈ 1.3. A trial reads on if z > 0.5 − e, where e is KEEP_EASE, 0.5 then and 0.25 now. With p = 1 in 44, the chance that one read lands past two errors by luck, some of k reads does with chance 1 − (1 − p) to the power k: one in four for thirteen maps, four in ten for twenty-two bridge reads. A proof lands a line when z ≥ 3 and no map reads two errors under; flame-war-modified read −1.96 / 0.40 = −4.9. (Figs. P5 and P6.)

!html(seeds/form/pass3.html)

<!-- /form:passes -->

## I. The proof, and the one map

<!-- form:map1 -->

!html(seeds/form/map1.html)

<!-- /form:map1 -->

!html(seeds/fig-maps.html)

*Fig. 1. The line `394c4ac` (main with `w_smooth = 0.525`) against main, 9,600 seeds, twelve reads of the proof pooled, a map at a time. Green is the line ahead, orange behind; the whisker is two errors either side. Every map together: +3.91 ± 0.11.*

**The line is proved by 34 errors and does not land, because of one row of this figure.** The proof lands a line when its lead is three errors past main and no map reads two errors under (`line_proof`: `-d / se >= HELD_Z and not p["above"]`). The second clause was written when a proof was 400 or 800 seeds: thirteen maps at that size put one two errors under by chance about one time in four, and the clause kept a lucky read from landing on the strength of the rest. At 9,600 seeds a map has about 740 seeds of its own, and flame-war-modified at −1.96 ± 0.40 is 4.9 errors under: not chance, a real loss on that map.

<!-- form:s1 -->

!html(seeds/form/s1.html)

<!-- /form:s1 -->

So the rule did what it says, and at the settle rule's seeds it means something it did not mean before: **every map must not lose**, which is stricter than anything Paul has asked for. He let the trade through ("Let it through") and passed a small drop on a floor ("Pass on a small drop"); neither sentence was about a map, so this one is not decided by them. What was wrong beyond question is that it was silent. The line stood as "1 generation on the line, proof has read 9,600 seeds", the watch said ok, the settle rule let go of it (it is decided: far over the gain), and nothing would ever have landed it or taken it off.

<!-- form:g1 -->

!html(seeds/form/g1.html)

<!-- /form:g1 -->

<!-- form:b1 -->

!html(seeds/form/b1.html)

<!-- /form:b1 -->

**Now it is said.** A line proved on every map together and held by a map raises a flag that names the maps and their numbers and how to send it as it is (`fleet-queue.py QUEUE resolve`), and stays up until acknowledged or landed. The numbers Paul decides on: +3.91 a seat on every map together; +10.17 on fortressisles2, +9.03 on fidos-airstrip, +8.11 on proving; +1.02 ± 0.45 on europe, the weakest win; −1.96 ± 0.40 on flame-war-modified, the one loss. The pair's recommendation is to send it: one map in thirteen gives up two points where the other twelve take a mean of nearly four and a half, and the map is now named, so the search can be asked what `w_smooth` does there.

<!-- form:g2 -->

!html(seeds/form/g2.html)

<!-- /form:g2 -->

## II. What the sample trials read

<!-- form:map2 -->

!html(seeds/form/map2.html)

<!-- /form:map2 -->

!html(seeds/fig-noise.html)

*Fig. 2. The first read of each of the 2,667 sample and wide trials since w17000, in its own errors. The dashed steps are what the same number of trials with no effect at all would give.*

**The bars sit on the dashed line.** A trial's first read, divided by its error, is a draw from a bell of spread 1 about its true effect. If the trials' true effects were worth finding, the bell would be wider than 1 and there would be more reads past +2 than chance gives.

<!-- form:s2 -->

!html(seeds/form/s2.html)

<!-- /form:s2 -->

| What proposed it | Trials | Seeds | Mean first z | Spread | Past +2 (chance) | Under −2 | Reached held-out | Candidates |
|---|---|---|---|---|---|---|---|---|
| the fit's samples, three or four dials | 1,390 | 176,770 | +0.00 | 1.02 | 36 (32) | 36 | 68 | 7 |
| wide trials, a stalled search's | 1,277 | 149,554 | −0.07 | 1.00 | 17 (29) | 42 | 59 | 4 |
| a switch or a choice flipped (A/B) | 238 | 24,587 | −0.66 | 1.61 | 5 (5) | 41 | 16 | 3 |
| the fit's best | 43 | 8,831 | +0.26 | 1.06 | 0 (1) | 0 | 2 | 0 |
| one dial alone, far (since this morning) | 23 | 4,374 | +0.02 | 0.98 | 0 (1) | 1 | 0 | 0 |

**The samples: mean +0.004 with an error of 0.027, spread 1.024 with an error of 0.019.** A spread of 1.024 leaves room for true effects of at most about 0.3 of a first read's error, a quarter of a point a seat, which agrees with the 0.20 to 0.30 that *Always Forward* [1] found by another road. Effects that size are under the gain a generation must show (0.25) and far under what a 55-seed read can see. The wide trials are worse than nothing: fewer past +2 than chance and more under −2, since a wide move mostly breaks something.

<!-- form:g3 -->

!html(seeds/form/g3.html)

<!-- /form:g3 -->

<!-- form:b2 -->

!html(seeds/form/b2.html)

<!-- /form:b2 -->

**The A/B trials are the one kind whose spread is not 1.** At 1.61 the true effects spread about 1.3 errors, well over a point a seat, and mostly downward: turning off a thing the brain does costs. That is where this brain's sensitivity is, in what it does and not in a dial's third digit, and it is where today's gain came from: `w_smooth` is four behaviors and a blend, taken from off to half on. The eleven candidates the samples and wide trials made are what 127 trials reaching the held-out reads leave when the bars are eased; the proof of 6 to 13 November read ten such generations as −0.01 ± 0.06 together [1].

<!-- form:g4 -->

!html(seeds/form/g4.html)

<!-- /form:g4 -->

**What this changes.** This morning's one-dial rounds already took half of each generation's new trials from the fit (`FAR_SHARE` 0.5), and the A/B trials a third. This report takes the wide trials to none (`WIDE` 0; one a generation before, when stalled). The fit's samples keep what is left, about a sixth, and are the next thing to question after three days of the one-dial rounds: the 23 far trials so far are too few to say anything.

<!-- form:g5 -->

!html(seeds/form/g5.html)

<!-- /form:g5 -->

## III. The first bar stood at zero

<!-- form:map3 -->

!html(seeds/form/map3.html)

<!-- /form:map3 -->

!html(seeds/fig-first.html)

*Fig. 3. The 2,960 trials first read at 55 seeds, by what the first read said: the seeds each group read after it, and the candidates (passed both held-out reads) that came of it. Orange: no candidate.*

**With the ease at 0.5 the first keep bar was z 0.5 less 0.5.** A trial read on if its first read was above zero, which half of all trials that do nothing are; a staged read saves seeds only by what its early bars turn away [6]. The 267 that began between 0 and 0.25: 265 read on, 21,108 seeds after the first read, 16 held-out reads, no candidate. The fifteen candidates began at 0.34, 0.48, 0.59 and up.

<!-- form:s3 -->

!html(seeds/form/s3.html)

<!-- /form:s3 -->

**The bar is now z 0.25 at the first stage** and a quarter higher at each later one (`KEEP_EASE` 0.25, where 0.5 was). On these 2,960 trials that would have saved one seed in nine of those read after the first read, and a tenth of the held-out reads, and lost no candidate. At today's 150-seed first read the same z is a smaller effect, so a real one clears the bar more easily than it did.

<!-- form:g6 -->

!html(seeds/form/g6.html)

<!-- /form:g6 -->

## IV. One read credits nothing

<!-- form:map4 -->

!html(seeds/form/map4.html)

<!-- /form:map4 -->

**M0030 shipped on one read.** The bridge reads each GPU milestone in the game against the shipped Gladiator on 192 seeds and credits it past two errors. Twenty-two reads have been made. One read in forty-four is past +2 by chance alone, so that some read of the twenty-two would be is four chances in ten.

<!-- form:g7 -->

!html(seeds/form/g7.html)

<!-- /form:g7 -->

| Milestone | Island, generation | Against M0015, a seat | Seeds |
|---|---|---|---|
| M0030 | calber, 290,500 | +2.28 ± 0.98 | 192 |
| M0031 | calber, 291,400 | −0.68 ± 1.03 | 192 |
| M0032 | calber, 291,900 | −0.93 ± 1.03 | 192 |

Nine hundred generations on, the same island's nets read under the net M0030 was credited over. That does not say M0030 is no better; it says one read cannot.

<!-- form:g8 -->

!html(seeds/form/g8.html)

<!-- /form:g8 -->

<!-- form:b3 -->

!html(seeds/form/b3.html)

<!-- /form:b3 -->

**Why it had not shipped on 10 November, and how it shipped today.** `bridge.py` knew a world champion by one size, 20,944 bytes; since the maze the islands have made nets of 23,064 (nine senses of the way and two outputs more), which the game reads. The ship was refused, and the refusal went to a log. Reading that log at 11:37 today, the pair fixed the size and typed `ship M0030 --dry` to test it. The dry run existed in `ship_file` and was wired to no verb; the extra word was passed over; the tests ran, the commit was made and pushed (treadcore `1f23ff0`). Nobody asked for it. Main moved under the settling line, the line was replayed to `394c4ac`, and the proof began again from nothing with 2,400 seeds read.

<!-- form:s4 -->

!html(seeds/form/s4.html)

<!-- /form:s4 -->

**What follows, all built.** A first read past two errors asks for a second, of the same pair on 576 fresh seeds (`BRIDGE_CONFIRM`), and the second alone decides: it was not picked for being high, so its number is fair [7]. A credited net ships only when no line is settling. A net that shipped on one read before this rule is checked the same way, the old Gladiator against it: M0015 against M0030 is bridge 23, queued at 12:50 on boburner, and its flag will say confirmed, or not confirmed and how to go back. A ship that does not land is flagged. `--dry` is read by `ship` and `ship-clone`, and a word a verb does not know stops it.

<!-- form:g9 -->

!html(seeds/form/g9.html)

<!-- /form:g9 -->

## V. What was built

<!-- form:map5 -->

!html(seeds/form/map5.html)

<!-- /form:map5 -->

| Rule | Was | Now | To undo |
|---|---|---|---|
| A proved line held by a map | silent | a flag naming the maps, and `resolve` | nothing to undo |
| First read-on bar | z 0.0 | z 0.25 | `KEEP_EASE = 0.5` |
| Wide trials when stalled | 1 a generation | none | `WIDE = 1` |
| A GPU net's credit | one read, 192 seeds | a second read, 576 fresh seeds, decides | `BRIDGE_CONFIRM` and the `kind` branches of `bridge_jobs` |
| A ship | at once | when the line has settled | the `to_ship` block |
| A ship that fails | a line in a log | a flag | nothing to undo |
| `bridge.py ship --dry` | shipped | runs the tests, commits nothing | nothing to undo |
| A world champion's size | 20,944 bytes | 20,944 or 23,064 | `WORLD_SHAPES` |
| An old candidate equal to today's defaults | read again against itself | skipped | `is_defaults` in `reread_older` |
| The plain CPU lanes' work | counted with what only fast machines take | a share of their own | `plain_want` |
| A proved line a map holds | still "settling", six proof jobs at a time | decided: two a round | `proved` in `settling` |
| A stale held-out piece | queued for good | retired with the rest | the id pattern in `retire_stale` |

The last was seen in passing: w12077 and w15613 are `w_smooth = 0.525`, as the generation just promoted was, and both were being read again on the line that had taken it, the defaults against themselves. *[Correction, 8 December 2026: "The last" is the table's ninth row, an old candidate equal to today's defaults, the last of the nine the Abstract counts; the table's last row is a stale held-out piece.]*

<!-- form:g10 -->

!html(seeds/form/g10.html)

<!-- /form:g10 -->

<!-- form:b4 -->

!html(seeds/form/b4.html)

<!-- /form:b4 -->

**Seen twenty minutes after the first six went live, and fixed.** From 13:07 columbia, whitewolf, calber, bosporus and jaguaribe stood idle for a quarter of an hour. The queue was counted full at 26 jobs of 26, and every one of them was for a fast machine: fifteen pieces of held-out reads, the proof, the two censuses of bridge 23 pinned to boburner, and two pieces left from 10 November on a commit no machine builds anymore. The keeper asked for a plan each minute and was told there was room for nothing. The plain lanes now have a share of their own, counted only in jobs they can take. And the proof was still taking the four fast machines six jobs at a time: a line proved and held by a map was, to `settling`, neither proved nor refused, so it was read on toward twice its seeds with nothing left to learn. Proved is now decided. At 13:33 every CPU lane had work.

<!-- form:s5 -->

!html(seeds/form/s5.html)

<!-- /form:s5 -->

## VI. What is open

<!-- form:map6 -->

!html(seeds/form/map6.html)

<!-- /form:map6 -->

- **Paul's, now:** whether `w_smooth = 0.525` goes to main with flame-war-modified two points under. And whether M0030 stays, once bridge 23 has read.
- **The map guard itself.** At a proof's seeds "two errors under" finds any real loss however small. A rule in points (a map may give up so much, as a floor now may) would say what is meant; it is not built, because what is meant is Paul's to say.
- **The fit's samples.** A sixth of new trials still, and noise by this report. To be read again beside the one-dial rounds after three days.
- **The game's verdicts on the ladder** were all read against M0015; the shipped net is now M0030.
- **What `w_smooth` does on flame-war-modified**, and the blend, which the four parts do not cover [5].

<!-- form:s6 -->

!html(seeds/form/s6.html)

<!-- /form:s6 -->

## VII. How to make it again

<!-- form:map7 -->

!html(seeds/form/map7.html)

<!-- /form:map7 -->

`python3 tools/report/seeds.py QUEUE docs/seeds` reads the queue and writes `data.json` and the three figures; `--redraw docs/seeds` draws from the data. `tools/report/all.sh` builds the page.

<!-- form:s7 -->

!html(seeds/form/s7.html)

<!-- /form:s7 -->

<!-- form:data -->

## Test Data and Simulations

Everything was read from the live queue at 13:01 on 13 November by tools/report/seeds.py, which writes docs/seeds/data.json and the report's three figures. The proof is twelve reads pooled, 9,600 seeds, read a map at a time. The trials are every sample and wide trial since w17000, 2,667 of them on 326,324 seeds, each first read divided by its own error and set beside what the same number of trials with no effect at all would give; the 2,960 trials first read at 55 seeds are grouped by that first z, with the seeds each group read after it and the candidates it made. The bridge reads each GPU milestone in the game against the shipped Gladiator on 192 seeds; twenty-two reads have been made.

| What proposed it | Trials | Seeds | Mean first z | Spread | Past +2 (chance) | Under −2 | Candidates |
|---|---|---|---|---|---|---|---|
| the fit's samples, three or four dials | 1,390 | 176,770 | +0.00 | 1.02 | 36 (32) | 36 | 7 |
| wide trials, a stalled search's | 1,277 | 149,554 | −0.07 | 1.00 | 17 (29) | 42 | 4 |
| a switch or a choice flipped (A/B) | 238 | 24,587 | −0.66 | 1.61 | 5 (5) | 41 | 3 |
| the fit's best | 43 | 8,831 | +0.26 | 1.06 | 0 (1) | 0 | 0 |
| one dial alone, far (since this morning) | 23 | 4,374 | +0.02 | 0.98 | 0 (1) | 1 | 0 |

!html(seeds/form/data.html)

Fig. T1 is a replay of the Seeds column of the table above. Fig. T2 is a simulation: the formula P = 1 − (1 − p) to the power k, with p = 1 in 44, the report's chance that one read lands past two errors by luck, run forward from one read to twenty-two. At thirteen, the maps of a proof, it gives 0.26, the report's one time in four that a proof of 400 or 800 seeds would put some map two errors under by chance; at twenty-two, the bridge's reads, it gives 0.40, the report's four chances in ten that some read would credit a net by luck.

<!-- /form:data -->

## References

[1] orrery, *Always Forward*, lab report, 13 November 2026.

[2] orrery, *Every Block Checked*, lab report, 13 November 2026.

[3] orrery, *Old Decisions, Reopened*, lab report, 13 November 2026.

[4] orrery, *The First Morning*, lab report, 13 November 2026.

[5] orrery, *The Loop Closed*, lab report, 13 November 2026.

[6] A. Wald, "Sequential tests of statistical hypotheses," *Annals of Mathematical Statistics*, vol. 16, no. 2, pp. 117–186, 1945.

[7] J. P. A. Ioannidis, "Why most discovered true associations are inflated," *Epidemiology*, vol. 19, no. 5, pp. 640–648, 2008.
