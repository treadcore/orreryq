# Old Decisions, Reopened: Eight Rules Set Aside or Changed as Trial Runs, What the Review Found, and the Next Round

*Paul Richeson · Lab Report — IEEE Format · 13 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Fable 5.2) as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/plans/treadcore.py` (`trade_allow`, `held_more_jobs`, `anchor_trial`, `orphan`), `tools/plans/line.json` (the values), `tools/plans/board-check.py`, `src/generations.rs` (the Yardstick tab), `tools/report/reopened.py` (the figures, diagrams and numbers here); the queue's `tuning.json`, `plan.json`, `config.json` and `hold.json`; treadcore branch `smooth-parts` (LR 157, and the floor in `RANGES`). The data: `docs/reopened/data.json`. This is the third report of the day, after *Always Forward* [1] and *Every Block Checked* [2]; orrery commits e7300f4, 7ab25bb and 509c91a.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(reopened/form/seal.html)

**TL;DR.** Eight old rules of the training line were reopened as trial runs: six set aside, among them a transform rotation that took 9.7% of the CPU hours for patches no promotion could take, and two changed, the trade limit now growing with the gain and the first read raised from 55 to 150 seeds. The review found one fault: one held-out read at z 2.5 passed a trial truly worth +0.3 only four times in a hundred, so a promising read is now read on, up to six reads.

**Question.** Which of the training line's old rules still earned what they cost, and what did the review find once they were set aside or changed as trial runs?

**Summary.** Every Block Checked ended with eight rules questioned, and Paul's answer was to do them as trial runs, each a value or a line of configuration with its way back written beside it. Six rules were set aside. The transform rotation took 9.7% of the CPU machines' hours, 1,496 jobs in three days, making patches the game cannot load. Fifteen clone rounds shipped no clone; the best, round 8, read +2.11 ± 1.99 against the Scholar. Boburner's island made fourteen milestones that read −6.78 a seat on average in the game, where calber's eight read +0.17 and one was shipped. The rule of a dial moved again fired twice in a week; the anchor reads gave way to the yardstick and a line that comes off; the hold on w_pos_fortify 0.4 dated from game 4. Two rules were changed. The trade limit is 2.5 floors up to a gain of +1.0 a seat and grows in proportion past it, so w_smooth = 0.525 at +3.3, giving up 4.7 floors, is within 8.25. The first read is 150 seeds where it was 55, since (8.1 ÷ 4.9)² = 2.7. The review found one fault: with the held-out bar at z 2.5 and one read of 400 seeds, good to 0.40 a seat, only a read of +1.0 could pass, and a trial truly worth +0.3 passed four times in a hundred; a promising, undecided read is now read on, up to six reads and 2,400 seeds, good to 0.17. With the trade rule changed, w_smooth = 0.525 can reach main by itself, at about half a point of kills less deaths a seat.

!html(reopened/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work the same day changed parts of this story. The First Morning (13 November) found that a minute after the line came off at 09:26, the next pass put all ten orphaned promotions back, because the run loop did not know the state "orphaned"; the fix made it an end, and the line came off again at 09:33 and stayed off. At Paul's word the morning's values became the planner's defaults, so "default" in Table I's last column now means the new design: to go back, set the old number. The Loop Closed (13 November) records the first trade let through, w_smooth = 0.525 (w20026), +3.46 ± 0.54 held out for 0.44 kills less deaths a seat, 4.4 floors where its limit was 8.7, on Paul's word "let it through"; it also marked every one of boburner's read milestones as no rung of the ladder. Where the Seeds Went (13 November) found that line proved at +3.91 ± 0.11 a seat over main on 9,600 seeds and held off main by one map; it set the first read-on bar at z 0.25, where the ease of 0.5 had left it at z 0, and stopped the wide trials. Winning Scalars (20 November) counts w_smooth's walk on main from 0.05 to 0.525 alone and then to 0.7625, and shows boburner's island still making segments on 16 November.

<!-- /form:update -->

**Abstract.** *Every Block Checked* [2] ended with eight things open and eight rules questioned. Paul's answer: "Do them. Implement. We are fixing old training decisions. Adapt. Just trial runs. After you code it, review it again, write a lab report about the changes with diagrams, and also do another round of following your suggestions as you find more out." **Every change here is a trial run: a value or a line of configuration, with the way back written beside it** (Table I). **Six rules were set aside.** The transform rotation took **9.7% of the CPU machines' hours** (1,496 jobs in three days) making patches that no promotion can take. The clone rounds ran fifteen times, and no clone was shipped. Boburner's island made fourteen milestones that read **−6.78 a seat** on average in the game, where calber's eight read +0.17 and one was shipped. The rule that a dial moved in the last two generations needs z 3 fired twice in a week, and the bar of z 2.5 and the settling line now do its work. The anchor reads are replaced by the yardstick and by a line coming off. The hold on `w_pos_fortify` 0.4 dated from game 4. **Two rules were changed.** The trade rule's limit now grows with the gain: up to +1.0 a seat it is 2.5 floors as before, and past that in proportion, so `w_smooth = 0.525` at +3.3, giving up 4.7 floors, is within 8.25. And the first read is 150 seeds where it was 55, the same design at today's swing. **The review found one fault in the day's own work**: with the held-out bar back at z 2.5 and one held-out read of 400 seeds, only a read of +1.0 could pass, and a trial truly worth +0.3 would pass four times in a hundred. A held-out read that is promising and undecided is now read on, up to six reads. **One consequence is said plainly: with the trade rule changed, `w_smooth = 0.525` can now reach main by itself**, at a cost of about half a point of kills less deaths a seat. Section XII says how each trial will be judged and what would turn it back. Section XIII is the next round.

*Index Terms*: trial runs, reversible configuration, cost accounting, selection bias, sequential testing, proportional limits, Goodhart's law, code review.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Many computers play a game over and over to teach a tank's brain to play better. Over the weeks, people wrote rules for how the computers work, and some old rules no longer helped. So eight old rules were tried a new way, each with a note on how to put it back. Six rules were stopped. One made the computers build pieces the game could not use. One kept making copies of a brain that were never better. One computer's practice field made brains that lost in the real game. Two rules were changed: a brain that scores much more may now fight a little worse, and each new idea is tested on more games. Then everything was checked again, and one mistake was found: a good idea had almost no chance to pass. Now a promising idea gets more turns before it is judged. (Figs. P1 and P2.)

!html(reopened/form/pass1.html)

**For everyone.** The search reads trials, changes to the game brain's dials, in seeded games on the CPU machines. A trial that passes its first read, its stages and a held-out read becomes a generation on the line, which the proof reads against treadcore's main. Eight rules of this search were reopened as trial runs, each with its way back written beside it. Six were set aside: the transform rotation, a tenth of the CPU hours spent on patches the game cannot load; fifteen clone rounds, none shipped; boburner's island, whose milestones lost in the game; the rule for a dial moved again; the anchor reads, now the yardstick's job; and an old hold on one dial. Two were changed: a larger gain may give up more in fights, and the first read is 150 seeds. The review found that one held-out read at the new bar could pass almost nothing, so a promising read is now read on. (Figs. P3 and P4.)

!html(reopened/form/pass2.html)

**For the engineer.** The trade limit L, in floors of 0.10 kills less deaths, is 2.5 while the held-out gain g ≤ G, and L = 2.5 × g ÷ G past it, with G = trade_gain = 1.0: at g = 3.3, L = 8.25, and w_smooth = 0.525 gives up 4.7. A read's z for a true gain δ is z = δ × √n ÷ σ, n the seeds and σ a seed's swing; at σ = 8.1, not 4.9, the same design wants (8.1 ÷ 4.9)² = 2.7 times the seeds: 150 for 55. A held-out read of n = 400 has an error e = σ ÷ √n, about 0.40, and passes when z = μ ÷ e ≥ 2.5, μ its mean: it must say +1.0, and a true +0.3, at z ≈ 0.74, passes 4 in 100. Now a pooled z from 1.0 to 2.5 is read on, up to six reads: n = 2,400, e ≈ 0.17. (Figs. P5 and P6.)

!html(reopened/form/pass3.html)

<!-- /form:passes -->

## I. The instruction, and the method

<!-- form:map1 -->

!html(reopened/form/map1.html)

<!-- /form:map1 -->

Paul, 13 November: "Commit. Push. Write a lab report about removing and fixing the following 8 items. Do them. Implement. We are fixing old training decisions. Adapt. Just trial runs. After you code it, review it again, write a lab report about the changes with diagrams, and also do another round of following your suggestions as you find more out."

<!-- form:s1 -->

!html(reopened/form/s1.html)

<!-- /form:s1 -->

**The method was the same for each.** Read what the rule had cost and what it had bought, from the queue. Change it by a value where a value existed, and make one where it did not, with 0 or the old number meaning "as it was". Prove the code in `board-check`. Say how to undo it. Then read the whole day's changes again, for what they do together.

<!-- form:g1 -->

!html(reopened/form/g1.html)

<!-- /form:g1 -->

<!-- form:b1 -->

!html(reopened/form/b1.html)

<!-- /form:b1 -->

!html(reopened/dia-map.html)

*Diagram 1. The line's gates on the evening of 13 November: what was kept, what was changed, what was set aside, and what the day added. Each box's first line says which.*

| Trial run | Where | Was | Is | To undo |
|---|---|---|---|---|
| The transform rotation | `plan.json` `rotation` | the transform lane | `false` | put `{"transform": [["patch", {}]]}` back |
| The clone rounds | value `clone_every_h` | 12 | 0 | `fleet-tune.py Q clone_every_h default` |
| Boburner's island | `config.json`, `off` on boburner-cuda | on | off | `fleet-queue.py Q assign boburner-cuda crucible on` |
| A dial moved again | value `settle_gens` | 2 | 0 | `settle_gens default` |
| The anchor reads | value `anchor` | 3 | 0 | `anchor default` |
| The hold | `hold.json` | `w_pos_fortify` 0.4 | empty | `fleet-tune.py Q hold w_pos_fortify 0.4` |
| The trade rule's limit | value `trade_gain` | 0 (fixed) | 1.0 | `trade_gain default` |
| The first read | `plan.json` `weights.seeds` | 55 | 150 | set 55 |
| Held-out reads | value `held_reads` | 1 | 6 | `held_reads default` |
| The held-out bar | values `ease_max`, `ease_now` | 1.5 | 0.5 | set 1.5 |
| One dial at a time | value `far_share` | 0.25 | 0.5 | `far_share default` |
| The line settling | value `settle_seeds` | off | 9,600 | 0 |
| The yardstick | value `rating_seeds` | off | 2,000 | 0 |
| A second lane | `config.json`, saskatchewan-2 | none | one | remove the entry |

*Table I. Every trial run of the day and the way back. A value is moved on the Values page or with `tools/fleet-tune.py`; all are live at the next pass and none restarts a job.*

## II. Where the hours went

<!-- form:map2 -->

!html(reopened/form/map2.html)

<!-- /form:map2 -->

!html(reopened/fig-hours.html)

*Fig. 1. The CPU machines' job-hours from 10 November to the morning of the 13th, by the kind of job. The lighter bar is the rotation, set aside here.*

| Kind | Jobs | Hours | Share |
|---|---|---|---|
| Reads on | 4,741 | 193.0 | 41.2% |
| First reads | 3,510 | 167.1 | 35.7% |
| The transform rotation | 1,496 | 45.2 | **9.7%** |
| Held-out reads | 829 | 39.0 | 8.3% |
| The proof | 128 | 18.8 | 4.0% |
| Everything else | 152 | 5.1 | 1.1% |

*Table II. The same, in numbers. The iMac and the cards are left out.*

<!-- form:s2 -->

!html(reopened/form/s2.html)

<!-- /form:s2 -->

## III. The transform rotation

<!-- form:map3 -->

!html(reopened/form/map3.html)

<!-- /form:map3 -->

!html(reopened/dia-rotation.html)

*Diagram 2. The rotation's one lane. `rotate()` asks a patch run; its censuses put a transform of two steps in a slot; `auto_promote()` passes over anything with a patch in it, because the game has no file for a slot.*

<!-- form:s3 -->

!html(reopened/form/s3.html)

<!-- /form:s3 -->

**A tenth of the fleet made what could not be used.** The planner's own comment says it: "NOT A TRANSFORM, YET. The slot's file lives with the queue and the game has none: promoted, `patch = k` would stop every game that starts. It waits for a person." Ninety-three patch runs finished in the week. `plan.json`'s `rotation` is now `false`. The lane comes back when the game can load a slot.

<!-- form:g2 -->

!html(reopened/form/g2.html)

<!-- /form:g2 -->

## IV. The clone rounds

<!-- form:map4 -->

!html(reopened/form/map4.html)

<!-- /form:map4 -->

!html(reopened/dia-clone.html)

*Diagram 3. A clone round: record the rules, train a net to copy them on calber's card, judge it beside the rules.*

!html(reopened/fig-clone.html)

*Fig. 2. Every clone round: the clone less the Scholar it would replace, ± 2 se. A clone ships when it is past two errors.*

<!-- form:s4 -->

!html(reopened/form/s4.html)

<!-- /form:s4 -->

**Fifteen rounds, none shipped.** Twelve clones read under the Scholar and three over, none of them past its error (the best, round 8, +2.11 ± 1.99). A round costs ten CPU jobs of recording, a few minutes of one card and a judging census, twice a day. `clone_every_h` is 0. A clone that mines and fights wants a frozen trunk in the trainer (treadcore LR 135): until that is built a round reads the same answer.

<!-- form:g3 -->

!html(reopened/form/g3.html)

<!-- /form:g3 -->

## V. Boburner's island

<!-- form:map5 -->

!html(reopened/form/map5.html)

<!-- /form:map5 -->

!html(reopened/dia-island.html)

*Diagram 4. The three islands and the bridge that reads their milestones in the game.*

!html(reopened/fig-isles.html)

*Fig. 3. Every milestone the bridge read in the game, less the shipped Gladiator, by the island that made it. The larger mark was shipped.*

| Island | Milestones read | Mean in the game | Range | Shipped |
|---|---|---|---|---|
| boburner | 14 | **−6.78** | −8.75 to −4.72 | 0 |
| calber | 8 | +0.17 | −1.35 to +2.28 | 1 |

*Table III. The bridge's 22 reads. Whitewolf's island has made no milestone the bridge read.*

<!-- form:s5 -->

!html(reopened/form/s5.html)

<!-- /form:s5 -->

<!-- form:b2 -->

!html(reopened/form/b2.html)

<!-- /form:b2 -->

**Which island made a net says more than the arena's exam does** [2]. Boburner's island has settled somewhere the game does not reward, and every milestone from it costs the bridge two censuses to say so again. Its card rests: `assign boburner-cuda crucible off`. Calber's and whitewolf's run on.

<!-- form:g4 -->

!html(reopened/form/g4.html)

<!-- /form:g4 -->

## VI. A dial moved again

<!-- form:map6 -->

!html(reopened/form/map6.html)

<!-- /form:map6 -->

!html(reopened/dia-settle-gens.html)

*Diagram 5. `noise()`'s second rule, and what does its work now.*

<!-- form:s6 -->

!html(reopened/form/s6.html)

<!-- /form:s6 -->

The rule (`SETTLE_GENS` 2, 1 November): a candidate that moves a dial moved in the last two generations must reach z 3. It was made when a held-out read passed at z 1.5 and dials wandered on luck. It fired twice in the week. With the held-out bar at z 2.5, and one block checked before the next may join, a dial cannot wander that way. `settle_gens` is 0.

<!-- form:g5 -->

!html(reopened/form/g5.html)

<!-- /form:g5 -->

## VII. The anchor reads

<!-- form:map7 -->

!html(reopened/form/map7.html)

<!-- /form:map7 -->

!html(reopened/dia-anchor.html)

*Diagram 6. The anchor's question, and the two things that answer it now.*

<!-- form:s7 -->

!html(reopened/form/s7.html)

<!-- /form:s7 -->

After each promotion the anchor read the defaults of three promotions back against today's: three censuses, 855 seeds, thirty-one times since 1 November. It was the measurement that showed the line had stopped gaining [1], and it earned its keep. But it reads different seeds each time against a moving base, and nothing acted on what it found. The yardstick asks the same question against three fixed days on fixed seeds, and a line that fails its check now comes off [2]. `anchor` is 0, which the code had to learn to mean "none".

<!-- form:g6 -->

!html(reopened/form/g6.html)

<!-- /form:g6 -->

## VIII. The hold

<!-- form:map8 -->

!html(reopened/form/map8.html)

<!-- /form:map8 -->

!html(reopened/dia-hold.html)

*Diagram 7. A hold: a value a trial may read at and never promote to.*

<!-- form:s8 -->

!html(reopened/form/s8.html)

<!-- /form:s8 -->

`w_pos_fortify` 0.4 was held on 1 November, under game 4, because its gain was all in the reward for going forward [3]. The game is at 9, the score has counted building since `SCORE_VERSION` 1, and the default has since moved to 0.0249 by other roads. The hold guarded a question that is no longer asked. `hold.json` is empty.

<!-- form:g7 -->

!html(reopened/form/g7.html)

<!-- /form:g7 -->

## IX. The trade rule

<!-- form:map9 -->

!html(reopened/form/map9.html)

<!-- /form:map9 -->

!html(reopened/dia-trade.html)

*Diagram 8. The trade rule with its limit weighed by the gain. Both outcomes are of a trial giving up 0.47 kills less deaths a seat.*

<!-- form:s9 -->

!html(reopened/form/s9.html)

<!-- /form:s9 -->

**The limit was the same whatever was bought.** A candidate could give up 2.5 times a floor, so 0.25 kills less deaths a seat, for a gain of +0.3 and for a gain of +3.3 alike. `w_smooth = 0.525` gained +2.00 to +4.32 held out and gave up 0.30 to 1.33, and was refused thirteen times [1].

<!-- form:g8 -->

!html(reopened/form/g8.html)

<!-- /form:g8 -->

<!-- form:b3 -->

!html(reopened/form/b3.html)

<!-- /form:b3 -->

**What was built** (`trade_allow`). With `trade_gain` set, the limit is 2.5 floors up to that gain a seat and grows in proportion past it. At 1.0:

<!-- form:g9 -->

!html(reopened/form/g9.html)

<!-- /form:g9 -->

| Held-out gain | Allowed, in floors | Gives up 0.47 (4.7 floors) | Gives up 1.33 (13.3 floors) |
|---|---|---|---|
| +0.3 | 2.5 | refused | refused |
| +1.0 | 2.5 | refused | refused |
| +2.89 | 7.2 | goes on | refused |
| +3.3 | 8.25 | goes on | refused |

*Table IV. The rule at `trade_gain` 1.0. The line's own check, against main, asks the same with its proved lead.*

**This is the change that most wants a person's eye.** It is a judgment about the game: that a bot scoring three points more a seat may fight half a point worse. The rule that refused it was Paul's, made on 2 November because the score was blind to fights: a guard against a measure gained by giving up what it stands for [4]. It is relaxed here as a trial, on his word, and section XI says what follows from it.

<!-- form:g10 -->

!html(reopened/form/g10.html)

<!-- /form:g10 -->

## X. The stages, and the held-out read

<!-- form:map10 -->

!html(reopened/form/map10.html)

<!-- /form:map10 -->

!html(reopened/dia-stage.html)

*Diagram 10. The stages scale with the first read; the first read now scales with the swing.*

<!-- form:s10 -->

!html(reopened/form/s10.html)

<!-- /form:s10 -->

**The first read is 150 seeds.** The stages were simulated on 29 October for a seed's swing of 4.9 a seat [1]. A read's z for a given true gain goes as the root of its seeds over the swing, so the same design at a swing of 8.1 wants (8.1 / 4.9)² = 2.7 times the seeds: 150 for 55, and stages of 150, 225, 338, 510, 750 and 1,140. The fleet reads about 390 new trials a day where it read 1,070.

<!-- form:g11 -->

!html(reopened/form/g11.html)

<!-- /form:g11 -->

<!-- form:b4 -->

!html(reopened/form/b4.html)

<!-- /form:b4 -->

!html(reopened/dia-held.html)

*Diagram 9. A held-out read that is promising and undecided is read on.*

**The held-out read is read on** (`held_more_jobs`). This is the review's finding, in the next section.

<!-- form:g12 -->

!html(reopened/form/g12.html)

<!-- /form:g12 -->

## XI. The review

<!-- form:map11 -->

!html(reopened/form/map11.html)

<!-- /form:map11 -->

The day's changes were read again together, function by function: `settling`, `orphan`, the proof's hook, `trade`, `rating`, `far_trials`, `prep_id`, `builder`.

<!-- form:s11 -->

!html(reopened/form/s11.html)

<!-- /form:s11 -->

**One fault, in the day's own work.** Raising the held-out bar to z 2.5 [2] met an older rule: "a generation takes one read" (1 November), one held-out read of 400 seeds, good to about 0.40 a seat. At z 2.5 that read must say +1.0 to pass. A trial truly worth +0.3 expects z 0.74 and passes about four times in a hundred. The line would have been able to take only gains three times the size of anything it has kept since 6 November. Now a held-out read whose pooled z is from 1.0 up to the bar is read again on fresh seeds and pooled, up to `held_reads` (6): 2,400 seeds, good to 0.17, where +0.45 can pass.

<!-- form:g13 -->

!html(reopened/form/g13.html)

<!-- /form:g13 -->

<!-- form:b5 -->

!html(reopened/form/b5.html)

<!-- /form:b5 -->

**One consequence, said plainly.** With `trade_gain` at 1.0 the refusals of `w_smooth = 0.525` no longer stand: a refusal is kept with the rule as it stood, and the rule has moved. When it is read again it will be within the limit. If the families hold it joins the line; the line's proof would then read about +3 over main, pass, and push it. **`w_smooth = 0.525` can reach main by itself**, and with it about half a point of kills less deaths a seat. That is what the trial allows. The split of `w_smooth` into its parts [2] would say which part pays and which costs, and it is not on treadcore's main yet (section XIV). A person who would rather wait for the split sets `trade_gain` to 0.

<!-- form:g14 -->

!html(reopened/form/g14.html)

<!-- /form:g14 -->

**Two smaller things.** Boburner's second lane gave nothing (1,347 seeds an hour before, 1,292 with it), where saskatchewan's gave 1,813 to 2,488 over an hour; boburner's was taken out. And a hold on the line ends eight hours after its last promotion whatever its proof has read (`SETTLE_MAX_H`): on 13 November that was 10:00, with the head at 8,000 of 9,600 seeds at 08:58.

<!-- form:g15 -->

!html(reopened/form/g15.html)

<!-- /form:g15 -->

**Not found.** No fault was found in `orphan`, the rounds of the one-dial read, the second lane's builds or the yardstick's seeds. They are proved by `board-check` and `fleet-queue-check`, and three of the four had not yet run to their end on the live fleet when this was written.

<!-- form:g16 -->

!html(reopened/form/g16.html)

<!-- /form:g16 -->

## XII. How each trial is judged

<!-- form:map12 -->

!html(reopened/form/map12.html)

<!-- /form:map12 -->

| Trial | Read | It stays if | It goes back if |
|---|---|---|---|
| The line settling, a block coming off | the Yardstick tab's orphans; the proof | lines are proved or come off within a day | the line stands held for days with nothing decided |
| Held-out bar 2.5, six reads | generations a week; the yardstick | each generation moves the yardstick's newest row | a week with no generation and candidates stuck under the bar |
| First read 150 | finds a day; reads on as a share of hours | reads on fall from 41% and finds do not | finds fall in step with trials |
| One dial at a time | which round's trials pass held out | single dials pass more often than the fit's | a round passes nothing |
| The trade limit by the gain | every "goes on by the trade rule" flag; kills less deaths on the yardstick's games | what it lets through plays as well to a person | fights fall on main and a playtest says so |
| Rotation, clones, anchors, the rule of two generations | nothing | nobody misses them | a question arises that only they answered |
| Boburner's island off | calber's milestones | calber's keep shipping | calber's stop and boburner's is wanted for variety |

*Table V. What is watched, and the sign either way.*

<!-- form:s12 -->

!html(reopened/form/s12.html)

<!-- /form:s12 -->

## XIII. The next round

<!-- form:map13 -->

!html(reopened/form/map13.html)

<!-- /form:map13 -->

Found while doing this one, in the order they would pay:

1. **Reads on are 41% of the hours.** With a first read of 150 the stages after it are the larger share of a trial. A stage's read-on bar could rise, or two stages go. To be read after three days at 150.
2. **The widened search is crowded.** Half of each generation's new trials are now one dial at a time, a third at most the A/B versions, and when stalled half are wide trials: the fit's own trials get what is left. With the bar at 2.5 "stalled" will be the usual state. Wide trials should yield to the one-dial rounds, which are the same idea done one dial at a time.
3. **The ratchet no longer ratchets.** With its ceiling and its value both at 0.5 the ease cannot move. The code of `ease()` could go, and the bar become one value.
4. **`GENERATION_EVERY_MIN`** (30) is inside what the settling line already holds.
5. **Whitewolf's island** raised "failed three segments in a row" 27 times in the week and holds 20.5 GB, over its limit. It has made no milestone the bridge read. It should be looked at before it is left running.
6. **The temperament matrix** has asked 72 trials in three rounds. What they found has not been read here.
7. **The maps' weights** [1]: still Paul's.

<!-- form:g17 -->

!html(reopened/form/g17.html)

<!-- /form:g17 -->

<!-- form:b6 -->

!html(reopened/form/b6.html)

<!-- /form:b6 -->

Items 4 and 6 were done and item 5 looked at the same morning (section XIV); 2 needed nothing, a wide trial being one a generation already.

<!-- form:s13 -->

!html(reopened/form/s13.html)

<!-- /form:s13 -->

## XIV. What happened next, and what is not done

<!-- form:map14 -->

!html(reopened/form/map14.html)

<!-- /form:map14 -->

- **The line came off at 09:26.** Its proof read −0.02 ± 0.10 over main in 10,400 seeds, and the ten generations r0220 to r0326 were orphaned by the rule [2]. The fleet builds main.
- **treadcore's main has the split and the floor** since 09:27 (2945c7e): `w_smooth`'s four parts as choices (LR 157) and `w_pos_defend` held at 0.75 or more. The A/B trials read each part from the next generation.
- **The next round, done the same morning**: the half hour between generations is 0 (`generation_every_min`), and the temperament rounds are off (`temper_every` 0): three rounds, 24 settings and 9,869 seeds, none past z 2 upward and one, `temper_engage_3` at +0.5, at −1.37 ± 0.43. Whitewolf's island was looked at and is well: its 27 warnings were all of one bad build on 6 November, and its disk is at 5.3 GB. It is left running.
- **Not done**: the yardstick's first rows were not back; the Yardstick tab was drawn and looked at with constructed rows; reads on, 41% of the hours, wait for three days at a first read of 150.

<!-- form:s14 -->

!html(reopened/form/s14.html)

<!-- /form:s14 -->

## XV. How to make it again

<!-- form:map15 -->

!html(reopened/form/map15.html)

<!-- /form:map15 -->

`python3 tools/report/reopened.py ~/code/treadcore/build/queue/grove docs/reopened` writes `docs/reopened/data.json`, the three figures and the ten diagrams; `--redraw docs/reopened` draws them again. The checks: `python3 -I tools/plans/board-check.py`, `sh tools/fleet-queue-check.sh`, `sh tools/plan-check.sh`, `cargo test`.

<!-- form:s15 -->

!html(reopened/form/s15.html)

<!-- /form:s15 -->

<!-- form:data -->

## Test Data and Simulations

What was measured, and how. The CPU machines' job-hours from 10 November to the morning of the 13th, by the kind of job, read from the queue's records, the iMac and the cards left out (Table II). The fifteen clone rounds, each the clone less the Scholar it would replace, with its error (Fig. 2). The bridge's 22 reads in the game of the islands' milestones, each less the shipped Gladiator (Table III). The rules' own record: how often the rule of a dial moved again fired, how often the anchor read, and what w_smooth = 0.525 gained held out and gave up. And the seeds an hour of boburner and saskatchewan, with one lane and with two. The report's own script, reopened.py, reads the queue and writes the numbers, the three figures and the ten diagrams.

| Measured | Value |
|---|---|
| The transform rotation, 10 to 13 November | 1,496 jobs, 45.2 hours: 9.7% of the CPU hours |
| Clone rounds; clones shipped | 15; 0, the best +2.11 ± 1.99 |
| boburner's island: milestones read, mean in the game | 14, −6.78 a seat, none shipped |
| calber's island: milestones read, mean in the game | 8, +0.17 a seat, one shipped |
| The anchor's reads since 1 November | 31, of three censuses and 855 seeds |
| w_smooth = 0.525: gained held out; gave up | +2.00 to +4.32; 0.30 to 1.33 |
| One held-out read of 400 seeds: error; a true +0.3 passes z 2.5 | 0.40 a seat; about 4 in 100 |
| Seeds an hour, one lane and two: boburner; saskatchewan | 1,347 and 1,292; 1,813 to 2,488 |

!html(reopened/form/data.html)

Fig. T1 is a simulation: the held-out rule of Section XI run forward, 200,000 trials at each true gain δ, every read of 400 seeds drawn about δ with an error of σ ÷ √400, where σ = 8.1 is a seed's swing. A trial passes when its pooled z = μ ÷ (σ ÷ √(400 × k)) reaches 2.5 after k reads, where μ is the pooled mean. Before the fix k was 1; now a pooled z from 1.0 up to 2.5 is read on, up to six reads, and one under 1.0 is not. A true +0.3 passes one read 3.9 times in a hundred, the report's four, and up to six reads 19 times; a true +0.45 passes up to six reads 41 times in a hundred. A trial worth nothing passes 1.6 times in a hundred, where one read passed it 0.6. Fig. T2 is not a simulation: it is a replay of the measured numbers in Table II.

<!-- /form:data -->

## References

[1] orrery, *Always Forward: Why the Line Has Not Gained Since 6 November, the Gain a Rule Held Back, and a Harness That Mints Only Real Blocks*, lab report, 13 November 2026.

[2] orrery, *Every Block Checked: A Line That Settles, a Block That Comes Off, One Dial at a Time, a Cliff Explained, `w_smooth` Split, and a Fixed Yardstick*, lab report, 13 November 2026.

[3] orrery, *A Stale Dial: What We Measured, What Changed, and What We Refused*, lab report, 1 November 2026.

[4] D. Manheim and S. Garrabrant, "Categorizing variants of Goodhart's law," arXiv:1803.04585, 2018.
