# Prompt backlog

Paul, 3 December 2026: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."

The work still to do, in order, each written as a prompt a session can take up cold. An item is removed when it is done, and the commit that removes it says what was done. The last item is always the lab report.

Where things are: orrery `tools/report/gen_trial.py`, `tools/report/trial/`, `docs/one-net-plan.md`; treadcore main (crucible-pac merged 3 December, 868bb6d; the worktree removed: start a fresh `git worktree add` for the next change). Never edit `~/code/treadcore` in place: it holds the live queue, and its `crucible/` is shipped to the GPU islands.

## Now

1. **Taking the house.** Read from trial 0006 (walls fixed): every generation that reaches P1's stage 3 comes within 7 to 9 tiles of the house's pillbox, at the gate, and fires once or twice -- at the castle tank inside, which stands between the gate and the pillbox and takes the shells (its armour to 10 or 55) -- the pillbox stays at 60, the learner falls once and rises, and the 120 s end about 45 s into the stage. Next: the errand's order at a guarded pillbox (the guard first, then the pillbox through the gate), a P1 run longer than 120 s (the file's `seconds` caps a trace), or a house whose castle is a style that can be beaten; each behind a switch and proved off as in 1. BEING TRIED (3 December, Paul: "can the tanks have some way to get resources and ammo ... This is solvable"): treadcore branch `crucible-ammo` (worktree ~/code/treadcore-ammo): crates of shells (`[[ammo]]`), `ammo_pay` for each shell gained, `smelt` (delivered ore rearms the depot twice as fast), and GUARD_FIRST (a seen guard within the gun's reach is fought before the pillbox); P3 given crates and the smelter, and P4 the siege written to be taken; its trace (P3, P4, 180 s) and the gauntlet A/B against main are running.

## Next

2. **A selector for corners that measures the nets.** N4 (tools/report/trial/, seven lanes, six U-turns) laps every generation that moves in 72.5 to 73 s: navigating, the nets keep their gates shut and the rules drive, so it measures the route. A selector of nets needs nets that steer: a NEAR home trained with the whiskers and the bend, then N4 with its time set from the best lap.
3. **U2, the rest.** Done on treadcore-pac: crucible's 55 world senses from treadcore's Observation and map (onenet_senses.rs), the maze's nine with the route, arcs, memory and errand (onenet_route.rs), the rules, and OneNetBrain (onenet_brain.rs), 16 tests. Still to do: fixtures from treadcore-sim against crucible's own senses on the same arenas (to 1e-5); and a champion that fights in the game: M0020, M0054 and M0083 play 120 s against the rule bot but go no further than 10 tiles and fire nothing (read the turn from steering to treadcore's Moves: a near waypoint passed between route updates; a turn on the spot too short to turn).
4. **U3, the rules' parity.** A scripted tank's path in crucible and in treadcore-sim on every gauntlet file, within 0.1 tile over 60 s; where they part (crucible halves speed at every wall contact), treadcore's rule decides.
5. **U4, the rest.** Done: crucible reads a TCNET2 champion (its header's shape), and M0083 as TCNET2 plays all 24 gauntlet files exactly as the bare file does (calber, 3 December); onenet.rs writes one (`onenet_convert`). Still to do: crucible WRITES TCNET2 for its champions and milestones (a flag, the bare file kept for the islands until the planner reads both), and the planner's line keeps TCNET2.
6. **U5, the election.** Both yardsticks as jobs (CPU lanes, CUDA lanes), each candidate a point on the scatter (x the CPU's yardstick z, y the GPU's), the effective front, the pick (degradation on one axis allowed), the families and floors as guard; a Results page that draws the scatter.
7. **U6, one line.** Both trainers start from the one champion; two generations elected from the shared line, one from each trainer.
8. **The reward in the game.** treadcore-sim: a worth ledger (net, gross, city, upgrades), hold income by worth, captures that vest (`vest`, 125 s), a city win rate in the census. A game version; coordinate with the treadcore session's D-phases (D7 settlements, D9 balance).

## Paul's to decide

9. **P1 to P3 into training.** crucible-pac is merged (treadcore main 868bb6d); a file in treadcore's `crucible/gauntlet/` is trained on and judged at the planner's next pass, so moving the pac-maze, the pac-mine and the empty gun there is Paul's word. A NEAR home needs its own start (71 inputs).
10. **The nightly gauntlet reads g37** (treadcore-33's D3a file) about 07:30 on 4 December: send its share to treadcore-33.

## Last

11. **The lab report.** Everything above as one report in orrery `docs/` (the house's IEEE form, every number from the data), its film per the film directive, published, and the backlog's remaining items carried into its "Still open".
