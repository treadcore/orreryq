# The Loop Closed: Floors That Give, the Game's Verdict Back to the Cards, a Watch That Flags, and What More CUDA Cards Would Speed

*Paul Richeson · Lab Report — IEEE Format · 13 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Fable 5.2) as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/plans/treadcore.py` (`FLOOR_GIVE`, `guard_verdict`, `game_says`, `standing`, `ladder_top`, `island_refused`, `watching`), `tools/fleet-queue.py` (`Queue.ack`, health's words), `tools/deploy-watch.py`, `tools/report/loop.py` (the diagrams and numbers here); treadcore `scripts/floors.py`, `scenario.rs` (`FLOOR_GIVE`), LR 158. The data: `docs/loop/data.json`, read at 10:37 on 13 November. The day's reports before this: [1] to [4]. orrery b4ae394 and the commit of this report; treadcore 6a706cd.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(loop/form/seal.html)

**TL;DR.** Five things closed the learning loop on 13 November: a floor now gives by 0.05 of a share, the game's verdict takes refused milestones off the cards' ladder (14 of 37, every one of boburner's that was read), and the watch flags by itself. More CUDA cards speed proposals and the wait for a credited net, not the game's own dials, and the cards' exam agrees with the game at −0.40.

**Question.** How can the learning process promote, test and accept what is good, send what the game learns back to the cards, and what would more CUDA cards speed?

**Summary.** Paul asked for a learning process in which what is good is promoted, tested and accepted, and what is learned goes back into the loop. Five things were built on 13 November. A floor gives: a family or gauntlet file under its floor by no more than 0.05 of a share passes, and the promotion moves that floor down to what was scored less a hundredth; G20 at 58% of a 60% floor now passes with a floor of 0.57, while "a raid on the held ground" at 0 of 400 is still a collapse. The game's verdict comes back to the cards: a milestone the game reads under the shipped Gladiator by two errors is no rung, and 14 of the ladder's 37 are marked, every one of boburner's that was read, a mean of −6.78 a seat in the game; the one to beat moved from boburner's M0037 to calber's M0032. An island whose last three read milestones were refused sends no migrants, and the game's net goes to every island each segment. The watch runs every ten minutes in the planner and flags each of its fourteen lines that reads BAD; a refusal is said once, as progress; and Acknowledge all works again, after one flag file broken in the power cut of 8 November had stopped it. Seen for the first time: the yardstick reads the line +3.87 ± 0.25 over main of 28 October, +1.57 ± 0.22 over 2 November's and +0.20 ± 0.22 over 6 November's; w_smooth = 0.525 was let through at +3.46 held out; and none of its four parts carries the gain alone. More cards speed proposals (three made 18 milestones in 6.4 days), breadth, and the wait for a credited net (about 2.7 days with three cards, 1.7 with six), for 384 census seeds a milestone. They do not speed the game's own dials, read in 178,000 seeds a day on the CPUs, and over 22 milestones the arena's exam agrees with the game at −0.40: so the exam first, then the cards.

!html(loop/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later reports changed parts of this story. Where the Seeds Went, the same day, read why the ship of M0030 had not landed on 10 November: the bridge knew a world champion by one size, 20,944 bytes, and since the maze the islands' nets are 23,064; the size was fixed, and the shipped net became M0030. It also found the line with w_smooth = 0.525 proved at +3.91 ± 0.11 a seat over main on 9,600 seeds and held off main by one map, flame-war-modified, which it lost by 1.96 ± 0.40; that decision was Paul's. The Orrery Q Process, 19 November, found that M0049, forced in on 15 November and refused by the game, had set every floor from its own share, and the floors were not put back when the top rung went back to M0032: of the 316 segments examined after, none held every floor. That evening the floors were set again from the standing top's share, and the standing top, M0032, was sent to every island as a migrant. Winning Scalars, 20 November, finds that the generations took w_smooth from 0.525 on to 0.7625, credited +4.38 in all; the yardstick of 19 November reads the brain +8.25 ± 0.28 a seat over main of 28 October; and boburner's champion is still sent to no island under this report's rule.

<!-- /form:update -->

**Abstract.** Paul, after *The First Morning* [4]: "I want to accept the world, the best suggested way to move forward ... and adapting the tests to just pass with current numbers. Then we can progress forward. Please use your best intuition to design a better learning process. ... Fix the milestone process to be more adaptive and cyclical. Remove bottlenecks and checkpoints: if it's good, it should promote, test and accept. Reincorporate the adjustments found back into the loop. Create a diagram explaining how adding more CUDA GPUs will accelerate this, and in what way." Asked which tests should follow the brain, he named all three kinds; asked what a drop should do: "pass on a small drop". **Five things were built.** (1) **A floor gives.** A family or a gauntlet file under its floor by no more than 0.05 of a share passes, and the promotion moves that floor down to what the new brain scored; under by more is a collapse and still refuses. (2) **The game's verdict comes back to the cards.** A milestone the game reads under the shipped Gladiator by two errors is no rung of the ladder: 14 of 37 are marked, every one of boburner's that was read, and the one to beat is calber's M0032 where it was boburner's M0037. An island whose last three read milestones were all refused sends no migrants, and the net the game ships goes to every island each segment. (3) **The watch runs by itself**, every ten minutes in the planner, and raises a flag for each check that reads `BAD`. (4) **A refusal is progress**: a candidate refused by a family is said once with its reason and wants no acknowledging. (5) **Acknowledge all works**: one flag file broken in the cut of 8 November had stopped every acknowledgment. **Three things were seen for the first time** [4]: a trade let through (`w_smooth = 0.525`, +3.46 held out for 0.44 kills less deaths), the yardstick's first day (**+3.87 ± 0.25** over main of 28 October, **+1.57 ± 0.22** over 2 November, **+0.20 ± 0.22** over 6 November), and the four parts of `w_smooth` read alone, none of which carries its gain by itself. **On the cards:** more of them speed proposals, breadth and the wait for a credited net, each in proportion or better. They do not speed the search of the game's own dials, which is read in whole games on the CPUs. And they make more of what the arena likes, which over 22 milestones agreed with the game at −0.40.

*Index Terms*: adaptive thresholds, regression tolerance, closed-loop selection, island model, migration, coevolution, hall of fame, parallel speedup, alerting.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Many computers are teaching a tank to play a game better. Some of them, the ones with fast graphics cards, grow little brains of their own, and the real game tests each one. Before, a new idea that was good but missed one small test by a hair was thrown away, and a little brain the real game said was worse still stood at the top of the ladder for the others to copy. Now a small slip is forgiven and that test's bar is moved down a little; a brain the game says no to comes off the ladder and is not copied; and a watcher checks everything by itself and raises a flag only when something is wrong. More fast cards would grow more little brains, faster, but they cannot do the testing that happens in the real game. (Figs. P1 and P2.)

!html(loop/form/pass1.html)

**For everyone.** The game's own brain is a scripted player whose dials are tuned on the CPU machines: a search proposes changes, reads them in whole games, and what passes the gates joins a line that settles before it reaches main. Beside it, three CUDA cards each run an island of 2,048 nets; a champion that wins the cards' exam becomes a milestone, and a bridge plays it in the real game against the shipped Gladiator. Three things broke the loop: a candidate a point under one floor was refused whole; a milestone the game refused stayed the cards' bar and spread to the other islands; and the page asked for attention 23 times. Now a floor gives a little and moves down, the game's refusal takes a milestone off the ladder, and the watch flags only what reads BAD. More cards speed proposals, not the dials. (Figs. P3 and P4.)

!html(loop/form/pass2.html)

**For the engineer.** A score s passes its floor f when s ≥ f − g, where g = FLOOR_GIVE = 0.05 of a share; at a promotion the floor becomes s − 0.01, so G20, with s = 0.58 and f = 0.60, gets 0.57; a score under f − g is a collapse. With d a milestone's lead over the shipped Gladiator in the game and e its standard error, it is refused when d + 2e < 0, and the one to beat is the newest not refused. With p a card's chance of a credited milestone in a day and N the cards, the chance that at least one has one is P = 1 − (1 − p) to the power N, and the wait is about 1 ÷ P days: for p = 1 ÷ 7, 2.7 days with three cards and 1.7 with six. A read in the game is two censuses of 192 seeds, 384 in all. (Figs. P5 and P6.)

!html(loop/form/pass3.html)

<!-- /form:passes -->

## I. The design, in one picture

<!-- form:map1 -->

!html(loop/form/map1.html)

<!-- /form:map1 -->

!html(loop/dia-loop.html)

*Diagram 1. The learning process on the evening of 13 November. Above, the game's own brain: the search, the reads, the gates, the line that settles, and main. Below, the cards: the islands, a milestone, the bridge that reads it in the game. Dashed arrows are what comes back: an orphaned block's trial to the search, main to the yardstick, and, new here, the game's verdict to the islands.*

<!-- form:s1 -->

!html(loop/form/s1.html)

<!-- /form:s1 -->

**The principle Paul asked for is one sentence: if it is good, it is promoted, tested and accepted, and what was learned goes back in.** Three places broke it before today. A candidate good by points and a point under one floor was refused whole. A milestone the game refused stayed the cards' own bar and spread to the other islands. And what needed a person stood beside what did not, so the page that asks for attention asked for it 23 times.

<!-- form:g1 -->

!html(loop/form/g1.html)

<!-- /form:g1 -->

## II. A floor gives

<!-- form:map2 -->

!html(loop/form/map2.html)

<!-- /form:map2 -->

!html(loop/dia-floor.html)

*Diagram 2. The three things a score under a floor can be.*

<!-- form:s2 -->

!html(loop/form/s2.html)

<!-- /form:s2 -->

**What was built.** treadcore (LR 158, 6a706cd): the families' test reads `FLOOR_GIVE`, a share, and a family within it of its floor "holds, a small drop". `scripts/floors.py` reads the families' lines and the gauntlet's table against the scenario files; a small drop passes and, at a promotion, its floor is rewritten to what was scored less a hundredth; a collapse exits 1 with nothing written. orrery: the value `floor_give` (0.05; 0 is every floor a wall, as it was) reaches the families' jobs, the guard's verdict and the promotion, whose commit now carries the scenario files.

<!-- form:g2 -->

!html(loop/form/g2.html)

<!-- /form:g2 -->

| Case | Before | Now |
|---|---|---|
| G20 at 58% of a 60% floor (seven candidates in a week) | waits | passes; G20's floor becomes 0.57 |
| a family at 52% of 55% | refused | passes; its floor becomes 0.51 |
| "a raid on the held ground" at 0 of 400, floor 95% | refused | refused: a collapse |

*Table I. The rule on three real cases.*

**The third kind of test needed nothing new but one line.** The brain's unit tests have read a pinned brain, not the defaults, since treadcore's LR 147: no promotion has failed on a moved default since 5 November. The one that failed today was this morning's own test of the split, which expected `w_smooth` off by default. It names `w_smooth` now.

<!-- form:g3 -->

!html(loop/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(loop/form/b1.html)

<!-- /form:b1 -->

**What it costs, said plainly.** A floor moved down stays down until a person raises it. A run of small drops can walk a floor a long way, five points at a time. *[Correction, 8 December 2026: By the rule of Section II, a drop of up to 0.05 passes and the floor is rewritten to what was scored less 0.01, so one promotion can move a floor down 0.05 + 0.01 = 0.06, six points. Table I's two passes moved theirs 0.03 (0.60 to 0.57) and 0.04 (0.55 to 0.51).]* The watch's `floors` line lists each floor moved.

<!-- form:g4 -->

!html(loop/form/g4.html)

<!-- /form:g4 -->

## III. The game's verdict comes back to the cards

<!-- form:map3 -->

!html(loop/form/map3.html)

<!-- /form:map3 -->

| Island | Milestones | Read in the game | Refused | Credited | Mean in the game |
|---|---|---|---|---|---|
| boburner | 17 | 14 | **14** | 0 | **−6.78** |
| calber | 19 | 8 | 0 | 1 | +0.17 |
| whitewolf | 1 | 0 | 0 | 0 | — |

*Table II. The ladder of the maze home, 37 milestones, by the island that made each. "Refused" is read under the shipped Gladiator by two errors.*

<!-- form:s3 -->

!html(loop/form/s3.html)

<!-- /form:s3 -->

**Before.** The card elected and the game credited, and there it ended. Each of boburner's fourteen stood in turn as the newest rung, the one every island's next champion was examined against and the reference of every gauntlet; and each segment took the other islands' newest champions as migrants, boburner's among them.

<!-- form:g5 -->

!html(loop/form/g5.html)

<!-- /form:g5 -->

<!-- form:b2 -->

!html(loop/form/b2.html)

<!-- /form:b2 -->

**What was built** (`game_says`, `standing`, `ladder_top`, `island_refused`).

- **A refused milestone is no rung.** The bridge writes its read on the milestone. The ladder the segments are sent leaves the refused out, and the one to beat is the newest standing. At 10:35 that moved from M0037 (boburner) to **M0032 (calber)**.
- **A refused island sends no migrants** while its last three read milestones were all refused. It still receives them: migration between islands is what keeps them one search and not three [6].
- **The game's net goes to every island**, each segment, beside the standing islands' champions: what the game credited is what the cards grow from, a hall of fame of one [5].
- **A refusal is said once**, as progress, with the read.

<!-- form:g6 -->

!html(loop/form/g6.html)

<!-- /form:g6 -->

**What was not built.** A champion is still read in the game only once the card has elected it a milestone: the game does not yet read an island's best when no milestone comes. And an island is pulled by migrants, not restarted: boburner's population is what it was.

<!-- form:g7 -->

!html(loop/form/g7.html)

<!-- /form:g7 -->

## IV. What more CUDA cards would speed

<!-- form:map4 -->

!html(loop/form/map4.html)

<!-- /form:map4 -->

!html(loop/dia-gpu.html)

*Diagram 3. A card is an island. What rises with the number of cards, what it costs the CPUs, and what no card touches.*

<!-- form:s4 -->

!html(loop/form/s4.html)

<!-- /form:s4 -->

**Three things rise with the cards.**

1. **Proposals, in proportion.** A card runs one island: 2,048 nets for 100 generations a segment, about forty minutes with its gauntlet. Three cards made 18 milestones of their own in 6.4 days, under three a day. Six would make about six.
2. **Breadth.** Each island is its own lineage. With the game's net going to all of them, more islands are more starts from the same credited place.
3. **The wait for a credited net, better than in proportion at first.** If a card's chance of a credited milestone in a day is *p*, the chance that at least one of *N* has one is 1 − (1 − *p*)^*N*. Calber's record is one credited in eight read, about one a week. At that rate for each card, three cards wait about 2.7 days for the next and six about 1.7: each card added shortens the wait, by less each time. *[Correction, 8 December 2026: With p = 1 ÷ 7 a day, the formula gives one card a wait of 1 ÷ p = 7 days, three cards 1 ÷ (1 − (6 ÷ 7)³) ≈ 2.7 and six about 1.7, as said. So three cards shorten one card's wait 7 ÷ 2.7 ≈ 2.6 times and six 7 ÷ 1.7 ≈ 4.2 times: less than in proportion (3 and 6 times), not better, as "by less each time" says. The Abstract's "each in proportion or better" says the same of the wait.]*

<!-- form:g8 -->

!html(loop/form/g8.html)

<!-- /form:g8 -->

<!-- form:b3 -->

!html(loop/form/b3.html)

<!-- /form:b3 -->

**One thing rises with them and is cheap.** Every milestone is read in the game: two censuses of 192 seeds, 384 in all. Six a day is 2,300 seeds, a little over 1% of what the CPU machines read; even twenty cards would ask about 4%.

<!-- form:g9 -->

!html(loop/form/g9.html)

<!-- /form:g9 -->

**Two things no card speeds.**

- **The game's own brain.** Its dials are read in whole games of treadcore on the CPUs, 178,000 seeds a day whatever the cards do [1]. A card reads no census: the scripted brain is not on it. The line, its proof and the yardstick are all CPU work.
- **The arena's judgment.** Over the 22 milestones the bridge has read, a milestone's margin in the arena's exam and its read in the game agree at **−0.40**. More cards make more of what the arena rewards. Until the exam rewards what the game does, a fourth card buys mostly more refusals, now at least refused quickly and kept off the ladder.

<!-- form:g10 -->

!html(loop/form/g10.html)

<!-- /form:g10 -->

**So the order is: the exam, then the cards.** And one use of a card that would change the first limit: a census of the scripted brain on the card. That is a port of the game's rules to CUDA, not a setting, and it is the only road by which a card would speed the dials.

<!-- form:g11 -->

!html(loop/form/g11.html)

<!-- /form:g11 -->

## V. The watch flags, and the page asks for less

<!-- form:map5 -->

!html(loop/form/map5.html)

<!-- /form:map5 -->

!html(loop/dia-flags.html)

*Diagram 4. Which flags want a person.*

<!-- form:s5 -->

!html(loop/form/s5.html)

<!-- /form:s5 -->

- **The watch runs in the planner** every ten minutes (`watching`), keeps its fourteen lines in `plan/deploy-watch.json`, and raises a flag of kind `watch` for each that reads `BAD`. Two lines were added: the ladder (what the game refused, the one to beat, who sends no migrants) and the floors moved.
- **A candidate refused by a family is progress**, with the family and the count: "grove/w18795 is refused, as it should be: a raid on the held ground held 0 of 400 (floor 95.0%)". Seven of the 23 flags on the page that morning were these.
- **Acknowledge all.** `Queue.ack` read every flag file with no guard. One, written twice over in the power cut of 8 November, was not JSON ("Extra data: line 1 column 193"), and every acknowledgment died on it before reaching another. It passes over what it cannot read; the file is mended; the sixteen flags still standing were acknowledged at Paul's word.
- **Health says what is so**: the bar "stands there: a dry spell widens the search and does not lower it".

<!-- form:g12 -->

!html(loop/form/g12.html)

<!-- /form:g12 -->

## VI. Seen for the first time

<!-- form:map6 -->

!html(loop/form/map6.html)

<!-- /form:map6 -->

**The yardstick's first day** (the line as it stood at 08:12, f1ce347, on 2,000 seeds a brain):

| Against main of | Today's lead, a seat | Dials that differ |
|---|---|---|
| 28 October | **+3.87 ± 0.25** | 47 |
| 2 November | **+1.57 ± 0.22** | 40 |
| 6 November | +0.20 ± 0.22 | 22 |

*Table III. The first rows of `plan/rating.json`. They say by another road what the proof and the anchors said [1]: real gains through the first week, and none measurable since 6 November.*

<!-- form:s6 -->

!html(loop/form/s6.html)

<!-- /form:s6 -->

**A trade let through.** `w_smooth = 0.525` (w20026) read +3.46 ± 0.54 held out and gave up 0.44 kills less deaths a seat, 4.4 floors where the rule weighed by its gain allows 8.7. Paul's word on it that morning: "let it through". Its first promotion failed on the test of Section II; with that mended the planner asked again by itself (r0332), and it was running when this was written.

<!-- form:g13 -->

!html(loop/form/g13.html)

<!-- /form:g13 -->

<!-- form:b4 -->

!html(loop/form/b4.html)

<!-- /form:b4 -->

**The parts of `w_smooth`, each on alone** (first reads of 150 seeds, asked ahead of the A/B queue at Paul's word):

| Part | Score, a seat | Kills less deaths |
|---|---|---|
| the turret's confirmation | −2.09 ± 0.71 | −0.14 ± 0.14 |
| the stance's advance scalar | +0.03 ± 0.71 | −0.05 ± 0.11 |
| resupply by the doctrine alone | +1.93 ± 0.87 | **−1.46 ± 0.14** |
| the rung's confirmation | +0.31 ± 0.64 | +0.09 ± 0.12 |
| all of `w_smooth` 0.525 | +4.29 ± 0.90 | −0.34 ± 0.20 |

*Table IV. One read each; the held-out reads of the first two were inside their noise.*

<!-- form:g14 -->

!html(loop/form/g14.html)

<!-- /form:g14 -->

**No part carries the gain alone.** Resupply by the doctrine carries about half of it and more than all of the fights lost; the turret's confirmation costs by itself. What is left is the blend, the one thing the four switches do not cover, or the parts together. These are single reads and settle nothing yet.

<!-- form:g15 -->

!html(loop/form/g15.html)

<!-- /form:g15 -->

## VII. What is open

<!-- form:map7 -->

!html(loop/form/map7.html)

<!-- /form:map7 -->

- **The exam** that elects a milestone on the card still rewards what the game does not. This is the largest thing left on the cards' side.
- **The game reading an island's best champion** when no milestone comes, and **restarting an island** the game keeps refusing: not built.
- **The blend of `w_smooth`** is not split from its switches.
- **A generation that settles and is proved** has still not been seen. r0332 is the first that could.
- **Floors can walk down.** Nothing raises one back.
- **The shipped Gladiator is still M0015**, though the bridge credited M0030 on 10 November: why that ship did not land has not been read.

<!-- form:s7 -->

!html(loop/form/s7.html)

<!-- /form:s7 -->

## VIII. How to make it again

<!-- form:map8 -->

!html(loop/form/map8.html)

<!-- /form:map8 -->

`python3 tools/report/loop.py ~/code/treadcore/build/queue/grove docs/loop` writes `docs/loop/data.json` and the four diagrams. The checks: `python3 -I tools/plans/board-check.py`, `sh tools/fleet-queue-check.sh`, `cargo test`; in treadcore, `cargo test -p treadcore-brain --release`.

<!-- form:s8 -->

!html(loop/form/s8.html)

<!-- /form:s8 -->

<!-- form:data -->

## Test Data and Simulations

What was measured, and how. The report's own script, loop.py, read the treadcore queue's grove and the planner's files at 10:37 on 13 November and wrote the numbers and the four diagrams: the 37 milestones of the maze home's ladder by the island that made each, with how many the bridge had read in the game, refused and credited, and each read's lead over the shipped Gladiator (Table II); the yardstick's first rows, the line as it stood at 08:12 against three old mains on the same 2,000 seeds (Table III); the four parts of w_smooth, each a first read of 150 seeds (Table IV); and the watch's fourteen lines. The floors' rule was tried on three real cases (Table I).

| Measured | Value |
|---|---|
| Milestones on the ladder; read in the game; refused | 37; 22; 14 |
| boburner's refused, of those read; mean in the game | 14 of 14; −6.78 |
| calber's read; credited; mean in the game | 8; 1; +0.17 |
| Yardstick: the line against main of 28 October; 2 November; 6 November | +3.87 ± 0.25; +1.57 ± 0.22; +0.20 ± 0.22 |
| w_smooth = 0.525: held out; kills less deaths given up | +3.46 ± 0.54; 0.44 |
| Milestones three cards made | 18 in 6.4 days |
| Census seeds a milestone; the CPU machines' seeds a day | 384; 178,000 |
| The exam's margin against the game's read, over 22 milestones | −0.40 |

!html(loop/form/data.html)

Fig. T1 is a simulation: the report's own formula, the chance that at least one of N cards has a credited milestone in a day, P = 1 − (1 − p) to the power N, run for one to six cards with p = 1 ÷ 7, calber's one credited net a week, and turned into a wait of 1 ÷ P days. It gives the report's 2.7 days for three cards and 1.7 for six. Each bar's note is the wait in proportion, 7 days divided by the cards, and the formula's wait is longer at every count past one. The measured numbers are in the table above and in the report's Tables II to IV.

<!-- /form:data -->

## References

[1] orrery, *Always Forward*, lab report, 13 November 2026.

[2] orrery, *Every Block Checked*, lab report, 13 November 2026.

[3] orrery, *Old Decisions, Reopened*, lab report, 13 November 2026.

[4] orrery, *The First Morning*, lab report, 13 November 2026.

[5] C. D. Rosin and R. K. Belew, "New methods for competitive coevolution," *Evolutionary Computation*, vol. 5, no. 1, pp. 1–29, 1997.

[6] E. Cantú-Paz, "A survey of parallel genetic algorithms," *Calculateurs Parallèles, Réseaux et Systèmes Répartis*, vol. 10, no. 2, pp. 141–171, 1998.
