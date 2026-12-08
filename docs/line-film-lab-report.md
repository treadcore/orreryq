# Three Generations, Filmed: The Line from Question to Commit, a Crowd of Duels That Are Really Different, and Every Wire in Its Node's Color

*Paul Richeson · Lab Report — IEEE Format · 5 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/montage.py` (`line_story`, `line_act`, `chain_frames`, `node_hue`, `moments`), `src/pipeline.rs` (the Flow's walked road), `src/montage.rs` (the Mind player's wires), `tools/plans/treadcore.py` (the run's words, "on the line at"); crucible `src/crucible.cu` (`--trace-spread`); orrery commit 91cd3ba, crucible commit 8d15995. The film: `docs/line-film/montage-0004.mp4`, also `output/treadcore-montage-0004.mp4`. Reports of 4 and 5 November: *Seeing the Brain Grow* [1] and *The Duty Cycle* [2].

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(line-film/form/seal.html)

**TL;DR.** On 5 November the auto mode committed three generations of the game's brain to the line, r0196, r0199 and r0201, and none is on main: the hourly proof read the line at z 1.87, then z 0.25, short of its bar of z 3. Montage 4 films them, and its 128 duels a chapter, once only eight to twelve different games, are now 120 to 128.

**Question.** How did the day's three generations go from question to commit, were they pushed and were they the auto mode's own, and how can montage 4 show that story with a crowd of duels that are really different?

**Summary.** On the evening of 5 November the line committed its third generation of the day. r0196 (w10839), r0199 (w11139) and r0201 (w11352) are committed to the line, the branch orrery/accepted that all nine machines build, and none is pushed: main is still r0186's, and takes the line only when the hourly proof reads it past main at z 3. The proof read the line at r0199's head +0.33 ± 0.18 over 2,400 seeds (z 1.87), and at r0201's head, its first read, +0.08 ± 0.31 over 800 (z 0.25). Each generation passed its own held-out read: r0196 at z 2.04, r0199 at z 2.78 in thirty-one minutes from question to commit, r0201 at z 1.65, exactly the bar. All five promotion tries were asked by the auto mode; w10839's first two failed, at the writer and at the commit, neither its numbers' fault, and three commits mended them. Montage 4 opens on the line, its chains, dials and investigation, then twelve crucible chapters. A count showed that the old films' 64 duels were only eight to twelve different games, because the nets are deterministic; a new crucible flag moves each duel's start by up to three tiles, and each chapter is now 120 to 128 different duels, with lavender ghosts of the five champions before, a half-speed kill shot, the hardest win and a loss, and every wire in its source node's color. The film is 275 s long, 12.8 MB, and took 353 s to make.

!html(line-film/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** The line reached main the next morning. On 6 November at 11:17 the proof read the line past main at +0.54 ± 0.15 over 4,000 seeds, z 3.73, five reads pooled, and main took the line's four generations, r0196, r0199, r0201 and r0209, after 20 hours on the line: see *One Rule, Two Machines*, 6 November 2026. *Outgrowing Yourself*, the same day, read what the three had kept: r0196 alone +0.00 ± 0.18 over 2,400 seeds, and the three together +0.27 ± 0.11 over 6,400 seeds against the +2.02 their held-out reads claimed; a generation keeps about 0.28 of its claim. The films went on too: *Every Generation on Film*, 6 November 2026, shows montage 5, to M0015, and the first trailer, forty seconds of the line's newest two generations.

<!-- /form:update -->

**Abstract.** On the evening of 5 November the line committed its third generation of the day, r0201 (trial w11352), and Paul asked four things: what each generation's move was and how it succeeded; whether it was committed, pushed, and submitted by the auto mode or corrected by hand; that the montage show it, the chain and the arrows of the flowchart, with more investigation and more of the battles; and that the film have more ghosts and wires of different colors, so a node's connections can be followed. **All three generations are committed and none is pushed.** r0196, r0199 and r0201 stand on the local line, the branch `orrery/accepted` that every machine of the fleet builds and plays; main is still r0186's. Main takes the line only when the hourly proof reads it past main at z 3; the proof read the line at r0199's head +0.33 ± 0.18 over 2,400 seeds (z 1.87), and at r0201's head, its first read, +0.08 ± 0.31 over 800 (z 0.25). Every one of the five promotion tries of the day was asked by the auto mode. One generation needed correcting, w10839: its first try failed at the writer (a default written as a constant's name) and its second at the commit (a machine with no git identity), neither its numbers' fault; both were mended in code and the third try landed. The film, **montage 4** (Fig. 1), now opens on the line: each generation's chain revealed a job at a time with an arrow from every job to the one it followed, the dials it moved in the weights table's words, the investigation of w10839's tries with the commits that mended them, orrery's own screens with the chain lit (the Flow now numbers the stages a trial walked), and where the commits stand. Then the twelve crucible chapters, with **more ghosts**: a finding first, that the 64 duels the old films called a crowd were only eight to twelve different games, stacked, because the nets are deterministic and eleven opponents from one start can play only eleven ways. A new crucible flag moves each duel's start by up to three tiles; each chapter is now 120 to 128 different duels. The champions of the five chapters before stand in the followed duel as lavender ghosts. **More battles**: each chapter replays its kill shot at half speed and closer, and shows its hardest win and a loss. **The wires** take their source node's color, drawn over the layers from a dot to a ring, dotted when they inhibit. The film is 275 s long, 12.8 MB, and took 353 s to make.

*Index Terms*: neuroevolution, visualization of neural networks, provenance, continuous delivery, statistical acceptance testing, small multiples, deterministic simulation.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** A game has a brain made of hundreds of little knobs. Every day a room of computers tries turning a few knobs and plays thousands of games to see whether the brain got better. When a change wins, it is written in a notebook called the line, which every computer uses, but not yet in the book every player gets, called main. Main waits until the whole notebook wins again and again. On this day three changes went into the notebook and none into the book yet, and that is the rule working. Then we made a movie of it. The movie also shows little tank robots that learn. Before, most of their games were secretly the same game, stacked on top of one another. Now each game starts a little differently, so the crowd is a real crowd, and each wire in a robot's brain has its own color, so you can follow it. (Figs. P1 and P2.)

!html(line-film/form/pass1.html)

**For everyone.** Two things grow in this fleet. The line grows the game's own brain, treadcore's rules with about three hundred dials. A trial moves a few dials; it is read on 55 seeds, read on while it stays above a bar, then read on 400 seeds no search has seen; it must pass nine scenario families, a gauntlet of 22 tests and 168 unit tests; then the auto mode commits it to the line, a branch every machine builds. Main, the game a player installs, takes the line only when an hourly proof reads it far past main. On 5 November three generations were committed this way; none is on main yet. One, w10839, failed twice first, at the writer and at the commit, faults of the machinery, mended in code. The other thing is crucible: small neural networks evolving on the GPUs. Montage 4 films both, with duels that are really different. (Figs. P3 and P4.)

!html(line-film/form/pass2.html)

**For the engineer.** A read gives a trial's mean margin μ over the defaults and its standard error σ, and z = μ ÷ σ. A held-out read passes at z ≥ 1.65; the proof of the line against main, at z ≥ 3. Reads are pooled by inverse variance: μ = Σ wᵢ μᵢ ÷ Σ wᵢ and σ = 1 ÷ √(Σ wᵢ), where wᵢ = 1 ÷ σᵢ² is read i's weight. r0199's four held-out pieces of 100 seeds pooled to +0.50 ± 0.18, z 2.78; r0201's to +0.56 ± 0.34, z 1.65, exactly the bar. The proof read the line at r0199's head +0.33 ± 0.18 over 2,400 seeds, z 1.87, short of 3. In the film, a deterministic net from one start plays only as many games as it has opponents; the spread moves each tank up to S = 3 tiles, by dice that are the duel's index. The hue of node k is k × 137.5 degrees, modulo 360 degrees: the golden angle. (Figs. P5 and P6.)

!html(line-film/form/pass3.html)

<!-- /form:passes -->

## I. The question

<!-- form:map1 -->

!html(line-film/form/map1.html)

<!-- /form:map1 -->

Paul, at 19:31: "I see we just found r0201 w11352. So describe the success story of each generation's move. Is this committed? Pushed? Was it auto-submitted or corrected? Add this to the montage. Show the chain; show the arrows in the flowchart. In fact, show more investigation. Show more demonstration of the battles. Also, can you show more ghosts in the movie? Also, try for a way so that the wires are different colors, so we can see the node connections." And at 20:45, having watched it: "So good. Commit, push. Show the movie in a new lab report."

<!-- form:s1 -->

!html(line-film/form/s1.html)

<!-- /form:s1 -->

Three questions to answer from the record (sections III to V) and four things to build (sections VI to IX). Everything here is read from the queue's own records and from git, and every picture is a frame of the film or of orrery drawn from them.

<!-- form:g1 -->

!html(line-film/form/g1.html)

<!-- /form:g1 -->

## II. The film

<!-- form:map2 -->

!html(line-film/form/map2.html)

<!-- /form:map2 -->

!html(line-film/film.html)

The film is in two acts. **The line** (0:19 to 1:55) is the game's brain, the rules with their three hundred dials, moved by the fleet's census a generation at a time. **The chapters** (1:55 to 4:14) are crucible's GPU islands, small neural networks evolving under the game's rules [9], each milestone a chapter, each chapter the same 128 duels, so the chapters read as small multiples [8]: one picture, the generation the only thing changed. The two are told apart because they are apart: a generation of the line is a commit to treadcore, and a milestone is a net that plays in the game only as the Gladiator style.

<!-- form:s2 -->

!html(line-film/form/s2.html)

<!-- /form:s2 -->

## III. Committed, and not yet pushed

<!-- form:map3 -->

!html(line-film/form/map3.html)

<!-- /form:map3 -->

A promotion that passes its tests is committed at once, but not to main. It goes on **the line**, a branch on the coordinator, `orrery/accepted`, which every machine then builds (all nine confirmed r0201's values by 19:59) and against which every new trial is read. Main, what a player who installs the game gets, takes the line by a **proof**: each hour main's values are read as a trial against the line's, 800 seeds, the reads of one line against one main pooled by inverse variance [3] until either moves. When the line reads past main at z 3, with no map given up beyond the trade rule, the line goes to main and is pushed.

<!-- form:s3 -->

!html(line-film/form/s3.html)

<!-- /form:s3 -->

<!-- form:b1 -->

!html(line-film/form/b1.html)

<!-- /form:b1 -->

| | commit | on main? | its proof |
|---|---|---|---|
| r0186 · w10040 | 562b3d4 | yes, 11:37 | +1.28 ± 0.31 over 800 seeds |
| r0196 · w10839 | 7c64198 | no, on the line | pooled with r0199's head |
| r0199 · w11139 | ea41f83 | no, on the line | +0.33 ± 0.18 over 2,400 seeds, z 1.87 |
| r0201 · w11352 | a96baf9 | no, on the line | +0.08 ± 0.31 over 800 seeds, z 0.25 (20:29) |

*Table I. Where the day's commits stand at 21:00. Main is 0dd8b5a, whose last generation is r0186 (`ping_style 0 -> 2`). A new generation on the line starts its proof's pool again, so r0201's first proof is one read.*

<!-- form:g2 -->

!html(line-film/form/g2.html)

<!-- /form:g2 -->

**The proof has not passed, and that is the rule working.** Three generations each passed their own held-out read; read together against main they are, so far, inside the noise. The proof's bar is high on purpose: a generation's held-out read passes at z 1.65 today, and a line carrying three of them can contain one that passed by luck. The proof keeps reading every hour.

<!-- form:g3 -->

!html(line-film/form/g3.html)

<!-- /form:g3 -->

One fault was in the words, and it was found answering this question. The run's record said "on main at a96baf9" for a commit on the line: the planner wrote "on main" for every confirmed promotion, a phrase from before the line existed. It now writes "on the line at" while a promotion's status is `self-modified`, the line's, and the records of r0196 and r0199 were corrected to match.

<!-- form:g4 -->

!html(line-film/form/g4.html)

<!-- /form:g4 -->

![The film's card: committed, not yet on main](line-film/proof.png)

*Fig. 2. The film's last card of the line (1:47), drawn again at 20:57 for this report: committed, yes; pushed to main, not yet; the proof's rule and its newest read. In the film, drawn at 20:00, the newest read was ea41f83's, z 1.87, and the card said the next proof would read a96baf9 at about 20:12; it did, at 20:29.*

## IV. Three generations, each from its question to its commit

<!-- form:map4 -->

!html(line-film/form/map4.html)

<!-- /form:map4 -->

Each generation begins as a **trial**: a few dials drawn by `suggest.py` from the uncertainty of a fit to every census so far. It is read on 55 seeds against today's defaults (the **first read**), read on in steps while it stays above a bar (the **read-ons**, to about 190 seeds), then read on 400 seeds no search has seen (the **held-out read**, since this morning four pieces of 100 pooled [2]). A trial past the held-out bar goes to its **families** (nine scenario families, each with a floor), its **gauntlet** (22 single-decision tests, each with a floor) and the **tests**, 168 unit tests on a branch, and is committed. Fig. 3 is how the film tells it: every job a box in its stage's column, on the machine that ran it, with an arrow from the job it followed, the newest of the chain to have ended when it began.

<!-- form:s4 -->

!html(line-film/form/s4.html)

<!-- /form:s4 -->

<!-- form:b2 -->

!html(line-film/form/b2.html)

<!-- /form:b2 -->

![The chain of r0196: fifteen jobs, three tries at the end](line-film/chain-0.png)

*Fig. 3. r0196 (w10839), 10:29 to 12:28. First read on boburner; five read-ons on calber, macmini, bosporus and boburner; a held-out read of 400 seeds on macmini (+0.96 ± 0.47, z 2.04); families on bosporus; the gauntlet read three times; three promotion tries, two red. The dashed box is main, after the proof.*

![The chain of r0199: four held-out pieces on three machines](line-film/chain-1.png)

*Fig. 4. r0199 (w11139), 15:30 to 16:01, thirty-one minutes from question to commit. The held-out read in four pieces on macmini, saskatchewan and boburner (+0.43, +0.07, +0.89, +0.61; pooled +0.50 ± 0.18, z 2.78, the strongest of the three); tests on jaguaribe.*

![The chain of r0201: the read-on that took twenty-four minutes on this Mac](line-film/chain-2.png)

*Fig. 5. r0201 (w11352), 18:22 to 19:26. The first read +0.92 ± 1.03; four read-ons, one of them 24 minutes on the Mac, which since this afternoon runs fleet work on 2 of its 8 cores at background priority; four pieces (+2.12, −0.29, −0.27, +0.66) pooled +0.56 ± 0.34, z 1.65; families on jaguaribe, tests on columbia.*

What each moved, in the weights table's own words [4]:

- **r0196 · w10839.** `ping_defend_reach` 90 → 99.27 (a call to defend is answered this near, tiles); `retreat_armor` 50 → 100 (armor at or under this goes home, blended from the constant by `w_smooth`, so at the defaults it barely acts); `w_site_beach` 20 → 40 (tiles of a boat's run a beach's island is worth per point of its site score, on a naval start); `wing_leash` 20 → 10 (a wingman is taken no further than this from its leader). Read as a whole: answer defense calls from further, value good islands more at sea, and keep the wingman close. Census +1.41 ± 0.93; held out +0.96 ± 0.47.
- **r0199 · w11139.** `bridge_soft` 6 → 24 (a bridge this long or shorter costs no extra when a crossing is planned); `oil_low` 4 → 3.30 (a crew fetches oil when the refinery holds less than this); `tree_material` 4 → 1 (the material a tree gives, as the crossing planner counts it); `w_pos_fortify` 0.047 → 0.025 (the worth of Fortify's score). Plan crossings by bridges more freely, count trees as the thin resource they are, and fortify less. Census +0.85 ± 0.45; held out +0.50 ± 0.18.
- **r0201 · w11352.** `connect_idle` 1 → 0.5 (how much of Connect's score stands when the tank has no pillbox to bring in); `jitter` 3 → 2.81 (a moving goal's shift under this is smoothed); `landfall_wait` 10 → 10.20 (seconds a boat stands off a covered beach before it lands anyway); `w_site_forest` 1 → 0.5 (a base site's worth of trees enough). Halve the pull of a posture that has no work to do, and weigh forest less in choosing a base. Census +0.92 ± 1.03; held out +0.56 ± 0.34.

<!-- form:g5 -->

!html(line-film/form/g5.html)

<!-- /form:g5 -->

![What r0201 moved: four dials and their words](line-film/dials-2.png)

*Fig. 6. The film's card of r0201's dials (1:29), the words read from treadcore's weights table at main, not written for the film.*

**The success story is the same three times and different in its margins.** All three passed every family and the gauntlet and all 168 tests; all three were asked and committed by the auto mode. r0199 was the cleanest, a held-out z of 2.78 and thirty-one minutes end to end. r0201 was the thinnest: z 1.65, exactly the bar, with two of its four pieces a little below zero. That is not a fault: a bar is passed at the bar. It is why the proof exists.

<!-- form:g6 -->

!html(line-film/form/g6.html)

<!-- /form:g6 -->

## V. The investigation: w10839's three tries

<!-- form:map5 -->

!html(line-film/form/map5.html)

<!-- /form:map5 -->

![The investigation card: r0193 and r0194 failed, r0196 landed, and the three commits that mended them](line-film/tries-0.png)

*Fig. 7. The film's investigation (0:48). The tries and their faults are the run records' own words; the commits under them are found by the film itself, every commit in orrery and treadcore that names a failed try or the trial between the first failure and an hour after the landing.*

**r0193, 11:09, failed at the writer.** Before a promotion job is asked, the planner writes the trial's values into the weights table with `set-defaults.py`, and it could not write `wing_leash`: its default in the table was the name of a constant in `commander.rs`, which the writer read as no default at all ("no such weight in weights.rs: wing_leash (nothing written)"). Treadcore LR 149 (2180ded, 12:11) wrote all five of the wingman's defaults as numbers, their values unchanged, and a test now holds every default in the table to be a number. Orrery 546756a (12:11) let a promotion the writer could not write be tried again when main moves, which LR 149 did.

<!-- form:g7 -->

!html(line-film/form/g7.html)

<!-- /form:g7 -->

**r0194, 12:23, failed at the commit.** It passed the 168 tests, every family and the gauntlet on calber; then calber's git refused the commit, "Author identity unknown". Since 3 November a promotion may run on any CPU machine, and only some have a git identity. The planner already tried again at once, and once, a promotion that failed before its numbers were judged, and asked r0196 three minutes later; orrery fa0d075 (12:36) then made the promotion job commit in the coordinator's name on any machine, so the fault cannot come back.

<!-- form:g8 -->

!html(line-film/form/g8.html)

<!-- /form:g8 -->

<!-- form:b3 -->

!html(line-film/form/b3.html)

<!-- /form:b3 -->

**r0196, 12:26, landed** on macmini in 44 seconds of work.

<!-- form:s5 -->

!html(line-film/form/s5.html)

<!-- /form:s5 -->

**Neither failure was the candidate's.** The planner tells them apart: a failure at the tests, a family or the gauntlet is the candidate's numbers judged, and is tried again only when main moves; a failure before them is the machine's or the line's, and is tried again at once, once. Any two failures in a row pause the auto mode. The film's card reads the same words and says "every failure stopped before its numbers were judged".

<!-- form:g9 -->

!html(line-film/form/g9.html)

<!-- /form:g9 -->

## VI. The chain on orrery's own screens

<!-- form:map6 -->

!html(line-film/form/map6.html)

<!-- /form:map6 -->

The film shows the chain as orrery shows it, and one screen learned something for it. **The Flow** (Queue, Pipeline, Flow) draws the line's stages as boxes and, under them, one trial's reads. It now also lights the road that trial walked: each stage it reached is framed in the Timeline's amber and numbered in order, an arrow runs from each to the next over the road everyone shares, and the stage it waits at is framed and marked *next*, without an arrow into it, since an arrow into the proof before the proof has read would claim a step the line has not taken. A failed promotion's box is framed red. `ORRERY_FRAME_TRACE=w11352` chooses the trial for a frame, as a click does in the window.

<!-- form:s6 -->

!html(line-film/form/s6.html)

<!-- /form:s6 -->

![The Flow with w11352's road lit: seven stages numbered, the proof next](line-film/flow-road.png)

*Fig. 8. The Flow with w11352's road lit: propose, first read, read on, held out, families, tests, every machine builds it, numbered 1 to 7; the line against main framed as next. Under it, the trial's reads, and "r0201 committed it to the line; main takes it when the line's proof passes."*

![The Timeline following w11352: twelve jobs on six machines](line-film/tl-w11352.png)

*Fig. 9. The Timeline following w11352 (the film shows one for each generation still inside the six hours): its twelve jobs on six machines, the rest of the hours stepped back, an arrow from each job to the one it followed.*

![The Timeline at a day: a green line for each generation](line-film/tl-day.png)

*Fig. 10. The day: the bins colored by stage; a green line for each generation, labeled where there is room (r0199's label is crowded out by r0201's); the red one where r0182, w10040's first try, stopped; and "main: w10040, w9761" where the line went to main at 11:37.*

## VII. More ghosts: a dozen games in 128 duels, and the spread

<!-- form:map7 -->

!html(line-film/form/map7.html)

<!-- /form:map7 -->

The montage's crowd is every other duel of the chapter at the same moment, drawn faded with the camera's movement. Paul asked for more of them, and the first answer, more duels, was wrong, which a count showed before a film was made. The trace plays every duel from **one start**, the pillars, the pillboxes and both tanks' places drawn once, so that duel *d* is the same contest in every chapter. Each duel's opponent is drawn by its index: a milestone (six of them) or a scripted sparring partner of five styles. The nets are deterministic. So two duels with the same opponent from the same place are the same game, step for step, and their ghosts stand exactly on one another.

<!-- form:s7 -->

!html(line-film/form/s7.html)

<!-- /form:s7 -->

| chapter | distinct duels, one start | distinct duels, spread 3 tiles |
|---|---|---|
| 1 (M0001) | 8 of 128 | 122 of 128 |
| 7 (M0009) | 11 of 128 | 128 of 128 |
| 12 (the newest) | 12 of 128 | 120 of 128 |

*[Correction, 7 December 2026: Six milestones and five sparring styles are eleven opponents, and the abstract says that eleven opponents from one start can play only eleven ways; this table counts 12 distinct duels from one start in chapter 12. Counted by length and fitness, 12 distinct duels need at least 12 different games, one more than eleven, so the two do not agree as written.]*

*Table II. Distinct duels among 128, counted by their length and fitness, in two traces of the same twelve champions on boburner. At the first clip of chapter 12 there were 16 learners within a tile of the followed one, all on the same path.*

<!-- form:g10 -->

!html(line-film/form/g10.html)

<!-- /form:g10 -->

<!-- form:b4 -->

!html(line-film/form/b4.html)

<!-- /form:b4 -->

**The answer is permutations, not copies.** `crucible --trace-spread S` moves each duel's two tanks up to S tiles from the start and turns them up to a fifth of a turn, by dice that are the duel's index, drawn from a stream apart from the opponent's: duel *d* keeps its opponent and its start in every chapter, the arena is one world, and a moved tank stays off the pillars and inside its starting band, as `place()` keeps it. The montage asks for 3 tiles and 128 duels a chapter (the trace's limit is 256). Paul's first words for the film were "the multitudes of permutations in the same world"; with one start there were a dozen.

<!-- form:g11 -->

!html(line-film/form/g11.html)

<!-- /form:g11 -->

![Film 3: generation 162,500, a hit, three ghosts](line-film/m3-m0005.jpg) ![Film 4: generation 162,500, a hit, the crowd](line-film/m4-m0005.jpg)

*Fig. 11. The same champion, generation 162,500 (M0005), in film 3 (above: 64 duels from one start, a handful of ghosts in view, most of the rest under them) and film 4 (below: 128 duels spread, the crowd of learners in teal and foes in red).*

Two more kinds of ghost were added. **The generations before**: the champions of the five chapters before this one played the followed duel too (same start, same opponent), and each is drawn where it stood at this step, lavender, the older the fainter, with its track behind it. Only the learner: the foe in their duels answered a different tank. **The standing**: a tank still standing when its duel ended, a winner or both sides of a draw, stays in the crowd at half strength where it stood, so the crowd thins by the dead and not by the clock.

<!-- form:g12 -->

!html(line-film/form/g12.html)

<!-- /form:g12 -->

![A hit with a lavender ghost: the champion before, in the same duel](line-film/m4-307-0.jpg)

*Fig. 12. Generation 237,000 (M0006), a hit in duel 30 against a Timid tank: the lavender tank under the champion is the champion of the chapter before, in the same duel at the same moment.*

## VIII. More battles

<!-- form:map8 -->

!html(line-film/form/map8.html)

<!-- /form:map8 -->

Each chapter now shows up to three pillbox fights where there were two, then three things it did not show before:

- **The kill shot again, at half speed and closer.** The second before it and the moment after, six frames a step instead of three, 20 tiles across instead of 30, the camera halfway to the foe instead of a third, and no corners: the shell's flight and the turn that aimed it can be watched. Once a chapter, at its first kill.
- **The hardest win.** The kill shot of the duel won against the strongest opponent: the highest milestone on the ladder it beat.
- **A loss,** its last second and a half, where the champion died. A film of wins alone says nothing of what a generation still cannot do.

<!-- form:s8 -->

!html(line-film/form/s8.html)

<!-- /form:s8 -->

<!-- form:b5 -->

!html(line-film/form/b5.html)

<!-- /form:b5 -->

![A pillbox fight in a crowd](line-film/m4-312-0.jpg)

*Fig. 13. A pillbox fight, generation 237,000, duel 71 against a Timid tank (drawn): the pillbox's shells on the champion by the pillars, and the crowd of the other duels round the same pillars.*

![The kill shot](line-film/m4-309-0.jpg) ![The kill shot again, half speed and closer](line-film/m4-310-0.jpg)

*Fig. 14. The kill shot of duel 30 (above) and the same moment in the replay (below), half speed, 20 tiles across, the corners off. In film 4 the replay's long caption runs under the generation's panel; shortened for the next film.*

![The hardest win, against M0015](line-film/m4-314-5.jpg) ![A loss, against M0009](line-film/m4-316-5.jpg)

*Fig. 15. Generation 237,000's hardest win, duel 93 against M0015, the newest milestone it was given (above), and a loss, duel 97 against M0009, the champion's wreck ringed (below).*

![The replay in a dense crowd](line-film/m4-324-0.jpg)

*Fig. 16. Generation 85,900 (M0008), the replay of its kill shot in duel 26 against M0004: the learners of 128 duels round it.*

| chapter | generation | won · lost · drawn | clips |
|---|---|---|---|
| M0001 | 200 | 64 · 4 · 60 | hit, kill, pillbox, hardest win, loss |
| M0002 | 235,800 | 27 · 77 · 24 | kill, pillbox, loss |
| M0004 | 236,600 | 52 · 63 · 13 | hit, kill, pillbox, hardest win, loss |
| M0005 | 162,500 | 62 · 5 · 61 | hit, kill, pillbox, hardest win, loss |
| M0006 | 237,000 | 61 · 7 · 60 | hit, kill, pillbox, hardest win, loss |
| M0008 | 85,900 | 48 · 2 · 78 | hit, kill, loss |
| M0009 | 238,100 | 62 · 7 · 59 | hit, kill, pillbox, hardest win, loss |
| M0011 | 238,700 | 54 · 1 · 73 | hit, kill, pillbox, hardest win |
| M0012 | 239,000 | 53 · 0 · 75 | hit, kill |
| M0013 | 239,200 | 50 · 0 · 78 | hit, kill |
| M0015 | 241,300 | 55 · 0 · 73 | hit, kill |
| the newest | 267,100 | 63 · 3 · 62 | hit, kill, loss |

*Table III. Every chapter's 128 duels and the clips the film took from them; each also replays its kill shot. The last four milestones fought no pillbox in their best duel and won no kill against a milestone, and three of them lost nothing: their chapters are the shortest.*

<!-- form:g13 -->

!html(line-film/form/g13.html)

<!-- /form:g13 -->

## IX. Every wire in its node's color

<!-- form:map9 -->

!html(line-film/form/map9.html)

<!-- /form:map9 -->

The bottom-left corner draws the champion's net between its two hidden layers of 48 and its four outputs, lit by the strongest currents, a weight times the signal it carries. Before today every wire was green or amber by its sign, and forty-two of them read as one fan with no ends. Now **a wire wears its source node's color**: each node has its own hue, the golden angle round the color wheel [5] by its index, so neighbors in the grid never share one and forty-eight stay apart; each node is framed in its hue; a wire is drawn over the grids from a dot on the node it leaves to a ring on the node it feeds, brighter the larger its current, and dotted when it inhibits. The strongest 18 between the layers and 9 into the decisions are drawn: more and the wires are a mat. The panel is wider, 624 pixels, so the wires between the layers have room to be told apart. Orrery's Mind player, which plays a film's corners in the window, uses the same rule, and a test pins its colors to the film's.

<!-- form:s9 -->

!html(line-film/form/s9.html)

<!-- /form:s9 -->

![The transform before: green and amber wires](line-film/wires-before.png) ![The transform after: each wire in its node's color](line-film/wires-after.png)

*Fig. 17. The same champion's transform in film 3 (above) and film 4 (below). The two hidden layers' nodes are framed in their own colors; each wire begins at a dot on its node.*

## X. What is not shown, and what is open

<!-- form:map10 -->

!html(line-film/form/map10.html)

<!-- /form:map10 -->

- **The line is not on main.** Section III. The proof reads hourly; if the three generations together never read past main at z 3, the line stays the fleet's working line and main stays r0186's. This report claims each generation's held-out read, not the line's.
- **The lavender ghosts are the learner only**, and only the five chapters before. Chapters of different islands are interleaved by milestone, so "the chapter before" can be another island's champion.
- **The spread changes the film's duels, not crucible's training.** `--trace-spread` acts only in `--trace`; training's arenas are untouched. Films 1 to 3 were traced from one start and are not comparable duel for duel with film 4.
- **The newest milestones' chapters are thin** (Table III): a hit and a kill, because their best duels fought no pillbox.
- **Captions.** Film 4's longest captions (the replay's, the hardest win's) run under the generation's panel; the replay's caption is now "Replay at half speed: the kill shot", the captions are a point smaller, and they are centered in the gap between the inputs' panel and the generation's instead of on the frame.
- **The Flow traces the last eight trials** that reached a held-out read; r0196's and r0199's trials had left it by evening, so the film's Flow shows r0201's road, and its Timeline shows only the generations still inside six hours.
- **Not yet in the running window.** The Flow's road and the Mind player's colors are in orrery 91cd3ba; the installed Orrery.app shows them after `make install` and a restart.

<!-- form:s10 -->

!html(line-film/form/s10.html)

<!-- /form:s10 -->

## XI. How to make it again

<!-- form:map11 -->

!html(line-film/form/map11.html)

<!-- /form:map11 -->

`fleet-queue.py QUEUE montage make` (or Results, Montage, *Make montage*) makes the next film from the milestones since the last; `python3 -I tools/montage.py QUEUE make --since start` makes one of the whole ladder, as montage 4 was. `python3 -I tools/montage.py QUEUE line OUT.mp4` renders the line's act alone, about 96 s of film in 22 s. A film is traced on whichever GPU island answers (boburner, 156 s, 597 MB for 12 chapters of 128 duels), rendered in plain Python at about 0.04 s a frame, joined with FFmpeg [6] and lettered with ImageMagick [7], and written to `archive/montages/NNNN/` and `output/`; the trace and the frames are deleted.

<!-- form:s11 -->

!html(line-film/form/s11.html)

<!-- /form:s11 -->

<!-- form:data -->

## Test Data and Simulations

Everything was read from the queue's own records and from git, and every picture is a frame of the film or of orrery drawn from them. Each trial was read on 55 seeds, read on to about 190, then on 400 seeds no search had seen, in four pieces of 100 since the morning; its census and held-out margins are given with their standard errors. The proof reads main's values against the line's every hour on 800 seeds, pooled by inverse variance for one line against one main. The distinct duels were counted by their length and fitness in two traces of the same twelve champions on boburner, one from one start and one spread by 3 tiles; each chapter's 128 duels were counted as won, lost and drawn.

| generation | census | held out | commit | its proof |
|---|---|---|---|---|
| r0196 · w10839 | +1.41 ± 0.93 | +0.96 ± 0.47, z 2.04 | 7c64198 | pooled with r0199's head |
| r0199 · w11139 | +0.85 ± 0.45 | +0.50 ± 0.18, z 2.78 | ea41f83 | +0.33 ± 0.18 over 2,400 seeds, z 1.87 |
| r0201 · w11352 | +0.92 ± 1.03 | +0.56 ± 0.34, z 1.65 | a96baf9 | +0.08 ± 0.31 over 800 seeds, z 0.25 |

!html(line-film/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the held-out reads in the table above, each z the margin over its standard error, against the held-out bar of 1.65. Fig. T2 is a replay of the measured counts in Table II: the distinct duels among 128, counted by their length and fitness, in two traces of the same twelve champions on boburner, one from one start and one spread by 3 tiles.

<!-- /form:data -->

## References

[1] orrery, *Seeing the Brain Grow: The Montage, the Mind in the Corners, and Every Screen of Orrery and Treadcore*, lab report, 4 November 2026.

[2] orrery, *Ninety-Eight Percent Busy: Where the Fleet's Waiting Goes, a Round Table to See It, and a Background Job That Asks for Nothing*, lab report, 5 November 2026, sections XIV to XVI.

[3] W. G. Cochran, "The combination of estimates from different experiments", *Biometrics*, vol. 10, no. 1, pp. 101–129, 1954.

[4] treadcore, `source/treadcore-brain/src/weights.rs`, the weights table at main 0dd8b5a; *LR 149: every default a number*, commit 2180ded, 5 November 2026.

[5] H. Vogel, "A better way to construct the sunflower head", *Mathematical Biosciences*, vol. 44, no. 3–4, pp. 179–189, 1979.

[6] FFmpeg developers, *FFmpeg*, https://ffmpeg.org.

[7] ImageMagick Studio LLC, *ImageMagick*, https://imagemagick.org.

[8] E. R. Tufte, *The Visual Display of Quantitative Information*. Cheshire, CT: Graphics Press, 1983.

[9] K. O. Stanley and R. Miikkulainen, "Evolving neural networks through augmenting topologies", *Evolutionary Computation*, vol. 10, no. 2, pp. 99–127, 2002.
