# Prompt backlog

Paul, 3 December 2026: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."

The work still to do, in order, each written as a prompt a session can take up cold. An item is removed when it is done, and the commit that removes it says what was done. The last item is always the lab report.

Where things are: orrery `tools/report/gen_trial.py`, `tools/report/trial/`, `docs/one-net-plan.md`; treadcore branch `crucible-pac` (worktree `~/code/treadcore-pac`, pushed, not main). Never edit `~/code/treadcore` in place: it holds the live queue, and its `crucible/` is shipped to the GPU islands.

## Now

1. **Prove the switches off.** On a GPU island, crucible-pac built with `R_CLEARANCE=0`, and with `R_CLEARANCE=0 R_NEAR=1`, must give every gauntlet file's result and the K3 trace identical to main's (`pac_check.py`). Report the gauntlet of crucible-pac's default build (CLEARANCE on) beside main's, file by file.
2. **The wall A/B, the last of it.** Done so far: P1's twelve generations pressed on walls 69.0 s of 120 on main (trial 0003), 41.5 s with the hull's test (0004), 3.3 s with the test asked from where the tank stands and a way out of a corner (0006); stages 1.45, 1.71, 1.67. Still to do: A/B #3 (trial 0007) with the best cell in sight instead of the walk down the field; keep whichever is fewer wall-seconds without losing stages; film the one kept at 3x with the sensor projection.
3. **Taking the house.** Read from trial 0006 (walls fixed): every generation that reaches P1's stage 3 comes within 7 to 9 tiles of the house's pillbox, at the gate, and fires once or twice -- at the castle tank inside, which stands between the gate and the pillbox and takes the shells (its armour to 10 or 55) -- the pillbox stays at 60, the learner falls once and rises, and the 120 s end about 45 s into the stage. Next: the errand's order at a guarded pillbox (the guard first, then the pillbox through the gate), a P1 run longer than 120 s (the file's `seconds` caps a trace), or a house whose castle is a style that can be beaten; each behind a switch and proved off as in 1.

## Next

4. **A selector for corners.** A gauntlet file that only a tank that keeps its speed through corners passes (a winding corridor, a tight `seconds`), and the trial's numbers card ranking turning speed: the way to find bots that navigate without slowing at corners.
5. **U2, the rest.** Done on treadcore-pac: crucible's 55 world senses from treadcore's Observation and map (onenet_senses.rs), the maze's nine with the route, arcs, memory and errand (onenet_route.rs), the rules, and OneNetBrain (onenet_brain.rs), 16 tests. Still to do: fixtures from treadcore-sim against crucible's own senses on the same arenas (to 1e-5); and a champion that fights in the game: M0020, M0054 and M0083 play 120 s against the rule bot but go no further than 10 tiles and fire nothing (read the turn from steering to treadcore's Moves: a near waypoint passed between route updates; a turn on the spot too short to turn).
6. **U3, the rules' parity.** A scripted tank's path in crucible and in treadcore-sim on every gauntlet file, within 0.1 tile over 60 s; where they part (crucible halves speed at every wall contact), treadcore's rule decides.
7. **U4, TCNET2 everywhere.** crucible reads and writes `TCNET2`; the current champions converted; each plays its own gauntlet and census to the seed.
8. **U5, the election.** Both yardsticks as jobs (CPU lanes, CUDA lanes), each candidate a point on the scatter (x the CPU's yardstick z, y the GPU's), the effective front, the pick (degradation on one axis allowed), the families and floors as guard; a Results page that draws the scatter.
9. **U6, one line.** Both trainers start from the one champion; two generations elected from the shared line, one from each trainer.
10. **The reward in the game.** treadcore-sim: a worth ledger (net, gross, city, upgrades), hold income by worth, captures that vest (`vest`, 125 s), a city win rate in the census. A game version; coordinate with the treadcore session's D-phases (D7 settlements, D9 balance).

## Paul's to decide

11. **Merge crucible-pac to main**, after 1 and 2. From then the islands build CLEARANCE, and P1 to P3 can join training (`crucible/gauntlet/`). A NEAR home needs its own start (NIN 74).
12. **The nightly gauntlet reads g37** (treadcore-33's D3a file) about 07:30 on 4 December: send its share to treadcore-33.

## Last

13. **The lab report.** Everything above as one report in orrery `docs/` (the house's IEEE form, every number from the data), its film per the film directive, published, and the backlog's remaining items carried into its "Still open".
