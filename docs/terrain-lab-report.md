# A Terrain for Each Dataset

*Paul Richeson · Lab Report — IEEE Format · 1 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

*Paul, 1 November: "I see there are areas of local maxima in the terrain map. Is there a way we can perform this visualization on each dataset we can? By selecting regions of operation with the terrain map, we can visually confirm that data is working on all maxima."*

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(terrain/form/seal.html)

**TL;DR.** The old terrain stood on 109 reads of the 2,675 it should have used; rebuilt on all of them, it draws sixteen datasets and gives each of its 88 maxima a word: 77 read, 8 being worked on, 3 with nothing on them. The score's highest hill, w_pos_fortify 0.37, stands in the valley of kills less deaths and disappears when going forward is taken out.

**Question.** Can the terrain be drawn for each dataset, and can it show, maximum by maximum, whether work stands on it?

**Summary.** Paul asked on 1 November for the terrain, a map of the gain over two dials at a time, to be drawn for each dataset, and to show whether data is working on every maximum. Building it found that the old terrain read fleet.tsv, whose rows mostly carry no commit or an old one, and a ledger that stopped on 28 October, so it drew from 76 to 109 reads. It now reads 2,675 from every census's own directory, centered on the line, and moves each read to today's defaults by a small fit of the dials that have moved. It draws sixteen datasets: every map, each of eleven maps, kills less deaths, the score less what going forward pays, and both kinds of Crucible net. Each maximum says read, being worked on, or nothing on it: at 18:22, of 88, 77 had been read, 8 were being worked on and 3 had nothing on them; of the 77 read, 17 hold, 2 fall and 58 are not settled. On every map the top is w_pos_fortify 0.37, +2.54 ± 0.55 over 1,930 seeds; on kills less deaths that ground is the valley, and with going forward taken out it reads +0.10 ± 0.48. A region dragged on the flat map lights up on the surface and can be sent trials by the ordinary road. No game value changed, and no region has yet been asked for on the live fleet.

