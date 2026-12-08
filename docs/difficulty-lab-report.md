# A Difficulty for Promotions: How Often the Brain Should Change, Measured

*Paul Richeson · Lab Report — IEEE Format · 29 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `docs/fleet-train.md` (the search, the read on, the held-out
reads, the difficulty); `tools/plans/treadcore.py` (`ease`, `held_pass`,
`anchor_trial`, `same_failure`); `tools/plans/difficulty-sim.py`;
treadcore `d7e8c09`.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(difficulty/form/seal.html)

**TL;DR.** A bar that lowers itself until promotions come is built and live, but Paul's pace of one every 20 minutes was not adopted: even at an ease of 4 the fleet promotes only every 36 minutes, and there seven promotions in ten are truly worse and the brain loses about 3.7 seats a day. The floor, an ease of 1.5, gives about +1.8 a day at one promotion every 3.9 hours and keeps the truly worse to one in ten or fewer.

**Question.** How often should the fleet promote a new brain, and what would Paul's pace of one promotion every 20 minutes cost?

**Summary.** The fleet promoted one set of weights in a day, and Paul asked for a bar that lowers itself, like a block chain's difficulty, until promotions come every 20 minutes. It is built and live: every bar the planner uses is lowered together by one number, the ease, which rises while no promotion comes and falls by half a step for each halving when one comes early; the read-on stages now grow 1.5×, from 55 seeds to 418; and an anchor read plays today's defaults against those from three promotions back, so a promotion that made things worse is undone by another promotion. A simulation fitted to the fleet's 1,221 trials (true gains centered on −0.35 with a spread of 0.24, 0.3% real finds at +0.6, a seed's swing of 4.9, 5,250 seeds an hour) shows why 20 minutes was not adopted: even at an ease of 4 the fleet promotes only every 36 minutes, 72% of promotions are truly worse, and the brain loses about 3.7 seats a day. The most gain a day, +2.0, comes at an ease of 1, one promotion every 5.1 hours; the floor of 1.5 gives +1.8 a day at one every 3.9 hours with 7% truly worse, and keeps the truly worse at or below one in ten under all four priors tried. Three faults were found and fixed on the way: the held-out reads now pass pooled, as one read of 800 seeds, which keeps w1198 (z 3.5) and w1266 (z 3.7), two real finds the old rule threw away; main had failed its own tests since dc3df01, because the promotion committed weights.rs and not tactics.rs; and the first measure of the trials, from the dropped trials alone, was biased. That evening Paul set the aim at one promotion every 2.5 hours, the pace of ease 2, where about one promotion in five may be truly worse.

