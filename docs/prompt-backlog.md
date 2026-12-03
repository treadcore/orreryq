# Prompt backlog

Paul, 3 December 2026: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."

The work still to do, in order, each written as a prompt a session can take up cold. An item is removed when it is done, and the commit that removes it says what was done. The last item is always the lab report.

Where things are: orrery `tools/report/gen_trial.py`, `tools/report/trial/`, `docs/one-net-plan.md`; treadcore branch `crucible-pac` (worktree `~/code/treadcore-pac`, pushed, not main). Never edit `~/code/treadcore` in place: it holds the live queue, and its `crucible/` is shipped to the GPU islands.

## Now

1. **The wall A/B, the last of it.** Proved first (whitewolf, 3 December): crucible-pac with CLEARANCE off, and with it off and NEAR on (71 inputs, 48,816 bytes of shared memory), is main to the bit on every gauntlet file and the K3 trace. On P1 the generations pressed on walls 69.0 s of 120 on main (trial 0003), 41.5 s with the hull's test (0004), 3.3 s with the test from where the tank stands and a way out (0006), 2.2 s with the best cell in sight alone but slower through turns (0007). BUT THE GAUNTLET REGRESSED: F2 (round the trees) 1.00 to 0.00, M0 1.00 to 0.75, and with the best cell and the way out M1, M2, N2 to nearly 0 (a passage only as wide as the tank keeps no margin; trees were no obstacle to the hull's test). Mended in the branch, not yet committed: two tiers (the margin, then the hull alone), the way out only for a hull overlapping a wall, the old route as the last fallback, a grove's core no way, and within the gun's reach the old line of no width to the goal. Still to do: the 24-file gauntlet A/B on whitewolf (main against the branch, 64 runs) must hold every file to main's share within its noise; P1's walls A/B with the same source (A/B #4 is trial 0008, run before the tiers); then commit the branch and film the route kept.
2. **Taking the house.** Read from trial 0006 (walls fixed): every generation that reaches P1's stage 3 comes within 7 to 9 tiles of the house's pillbox, at the gate, and fires once or twice -- at the castle tank inside, which stands between the gate and the pillbox and takes the shells (its armour to 10 or 55) -- the pillbox stays at 60, the learner falls once and rises, and the 120 s end about 45 s into the stage. Next: the errand's order at a guarded pillbox (the guard first, then the pillbox through the gate), a P1 run longer than 120 s (the file's `seconds` caps a trace), or a house whose castle is a style that can be beaten; each behind a switch and proved off as in 1.

## Next

3. **A selector for corners.** A gauntlet file that only a tank that keeps its speed through corners passes (a winding corridor, a tight `seconds`), and the trial's numbers card ranking turning speed: the way to find bots that navigate without slowing at corners.
4. **U2, the rest.** Done on treadcore-pac: crucible's 55 world senses from treadcore's Observation and map (onenet_senses.rs), the maze's nine with the route, arcs, memory and errand (onenet_route.rs), the rules, and OneNetBrain (onenet_brain.rs), 16 tests. Still to do: fixtures from treadcore-sim against crucible's own senses on the same arenas (to 1e-5); and a champion that fights in the game: M0020, M0054 and M0083 play 120 s against the rule bot but go no further than 10 tiles and fire nothing (read the turn from steering to treadcore's Moves: a near waypoint passed between route updates; a turn on the spot too short to turn).
5. **U3, the rules' parity.** A scripted tank's path in crucible and in treadcore-sim on every gauntlet file, within 0.1 tile over 60 s; where they part (crucible halves speed at every wall contact), treadcore's rule decides.
6. **U4, the rest.** Done: crucible reads a TCNET2 champion (its header's shape), and M0083 as TCNET2 plays all 24 gauntlet files exactly as the bare file does (calber, 3 December); onenet.rs writes one (`onenet_convert`). Still to do: crucible WRITES TCNET2 for its champions and milestones (a flag, the bare file kept for the islands until the planner reads both), and the planner's line keeps TCNET2.
7. **U5, the election.** Both yardsticks as jobs (CPU lanes, CUDA lanes), each candidate a point on the scatter (x the CPU's yardstick z, y the GPU's), the effective front, the pick (degradation on one axis allowed), the families and floors as guard; a Results page that draws the scatter.
8. **U6, one line.** Both trainers start from the one champion; two generations elected from the shared line, one from each trainer.
9. **The reward in the game.** treadcore-sim: a worth ledger (net, gross, city, upgrades), hold income by worth, captures that vest (`vest`, 125 s), a city win rate in the census. A game version; coordinate with the treadcore session's D-phases (D7 settlements, D9 balance).

## Paul's to decide

10. **Merge crucible-pac to main**, after 1 (and the route's A/B holding every file). From then the islands build CLEARANCE, and P1 to P3 can join training (`crucible/gauntlet/`). A NEAR home needs its own start (NIN 74).
11. **The nightly gauntlet reads g37** (treadcore-33's D3a file) about 07:30 on 4 December: send its share to treadcore-33.

## Last

12. **The lab report.** Everything above as one report in orrery `docs/` (the house's IEEE form, every number from the data), its film per the film directive, published, and the backlog's remaining items carried into its "Still open".
