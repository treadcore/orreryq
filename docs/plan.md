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
- **Morning of 5 December (06:24):** 556 jobs done overnight, none failed or put back. **nasser** ran hot from 19:00 (80 to 85 C against its limit of 80, fourteen cool-offs), went unreachable at 22:05, and answers neither its name nor 192.168.8.121: off or hung (Paul to look: power, fans, dust). **The room** reads 27.6 C (81.6 F) under full tilt, over the hold's ceiling of 27.2 C (81 F), with 8 C outside: full tilt does not hold it (`mode act` does). **bosporus** came back with one more 8 TB drive in its list (two WD80EMAZ-00W, was one): Accept on Settings, After a cut, if meant. **saskatchewan-cuda:** ten segments overnight, 44 min each (100 generations); from a fresh start, its champion's gauntlet was 0.814 by generation 1000, level with calber's and whitewolf's (0.800 to 0.816), at 24 M steps a second (calber 14, whitewolf 9.7, boburner 7.1). Every island sits under M0083's 0.843, and treadcore's search says the bar is "at its easiest and nothing found: the brain itself needs a change".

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
- **Alpine CUDA mode is on and the card answers** (19:06). copal-tm is the screen's view after every boot (19:27), and each boot is recorded in `/var/lib/alpine-cuda/boot.log`. NVIDIA's open module 595.45.04 took the card; a CUDA program compiled in the sandbox ran on it; crucible's island build compiled for sm_89 in 175 s; a job filled 15.18 GiB (96% of the card) and checked two trillion words with none wrong. Copal holds `/var/log` in memory, so the script's log moved to `/var/lib/alpine-cuda/`. Every log is kept in `docs/alpine-cuda/logs/` (its README is the index).
- The lab report is at its fourth edition: https://claude.ai/artifact/GiSyZbyCKXi9MqE25Paa8c. Its Table II records every run.

---

## 2. Paul's items

Everything here needs Paul's hands, his password, his money or his word. They are ordered by how much each one unblocks.

### Keys: hands, passwords and purchases

