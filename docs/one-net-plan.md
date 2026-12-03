# One Net, Two Targets: a Plan for Treadcore's Brain and Crucible's to Share Their Weights

*Paul Richeson · Plan, no code yet · 3 December 2026*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

## The request

Paul, 3 December, after watching the generations stick on the pac-maze's walls: "consolidate the features between treadcore and the crucibles net. we want to unify them, to use the same data. to run in a GPU environemnt or CPU. Can they both be abstracted to two different targets, with common code. Or at least can we maintain pairity. We want to close the feedback cycle of the generations to allow them both to improve, and use the same net. and coefficients." Then, asked how the two would be chosen between: "yes one weights for both, they both update. they both work on, they both make yardstick improvements and are compared vs the scatterplot of effective. we allow degration, we still pick from the effective on the yardstick."

## Where the two stand

| | treadcore's learned tank (`treadcore-brain`, `net.rs`, `senses.rs`) | crucible's net (`crucible/src/crucible.cu`) |
|---|---|---|
| Senses | 160: 8 sectors x 11 channels round the tank, body 12, navigation 6, contacts 18, hints 9, shell 5, air 5, economy 17 | 64 (a NAV hybrid): 12 rays x 2 (obstacle, enemy), 8 scalars, the rules' 3, the world's 20 (12 pillbox rays, the nearest pillbox, the gun), the maze's 9 (route, arcs, memory); 74 with NEAR |
| Net | 160 > 64 > 64 > heads, ReLU | 64 > 48 > 48 > 6, tanh |
| Acts | discrete heads (drive to a sector, fire into a sector, squad, ...), masked, every 0.2 s | continuous turn, speed, fire, a gate over the rules' own answer, two memory cells, every 0.1 s |
| Plays | the whole game, on any CPU, in Rust | a duel or a gauntlet file, treadcore's numbers (`R_*` from rules.rs), on a CUDA card |
| Trained by | imitation (`tools/bc`), then the fleet's search | evolution on the GPU islands, elected on the CUDA gauntlet and the yardstick |

They share treadcore's rules by number, not by code, and nothing by weights. The roads from the GPU to main ("the migrant", Outgrowing, 6 November) shipped nothing, because a crucible champion is a net treadcore cannot run.

## The design: one spec, two targets, one weights file, one election

**One spec.** The senses, the actions and the net's shape are written once, as data: `net-spec.toml` in treadcore, each sense with its name, its block, its range and how it is measured, each action with its head and its meaning. Each target implements the spec (Rust in `treadcore-brain`, CUDA in crucible), and both are checked against it, sense by sense. The zero-dependency rule (no crates; nvcc and rustc only) rules out one source compiled to both, so parity is held by tests, not by a shared file.

