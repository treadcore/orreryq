# Prompt backlog

Paul, 3 December 2026: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."

The work still to do, in order, each written as a prompt a session can take up cold. An item is removed when it is done, and the commit that removes it says what was done. The last item is always the lab report.

Where things are: orrery `tools/report/gen_trial.py`, `tools/report/trial/`, `docs/one-net-plan.md`; treadcore main (crucible-pac merged 3 December, 868bb6d; the worktree removed: start a fresh `git worktree add` for the next change). Never edit `~/code/treadcore` in place: it holds the live queue, and its `crucible/` is shipped to the GPU islands.

## Now

*Where the Tank Looks* (`docs/attention-lab-report.md`, 4 December): the newest assessment, the net and its loops measured, attention adapted to the tank's senses, the sense tests, and a world for every tank. Treadcore PRs #3, #4 and #5 merged 4 December 08:30 (4da7125, 1d82591, f45bf75). Next in line is item 1.

## Next

1. **The lock.** *Where the Tank Looks* (4 December), Sections III and XI. M0083 is the anchor and calber's segment 4348 (generation 371,700) the challenger, once Paul says so (Paul's item below). Register both: a hash and the card, and `tools/nets.py` learns the GPU's M00xx milestones beside the CPU's TCNET1 nets. Write the 71 senses (the report's Table III) into treadcore's SPEC-BRAIN-2 as SENSES-71, in a pull request.
2. **E1, the sense census.** On the anchor, on one GPU island between segments (never during one): each of the seven groups, then each input, zeroed, held at its trace mean, and frozen 1 s stale; the 24 gauntlet files and P1 to P5 on the same dice as the anchor, each difference ± se. The weights cannot say what M0083 uses (the report's Section V: their norms are mutation's random walk). Then E2 (values, within Paul's ranges) and E3 (the rays turned by 30°·k, left and right mirrored, the slots shuffled; the prediction is written in the report before the test).
3. **Selection's reliability, then common random numbers.** Score one population twice on two seeds and take the rank correlation of the two scorings: how reliably selection picks today. Then duel k on the same arena and against the same opponent for every member of a generation (today each member has dice of its own and one opponent for all its duels), behind a switch, on by default once the gauntlet reads the same; the rank correlation again.
4. **C7 and T3 in the NEAR home.** Every NEAR candidate beats M0083 head to head (+27 to +33 se) and on the yardstick (+4.35 to +5.66 z) and falls under C7 (0.27–0.45 < 0.88) and T3 (0.73–0.83 < 0.94); 280 elections in a row kept M0083. E1 on a NEAR candidate says which of NEAR's 7 senses cost them.
5. **The route's cost: the rest.** Done in part (treadcore PR #5, LR 167, 3 December: each obstacle asked only along its own stretch of the line; the same answers, a GPU generation 44% faster). Still 90.5 s against 49.6 without `CLEARANCE` on whitewolf: the path's far cells and the cells in sight that do not clear, asked anew each reading. Any further cut must answer as main does (the gauntlet and the pac-maze's traces byte for byte); a kept route was tried and slowed the tanks through turns.
6. **A selector for corners that measures the nets.** N4 (tools/report/trial/, seven lanes, six U-turns) laps every generation that moves in 72.5 to 73 s: navigating, the nets keep their gates shut and the rules drive, so it measures the route. A selector of nets needs nets that steer: a NEAR home trained with the whiskers and the bend, then N4 with its time set from the best lap.
7. **U2, the rest.** Done on treadcore-pac: crucible's 55 world senses from treadcore's Observation and map (onenet_senses.rs), the maze's nine with the route, arcs, memory and errand (onenet_route.rs), the rules, and OneNetBrain (onenet_brain.rs), 16 tests. Still to do: fixtures from treadcore-sim against crucible's own senses on the same arenas (to 1e-5); and a champion that fights in the game: M0020, M0054 and M0083 play 120 s against the rule bot but go no further than 10 tiles and fire nothing (read the turn from steering to treadcore's Moves: a near waypoint passed between route updates; a turn on the spot too short to turn).
8. **U3, the rules' parity.** A scripted tank's path in crucible and in treadcore-sim on every gauntlet file, within 0.1 tile over 60 s; where they part (crucible halves speed at every wall contact), treadcore's rule decides.
9. **U4, the rest.** Done: crucible reads a TCNET2 champion (its header's shape), and M0083 as TCNET2 plays all 24 gauntlet files exactly as the bare file does (calber, 3 December); onenet.rs writes one (`onenet_convert`). Still to do: crucible WRITES TCNET2 for its champions and milestones (a flag, the bare file kept for the islands until the planner reads both), and the planner's line keeps TCNET2.
10. **U5, the election.** Both yardsticks as jobs (CPU lanes, CUDA lanes), each candidate a point on the scatter (x the CPU's yardstick z, y the GPU's), the effective front, the pick (degradation on one axis allowed), the families and floors as guard; a Results page that draws the scatter.
11. **U6, one line.** Both trainers start from the one champion; two generations elected from the shared line, one from each trainer.
12. **The reward in the game.** treadcore-sim: a worth ledger (net, gross, city, upgrades), hold income by worth, captures that vest (`vest`, 125 s), a city win rate in the census. A game version; coordinate with the treadcore session's D-phases (D7 settlements, D9 balance).
13. **The films draw every universe.** `montage.py` and `gen_trial.py` draw one set of pillboxes, the followed run's, under every ghost ("The pillboxes are the followed duel's"), and a crate or pellet vanishes from under every ghost when the followed tank takes it. Draw a health bar for each run under each pillbox, and each run's own crates and pellets (the report's Fig. 6). Every world in crucible is already its own (524,288 a generation).

## Paul's to decide

14. **P1 to P5 into training.** A file in treadcore's `crucible/gauntlet/` is trained on and judged at the planner's next pass, so moving the pac-maze, the pac-mine, the empty gun, the siege and the endless siege there is Paul's word. The NEAR home is live: version brain-2 finished 3 December 16:02 (M0083 the maze home's last generation; 24 of 24 gauntlet files at their floors on all three islands).
14c. **`crate_reach`.** Census r0365 read `crate_reach = 0` against 10 at +2.71 ± 1.73 over 55 seeds, inside the noise: no gain shown from the detour. Since then auto mode promoted 2.5 (4993005, w30945, census +2.64 ± 1.00, 3 December). Paul confirms 2.5, keeps 10, sets 0, or asks a wider census (the six maps outside the noise on more seeds, or 20 against 10).
15. **The nightly gauntlet reads g37** (treadcore-33's D3a file) about 07:30 on 4 December: send its share to treadcore-33.
16. **The anchor and the challenger** (*Where the Tank Looks*, Section XII). M0083 as the anchor every change is read against, calber 4348 as the duel's challenger; or others.
17. **The senses locked, and the enemy's compass.** The 71 as they are; inputs 27–29 give the enemy's armour and bearing at any range, through walls and trees (`crucible.cu`:945–953), which the game's player does not have: kept, or masked by sight.
18. **Brain-3.** A version change that pins `crucible.cu` for the islands (`crucible version begin brain-3`). Each segment ships the live source today, so READY and the route's speedup reach the islands on their next segment without one.
19. **Ranges.** For E2's variations of values, and for the temperature and shrinking genes the attention net would bring (only Paul decrees numbers in RANGES).
20. **One island for ATTEND for a week.** The latent attention net of the report's Section VIII (`R_ATTEND`, 5,370 weights, about 8,200 multiply-adds a step against 6,000), as a home of its own on one island against the NEAR home on the others: a third of GPU training.

## Last

21. **The lab report.** Everything above as one report in orrery `docs/` (the house's IEEE form, every number from the data), its film per the film directive, published, and the backlog's remaining items carried into its "Still open".