!html(terrain/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work moved the ground under this report's highest hill. The line's default for w_pos_fortify, 1.5 when this was written, kept walking down: *Winning Scalars*, 20 November 2026, counts its walk from 6 down to 0.025 in six steps. On 13 November, *Old Decisions, Reopened* emptied the hold on 0.4, the place this report's hill at 0.37 agreed with, because the game had reached version 9, the score had counted building since score version 1, and the default had moved to 0.0249 by other roads. No later report, nor the plan, records a region asked for on the live fleet.

<!-- /form:update -->

**Abstract.** Yes, and building it found that the terrain Paul was looking at stood on 109 reads of the 2,675 it should have used. It now draws sixteen datasets: every map, each of eleven maps, kills less deaths, the score less what going forward pays, and both kinds of Crucible net. Each maximum says whether work stands on it: **read**, **being worked on**, or **nothing on it**. A region drawn on a flat map lights up on the surface and can be sent trials. At 18:22, of 88 maxima, 77 had been read, 8 were being worked on and 3 had nothing on them. **The picture that matters most is that the score's highest hill stands in the valley of kills less deaths, and disappears when going forward is taken out.** No game value changed, and no region has been asked for yet.

**Index Terms:** response surfaces, search coverage, kernel smoothing, interactive selection.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Think of a map with hills, where a higher hill means the tanks play better with the brain's knobs set there. The hills are drawn from games the computers have played. The old map was drawn from only a few of those games, so some of its hills were guesses. Now it is drawn from all of them, with a map for each place the tanks play and for each way of keeping score. On top of every hill stands a little flag that says: someone has checked here, someone is checking now, or nobody has looked yet. You can draw a box on the map, and the computers will go and play there. And the tallest hill turned out to be a trick: it was tall because the score paid the tanks just for driving forward. (Figs. P1 and P2.)

!html(terrain/form/pass1.html)

**For everyone.** Orrery, the console that runs the fleet, draws a terrain: the gain in points a seat that the brain's dials earn, two dials at a time, from past census reads. Paul asked for it for each dataset, and to see whether work stands on each maximum. The old one stood on 109 reads, because it read a file whose rows mostly carry no commit. Now terrain.py reads all 2,675 from every census's own directory, moves each to today's defaults, and draws sixteen datasets: every map, each of eleven maps, kills less deaths, the score less what going forward pays, and both kinds of Crucible net. Each maximum gets a word: read, being worked on, or nothing on it. A person may drag a region on the flat map and ask for trials; the planner puts them ahead of its own search, by the ordinary road. The finding: the score's highest hill stands in the valley of kills less deaths. (Figs. P3 and P4.)

!html(terrain/form/pass2.html)

**For the engineer.** A read sits on a pair of dials in doublings, x = log₂(v ÷ v₀), where v is a dial's value in the read and v₀ is today's default on the line. Its height is h = g + F(d) − F(d₀), where g is the read's gain in points a seat, d the defaults of its day, d₀ today's, and F a small fit of the dials that have moved; this assumes the score adds. A pair counts only the reads that moved one of its two dials. A maximum's reads are those within one kernel of it, about a third to half a doubling, and it is read when n ≥ 110, where n is the seeds that stand there. With m their mean gain and se its standard error, it holds when m − 2 × se is above zero and falls when m + 2 × se is below zero. Every map's top, 0.37, reads m = 2.54 and se = 0.55, so m − 2 × se = 1.44: it holds. With going forward taken out, 0.37 reads 0.10 ± 0.48, within two errors of zero. (Figs. P5 and P6.)

!html(terrain/form/pass3.html)

<!-- /form:passes -->

## I. What was wrong with the old one

<!-- form:map1 -->

!html(terrain/form/map1.html)

<!-- /form:map1 -->

The terrain read `fleet.tsv`, whose rows mostly carry no commit or an old one, and a ledger that stopped on 28 October. So 3,651 rows looked like some other game, and it drew from 76 to 109 reads. It also set its heights by the gains promotions claimed, and centered on main, where the fleet stands on the line.

<!-- form:g1 -->

!html(terrain/form/g1.html)

<!-- /form:g1 -->

| | Before | Now |
| --- | --- | --- |
| Reads | 109 | **2,675**, from every census's own directory |
| Today's defaults | main, `w_pos_fortify` 6 | the line, 1.5 |
| A read's height | its gain less the gains promotions claimed since | its gain plus how far its day's defaults stood from today's, by a small fit of the dials that have moved |
| Counted on a pair | every read | **only reads that moved one of the two dials.** A trial of a third dial says nothing of these two |
| A maximum | any rise, including the rim of a pit | falling away on both sides of some line, off the map counting, and not in the lower half of the height |
| A map's read | any | 8 seeds on that map or more. One read of 2 or 3 seeds, +15.50 +/- 0.25 on europe, drew a mountain |

<!-- form:s1 -->

!html(terrain/form/s1.html)

<!-- /form:s1 -->

Left out, and said on the page: 2,413 reads of other games, 1,225 of one map, 531 of switches, 157 of whole brains, 406 unfinished or without a reading.

<!-- form:g2 -->

!html(terrain/form/g2.html)

<!-- /form:g2 -->

## II. The three words

<!-- form:map2 -->

!html(terrain/form/map2.html)

<!-- /form:map2 -->

A maximum's reads are those within one kernel of it, about a third to half a doubling.

| Word | Means |
| --- | --- |
| **read** | 110 seeds or more stand there. Their mean says if it **holds** (past two errors over today), **falls** (past two under), or is not settled |
| **being worked on** | Fewer, and a job queued or running there |
| **nothing on it** | Neither |

<!-- form:s2 -->

!html(terrain/form/s2.html)

<!-- /form:s2 -->

**"Read" means seeds stood there, not that it won.** Of the 77 read, 17 hold, 2 fall and 58 are not settled.

<!-- form:s3 -->

!html(terrain/form/s3.html)

<!-- /form:s3 -->

!html(terrain/fig.html)

## III. What it shows

<!-- form:map3 -->

!html(terrain/form/map3.html)

<!-- /form:map3 -->

**The fortify trade, as ground.** On every map the top is `w_pos_fortify` 0.37, reading +2.54 +/- 0.55 over 1,930 seeds, the same place as the 0.4 the report held. On kills less deaths that ground is the valley, and the maximum is at 5.83, +0.17 +/- 0.04. With going forward taken out the hill is gone: 0.37 reads +0.10 +/- 0.48. Nobody chose these pictures to agree with [A Stale Dial](fortify-lab-report.html), and they do, because they are largely the same reads.

<!-- form:s4 -->

!html(terrain/form/s4.html)

<!-- /form:s4 -->

!html(terrain/fig2.html)

**Maps differ, and most have little to show.** Atlantic draws no maximum at all: its reads sit near zero. Fidos-airstrip has seven and fortressislesx six. A map's reads have about 37 seeds at most.

<!-- form:g3 -->

!html(terrain/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(terrain/form/b1.html)

<!-- /form:b1 -->

**Crucible's islands went apart.** Three islands, three separate tracks in weight space, each with its island at the end, in both the plain and the hybrid nets. So they are searching different ground, which is what islands are for. **The heights say little:** a plain ladder is mostly draws, and the hybrid's margins are mostly negative. There is no dial to send a trial to, so a net's maximum can only be watched.

<!-- form:s5 -->

!html(terrain/form/s5.html)

<!-- /form:s5 -->

!html(terrain/fig3.html)

## IV. Selecting a region

<!-- form:map4 -->

!html(terrain/form/map4.html)

<!-- /form:map4 -->

Drag on the flat map, or click a maximum in the list. The cells light up on the surface, and the panel says what is inside: reads, jobs, maxima.

<!-- form:s6 -->

!html(terrain/form/s6.html)

<!-- /form:s6 -->

- **Read here: 6** asks for six trials inside the box.
- **Read the bare** asks for three trials tight on each maximum of this pair with nothing on it.
- **Read every bare** does that for all datasets, each place once.

<!-- form:s7 -->

!html(terrain/form/s7.html)

<!-- /form:s7 -->

<!-- form:b2 -->

!html(terrain/form/b2.html)

<!-- /form:b2 -->

These write `QUEUE/regions.json` by `tools/regions.py`. The planner puts them ahead of its own search, spaced evenly on each dial's log scale. **They go by the ordinary road: nothing is promoted because a person looked there.** A trial sets the two dials and leaves the rest at today's. A job retired before it ran is asked again. The terrains are redrawn at the next poll, so the amber marks appear within a couple of minutes, once the planner has asked.

<!-- form:g4 -->

!html(terrain/form/g4.html)

<!-- /form:g4 -->

A test presses, drags and lets go through the screen's own code, and checks the box and the values asked for. I have not pressed these in the running app, and **no region has been asked for on the live fleet,** because that is a person's choice.

<!-- form:g5 -->

!html(terrain/form/g5.html)

<!-- /form:g5 -->

## V. Threats and what is open

<!-- form:map5 -->

!html(terrain/form/map5.html)

<!-- /form:map5 -->

**One hill is counted several times.** Each hill is seen through every pair containing its dial: 0.37 appears in five. The 88 are 88 flags, not 88 places. **Two dials at a time is a slice of something with 118.** Other dials average out, and a trial moving four dials sits on all of its pairs. **The move to today's defaults assumes the score adds,** and switches a generation flipped are not in it: `bridges` and `escort` are off, and those reads are left out. **The reads are not random.** The search chose them, and read winners more, so a hill is partly where it looked hardest. **Which pairs are drawn changes as the fit changes its mind,** and a selection is dropped when its pair goes. **"Holds" uses each read's own error,** and the two proofs that disagreed in A Stale Dial say that error may be small. **A net's map is two directions from 400 sampled weights of thousands,** and I did not measure how much of the variation they hold.

<!-- form:s8 -->

!html(terrain/form/s8.html)

<!-- /form:s8 -->

<!-- form:b3 -->

!html(terrain/form/b3.html)

<!-- /form:b3 -->

**Unrelated, found while testing:** the `sftp` tests fail now and then here: two different ones, in about one run in three, in code this work did not touch. It is not fixed.

<!-- form:g6 -->

!html(terrain/form/g6.html)

<!-- /form:g6 -->

**Not drawn:** bot styles (8 points, not a surface), the bc nets (one each), the transform's reads (too few so far).

<!-- form:g7 -->

!html(terrain/form/g7.html)

<!-- /form:g7 -->

## VI. Reproducing this

<!-- form:map6 -->

!html(terrain/form/map6.html)

<!-- /form:map6 -->

```sh
Q=~/code/treadcore/build/queue/grove
python3 -I tools/terrain.py $Q             # every dataset, about 10 s after the first
python3 -I tools/regions.py $Q status      # what has been asked
python3 -I tools/plans/board-check.py      # regions, among the rest
```

Results, Algorhythm, Terrain. Pictures: `ORRERY_FRAME_TAB=1 ORRERY_FRAME_DATASET=n ORRERY_FRAME_PAIR=n ORRERY_FRAME_REGION=x0,x1,y0,y1`.

<!-- form:s9 -->

!html(terrain/form/s9.html)

<!-- /form:s9 -->

<!-- form:data -->

## Test Data and Simulations

The reads are census results, each a gain measured over its own day's defaults, read by tools/terrain.py from every census's own directory, against the 76 to 109 the old terrain drew from fleet.tsv and a ledger that stopped on 28 October. Reads of other games, of one map, of switches, of whole brains, and those unfinished or without a reading were counted, left out, and said on the page. The maxima and their words were counted at 18:22 on 1 November over all sixteen datasets; a maximum is read at 110 seeds within one kernel, and holds or falls past two errors. The fortify ground was read at w_pos_fortify 0.37 on every map, over 1,930 seeds, and again on kills less deaths and on the score less what going forward pays. Selecting a region was checked by a test that presses, drags and lets go through the screen's own code; it was not pressed in the running app.

| Measured | Value |
|---|---|
| Reads the old terrain drew | 76 to 109 |
| Reads used now | 2,675, from every census's own directory |
| Reads left out | 2,413 of other games, 1,225 of one map, 531 of switches, 157 of whole brains, 406 unfinished or without a reading |
| Maxima at 18:22 | 88: 77 read, 8 being worked on, 3 nothing on it |
| Of the 77 read | 17 hold, 2 fall, 58 not settled |
| Every map, w_pos_fortify 0.37 | +2.54 ± 0.55 over 1,930 seeds |
| Kills less deaths, its maximum at 5.83 | +0.17 ± 0.04 |
| The score less going forward's pay, at 0.37 | +0.10 ± 0.48 |

!html(terrain/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the measured counts of maxima in the table above, and Fig. T2 a replay of the first section's reads used and left out. What the report computes are the terrains themselves: each read moved to today's defaults, h = g + F(d) − F(d₀) (Pass 3), and smoothed within a kernel of about a third to half a doubling. The report's own Figs. 1 to 3 show them as the Terrain tab draws them.

<!-- /form:data -->