**Parity by golden fixtures.** treadcore-sim writes world states (a tank, its foe, walls, pillboxes, the route's goal) and the sense vector and net outputs it computes for each. crucible reads the same fixtures (`--parity FILE`), computes its own, and the two must agree to 1e-5. They run in `cargo test` and in crucible's self-test on every island at build. A sense that differs fails the build.

**One weights file.** `TCNET2`: a header naming the spec's version and the shape, then the weights. Both load it, and both widen an older spec's file with zeros (crucible's `widen`, treadcore's LR 97 rule), so a file never stops playing.

**Two trainers, one line.** The champion's weights are the line. crucible's islands evolve candidates from it on the GPU; treadcore's trainer improves it on CPUs, by imitation and the fleet's search. Every candidate from either is read on **both yardsticks**: crucible's (the fixed scripted tank, duels from fixed starts) and treadcore's (the same scripted opponent in treadcore-sim, on fixed seeds).

**The election: the scatter of effectiveness** (Paul: "compared vs the scatterplot of effective ... we allow degration, we still pick from the effective on the yardstick"). Each candidate is a point: x its yardstick z on the CPU, y its yardstick z on the GPU, both against the champion on the same seeds. The effective front is the candidates no other beats on both. A step may lose on one axis (the degradation allowed), so long as it stands on the front and its sum is the best of the front. That candidate becomes the champion of both, and the next round of both trainers starts from it. The families and the gauntlet floors still guard it, as LR 143 and 158 guard a promotion today.

## Phases

| Phase | Builds | Confirmed when (written before the run) |
|---|---|---|
| **U0** | this plan; `net-spec.toml` written from crucible's 74 (the senses that play the maze) and treadcore's 160 (the senses that play the game), the union with the duplicates named once | Paul's review |
| **U1** | the net's forward pass in both (`think`): one fixture of weights and inputs, both outputs | equal to 1e-5 on 1,000 random inputs |
| **U2** | the senses of the spec in both, block by block, against fixtures from treadcore-sim | every sense equal to 1e-5 on 500 world states from five maps |
| **U3** | the rules crucible keeps, against treadcore-sim on the same scenario: the driver, the gun, pillboxes, walls (crucible halves a tank's speed every step it touches a wall; treadcore's own handling decides), depots, ore | a scripted tank's path within 0.1 tile over 60 s, on every gauntlet file |
| **U4** | `TCNET2` in both; the current champion of each converted (widened) | each plays its own gauntlet and census as before, to the seed |
| **U5** | both yardsticks; the scatter; the election in orrery's planner, and a Results page that draws the scatter, the front and the chosen point | an election that picks a front point over the champion |
| **U6** | both trainers start from the one champion; the old separate lines end | two generations elected from the shared line, one from each trainer |

## What it changes in orrery

The planner gains the shared line (`net_line` in plan/state.json), the two yardstick reads as jobs (CPU lanes and CUDA lanes), and the election. The Results gains the scatter. The trial film (`gen_trial.py`) already reads crucible's nets and draws their senses round the hull; with U2 it can draw treadcore's from the same spec.

## The documentation, unified (3 December)

Paul: "tell all progress to now be adapted to the unified process. consider updating documentation. plan that." Each
document that tells the work, what it must now say, and where it stands; an item is marked done when its words are
in, and the list goes on in `docs/prompt-backlog.md` once only the long ones are left.

| Document | Must say | State |
|---|---|---|
| treadcore `documentation/SPEC-BRAIN-2.md` | the brain's version 2: one spec, one weights file, two targets, one election | done (crucible-pac 868bb6d) |
| treadcore `crucible/README.md` | the economy, the hull's route, NEAR, `--trace-yardstick`, `TCNET2`, `--parity-net` | done (868bb6d) |
| treadcore `CHANGELOG.md` | the merge and the version 2 declaration | done (868bb6d, merged to main 3 December) |
| treadcore `source/treadcore-brain/net-spec.toml` | the spec itself | done (U0) |
| orrery `docs/one-net-plan.md` | this plan, its phases' state | done (this section) |
| orrery *Halfway to One Net* | the state at the half, every done item marked | done, kept current |
| orrery `docs/prompt-backlog.md` | the work left, as prompts | kept current |
| treadcore `documentation/LAB-REPORT-BRAIN.md` | an LR section for version 2 (the brain's own record) | next: with U3 |
| treadcore `documentation/ROADMAP.md` | U3 to U6 as the brain's roadmap beside the D-phases | next |
| orrery `README.md`, the Orreryq guide | the trial films and the one line, where the guide names the GPU's homes | next |
| treadcore-33's deployables plan | D8 (the DEPLOY senses, the Build head) is now a block of the one spec | next: tell treadcore-33 |

## Questions for Paul

1. **The base of the spec.** The union of the two sense sets (about 200) is the safe start; a smaller net learns faster. Recommended: the union in U0, then the effective senses only, as the analysis tabs' "listens to" reading shows what each net uses.
2. **The hybrid everywhere?** crucible's net corrects the rules through a gate (as treadcore's Algorhythm does). Recommended: yes, in both, so a fresh net plays the rules from its first step.
3. **The decision rate.** crucible steps 0.1 s, treadcore's learned tank 0.2 s. Recommended: 0.1 s, the faster.

Until answered, the work goes ahead on the recommendations.