- **K2 and K4, done (4 December, 19:53 to 20:00, on Paul's word: "You resume all three", "Merge #6, #7, #8 now").** The new drivers accepted on boburner and whitewolf; boburner, whitewolf and calber resumed. treadcore PR #6 merged (5e9eeea), #7 (d11739f), #8 (24e3501, after main was merged into `attend` in a separate worktree: one CHANGELOG conflict, crucible/ unchanged); `~/code/treadcore` fast-forwarded to 24e3501. Left: columbia's restart for its kernel, and calber's heat (CB2).
- **FULL TILT, on Paul's word (4 December, 20:08: "lets get all things going. Full Tilt. lets get these machines added back").** `hearth.py QUEUE mode full` (from act): columbia and whitewolf's CPU lane resumed; saskatchewan, saskatchewan-2, bosporus and xinanjiang put back in the queue; saskatchewan's lanes took jobs at 20:08:13. bosporus woken by its packet (`hearth.py QUEUE power-on bosporus`); jaguaribe sent the packet (never yet proven to wake by it). The misspelled `xianjiang` (a bench entry for xinanjiang that never answered) was moved back to the bench. Left for Paul: **xinanjiang** has no address on record, so it wakes only by its power button (then `hearth.py QUEUE learn-macs` while it is on); **jaguaribe**, if the packet did not wake it, the same; **columbia**'s restart for its kernel; whether to delete `xianjiang` from the bench. Full tilt ends with `hearth.py QUEUE mode act`.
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
- **D7, decided and done (19:53): "Drop them, start ATTEND".** Segments 2332 to 2336 stopped; the planner made the pin `plan/crucible-pin/attend-1/` (crucible.cu e66f8d9e7443, attend 5e4f2db) at 19:54:41, and **the ATTEND trial's first segment, x-boburner-cuda-2337, started at 19:54:53.**
- **D8, decided: "Common dice, by hand".** M6 runs on saskatchewan's card, outside the queue: two training runs from the same copy of the NEAR home's state (whitewolf's island.state, sha 31bc8e6497a20e4c), the NEAR segment's own script, the `rescore` branch's source; A as training draws its dice, B with `--crn`. A 10-generation pilot started at 20:00 (~/fleet-sk2/m6). A queue island for it is a later decision.
  - **M6's long run, read (4 December, 22:50).** A2 (dice drawn as in training) and B2 (`--crn`), 200 generations each from the same state, alternating in blocks of 50 on saskatchewan's card (20:12 to 22:46; tables in `~/fleet-sk2/m6/{A2,B2}/blocks`, fitness in `out/fitness-K.tsv`).
    - **Neither run moved.** The yardstick win stayed 0.61 to 0.65 at every one of the twenty checks in both runs. The champion's gauntlet stayed 0.80 to 0.82 in every block, below M0083's 0.843 (paired: about −0.03 to −0.04, se 0.003). Common dice did not make better parents in 200 generations; the NEAR home is on a plateau from this state.
    - **The dice made most of the leader's lead.** The best member's lead over the population mean was 1.31 with dice drawn as in training and 0.16 with common dice: about seven-eighths of what ordinary training sees as the best member's edge is the dice it drew.
    - **B2's last champion is worse,** and it is one point: the yardstick at generation 199 fell to 0.56 won, 0.25 lost (ladder 0.13), and the block-4 gauntlet gave 0.765 (paired −0.078, se 0.0035). Nineteen earlier checks were steady. Its cause is not known; with the population this close (0.16), which member tops one shared set of dice is nearly arbitrary.
    - **Common dice play faster:** a generation's median 19.0 s against 21.7 s, likely because every member plays the same duel and the card's threads run in step.
    - **Recommendation:** do not make common dice an island's rule on this evidence. The plateau is not explained by noisy ranking.
- **D9. P1 to P5 into training.** This moves the five trial files (the pac-maze, the pac-mine, the empty gun, the siege, the endless siege) into `crucible/gauntlet/`. *Recommended: after G1, so the trial's read is not moved under it.*
- **D10. DECIDED (4 December, 19:25): tests by hand.** Paul chose "Tests by hand (Recommended)": saskatchewan stays out of the queue. Once SK2's census is back, the waiting tests run on it directly, outside the queue: e2-3 first (queued behind calber; the queue's copy is left as it is, a Pascal cross-check when calber returns), then the next ATTEND and attention benches. Adding it to the queue as a lane is a later decision, after reading what the planner would do with a fourth card.
- **D11. The one net's three questions** (from the one-net plan of 3 December), each going ahead on its recommendation:
  - the spec's base: the union of both sense sets, then the effective ones;
  - the hybrid gate everywhere: yes;
  - the decision rate: 0.1 s.
- **D12. G1, DECIDED (25 December): stop ATTEND.** Paul: "yes". The trial's setting was moved from the queue's `plan.json` `crucible.attend` to `crucible.ended.attend` (backup `plan.json.bak-20261225-before-attend-end`); boburner-cuda returns to the NEAR home after segment 2510. Gauntlet on its last three segments 0.819, 0.820, 0.818 against the NEAR islands' 0.822 to 0.841 (M0091 0.845); 0.811 on 5 December. Its island `crucible-world-hybrid-forest-nav-near-attend` is kept. To restart it, move the setting back.
- **D13. calber's CPU power limit** (CB2), once K5 has read its watts. *Recommended: about 95 W, the middle between Intel's 65 W and today's unlimited setting.*

---

## 3. The work, in order

The pair's work, in the order it should be taken. IDs from *Where the Tank Looks* (its Table XIII) are kept as they are there.

### 3A. The GPU line: attention, the census, the trial

- **The tests' film** (*Every Test, and What It Says About the Nets*, published 4 December, https://claude.ai/artifact/7Y3tr4fLp61nih9htLJu7U): its storyboard from the report's twelve tests and its two animated diagrams, stills first, by the film directive.
- **The attention film:** re-cut with E2's scene and the memory's T2 effect (`tools/report/attention_film.py`; the film directive). E2 is complete, and its one helpful cell was asked again by hand on saskatchewan: it helps T2 alone, and T3 sets the limit (the report's finding 6).
- **E2b. Sight and NEAR's range.** Sight 8 and 12, and NEAR 3 and 5, need a build flag the bench does not yet vary: a census build option, then a bench.
- **T1. The trial.** Read `plan/attend-trial.json` each day: a row a segment, with its generation, its yardstick and the gauntlet's mean. ATTEND makes about three quarters of NEAR's generations in the same time (1.36x).
  - **Morning of 5 December: four segments (2337 to 2340, 400 generations, 2.5 h each).** The champion's gauntlet 0.811, 0.805, 0.809, 0.802 and its yardstick 0.660, 0.657, 0.647, 0.624: flat to falling, under M0083's 0.843 (paired about −0.03 to −0.04, se 0.003). **The record was wrong until 06:25:** `attend_keep` took the first share by sorted name, and "M0083-..." sorts before "champion", so every row said 0.843, the reference's mean. Fixed in `tools/plans/treadcore.py` (copy, tested on the four gauntlets, copied in; the 06:30 pass ran clean), and the four rows corrected with a `corrected` note (backup `plan/attend-trial.json.bak-20261205-reference-mean`).
- **T2. The read at equal generations**, about 21 December: the gauntlet, the yardstick, E3, and the seconds a generation, each ± se.
- **G1.** Decided 25 December: ATTEND stopped (D12). W1 to W6 are not built.
- **R1. The trial's lab report and its film.**
- **M6.** On D8: rebase `rescore` onto `census-switches`, open its pull request, then run common random numbers on one island for a week against the other two.
- **N2. C7 and T3 won back in the NEAR home,** by task weights or a curriculum, not by taking senses away (N1). E2 adds that the anchor holds those two files only while its senses are exact.
  - **The whole gap is these two (5 December, every island's latest champion against M0083, item by item):** C7 0.945 for M0083 against 0.50 to 0.55 on the three NEAR islands and 0.30 on ATTEND; T3 1.000 against 0.81 to 0.83. The other 22 items are level, bar an island's own dip. The task lean is already 7 to 11 copies of each; and with `--task-p 0.5` only four warps a generation play a task, each warp one task, so C7 is still absent from many generations.
  - **D14, decided (5 December, ~07:00): "Test first".** Paul chose the test before any change to the net or the selection: can today's net relearn one item when every training game is that item? On saskatchewan's card by hand: its lane paused after segment 10 (`machine saskatchewan-cuda pause`), two copies of its island as segment 10 left it, its own binary, no migrants, `--task-p 1.0` with the tasks folder holding only C7 (run C7) or only T3 (run T3), four blocks of 50 generations each, the whole gauntlet against M0083 after each block (`~/fleet-sk2/c7t3/run.sh`, `times.txt`, `{C7,T3}/out-K/gauntlet.tsv`). **If it relearns them,** the net is big enough and the fix is in the selection (floors: a member under M0083 on C7 or T3 is no parent). **If not,** the net lacks something (perhaps a memory for holding ground and keeping range), and a change to it is justified. Then `machine saskatchewan-cuda resume`.
    - **D14 read (5 December, 09:55): neither relearns its item, and the net is not short of room.** The share of 256 runs, the island as segment 10 left it, then after each block of 50:

      | Run | C7 | T3 | the 24 items' mean | paired against M0083 |
      |---|---|---|---|---|
      | before (segment 10) | 0.457 | 0.828 | 0.814 | −0.029 ± 0.002 |
      | C7 alone, blocks 1–4 | 0.551, 0.602, 0.637, 0.633 | 0.750, 0.664, 0.234, 0.379 | 0.810, 0.769, 0.783, 0.790 | −0.033 to −0.074 |
      | T3 alone, blocks 1–4 | 0.473, 0.484, 0.441, 0.453 | 0.863, 0.863, 0.867, 0.867 | 0.732, 0.726, 0.762, 0.806 | −0.111 to −0.037 |
      | M0083 | 0.945 | 1.000 | 0.843 | |

      - C7 climbs 0.18 in 150 generations and stops at 0.63; T3 gains 0.04 in its first 50 and moves no more. The training score's mean flattens with them (C7 2.47, 2.50; T3 4.24, 4.25).
      - One item alone costs the others: C7's run lost T3 (0.83 to 0.23–0.38) and some of M0, M1 and M3; T3's run lost M2 (1.00 to 0.14, then 0.00) for 100 generations before it came back.
      - **Not the net's size.** M0083 is a 64-input net, and crucible widens it into today's 71-48-48-6 with the seven NEAR weights at zero, playing as it did (`crucible.cu` line 134). The 0.945 and the 1.000 in the gauntlet are played by a net of today's shape, so today's shape can hold them. The test's "if not" branch assumed otherwise; a bigger or different net is not shown to be needed.
      - **What it shows instead:** this population, by mutation and selection alone, does not find M0083's way through C7 and T3 in 200 generations, even with nothing else to learn. The way is in a different place in the weights. The likely next test is to give it M0083 (`--migrate` puts a champion into the population to be bred from) with the normal mix of tasks, and see whether the island keeps M0083's C7 and T3 while keeping its lead over M0083 in play (segment 10's exam: 0.55 wins against 0.36 losses).
      - **The run.** Both started at 06:56:21; block 1 ended at 06:57:49 and 06:58:29, and the script stopped there: it ran inside `cuda-run`, whose `bwrap --die-with-parent` killed it when the ssh shell that launched it closed (the crucibles already running were not its children in that sense and finished). The watcher's check for a dead run matched its own command line and never fired, so the card stood idle until 09:48. Blocks 2–4 ran from 09:48 to 09:54 with `cuda-run` around each crucible call only (`run.sh.v1` kept beside it). A block takes 1.5 min (C7) to 2.3 min (T3) with its gauntlet, not the 3 h first said. The lane stayed paused until Paul had seen this; on his word ("resume it") it was resumed at 09:57:26 and took segment 11 at once.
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

The card answers, copal-tm is the screen's view, and SK2 is done (4 December).
- **SK2b. A timed generation on the 4060 Ti.** SK2 is done (4 December, 19:22): census-anchor-1 by hand on saskatchewan gives the anchor's 24 files exactly as boburner did, and the census within the noise (the Alpine report's Table IV). What is not known is how fast it trains. It needs an island's state to play from, as the attend benches use boburner's: a copy of one, or a short fresh run on both a Pascal card and this one.
- **SK3. The report's film,** by the film directive.
- **SK4. The lane, on D10:** `python3 tools/machines.py ~/code/treadcore/build/queue/grove cuda-lanes add saskatchewan`. It adds a third row to the timeline, `saskatchewan-cuda`, and sets its `wrap` to `/usr/local/bin/cuda-run`, so its jobs run as `cuda-run bash -c JOB`. Ready since 21:34 on 4 December: Orrery's facts were from 16:04, before the install, and a probe now gives CUDA mode on, cuda-run and CUDA 12.9 (`cuda-lanes list`: "ready for a crucible lane"). Add it after M6's long run, or the queue's segments and M6 share the card. **Paul's word, 4 December 21:40: "add the cuda lane when M6 finishes". DONE:** M6 ended at 22:46:18, the lane was added at 22:47:39, and the planner gave it `x-saskatchewan-cuda-0000` (segment 0) at 22:48:36. It compiled for sm_89 inside `cuda-run` at nice 10. The island has no state on saskatchewan, so segment 0 starts a fresh population and catches up through the other cards' migrants. saskatchewan now has three rows on the timeline: two CPU lanes and `saskatchewan-cuda`. The two `bwrap` processes running since boot are copal-tm's `nvidia-smi dmon` and `pmon`, not jobs.
- **The two saskatchewan rows on the timeline are its two CPU lanes** (`saskatchewan` and `saskatchewan-2`, `lane_of` saskatchewan, caps cpu, fast, php). Paul asked on 4 December whether one was CUDA. Neither is: work run by hand on the card (M6, the benches) is outside the queue, and Orrery draws only the queue's lanes. Fixed the same evening in `tools/machines.py`: `cuda-lanes list` and the Machines status counted any lane of a machine as its crucible lane, so they said "crucible lane" for saskatchewan; and `cuda_ready` took `saskatchewan-2` for a machine of its own, so "Add the GPUs to crucible" would have given one card two crucible lanes once both were probed.
- **The nice remedy was wrong.** The CUDA shim report's first edition offered `nice -n 10` on saskatchewan's CPU lanes to speed a compile under load. Every lane has run at nice 10 since at least 20 November (`config.json`, `renice` at the job's start), and the 7 min 14 s compile happened with it in force. Corrected in the report (Section IX): the core's other thread, the caches and perhaps an E-core are what slow it, and the remedy is fewer queue processes during a build, or building once. treadcore.org's copy still has the old sentence, to be fixed in the next treadcore pull request.
- **SK5. Orrery.app rebuilt and reinstalled,** so the Machines screen shows the recipe's warning in red. The recipes themselves come from `machines.py` and are live already.
- **If it fails:** the fallback is Ubuntu 26.04 and `cuda-node.sh`, as on the other cards.

### 3D. The fleet and the queue

- **Q1, done 14 December** (see the step-through below): `tools/plans/board-check.py` runs to its end.
- **Q2. "host unreachable" requeues, the second cause.** The Mac closes the jobs' `cm-` masters itself. Check whether that survives a reboot (`tools/mac-ssh-watch.py`).
- **Q3. The timeline: "sent back" drawn apart from "failed".** Give it its own colour, with the reason in the tooltip ("sent back: host unreachable"), so a power cut no longer reads as a crash (`src/pipeline.rs` draws both red today). Then the tooltip's clock: keep the planner's seconds and round, so 07:13:08 reads 07:13.
- **Q4. Machines: probe on a schedule,** so firmware, kernels and drivers are read without a press.
- **Q5, done 18 December (treadcore 4472cea, in version arena-3):** a save goes to `island.state.part`, is flushed, the state before is kept as `island.state.prev` (a hard link), then one rename; same bytes as before; a save that cannot be written exits 1 and leaves the state as it was (checked on saskatchewan). Still open: the daily copy to the Mac. *As first written:* **crucible saves `island.state` atomically:** a temporary file, fsync, rename, and the previous state kept as `.prev`. A cut in the half minute after a save would otherwise lose an island's only copy, about 14 hours of a card's work. This is a treadcore change, in a pull request. Then a daily copy of each island's state to the Mac.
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

- **14 December: the step-through (the Mac's 63 GB, the flags, the proof, main).** Built, checked and live; every item was Paul's answer to one question. What is still open from it:
  - **Q10. Paul's commands, not yet confirmed run.** The second pack, for the proof, yardstick and bridge logs (about 8 GB; it clears the "working store over 20 GB" flag): `python3 -I tools/growth.py ~/code/treadcore/build/queue/grove pack-logs`. The misspelled names: `fleet-queue.py QUEUE machine xianjiang remove`, then `forget xianjiang` and `forget pukuki` (or the Forget button, once the app is installed). The archive's kit and its counts: `fleet-archive.py QUEUE kit`, then `fleet-archive.py QUEUE counts` (about a quarter of an hour, four packs at a time). The app, for the Forget button and the Growth page's limits: `make install`, then open Orrery again. Orrery at login, so the keeper starts after a reboot: System Settings, General, Login Items.
  - **Q11. A disc to burn.** `fleet-archive.py QUEUE disc` says when a disc of packs is full (23 GB) and which packs go on it; burn them with every other file in `archive/packs`, then `fleet-archive.py QUEUE burned FIRST LAST LABEL`. Nothing is removed from the Mac by either.
  - **Q12. yellowstone runs at 102 s a seed, its twins at 41, and sits at its 85 C limit.** Its fans and heat sink want a look. Until then a read of 240 seeds or more can take it past six hours (a read's limit is twelve since 14 December).
  - **Q13. macmini's dropped jobs** (five in five days, ssh exit 255, about three minutes lost a day). The cause is not known. The keeper now writes "at the drop:" into the job's log and its `requeued` event; read the next one.
  - **Q14, done (14 December, 12:07).** The planner's room is counted as the keeper counts its low water: what a working CPU machine could take (`in_hand()` in `tools/plans/treadcore.py`; `tools/plans/room-check.py`, 12 claims). On the live queue the old count read 47 against a share of 40 (room 0), the new 27 (room 13).
  - **Q15. The hard-coded `("jaguaribe",)` exception** in the planner's build gate, left as found.
  - **Q16. The first cause of the six failed "To main" presses of 13 December** is taken to be the six planners removing one another's worktree (the check reproduces it: six askers at once, none lands on the old planner). It was not seen directly: the old `approve` kept no reason. The next failure keeps its own.

  - **Q17. Switched by hand (built 14 December, live).** `hearth.py QUEUE machine NAME switch hand|never|packet`. calber, boburner and whitewolf are `hand`: no power-off is ordered, no packet is sent, and the hold asks a person ("Please switch off", "Please switch on"), each ask a `hands` flag that the hold ends itself. The five Raspberry Pis (ijssel, pukaki, skagerrak, yellowstone, zambezi) and columbia are `never`. `tools/hands-check.py`, 43 claims. Later the same afternoon (Paul: "whitewolf can switch itself off"; its wake packet was tried at 13:14:50 and not answered in 20 minutes): a third mark, `hand-on`, set on whitewolf: the hold switches it off whole, sends no packet, and asks only "please switch on"; a machine already rested lane by lane is switched off where it may be (`hands-check`, 55 claims). whitewolf is off and wants its button once. Open: onega and nasser are not marked (they have a power-off rule and no proof of waking, so the hold only pauses them, as before); an ask has no "not now"; copal's own fleet shutdown is not taught the marks.
  - **Q17b. A hand's switch-on is a person's word (14 December, 15:46, live).** Paul switched whitewolf on unasked at 15:20; it answered and stood out of the queue 22 minutes, until the hold's wait after a change ended and its rule for a machine that is on put it in (15:41:57). Now a `hand-on` machine that answers is put in the queue at the hold's first look, whatever the wait and the budget, and is not offered for switching off as "on and idle" (`tools/hearth_regulator.py`; `tools/hands-check.py`, 58 claims, the new one seen to fail on the hold of before). Not staged in a check: the old rule's switch-off of an idle machine in a room 100 W over.
  - **Q17c. whitewolf rests, it is not switched off (20 December, live).** On Paul's word whitewolf is marked `never`: when the room is warm its lanes pause and the machine stays on. The hold had powered it off on warm evenings and a person had to walk to its button. The 90 °F shutdown still powers it off. *Open:* prove that its onboard port wakes it by the packet; then `hearth.py QUEUE machine whitewolf switch packet` and `wol on` give the hold the whole machine again.
  - **Q17d. The Pilot keeps its bubble up; evolution paid by its own seats (20 December, live).** `tools/pilot-terms.py` found the Pilot out of lives by 300 s in 97% of games, 84% of deaths by strike drones: it never launched an interceptor. treadcore LR 172 (fdd9a0b) gives it the RuleBot's reflex: +5.31 +/- 0.65 a seat. Evolution runs with `fit=seat` are paid and judged by the net's own seats (spread 4.4 a seed against the team's 13), train at `secs=450` and are judged at `judge_secs=900`; an uncredited seat run goes again from its own start, so gains chain. r0435's follow run is the first. **Stopped 21 December, on Paul's yes:** seat evolution of the output layer did not learn. r0438 was credited +0.34 +/- 0.20, and the four runs from it read -0.11, -0.28, -0.56, -0.35 on the same judge seeds; on 64 fresh seeds r0442's net less center-038 read -0.23 +/- 0.38 at 450 s and -0.45 +/- 0.40 at 900 s. The judge and the training seeds had been the same in every run (the training read climbed 22.2 to 22.7 in each); now each seat run has its own (`es_seed0`, `es_judge0`; es-seat-check.py, 18 claims). r0443 read -0.32 +/- 0.18; r0444 was cancelled. The Pilot's gains came from what it can do (the air guard), not from training. *Open:* advance (-14 a seat), enemy pillboxes (-5.4), stages (-4.2) and building (-3.2), which the net cannot do.
  - **Q17e. Industry and island devalued; the reward to win them back (21 December, live).** Paul: "Devalue industry and island. Make some sort of reward such that the new island generation can keep up. Take this from both angles: merging and adapting to the new strengths." *Merging:* the line 2b1da4b (`ore_reach` 40 -> 17.28) read +0.38 +/- 0.05 past main over 21,600 seeds, ahead on nine maps of thirteen (fortressislesx +2.06, fortressisles2 +1.21, naval +1.14), and under on industry (-1.16 +/- 0.21) and island (-0.68 +/- 0.17); it was sent with `resolve` and is treadcore main. *The gate:* a map in `MAPS_DEVALUED` (industry, island: 3.0 a seat) no longer holds a line, a held-out read or a short read unless it falls more than its floor under. *Adapting:* `CATCH_UP` (industry, island: 0.25) adds a candidate's held-out gain on each map to its mean where candidates are ranked (auto promotion, `now`, the batch, `strongest`), about four times a map's own share. Both are set in plan.json (`maps_devalued`, `catch_up`; `{}` turns one off). `tools/plans/catch-up-check.py`, 13 claims. *Open:* whether the GPU islands' nets need their own reward for the new game.
  - **Q17f. The drills before the census (21 December, live).** From 14 to 21 December trial censuses took 2,044 machine-hours, 61% of the fleet's work; 337 of them (16%, 489 trials) went to trials whose base alarm is answered under 22 tiles (`answer_base` x `ping_defend_reach`), which the gauntlet's G37 refused every time one got that far (76 of 78 under 22 held; 217 of 219 at 22 or more through). A drill read takes 3 to 17 seconds; a trial's first census 6 minutes, and its reads on more. Now a new trial's census job reads the gauntlet first on its own dials, on the drills a guard read held at today's commit, and ends with `out/ID/drill-under.txt` and no census when one falls more than `FLOOR_GIVE` under; a gauntlet that fails to run stops nothing. Read-ons, held-out reads, the proof and a person's trials are as they were. One line of news a day says how many trials the drills kept from a census, by drill (`predrill_scan`). `PREDRILL = False` turns it off. `tools/plans/drill-census-check.py`, 15 claims. Found with it: `ore_reach` 12 fails G13, G14 and G17, so trials low on `ore_reach` are kept back too. Also: `rank()` falls back to the held-out mean, where `batch` had read `rank` straight (board-check).
  - **Q17g. A stack of small finds (21 December, live).** On 2b1da4b's first day 30 trials passed their sequential read and none their held-out reads: the sequential reads said about +1.1, the held-out reads (one of 376 seeds, +/- 0.58) +0.35, +0.32, +0.46, +0.29, +0.24, +0.36. Finds of +0.2 to +0.4 are what the dials hold now; one alone needs some 12,000 seeds to reach the held-out bar (z 2.5), and six reads are good to +0.6. Now the trials past their sequential read whose drills hold at today's commit, whose held-out reads pooled read over +0.1 with no map under, and that move no dial a stronger one moves, are put together (up to six, at least three) and adopted as one trial: its census and held-out reads at once, read on and judged like any. One stack each three hours, never the same twice, never a stack inside another; `STACK_MAX = 0` turns it off. `tools/plans/stack-check.py`, 12 claims. The first, w40992 (17:03): w40768 +0.93, w40624 +0.46, w40247 +0.35, w40694 +0.29, w40362 +0.11. *Read (22 December):* they did not add up. w40992's two held-out reads pooled read -0.22 +/- 0.44 over 800 seeds, where the five alone read +0.11 to +0.93. Overnight the line took three generations by the ordinary road: w40768 alone (r0445, b1714be), w41323 (r0446, e29680c) and w41649 (r0447, c3c00db). *Open:* whether one stack is bad luck or the dials work against each other; a second stack on today's line will say. If it reads under its parts too, set `STACK_MAX = 0`.
  - **Q18. The Dashboard (built 14 December, installed).** Queue, Dashboard (page 21, under Fleet): what wants a hand, and the last 24 hours a strip a machine. `tools/dashboard.py` writes its document (`dashboard-check.py`, 17 claims); the keeper's roster says `rest`, `switch` and `ask` (`roster-rest-check.py`, 12 claims); the Fleet page says "Rested by the heat hold" and offers Forget only on a machine a person removed. Open: whether the Queue should open on it (it opens on Fleet, as it has); the Timeline itself still draws a hold's rest like any pause.
  - **Q19. The planner's words are kept** (`QUEUE/plan/planner.log`; `multi.py QUEUE said [N]`; `tools/plans/said-check.py`, 16 claims). Open: the flags do not quote the log yet.
  - **Q20. Parliament Chess had stopped, and said nothing (found and started again 14 December, 14:13).** Paul asked: "Do we still have Parliament Chess simulations happening?" No: its last job ended on 27 November at 04:02. `QUEUE/parliament/plan.json` said `"continue": {"max": 40}` and forty generations were listed (g002 to g041), so `orrery-gen.php` had nothing it might ask for, and logged "it said nothing; 0 job(s)" at every pass for 17 days. Two generations were ever elected, g005 and g015. On Paul's word ("Let's double the generations") the limit is 80 (copy: `plan.json.bak-before-max80-20261214`); on 15 December, with g060 listed and about eighteen generations a day, it was raised to 120 on Paul's yes (copy: `plan.json.bak-before-max120-20261215`); g042 was listed at the next pass and its label jobs ran on calber. **Done 18 December:** `multi.py` flags a planner that gives no job for six hours (kind `idle`) and closes the flag when it asks again (`tools/plans/idle-check.py`, 10 claims); its first flag was Parliament Chess, at g121 against `max` 120 since 17 December 19:14. *Was open:* a planner at the end of its list should say so (the chess checkout is never edited in place: a flag from orrery's side, "a project that is on has asked for nothing in N days", would cover every planner); three jobs of November still stand in `QUEUE/running` (two `pc-prep2` and `pc-g012-gauntlet-008`).
  - **Q21. The room's cap is four jobs a lane, not two (corrected 14 December).** The morning's note "room for 22 against 37" came from a script of mine that multiplied by two. Measured by the planner's own rule: 44 against 37 at the morning's look (eleven lanes, the misspelled name among them), and 40 against 47 at 12:07, room for none. The report, its diagrams and the planner's two comments now say this; the commit message of c96b24bd still says 22. What stands as seen: no families read in four days, and the floor ended that at its first pass.
  - **Q22, done (15 December): the trailer told three things wrong.** Trailers called boburner's generation 188,300 "the newest champion" since that card left the NEAR home on 4 December: the film followed the island of the latest milestone, and now takes the champion written last, whichever island left it. The net's shape read "a net of > ," where the growth record holds "-". A generation asked for more than a day after its first read lost its reads and its held-out figure (r0373 and r0374 say "held out -"; r0374's was +1.12 ± 0.49): the chain is now read from the trial's first read. `tools/montage.py`; trailer 22 (r0375) is the first made so. The corner panels said 55 senses and four outputs whatever the net (it has 71 and six): they now say the net's own size, from the next film on; trailer 22 still shows the old labels. Open: only four of the six outputs are named there. Trailers 20 and 21 are left as they were made.
  - **Q23. Open: `boots.py` keeps a bad reading until the next boot.** Health said BAD for ten days over saskatchewan's `island.state`: 22,257 zeroed blocks, read on 5 December at 13:14, the minute the file was being written. The live file had none (15 December), and `boots.py QUEUE check --host saskatchewan --force` cleared it. A harmed island should be read again before it is said.
  - **Q24. The restart that loses nothing (Paul, 15 December: "Can we program that into Orrery, and the fleet manager: restart after the job is done? Is there a way to ensure that even if it does not come back up, the files are synced?"). BUILT.** A restart now goes: the jobs in hand end; the disks are flushed; the files the machine alone holds (`keep` in config.json: each `island.state`) are copied to `QUEUE/keep/MACHINE/` and compared by sha256; the reboot; the files read again, and put back from the copy if one changed; the CPU lanes work; the card's lane waits until `nvidia-smi -L` answers. No copy, no reboot. One machine is away at a time; a lane that rested before rests after; in a `restart-all` one that does not come back right calls off the rest. `tools/safe-restart-check.sh` (13 claims); **Restart every machine** on the Queue page.
  - **Q25. Open: the same copy before a power-off.** The heat hold switches machines off, and `shutdown` does, without it; a crash or a cut gives no warning at all. *Recommended: the copy after each island segment, which covers all three, at 150 to 200 MB a segment.*
  - **Q26. Open: `tools/heat-check.sh` fails on the committed code** ("where drop said running, not queue"), the same before Q24 as after it.
  - **Q27. Every script under one password (Paul, 15 December: "Is there a way to run all scripts available to that fleet member, entering the password only once? ... both Alpine and Ubuntu. And reboot."). BUILT: `sh tools/fleet-round.sh MACHINE...|all`.** Each machine is probed; the update and each setup made for its system and not there yet are chosen (`machines.py QUEUE everything NAME --dry` says which, and why not the rest); every password is asked for first, in a row; the steps run with the terminal let go; then the queue's Restart (Q24). `alpine-cuda` and `listener` only by `--with`. Proved in Alpine 3.24 and Ubuntu 24.04 containers (`tools/fleet-everything-check.sh`) and with stand-ins here (`tools/fleet-round-check.sh`); not yet on a machine of the fleet. Open: a button for it in Orrery.
  - **Q28. Open: saskatchewan's restart stuck (15 December, 19:22).** Its `doas -n /sbin/reboot` was taken, and `/sbin/openrc shutdown` then slept with no child and no service stopped. Its first restart since CUDA mode went on (4 December). The reason is in `/tmp/why.txt` there, if it was asked for before the process was ended.
  - **Q29. Done 31 December: Parliament Chess's planner held every past job in memory.** `orrery-gen.php`'s `jobs()` opens each of the queue's chess jobs at every pass: 15,956 of them, 101 MB of PHP's 128 MB, and about 720 more a day. From 28 December 17:14 it failed at every pass (1,642 passes, "Allowed memory size ... exhausted" at line 472) and chess stood for three days. Done: its command in `QUEUE/config.json` carries `-d memory_limit=1G` (copy: `config.json.bak-before-php-memory-20261231`), and it asked for work again at 18:42; `multi.py` now counts a failed pass toward the `idle` flag, with what the pass said (`idle-check.py`, 12 claims). In the chess repository (84759ec, pushed): `jobs()` keeps the six fields a pass reads, and 16,039 jobs are held in 19 MB, not 101; `styles` and `scalars` answer to the byte as before. g270 was elected at the first pass that ran, the first champion since g059.
  - **Q30. Done 31 December: the flags of the week.** The `push` flag of 30 December was raised 79 seconds after the Mac's boot and nothing closed it: `flags.py` closes one when a later check passes (`flags-check.py`, 88 claims), and the check keeps the first line of git's answer, the cause, not the last. Promotions r0451 and r0453 failed the brain's tests because each candidate set `w_defend_ground 0.1875` under the floor of 28 December (0.75): `strongest()` leaves out a candidate outside today's `RANGES`.
  - **Q1, done (14 December).** `board-check.py` runs to its end again: it did not know the telemetry and flags chores, and two of its dates had passed out of the 14 days the fine bins are kept.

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
- **HT8. Full tilt's account leaves out the machines it adds.** On 4 December it put saskatchewan, bosporus and xinanjiang in the queue at 20:08, and its printed account and `plan.json`'s `full.did` named only the two lanes it resumed, so it read as if it had done nothing for them. List every add and wake in `did`.
- **HT9. The hold's heat capacity for the hours: DECIDED (Paul, 6 December: "yes. move hp.", on option (b)): `hearth.py QUEUE set c 10`, set that evening.** The budget's slope term uses 10 MJ/°C; the rise's bound against a warming probe keeps the fit's C; `set c unknown` returns to the fit's. Proved in `tools/hearth-hold-check.py` (three new claims, 67 in all). Watch the next days for overshoot: a larger C answers the room's slope harder. *The Soak* (6 December, `docs/hearth-soak-lab-report.md`) read full tilt's hot night, last night's cut to 360 W and this morning's climb.
  - The daily fit's C, 6.85 MJ/°C, is scored ten minutes ahead. Scored 1 to 12 hours ahead, with UA, P0 and the sun kept, one store gives 12.3 MJ/°C (13.2 on the whole record); last night by hand gives 11.6 to 12.2 (τ 50.5 h).
  - Two stores (the room 11.3, the walls 59 to 163 MJ/°C, H 336 W/°C; τ 7.5 h and 15 to 37 days) predict the held-out night and morning to 0.13 °C rms, against 0.87.
  - The choices (report §VIII): (a) keep 6.85; (b) the slope term's C about 10, the best at one to three hours; (c) 12.3 to 13.2; or two stores in the hold, claims first (HT5). Also a morning P0: the morning needed about 270 W more than the balance counts.
  - Still open: two stores in the hold (claims first, HT5), the weather lag's τ, and a morning P0.
- **HT11. `tools/hearth-check.sh` fails on the committed code:** `KeyError: 'outside.ksea.c'` at its line 228. The ladder's proof still expects SeaTac's probe; the default station has been Boeing Field (KBFI) since 27 November. Found 6 December; not caused by `set c`.
- **HT10. Indented equations run together on the pages.** `tools/report/md.py` keeps fenced blocks only, so the 4-space blocks of `docs/hearth-house-lab-report.md` (sections II and XII) render as one paragraph each. Fence them, as *The Soak* does, and rebuild.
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

### 3H. orreryq.com: shorter, more projects, the reports organized (planned 22 December)

Paul, 22 December: "Can we get a high-level review of things linkable from the orreryq.com web page, and update it? By that I mean: create shorter snippets with links, shorter explanations, more projects, more collection and organization of the lab reports. Plan the work."

**The review (22 December).**
- **The landing page (`index.html`)** last changed 7 December and is 1,869 words long. Its "Tonight" strip dates from early November (r0220, M0020 elected, "nine machines, twelve lanes"), so it no longer describes the fleet. Its five report cards date from 30 October to 5 November.
- **The list (`docs/reports.html`, 102 KB)** is one long page, grouped only by which repository a report came from (orrery 78, treadcore 9, check-ins 116, treadcore.org). It has no topics, no filter and no search, and the summaries vary from one line to a paragraph.
- **Missing from the list:** four December reports, because `collect.py` has not run since 15 December: Nine Days Unattended, its overview, the Pi rack and CPU evolution.
- **The series (`docs/series.html`, 175 KB)** groups reports by topic in watch order. It is good, but heavy as a first page.
- **Links:** none of the 458 local links on the four pages is dead.
- **Projects:** only Orreryq, treadcore and Copal are linked. Paul has 14 other public repositories, none mentioned: parliamentchess, radbeeper, copal-tm, chancerycursive, mailhop, codexofconquest, birdshot, urfinkel, ascitty, linux-antiquity, leanengineer, staticstream, articlesalad and quadrf. Private repositories (bluray, trendcatcher, paulricheson) are never listed.

**The work, in order.**
- **SW1. One catalog** (`docs/catalog.json`), written by `collect.py`. Each report gets an entry with:
  - its title, short title, date, project and shelf;
  - a snippet of 25 words or fewer, taken from its TL;DR or written in `CARDS`;
  - links to its page, Markdown, film, read-along and YouTube kit, where each exists.

  Every page below is drawn from this catalog, so a report is written once and shows up everywhere.
- **SW2. Shelves:** about ten topics, with every report assigned to one:
  - the queue and the planner;
  - the brain and the nets (treadcore, crucible, attention, one net);
  - game design;
  - Parliament Chess;
  - the machines (calber, CUDA, Alpine, the Pi rack, firmware, storage, network);
  - incidents (power cuts, the orange queue, the unattended days);
  - Hearth;
  - the console;
  - films and voices.

  A report with no shelf is a check failure.
- **SW3. A short landing page** of 600 words at most:
  - two lines on what Orreryq is;
  - a **Now** strip, written from the queue each time `collect.py` runs: the last 24 hours' generations, how busy the fleet was, and what is on main and on the line;
  - a **Projects** grid: one card each, with a line and its links;
  - **Start here:** three reports;
  - **The shelves:** each shelf's three newest reports, then "all N".

  The long explanation moves to the guide (`docs/index.html`), which the page links.
- **SW4. The library** (`docs/reports.html`, rebuilt):
  - each entry on one line: the date, the title, the snippet, then links to read, watch, listen and the Markdown;
  - a filter by project, shelf and month, and a search box over the catalog in plain JavaScript (no libraries);
  - treadcore's check-ins folded into one section.
- **SW5. A page per project** (`docs/projects/NAME.html`): what the project is in three sentences, where it stands, its repositories, and its reports and films on a timeline. The first set:
  - Orreryq;
  - treadcore, with crucible;
  - Parliament Chess;
  - Copal, with copal-tm;
  - Hearth;
  - radbeeper;
  - the machines and the Pi rack.

  An **Other projects** list gives each other public repository its GitHub description and a link.
- **SW6. A short overview a shelf:** about 300 words per shelf, linking to its reports, as the Nine Days Unattended overview does for its report. This comes after SW1 to SW5.
- **SW7. `tools/report/site-check.py`** fails on any of these:
  - a dead local link;
  - a report with no snippet or no shelf;
  - a snippet over 25 words;
  - a Now strip older than two days;
  - a lab report missing from the catalog.

  `all.sh` runs it after `collect.py`.
- **SW8. Publishing:** commit to orrery main, and GitHub Pages serves it at orreryq.com. Paul is asked before the push.

**Built 22 December (SW1-SW5, SW7):** `tools/report/front.py` writes `docs/catalog.json` (113 reports: orrery 78, treadcore 8, Copal 26, Parliament Chess 1, with treadcore's 118 check-ins and 36 treadcore.org posts listed beside them), the landing page (`index.html`, a Now strip from the queue and the line), the library (`docs/reports.html`, filter and search, the state kept in the link) and seven project pages (`docs/projects/`). Every snippet is written by hand in `tools/report/snippets.json`, 25 words at most. The old landing page is kept whole as `docs/about.html`. `collect.py` runs `front.py`; `all.sh` runs `tools/report/site-check.py` (12 claims) after it. The series' 23 Copal links into the deleted `report-forms` branch were dead because Copal\'s clone had not been pruned; it was, and `series.py --build` now links them to copallinux.org. *Open:* SW6 (the topic overviews); the Now strip is only as fresh as the last push.

**For Paul:** which public repositories go under Projects, and which only under Other projects. (Now: seven project pages; the other 11 public repositories a line each; private ones never.)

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
- **14 December, the archive and the queue (each asked once):** pieces of held-out reads, proof, yardstick and bridge logs are all packed after a day; every pack is kept, on Blu-ray discs of 25 GB, in a folder that describes itself (`tools/archive-kit`); two limits, 20 GB on the queue's working store and a disc on the archive; `forget NAME` unenrolls a machine; Add refuses a name that never answered, with `add anyway`; a flag when no proof is asked for 6 hours; a failed "To main" keeps its reason and raises a flag; the merge of pieces moves their logs; what was played is tallied as it is packed; a rest by the heat hold raises no stranded flag; a read's limit is 12 hours; Orrery opens at login. Later the same day: the queue's room counted as the keeper counts it; calber, boburner and whitewolf switched by hand, with asks ("Ask for calber too"); the Raspberry Pis and columbia never switched; the planner's words kept; a hold's rest shown as the hold's; a Dashboard.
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
