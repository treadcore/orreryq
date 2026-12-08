# Every Generation on Film: the Maze Home on the Fleet, One Wall in Two Games, a Camp of Rewards, a Full Card, and a Machine That Reads the Page

*Paul Richeson · Lab Report — IEEE Format · 6 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: crucible `src/crucible.cu` (the camp: `[[stage]]`, `camp_spawn`, dormant pillboxes; every wall breakable, `WALL_GAP`; castles in the scenario trace) and `gauntlet/k1` to `k3`; treadcore `source/treadcore-sim` (`WALL_HEALTH`, `wall_shot`, `hit_wall`, game 9) and `source/treadcore-brain` (`nav_senses`, `w_breach`, `breach_wall`, `wall_in_sight`); orrery `tools/report/footage.py`, `teleprompt.py`, `netcard.py`, `seed_sense.py`, `wall_frames.py`, `full_card_figs.py`, `page.html` (Read along), `tools/plans/treadcore.py` (`footage_watch`), `src/generations.rs` (`gpu_home`). The report before it: *Round the Corner* [1].

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(full-card/form/seal.html)

**TL;DR.** On 6 November the GPU's maze home went to the fleet, and every new generation it makes is now filmed on twelve tests. Doubling the duels a net filled the card from 12% to 25% occupancy, twice the games in 1.57× the time, and the trained maze champion passed the beacon camp and the corridors in all 128 runs.

**Question.** When the maze home went to the fleet, how was every new generation to be tested, filmed and kept, and what did the card, the walls, the camps and the seeds show?

**Summary.** On the evening of 6 November the maze build went to the fleet: three GPU islands train the maze home, and each net plays 256 duels a generation instead of 128. A block keeps its weights in shared memory, so a Pascal SM holds two blocks; 256 duels a net raise occupancy from 12% to 25% and play twice the duels in 1.57× the time, 72.6 s against 46.1. A wall now takes the gun in treadcore as on the card: two direct hits open a gap two tiles wide, three in crucible. A camp chains stages: the trained maze champion passes K1 and K2 in 128 of 128 runs and K3 in 30, against M0016's 0, 128 and 10, +0.385 ± 0.026 paired. Every new generation of the GPU's home is traced on twelve tests, eight runs each, and filmed; the forest home's M0016 to M0020 passed none of their 72 runs. Over 10,793 censuses a naval seed tells a verdict about four times as well as a europe seed, and the proving ground tells nothing. A card now sits beside every GPU generation, and a page scrolls itself into a video: Round the Corner's 44.7 minutes are 26.3 MB as x264, and 3.2 MB as a bundle.

