# Halfway to One Net: the Generations Timed, the Walls Mended, and a GPU Champion at Treadcore's Wheel

*Paul Richeson · Lab Report — IEEE Format · 3 December 2026 · a report at the half*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

**Since this report was first published:** the route holds every gauntlet file against main, and the branch is merged to treadcore main (868bb6d) with the brain's version 2 declared (Section IX).

Companions: orrery `tools/report/gen_trial.py` (the trials and their films), `tools/report/trial/` (P1 to P3, N4), `tools/report/one_net_mid.py` (this report's numbers and figures, from the trials' traces), `docs/one-net-plan.md` (the plan), `docs/prompt-backlog.md` (what is left, as prompts); treadcore main 868bb6d (crucible's economy, its route and senses, and `treadcore-brain`'s `onenet*.rs`, merged from the branch `crucible-pac`), and `documentation/SPEC-BRAIN-2.md`. The data: `docs/one-net-mid/data.json`, read at 14:30 on 3 December.

## Abstract

Since this morning the work has gone from a request for a film to a plan to make treadcore's brain and crucible's one net. **The film came first.** `gen_trial.py` plays twelve generations of the GPU's maze home on the same map from the same start at once, old ones blue, new ones red, a new one green where it beats every old one, with the followed net's senses and decisions beside the map. Pass and fail no longer tell them apart: since M0024 nearly every generation passes every footage test 8 of 8. A 30-second timed trial does, and so does the yardstick head to head, counted in seconds to the win once every generation wins all sixteen. **Then the maze that pays.** Three Pac-Man maps, and the game's economy in crucible's files: depots that rearm, ore that is mined and hauled, pellets, a pillbox raised by deliveries, and a capture that vests so holding pays at least what trading would. On the pac-mine the generations fetch the refugees, bring them home, mine eight ore and raise their pillbox; none takes the house, whose guard takes every shell. **The films showed the walls.** The best generations spent 44 to 66 seconds of 120 pressed on them, and it was the rules' route steering, with the net's gate shut 93 to 98% of the time. The route now asks for the whole hull's room, and pressed time fell from 69.0 seconds a run to 3.3 (Fig. 1). The full gauntlet then caught the first versions breaking the narrow mazes and the trees; mended, the route now holds every one of the 24 files to main's share. **One net.** The same weights give the same answers on the GPU and the CPU to 2.83 × 10⁻⁷; crucible reads the shared weights file; crucible's senses, route and rules run on treadcore's map in Rust, so a GPU champion now drives a treadcore tank, though it does not yet fight. Section VII is the road from here.

*Index Terms*: neuroevolution, hybrid control, parity testing, motion planning, configuration space, reward shaping, generational comparison.

## I. What was asked

In the order Paul said it: "create a video sequence. of the different generations going through the gauntlets ... old generations are blue, and new generations are red. And good new generations are Green ... a 30 second timed trial ... something more consistent to compare against, a big reason we had the yardstick." "can you add something like a pacman map ... captuing points and refugees. All of these things part of the reward system." "a reward for holding a pillbox ... a single base exchanged and not defended would result in an unreasonable high score." "Can I see a montage of pacman in specific ... pellets to collect, perhaps resources to mine ... the tank starts with zero ammo." "we are still getting stuck on walls ... improve the nearest radius turning accuracy. Add more sensors ... navigate without slowing down at corners." "update orrery visualization of the nets." "consolidate the features between treadcore and the crucibles net ... one weights for both, they both update ... we still pick from the effective on the yardstick." "impliment. a coherent, use your best practices." "write to a backlog of prompt." And now: "write a lab report. about a mid report progress."

## II. The generations, timed

**Pass and fail had stopped measuring.** The footage archive films every generation of the maze home on twelve tests, eight runs each. From M0024 on, nearly every generation passes all 96: a test that everyone passes says nothing about which is better.

**A trial on the clock.** `gen_trial.py trace` sends the chosen generations to a GPU island, builds crucible there with the home's flags, and plays each map for every generation from the same seed, so run *k* is the same start for all. The film lays them over one map: six old generations spread from M0020 to M0077 in blue, the six newest in red, and green for a new one whose mean on that map beat every old one's. The followed generation's net runs down the left: its senses round the hull (Section V), the two layers of 48, its decisions over the last 8 seconds; a board counts each generation's stages and the second it finished; a clock runs down from 30.

**The yardstick, as a fixed opponent.** crucible's own trace duels draw each opponent at random, so the trial builds a copy of crucible with one flag more, `--trace-yardstick`, and every duel meets the same scripted tank from the same start. Since M0043 every generation wins all sixteen, so the count is a tie; the seconds a win takes break it. treadcore's checkout, which the planner ships to the islands, is never written: the patch goes on a copy.

