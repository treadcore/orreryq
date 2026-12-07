# How Orrery Is Used: Use Cases From Its Own Logs

The material for the lab report "How to Use Orrery". It is gathered, not written up: each use case is what the logs on this Mac show Orrery doing, with counts and dates. The numbers are in `usage.json` beside this file.

## How These Were Counted

- **The record.** `~/code/treadcore/build/queue/grove/events.jsonl`, 242,703 lines from 28 October 2026 09:34:56 to 7 December 2026 15:16:00 (a copy frozen at that time), which is 41 days. Beside it: the hearth controller's `hearth/hold.log` and `hold.tsv`, the 4,352 files in `flags/`, the 361 runs in `runs/`, `archive/`, `keeper.log`, `chat/`, `~/.copal/fleets/grove`, and the git log of `~/code/orrery`.
- **Who acted.** The log names the hand only for acknowledgments and purges. The rest is inferred:
  - **the hearth controller** is credited with a machine event that falls within 60 seconds of a line in its own log naming that machine (an add within 90 minutes after its wake), or within 2 minutes of full tilt being switched on. `hold.log` carries times without dates; the dates were rebuilt from the clock passing midnight, and the rebuilt last day is 7 December, as it should be.
  - **the keeper** is credited with what it writes by itself: a removal after a Finish, an automatic restart, an acknowledgment of a stranded job, a purge by its chores.
  - **a person** is everything else: Paul at the console, or Claude in a session typing the same verb at his word. The log cannot tell those two apart. The acknowledgments that say so were by "claude" (3) and "orrery session, Paul: fix it and resume" (2), and the git log records many queue changes made "on Paul's word".
- **Weeks** are ISO weeks, Monday first: 26 Oct, 2 Nov, 9 Nov, 16 Nov, 23 Nov, 30 Nov, and 7 Dec, which is one partial day.

## The Actors