!html(full-card/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** The maze home's generations came as Section XIII expected, and were filmed as Section VIII set up. By 13 November its ladder held 37 milestones, 17 from boburner, 19 from calber and 1 from whitewolf: see *The Loop Closed*, 13 November 2026. The same day, *Always Forward* reported that the maze home elects a milestone by a timer when none is earned, and that on 12 November M0034 and M0035 read −5.01 and −5.05 a seat in the game, as the Gladiator, against the shipped M0015. On 19 November, *The Orrery Q Process* named M0030 the last net the game took. By 3 December the footage had stopped telling the generations apart: from M0024 on, nearly every generation passes all 96 of its test runs (*Halfway to One Net*, 3 December 2026). The read-along of Section X gained a voice, and a zoom onto every film, on 6 December: see *Everything Read*.

<!-- /form:update -->

**Abstract.** On the evening of 6 November the maze build went to the fleet, and Paul asked for six things more.

- **The walls of the two games made one.** A wall now takes the gun in the game as on the card (treadcore LR 154, game 9). Two direct hits aimed at a wall tile bring it and its neighbor down, a gap two tiles wide; crucible's walls open three, for its wider tank. The mortar still fells a wall at once.
- **The card filled.** Each block keeps its net's weights in shared memory, so a Pascal SM holds two blocks; a second population on the card would add none. Two hundred and fifty-six duels a net instead of 128 double the threads that share the weights, 12% occupancy to 25%. A generation plays twice the duels in 1.57× the time, and the islands play 256 since that evening.
- **Every new generation filmed.** When the GPU's home makes a generation, an island traces twelve tests eight runs each (nine at first, the three camps since that night), this Mac films them, and they play at once on one sheet; the sheets join into a reel. The forest home's own generations of the day, M0016 to M0020, passed none of their 72 test runs: the baseline the maze home's footage will be read against.
- **A camp of rewards.** A test can now be a chain of stages: reach a beacon, and a castle rises to be taken; take it, and a second rises to be razed. Each stage pays its reward, twice it if done at once, falling to the reward itself at its quick time. The trained maze champion passes the beacon camp and the corridors in all 128 runs, and the unraveling in 30. M0016 passes 0, 128 and 10.
- **Telling a verdict sooner.** Over 10,793 stored censuses, a naval seed tells a candidate's verdict about four times as well as a europe seed. The proving ground, which LR 151 put into the census's rotation, tells nothing.
- **What to keep about each net.** A card now sits beside every GPU generation: its lineage, its election, how much weight it puts on each group of senses and how far each moved, the game's read and its footage.
- **A machine that reads the page.** A report scrolls itself at reading speed and stops to play each film. The same timeline makes its video: *Round the Corner*, 44.7 minutes, is 26 MB as an MP4, and 3.2 MB as a bundle of WebP tiles, timeline and films.

*Index Terms*: neuroevolution, CUDA occupancy, shared memory, reward shaping, curriculum, sequential testing, item response, screen-content video coding.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our computers teach little tanks to find their way. On the evening of this report, the big graphics card began teaching the maze lessons, and it now plays twice as many practice games at once, so less of it sits idle. Walls now work the same way in both games: shoot a wall twice and a hole opens. We built a playground of goals: drive to a beacon, and a castle pops up to capture; capture it, and another pops up to knock down; each goal earns a treat. Every time a new tank brain is made, its twelve tests are drawn into little movies, so we can watch it get better. And a page learned to scroll itself as slowly as you read, stopping to play each movie. (Figs. P1 and P2.)

!html(full-card/form/pass1.html)

**For everyone.** The fleet is a set of machines. This Mac plans; three GPU islands train crucible's maze home, read each champion on the CUDA gauntlet, and elect a generation when it clears the bar; the CPU machines play treadcore, the game, and read the GPU's generations there as the Gladiator. That evening the islands moved to the maze home, and each net now plays 256 duels a generation instead of 128. Treadcore's walls were made to fall to the gun, as crucible's do. A test can now be a camp: a chain of stages, each paying a reward. When the GPU's home makes a new generation, an island traces its tests and this Mac films them onto one sheet. The maps were ranked by how well a seed tells a verdict, each net got a card of what to keep about it, and a report's page learned to scroll itself into a video. (Figs. P3 and P4.)

!html(full-card/form/pass2.html)

**For the engineer.** A block keeps 46 KB of weights in a Pascal SM's 96 KB of shared memory, so b = 2 blocks fit. Occupancy is o = b × d ÷ 2,048, where d is the duels a net, a thread each, and 2,048 the threads an SM holds: 25% at d = 256, against 12% at 128, for 1.57 times the time, 72.6 s against 46.1 s. A camp stage pays r, where R is its reward and q its quick time: r = 2R done at once, falling to R at q. A map's telling is T = 10 × a ÷ s, where a is its correlation with the other maps' mean and s a seed's spread; information goes as T², so a naval seed, T = 0.69, is worth about fourteen europe seeds, T = 0.18. With n seeds a standard error goes as 1 ÷ √n, so 18% more seeds divide it by √1.18, about 1.086. (Figs. P5 and P6.)

!html(full-card/form/pass3.html)

<!-- /form:passes -->

## I. The asks

<!-- form:map1 -->

!html(full-card/form/map1.html)

<!-- /form:map1 -->

Paul, on the costs: "I'm OK with doubling the number of computations per step, especially if we can fill up more of the GPU's available RAM. Or perhaps run parallel methods on CUDA to be more efficient."

<!-- form:s1 -->

!html(full-card/form/s1.html)

<!-- /form:s1 -->

On the walls: "Continue unifying the mortar and the types of direct fire to take down a wall. Treadcore's rules should match crucible. Crucible is made as the CUDA GPU equivalent, to train and compare with existing gladiators and AI brains."

<!-- form:g1 -->

!html(full-card/form/g1.html)

<!-- /form:g1 -->

On the films: "Write a lab report with all the animations we made from the generations, and the multi-path-finding animations. We want to see just about every generation have a set of tests monitored; then we take those recordings and collect them to show generations of footage. We don't need to show old generations, just the newly trained ones."

<!-- form:g2 -->

!html(full-card/form/g2.html)

<!-- /form:g2 -->

On the page: "From the webpage, can we create something that scrolls the webpage with enough reading time, then starts the animation when it's in view, stops scrolling to view it, then continues scrolling to more text, until enough time per word can be read, like a teleprompter? ... Add that special something to the process, which helps do this repetitively from an HTML to an MP4 (or your preferred animation; this could be some new format). I want really small or compressible file sizes."

<!-- form:g3 -->

!html(full-card/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(full-card/form/b1.html)

<!-- /form:b1 -->

On the camp: "We should have a good set of rewards and cookies for after correctly solving the maze, and even for best choosing a pre-set-up list of corridors, which, unlike a maze, have many choices ... The first items done right should score a good reward, and at that point we can step through milestones, like a maze that unravels in complexity: like driving onto a spot, then spawning castles at a predictable location after stepping on the beacon, or taking over a base, or a castle. We need events that a human would feel accomplished over ... Is there a way to find a sensitivity analysis to its seed, such that we can disqualify certain changes quicker? ... What kind of information should we store about the net and weights we are training?"

<!-- form:g4 -->

!html(full-card/form/g4.html)

<!-- /form:g4 -->

And on the documents: "Show diagrams about architecture, about blocks, and diagrams of different types of computations represented by icons and symbols ... Feed many zoomed-in and concept-level views, and articulate what the crop shows."

<!-- form:g5 -->

!html(full-card/form/g5.html)

<!-- /form:g5 -->

## II. The fleet now

<!-- form:map2 -->

!html(full-card/form/map2.html)

<!-- /form:map2 -->

The figures that follow mark each kind of computation with one icon, the same everywhere.

!html(full-card/fig-legend.html)

*Fig. 1. The icons: rays cast from a tank, a wave over the route's grid, the tank's own motion projected along three arcs, a rule's choice, the net's multiply-adds, numbers read back at the next step, the net's gate, and frames encoded.*

!html(full-card/fig-architecture.html)

*Fig. 2. The fleet as it runs since the evening of 6 November. This Mac plans: the keeper runs the planner each pass, and every island segment takes crucible's working copy with it. Three GPU islands train the maze home, read each champion on the CUDA gauntlet and elect a generation when it clears the bar; the same islands trace the footage. The CPU machines play the game: the line's census of the rules' dials at game 9, and the bridge, which reads a GPU generation as the Gladiator and credits it when it holds.*

<!-- form:s2 -->

!html(full-card/form/s2.html)

<!-- /form:s2 -->

**What changed on the fleet that evening, in order:**

1. Crucible's working copy fast-forwarded to the forest branch (18f21f0, then bf0c99d with the wall rule), and `crucible.nav = true` in plan.json. The planner made the home `crucible-world-hybrid-forest-nav`, carried the forest home's 19 milestones into it and widened them as crucible loads them.
2. The eight forest-home segments still queued were stopped, so the islands began the maze home at their next segment instead of an hour later.
3. Treadcore LR 152, 153 and 154 pushed to main (0212f47, afb6e7a, e499699). Game 9's census does not count game 8's, so the fourteen game-8 `weights` jobs still queued were stopped; the planner retired the rest and prepared game 9's builds on five machines.
4. `crucible.eps` 128 to 256.
5. Orrery's Generations page follows the GPU's home by name (`gpu_home`), and shows the maze home once it is on.

<!-- form:g6 -->

!html(full-card/form/g6.html)

<!-- /form:g6 -->

![The margins of the GPU's generations](full-card/crop-orrery-margins.png)

*Fig. 3. Orrery, Results, Generations, the GPU tab, cropped to its first chart: each generation's margin over the one before, in standard errors, against the bar of 2 (dashed). The first generations of the world home cleared it by 44 and 52; the newest clear it by 2 or 3. The chart reads the planner's ladder, now of whichever home the GPU trains.*

## III. One step of the maze build, and what a card holds

<!-- form:map3 -->

!html(full-card/form/map3.html)

<!-- /form:map3 -->

!html(full-card/fig-step.html)

*Fig. 4. One tank-step of the maze build and where its time goes, measured by the GPU's own clock over ten generations on a card with nothing else on it. The route sense (a third of a decision, its wave included) and the arcs (6%) are the maze build's own; the senses and the net are the forest build's too. Played alone, the maze build plays 22.5 million tank-steps a second and the forest build 21.5: the new senses cost about what the shorter task runs save.*

<!-- form:s3 -->

!html(full-card/form/s3.html)

<!-- /form:s3 -->

**Beside another process the maze build runs at half speed.** An island's segment has its card to itself. A test run beside it does not, and that is where the first timings of *Round the Corner* were made [1]. Sharing boburner's card, the forest build held 21 million steps a second and the maze build fell to 10. The maze build carries a 6.5 KB stack a thread against the forest build's 0.8 KB (its route fields and the wave's queue), and the other process's kernels evict it from the cache.

<!-- form:g7 -->

!html(full-card/form/g7.html)

<!-- /form:g7 -->

<!-- form:b2 -->

!html(full-card/form/b2.html)

<!-- /form:b2 -->

!html(full-card/fig-inputs.html)

*Fig. 5. The 64 inputs of a maze net, as crucible feeds them and as treadcore's `nav_senses` now does (LR 152). The first 55 are the world's: twelve rays that meet walls and the enemy, the tank and the enemy, the rules' answer, the pillboxes' rays and the nearest pillbox, the ammunition. The nine after them are the maze's: the bearing and length of the route and whether the enemy is walled off, the three arcs, and the two numbers the net kept from its last decision.*

!html(full-card/fig-card.html)

*Fig. 6. Why a second population cannot fill the card, and what does. A block keeps its net's 5,766 weights in shared memory, 46 KB of a Pascal SM's 96, so the SM runs two blocks. At 128 duels a net that is 256 threads, 12% of the 2,048 it can hold. Another population brings blocks of its own that need the same 46 KB, so none fits. At 256 duels a net the same two blocks run 512 threads sharing the same weights: 25%, with the register file exactly full (128 registers a thread). Beside the island's segment a generation took 72.6 s for 46.1 at 128: twice the duels in 1.57× the time.* *[Correction, 8 December 2026: 5,766 weights of four bytes each are 23,064 bytes, about 23 KB, the size Section XII gives a milestone (20 to 23 KB of floats); 46 KB is twice that. Crucible's play kernel at the report's commit keeps two nets in shared memory, the block's own and its opponent's: 2 × 5,766 × 4 = 46,128 bytes. The two blocks an SM, and the occupancy, stand.]*

**Why not two homes a card.** Paul chose two homes per card from a list that offered it; the measurement above showed it would only split the card, and the islands took 256 duels a net instead. Every duel more a net is also a steadier fitness: the generation's choice of champion rests on twice the games.

<!-- form:g8 -->

!html(full-card/form/g8.html)

<!-- /form:g8 -->

## IV. One wall in two games

<!-- form:map4 -->

!html(full-card/form/map4.html)

<!-- /form:map4 -->

!html(full-card/fig-wall.html)

*Fig. 7. The wall rule of game 9 and crucible's. In treadcore a wall tile has 90; a direct hit aimed at it takes 45 from it and from its neighbor along the wall, on the side of the tile the shell met, so the second hit leaves rubble two tiles wide. In crucible two hits open a gap of three tiles in the bar where they struck, and both ends stand, whole again. The mortar's splash still fells a wall at once, in treadcore; crucible has no mortar.*

<!-- form:s4 -->

!html(full-card/form/s4.html)

<!-- /form:s4 -->

The pictures below are of the game's own simulator, not of its window: a scratch program steps a treadcore World with a wall across a tank's way, orders two direct shots at the wall and then a drive through, and writes every tile, tank and shell each other tick; `tools/report/wall_frames.py` draws them tile for tile.

<!-- form:g9 -->

!html(full-card/form/g9.html)

<!-- /form:g9 -->

<!-- form:b3 -->

!html(full-card/form/b3.html)

<!-- /form:b3 -->

![Before](full-card/wall-0-before.png)

*Fig. 8. The field: seat 0's tank (blue) twelve tiles from a wall sixteen tiles long; the other tank (red) far off. Nothing between the tank and the wall stops fire, so a shot aimed at a wall tile is taken (`wall_shot`).*

![The first shell, zoomed](full-card/wall-1-first-shell-zoom.png)

*Fig. 9. Zoomed six times on the wall: the first shell (orange) on its way, 1.2 s in. A direct shell flies in a straight line at 40 tiles a second and strikes where it was aimed.*

![The first hit, zoomed](full-card/wall-2-first-hit-zoom.png)

*Fig. 10. The first hit, 1.3 s in. The shell was aimed a little south of the tile's middle, so the tile and its south neighbor each lose 45 and show what is left. The wall still stands: a tank still cannot pass, and still cannot see through.*

![The fall, zoomed](full-card/wall-4-fallen-zoom.png)

*Fig. 11. The second hit, 5.3 s in, after a reload: both tiles reach nothing and turn to rubble (brown). Rubble is ground a tank drives over. What was struck is forgotten (`wall_hits` empties), so a wall rebuilt there would start whole.*

![Through, zoomed](full-card/wall-5-through-zoom.png)

*Fig. 12. Through the gap, 8.2 s in. The gap is two tiles; treadcore's tank is a tile and a half wide, so it fits. Crucible's tank is two wide, which is why its gap is three.*

**What stayed different.** A treadcore tank fires at a wall only when it aims at it; a shot at a tank behind a wall is still refused, so the rules' own fire is as it was. Crucible's tank fires along its hull with no aim point, so its shells strike any wall they meet. The CUDA gauntlet read the trained maze champion and M0016 again under the rule: 0.660 and 0.501, the same, since neither ever shot a wall outside B1.

<!-- form:g10 -->

!html(full-card/form/g10.html)

<!-- /form:g10 -->

## V. Breaking in by choice

<!-- form:map5 -->

!html(full-card/form/map5.html)

<!-- /form:map5 -->

!html(full-card/fig-breach.html)

*Fig. 13. The intrusion dial (treadcore LR 153, its gun since LR 154). A tank storming a base, with no hostile gun left to shell, looks along the straight line to the base. If the first thing it cannot cross is a wall, and the way in is shut or more than `w_breach` times that line, it shells the wall: with the gun when the wall is within direct range and in sight, with the mortar beyond, and from a firing position otherwise. The press row of the temperament matrix moves the bar as it moves `press_odds`. At 0, the default, it never breaks in by choice.*

<!-- form:s5 -->

!html(full-card/form/s5.html)

<!-- /form:s5 -->

The rules already broke into the proving ground's compound (G33) 95.5% of the time, by shelling the pillbox inside with the mortar, whose splash brings the wall down. The dial is for the cases that never made it happen: a walled base with no gun inside, and a gate a long way round. Its value is the census's to find; until one is promoted, the brain plays as it did.

<!-- form:g11 -->

!html(full-card/form/g11.html)

<!-- /form:g11 -->

## VI. The Gladiator reads a maze net

<!-- form:map6 -->

!html(full-card/form/map6.html)

<!-- /form:map6 -->

A maze net's 64 inputs and 6 outputs reach the game through `nav_senses` (LR 152, Fig. 5). The way to the enemy comes from the map's own route (`route_kept`, the planner the rules drive by) where crucible searches a grid. The walled flag is an empty route, and the arcs are stepped against the map's tiles. The two kept numbers live in the Duelist between its decisions and are forgotten when no enemy is in reach. When the straight line to the enemy is shut and there is a way round, the rules' answer the net reads turns toward the way's next point at full throttle, as crucible's errand and the Commander do.

<!-- form:s6 -->

!html(full-card/form/s6.html)

<!-- /form:s6 -->

Six tests hold it: among them, a maze champion widened from a world one (every new weight zero) answers as the world one did, within 1e-5. Crucible's trained maze champion then played eight census games of 300 s as the Gladiator, on this Mac, without a fault. That is a check that it plays; the read is the bridge's, 192 seeds on every map, once the fleet's line includes LR 152.

<!-- form:g12 -->

!html(full-card/form/g12.html)

<!-- /form:g12 -->

## VII. The camp

<!-- form:map7 -->

!html(full-card/form/map7.html)

<!-- /form:map7 -->

!html(full-card/fig-camp.html)

*Fig. 14. A camp is a chain of stages (crucible `[[stage]]`): reach a point, take a pillbox, or destroy one. A pillbox marked dormant is not in the arena until the stage that spawns it begins: the castle that rises when the beacon is reached. A stage pays its reward, twice it when done at once, falling to the reward itself at its quick time; done late it still pays the reward. Progress toward the stage it stands at is paid as before, measured from the moment the stage began.*

<!-- form:s7 -->

!html(full-card/form/s7.html)

<!-- /form:s7 -->

**Three camps.** Every position in them is a line in the file, so a reward can be moved:

- **K1, the beacon camp.** A beacon past a grove (8 s for the most of it). On it, a castle rises to be taken (25 s); taken, a second rises to be razed (20 s).
- **K2, the corridors.** Nine blocks of wall with corridors five tiles wide between them: many ways through, no dead end. Two beacons in turn, then a castle rises in the far corner.
- **K3, the unraveling.** Round one bar to a beacon. On it, a castle rises inside a ring of wall with no gate, to be broken into and taken: the corner, then the breach.

<!-- form:g13 -->

!html(full-card/form/g13.html)

<!-- /form:g13 -->

<!-- form:b4 -->

!html(full-card/form/b4.html)

<!-- /form:b4 -->

| Camp | Trained maze champion | M0016 |
|---|---|---|
| K1 the beacon camp | 128 of 128 | 0 |
| K2 the corridors | 128 of 128 | 128 |
| K3 the unraveling | 30 of 128 | 10 |

*Table I. Passes of 128 runs, the maze build. Paired, the champion is +0.385 ± 0.026 over M0016 (154 runs gained, 6 lost).*

<!-- form:g14 -->

!html(full-card/form/g14.html)

<!-- /form:g14 -->

!html(full-card/vid-k1-camp.html)

*Fig. 15. K1 played by the trained maze champion. The beacon is not drawn (the trace records where things are, not where the stages point); the tank drives to it past the grove, the first castle (sand) rises and is taken, and the second rises south-west.*

![The castles, zoomed](full-card/crop-k1-castles.png)

*Fig. 16. Zoomed: the moment after the first castle is taken. The castle stands again beside the tank as the tank's own, whole, and the second castle has risen where the file put it. In the film a castle not yet risen is not drawn at all: crucible writes -999 for its health until its stage spawns it.*

!html(full-card/vid-k2-camp.html)

*Fig. 17. K2, the corridors: two beacons in turn among nine blocks, then the castle in the far corner. Every one of the 16 runs passes, by different corridors.*

!html(full-card/vid-k3-camp.html)

*Fig. 18. K3, the unraveling: round the bar to the beacon, then the ring. 4 of these 16 runs pass; the castle inside the ring is the hard part, as B1 was before the errand learned it.*

**Gladiator style, with last chances.** The camp pays every stage done, even when the run fails the next, so a net that gets the beacon and the first castle is paid for them and can adapt toward the rest. A last chance proper, a second life that starts at the last beacon with the stages done kept and paid less, is the next step and is not built.

<!-- form:g15 -->

!html(full-card/form/g15.html)

<!-- /form:g15 -->

## VIII. Every generation on film

<!-- form:map8 -->

!html(full-card/form/map8.html)

<!-- /form:map8 -->

!html(full-card/fig-footage.html)

*Fig. 19. The footage of every generation (`tools/report/footage.py`, asked by the planner's `footage_watch`). When the GPU's home makes a generation of its own (not one carried from the home before) and it has no footage, an island builds crucible with that home's flags and traces its tests eight runs each: the routes N1 and N3, the mazes M0 to M3, the walled base B1, the takeovers T1 and T2, and since that night the camps K1 to K3. This Mac films each, every film sped to twelve seconds, and they play at once on one sheet under a card, four by three. The sheets join into a reel, output/treadcore-footage.mp4.*

<!-- form:s8 -->

!html(full-card/form/s8.html)

<!-- /form:s8 -->

!html(full-card/vid-footage-forest-reel.html)

*Fig. 20. The reel of the forest home's own generations of 6 November, M0016 to M0020, a sheet each: 416 KB for 65 seconds. Every one passes none of its 72 test runs. These nets were trained under the old script, without the errand, and they meet the mazes, the walled base and the takeovers as M0016 did in Round the Corner: they make for what they can sense and stop at the first wall. The maze home's generations will be filmed the same way as they are made, and read against these.*

![One sheet](full-card/footage-sheet-m0020.png)

*Fig. 21. M0020's sheet, twelve seconds in: N1, N3 and M0 across the top, M1 to M3 in the middle, B1, T1 and T2 at the bottom, each with its own caption and runs passed.*

![The @ maze, zoomed](full-card/crop-footage-m3.png)

*Fig. 22. Zoomed on M3, the @ maze: the forest generation's tank waits outside the outer ring's gap at the bottom right, and the castle sits at the center behind three rings. A net with no route sense sees the castle and not the way to it.*

## IX. Every animation so far

<!-- form:map9 -->

!html(full-card/form/map9.html)

<!-- /form:map9 -->

**From the generations.**

!html(full-card/vid-montage-0004.html)

*Fig. 23. Montage 4 [3]: three generations of the line, each chain of jobs with an arrow from every job to the one it followed, the duels spread so their ghosts are different games, every wire of the net in its node's color.*

!html(full-card/vid-montage-0005.html)

*Fig. 24. Montage 5: the world ladder's milestones to M0015, the line's commits, and the duels of each.*

!html(full-card/vid-trailer-0001.html)

*Fig. 25. The first trailer, forty seconds: the line's newest two generations at speed, the dials they moved, one champion's duel.*

<!-- form:s9 -->

!html(full-card/form/s9.html)

<!-- /form:s9 -->

**Finding the way (the mazes of *Round the Corner* [1]).**

!html(full-card/vid-rc-m1-script.html)

*Fig. 26. M1, the S maze, under the old script: the tank makes for the pillbox through the first bar.*

!html(full-card/vid-rc-n1-errand.html)

*Fig. 27. N1, the same S without the pillbox, under the errand: the route end to end.*

!html(full-card/vid-rc-n3-errand.html)

*Fig. 28. N3, the @: three rings, their gaps on alternate sides, to the center.*

!html(full-card/vid-rc-m0-errand.html)

*Fig. 29. M0, one bar: round the corner, shell the pillbox from outside its ring, drive onto the rubble.*

!html(full-card/vid-rc-m1-trained.html)

*Fig. 30. M1 after 30 generations on the errand: the S and the pillbox at its end, 16 of 16.*

![Rounding the second bar, zoomed](full-card/crop-m1-corner.png)

*Fig. 31. Zoomed on Fig. 30: the tank at the west end of the S's second bar, where the route's next point turns it south round the end. The ghost behind it took the same corner a moment earlier. This is the two-part move round a corner that the senses alone never learned.*

!html(full-card/vid-rc-m2-trained.html)

*Fig. 32. M2, the 5 maze, trained: round the first bar's end, up past the bowl's stroke, along the top to the pillbox, 15 of 16.*

!html(full-card/vid-rc-m3-trained.html)

*Fig. 33. M3, the @ maze, trained: the tank follows the outer ring to its last corner and stops there, every run.*

!html(full-card/vid-rc-b1-trained.html)

*Fig. 34. B1, the walled base, trained: the wall shot down from outside the pillbox's ring, the pillbox destroyed through the gap, the rubble taken, 16 of 16.*

## X. The machine that reads the page

<!-- form:map10 -->

!html(full-card/form/map10.html)

<!-- /form:map10 -->

!html(full-card/fig-teleprompt.html)

*Fig. 35. One timeline, two players. The report page computes its own timeline (`window.teleprompt.timeline()` in tools/report/page.html): each block read at 180 words a minute past a reading line a third of the way down, each figure held for three seconds plus its caption and its size, each film held and played to its end. The Read along button plays it on the page. `tools/report/teleprompt.py` asks headless Chrome for the same timeline at 1280 × 720 and for one photograph of the whole page, and FFmpeg slides a window down the photograph a whole pixel a frame, each film laid over its place for its time.*

<!-- form:s10 -->

!html(full-card/form/s10.html)

<!-- /form:s10 -->

**The special something.** Three choices make it repeatable and small:

- **One timeline.** The page and its video pace alike, because the recorder asks the page's own function. A film's length comes from ffprobe and is written on the page, so nothing waits on a video to load in a headless browser.
- **No screen recording.** The page is photographed once. Nothing depends on the machine's speed, and the same page and options give the same file every time.
- **Small by construction.** Every frame is the one before it moved by whole pixels, or the same. The encoder finds each block of it in the frame before, a motion vector with nothing left over, and a held frame costs nearly nothing.

<!-- form:g16 -->

!html(full-card/form/g16.html)

<!-- /form:g16 -->

<!-- form:b5 -->

!html(full-card/form/b5.html)

<!-- /form:b5 -->

| *Round the Corner*, read along | Size |
|---|---|
| The MP4, 44.7 minutes, 1280 × 720, 15 frames a second, x264 | 26.3 MB |
| The bundle: the page as seven WebP tiles (2.1 MB), its 9 films (1 MB), the timeline (32 KB), the player | 3.2 MB |
| *Every Generation on Film*, read along: 41.4 minutes, the same size and rate, AV1 (SVT-AV1, screen-content tools on) | 14.0 MB |
| Its bundle: the page's tiles, timeline and player (1.75 MB), and its 15 films (17.5 MB, 12.2 MB of them montage 4) | 19.2 MB |

*Table II. A minute of the x264 video is 0.59 MB and of the AV1 video 0.34 MB (two pages, but alike in kind: text, diagrams and films). The bundle, which a browser plays as smoothly, carries the page itself in under 2 MB; what it weighs beyond that is its films, which it plays as they are. It is the new format Paul allowed for: `index.html`, `timeline.json`, `page-NN.webp` and `films/`.*

<!-- form:g17 -->

!html(full-card/form/g17.html)

<!-- /form:g17 -->

## XI. Telling a verdict sooner

<!-- form:map11 -->

!html(full-card/form/map11.html)

<!-- /form:map11 -->

Every census of the line's search plays fresh seeds (its `SEED0` is the job's number times 10,000), so no seed has been played by two candidates and a seed's own telling power cannot be read from what is stored. The maps are shared, so a map's can (`tools/report/seed_sense.py`). For each map, over every census, the correlation between the map's mean and the mean of the other maps tells how well it agrees with the verdict; its seeds' spread tells how many it takes.

<!-- form:s11 -->

!html(full-card/form/s11.html)

<!-- /form:s11 -->

| Map | Censuses | Agrees with the rest | A seed's spread | Telling |
|---|---|---|---|---|
| naval | 10,793 | +0.249 | 3.62 | 0.69 |
| constanine | 10,793 | +0.289 | 4.32 | 0.67 |
| island | 10,793 | +0.322 | 5.21 | 0.62 |
| industry | 10,793 | +0.311 | 5.10 | 0.61 |
| generated | 10,793 | +0.304 | 5.28 | 0.58 |
| atlantic | 10,793 | +0.234 | 5.39 | 0.44 |
| fortressislesx | 10,793 | +0.202 | 4.72 | 0.43 |
| fortressisles2 | 10,793 | +0.212 | 5.61 | 0.38 |
| fidos-airstrip | 10,793 | +0.183 | 5.10 | 0.36 |
| big-lizard | 10,793 | +0.207 | 8.63 | 0.24 |
| europe | 10,793 | +0.140 | 7.74 | 0.18 |
| flame-war-modified | 161 | +0.032 | 5.28 | 0.06 |
| proving | 161 | −0.057 | 3.92 | −0.15 |

*Table III. "Telling" is the agreement over the spread (times ten). Information goes as its square: a naval seed is worth about fourteen europe seeds toward the verdict.*

<!-- form:g18 -->

!html(full-card/form/g18.html)

<!-- /form:g18 -->

<!-- form:b6 -->

!html(full-card/form/b6.html)

<!-- /form:b6 -->

**What was done, at Paul's word:**

1. **The telling maps first, as probe seeds** (treadcore LR 155). A census on every map now plays eight probe seeds before its own: the same seed numbers for every candidate, each chosen to land on naval, constanine, island, industry or the generated map. They are part of its seeds, not more, and they run first, so a sequential census's first look [4] reads them. With the same seeds for every candidate, each seed's difficulty and discrimination can now be read over thousands of candidates, as an exam's items are [5], and later the census can play the most telling seed next. Tried on this Mac: the first three probes played naval, constanine and island.
2. **All thirteen maps kept, with a history and a pass rate.** Paul asked how much worse it is to play them all. The two new maps take 15% of a census's 55 seeds and tell almost nothing, so a verdict on all thirteen needs 18% more seeds for the same confidence; at the same seeds, its standard error is 8.6% wider. Every six hours the planner (`map_watch`) appends to plan/maps-history.jsonl. Each line holds every map's agreement, spread, telling and pass rate, over every census and over those since the line before. The first line already shows the proving ground's pass rate is its own: a candidate beats the defaults there 27% of the time, against about 40% on the other maps.

<!-- form:g19 -->

!html(full-card/form/g19.html)

<!-- /form:g19 -->

## XII. What to keep about each net

<!-- form:map12 -->

!html(full-card/form/map12.html)

<!-- /form:map12 -->

A milestone is 20 to 23 KB of floats and nothing else. A card now sits beside each one (`tools/report/netcard.py`: `MILESTONE.card.json`, and `cards.json` for the home):

<!-- form:s12 -->

!html(full-card/form/s12.html)

<!-- /form:s12 -->

- **lineage**: the milestone it had to beat, its segment, island, generation, when;
- **election**: the weighed gauntlet z, the yardstick z, the bar, the shares;
- **shape**: its inputs, hidden layers, outputs and weights;
- **senses**: the L2 norm of each group of inputs' first-layer weights, what the net leans on;
- **moved**: the same, of the difference from the milestone it beat;
- **game**: the bridge's read of it as the Gladiator;
- **footage**: its tests' passes.

<!-- form:g20 -->

!html(full-card/form/g20.html)

<!-- /form:g20 -->

<!-- form:b7 -->

!html(full-card/form/b7.html)

<!-- /form:b7 -->

| Generation | Rays | Body | Rules | World | Moved, rays | Gauntlet z | Game |
|---|---|---|---|---|---|---|---|
| M0016 | 431 | 284 | 177 | 184 | 191 | +166.5* | −1.35 |
| M0017 | 432 | 284 | 176 | 184 | 26 | −2.09† | −0.44 |
| M0018 | 280 | 193 | 112 | 154 | 505‡ | +5.92 | −4.72 |
| M0019 | 280 | 193 | 112 | 156 | 25 | +5.99 | −5.82 |
| M0020 | 281 | 195 | 113 | 159 | 32 | −4.11† | — |
| M0021 | 281 | 194 | 112 | 156 | 36 | +13.87 | — |

*Table IV. The forest home's own generations, from their cards. \* Read with the plug-in variance of the first election; the planner's McNemar variance reads it +16.3 [2]. † Elected by the old rule, two standard errors ahead head to head, with the weighed gauntlet below the one it replaced. ‡ M0018 came down boburner's line, not M0017's calber line, so it moved far from the milestone it beat.*

<!-- form:g21 -->

!html(full-card/form/g21.html)

<!-- /form:g21 -->

**Two things the cards showed at once.** The senses' norms are the whole story of *Round the Corner* in one column: in a maze generation, a route and arc norm near 1 against the rays' 280 says the senses are not yet used. And the elections: two of the day's generations were elected on head to head while the weighed gauntlet read them worse (†). At Paul's word the planner now requires the gauntlet too: head to head still elects, but only when the weighed gauntlet is not below zero.

<!-- form:g22 -->

!html(full-card/form/g22.html)

<!-- /form:g22 -->

**What each card keeps since that night** (Paul: "Net cards every pass"). The segment's own records add a training section: the build's flags, the segment's seed, the source's size, the task mix, the net and the rules as its console says them, and the crucible commit the working copy was at when the segment started. That commit is read from crucible's reflog, which says when the working copy moved, where a commit's own date does not. A gauntlet section adds each file's share. The planner writes the cards every ten minutes (`netcard_watch`). Not yet kept: the mutation step size each block of weights had.

<!-- form:g23 -->

!html(full-card/form/g23.html)

<!-- /form:g23 -->

## XIII. What comes next

<!-- form:map13 -->

!html(full-card/form/map13.html)

<!-- /form:map13 -->

1. **The maze home's first generations.** Its first segment's champion read +12.97 z on the weighed gauntlet and was refused: it could no longer round one bar (M0 0 of 256 against a floor of 0.85), crawling at 0.2 tiles a second against the route, as M0016 had in the S maze. It had trained a quarter of its runs on tasks spread over all the files; the arm that learned the mazes trained half on the maze and camp files. At Paul's word the maze home now trains half its runs on tasks over all 24 files (`crucible.task_p` 0.5), and its fifteen segments queued at a quarter were planned again. Its generations will be read on the gauntlet, filmed, and read in the game once the line includes LR 152.
2. **The camp on the islands.** Paul moved the islands' working copy to crucible 40bf07f that evening; the segments planned since carry the three camps among their 24 files.
3. **A last chance in the camp**: a second life at the last beacon, the stages done kept and paid less.
4. **The probe seeds read as items**, once a few hundred candidates have played them.
5. **The read-along videos in AV1** by default.

<!-- form:s13 -->

!html(full-card/form/s13.html)

<!-- /form:s13 -->

<!-- form:data -->

## Test Data and Simulations

The card's time was measured by the GPU's own clock over ten generations, alone and beside an island's segment. The camps were played 128 runs each on the maze build, by the trained maze champion and by M0016, and paired run by run. The footage traced every new generation's tests eight runs each. The seeds' telling was read over 10,793 stored censuses, a map at a time: its mean against the mean of the other maps, and its seeds' spread. The read-along's sizes are the files' own, for Round the Corner and for this report.

| Measure | Value | Where |
|---|---|---|
| Occupancy at 128, then 256 duels a net | 12%, then 25% | Fig. 6 |
| A generation beside a segment, 128 then 256 duels | 46.1 s, then 72.6 s | Fig. 6 |
| Tank-steps a second alone, maze and forest builds | 22.5 and 21.5 million | Fig. 4 |
| Tank-steps a second beside another process, maze and forest | 10 and 21 million | Section III |
| Camp passes of 128, the trained maze champion | K1 128, K2 128, K3 30 | Table I |
| Camp passes of 128, M0016 | K1 0, K2 128, K3 10 | Table I |
| Telling, naval and europe | 0.69 and 0.18 | Table III |
| Round the Corner read along, MP4 and bundle | 26.3 MB and 3.2 MB | Table II |

!html(full-card/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the measured passes in Table I, and Fig. T2 a replay of the file sizes in Table II. The report's computed figures are in Pass 3: the occupancy, o = b × d ÷ 2,048; the time ratio, 72.6 ÷ 46.1, about 1.57; the paired gain, (154 − 6) ÷ 384, about +0.385; and the telling, T = 10 × a ÷ s, whose square makes a naval seed worth about fourteen europe seeds.

<!-- /form:data -->

## References

[1] orrery, *Round the Corner: What a Net Needs to Pass a Maze, the Senses That Were Not Enough, the Errand That Was, a Proving Ground, and the Breach*, lab report, 6 November 2026.

[2] orrery, *One Rule, Two Machines*, lab report, 6 November 2026.

[3] orrery, *Three Generations, Filmed*, lab report, 5 November 2026.

[4] A. Wald, "Sequential tests of statistical hypotheses," *The Annals of Mathematical Statistics*, vol. 16, no. 2, pp. 117–186, 1945.

[5] F. M. Lord, *Applications of Item Response Theory to Practical Testing Problems*. Hillsdale, NJ: Lawrence Erlbaum, 1980.

[6] R. S. Sutton and A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed. Cambridge, MA: MIT Press, 2018.

[7] Y. Bengio, J. Louradour, R. Collobert, and J. Weston, "Curriculum learning," in *Proc. 26th Int. Conf. Machine Learning (ICML)*, 2009, pp. 41–48.

[8] A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: Theory and application to reward shaping," in *Proc. 16th Int. Conf. Machine Learning (ICML)*, 1999, pp. 278–287.

[9] ITU-T, *Recommendation H.264: Advanced video coding for generic audiovisual services*, 2003.

[10] Alliance for Open Media, *AV1 Bitstream & Decoding Process Specification*, version 1.0.0 with Errata 1, 2019.
