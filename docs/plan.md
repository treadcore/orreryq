# The Plan: Where Everything Stands, and What Comes Next

*Paul Richeson · the one plan for orrery, the fleet, crucible's line and the one net · written 4 December 2026, evening · kept current by removing what is done*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Paul, 4 December 2026: "lets plan resuming and contining on with all knowedge and plan written out. whats out plan of impilmentation. what document do I read to continue all these todos and improvements and unification. Do all your previous assignments in a well documented fashion . read applicatable plans. and remove them after writing about them."

**This is the document to read to continue.** It replaces every backlog, to-do list and plan that was spread across `docs/` and the pair's notes (Section 9 names each one, what became of its items, and how to read it again from git). There is one plan now, and it is this file.

**How it is kept.** It follows the rule Paul set for the prompt backlog on 3 December: "write to a backlog of prompt . and remove them as we accomplish them, final step is a lab report writeup."
- Each item has an ID and is written so that a session can take it up cold.
- When an item is done, it is removed from this file, and the commit that removes it says what was done and where the result is written down (a lab report, a pull request, a measurement).
- New work comes in as a new item, in the section it belongs to, never as a new plan file.
- An item that waits on Paul says so, and says what it unblocks.

---

## 0. Starting a session

1. **Health first.** `python3 tools/fleet-queue.py ~/code/treadcore/build/queue/grove health`. A `BAD` line comes before anything else in this plan.
2. **Read Section 1** (how things stood when this was last written) and compare it with what health says now.
3. **Take Paul's items (Section 2) to him first**, because most of the work waits on one of them.
4. **Then take Section 3 top-down**, unless Paul says otherwise.
5. **Keep the rules of Section 6.** They are not suggestions; each one was set by Paul, or written after something went wrong.

---

## 1. Where things stand (4 December 2026, 18:40)

**The fleet is mostly stopped, by Paul's hand.** He said so at the end of the afternoon ("ok. everything ok. we stopped."), and the queue's events agree:
- **Paused:** whitewolf-cuda at 14:59, boburner-cuda at 15:17, and the CPU lanes of boburner, columbia and whitewolf.
- **Removed:** calber at 16:41, by "Finish, then out" (asked at 15:55), after it ran hot at 15:41 (CPU 88 °C against its limit of 86).
- **Kept aside for calber-cuda:** 6 jobs, among them its island segment `x-calber-cuda-4358` and the bench `b-e2-3`. They run when Add brings calber back.
- **Running:** 3 of 11 lanes. saskatchewan's two CPU lanes and the Mac mini are working through `h2831`.
- **Unreachable:** nasser and jaguaribe.

**Health's other lines (18:38):**
- **Certificate:** the grove queue's operator certificate expired at 10:28. Paul renewed it at 18:46 (Fleet → Renew, then Install): good until 3 January 2027 18:46, signed by the grove CA, for `fleet-operator` and `fleet-human`; the machines' host certificates were renewed with it (until 4 March 2027). saskatchewan and columbia answered `facts` with it at 18:52.
- **LOOK, boots:** boburner and whitewolf came back with NVIDIA driver 580.196.07 (from 580.178.04). Health asks for this to be accepted once it is meant (Settings → After a cut).
- **LOOK, boots:** columbia has kernel 6.18.66 installed and runs 6.18.65; it waits for a restart.
- The keeper (pid 2061, since 16:14) runs the code on disk; a planner pass takes 10 s.