| Actor | What it is | What it did, in counts |
|---|---|---|
| **Paul, the operator** | the person at the console (`Orrery.app`, `orrery --gui`) | 474 actions in 127 sittings on 29 of the 41 days (with Claude's, below) |
| **Claude in a session** | the pair, running `tools/fleet-queue.py` and its verbs at Paul's word | counted with Paul's; named in 5 acknowledgments and in the 3 December "jobs stopped" record |
| **The keeper** | `tools/fleet-queue.py QUEUE start`, the one process that hands out work | 98,302 jobs started; 55 starts of its own |
| **The planner** | `tools/plans/multi.py` (treadcore and Parliament Chess), read fresh every pass | 30,262 passes; 268 runs asked by itself (rotation 164, auto 89, clone 15) |
| **The fleet machines** | 17 lanes on 11 machines, CPU and CUDA | 97,189 jobs done, 8,735 machine-hours |
| **The hearth controller** | `tools/hearth.py` in act or full mode, through the queue's own commands | 517 machine moves since 17 November |

By origin, the 361 run files are: rotation 164, person 91, auto 89, clone 15, and Do it now 2.

## The Use Cases

### UC1. Let the fleet run by itself

- **Actor:** the keeper, the planner and the fleet machines. Paul only watches.
- **Trigger:** a lane comes free; the jobs a CPU lane could take fall under the low water mark (7); a step of a chain comes back and asks for the next.
- **Steps in Orrery:** none by a person. The keeper runs from `fleet-queue.py QUEUE ensure`, from the keeper switch in every page's header, or by itself when the console opens (autostart). It hands each free lane its next job over ssh, gathers every machine's record every 300 s (sync) and runs the chores every 60 s. A person watches Queue → Fleet, Queue → Pipeline → Timeline and the Hit Parade.
- **What the logs show:**
  - 98,302 jobs started and 97,189 done, 8,735 machine-hours, on 17 lanes; jobs were done on every one of the 41 days.
  - 30,262 planner passes and 9,920 syncs.
  - Done by kind: weights (the census's first reads and read-ons) 77,192 in 6,050.6 h; crucible island segments 9,658 in 2,326.7 h; censuses 5,372; builds (prepare) 1,309; Parliament Chess labels 1,236 and gauntlets 1,029; families 532; gauntlets 424; recordings 192; promotions 63.
  - Done per week: 11,484, 28,931, 19,664, 13,355, 11,405, 11,366. The count fell after the first week of November, but the machine-hours did not: 663, 1,663, 1,692, 1,603, 1,400, 1,567. The jobs grew longer.
  - The busiest day was 2 November, with 5,110 jobs done; the most machine-hours were on 20 November, 286.5 (counted on the day each job finished).
  - 321 jobs failed on a machine (232 of them weights jobs); 321 more failed because a job they waited for failed.
  - The lanes, by jobs done: macmini 23,626; saskatchewan 15,180; boburner 13,019; calber 8,691; whitewolf 6,661; jaguaribe 5,512; columbia 5,295; saskatchewan-2 5,284; calber-cuda 4,251; bosporus 3,162; whitewolf-cuda 3,138; boburner-cuda 2,218; mac 848; nasser 149; saskatchewan-cuda 81; xinanjiang 70; boburner-2 4.
- **Example:** On 28 October at 09:34:56 the keeper started (pid 53543). At 09:34:57 the planner added 2 jobs, and at 09:34:59 the builds `prep-saskatchewan-ea336a6` and `prep-boburner-ea336a6` started; at 09:35:22 it added 14 more. On 7 December at 15:06:39 saskatchewan-2 finished `e36605` after 260.7 s and started `w33404` in the same second.
- **Outcome:** the fleet works around the clock without a person. Its quietest full day was 31 October, with 1,140 jobs done.

### UC2. Promote what holds, in auto mode

- **Actor:** the planner in auto mode, and the keeper. Paul approves by hand only as an exception.
- **Trigger:** a trial passes both held-out reads and becomes a candidate.
- **Steps in Orrery:** auto mode was switched on once, on 28 October at 14:12. Results → Candidates lists what may become a generation; Queue → Runs has Accept (`approve RID`); Do it now (`now`) promotes the strongest current candidate.
- **What the logs show:**
  - 87 promotion runs: 82 asked by auto mode, 3 by a person, 2 by Do it now. 63 promotion jobs were done and 23 failed.
  - 43 generations of the line are archived (0001 to 0043, in 61 entries).
  - One promotion was approved by hand: `r0178`, on 4 November at 18:24.
  - The bridge shipped one learned net to the game: `M0030-calber-cuda-g290500`, on 13 November at 11:39 (commit 1f23ff0).
- **Example:** Run `r0370` is "promote grove/w31870", asked on 5 December at 06:39:44 "by auto". Trailer 17, of that generation, was made on 6 December at 21:49 ("trailer 17: w31870, 30 s").
- **Outcome:** promotion is unattended: 82 of 87 were asked by the planner.

### UC3. Pause and resume one machine

- **Actor:** Paul (or Claude at his word). Since 17 November the hearth controller makes most of these moves (UC7).
- **Trigger:** a machine is wanted for a test or a repair; a lane misbehaves; a run must wait.
- **Steps in Orrery:** Queue → Fleet (or Projects), the machine's Pause or Resume button; the verb `machine NAME pause|resume`. A pause lets the job in hand finish and starts nothing new.
- **What the logs show:** a person paused 23 times (31 Oct to 5 Dec) and resumed 30 times (31 Oct to 5 Dec). The hearth controller paused 112 times and resumed 127 times.
- **Examples:**
  - On 31 October at 12:26:15 and 12:26:16, five machines were paused within two seconds (jaguaribe, whitewolf, columbia, nasser, boburner), while the Mac's lane was removed and macmini and xinanjiang were added. They were resumed from 13:14 to 13:16.
  - On 5 December at 06:54:02, saskatchewan-cuda was paused for the D14 test. At 09:57:26, on Paul's "resume it", it was resumed and took segment `x-saskatchewan-cuda-0011` in the same second.
- **Outcome:** the job in hand always finishes, and the lane waits until it is resumed.

### UC4. Take a machine out and bring it back: Finish, Remove, Add

- **Actor:** Paul. The keeper completes a Finish. Since 17 November the hearth controller uses Finish to power machines off.
- **Trigger:** maintenance (firmware, a card, a cable), a machine that runs hot or fails, a machine going away, or a new machine joining.
- **Steps in Orrery:**
  - Queue → Fleet: **Finish, then out** (from 8 November) lets the jobs in hand end, then the machine leaves for the bench; **Remove** puts the job in hand back on the queue and leaves at once; **Add** brings a machine back from the bench or from `machines.json`.
  - Machines → Machines: probe, apply a recipe, join.
  - The verbs: `machine NAME finish|remove|add|stop`, `machine NAME cpus N`, `forget NAME`.
- **What the logs show:**
  - By a person: 22 Finishes (8 Nov to 5 Dec), 10 Removes at once (31 Oct to 5 Dec), 21 Adds (31 Oct to 5 Dec), 2 machine stops (each sending its job back), 4 CPU limits, and 2 machines forgotten (nasser and xinanjiang, 6 November).
  - The keeper completed 156 Finishes, a median 7.0 minutes after the request and at most 110 minutes. The keeper dropped a lane no longer in `config.json` 215 times.
  - By the hearth controller: 139 Finishes and 139 Adds.
- **Examples:**
  - On 8 November at 17:23:00, saskatchewan was set to Finish. The keeper removed it at 17:23:47 ("finished the jobs in hand"), and it was added back at 17:28:11.
  - On 20 November, xinanjiang was limited to 1 CPU at 20:57:45, set to Finish at 20:58:00, and left at 21:01:55. nasser was stopped at 21:02:20, then set to Finish and removed at 22:31.
- **Outcome:** no job is lost. A machine on the bench keeps its lanes as they were and comes back with Add.

### UC5. Ask for work, or take it back

- **Actor:** Paul; Claude in a session (the 2 December placement reads were made for the treadcore session).
- **Trigger:** a question to read (a trial's census, a placement test), an idle lane, or queued work that is no longer wanted.
- **Steps in Orrery:**
  - Queue → Runs: pick a kind, fill its fields, and Ask (`new KIND k=v`); Cancel (`cancel RID`); `runs` lists each run and how it ended.
  - The **Plan now** button (`plan-now`): the keeper asks the planner for work at its next beat.
  - Queue → Pipeline → Queued shows what waits. `stop-job ID` takes one job out: a queued job leaves the queue; a running job is stopped at the next beat.
- **What the logs show:**
  - 92 runs asked by a person, in 30 sittings, from 28 Oct to 3 Dec: census 56, placement 15, train 3, promote 3, and 2 each of parts, record, gauntlet, switches, tune, spsa and roundrobin. By week: 46, 27, 0, 0, 0, 19. No run was asked by hand between 4 November at 13:41 and 2 December at 16:11.
  - 10 runs canceled (30 Oct to 2 Nov); 44 presses of Plan now (29 Oct to 3 Dec), 28 of them in the first week.
  - 64 queued jobs stopped, in 8 sittings (1 Nov to 4 Dec), 51 of them on 6 November; 2 running jobs stopped (`h0267` on 30 October, `w12765` on 6 November).
  - On 3 December at 14:02, 9 weights jobs of the old line were stopped together when game 13 reached main (treadcore 42ba12d). No tool writes that event; it was written by hand in a session.
- **Examples:**
  - On 28 October at 09:58, eight runs were asked in the same minute, one of each kind, `r0001` to `r0008` (a 4-seed census named "castle8-test", parts, switches, spsa, tune, gauntlet, record, roundrobin).
  - On 6 November at 10:07:54 and 10:07:55, fifteen queued island segments were stopped (`x-boburner-cuda-1433` to `1437`, `x-whitewolf-cuda-2284` to `2288`, `x-calber-cuda-3270` to `3274`), and the planner was asked for work at 10:08:04.
  - On 2 December from 16:11 to 18:50, fifteen placement runs (`r0346` to `r0360`, files p1, p2 and p3, 20 runs each) were asked for the treadcore session, followed by four censuses (`r0361` at 19:52 to `r0365` on 3 December at 14:03).
- **Outcome:** the planner turns each run into jobs at its next pass, and one stopped job stops nothing else.

### UC6. Read and acknowledge flags, and rehome stranded jobs

- **Actor:** Paul at Results → Flags; the keeper, which clears stranded flags itself; the flags sweep in the chores; Claude now and then.
- **Trigger:** a red lamp on a page's rail; a flag that needs a person.
- **Steps in Orrery:** Results → Flags, **Acknowledge** or **Acknowledge all**; the verbs `flags` and `ack ID|all --by NAME`. Acknowledging a stranded job (one pinned to a paused or removed machine) rehomes it: it is unpinned to whatever lane fits, or keeps its pin when only that machine can run it.
- **What the logs show:**
  - 4,352 flag files. 916 needed a person, and none of those is open. The other 3,411 are progress notes, which stay open by design. By kind: crucible 891, stranded 463, bridge 440, candidate 408, run 285, guard 271, host 200, rotation 170.
  - 28 acknowledgments by a person: 18 presses of Acknowledge all (247 flags) and 10 single ones; by "operator" 18, "user" 5, "claude" 3, and "orrery session, Paul: fix it and resume" 2.
  - 430 by the keeper ("no longer stranded", 3 Nov to 7 Dec); 233 cleared by 114 sweeps since 24 November.
  - 26 jobs unpinned (24 to 26 Nov) and 6 kept on their machine (2 and 6 Dec). Every one fell in the same second as an Acknowledge all.
- **Examples:**
  - On 28 October at 13:10, "acknowledged all, by operator": 16 flags.
  - On 24 November at 16:28:57, Acknowledge all (6 flags) unpinned five queued island segments, `x-calber-cuda-4048` to `4052`, from `host:calber-cuda` to `cpu`. saskatchewan took `4048` and failed it at 16:30:03, and the keeper switched auto-restart off at 16:30:13. Since 26 November an island segment keeps its pin on acknowledgment, which is the "job kept" event (5 on 2 December at 21:36).
- **Outcome:** every flag that needed a person was answered.

### UC7. Hold the room's temperature with the fleet's heat (the hearth)

- **Actor:** the hearth controller. Paul sets the mode, the target and the rules.
- **Trigger:** the room against its target of 26.7 °C (80.1 °F), read about every 5 minutes, with a wait between changes; the ceiling at 27.2 °C (81 °F).
- **Steps in Orrery:** Queue → Heat → Hearth: the target's buttons, **Act**, **Full tilt** and **Back to advise**; the menu's Fleet → Regulate Temperature; the verbs `hearth mode act|full|advise|off`, `hearth target C` and `hearth set KEY VALUE`. The controller acts only through the queue's own commands: pause, resume, finish and power off, wake by the packet, and add.
- **What the logs show:**
  - 12 mode changes, all by a person: act 7 and full 5. Act was first set on 17 November at 16:40. Full tilt ran from 18 Nov 16:32, 28 Nov 20:31, 2 Dec 16:21, 3 Dec 10:19 and 4 Dec 20:08; act was last set on 5 December at 20:11.
  - The controller made 517 machine moves from 17 Nov 12:15 to 7 Dec 15:07: 112 pauses, 127 resumes, 139 Finishes to power off, and 139 Adds. By week: 132, 214, 152, and 19 on the partial day. A person made 39 machine moves in the same weeks.
- **Examples:**
  - On 4 December at 15:55:05 its log says "AT THE CEILING and not falling, 67 W to shed: calber finishes its task and is switched off", and the queue's events say "machine finishing calber" in the same second, then "machine removed calber, finished the jobs in hand" at 16:41:25. The plan records this removal as a Finish, then out, and the log shows the hearth asked for it.
  - On 7 December at 15:07:12: "too cold and not rising, 235 W to add: whitewolf-cuda takes work again", and "machine resume whitewolf-cuda" in the same second.
- **Outcome:** since 17 November the hearth has made 517 of the 556 machine moves, and the room is held by the fleet's watts.

### UC8. Cool a hot machine (the heat guard)

- **Actor:** the keeper.
- **Trigger:** a machine at its limit: its own `hot_c`, or what its sensor calls high (never above 90 °C), or 85 °C; a card at 85 °C. Temperatures are read every 120 s.
- **Steps in Orrery:** none by a person. The machine finishes the job in hand, takes nothing new and says "cooling" until it reads 8 °C under its limit. A person watches Queue → Heat, Watch → Lab, or `temps [now]`.
- **What the logs show:** 319 "hot" from 15 November (nasser 178, calber 105, xinanjiang 20, saskatchewan 16) and 315 "cooled". 230 rests after a dropped connection (cool-off: macmini 62, boburner 26, calber 26). 113 heat flags. Hot per week, from the week of 9 November: 1, 75, 40, 197, 6. The week of 30 November had 197, with full tilt on 2, 3 and 4 December.
- **Examples:** On 15 November at 14:05:18, "hot calber: CPU 88 C, its limit 86", and at 14:18:14, "cooled calber after 12.9 min: CPU 67 C, card 66 C". On 7 December at 15:09:27 calber cooled after 6.2 minutes (CPU 65 °C, card 63 °C).
- **Outcome:** the guard costs time, not jobs.

### UC9. Ride out a lost machine or a power cut

- **Actor:** the keeper; Paul only opens the console.
- **Trigger:** ssh to a machine fails; the house loses power.
- **Steps in Orrery:** none, unless the Mac is off. An unreachable lane waits and is probed each minute, and its job goes back on the queue. After a cut, opening Orrery starts the keeper unless a person stopped it (autostart), and Settings → After a cut says what the cut did (`cut.json`, `tools/boots.py`); a new kernel or driver is accepted there.
- **What the logs show:**
  - 438 "host unreachable" and 415 "host back"; 549 jobs put back for an unreachable host. The lanes most often unreachable: saskatchewan 103 times, calber-cuda 55, boburner-cuda 49, columbia 43. Put back per week: 35, 6, 285, 177, 0, 46.
  - From 15 November, the keeper stopped a put-back job's leftover process on the machine where it had run, 102 times.
  - Four returns after a cut, each started by autostart: 18 Nov 13:47 (4 jobs put back), 18 Nov 14:08 (4), 30 Nov 20:35 (7; quiet since 17:20) and 5 Dec 10:16 (12). The cut of 8 November (21:02 to 05:49) came before this record; the keeper started 8 times that day.
- **Example:** On 5 December the queue was quiet from 10:14:10, the Mac booted at 10:15:12, and at 10:16:45 the console's autostart ("the console opened and no keeper ran") started the keeper (pid 974). It put back 12 jobs, among them the island segments `x-boburner-cuda-2342`, `x-calber-cuda-4366` and `x-saskatchewan-cuda-0011`.
- **Outcome:** the work resumes with no action but opening the console.

### UC10. Change the keeper's code without losing jobs

- **Actor:** Claude in a session (edits a copy, tests it, copies it in); the keeper; Paul through Restart.
- **Trigger:** a new `fleet-queue.py` on disk, or Settings → Keeper → **Restart**.
- **Steps in Orrery:** the keeper sees its own file change and restarts, handing its running jobs to the new keeper. Settings → Keeper → Restart, or the verb `restart`, does the same on request. Since 4 November the console's verbs live in `fleet-verbs.py`, so a new button no longer restarts the keeper.
- **What the logs show:**
  - 55 keeper starts: 38 restarts for new code on disk, 4 presses of Restart (30 Oct, 4 Nov, 5 Nov, 20 Nov), 4 returns after a cut, 2 by Resume, 1 asked from outside, 5 with no notice, and the first. Starts per week: 12, 28, 6, 3, 2, 4.
  - Up to 4 November at 21:37:50, 136 jobs were put back because the keeper restarted for new code, 80 of them on 4 November.
  - From 4 November at 21:39:12, 275 jobs were handed over in 27 restarts and adopted by the new keeper, none run twice.
  - The planner failed 31 times, 27 of them on 8 November, and not since 12 November.
- **Examples:** On 4 November at 21:39:12, Restart was pressed, 11 jobs were handed over (`h0741`, `e8560`, `e8566` and 8 more), and the new keeper adopted `e8566` on calber (pid 96847). On 4 December at 16:14:21, "keeper restarting: new code on disk (bf54cbdc921a, was f4e76fbfbab0)"; 6 jobs were handed over, and the new keeper (pid 2061) started at 16:14:37.
- **Outcome:** since 4 November a change to the keeper costs no work.

### UC11. Restart machines after updates

- **Actor:** the keeper (auto-restart); Paul.
- **Trigger:** a kernel installed but not running; packages that ask for a boot; a driver mismatch.
- **Steps in Orrery:** Queue → Fleet, **Restart** (from 8 November: reboot after the job in hand, or now); Settings → After a cut to accept a new boot; the verbs `machine NAME restart [now]`, `restart-all` and `auto-restart on|off`.
- **What the logs show:**
  - 10 restarts: 7 by auto-restart (15 Nov five times, 18 Nov, 24 Nov) and 3 by hand (24 Nov columbia; 4 Dec at 03:01, calber and whitewolf). Each machine was back in 72 to 316 s.
  - A person switched auto-restart on twice (15 Nov 12:06, 24 Nov 11:27). The keeper switched it off twice (18 Nov 14:57, 24 Nov 16:30), each time because saskatchewan failed a job after its restart. It is off now.
- **Example:** On 15 November the keeper restarted one machine at a time: columbia at 12:06 ("kernel 6.18.63-0-lts is installed, 6.18.60-0-lts runs"), back at 12:14 after 113 s; then saskatchewan at 12:30, boburner at 12:52 and calber at 13:57; and whitewolf at 14:44, back at 15:07 after 253 s.
- **Outcome:** machines take their updates without a person at each one, until a failure after a restart stops it.

### UC12. Steer the search and the projects: values, holds and assignments

- **Actor:** Paul decides; Claude often types.
- **Trigger:** generations too slow or too noisy, a decision about a dial, or a machine wanted on another project.
- **Steps in Orrery:** Queue → Pipeline → **Values** (`tools/fleet-tune.py QUEUE KEY VALUE|default`), live at the next plan with no restart. **Projects**: a machine on or off a project (`assign NAME PROJECT on|off`). Settings → Ranges holds the decrees, which only Paul makes.
- **What the logs show:** 24 value moves in 8 sittings (1 Nov to 24 Nov), 9 of them back to the default; 1 hold released (13 Nov 08:56, "w_pos_fortify is no longer held"); 14 project assignments (31 Oct to 26 Nov), 12 for crucible and 2 for Parliament Chess.
- **Examples:**
  - On 1 November at 10:40: "ease_now is 2.6 errors at the next plan".
  - On 13 November, ten values were moved between 07:42 and 09:06 (`ease_max` and `ease_now` to 0.5, `far_share`, `clone_every_h`, `settle_gens`, `anchor`, `trade_gain`, `held_reads`, `generation_every_min`, `temper_every`), and nine went back to their defaults at 09:48. That day boburner-cuda was taken off crucible at 08:56 and put back at 10:14 (Paul: "please. turn it back on.").
- **Outcome:** the search is steered without touching code or restarting anything. No value was moved after 24 November.

### UC13. Keep the disks clear and the films coming (the chores)

- **Actor:** the keeper's chores; Paul for Purge and Drop.
- **Trigger:** main moved, so old builds go; the nightly pack of game logs; a recording no one reads; five new milestones (a montage); two new generations of the line (a trailer); a new GPU generation (footage).
- **Steps in Orrery:** Results → **Growth** (Measure, **Purge**); Results → **Recordings** (Keep, **Drop**, Re-record); Results → **Montage** (Make, watch it made, play); Results → **Videos**. The verbs are `growth`, `recordings`, `montage` and `videos`, in `fleet-verbs.py`.
- **What the logs show:**
  - 129 purges. The chores ran 126 (97 "main moved: builds pruned", 29 nightly packs of game logs), freeing 151.0 GB. A person ran 3: two presses of Purge on 24 November (4.1 GB and 45.3 GB) and the pack Paul asked for on 6 November ("pack all but 1 day"), run on 7 November at 06:47 (13.6 GB).
  - 24 recordings dropped (150.2 GB) and 1 read, from 4 to 13 November.
  - 18 montages (4 to 28 Nov; montage 1 was made twice) and 17 trailers (6 Nov to 6 Dec, a mean of 31.9 s; trailer 1 was made twice).
  - 69 GPU milestones filmed in 884 clips, and 65 films in `orrery/output`.
- **Example:** On 4 November at 08:49:22 the first purge ("main moved: builds pruned") freed 45.3 GB over eight machines, 17.9 GB of it on calber and 17.0 GB on whitewolf. Montage 18 was made on 28 November at 08:01: 6 chapters, 192 s.
- **Outcome:** the disks are kept and the films made with almost no hand: 126 of 129 purges were the chores'.

### UC14. Stop or shut down the whole fleet (the first four days)

- **Actor:** Paul.
- **Trigger:** the queue's first days: a test to end, a night to power down.
- **Steps in Orrery:** the switches in the Training view and on Queue → Fleet; the verbs `stop-adding`, `resume-adding`, `stop-now`, `shutdown-now` and `resume`.
- **What the logs show:** Stop now 7 times, Stop adding 3, Resume adding 4, Shutdown now 2 and Resume 2, all from 28 to 31 October and none since. Per-machine and per-project buttons came on 31 October (the commit "Buttons for each machine and project, and a queue that can be resumed"), and per-machine actions took their place.
- **Example:** On 30 October at 22:14:11, Stop now began stopping the running jobs, 8 of them by 22:14:48. Shutdown now followed at 22:14:37: jaguaribe and calber powered off at 22:15, and boburner-cuda was left running ("no poweroff in config.json"). On 31 October at 14:04:10, a second Shutdown now powered off 3 machines (2 of them already unreachable) and left 4 lanes running. Resume at 18:01:19 started the keeper again (pid 1789).
- **Outcome:** the fleet-wide stop is no longer used. Since 31 October a person has always acted on one machine or one job at a time.

## How It Is Actually Used

- **Almost everything runs unattended.** Unattended: 98,302 jobs; 30,262 planner passes; 9,920 syncs; 82 of the 87 promotions; 164 rotation runs; 430 stranded flags cleared by the keeper and 233 by the sweep; 319 heat cutbacks; 549 jobs put back from lost machines; 275 jobs handed across keeper restarts; 126 of 129 purges; 18 montages and 17 trailers; and since 17 November, 517 machine moves by the hearth controller.
- **A person acts in sittings, not all day.** There were 474 person actions in 127 sittings (actions under 30 minutes apart), on 29 of the 41 days.
  - By hour, the most actions came at 16:00 (59), 12:00 (53), 18:00 (48) and 13:00 (43); 345 of the 474 fell between 09:00 and 18:59, and 15 between 23:00 and 05:59.
  - By weekday: Friday 137, Wednesday 92, Sunday 91, Saturday 48, Tuesday 41, Thursday 36, Monday 29.
  - The busiest days were 6 Nov (56), 1 Nov (51), 2 Dec (37), 15 Nov (35) and 13 Nov (32).
- **Hands-on fell as the fleet learned to run itself.** Person actions per week: 145, 109, 69, 32, 49, 70. The first two weeks were for building and testing: 46 and 27 runs asked, 28 presses of Plan now in week one, and all 18 fleet-wide stops and resumes. From 17 November the hearth took over the machine moves (132, 214 and 152 a week).
- **What a person does most:**
  1. machine moves, 106 in all (pause 23, resume 30, finish 22, remove 10, add 21);
  2. runs asked, 92;
  3. queued jobs stopped, 64;
  4. Plan now, 44;
  5. acknowledgments, 28, which also unpinned 26 jobs and kept 6;
  6. values moved, 24;
  7. project assignments, 14;
  8. hearth mode changes, 12.
- **Some things were tried and left.** Fleet → Chat was used once, on 30 October, for test messages only. Approve by hand was used once (4 November). The fleet-wide stops were last used on 31 October. Since the keeper's handover of 4 November, a restart for new code has cost no jobs.
- **Two things that need a look.**
  - A lane named `xianjiang` sits in `config.json`. Its name does not resolve (`machines.json`: "could not resolve hostname"), and it has never run a job. It was added at full tilt on 4 December at 20:08 and again by hand on 5 December at 13:34; the machine that ran jobs is `xinanjiang`, now on the bench.
  - `keeper.log` holds three lane-thread crashes from the flag-id race, fixed on 8 November.

## Commands and Screens Most Used

| Screen (button) | Verb | By a person | By the keeper, planner or hearth |
|---|---|---|---|
| Queue → Fleet (Pause, Resume, Finish, Remove, Add, Restart) | `machine NAME pause\|resume\|finish\|remove\|add\|restart\|stop\|cpus` | 106 moves, 3 restarts, 2 stops, 4 CPU limits | hearth 517 moves; keeper 156 removals after Finish, 7 restarts |
| Queue → Runs (Ask, Cancel, Accept) | `new KIND k=v`, `cancel RID`, `approve RID` | 92 asked, 10 canceled, 1 approved | planner 268 runs (rotation 164, auto 89, clone 15) |
| Queue → Pipeline → Queued | `stop-job ID` | 64 queued and 2 running jobs stopped | none |
| Plan now (Queue) | `plan-now` | 44 | 30,262 planner passes in all |
| Results → Flags (Acknowledge, Acknowledge all) | `flags`, `ack ID\|all --by NAME` | 28 (247 flags by Acknowledge all), 26 unpinned, 6 kept | keeper 430, sweep 233 |
| Queue → Pipeline → Values | `tools/fleet-tune.py QUEUE KEY VALUE\|default` | 24 values, 1 hold released | none |
| Projects | `assign NAME PROJECT on\|off` | 14 | none |
| Queue → Heat → Hearth (Act, Full tilt, Back to advise) | `hearth mode act\|full\|advise\|off` | 12 | hearth 517 moves |
| Settings → Keeper (Restart) | `restart`, `auto-restart on\|off` | 4 Restarts, auto-restart on 2 | 38 restarts for new code; auto-restart off 2 |
| Results → Growth (Purge), Recordings (Drop) | `growth`, `recordings` | 3 purges (63.0 GB) | 126 purges (151.0 GB); 24 recordings dropped (150.2 GB), the hand not logged |
| Results → Montage, Videos | `montage`, `videos` | not logged by hand | 18 montages, 17 trailers |
| Header keeper switch; Settings → After a cut | `ensure`, `autostart` | the console opened 4 times after a cut | 4 autostarts |
| Training view / Queue switches | `stop-adding`, `stop-now`, `shutdown-now`, `resume` | 18, all from 28 to 31 Oct | none |
| Fleet → Chat | none | once, 30 Oct, tests | none |
