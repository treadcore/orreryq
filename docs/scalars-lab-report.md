# Winning Scalars: The One Dial That Wins, the Test That Held It, and the Island a Migrant Emptied

*Paul Richeson · Lab Report — IEEE Format · 20 November 2026*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/report/scalars.py` (every number and figure here, from the queue and git), `tools/plans/treadcore.py` (`guard_verdict`, `gauntlet_floors`, `crucible_jobs`, and new: `migrants_for`, `champion_shares`, `carried_loss`, `brought`), `tools/plans/island-migrants-check.py` (new); treadcore `scripts/ledger.py`, `scenarios/gauntlet/g17-the-chain-to-the-city.toml`, `source/treadcore-brain/src/commander.rs` (the ore run), `crucible/src/crucible.cu` (`--import`, `--migrate`). The data: `docs/scalars/data.json`, read at 08:20 on 20 November. Earlier reports: *Always Forward* [1], *The Loop Closed* [2], *The Orrery Q Process* [3].

## Abstract

Paul asked for the logs and the generations to be read for the scalars worth adjusting: the numbers that win better scores, as a colour-coded table tied to a diagram. Then he asked for the suggestions to be built and for the GPU islands to be covered, the one that needs the most work first. **On today's brain one scalar wins.** Cutting `ore_reach` from 40 tiles to 20 reads **+0.59 ± 0.03 a seat** over 100,402 seeds. Fitted out of the four-dial trials the search now runs, it is **+0.43 ± 0.03 a halving** (z 17), against a bar of z 3.88 set for the 474 terms fitted. No other scalar reads more than 0.15 a seat a step. Three that kept appearing beside it in candidates (`forest_need`, `confirm_turret`, `ping_warn_reach`) read +0.59 to +0.68 with it and +0.005 to +0.016 without it. Ten more are at their best now, since both ways they were moved lost. **The logs say why it never landed.** Since main last moved on 15 November, 25 trials passed their held-out reads. Orrery's guard held 21 of them, every one of which carried `ore_reach` at 20 or under, on one gauntlet file. That file is G17, the chain to the city, at 77% against a floor of 95%. G17's ore deposit sat 28 tiles from the tank's base, and a tank runs ore only within `ore_reach` of its base. A test written to check a chain of ore, shells and convoys was checking a number the census tunes. In those days 15% of all seeds read on today's brain, 126,333 of 814,718, went to re-reading trials the guard would hold. **G17 is changed:** its deposit now sits 16 tiles from the port. With `ore_reach` 20 the rules pass it 200 of 200, where they passed 75.5%; every other file reads the same, run for run, and 178 tests pass (treadcore LR 159, committed on a branch and not yet pushed). **On the GPU, boburner's island needs the most work, and a migrant emptied it.** Since 13 November each island's newest champion has gone to the others as a migrant. Three times since, one migrant's line took a whole island within a segment: its champion stepped about 1,150 where a step is 35 to 57, and landed within 23 of the sender's. At 04:02 on 16 November calber's champion, at C7 0.00, took boburner, whose champion had met C7's floor (0.219 against 0.18). boburner has read C7 0.00 to 0.02 since, and today it is the only island also under on M3. **The planner now sends a champion as an opponent only when it would carry away a floor the receiving island holds.** A champion that holds a floor the island lost goes in eight times. This is proved by a new check of nine claims, five of which fail on the planner before it, and it has been live since 08:17.

*Index Terms*: design of experiments, multiple comparisons, Bonferroni correction, ridge regression, confounding, hitch-hiking, test validity, island model, migration, selective sweep.

## I. The question

Paul, 20 November: "look at the logs. look at the generations. give a table colored related to a diagram about good scalars to adjust. the numbers that are winning better scores." Then, after the page that answered it: "write that to docs, lab report." And then: "love it. impliment your suggestions. Good job. Please also cover ths GPU Islands. In fact, is there an Island that needs a bunch of work. Lets help."

Four things, then. Which scalars win on today's brain (sections II to IV). Why the one that wins has not landed, read from the logs (V), and the change that lets it (VI). What the generations moved before it (VII). And the islands: which needs the most work, why, and the change that helps it (VIII and IX).

## II. Where a scalar acts

The scripted brain has 167 scalars in `weights.rs`. Each one's description begins with the family it belongs to (`target:`, `odds:`, `posture:`, and so on), and the families sort into eight stages of a tank's think. Every chart and table below keeps a stage's colour. The colours are the eight categorical slots of the house's chart palette, in their fixed order, checked for colour-blind separation in both themes. Each stage's name is written beside its colour, so the colour is never the only cue.

!html(scalars/fig-stages.html)

*Fig. 1. The scalars by the stage of a tank's think they steer, each box with its stage's best move on today's brain: gain a seat for one halving (÷2) or doubling (×2), and how many of its scalars lose when moved. The census at the right is what every gain is: the trial team's score a seat, less the same seeds on today's defaults.*

## III. How a scalar's gain is read

**Every census, against its own defaults.** The queue has fetched 52,115 censuses since 26 October. Each is read again by treadcore's `scripts/ledger.py`, through the planner's own list of census directories (as *Always Forward* did [1]). A census's trial is a list of dials and values. Its moves are measured against the defaults of its own commit, which the planner reads from `weights.rs` in git (`defaults_at`), never against today's. A trial of `w_smooth = 0.525` read when the default was 0.05 is a raise; read today, it is a cut. Of the 52,115, 49,541 move at least one scalar. **Today's brain** is the 5,373 reads (814,718 seeds, 15 to 20 November) whose defaults are main's at 81e0df3, live since 15 November at 22:47.

**Most trials move four dials.** On today's brain 3,646 of the 5,373 reads move four or more scalars, and 873 move one, mostly the far rounds' one-dial reads of 16 November. A scalar's raw pooled read therefore credits whatever rode with it, as a neutral gene rises with a favoured one beside it [8], and only a design that varies the dials apart can tell them apart [7]. Table I is the clearest case.

| Scalar, moved as the candidates moved it | Read with `ore_reach` cut | Read without |
|---|---|---|
| `forest_need` 14.1 → about 26 | +0.66 ± 0.05 (145 reads) | +0.011 ± 0.027 (156 reads) |
| `confirm_turret` 3 → about 1.5 | +0.59 ± 0.08 (121) | +0.005 ± 0.056 (212) |
| `ping_warn_reach` 6.25 → 3.12 | +0.68 ± 0.08 (74) | +0.016 ± 0.050 (192) |

*Table I. Three scalars that rode with `ore_reach`: pooled reads on today's brain, a seat.*

**The fit.** A scalar's gain is therefore a weighted least-squares fit of each read's gain on its moves, weights 1/se². Each scalar gets a separate term for halving and for doubling, each counted in steps of log₂ of the new value over the default, so a scalar at its peak shows two losses rather than a slope of nothing. A choice dial (a switch of named settings) gets a term for each setting. A ridge of 4 keeps a term read twice from flying off [6]. The fit is run twice and the two are pooled. One run is over each trial's first read: 2,258 trials, 252 terms, the even design the search draws. The other is over the read-ons and held-out reads: 3,115 reads, 222 terms. A first read chose those, but they are played on fresh seeds. The fit is solved by hand, by Cholesky on the normal equations, because the tools carry no numpy as orrery carries no crate. Its standard errors agree with numpy's to the third place on the five terms compared. A first draft summed the rows of the inverse factor where it needed the columns. That shrank some errors tenfold (`crew_reach` read z 10.6 instead of 1.6), and the comparison caught it before anything was written from it.

**The bar for a winner.** Fitting 474 terms at once, about twenty reach two errors by chance. A scalar is called a winner only past the two-sided Bonferroni bar for that many terms, z 3.88 here [4], and only if it gains at least the planner's 0.25 a seat, the gain a generation is worth. A positive read past z 1.5 under that bar is marked *read it alone*: a one-dial read would settle it. The far rounds already make those reads, every 128 dials at ×2 and ÷2 in turn.

## IV. On today's brain

!html(scalars/fig-dots.html)

*Fig. 2. Every scalar with a signal on today's brain: the gain a seat for halving (filled) and for doubling (ring), with two standard errors, in its stage's colour. Above the dashed line, the scalars with a win; below it, those every move lost. Hover a mark for its numbers.*

!html(scalars/table-scalars.html)

*Table II. Every scalar with a signal on today's brain. Cells are tinted blue where moving wins and red where it loses, and stay plain under one standard error; the tint's depth follows the size of the gain. "Most-read value, raw" is the pooled read at the value the fleet tried most in the winning direction, with whatever moved beside it, and so runs above the fit. Hover a gain for its two halves.*

**One winner.** `ore_reach` halved: +0.43 ± 0.03 (first reads +0.51 ± 0.06 on 140 trials, re-reads +0.42 ± 0.03 on 511). Doubled it loses, −0.86 ± 0.29. Every other win is 0.15 a seat a step or less, under z 3.88: `w_stick` halved +0.15, `longshot_every` doubled +0.15, `dodge_margin` halved +0.13, `w_shooter` halved +0.10, `confirm_turret` halved +0.10, `ping_warn_reach` halved +0.09, `forest_need` doubled +0.08, `crew_reach` doubled +0.08. `swap_gap` doubled reads +0.03 at z 2.6: real, perhaps, and too small to matter.

**At their best.** Ten scalars lose both ways they were moved: `wing_greed`, `focus_blend`, `w_boat`, `bridge_reach`, `kite_in`, `advance_band`, `w_works`, `w_site_forest`, `connect_bases`, `w_mine`. Six lose one way and were not read the other, or read nothing there. Do not lower `retreat_armor` (−1.09 halved) or `w_smooth` (−0.93 halved), `pillbox_worth` or the two smoothing parts; do not raise `w_pos_fortify`, `w_mend` or `w_exposure`.

!html(scalars/table-switches.html)

*Table III. The choice dials whose other settings read past z 1.5 on today's brain: all of them lose.*

## V. The winner, and the test that held it

**The logs.** The queue's flags since main last moved (15 November, 22:47) list 25 trials that passed both held-out reads. Before a candidate is promoted, the guard (`guard_jobs`, LR 143) plays the rules with its dials through treadcore's gauntlet, 100 runs a file, and holds it if any file falls more than 5% under its floor (`FLOOR_GIVE`, *The Loop Closed* [2]).

!html(scalars/table-cands.html)

*Table IV. Every candidate since main last moved: its dials, its held-out reads, and what the guard said. Red: held. Blue: passed.*

21 were held, and every one carried `ore_reach` at 20 or under. Every one was held on G17, at 77% where it moved `ore_reach` to 20 and at 9% to 73% where it went lower; below about 14 tiles G13 and G14 fell to 0% to 4% as well. w22005 moved `ore_reach` alone and was held the same way, so the dial alone does it. Of the other four, w22392 was refused by its families (a duel in the open, 183 of 400 against a floor of 55%), w23315 was never read by the guard, and two passed. The first, w23266, was promoted as r0338, went onto the line as ed1df13, and came off it two hours later: its proof read +0.07 ± 0.04 over 9,600 seeds, under the 0.25 a generation is worth. The second, w24025, gains +0.02 and waits on the same rule. **The one candidate the guard let through was worth nothing, and the one scalar worth something it held 21 times.**

!html(scalars/fig-g17.html)

*Fig. 3. Gauntlet G17, the chain to the city, as it stood at main: the tank at the centre; its base, the port, 20 tiles west on the shore; the smelter between; the city depot up the road; the ore deposit 8 tiles east, 28 tiles from the port. The green disc is a reach of 20 from the base, the dashed ring a reach of 40.*

**Why G17.** A tank that is quiet, idle and not in its cycle drives to the nearest deposit within `ore_reach` of its base, where its base is the base it keeps or else the side's nearest depot (`commander.rs`, the ore run). In G17 the tank's nearest depot is the port, at [−20, 0]; the deposit was at [8, 0]. At 40 the deposit is in reach; at 20 it is not. G17 was written on 2 November for game 8 (treadcore section 130) to test the whole chain: ore to the smelter, shells on a worker to the port, a convoy to the city. At 28 tiles it was also testing how far a tank will drive for ore, and that is one of the numbers the census tunes.

!html(scalars/table-reach.html)

*Table V. `ore_reach` on today's brain by the value read, raw pooled reads with whatever moved beside them.*

The gain lives at 20 and under. Between 20 and 30, six reads lose, so a reach of 28 to 30, which G17 would have passed, is not where the gain is. Under about 15 tiles G13 and G14 collapse. **20 is the value to send.**

## VI. The change: G17's deposit within reach

Paul chose the first of three ways offered: move the deposit; let `ore_reach` through once and lower G17's floor to 77%; or leave it. The rule was written before the run, as treadcore's process asks: the rules with `ore_reach` 20 and with 40 pass G17 in 95% or more of 200 runs, and every other gauntlet file reads the same as before, run for run.

The deposit is now at [−4, 0], 16 tiles from the port, between the tank and the smelter. Ore still goes west to the smelter and shells west to the port. The floor stays 0.95. The census binary was built at 81e0df3 on this Mac, and the gauntlet run for the rules alone with `GAUNTLET_WEIGHTS`, 200 runs a reading from seed 9,500,000:

| `ore_reach` | G17 before | G17 after | G13 after | G14 after |
|---|---|---|---|---|
| 40, today | 100.0% | 100.0% | 100.0% | 100.0% |
| 20 | 75.5% ± 3.0 | **100.0%** | 100.0% | 100.0% |
| 12.77 | — | 70.0% ± 3.2 | 2.0% ± 1.0 | 3.0% ± 1.2 |

*Table VI. The rules on the gauntlet's logistics files, before and after.*

Every other file reads the same, run for run, at 20 and at 40. treadcore-brain: 178 passed, 0 failed. The change is treadcore a9f3f55 on branch `g17-reach`, recorded as LR 159, CI-106, journal 0134, backlog 99 and in the CHANGELOG. **It is not on main.** Auto mode refused the push from this session, and the fleet builds `origin/main`. The guard reads every candidate again when main moves, best held-out read first. Once the commit is on main, the 20 candidates carrying `ore_reach` 20 can pass the guard at the next pass, and the strongest goes onto the line and to its proof.

## VII. What the generations moved

!html(scalars/table-gens.html)

*Table VII. The 20 scalars of 60 moved by the 36 generations since 28 October, by the gain credited to them. A generation's held-out read is shared equally between the scalars it moved, then summed. The last column lists the generations where the scalar moved alone.*

Two walks carried most of it. `w_pos_fortify` went from 3 to 6 on 28 October, then down in six steps to 0.025, credited +4.43 in all. `w_smooth` went from 0.05 to 0.525 alone (+3.46 held out) and then to 0.7625, credited +4.38. `mine_plan` 2 → 1 (+2.05) and switching pings off (+1.92) each moved alone. The credits sum to more than the yardstick finds, since a generation keeps about two thirds of its held-out claim [3]. The yardstick of 19 November reads today's brain **+8.25 ± 0.28** a seat over main of 28 October, +7.44 ± 0.26 over 2 November's and +5.29 ± 0.26 over 6 November's, 2,000 seeds each.

## VIII. The GPU islands

The GPU side trains a net on each of three CUDA cards, an island each, in the live home `crucible-world-hybrid-forest-nav`. The four older homes stopped writing between 30 October and 6 November. On 19 November two locks came off. The floors left by a refused milestone came down to the standing top's, M0032 (C7 0.18 → 0.215, T1 0.938 → 0.879, T3 0.918 → 0.723). Then training began to lean on the file every island had lost, C7 (a pillbox from outside its ring), as half the task draws, and the standing top began to be sent as a migrant [3].

!html(scalars/table-islands.html)

*Table VIII. The islands at 08:20 on 20 November: minutes a segment (median of the last twelve), segments since the lean went live at 20:46 on 19 November, C7 of the newest champion against the floor of 0.215, every file under its floor, each sweep (when, and whose champion it landed nearest), and what the planner now sends each island as migrants.*

**What the lean did.** None of the 52 segments since 19 November held every floor, and every one read under the standing top on the gauntlet, z −2.8 to −11.6. Outside C7 the gap is small: the newest champions sit within 0.04 of M0032 on every other file, except boburner on M3 (0.879 against 1.000) and M0 (0.961). whitewolf's C7 rose segment by segment, 0.00 to 0.11. calber's sat at 0.00 until 08:02 today, when it jumped to 0.12. boburner sits at 0.00 to 0.02 across all its 14 segments.

!html(scalars/fig-islands.html)

*Fig. 4. Each island's champion's C7 share, segment by segment since 12 November, from its own gauntlet read, with the floor now and the standing top's 0.277. The numbered marks are sweeps: segments whose champion stepped more than 300, against a usual 35 to 57 (L2 over all 5,766 weights). Hover a mark for its numbers.*

**The finding: a migrant can take a whole island.** Since 13 November (crucible ab615a8) every island's newest champion goes to every other island as a migrant. A migrant is written over the population's last places and scored with the rest, so it becomes a parent only if it ranks [5]. The champions' weights, segment by segment, show what that did. A champion's step is 35 to 57 in L2. Three times it was over 1,000 or near it, and each time the new champion landed within 23 of another island's newest champion:

| | Island | Step | Landed nearest | C7 before → after |
|---|---|---|---|---|
| 1 | whitewolf, 13 Nov 21:02 (segment 2557) | 1,179 | calber 3602, at 23.0 | 0.012 → 0.004 |
| 2 | **boburner, 16 Nov 04:02 (segment 1766)** | **1,150** | **calber 3731, at 22.4** | **0.219 → 0.008** |
| 3 | calber, 20 Nov 08:02 (segment 3896) | 321 | whitewolf 2764, at 22.5 | 0.000 → 0.121 |

*Table IX. The sweeps.*

These are selective sweeps [8]. One migrant's line replaced the island's own in a single segment of 50 generations. The third sweep did good: it carried whitewolf's growing C7 to calber. The second did the harm. Between 12 and 15 November boburner's champions read up to 0.34 on C7, the best of the three islands, and its last own champion, 1765, met C7's floor (0.219 against 0.18 then). The calber champion that took it, 3731, scored C7 0.00. From 1766 on, boburner has read C7 0.00 to 0.02 and the gauntlet z −5 to −7. **boburner did not lose C7 by drift: a calber migrant swept its population and erased the best lineage the GPU side had on C7.** That answers the open question of *The Orrery Q Process* [3] about what boburner lost on 16 November. Today boburner is also the only island under on M3 (0.879 against 0.9375), the slowest card (47 minutes a segment, against 31 and 43), and the only one not on the lineage now learning C7. It is the island that needs the most work.

**The standing top as a migrant has taken nowhere.** M0032 has been sent every segment since 19 November and is still about 434 from every champion. One copy among 2,048 has not ranked.

## IX. The change: a migrant must not carry away what its island holds

`crucible_jobs` sent each island one list for both roles, `--import $I --migrate $I`: the other islands' newest champions the game had not refused, the shipped net and the standing top. It now sends two lists. Every champion stays an opponent (`--import`), in the hall of fame. A champion joins the population as a migrant (`--migrate`) only if it carries no loss: it must not be under its floor on any file where the receiving island's newest champion meets the floor (`carried_loss`). A champion that meets the floor on a file the island is under on (`brought`) goes in `MIGRANT_COPIES` times, 8 by default (plan.json `crucible.migrant_copies`), so that one of the copies ranks among 2,048 where a single copy did not. crucible places each path in `--migrate` separately, up to the population less the elite. The shipped net and the standing top are always both, once. The planner flags each champion it holds back, with the file, and each one it sends more than once, and keeps the decisions in the ladder's state under `migrants`.

**Proved** by `tools/plans/island-migrants-check.py`, on a scratch queue with three islands that replays the morning of 16 November: boburner at C7 0.25, calber and whitewolf at 0.00. It makes nine claims. Calber's and whitewolf's champions are boburner's opponents and not its migrants. Boburner's champion goes to each of them eight times. Calber and whitewolf, both without C7, are each other's migrants once. The top and the shipped net are in both lists. One flag is raised and not repeated, the state records the decision, and with no island ahead of another every champion is a migrant once, as before. The segment's own commands are run in bash to read the lists. All nine pass. On the planner before the change, five fail; the first is the fault: calber's champion was boburner's migrant. `crucible-lean-check.py` (12 claims) and `gpu-floors-check.py` (7) still pass. `board-check.py` fails at line 954, on the list of chores, as it did before this change.

**Live since 08:17.** The planner was proved in a copy and installed whole, and a pass at 08:20 ran `crucible_jobs` on it. For today the rule sends boburner calber's and whitewolf's champions eight times each, since both meet M3's floor, which boburner lost. Both carry C7 at 0.11 to 0.12, the lineage now learning it. Boburner's own champion goes to no island, as opponent or migrant: the game refused its last milestones, and since 13 November a refused island's champion is sent nowhere (`island_refused`). Were it sent, it would be an opponent only, under on M3 where both others hold it. The first segment planned under the rule, calber's 3903 at 08:34, was sent whitewolf's champion and the shipped net, each once, as opponents and as migrants. **The six segments each island already had queued carry the old command, so the rule reaches each island's population over the next three to five hours; boburner's first segment under it is planned when its 1909 ends.**

## X. What is not shown, and what is open

- G17's change is not on treadcore's main. Until Paul pushes it (`git -C ~/code/treadcore push origin g17-reach:main`), the guard holds `ore_reach` as before. The training course `13-g17-with-an-enemy` keeps the old geometry.
- The verdicts are on today's brain. When `ore_reach` lands, the defaults change, and the second tier must be read again on the new ones; the far rounds do that.
- A gain is a fit on log₂ steps and treats a move of four times as two steps. The search's moves are mostly 1.41 to 2 times.
- The migrant rule judges by each island's newest champion, at the time the segment is planned, up to six segments before it runs.
- A sweep is named here by weight distance, not by ancestry: crucible does not record a migrant's descendants.
- Whether eight copies are enough for whitewolf's or calber's champion to take root in boburner is not yet seen. If boburner's C7 does not rise within a day of the queued segments draining, the next step is to send boburner the C7 leader more often, or to rest its own line for a few segments.
- The ladder's state says `bar` 3.0 while each result line says "against the bar 1.00". This was not traced.
- The queue folder was 40 GB on 19 November, over its 20 GB warning.

## XI. How to make it again

`python3 tools/report/scalars.py ~/code/treadcore/build/queue/grove docs/scalars` reads every census the queue has fetched and every island segment since 12 November, fits, and writes `docs/scalars/data.json` and the figures, in about a minute and a half. `--redraw docs/scalars` draws them again from the data in a second. `sh tools/report/all.sh` builds this page with the rest. `python3 -I tools/plans/island-migrants-check.py [PLANNER]` proves the migrant rule.

The film, by the standing directive: `docs/scalars-film.html`, 5:31 in 13 scenes, `docs/scalars/film.mp4` at 720p (3.8 MB), drawn by `tools/report/scalars_film.py` from `docs/scalars/storyboard.json` on `orreryq_film.py`'s scene kinds. `scalars_film.py pictures` photographs the four figures for it. The kit for YouTube is in `output/youtube/scalars/`, outside the repository. It was checked as a still of every scene and as six frames cut from the encoded file. Nobody has watched it play.

## References

[1] orrery, *Always Forward: Why the Line Has Not Gained Since 6 November, the Gain a Rule Held Back, and a Harness That Mints Only Real Blocks*, lab report, 13 November 2026.

[2] orrery, *The Loop Closed: Floors That Give, the Game's Verdict Back to the Cards, the Watch That Flags, and What More Cards Speed*, lab report, 13 November 2026.

[3] orrery, *The Orrery Q Process: A Fleet, Two Learners and a Warm Room, Traced From the Outside In*, lab report, 19 November 2026.

[4] O. J. Dunn, "Multiple comparisons among means," *Journal of the American Statistical Association*, vol. 56, no. 293, pp. 52–64, 1961.

[5] D. Whitley, S. Rana, and R. B. Heckendorn, "The island model genetic algorithm: On separability, population size and convergence," *Journal of Computing and Information Technology*, vol. 7, no. 1, pp. 33–47, 1999.

[6] A. E. Hoerl and R. W. Kennard, "Ridge regression: Biased estimation for nonorthogonal problems," *Technometrics*, vol. 12, no. 1, pp. 55–67, 1970.

[7] G. E. P. Box, J. S. Hunter, and W. G. Hunter, *Statistics for Experimenters: Design, Innovation, and Discovery*, 2nd ed. Hoboken, NJ, USA: Wiley, 2005.

[8] J. Maynard Smith and J. Haigh, "The hitch-hiking effect of a favourable gene," *Genetical Research*, vol. 23, no. 1, pp. 23–35, 1974.