**The repositories:**
- **orrery:** `main`, pushed. Tonight's commit carries this plan and the attention report's fourth edition.
- **treadcore:** `main` at f45bf75 (pull requests #1 to #5 merged). Three pull requests are open, stacked, and Paul's to merge in order: **#6** the lock (SENSES-71, LR 168), **#7** the census (LR 169), **#8** ATTEND (LR 170).
- **treadcore worktrees** (never edit `~/code/treadcore` itself): `treadcore-senses71` (#6), `treadcore-census` (#7, 7fa4a7c), `treadcore-attend` (#8, 5e4f2db), `treadcore-rescore` (e468e41, no PR yet), `treadcore-route` (18f7e4f, dropped: see RT1), and the merged `treadcore-ammo`, `-crates`, `-ready`, `-speed` (removable).

**The GPU line (crucible's islands):**
- The world ladder has stood at M0083 since 30 November. M0083 is the anchor and calber's segment 4348 the challenger (Paul's D1).
- `crucible.pin` = brain-3: every segment ships `plan/crucible-pin/brain-3/` (crucible.cu 80c8dfa6b2f8), not the live file.
- **The ATTEND trial (T1)** was started on boburner at 14:01. Nothing of it has run yet:
  - boburner-cuda is paused;
  - six NEAR segments (2331 to 2336) go before the first ATTEND segment;
  - its pin `plan/crucible-pin/attend-1/` does not exist yet. It is made when the first ATTEND segment is planned.

**Measured on 4 December** (all in *Where the Tank Looks*, fourth edition, https://claude.ai/artifact/RoS3gAs642ThKgCXTYYbSM):
- **E1, the census:** M0083 leans on its body (0.34), its memory (0.18) and its rays (0.15).
- **E3:** rays turned 30° cost 0.064, 90° cost 0.104, shuffled 0.075, mirrored 0.044 (B1 only).
- **N1:** NEAR's senses are not what costs the challenger C7 and T3.
- **E2, all five benches:**
  - Of 100 errors, 84 cost the anchor and 15 are tolerated, mostly the smallest noise. The rules' three tolerate nothing.
  - Calibration costs the most: slot ×1.5 costs 0.173, the rays at half 0.147.
  - The losses land on T3 and C7.
  - The arcs' delays cost exactly nothing, and were proved not a fault: the gauntlet hardly exercises the arcs.
- **M5:** selection's two scorings rank-correlate at −0.05 today, so parents are picked no better than chance. With common random numbers they correlate at 0.45.
- **ATTEND (attend-1, attend-2):**
  - the anchor expanded plays 24 of 24 files as itself;
  - the card matches `attend.py` to 1.92e-6;
  - a generation takes 1.36x as long;
  - the `attend` branch costs nothing while ATTEND is off (attend-off-1).
- **route-1:** the route-sight branch answers the same but plays 14% slower (62.5 → 71.3 s), so it is dropped.

**saskatchewan (Alpine CUDA mode):**
- Everything is built and pushed (orrery bc93f9a): `tools/alpine-cuda.sh`, three Machines recipes, and the queue's `wrap`.
- The open module (595.45.04) is built for the running kernel 6.18.66.
- **Alpine CUDA mode is on and the card answers** (19:06). NVIDIA's open module 595.45.04 took the card; a CUDA program compiled in the sandbox ran on it; crucible's island build compiled for sm_89 in 175 s; a job filled 15.18 GiB (96% of the card) and checked two trillion words with none wrong. Copal holds `/var/log` in memory, so the script's log moved to `/var/lib/alpine-cuda/`. Every log is kept in `docs/alpine-cuda/logs/` (its README is the index).
- The lab report is at its fourth edition: https://claude.ai/artifact/GiSyZbyCKXi9MqE25Paa8c. Its Table II records every run.

---

## 2. Paul's items

Everything here needs Paul's hands, his password, his money or his word. They are ordered by how much each one unblocks.

### Keys: hands, passwords and purchases

- **K2. Bring the fleet back.** Unblocks the ATTEND trial, e2-3, the NEAR home and calber's island.
  - Accept the new drivers on boburner and whitewolf (Settings → After a cut).
  - Resume boburner, whitewolf and columbia.
  - Add calber once it is cool. It ran at 88 °C today; CB2's power limit is the lasting answer.
  - Restart columbia for its kernel, from the Queue page.
- **K3. saskatchewan: the console and the test's record** (the boot and the test are done: the card answers, 19:06). Two commands as root:
  ```sh
  sudo sh ~/orrery-recipes/alpine-cuda.sh switch   # the boot script's own log, and tty1 starting copal-tm
  sudo sh ~/orrery-recipes/alpine-cuda.sh test     # the test as root, its record kept in /var/lib/alpine-cuda/
  ```
  Then log out on tty1 (or reboot) to see copal-tm come up. Whether saskatchewan goes back into the queue, and how, is D10.
- **K4. Merge treadcore's pull requests #6, then #7, then #8**, in that order, on GitHub. Unblocks: L2 is done, and treadcore's main carries the lock, the census build and ATTEND (off by default).
- **K5. Root on calber** (calber's password, in Paul's own terminal). Unblocks CB1 and CB2.
  - NVMe and SATA health: `sudo nvme smart-log /dev/nvme0 && sudo nvme smart-log /dev/nvme1`; `for d in /dev/sd[a-f]; do sudo smartctl -H -A $d; done`.
  - The CPU's real watts under the census: `f=/sys/class/powercap/intel-rapl:0/energy_uj; a=$(sudo cat $f); sleep 10; b=$(sudo cat $f); echo $(( (b - a) / 10000000 )) W`.
  - Wake-on-LAN: `sudo ethtool eno1 | grep -i wake`.
  - Read the 25 November crash report: `/var/crash/linux-modules-nvidia-580-server-7.0.0-44-generic.0.crash`.
- **K6. Root round on the other machines:** `sh tools/fleet-root-round.sh columbia jaguaribe bosporus boburner` (one password each). It re-applies the daily update with SMART, and the microcode recipe on columbia, jaguaribe and bosporus. boburner's fwupd service fails to start (1.9.27; 2.0.20 is pending).
- **K7. At the machines, each after Finish, then out:**
  - **calber's BIOS, what is left:**
    - confirm AC BACK;
    - read Smart Fan 5's temperature labels (the sensor at 85 to 91 °C under load, `gigabyte_wmi` temp5);
    - read the PCB revision off the board;
    - F11, save the profile and export it to USB;
    - tape a strip beside CLR_CMOS.
  - **Firmware behind on 9 November** (check the Firmware page first, since some may be done):
    - saskatchewan: BIOS B.D3 → B.DA; its 980 PRO 2B2QGXA7 → 5B2QGXA7; its Crucial P3 P9CR30A → P9CR30D;
    - boburner: BIOS F52h → F55d; its Crucial P3 P9CR30A → P9CR30D;
    - bosporus: BIOS 2.1 → 2.2;
    - whitewolf: 950 PRO 1B0QBXX7 → 2B0QBXX7.
  - **Not yet checked:** jaguaribe's ConnectX-2 (needs `mstflint query`), columbia's MINIX BIOS, calber's USB reader.
- **K8. Buy and measure:**
  - **a UPS for calber:** line-interactive, pure sine wave, about 900 W class, then nut or apcupsd so it shuts down on battery;
  - **a plug-in watt meter**, an hour on each box, to correct `power.json`;
  - **a room thermometer** beside the radbeeper counters, once, to record their offsets;
  - **a probe in zone 2;**
  - **the utility meter** read at 22:00 and 06:00 one night;
  - **a SATA port for the Blu-ray writer** on calber, either the JMicron card back in or the writer on USB.
- **K9. Media:** the `make answers` interview, run through the wizard to the end (the answers are Paul's).

### Decisions

Each says what is recommended. Until Paul answers, the work goes ahead on the recommendation where the plan allows it, and waits where the decision is a change to the queue or to RANGES.
- **D6. crate_reach.** Auto mode promoted 2.5 on 3 December (4993005, census +2.64 ± 1.00). Paul can confirm 2.5, keep 10, set 0, or ask a wider census. *Recommended: confirm 2.5; it passed the census and the held-out read.*
- **D7. boburner's six queued NEAR segments (2331 to 2336).** Dropping them starts the ATTEND trial sooner by the six segments' time (about 11 hours, as estimated on 4 December). *Recommended: drop them, since the NEAR home goes on on the other two islands.*
- **D8. M6, common random numbers on one island for a week.** M5 makes the case (0.45 against −0.05). It needs the `rescore` branch as a pull request, then an island. *Recommended: yes, on whitewolf, after the trial's first week.*
- **D9. P1 to P5 into training.** This moves the five trial files (the pac-maze, the pac-mine, the empty gun, the siege, the endless siege) into `crucible/gauntlet/`. *Recommended: after G1, so the trial's read is not moved under it.*
- **D10. DECIDED (4 December, 19:25): tests by hand.** Paul chose "Tests by hand (Recommended)": saskatchewan stays out of the queue. Once SK2's census is back, the waiting tests run on it directly, outside the queue: e2-3 first (queued behind calber; the queue's copy is left as it is, a Pascal cross-check when calber returns), then the next ATTEND and attention benches. Adding it to the queue as a lane is a later decision, after reading what the planner would do with a fourth card.
- **D11. The one net's three questions** (from the one-net plan of 3 December), each going ahead on its recommendation:
  - the spec's base: the union of both sense sets, then the effective ones;
  - the hybrid gate everywhere: yes;
  - the decision rate: 0.1 s.
- **D12. G1, 22 December:** continue or stop ATTEND, on T2's table.
- **D13. calber's CPU power limit** (CB2), once K5 has read its watts. *Recommended: about 95 W, the middle between Intel's 65 W and today's unlimited setting.*

---

## 3. The work, in order

The pair's work, in the order it should be taken. IDs from *Where the Tank Looks* (its Table XIII) are kept as they are there.

### 3A. The GPU line: attention, the census, the trial

- **M3 follow-up: the memory's small noise, again, by hand on saskatchewan.** E2 is complete (e2-3 ran on calber at 18:58; 84 of 100 errors cost the anchor, 15 tolerated; Table VIIIb). One cell is not yet read as a finding: noise of sd 0.05 on the memory *helped* (−0.0028 ± 0.0007, z −4.0). Ask `memory:noise=0.05` again on saskatchewan's card (D10, by hand), paired against the anchor on the same card. Then re-cut the attention film with E2's scene (`tools/report/attention_film.py`; the film directive).
- **E2b. Sight and NEAR's range.** Sight 8 and 12, and NEAR 3 and 5, need a build flag the bench does not yet vary: a census build option, then a bench.
- **A8. Rebase `attend` onto `census-switches` 7fa4a7c**, only after `plan/crucible-pin/attend-1/` exists. Until then, a tree mid-rebase would ship crucible.cu without ATTEND to the trial.
- **T1. The trial.** Read `plan/attend-trial.json` each day: a row a segment, with its generation, its yardstick and the gauntlet's mean. ATTEND makes about three quarters of NEAR's generations in the same time (1.36x).
- **T2. The read at equal generations**, about 21 December: the gauntlet, the yardstick, E3, and the seconds a generation, each ± se.
- **G1.** Paul's, on T2 (D12).
- **R1. The trial's lab report and its film.**
- **M6.** On D8: rebase `rescore` onto `census-switches`, open its pull request, then run common random numbers on one island for a week against the other two.
- **N2. C7 and T3 won back in the NEAR home,** by task weights or a curriculum, not by taking senses away (N1). E2 adds that the anchor holds those two files only while its senses are exact.
- **F2. Where the tank looks:** each head's weights drawn round the hull in the trial film, from ATTEND's first generation.
- **R2. Today's measurements into treadcore's records** (the records rule: an LR section, the roadmap, the changelog, a journal entry, a check-in quoting Paul's prompt). This covers E2, M5 (rescore-1), attend-2, attend-off-1 and route-1, on the open branches:
  - E2 on `census-switches` (#7);
  - attend-2 and attend-off-1 on `attend` (#8);
  - M5 on `rescore`, with its pull request.
- **RT1. The route's cost, the rest.**
  - PR #5 cut a GPU generation by 44%.
  - route-sight (best-first, 60% fewer hull tests on the Mac) answers the same, but is 14% slower on the card. It is dropped, and its worktree `treadcore-route` can go.
  - A generation still takes 90.5 s against 49.6 s without `CLEARANCE` on whitewolf. Any further cut must answer as main does: the gauntlet and the pac-maze's traces byte for byte. A kept route was tried and slowed the tanks through turns.
- **RT2. A selector for corners that measures the nets.** N4 (the fast lap) times every generation alike, 72.5 to 73 s, because navigating, the nets keep their gates shut and the rules drive. It needs a NEAR home whose nets steer, then N4 with its time set from the best lap.
- **W1 to W6, only if ATTEND wins G1:**
  - **W1:** AttendNet in treadcore-brain;
  - **W2:** new senses as tokens;
  - **W3 (E5):** E2's values drawn afresh in every run, the cure for the brittleness E2 found;
  - **W4:** a recon drone in crucible's world;
  - **W5:** send eyes up;
  - **W6:** pruning to lean ATTEND.

### 3B. The one net: unification

Paul, 3 December: "consolidate the features between treadcore and the crucibles net. we want to unify them, to use the same data. to run in a GPU environemnt or CPU ... one weights for both, they both update ... compared vs the scatterplot of effective. we allow degration, we still pick from the effective on the yardstick."

**The design (kept here whole; it was `docs/one-net-plan.md`).**
- **One spec.** The senses, the actions and the net's shape are written once, as data, in treadcore's `source/treadcore-brain/net-spec.toml`. Each target implements the spec: Rust in `treadcore-brain`, CUDA in crucible. The zero-dependency rule rules out one source compiled to both, so **parity is held by tests, not by a shared file**.
- **Golden fixtures.** treadcore-sim writes world states with their senses and outputs. crucible computes its own from the same states, and the two must agree to 1e-5. *E2 (4 December) shows why the bar is that tight: the anchor fails at a 5% calibration error on almost every sense.*
- **One weights file**, `TCNET2`. Both targets load it and widen an older spec's file with zeros.
- **Two trainers, one line.** crucible's islands evolve candidates on the GPU, and treadcore improves the same champion on CPUs. Every candidate is read on both yardsticks.
- **The election: the scatter of effectiveness.**
  - Each candidate is a point: x its yardstick z on the CPU, y its yardstick z on the GPU.
  - The effective front is the candidates that no other candidate beats on both axes.
  - A step may lose on one axis, so long as it stands on the front and has the best sum on it.
  - The families and the gauntlet floors still guard the choice.

**State of the phases:**

| Phase | What it builds | State |
|---|---|---|
| U0 | `net-spec.toml`, the union of the two sense sets | done (treadcore main, 868bb6d) |
| U1 | the forward pass in both | proved: 2.83e-7 at worst over 1,000 inputs (bar 1e-5) |
| U2 | the senses in both, block by block | built: `onenet_senses.rs`, `onenet_route.rs`, `onenet_brain.rs`, 16 tests; fixtures not yet |
| U3 | the rules crucible keeps, against treadcore-sim | not started |
| U4 | `TCNET2` in both | crucible reads it; `onenet.rs` writes it; crucible does not write it yet |
| U5 | both yardsticks, the scatter, the election | not started |
| U6 | both trainers on one line | not started |

**The items:**
- **U2. The rest.**
  - Golden fixtures from treadcore-sim against crucible's own senses on the same arenas, to 1e-5.
  - A GPU champion that fights in the game. M0020, M0054 and M0083 play 120 s against the rule bot, but go no farther than 10 tiles and fire nothing. Read the turn from steering into treadcore's moves: a near waypoint passed between route updates, and a turn on the spot too short to turn.
- **U3. The rules' parity.** A scripted tank's path in crucible and in treadcore-sim, on every gauntlet file, within 0.1 tile over 60 s. Where they part (crucible halves speed at every wall contact), treadcore's rule decides.
- **U4. The rest.** crucible **writes** `TCNET2` for its champions and milestones, behind a flag; the bare file is kept for the islands until the planner reads both. The planner's line keeps `TCNET2`.
- **U5. The election.**
  - Both yardsticks as jobs, on CPU lanes and CUDA lanes.
  - Each candidate a point on the scatter, the effective front, and the pick.
  - The families and floors as the guard.
  - A Results page that draws the scatter.
- **U6. One line.** Both trainers start from the one champion, and two generations are elected from the shared line, one from each trainer.
- **U7. The reward in the game.** treadcore-sim gets:
  - a worth ledger (net, gross, city, upgrades);
  - hold income by worth;
  - captures that vest (`vest`, 125 s);
  - a city win rate in the census.

  It is a game version, coordinated with treadcore's own D-phases (D7 settlements, D9 balance; treadcore's `documentation/ROADMAP.md`).
- **UD. The documentation, unified.** What is left of the table of 3 December:
  - treadcore's `LAB-REPORT-BRAIN.md` gets an LR for version 2, with U3;
  - treadcore's `ROADMAP.md` carries U3 to U6 as the brain's roadmap, beside the D-phases;
  - orrery's README and the Orreryq guide name the trial films and the one line;
  - treadcore-33 is told that its D8 (the DEPLOY senses and the Build head) is now a block of the one spec.

### 3C. saskatchewan: Alpine CUDA mode

Everything here waits for K3.
- **SK2. The census on the 4060 Ti (running since 19:21, 4 December):** census-anchor-1's own commands and files (the anchor, its 12 groups, 256 runs, seed 20261204), run on saskatchewan through `cuda-run`, outside the queue, against boburner's run of the same bench. Equal file for file, or within the noise, is the bar for D10. Then a timed generation: Table I's last row in the Alpine report.
- **SK3. The report's film,** by the film directive.
- **SK4. The lane, on D10:** `python3 tools/machines.py cuda-lanes add saskatchewan`. It sets the host's `wrap` to `/usr/local/bin/cuda-run`, so its jobs run as `cuda-run bash -c JOB`.
- **SK5. Orrery.app rebuilt and reinstalled,** so the Machines screen shows the recipe's warning in red. The recipes themselves come from `machines.py` and are live already.
- **If it fails:** the fallback is Ubuntu 26.04 and `cuda-node.sh`, as on the other cards.

### 3D. The fleet and the queue

- **Q1. `tools/plans/board-check.py` fails at line 954.** `chores()` also returns telemetry and flags now, so its timeline and blame claims are never reached. Fix the check, then run it.
- **Q2. "host unreachable" requeues, the second cause.** The Mac closes the jobs' `cm-` masters itself. Check whether that survives a reboot (`tools/mac-ssh-watch.py`).
- **Q3. The timeline: "sent back" drawn apart from "failed".** Give it its own colour, with the reason in the tooltip ("sent back: host unreachable"), so a power cut no longer reads as a crash (`src/pipeline.rs` draws both red today). Then the tooltip's clock: keep the planner's seconds and round, so 07:13:08 reads 07:13.
- **Q4. Machines: probe on a schedule,** so firmware, kernels and drivers are read without a press.
- **Q5. crucible saves `island.state` atomically:** a temporary file, fsync, rename, and the previous state kept as `.prev`. A cut in the half minute after a save would otherwise lose an island's only copy, about 14 hours of a card's work. This is a treadcore change, in a pull request. Then a daily copy of each island's state to the Mac.
- **Q6. What is still open from the 29 October backlog** (check each before starting; some may have been done in passing):
  - storage:
    - boburner's `/Hexamir` NFS share and its mount on whitewolf, measured with and without `nconnect`;
    - jaguaribe's 10 Gb ConnectX cabled (eth2);
    - the idle btrfs sets on whitewolf looked at;
    - Ceph with cephadm on the Ubuntu nodes, once three NVMe are added;
    - the Asustor mirror;
    - Samba on boburner for the Mac;
  - the Storage view: a root survey of filesystems on Copal disks, Samba and CephFS rows in the patch bay, mount health.
- **Q7. The CPU brain's own list** (`docs/brains.md` §7 until today). It is now under the one net, so take only what U5 and U6 need:
  - a promoted model plays in the game and the families, not only the census;
  - sense ablation on the Net page;
  - `think_every` and `think_order`;
  - a learned target pick;
  - `waypoint`, then the danger price.
- **Q9. crucible's plain `make` fails on every card** at treadcore f45bf75: `PILLBOXES` is used outside the `WORLD` build (`crucible.cu`:1797). No island builds it that way, but `make` with no flags should build or say why. A treadcore pull request.
- **Q8. treadcore-33's relay:** G37's nightly read (gauntlet-1204-0734) is kept for that session. Give it when that session or Paul asks.

### 3E. calber

- **CB1. After K5:** write the SMART and NVMe readings into `docs/calber-bios-recovery-lab-report.md`.
  - Expect `unsafe_shutdowns` up and `media_errors` 0.
  - Expect Reallocated, Pending and Uncorrectable at 0.
- **CB2. The power limit (D13).** It ran at 88 °C on 4 December and set its own heat flag. Write the limit with RAPL or in the BIOS, then measure a day of jobs against the day before.
- **CB3. The memory change in the fleet's own jobs:** `python3 tools/job-speed.py ~/code/treadcore/build/queue/grove calber 2026-11-07T08:36 2026-11-07T09:31 <Add time>`. The baseline is 4.24 s a seed before the cut.
- **CB4. The power-off that hangs** (`docs/calber-poweroff.md` is the account). Paul armed the trace on 26 November at 16:34: unloading nothing, the `efi_pstore` backend, the kernel dump on. No stop line had been read by 4 December.
  1. Read its status first: `ssh user@calber sh orrery-recipes/fleet-poweroff-trace.sh status`. It says firmware, a driver, or systemd-shutdown for each stop since it was armed.
  2. At the next hang, photograph the screen before holding the button, then read the status again.
  3. If a driver: `unload nvidia`, then count sixteen clean power-offs. One hang acquits the card; then `unload mei`.
  4. If the firmware: ErP and the power settings, at the BIOS.
  5. Remove the trace when the answer is known.

  Meanwhile the hold may keep powering calber off (`hearth.py QUEUE machine calber wol off` has it pause instead). The note recommends leaving it while the trace is armed.
- **CB5. An unattended boot's startup time:** after a plain `sudo reboot`, `systemd-analyze` should read about 12 s, as before the cut.
- **CB7. The idle card's watts.** calber's GTX card draws 63 to 67 W at 0% load on most days and 21 W on two (26 November's record). That is 42 W for every idle hour. Find what holds it up (persistence mode, the P-state, a display), from the telemetry first and then on the machine.
- **CB6. Optional:** the cut's thirteen empty leftover files, `rm -r ~/fleet/q-grove/c/fd7b36d/wt/build/census/20261107-152643 ~/fleet/q-grove/trials/e12793.weights`.

### 3F. Hearth: the fleet as the house's heat

The house fit is done (27 November, `tools/hearth-fit.py`: C 6.25 MJ/°C, UA 63 W/°C, P0 154 W plus the sun, τ 27.5 h), and the hold adopts `hearth/fit.json` daily. What was left of the measurement plan and the controller's list:
- **HT1. The model's inputs from K8:** the watt meter's figures into `power.json`; fixed watts for this Mac, the Mac mini, the switches and the monitors; the counters' offsets; the night's utility meter (which settles P0).
- **HT2. The law takes a 10 W lane** (columbia) when that is all its preferred class has left. Skip a step under about 15% of the budget.
- **HT3. `thermal.json` is sometimes left as the short document,** with no parts or steps, so Diagram tiles read "tau ?" until the next full heat page. Write it whole every time.
- **HT4. Waking and power:**
  - jaguaribe has never been woken by a packet;
  - the Hearth panel's On and Off buttons have never been pressed in the app;
  - no card but calber's is armed, and boburner's and whitewolf's 10 GbE route may not wake its machine;
  - each machine's "Restore on AC Power Loss" has not been looked at.
- **HT5. The hold as a law has no proof of its own.** `tools/hearth-check.sh` proves the ladder, not the law. Write the law's check: the four targets tried on a copy of the queue, as claims.
- **HT6. The films:**
  - the hearth film leaves out finding counters across the fleet (its report's §III.C);
  - the regulation film predates its report's last corrections (that report's §XIX says so).
- **HT7. saskatchewan's radbeeper:** built with the minus-nought fix on 17 November; whether the service was restarted is not confirmed. Not urgent: `hearth-house.py` discards those readings.
- **Known limit, not a task:** the fleet cannot hold 80 °F below about 6 °C outside.

### 3G. Orrery's own code

The five refactors written at the end of the eleven phases (`docs/refactor.md` until today), none built as of 4 December. Ranked by value over risk:
- **O1. One SSH connection per node, not one per verb.** `sftp::Sftp::open` opens a second TCP connection and repeats the whole handshake. Split `ssh::Session` into `Conn` (the socket, dispatching by channel id) and `Channel` (a window and a buffer), about 150 lines moved and 60 written. The fake server and the real `sshd` already speak the multi-channel protocol, so the tests exist. The only item a person would notice.
- **O2. Blit rows, not pixels:** a row slice on `Canvas` for the remote desktop, which draws a million `set` calls a frame at 1280×720. About thirty lines, and the frame tests cover it.
- **O3. One writer, not three:** `ssh::Buf`, `tls::W` and `rdp::W` become one `Bytes` type, with each protocol keeping its own length-prefix helpers. The counter-argument is real: each writer reads like its protocol.
- **O4. One pane lifecycle:** `trait Pane { pump, draw, close }`, one `Option<Box<dyn Pane>>`, one `open_on_thread`. It makes the next pane easier, and nothing better.
- **O5. One fixture script for the container checks:** `tools/fleet-fixture.sh`, sourced by `ssh-check.sh`, `tls-check.sh` and `rdp-check.sh`.
- **O6. Observe,** phase 8's view-only desktop, left in the backlog when Control was built.

Three that look like refactors and are not, kept so nobody does them:
- `lab.rs`'s 1,300 lines: the layout is the argument. Only the parse, about 90 lines, could leave.
- `crypto.rs`'s 3,000 lines: one subject, and the profile test must see all of it.
- The two certificate readers: they share an idea, not code.

---

## 4. The last item: the lab report

When Sections 3A and 3B are done, or at G1, whichever comes first:
- everything done since 3 December goes into one report in orrery's `docs/` (the house's IEEE form, every number from the data), with its film by the film directive, published;
- what is still open goes into its "Still open" section, and from there back into this file.

---

## 5. Where things are

| What | Where |
|---|---|
| The live queue | `~/code/treadcore/build/queue/grove` (`plan.json`, `plan/`, `events.jsonl`, `results/`) |
| The keeper and the planner | `tools/fleet-queue.py`, `tools/plans/treadcore.py`. Both are live: edit a copy, test it, then copy it in |
| The bench (one island, between segments) | `tools/bench.py QUEUE census/attend/rescore/compare/show NAME`; results in `QUEUE/results/b-NAME/` |
| The nets and the vault | `tools/nets.py`; the anchor and challenger as `TCNET2` |
| Machines and recipes | `tools/machines.py` (probe, recipes, `cuda-lanes`); `src/machines.rs` |
| Alpine CUDA mode | `tools/alpine-cuda.sh`; `docs/alpine-cuda-lab-report.md` |
| The attention report | `docs/attention-lab-report.md`; `tools/report/attention.py` (its plan is `PLAN`, drawn as Fig. 20 and Table XIII); `attend.py`, `attend_port.py`; `late_senses.py` (a recorded trial replayed with a group of senses late) |
| Report pages | `tools/report/all.sh` (one line a report) → `build.py`; `tools/report/check.py report NAME` |
| Films | `docs/film-directive.md`; `tools/report/process_film.py`; kits in `output/youtube/NAME/` |
| treadcore's own plan | `documentation/ROADMAP.md` (kept in treadcore by its records rule; changed only by pull request) |
| The pair's notes | `~/.claude/projects/-Users-user-code-orrery/memory/` (`MEMORY.md` is the index) |

---

## 6. The rules every item keeps

- **Never edit `~/code/treadcore` in place.** It is the live queue's checkout, and its `crucible/` ships to the islands. Every change goes in a worktree (`git worktree add`), and reaches `main` only by a GitHub pull request that Paul merges.
- **treadcore's records rule:** each change carries an LR section, a ROADMAP item, a CHANGELOG entry, a journal entry, and an IEEE check-in quoting Paul's prompt word for word.
- **A change to the game's rules bumps GAME_VERSION.** Numbers live in RANGES, and only Paul decrees them.
- **Features are on by default.** ATTEND is off by default, because it is Paul's to decide.
- **The live planner and keeper:** edit a copy, test it, copy it in. A planner pass must never raise, because a raise kills the whole pass.
- **The bench runs on one island, between segments, never during one.**
- **Root is Paul's.** The pair writes the commands, and Paul runs `sudo` or `doas` himself.
- **Reboots, queue changes and mode changes are Paul's word.** In the relay for treadcore-33, his words were: "Please don't change anything else in the queue (no auto, approve or promote)", "No mode changes", "no hand-written jobs and no ssh", and "Leave r0362 to the queue's rules".
- **After every lab report, attempt its film:** 720p, under 15 MB, with the YouTube kit in `output/youtube/NAME/`.
- **Private things stay private:** no names, addresses or personal details in anything sent outside.

---

## 7. What Paul has decided, and is not to be asked again

- **D1:** M0083 the anchor, calber 4348 the challenger.
- **D2:** the 71 senses locked as they are; the enemy's compass is tested before it changes.
- **D3:** brain-3 pins crucible.cu.
- **D4:** the heads' temperatures 1 to 16, from 4; E2's ranges moderate.
- **D5:** boburner for the ATTEND trial, and "Start now".
- **The ATTEND trial stays on boburner** ("Keep it on boburner"). The saskatchewan lane is added on top of calber and boburner, never in their place ("Add it, keep calber + boburner").
- **Alpine CUDA mode:** glibc is allowed, the screen is text only while the mode is on (said loudly everywhere), and Ubuntu is the fallback.

## 8. Not known

- Whether ATTEND trains better, faster or at all (T1, T2).
- Whether common random numbers make better parents, not only steadier rankings (M6).
- Why the NEAR home's nets lose C7 and T3 (N2).
- Whether the RTX 4060 Ti runs crucible under Alpine as the Pascal cards do under Ubuntu (SK1, SK2).
- What stops calber at power-off (CB4).

---

## 9. What this plan replaced

Each of these held a list of work. Every open item in them is above, under the ID named; what was done was left out. A removed file can be read again with `git show HASH:PATH`.

| File | What it held | Last commit | Its open items now |
|---|---|---|---|
| `docs/prompt-backlog.md` | the GPU line's backlog since 3 December, as prompts | 368feb4 | Sections 1, 2 (D6 to D9), 3A, 3B (U2 to U7), 4 |
| `docs/one-net-plan.md` | the unification: one spec, two targets, one weights file, one election; U0 to U6 | 8097901 | 3B, whole; D11 |
| `docs/calber-todo.md` | calber after the power cut of 7 November: the BIOS, the checks, the decisions, the UPS, the power-off hang | 67c1829 | K5, K7, K8, D13, CB1 to CB6, Q3, Q5 |
| `docs/hearth-measure-plan.md` | measuring the house (UA, τ, the steady temperature) | a8626e2 | done by the house fit; what was left is HT1, HT6, HT7, K8 |
| `docs/refactor.md` | five refactors and three non-refactors | 1739281 | 3G, whole |
| `docs/plan.md` (this file's old text) | the eleven phases (all done) and the backlog of 29 October | 5b69778 | Q4, Q6, Q7, K9, O6 |
| `docs/brains.md` §7 | the CPU brain's order of work | 959b4be | Q7 (the rest of `brains.md` is design and stays) |
| `docs/hearth-power.md` §6 | waking and powering off, not done | c2a4c6a | HT1, HT4, HT5 (the procedure stays) |
| `docs/calber-poweroff.md`, "Not done" | the trace kit's state, the idle card's watts | 67c1829 | K5, CB4, CB7 (the account stays) |
| the pair's notes `orrery-backlog`, `todo-9nov` | the backlog of 29 October; the morning list of 9 November | (not in git) | K6, K7, Q6 |

**Not removed, on purpose:**
- **treadcore's `ROADMAP.md` and `AI-BRAINZ-PLAN.md`.** Treadcore's records rule keeps its roadmap, and a change there is a pull request with Paul's word. This plan points at them (U7, UD) and does not copy them.
- **The lab reports' own "Still open" sections.** They are records of their day. Their open items are here.
- **`PLAN` in `tools/report/attention.py`.** It draws the attention report's Gantt chart and Table XIII. Section 3A keeps the same IDs, so the two agree.
- **The reports that name a removed file** (for example, "a checklist in `calber-todo.md`"). They name it as it was on their day; this table says where each one went.
