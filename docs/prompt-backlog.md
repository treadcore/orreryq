# Prompt backlog

Paul, 3 December 2026: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."

The work still to do, in order, each written as a prompt a session can take up cold. An item is removed when it is done, and the commit that removes it says what was done. The last item is always the lab report.

Where things are: orrery `tools/report/gen_trial.py`, `tools/report/trial/`, `docs/one-net-plan.md`; treadcore main (crucible-pac merged 3 December, 868bb6d; the worktree removed: start a fresh `git worktree add` for the next change). Never edit `~/code/treadcore` in place: it holds the live queue, and its `crucible/` is shipped to the GPU islands.

## Now

The empty gun's fourth stage is done (*Ready before the Fight*, `docs/ready-lab-report.md`, 3 December). Next in line is item 2.

## Next

1. **The route's cost** (*Ready before the Fight*, Section VIII; Paul's word first). `CLEARANCE` triples a GPU generation's play (30.9 s before crucible-pac, 90.8 s with it, 118.9 s with NEAR, on calber, the islands' own run), so the islands have trained at about a quarter of their rate since 11:40 on 3 December. Make it cheaper behind a switch: the hull's route again only when the tank has moved to another cell or reached its waypoint, NEAR's bend only when the waypoint changes. Then read the gauntlet A/B against main, the pac-maze's seconds on walls (7.7 of 120 with CLEARANCE), and the play time with `speed_bench`'s method: one generation of the islands' own run from `island.state`.
2. **A selector for corners that measures the nets.** N4 (tools/report/trial/, seven lanes, six U-turns) laps every generation that moves in 72.5 to 73 s: navigating, the nets keep their gates shut and the rules drive, so it measures the route. A selector of nets needs nets that steer: a NEAR home trained with the whiskers and the bend, then N4 with its time set from the best lap.
3. **U2, the rest.** Done on treadcore-pac: crucible's 55 world senses from treadcore's Observation and map (onenet_senses.rs), the maze's nine with the route, arcs, memory and errand (onenet_route.rs), the rules, and OneNetBrain (onenet_brain.rs), 16 tests. Still to do: fixtures from treadcore-sim against crucible's own senses on the same arenas (to 1e-5); and a champion that fights in the game: M0020, M0054 and M0083 play 120 s against the rule bot but go no further than 10 tiles and fire nothing (read the turn from steering to treadcore's Moves: a near waypoint passed between route updates; a turn on the spot too short to turn).
4. **U3, the rules' parity.** A scripted tank's path in crucible and in treadcore-sim on every gauntlet file, within 0.1 tile over 60 s; where they part (crucible halves speed at every wall contact), treadcore's rule decides.
5. **U4, the rest.** Done: crucible reads a TCNET2 champion (its header's shape), and M0083 as TCNET2 plays all 24 gauntlet files exactly as the bare file does (calber, 3 December); onenet.rs writes one (`onenet_convert`). Still to do: crucible WRITES TCNET2 for its champions and milestones (a flag, the bare file kept for the islands until the planner reads both), and the planner's line keeps TCNET2.
6. **U5, the election.** Both yardsticks as jobs (CPU lanes, CUDA lanes), each candidate a point on the scatter (x the CPU's yardstick z, y the GPU's), the effective front, the pick (degradation on one axis allowed), the families and floors as guard; a Results page that draws the scatter.
7. **U6, one line.** Both trainers start from the one champion; two generations elected from the shared line, one from each trainer.
8. **The reward in the game.** treadcore-sim: a worth ledger (net, gross, city, upgrades), hold income by worth, captures that vest (`vest`, 125 s), a city win rate in the census. A game version; coordinate with the treadcore session's D-phases (D7 settlements, D9 balance).

## Paul's to decide

9. **P1 to P5 into training.** A file in treadcore's `crucible/gauntlet/` is trained on and judged at the planner's next pass, so moving the pac-maze, the pac-mine, the empty gun, the siege and the endless siege there is Paul's word. The NEAR home is live: version brain-2 finished 3 December 16:02 (M0083 the maze home's last generation; 24 of 24 gauntlet files at their floors on all three islands).
9c. **`crate_reach`.** Census r0365 read `crate_reach = 0` against 10 at +2.71 ± 1.73 over 55 seeds, inside the noise: no gain shown from the detour. Paul keeps 10, sets 0, or asks a wider census (the six maps outside the noise on more seeds, or 20 against 10).
9d. **Merge treadcore PR #3, then PR #4.** #3 (documentation only): the crate's owner decided, and the census read, in LR 165, CI-112 and the roadmap. #4 (`crucible-ready`, stacked on #3): crucible's `READY`, home to mend and rearm before a standing pillbox, out of a fight and never from one (*Ready before the Fight*: P3's house 0 to 80 runs of 96, P4 the same 15, P5 32 to 68 pillboxes). Once #4 is on main, `crucible version begin brain-3 pull need=13e1f07` carries it to the islands.
10. **The nightly gauntlet reads g37** (treadcore-33's D3a file) about 07:30 on 4 December: send its share to treadcore-33.

## Last

11. **The lab report.** Everything above as one report in orrery `docs/` (the house's IEEE form, every number from the data), its film per the film directive, published, and the backlog's remaining items carried into its "Still open".
