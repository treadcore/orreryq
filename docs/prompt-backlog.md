# Prompt backlog

Paul, 3 December 2026: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."

The work still to do, in order, each written as a prompt a session can take up cold. An item is removed when it is done, and the commit that removes it says what was done. The last item is always the lab report.

Where things are: orrery `tools/report/gen_trial.py`, `tools/report/trial/`, `docs/one-net-plan.md`; treadcore branch `crucible-pac` (worktree `~/code/treadcore-pac`, pushed, not main). Never edit `~/code/treadcore` in place: it holds the live queue, and its `crucible/` is shipped to the GPU islands.

## Now

1. **Prove the switches off.** On a GPU island, crucible-pac built with `R_CLEARANCE=0`, and with `R_CLEARANCE=0 R_NEAR=1`, must give every gauntlet file's result and the K3 trace identical to main's (`pac_check.py`). Report the gauntlet of crucible-pac's default build (CLEARANCE on) beside main's, file by file.
2. **Prove U1.** crucible's `--parity-net` on the fixture from `onenet.rs` (`parity_u1.sh`) agrees with the CPU's forward pass to 1e-5 over 1,000 inputs. Record the worst difference.
3. **The wall A/B.** Trace the pac-maze (P1, 120 s, the twelve generations) on crucible-pac with CLEARANCE on, and compare with trial 0003 (main): seconds pressed on walls, turning speed, stages reached, and whether any generation now takes the house. Film it at 3x with the sensor projection.
4. **Film P2 and P3.** The pac-mine (pellets, ore, the expansion, vesting) and the empty gun (no shells beside the depot), 180 s each at 3x, on crucible-pac, with the DOTS and GUN columns and the projection.
5. **Taking the house.** If no generation takes P1's house with CLEARANCE on, read why from the trace (the errand's goal inside walls, the gate, the castle) and fix the rules' approach, behind a switch, proved off as in 1.

## Next

6. **A selector for corners.** A gauntlet file that only a tank that keeps its speed through corners passes (a winding corridor, a tight `seconds`), and the trial's numbers card ranking turning speed: the way to find bots that navigate without slowing at corners.
7. **Orrery's Mind player.** `src/montage.rs`: the net's shape from the data, not "55 > 48 > 48 > 4"; the sensor projection as the trial film draws it, turned to the map; `make install`. Ask Paul whether the Analysis tab's senses compass (`src/analysis.rs`, treadcore's learned tank, forward up) is the "sensor projection" he meant, and what its orientation should be.
8. **U0, the spec.** `net-spec.toml` in treadcore: every sense of crucible's 74 and of treadcore's 160, its block, range and measure; the actions; the union, duplicates named once.
9. **U2, crucible's senses in Rust.** `treadcore-brain`: crucible's rays, world, route and NEAR senses computed from treadcore-sim's Observation and map; a `CrucibleBrain` that runs `onenet` and turns turn, speed and fire into treadcore's commands; fixtures from treadcore-sim against crucible's own senses to 1e-5.
10. **U3, the rules' parity.** A scripted tank's path in crucible and in treadcore-sim on every gauntlet file, within 0.1 tile over 60 s; where they part (crucible halves speed at every wall contact), treadcore's rule decides.
11. **U4, TCNET2 everywhere.** crucible reads and writes `TCNET2`; the current champions converted; each plays its own gauntlet and census to the seed.
12. **U5, the election.** Both yardsticks as jobs (CPU lanes, CUDA lanes), each candidate a point on the scatter (x the CPU's yardstick z, y the GPU's), the effective front, the pick (degradation on one axis allowed), the families and floors as guard; a Results page that draws the scatter.
13. **U6, one line.** Both trainers start from the one champion; two generations elected from the shared line, one from each trainer.
14. **The reward in the game.** treadcore-sim: a worth ledger (net, gross, city, upgrades), hold income by worth, captures that vest (`vest`, 125 s), a city win rate in the census. A game version; coordinate with the treadcore session's D-phases (D7 settlements, D9 balance).

## Paul's to decide

15. **Merge crucible-pac to main**, after 1 to 3. From then the islands build CLEARANCE, and P1 to P3 can join training (`crucible/gauntlet/`). A NEAR home needs its own start (NIN 74).
16. **The nightly gauntlet reads g37** (treadcore-33's D3a file) about 07:30 on 4 December: send its share to treadcore-33.

## Last

17. **The lab report.** Everything above as one report in orrery `docs/` (the house's IEEE form, every number from the data), its film per the film directive, published, and the backlog's remaining items carried into its "Still open".