!html(difficulty/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed the difficulty. On 1 November, *The Whole Line* moved every number that sets it into values a person can change on the Values page, refitted the prior to that week's game, and set the ease at 2.6, a held-out z of 0.40, under a ceiling of 2.75; *The Double Report*, the same day, records an anchor read that undid four generations on noise, after which an anchor must clear the proof's z of 3. On 13 November, *Always Forward* found that the line had not gained since 6 November: a seed now swings 8.1 a seat, not the 4.9 the stages were tuned for, and a lower bar kept the pace while it emptied the promotions. The same day, *Old Decisions, Reopened* set the ease's ceiling and its value to 0.5, a held-out bar of z 2.5, so the ease no longer moves; made the first read 150 seeds instead of 55; and replaced the anchor reads with the yardstick.

<!-- /form:update -->

**Abstract.** The fleet promoted one set of weights in a day. Paul asked for "something
like a block height difficulty": a bar that lowers itself until promotions
come at a set pace, "a promotion every 20 minutes on average", with read-on
stages that grow by "more like 1.2x or 1.6x, instead of double".

The difficulty is built and live. Every bar the planner uses (each read-on
stage, each pass, and the held-out reads' z) is lowered together by one
number, the *ease*. The ease rises while no promotion comes and falls back
when one comes early, as a block's difficulty does. The stages now grow
1.5×. After each promotion, an *anchor read* plays today's defaults against
those from three promotions back, so a promotion that made things worse is
undone by the same machinery that made it.

<!-- form:b1 -->

!html(difficulty/form/b1.html)

<!-- /form:b1 -->

The pace of 20 minutes was not adopted. A simulation, fitted to what the
fleet's own trials measure, shows why:

- at one promotion every ~36 minutes, seven in ten promotions are truly
  worse, and the brain loses about 3.7 seats a day;
- the most gain a day comes at one promotion every 4–5 hours;
- its floor, an ease of 1.5, keeps the truly worse to one in ten or fewer.

Three things were found on the way, and fixed:

1. The held-out reads threw away real finds (w1198, w1266): each read had to
   pass alone. They now pass pooled.
2. Every promotion since w0034 had failed for a reason that had nothing to
   do with its numbers. Main had failed its own tests since `dc3df01`,
   because the promotion committed `weights.rs` and not `tactics.rs`. Main is
   repaired, and the promotion commits both.
3. My first measure of the trials was biased, and the floor I first shipped
   (2) came from it. Section IV has the measurement and the correction.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our computers play a tank game over and over, looking for a better way for the tank to think. When they find one that seems better, it becomes the new way: a promotion. Paul asked for a dial that makes a promotion easier the longer we wait, so that one comes about every 20 minutes. The dial was built. But a test can be lucky, like a coin that lands heads a few times in a row. When the bar is very low, most of the new ways that pass are only lucky, and the tank gets worse, not better. So the dial stops at a floor, where a few promotions come each day and nine in ten of them really help. And every promotion is tested again later against an older way, and put back if it made things worse. (Figs. P1 and P2.)

!html(difficulty/form/pass1.html)

**For everyone.** The planner on the Mac runs trials: each is a set of weights for the brain, read in a census against today's defaults on seven CPU machines and three CUDA lanes. A trial is read on in stages that now grow 1.5×, from 55 seeds to 418, and dropped when it falls short. One that passes gets two held-out reads of 400 fresh seeds, now pooled as one read of 800; then the brain's tests and the families gauntlet; then it is promoted. Every bar is lowered together by one number, the ease, which rises while no promotion comes and falls when one comes early. A lower bar buys promotions, not improvements: against the fleet's 1,221 trials, the most gain a day comes at one promotion every 4 to 5 hours, so the ease stops at a floor of 1.5. An anchor trial plays today's defaults against those from three promotions back and undoes a promotion that made things worse. (Figs. P3 and P4.)

!html(difficulty/form/pass2.html)

**For the engineer.** A census reads a trial's score difference a seat, x, over n seeds; one seed swings by 4.9, so its error is s = 4.9 ÷ √n and z = x ÷ s. A stage passes when its z is at least b − e, where b is its bar and e is the ease. The ease holds for one target interval T after a promotion, then rises by 1 for each further T, up to the floor E; a promotion t after the last, with t shorter than T, lowers it by 0.5 × log₂(T ÷ t). The first reads spread by 0.81 against an error of 0.68, leaving τ = √(0.81² − 0.68²) ≈ 0.44 for the true gains, too wide; the held-out reads give a mean μ = −0.35 and a spread τ = 0.24. The gain a day is G = 24 × g ÷ I, where g is each promotion's true gain and I the hours between promotions; at the floor of 1.5, one every 3.9 hours gaining 0.29 makes G ≈ 1.8. (Figs. P5 and P6.)

!html(difficulty/form/pass3.html)

<!-- /form:passes -->

## I. Objective

<!-- form:map1 -->

!html(difficulty/form/map1.html)

<!-- /form:map1 -->

1. Make the bar for a promotion adjust itself toward a target pace.
2. Make the read-on stages grow by about 1.5× instead of 2×.
3. Find the pace that makes the brain strongest, and say what 20 minutes
   would cost.
4. Guard against the promotions a lower bar lets through that are truly
   worse.

<!-- form:s1 -->

!html(difficulty/form/s1.html)

<!-- /form:s1 -->

## II. Materials

<!-- form:map2 -->

!html(difficulty/form/map2.html)

<!-- /form:map2 -->

| Item | Detail |
| --- | --- |
| The queue | `grove` on the Mac (`~/code/treadcore/build/queue/grove`), keeper pid 96898; seven CPU machines and three CUDA lanes |
| The rate | 5,250 census seeds an hour over the last day, from the queue's `done/` records (saskatchewan 30%, boburner 21%, the Mac 15%, calber 14%, whitewolf 9%, columbia 8%, nasser 2%) |
| The trials | 1,221 trials read on today's defaults (w0034, promoted 28 October 14:28), each a census of 55 seeds or more; 37 with both held-out reads of 400 seeds |
| A census | the trial in every seat on every seed, 900 s games, the score difference a seat; one seed swings by 4.9, so 55 seeds read to ±0.66 and 800 to ±0.17 |
| The brain's tests | `cargo test -p treadcore-brain --release`, 109 tests, and the families gauntlet (nine families, each with a floor) |
| The simulation | `tools/plans/difficulty-sim.py`, pure Python, imports the planner's own `SEQ`, `HELD_Z` and `EASE_MAX` |

<!-- form:s2 -->

!html(difficulty/form/s2.html)

<!-- /form:s2 -->

## III. Method: the difficulty, the stages, the anchor

<!-- form:map3 -->

!html(difficulty/form/map3.html)

<!-- /form:map3 -->

**The ease.** Every bar is lowered together by one number, in errors:

| Bar | At ease 0 | At the floor (1.5) |
| --- | --- | --- |
| read on after 55 seeds | z 0.5 | z −1.0 |
| pass after 418 seeds | z 2.0 | z 0.5 |
| the held-out reads, pooled (800 seeds) | z 3.0 | z 1.5 |

<!-- form:g1 -->

!html(difficulty/form/g1.html)

<!-- /form:g1 -->

The held-out reads' z is the bar that matters most. The families gauntlet
and the brain's tests are not lowered: they are pass or fail, not a
measure.

<!-- form:s3 -->

!html(difficulty/form/s3.html)

<!-- /form:s3 -->

**How it adjusts.** The rule (`ease()`, state `difficulty`):

- **Rising.** For one target interval after a promotion (4 hours,
  `weights.promote_every_min`), the ease holds. After that it rises by 1 for
  each further interval, up to the floor.
- **Falling.** A promotion that comes before its time lowers the ease by
  half a step for each halving: one that comes in half the time lowers it
  by 0.5. The step for falling is half the step for rising because one
  quick promotion is as much luck as a sign. A first version used a full
  step, and one promotion 36 minutes after another sent the ease from its
  floor straight to 0.
- **From now.** The first ease began when the change shipped, not from the
  last promotion a day earlier. So it eases in over hours rather than
  jumping to the floor.

<!-- form:s4 -->

!html(difficulty/form/s4.html)

<!-- /form:s4 -->

This is a block's difficulty turned around. A block chain lowers the work
when blocks come slowly. Here the bar lowers when promotions come slowly,
and rises again when they come fast.

<!-- form:g2 -->

!html(difficulty/form/g2.html)

<!-- /form:g2 -->

<!-- form:b2 -->

!html(difficulty/form/b2.html)

<!-- /form:b2 -->

**The stages.** A trial is read on until it is decided (Fishtest's
sequential test, as in `12347ca`). The stages now grow 1.5× instead of 2×:

| Seeds read | Read on when z ≥ | Passes when z ≥ |
| --- | --- | --- |
| 55 | 0.5 | — |
| 82 | 0.8 | — |
| 124 | 1.1 | — |
| 187 | 1.4 | 2.6 |
| 275 | 1.7 | 2.6 |
| 418 | — | 2.0 |

<!-- form:g3 -->

!html(difficulty/form/g3.html)

<!-- /form:g3 -->

(Each bar less the ease.) Trials already partway through moved onto the
nearest stage. A few of them got one small top-up read of 14 seeds.

<!-- form:g4 -->

!html(difficulty/form/g4.html)

<!-- /form:g4 -->

**The held-out reads, pooled.** Before this, each held-out read of 400 seeds
had to pass alone, at about +0.55. A trial truly +0.6 better cleared both
about one time in three. Pooled, the two reads are one read of 800 seeds
(`held_pass`). Against a trial no better, the pooled rule at z 3 is about as
strict as the old one (a false pass one time in 750, against one in 2,000).
A trial +0.6 passes six times in ten instead of one in three.

<!-- form:g5 -->

!html(difficulty/form/g5.html)

<!-- /form:g5 -->

<!-- form:b3 -->

!html(difficulty/form/b3.html)

<!-- /form:b3 -->

**The anchor.** A lower bar lets some truly worse promotions through. Once a
promotion is built on its machines, `anchor_trial()` takes the defaults from
three promotions back and queues them as an ordinary trial, with its census
and two held-out reads. If today's defaults are better, it fails. If not, it
passes like any other trial and promotes itself back. No extra code path
decides a revert: the revert is a promotion, with the same tests and
families. The first anchor, w1374, plays the defaults from before w0034
against today's.

<!-- form:g6 -->

!html(difficulty/form/g6.html)

<!-- /form:g6 -->

## IV. Measuring the trials

<!-- form:map4 -->

!html(difficulty/form/map4.html)

<!-- /form:map4 -->

Everything in Section V depends on one input: how the trials' true gains
are spread. That input was measured three times, and the first two were
wrong.

<!-- form:s5 -->

!html(difficulty/form/s5.html)

<!-- /form:s5 -->

**First, the dropped trials only: N(−0.54, 0.22), biased.** I took the
trials read only once, at 55 seeds. Those are the ones the read on dropped,
which are the worst. A narrow, low prior makes every bar look worse than it
is. I had also rounded this to N(−0.45, 0.30) for the first table I showed,
which happened to land near the truth by accident, and the floor of 2 came
from that table.

<!-- form:g7 -->

!html(difficulty/form/g7.html)

<!-- /form:g7 -->

**Second, every trial's first census: N(−0.32, 0.44), too wide.** Each
trial's own first census, whatever came after:

| Of 1,221 first reads | Share | A normal with no spread at all |
| --- | --- | --- |
| z ≥ 1 | 10.2% | 7.0% |
| z ≥ 2 | 1.8% | 0.7% |
| z ≥ 3 | 0.1% | 0.0% |

<!-- form:g8 -->

!html(difficulty/form/g8.html)

<!-- /form:g8 -->

The reads spread by 0.81 against an error of 0.68, which leaves 0.44 for the
true gains. Under that prior, the strict rule should have found a promotion
every 87 minutes. The fleet found two in a day, so this prior is too wide.
Part of the excess spread is noise the census's own error does not count.

<!-- form:g9 -->

!html(difficulty/form/g9.html)

<!-- /form:g9 -->

<!-- form:b4 -->

!html(difficulty/form/b4.html)

<!-- /form:b4 -->

**Third, held to the held-out reads: a bulk N(−0.35, 0.24) and 0.3% real
finds at +0.6.** The held-out reads are fresh seeds, so they show what a
first read was really worth. The trials whose first read came out near
z 2.3 averaged −0.10 held out. With an error of 0.68, that shrinkage implies
a true spread of about 0.24. A normal that narrow almost never produces a
trial like w1198 (+0.67) or w1266 (+0.59), so the prior needs a thin tail of
real finds as well. With 0.3% of trials at +0.6, the simulation finds one
promotion every 16 hours at ease 0, which matches the fleet's record of
about two a day. *[Correction, 7 December 2026: One promotion every 16 hours is 24 ÷ 16 = 1.5 a day, not about two. The report gives the fleet's record as one set of weights promoted in a day (the Abstract) and two found in a day (above), and Section VI calls the pace at ease 0 one promotion a day.]* This is the prior Section V uses. The other two are kept as
the edges of what the data allows.

<!-- form:s6 -->

!html(difficulty/form/s6.html)

<!-- /form:s6 -->

## V. Results

<!-- form:map5 -->

!html(difficulty/form/map5.html)

<!-- /form:map5 -->

**What each ease buys.** From `difficulty-sim.py`, with the bulk
N(−0.35, 0.24), 0.3% finds at +0.6, a seed's swing of 4.9 and 5,250 seeds an
hour:

| Ease | One promotion every | True gain of each | Truly worse | Gain a day |
| --- | --- | --- | --- | --- |
| 0 | 16 h | +0.57 | 0% | +0.9 |
| 1 | 5.1 h | +0.41 | 3% | +2.0 |
| **1.5 (the floor)** | **3.9 h** | **+0.29** | **7%** | **+1.8** |
| 2 | 2.3 h | +0.18 | 18% | +1.9 |
| 3 | 68 min | +0.02 | 51% | +0.3 |
| 4 | 36 min | −0.09 | 72% | −3.7 |

<!-- form:s7 -->

!html(difficulty/form/s7.html)

<!-- /form:s7 -->

**Twenty minutes is past what the trials hold.** Even at an ease of 4, the
fleet promotes only every 36 minutes. By then seven promotions in ten are
truly worse, and the brain loses 3.7 seats a day. A faster fleet promotes
sooner at the same ease, but the truly worse share is set by the bar, not
by the fleet.

<!-- form:g10 -->

!html(difficulty/form/g10.html)

<!-- /form:g10 -->

<!-- form:b5 -->

!html(difficulty/form/b5.html)

<!-- /form:b5 -->

**The floor, against each prior.** Gain a day:

| Prior | Ease 1 | Ease 1.5 | Ease 2 | Truly worse at 1.5 | at 2 |
| --- | --- | --- | --- | --- | --- |
| N(−0.35, 0.30) | +2.3 | **+3.7** | +3.6 | 3% | 11% |
| N(−0.35, 0.24) | +0.6 | +0.9 | **+1.2** | 10% | 21% |
| N(−0.35, 0.24), 0.3% finds (the measured) | **+2.0** | +1.8 | +1.9 | 7% | 18% |
| N(−0.35, 0.24), 0.6% finds | **+2.9** | +2.8 | +2.6 | 6% | 16% |

<!-- form:g11 -->

!html(difficulty/form/g11.html)

<!-- /form:g11 -->

No one floor is best under every prior. Under three of the four, 1.5 comes
within 0.2 a day of the best gain; under the narrow prior with no finds it
reaches 72% of it. *[Correction, 7 December 2026: Under the narrow prior with no finds, the best gain is +1.2 a day, at ease 2, and 1.5 gives +0.9: 0.9 ÷ 1.2 is 75%, not 72%.]* It keeps the truly worse at or below one in ten under
all four. A floor of 2 does as well on gain only under the narrow prior,
and lets 11–21% of promotions through truly worse. *[Correction, 7 December 2026: By the table above, ease 2 also comes within 0.2 a day of the best gain under the 0.30 prior (+3.6 against +3.7) and under the measured prior (+1.9 against +2.0, where 1.5 gives +1.8). What sets 2 apart is its truly worse share, 11–21% against 3–10% at 1.5.]* The floor is 1.5, and
the target of 4 hours is the floor's own pace, so the ease rests below the
floor rather than sitting pinned to it.

<!-- form:g12 -->

!html(difficulty/form/g12.html)

<!-- /form:g12 -->

**The held-out reads, pooled.** Of the 37 trials on today's defaults with
both held-out reads:

| Trial | Read 1 | Read 2 | Pooled, 800 seeds | z |
| --- | --- | --- | --- | --- |
| w1198 | +0.95 ± 0.28 (passed) | +0.43 ± 0.26 | +0.67 ± 0.19 | 3.5 |
| w1266 | +0.72 ± 0.20 (passed) | +0.35 ± 0.28 | +0.59 ± 0.16 | 3.7 |
| w1197 | +0.46 ± 0.28 | +0.36 ± 0.28 | +0.41 ± 0.20 | 2.1 |
| the other 34 | | | −1.08 to +0.24 | ≤ 1.6 |

<!-- form:g13 -->

!html(difficulty/form/g13.html)

<!-- /form:g13 -->

The old rule lost w1198 and w1266. They were the first two trials to pass
the sequential read, which shows that the read on works. Their families held
(job `f0029`).

<!-- form:g14 -->

!html(difficulty/form/g14.html)

<!-- /form:g14 -->

<!-- form:b6 -->

!html(difficulty/form/b6.html)

<!-- /form:b6 -->

**Why neither promoted: main was red.** The auto promotions of w1198
(`r0046`) and w1266 (`r0048`) both failed at the brain's tests, and two
failures in a row paused auto mode. The tests on `origin/main` alone:

<!-- form:g15 -->

!html(difficulty/form/g15.html)

<!-- /form:g15 -->

```
weights::tests::default_weights_are_todays_constants ... FAILED
test result: FAILED. 108 passed; 1 failed
```

<!-- form:s8 -->

!html(difficulty/form/s8.html)

<!-- /form:s8 -->

`set-defaults.py` writes each weight to `weights.rs` and, where a field
shares its name, to `Tactics::default()` in `tactics.rs`. The promotion
command ran `git add source/treadcore-brain/src/weights.rs` alone, so w0034's
commit `dc3df01` changed one file of the two. Main has failed this test
since, and every promotion after would have failed it too, whatever its
numbers.

<!-- form:g16 -->

!html(difficulty/form/g16.html)

<!-- /form:g16 -->

- **The repair.** Treadcore `d7e8c09` sets `Tactics::default()` to w0034's
  values (`w_near` 2.0, `w_in_range` 1.4, `kite_in` 4.5, `longshot_every`
  2.5). All 109 tests pass. `Tactics::default()` is used only by the tests,
  and the game reads the weights, so nothing plays differently, and every
  census on today's defaults stays valid.
- **The promotion** now adds both files.
- **The pause** (`same_failure`) now waits for a person only when two
  failures share a failing test, and main has not moved since the later
  one. The case it exists for, something every candidate trips on, still
  pauses. A candidate that fails on its own numbers is rejected, and the
  next is tried.

<!-- form:g17 -->

!html(difficulty/form/g17.html)

<!-- /form:g17 -->

w1198 also failed `the_square_law` (its `engage_odds` 0.175 changes a
decision that test pins). Both w1198 and w1266 failed
`a_capped_castle_fills_then_lines_the_road` (both move `post_spacing`).
Those tests pass on main, so these two candidates are rejected on their own
numbers. They remain in `auto_tried`.

<!-- form:g18 -->

!html(difficulty/form/g18.html)

<!-- /form:g18 -->

<!-- form:b7 -->

!html(difficulty/form/b7.html)

<!-- /form:b7 -->

**The controller.** Ease against time with no promotion, then a late
promotion, then an early one (floor 2 in this run, before the floor
changed; the arithmetic is the same):

| Time | Event | Ease |
| --- | --- | --- |
| 0 h | it begins | 0.0 |
| 3 h | | 0.2 |
| 5 h | | 1.0 |
| 7.5 h | | 2.0 (the floor) |
| 10 h | promotion, late | 2.0 |
| 10.6 h | promotion 36 minutes later | 1.0 after the fix (0.0 before it) |

*[Correction, 7 December 2026: Section III names a target interval of 4 hours, but these numbers fit 2.5 hours. Holding for 2.5 hours and then rising 1 for each further 2.5 gives (3 − 2.5) ÷ 2.5 = 0.2 at 3 hours, 1.0 at 5 and 2.0 at 7.5; and a promotion 36 minutes after the last, about two halvings of 150 minutes (150 ÷ 36 is about 4.2), lowers it by about 1.0. With 4 hours the ease would still be 0 at 3 hours, 0.25 at 5 and about 0.9 at 7.5, and the same promotion, 240 ÷ 36 is about 6.7, would lower it by about 1.4.]*

<!-- form:g19 -->

!html(difficulty/form/g19.html)

<!-- /form:g19 -->

**Live.** After the swap, the planner ran on the live queue with no error.
Health reads: "difficulty: bars lowered 0.0 errors (held-out z 3.0), 9 min
since it began, aiming at one each 4 h 00 m". The anchor trial w1374 is
queued. On a copy of the queue set to the old floor of 2, six trials on
today's defaults became candidates and 16 more qualified for held-out reads.
That is the same rush the live queue will see in smaller steps as the ease
rises.

<!-- form:g20 -->

!html(difficulty/form/g20.html)

<!-- /form:g20 -->

## VI. Discussion

<!-- form:map6 -->

!html(difficulty/form/map6.html)

<!-- /form:map6 -->

**Why a target pace is the wrong thing to fix.** A block chain can set any
pace it likes, because every block is valid by construction. A promotion is
a claim that a change is better, and the claim is a measurement. Lowering
the bar buys promotions, but not improvements: past the peak, each extra
promotion is more likely noise than gain. The difficulty is still worth
having, because the peak is far from where the fleet was. The strict bar
made one promotion a day, at +0.9 a day; the floor makes about six, at about
+1.8. What it should aim at is the gain a day, and the pace follows from
that.

<!-- form:s9 -->

!html(difficulty/form/s9.html)

<!-- /form:s9 -->

**A measurement is only as good as what it is held to.** The first prior
came from a convenient subset, and it was wrong. The second came from all
the data, and it was wrong in the other direction, because the census
undercounts its own noise. Only the held-out reads, fresh seeds read after
the decision, could say what a first read was worth. The same lesson
explains the winner's curse the sequential read was built against: a
trial's first read is not its true value.

<!-- form:g21 -->

!html(difficulty/form/g21.html)

<!-- /form:g21 -->

<!-- form:b8 -->

!html(difficulty/form/b8.html)

<!-- /form:b8 -->

**What the simulation leaves out.**

- Each promotion makes every trial in flight a read against old defaults.
  The planner drops those reads (`same_defaults`), and that cost is not
  simulated. A trial's whole read on is 418 seeds, about five minutes of the
  whole fleet, so at one promotion every four hours few are cut short.
- After a promotion the trials are drawn around new defaults, so the prior
  moves. `difficulty-sim.py` measures it again from the queue each time it
  is run.
- Each trial's gain is treated as independent. Trials near one fit are not,
  and the "best" repeats are the same point read again.

<!-- form:s10 -->

!html(difficulty/form/s10.html)

<!-- /form:s10 -->

**More machines.** Promotions come at a rate proportional to the seeds an
hour, so a machine that adds 8% of the rate adds about 8% of the gain a day
at the same ease. It does not change which ease is best.

<!-- form:g22 -->

!html(difficulty/form/g22.html)

<!-- /form:g22 -->

<!-- form:b9 -->

!html(difficulty/form/b9.html)

<!-- /form:b9 -->

**Still open.**

- *Settled the same day:* `a_capped_castle_fills_then_lines_the_road`
  pinned a constant. `road_posts` lines only a road longer than twice
  `post_spacing`, and the test's second depot is the nearest one past 30
  tiles. So at a spacing of 28 (w1266) or 40 (w1198) there was no road to
  line, and the test failed on a number it does not test. It now pins
  `post_spacing` at 10, beside the castle weights it already pinned
  (treadcore `9032026`). With w1266's values, all 109 tests pass. A
  candidate whose tests failed is now tried once more when main moves
  (`retry_after_main`).
- *Settled too:* `the_square_law` pinned a constant as well. Its rule is
  relative to the bar: below `engage_odds`, with teammates on the way, a
  bot masses. But it asserted that 1 against 2 (odds 0.25) masses, which is
  true only while the default `engage_odds` sits above 0.25. w1198's 0.175
  failed it. It now pins the bars it was written for, 0.7 and 2.0
  (treadcore `5ef8ad7`). All 109 tests pass with w1198's values.
- The anchor reads catch a drift only once it is three promotions deep.

<!-- form:g23 -->

!html(difficulty/form/g23.html)

<!-- /form:g23 -->

## VII. What to watch

<!-- form:map7 -->

!html(difficulty/form/map7.html)

<!-- /form:map7 -->

- **Health's difficulty line** shows the ease and the time since the last
  promotion. It turns amber at the floor with no promotion in twice the
  target time, which means the trials hold nothing at any bar a promotion
  should pass.
- **The anchor trials**, titled "anchor: the defaults before rNNNN". One
  that passes means a promotion is being undone.
- **`difficulty-sim.py QUEUE`** measures the prior from the queue and
  prints the table again. Run it after a few promotions. If the gain a day
  peaks at another ease, change `EASE_MAX` and `PROMOTE_EVERY` together.

<!-- form:s11 -->

!html(difficulty/form/s11.html)

<!-- /form:s11 -->

## VIII. Addendum, the same evening

<!-- form:map8 -->

!html(difficulty/form/map8.html)

<!-- /form:map8 -->

With the brain's tests set right and w1266 promoted (`e669921`), Paul set
the aim at one promotion every 2.5 hours. That is the pace of ease 2 under
the measured trials, so `PROMOTE_EVERY` is 150 and `EASE_MAX` is 2.0. The
cost is in Section V: there, about one promotion in five may be truly
worse, against one in fourteen at 1.5. The anchor reads are what stand
against that. In a new generation, only what was found carries over: the
search moves to the new commit at once, and the older finds are read again
on it. Builds of commits main has already moved past are no longer built
(a busy calber had three queued).

<!-- form:s12 -->

!html(difficulty/form/s12.html)

<!-- /form:s12 -->

<!-- form:data -->

## Test Data and Simulations

The trials are the queue's own records: 1,221 trials read on today's defaults (w0034, promoted 28 October 14:28), each a census of 55 seeds or more in which the trial plays every seat on every seed, in 900-second games; 37 of them have both held-out reads of 400 seeds. The rate, 5,250 census seeds an hour, is from the queue's done records over the last day. Their first reads and held-out reads measured the prior three times (Section IV). Then difficulty-sim.py, pure Python on the planner's own SEQ, HELD_Z and EASE_MAX, drew trials' true gains from the measured prior, read each as the planner reads it, with every bar lowered by the ease and a seed swinging by 4.9, and counted at each ease how often a promotion comes, what each truly gains, how many are truly worse, and the gain a day.

| Ease | One promotion every | True gain of each | Truly worse | Gain a day |
|---|---|---|---|---|
| 0 | 16 h | +0.57 | 0% | +0.9 |
| 1 | 5.1 h | +0.41 | 3% | +2.0 |
| 1.5 (the floor) | 3.9 h | +0.29 | 7% | +1.8 |
| 2 | 2.3 h | +0.18 | 18% | +1.9 |
| 3 | 68 min | +0.02 | 51% | +0.3 |
| 4 | 36 min | −0.09 | 72% | −3.7 |

!html(difficulty/form/data.html)

Both charts are the report's simulation, difficulty-sim.py, drawn again from the table above (Section V): trials drawn from the measured prior (true gains centered on −0.35 with a spread of 0.24, and 0.3% real finds at +0.6), each read through the planner's own stages with every bar lowered by the ease, a seed's swing of 4.9 and 5,250 seeds an hour. Fig. T1 is the gain a day, G = 24 × g ÷ I (Pass 3); Fig. T2 is the share of promotions truly worse, against a line at one in ten. Neither was run again for this page.

<!-- /form:data -->

## References

[1] Fishtest, "Stockfish testing framework: SPRT and the pentanomial
model," official-stockfish/fishtest wiki.

[2] A. Wald, *Sequential Analysis*. New York: Wiley, 1947.

[3] S. Nakamoto, "Bitcoin: A Peer-to-Peer Electronic Cash System," 2008,
§4 (proof-of-work difficulty).

[4] B. Efron, *Large-Scale Inference: Empirical Bayes Methods for
Estimation, Testing, and Prediction*. Cambridge University Press, 2010
(shrinkage, and the winner's curse).

[5] orrery `docs/fleet-train.md`, "A trial is read on until it is
decided" and "A difficulty, like a block's."