| 30 s trial (trial 0002) | What told the generations apart |
|---|---|
| P1, the pac-maze | most reach the refugees in time; five of the six new ones faster than any old |
| M3, the @ maze | only M0080 beats every old one (8 of 8, about 25 s) |
| B1, the walled base | no new generation breaks in within 30 s; the old M0043 does, 8 of 8 |
| K3, the unravelling | the newest, M0083, has slipped to 2 of 8 |
| The yardstick | all win 16 of 16 from M0043 on; M0082 is fastest, 11.2 s a win |

*Table I. The first trial film (output/treadcore-trial-0002.mp4, 170 s).*

![The pac-mine at 3x: twelve generations on one map, pellets and ore drawn, the followed net's senses on the left](one-net-mid/still-pac-mine.png)

*Fig. A. The pac-mine (trial 0005), 84 seconds in. The board shows most generations three stages in: refugees, home, eight ore delivered. Its DOTS and GUN columns count pellets eaten and shells in the gun.*

## III. The maze that pays, and the game's economy in crucible

**Three maps, written within crucible's limits** (12 walls, 4 stages, 4 pillboxes, two tanks), kept in orrery's `tools/report/trial/` and not in training. **P1, the pac-maze**: a ghost house with a capture point and a guarding tank, two routes, a tower on each, the refugees in a pocket; the stages fetch them, bring them home, take the house, take a last tower that rises. **P2, the pac-mine**: P1's maze with 31 pellets on the outer roads, a home depot, two ore deposits, and a stage to deliver 8 ore whose last unit raises the learner's own pillbox (the "rapid expansion"). **P3, the empty gun**: P2 with no shells at the start, beside the depot; the first stage is to arm.

**The economy, by treadcore's numbers**, added to crucible on the branch, each absent from a file that does not name it:

| In a file | What it does | treadcore's rule it follows |
|---|---|---|
| `[[tank]] shells = N` | the gun's load at the start | TANK_SHELLS 24 |
| `[[depot]]` | rearms a shell a second, mends 4 armour a half second within 2 tiles; smelts ore within 3 | DEPOT_RADIUS, RESUPPLY_EVERY, REPAIR_PER_TICK, SMELTER_RANGE |
| `[[ore]]` | 6 s stood on it for 4 ore, 8 carried at most | ORE_TICKS, ORE_HARVEST, PILLBOY_ORE_MAX |
| `[[pellets]]` | a row of dots, each paid once | (the arcade's) |
| `expand = N` | every N ore delivered raises the learner's next dormant pillbox | |
| `hold_pays`, `vest = S` | own pillboxes pay the game's hold; a capture pays only after S seconds held, once a run | SCORE_HOLD 2 a 10 s, SCORE_CAPTURE 25 |
| `goal = "deliver"`, `"arm"` | stages the route steers to: the deposits and home, or the depot | |

*Table II. The economy in crucible's files.*

**Why vest.** Today a capture pays 25 and a held structure 2 every ten seconds: a base must be held 125 seconds to earn one capture, so in a 900-second game a base traded every 30 seconds pays each side about 465 and one defended all game about 205. With `vest = 125` (the even point) a capture pays nothing until it has been held that long, so holding pays at least what trading would.

**The house is not taken.** In every run that reaches it, the learner comes within 7 to 9 tiles, at the gate, and fires once or twice at the castle tank inside, which stands between the gate and the pillbox and takes the shells (its armour to 10 or 55); the pillbox stays whole, the learner falls once and rises, and the stage's 45 seconds run out.

## IV. The walls

**What held them.** At the top of the east bar, M0080 sat 170 steps with its three arcs at zero. The rules steered: the gate was shut 93 to 98% of the time for the best generations. crucible's route chose its waypoint as the goal whenever a line *of no width* reached it, and else the next two-tile cell downhill; both graze a corner that a hull of radius 1 cannot pass, and every grazing step halves the tank's speed.

**The mend, in steps** (crucible with `CLEARANCE`, and the same in Rust):
1. The hull's test: a waypoint is one the whole hull reaches straight, a tank's radius from every wall and pillar, and a margin more past the first tiles.
2. Asked from where the tank stands: a tank already pressed is asked only that its room grow, so a way that leaves the wall passes and one that grazes along it does not; and, overlapping a wall, two tiles straight out.
3. The smooth line first (the farthest cell down the field the hull reaches), the best cell in sight only when none is.

!html(one-net-mid/fig-walls.html)

*Fig. 1. The pac-maze, twelve generations, eight runs of 120 s each: seconds pressed on a wall, main against the route that asks from where the tank stands. Every generation but the weakest is under 3 s. Hover a row.*

| Trial | Route | Pressed on walls, s a run | Stages | Speed through turns, tiles/s |
|---|---|---|---|---|
| 0003 | main | 69.0 | 1.45 | 0.77 |
| 0004 | the hull's test | 41.5 | 1.71 | |
| 0006 | + from where it stands, a way out | 3.3 | 1.67 | 1.59 |
| 0007 | the best cell alone | 2.2 | 1.70 | 0.91 |
| 0009 | the latest: two tiers, the trees, the near goal | 7.7 | 1.67 | 2.34 |

*Table III. The walls, means over the twelve generations. The best cell alone was slower through turns, so the smooth line comes first; the latest route trades a few seconds on walls for the fastest turns of any.*

**The gauntlet caught what the pac-maze hid.** The pac-maze's corridors are wide. Run against main on all 24 gauntlet files, the first version broke F2, round the trees (1.00 to 0.00: the hull's test ignored the groves, so the route went straight through them), and M0 (1.00 to 0.75: near a pillbox the rule had been to shoot once a thin line reached it, and the tank kept driving instead). The version with the best cell and a way out broke the narrow mazes: M1, M2 and N2 to nearly nothing, because a passage only as wide as the tank keeps no margin, and the route turned away from every gap. Mended on the branch in two passes. The two tiers (the margin, then the hull alone), the way out only for a hull that overlaps a wall, and the old route exactly as the last fallback, run against main on all 24 files at 64 runs each (calber): **22 files identical to main, the narrow mazes all restored; only the trees still worse** (F2 1.00 to 0.00, F3 0.31 to 0.03). The second pass makes a grove's core no way and keeps the old line of no width near the goal. **Against main on all 24 files (whitewolf, 64 runs each) it holds every one**: 23 exactly, and F3, the lurker in the trees, 0.31 on main and 0.42 here, within the noise; the mean share 0.840 on main, 0.844 on the branch. The route is ready for main.

**Proved, first: the switches off.** crucible on the branch with `CLEARANCE` off, and with it off and `NEAR` on, gives every gauntlet file and the K3 trace bit for bit what main gives (whitewolf).

## V. The senses round the hull

**The sensor projection.** A crucible net's inputs were drawn as a grid, eleven a row, which says nothing of direction. They are now laid round the hull as the tank has them: the twelve rays every 30 degrees from its heading, each drawn to the free distance it reads, the enemy and a pillbox where they stand on it; the route's waypoint as an arrow; the three arcs ahead; NEAR's whiskers and bend. The trial film turns it to the map, so a ray lines up with the wall beside it; Orrery's Mind player draws it heading up, and now reads the net's shape from the data (64 > 48 > 48 > 6, not the fixed 55 > 48 > 48 > 4) and names all six outputs.

![The sensor projection at the pac-maze's east bar: the route arrow into the wall, the arcs at nothing](one-net-mid/still-projection.png)

*Fig. B. M0081 pressed on the east bar's corner on main (trial 0003): the white route arrow points into the wall, the cyan arcs are nil, the rays show the wall close on two sides. The stuck state is visible in the net's own senses.*

![Orrery's Mind player with the projection](one-net-mid/still-mind.png)

*Fig. C. Orrery's Results, Montage: the Mind player with the senses round the hull, its shape read from the data.*

**NEAR, the closest radius.** Seven senses after the maze's: five whiskers over the front half (left, ahead-left, ahead, ahead-right, right; treadcore's tank has no reverse), each the share of 4 tiles the hull could go, and the route's next bend, its turn and distance, so a net can lay its line for a corner before it is on it. Seven and not ten: crucible keeps two nets in a block's 48 KB of shared memory, and at 48 hidden units 74 inputs came to 49,968 bytes; 71 is the most that fit (48,816). An old net loads widened, the new senses at zero, and plays as it did; a home must train with them for them to matter.

## VI. One net, two targets

**The plan** (`docs/one-net-plan.md`): one spec of senses and actions, two targets (Rust on the CPU, CUDA on the GPU), one weights file, both trainers on one line, and the election from the scatter of the two yardsticks: each candidate a point, x its yardstick on the CPU and y on the GPU, chosen from the effective front, a step that loses on one axis allowed (Paul: "we allow degration, we still pick from the effective on the yardstick").

| Phase | State | The result |
|---|---|---|
| U0 the spec | written | `net-spec.toml`: both nets as they stand and the union, 186 inputs; recorded that a net that size fits the GPU only with one net in shared memory |
| U1 the forward pass | **proved** | crucible's `think` on boburner's GTX 1070 Ti and `onenet.rs` on the Mac agree to 2.83 × 10⁻⁷ at worst over 1,000 inputs (the bar was 10⁻⁵) |
| U2 the senses in Rust | built, 16 tests | crucible's 55 world senses from treadcore's Observation and map (an exact walk of the tile grid), the maze's nine (route, arcs, memory), the rules and their errand, and `OneNetBrain` |
| U3 the rules' parity | next | |
| U4 one weights file | half | crucible reads `TCNET2`; M0083 as `TCNET2` plays all 24 files exactly as its bare file |
| U5 the election | next | |
| U6 one line | next | |

*Table IV. The plan's phases.*

**A GPU champion at treadcore's wheel.** With U1 and U2, M0020, M0054 and M0083 each play two minutes of a treadcore game against its rule bot: 1,200 moves, no crash. They do not yet fight: none goes more than 10 tiles from its start or fires. The two games turn the same way (a test holds it), so the fault is in how crucible's continuous steering becomes treadcore's point-to-point Moves: a near waypoint passed between route updates, a turn on the spot laid too short to turn.

## VII. The road from here

!html(one-net-mid/fig-roadmap.html)

*Fig. 2. The work, in four columns. Each item of Next is a prompt in `docs/prompt-backlog.md`, removed when it is done; the last is the lab report at the end.*

In order: film the route, which now holds every gauntlet file; teach the house to be taken (the guard first, then the pillbox through the gate); a selector of nets for corners, which needs nets that steer (N4 now measures the route: every generation laps in 72.5 s); make the champion fight in the game and hold its senses to crucible's on the same arenas; the rules' parity, crucible writing the shared file, the election from the scatter, one line; and in the game itself, the worth ledger, vesting and a city's own win rate.

## VIII. What went wrong, and was caught

- **The pac-maze hid a regression the gauntlet found** (Section IV). Every change to the route is now run against main on all 24 files before it is kept.
- **The shells were read from the wrong input.** The film's GUN column read input 18, which is a ray; the shells are the world block's 19th, input 53 of a hybrid's 64. Fixed before anything was filmed with it.
- **A ray along a tile's edge read nothing.** In the Rust grid walk, 0 × ∞ is NaN, and a tank on a tile's edge saw no enemy; a ray through a corner drifted into a wall. The tests found both.
- **The best cell alone cost speed through turns** (0.91 tiles a second against 1.59), so it comes second.
- **N4 measures the route, not the nets.** Its first, wide version: every generation that moved lapped in 40 to 41 s. Rebuilt with seven lanes about 6 tiles wide and six U-turns: every one laps in 72.5 to 73 s, at 3.7 to 3.9 tiles a second through the turns. Navigating, the nets keep their gates shut, so the rules drive and the generations drive alike; N4 is a good test of the route, and a selector of nets for corners needs nets that steer (NEAR's senses, trained).

## IX. Paul's to decide

1. ~~**Merge `crucible-pac` to main.**~~ **Done, 3 December** (Paul: "yes. merge unifity"): treadcore main is 868bb6d, a fast-forward; the Mac's checkout followed, so the islands build the new route from their next segment. With it, **the brain's version 2 is declared** (treadcore `documentation/SPEC-BRAIN-2.md`: one spec, one weights file, two targets held equal by parity tests, one election), and crucible's README and the changelog say what came in. The side folder `treadcore-pac` (a worktree of the same repository, kept apart because `~/code/treadcore` holds the live queue and ships crucible to the islands) is removed. P1 to P3 joining training is the next question.
2. **A NEAR home**: the 71-input senses matter only to a net that trains with them.
3. **The reward in the game** (the worth ledger, vesting, a city's win rate) changes treadcore's rules and its game version; the treadcore session's D-phases are the natural home.

## References

[1] orrery, *Read for Another Session*, lab report, 2 and 3 December 2026.

[2] orrery, commits b459b51 (gen_trial, P1 to P3, the projection, the plan), 6720afe (the backlog), 61281dc (the Mind player), e5b4a66 (N4), 3 December 2026.

[3] treadcore, branch `crucible-pac`: 36b3083 (the economy, vest, CLEARANCE, NEAR, U1), 2977e91 (U0), e3edcbe (U2a), 6c6e525 (the rules and the brain), ee6b783 (U2b), 80ef050 (the route's corners and narrow ways, TCNET2), 3 December 2026.

[4] T. Lozano-Pérez, "Spatial planning: a configuration space approach," *IEEE Transactions on Computers*, vol. C-32, no. 2, pp. 108–120, 1983.

[5] J. Amanatides and A. Woo, "A fast voxel traversal algorithm for ray tracing," *Eurographics '87*, pp. 3–10, 1987.

[6] A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: theory and application to reward shaping," *Proc. ICML*, pp. 278–287, 1999.
