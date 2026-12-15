# Nine Days Unattended: A Misspelled Machine, a Folder in the Way, a Queue That Read Full, and a Hand Asked for What Only a Hand Can Do

*Paul Richeson · Lab Report — IEEE Format · 14 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Fable 5.2) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/plans/treadcore.py` (the planner: `unreachable`, `replay`, `line_proof`, `family_share`, `in_hand`, `merge_pieces`), `tools/plans/multi.py` (the planners' words kept), `tools/fleet-queue.py` and `tools/fleet-verbs.py` (the keeper: `hold_rests`, `hold_says`, `forget`, `add anyway`, `drop_note`), `tools/growth.py`, `tools/fleet-archive.py` and `tools/archive-kit/` (the pack and the archive that stands alone), `tools/hearth.py` and `tools/hearth_regulator.py` (switched by hand), `tools/flags.py`, `tools/dashboard.py`, `src/dashboard.rs`, `src/training.rs`; the checks named in Section VII; `docs/flags-14dec.html` (the morning's diagram and story); orrery commits c96b24bd and 69f111ab on the branch `step-through-14dec`; treadcore main 32556a2.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(unattended/form/seal.html)

**TL;DR.** Four faults that each ended well kept the fleet's queue from its main work for nine days without a word: a misspelled machine name, a leftover folder, a queue that read full, and a pack that skipped the largest logs. On 14 December 2026 each was mended with a check, the line's proof read z = 5.57 against a bar of 3.0, six generations reached main, and machines the queue cannot switch are now asked for by hand.

**Question.** Why did a system that raises flags, keeps health checks and restarts itself go nine days without its main work, and say so little?

**Summary.** Forty flags stood on the fleet's queue on the morning of 14 December 2026, and thirty-six of them were one false sentence. A machine name spelled wrong, xianjiang, had held the line's proof since 5 December. Once the gate opened, the proof read +1.10 ± 0.20 a seat over 4,000 seeds, z = 5.57 against a bar of 3.0, and a plain folder left at plan/line-replay kept six generations off main until the planner's resolve landed them on treadcore's main, commit 32556a2, in twenty-six seconds. The queue had counted 37 jobs when only fifteen were work, so no generation had been promoted since 10 December. The Mac held 63 GB of logs against a limit of 40; the first pack took 345,269 logs and freed 24.7 GB. Every fault was a pass that ended well. Nineteen checks were written and two were mended. In the afternoon calber and boburner were marked as switched by hand, whitewolf as switched on by hand, and the five Raspberry Pis and columbia as never switched; the heat hold now asks a person, and a Dashboard shows the asks.

!html(unattended/form/films.html)

<!-- /form:front -->

**Abstract.** On the morning of 14 December 2026 forty flags stood on the fleet's queue, and thirty-six of them were one false sentence. Behind them the queue had not done its main work for nine days. A machine name spelled wrong had held the line's proof since 5 December; when the proof was read at last, at +1.10 ± 0.20 a seat over 4,000 seeds, a plain folder left in the planner's way kept six generations off main; a queue that counted work no machine could take read "full" for four days and promoted nothing; and the Mac's disk held 63 GB of logs the nightly pack did not know how to pack. Every one of these faults ended well each time it ran: no program crashed, no pass failed, and so nothing was said. This report tells how each was found, what was changed, and the checks that prove the changes. It then tells what the afternoon added: machines that are switched by hand, an ask to a person in place of an order to a machine, and a Dashboard to show the asks. The work was done as questions, one at a time, each answered by Paul before anything was built.

*Index Terms*: fleet queue, silent failure, proof of a line, git worktree, backlog accounting, archive, wake-on-LAN, human in the loop, dashboard.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Many computers in one house play a game, over and over, to learn which ideas win. A helper program hands out the turns, and it keeps a list of the computers' names. One day a name was written wrong. The helper waited for that computer to say it was ready, and it never did, because it was not there. Then a box was left in a doorway, a to-do list looked full when it was not, and the tidy-up at night skipped the biggest boxes. Nothing broke, so nobody was told. We mended each one, and we taught the helper to say why it is waiting. Some computers cannot switch themselves on. For those the helper now shows a person a picture of a power button, and says please. (Figs. P1 and P2.)

!html(unattended/form/pass1.html)

**For everyone.** Seventeen computers play the game treadcore against itself, and each change that proves better is carried forward as a generation. A keeper hands out the jobs, and a planner decides what the jobs are. For nine days the main work stopped and nothing said so. The planner waited for a machine whose name, xianjiang, was a misspelling. When the proof was read at last it passed, but a folder left behind by six presses of one button kept the result off main. A queue that counted work no machine could take read full for four days. And the nightly pack skipped the largest logs for five weeks. Each fault was a pass that ended well, and each was mended with a check that fails on the old tool. In the afternoon the machines that the queue cannot switch were marked, and the heat hold now asks a person, on a new Dashboard, to switch them. (Figs. P3 and P4.)

!html(unattended/form/pass2.html)

**For the engineer.** The planner's gate was a conjunction: ask for the proof only when the line is built on every name h in the queue's list. One name that never answered, xianjiang, kept it false for nine days. Now h counts only if it answered within 30 minutes, and a flag is raised when t − t₀ ≥ 6 hours, where t is now and t₀ is when a proof was last asked. The proof is z = μ ÷ se, where μ is the mean gain a seat and se is its standard error: +1.10 ± 0.20 over 4,000 seeds gave z = 5.57 against a bar of 3.0. The queue's room is room = max(0, 4n − q), where n is the working machines and q the queued jobs a working machine could take: 27, where the old count read 47. An ask to switch off needs every clause: marked hand, rested whole, no job in hand, still answering, and its draw P ≥ 15 watts. (Figs. P5 and P6.)

!html(unattended/form/pass3.html)

<!-- /form:passes -->

## I. The question

<!-- form:map1 -->

!html(unattended/form/map1.html)

<!-- /form:map1 -->

Paul, 14 December 2026: "Look at the results for the flags. Acknowledge them. Draw a diagram and a story. We need to fix this program, make it run consistently. What needs to change? Suggestions?" The fleet is seventeen machines, this Mac among them, that play the game treadcore against itself, read which changes to its brain win, and carry each proved change forward as a generation [1]. One program, the keeper, hands out the jobs. Another, the planner, decides what the jobs are, and it runs once every few minutes. A flag is a sentence the queue raises for a person to read.

<!-- form:s1 -->

!html(unattended/form/s1.html)

<!-- /form:s1 -->

<!-- form:g1 -->

!html(unattended/form/g1.html)

<!-- /form:g1 -->

The question of this report is narrower than "what was wrong". It is: why did a system that raises flags, keeps health checks and restarts itself go nine days without its main work, and say so little? The answer found is the same in four places. Each fault was a pass that ended well. A planner that asks nothing, because a gate is closed, has not failed. A proof that does not land, and prints why to a stream nobody keeps, has not failed. A queue that reads full has nothing to report. A pack that skips what it does not know has packed everything it knows.

<!-- form:s2 -->

!html(unattended/form/s2.html)

<!-- /form:s2 -->

<!-- form:g2 -->

!html(unattended/form/g2.html)

<!-- /form:g2 -->

<!-- form:b1 -->

!html(unattended/form/b1.html)

<!-- /form:b1 -->

Then, in the afternoon, Paul asked for more: "And more, if it's a good idea. We are here to improve and record improvements, even small. Document and report." And, of the machines: "The Raspberry Pis, a series of computers, don't support power off and on and wake-on-LAN. Add a way to disallow wake-on-LAN and powering off; instead show an icon asking the user to please turn off or on certain devices. Perhaps a dashboard that shows a summary of the timeline, and these types of user confirmations." Sections V and VI are that work.

<!-- form:g3 -->

!html(unattended/form/g3.html)

<!-- /form:g3 -->

## II. How the work was done: one question at a time

<!-- form:map2 -->

!html(unattended/form/map2.html)

<!-- /form:map2 -->

Paul set the method in two sentences. "Present them as questions ... I need stepping through all actionable items. Let's do them one at a time." And, at first: "I will run the script; give me a script to run, the CLI." So every change began as one question with two to four answers, one of them recommended, and nothing was built until he chose. He did not always take the recommendation: for reads that ran past six hours he chose a limit of twelve hours over sending long reads to fast machines, and he chose to have the Forget button built the same day.

<!-- form:s3 -->

!html(unattended/form/s3.html)

<!-- /form:s3 -->

<!-- form:g4 -->

!html(unattended/form/g4.html)

<!-- /form:g4 -->

Each change was then made in a copy, never in the tool the queue was running. A check was written that fails on the old tool and passes on the new one, and the old tool was run against it to see it fail. Only then was the file copied into place. The planner and the tools run fresh from the working tree at every pass, so a change to them is live at once. The keeper is one long process, and it restarts itself when its file changes, handing its running jobs to the new process: it did so twice this day, at 11:51:37 with eleven jobs and at 12:33:50 with twelve, and no job was lost.

<!-- form:s4 -->

!html(unattended/form/s4.html)

<!-- /form:s4 -->

<!-- form:g5 -->

!html(unattended/form/g5.html)

<!-- /form:g5 -->

<!-- form:b2 -->

!html(unattended/form/b2.html)

<!-- /form:b2 -->

At first anything that acted on the live queue was given to Paul as a command to run. By midday he gave those back, each by its own question: "You install it now", "You run resolve now", and all four of the commands left over. The rule that held throughout is that a question comes before an act on the queue, and the act is reported with what it said.

<!-- form:g6 -->

!html(unattended/form/g6.html)

<!-- /form:g6 -->

## III. Four faults that ended well

<!-- form:map3 -->

!html(unattended/form/map3.html)

<!-- /form:map3 -->

<!-- form:s5 -->

!html(unattended/form/s5.html)

<!-- /form:s5 -->

### A. A gate that waited for a name

On 5 December at 13:34 a machine named `xianjiang` was added to the queue. There is a machine named xinanjiang; `xianjiang` is a misspelling and resolves to nothing. The planner will not ask for the line's proof until the line is built on every machine, and it asked every name in the queue's list. One name never answered, so the gate never opened. The last proof before this day was read on 4 December at 20:32. Six generations, r0367 and r0369 to r0373, stood on the line, and main stood at commit 2dcff0b.

<!-- form:g7 -->

!html(unattended/form/g7.html)

<!-- /form:g7 -->

Nothing failed. The planner's pass ended well each time; it had simply nothing to ask. Meanwhile a second fault made noise in the wrong place: the check that a promotion's values had reached every machine was wrong three ways, and it raised the same false sentence thirty-six times. A person reading forty flags read thirty-six of those and four others, and none of the forty said "the proof has not been asked for nine days".

<!-- form:g8 -->

!html(unattended/form/g8.html)

<!-- /form:g8 -->

<!-- form:b3 -->

!html(unattended/form/b3.html)

<!-- /form:b3 -->

The change: a machine that has not answered for half an hour no longer holds the gate (`unreachable`, 30 minutes); the propagation check says only what is true; a new flag is raised when a line stands and no proof has been asked for six hours; Add refuses a name that has never answered, unless it is told `add anyway`; and `forget NAME` takes a name off every record. The two misspelled names, xianjiang and pukuki, were forgotten at 12:00, and the three builds queued for them were stopped.

<!-- form:s6 -->

!html(unattended/form/s6.html)

<!-- /form:s6 -->

<!-- form:g9 -->

!html(unattended/form/g9.html)

<!-- /form:g9 -->

### B. A proof that passed, and a folder in the way

With the gate open, the proof was read over the morning: five rounds of 800 seeds, pooled. It read +1.10 ± 0.20 a seat over 4,000 seeds, which is z = 5.57 against a bar of 3.0. The line had earned main. It did not go.

<!-- form:g10 -->

!html(unattended/form/g10.html)

<!-- /form:g10 -->

<!-- form:b4 -->

!html(unattended/form/b4.html)

<!-- /form:b4 -->

To put a line on main the planner replays the line's commits onto main in a scratch git worktree, a folder named `plan/line-replay`. On 13 December at 20:14:14 the To main button had been pressed six times in a few seconds. Six planners ran at once, each removed the others' worktree, and one left the folder behind as a plain folder of two files. From then on `git worktree add` answered "fatal: already exists", every replay failed, and the planner printed "the line does not replay" and ended well. The keeper keeps a pass's words only when the pass fails. So the sentence that explained everything was printed at every proof for a day and read by nobody.

<!-- form:g11 -->

!html(unattended/form/g11.html)

<!-- /form:g11 -->

The change: a replay has a worktree of its own, named for its process, and first clears any left by an earlier one that is more than ten minutes old; a proved line that does not land raises a flag that says why; and a failed To main keeps its reason. Then, on Paul's word, the planner's own `resolve` was run at 11:56:29. In twenty-six seconds treadcore's main moved from 2dcff0b to 32556a2, six promotions. The source tree of the new main is 962807ecaf30, the same tree the proof had read on the line.

<!-- form:s7 -->

!html(unattended/form/s7.html)

<!-- /form:s7 -->

<!-- form:g12 -->

!html(unattended/form/g12.html)

<!-- /form:g12 -->

### C. A queue that read full

No generation had been promoted since r0373 on 10 December at 20:41. Thirty-eight candidates had passed their held-out reads. Thirty-six of them waited on one short job, the families read, a minute of one machine for eight candidates. No families read had been asked for since 10 December at 21:29.

<!-- form:g13 -->

!html(unattended/form/g13.html)

<!-- /form:g13 -->

The planner gives the families read half of the queue's room, and the room is four jobs a working machine less what is already queued. It counted every queued job that was not a GPU's. Of the 37 it counted, 19 were the background job's pieces, which a machine takes only when it has nothing else, and 3 were builds pinned to the two misspelled names. Fifteen jobs were work. The room's cap is four jobs a lane. At the morning's look that was 44, for eleven lanes with the misspelled name among them, and 37 were counted: room for seven, of which the families read gets half of what the pass's other jobs leave. With one lane fewer the cap falls under the count: on the live queue at 12:07, with ten lanes, the old count read 47 against a cap of 40, and there was no room at all. The heat hold had rested six machines at the room's ceiling in those days, which made the cap smaller and the count no smaller. What was seen is that no families read was asked for in four days, and that a floor ended that at its first pass. The count at each pass of those days was not seen: the planner's words were not kept then.

<!-- form:g14 -->

!html(unattended/form/g14.html)

<!-- /form:g14 -->

<!-- form:b5 -->

!html(unattended/form/b5.html)

<!-- /form:b5 -->

The first change was a floor: the families read gets two jobs a pass whatever the queue holds. Five families jobs went out at 11:31 for 39 candidates, and by 11:42 all five were back, with 640 verdicts on record. The second change, in the afternoon, was the count itself: the room is counted against what a working machine could take, by the rule the keeper has used for its own low-water mark since 5 November [2]. On the live queue at 12:07 the old count read 47 against a cap of 40, room for none; the new count read 27, room for 13.

<!-- form:s8 -->

!html(unattended/form/s8.html)

<!-- /form:s8 -->

<!-- form:g15 -->

!html(unattended/form/g15.html)

<!-- /form:g15 -->

### D. A pack that did not know a piece

The Mac's queue held 63 GB against a limit of 40. A nightly job packs the game logs of finished reads into the archive and removes the originals once each pack is read back and proved. It knew a read by its job's name. On 5 November the held-out read had been split into pieces so that four machines could share one [2]; a piece's name is not a read's name, and the read made of the pieces has no job at all. So for five weeks the largest logs on the disk were the ones the pack did not see.

<!-- form:g16 -->

!html(unattended/form/g16.html)

<!-- /form:g16 -->

The change: pieces and the reads made of them are packed once the read is a day old; the proof's, the yardstick's and the bridge's logs are packed once they are out of the proof's pool; the merge of pieces moves their logs where it had copied them; and the one limit became two, 20 GB on the working store and a flag each time the archive fills a 23 GB disc. The first pack took 345,269 logs and freed 24.7 GB. The second took 46,457 logs and freed 8.5 GB.

<!-- form:g17 -->

!html(unattended/form/g17.html)

<!-- /form:g17 -->

<!-- form:b6 -->

!html(unattended/form/b6.html)

<!-- /form:b6 -->

The archive was also made to stand alone, because Paul means to burn it to Blu-ray and take it off the Mac: "It needs to be file-based ... with maybe a data block description and a retrieval script. In this folder, place its own documentation." The folder now carries a README, a description of every field of a log, checksums, a list of contents, and `retrieve.py`, which reads a pack back with no repository beside it. And each pack is tallied as it is packed, so what the fleet has played can be counted without unpacking 117 GB.

<!-- form:s9 -->

!html(unattended/form/s9.html)

<!-- /form:s9 -->

## IV. Two smaller findings, and one that was not a fault

<!-- form:map4 -->

!html(unattended/form/map4.html)

<!-- /form:map4 -->

Two reads had died at the six-hour limit, e38926 of 240 seeds on yellowstone and e39188 of 390 seeds on skagerrak. Neither was hung. The machines differ by a factor of nearly eighty in seconds a seed: macmini 1.3, boburner 2.2, saskatchewan 3.0, whitewolf 5.2, columbia 6.2, onega 23, the four-core boards about 41, nasser 56, and yellowstone 102, which runs at its 85 °C limit and two and a half times slower than its twins. A read's limit is now twelve hours. yellowstone's fan and heat sink want a look.

<!-- form:s10 -->

!html(unattended/form/s10.html)

<!-- /form:s10 -->

<!-- form:g18 -->

!html(unattended/form/g18.html)

<!-- /form:g18 -->

macmini dropped five jobs in five days with ssh's exit 255, each one and a half to five minutes into the job, with nothing in any log. Its cause is not known. The keeper now writes what the connection was at the moment of the drop into the job's log, so the next one says something.

<!-- form:g19 -->

!html(unattended/form/g19.html)

<!-- /form:g19 -->

<!-- form:b7 -->

!html(unattended/form/b7.html)

<!-- /form:b7 -->

Ten flags said a job was stranded on a machine that was paused; they were raised at 07:21 and 07:32, after the forty. Every one was the heat hold's own doing: at the room's ceiling it rests a machine, and brings it back when the room cools [3]. A rest by the hold is not a stranding, and it raises no flag now. But one of them was real underneath. calber was switched off by the hold at 07:47, was sent its wake packet at 10:49:42, and did not answer. It had hung at its power-off, the sixth time in 47 power-offs on record. A machine that hangs there never reaches the state a packet wakes it from. It waited for a finger on its button.

<!-- form:s11 -->

!html(unattended/form/s11.html)

<!-- /form:s11 -->

<!-- form:g20 -->

!html(unattended/form/g20.html)

<!-- /form:g20 -->

## V. What only a hand can do

<!-- form:map5 -->

!html(unattended/form/map5.html)

<!-- /form:map5 -->

That is the case Paul's sentence about the Raspberry Pis describes. Some machines cannot be switched by the queue: a board with no clock to wake by stays down until its plug is pulled and put back, and calber goes down one time in eight in a way no packet mends. The heat hold already kept one rule here: it switches off only a machine proved to wake by the packet, and pauses the lanes of any other. What it lacked was a way to say "never this one", and a way to ask.

<!-- form:g21 -->

!html(unattended/form/g21.html)

<!-- /form:g21 -->

Each machine now may carry a mark. `switch hand` and `switch never` both mean that no power-off is ordered and no packet is sent, by the hold, by full tilt or by a person's button. A machine marked `hand` is also asked about. When the hold has rested it whole, it has no job in hand, it still answers and it still draws fifteen watts or more, the hold asks a person: "Please switch off whitewolf: the heat hold has rested it and it still draws about 67 W doing nothing." When the room wants the heat back and the machine is off, it asks: "Please switch on." Paul chose the machines: calber, boburner and whitewolf by hand; the five Raspberry Pis and columbia never.

<!-- form:s12 -->

!html(unattended/form/s12.html)

<!-- /form:s12 -->

<!-- form:g22 -->

!html(unattended/form/g22.html)

<!-- /form:g22 -->

That list was corrected within the hour. Paul: "whitewolf can switch itself off." It can: it has a power-off rule. Whether it wakes was not known, so on his word it was tried. At 13:13:20 whitewolf, rested and with no job in hand, was ordered off, and twenty seconds later it no longer answered. At 13:14:50 the wake packet was sent to the address on record. Twenty minutes later it had not answered. So whitewolf carries a third mark, `hand-on`: the hold switches it off as it does a machine that wakes, sends it no packet, and asks a person only for the half a hand must do, "please switch on". A machine the hold had already rested lane by lane is now switched off too, where it may be, and no longer left to draw its idle watts.

<!-- form:g23 -->

!html(unattended/form/g23.html)

<!-- /form:g23 -->

<!-- form:b8 -->

!html(unattended/form/b8.html)

<!-- /form:b8 -->

An ask is confirmed by the machine and not by a button. The hold reads every machine at each look, five minutes apart. When a machine it asked to have switched off is not read at two looks running, the ask is over, and the hold writes "thank you" in its log. When a machine it asked for answers again, the same. If the room changes its mind first, the ask is withdrawn. A "done" button would be a second account of the same fact, and the first time it was pressed without the switch, the page would call a machine off that was drawing sixty watts.

<!-- form:s13 -->

!html(unattended/form/s13.html)

<!-- /form:s13 -->

<!-- form:g24 -->

!html(unattended/form/g24.html)

<!-- /form:g24 -->

The first ask ever raised was wrong, and it is worth telling. At 12:17:35, ninety seconds after the marks were set, the hold asked for boburner to be switched off: "it still draws about 178 W doing nothing." It was not doing nothing. A paused lane finishes the job it has in hand, and boburner's card was ending a segment of the ATTEND trial. A person who had obeyed would have cut a running job. The rule was missing a clause; the ask now waits until no job is in hand, the check has two more claims, and at 12:22:55 the hold withdrew its own ask with the reason.

<!-- form:g25 -->

!html(unattended/form/g25.html)

<!-- /form:g25 -->

## VI. The Dashboard

<!-- form:map6 -->

!html(unattended/form/map6.html)

<!-- /form:map6 -->

![Fig. 1. The Queue's Dashboard, drawn from the live queue at 12:35 on 14 December: one ask with the power mark, two rows of flags, and the last 24 hours a strip a machine.](unattended/dashboard.png)

The Dashboard is a new page of the Queue, under Fleet. It answers one question first: does anything want a hand? An ask is drawn as a picture before it is a sentence. The power mark, a ring broken by a bar, stands at the left: amber and dark for "switch it off", green and lit for "switch it on". Beside it are the two words and the machine's name, large; the hold's whole sentence is under them. Under the asks are the flags a person must read. Flags that say the same thing of different jobs are one row with their number, so five segments stranded on calber's card are one line and not five.

<!-- form:g26 -->

!html(unattended/form/g26.html)

<!-- /form:g26 -->

Below that is the day: each machine's last 24 hours as 24 cells, greener the more of the hour it worked, with a rule through a cell where it was switched off. It is the Timeline's own day, read from the planner's bins, and summed to the hour. The page measures nothing and decides nothing. Every figure on it is another tool's, read from the file that tool keeps, because a dashboard that worked a figure out again would be a second opinion of it.

<!-- form:s14 -->

!html(unattended/form/s14.html)

<!-- /form:s14 -->

<!-- form:g27 -->

!html(unattended/form/g27.html)

<!-- /form:g27 -->

<!-- form:b9 -->

!html(unattended/form/b9.html)

<!-- /form:b9 -->

![Fig. 2. The Fleet page the same minute: "Rested by the heat hold" where it said "Paused", "PLEASE SWITCH IT OFF" on whitewolf, "it wants its button" on calber, and Forget only on the machine a person removed.](unattended/fleet.png)

The Fleet page changed with it. A machine the hold had rested used to read "Paused: takes nothing until Resume", and one it had switched off read "Removed", with the new Forget button beside it. Both read as a person's doing. The keeper's roster now says whose rest it is, and the page says so: "Rested by the heat hold", "Switched off by the heat hold: it wakes it when the room wants its heat", and for calber, "it did not answer its packet: it wants its button". Forget is offered only on a machine a person removed.

<!-- form:s15 -->

!html(unattended/form/s15.html)

<!-- /form:s15 -->

The planner's words are kept now as well. Every planner's stderr goes to `plan/planner.log`, a line a line, and each pass leaves a line of its own with its seconds and its jobs, so a silent pass is on the record as silent. The first lines kept read "plan treadcore: it said nothing; 5 job(s) in 55.6 s".

<!-- form:g28 -->

!html(unattended/form/g28.html)

<!-- /form:g28 -->

## VII. The checks, and what the fleet has played

<!-- form:map7 -->

!html(unattended/form/map7.html)

<!-- /form:map7 -->

Every change has a check that was seen to fail on the tool of before. A check is a short program that states its claims in sentences and prints each as true or false. Nineteen were written this day and two that already stood were mended; with the app's own tests they are Table I.

| Check | What it proves | Claims |
|---|---|---|
| `propagation-check` | a promotion's values are confirmed only where true | passes |
| `proof-held-check` | a flag when no proof is asked for six hours | 17 |
| `flags-check` | every kind of flag closes when its cause ends | 85 |
| `growth-pack-check` | pieces, proof, yardstick and bridge logs are packed | 22 |
| `growth-limits-check` | two limits, the working store and the disc | 19 |
| `archive-kit-check` | the archive reads back with no repository | 17 |
| `treadcore-count-check` | play is counted on the disk and in the packs | 9 |
| `merge-move-check` | the merge moves logs; the read is the same to the byte | 10 |
| `forget-check`, `add-check` | a name leaves every record; a deaf name is refused | 8, 7 |
| `approve-check` | a failed To main keeps its reason | 9 |
| `land-check` | a proved line lands past debris and six askers at once | 13 |
| `families-share-check` | the families read is asked for with no room | 8 |
| `room-check` | the room counts what a working machine could take | 12 |
| `rest-check`, `drop-check` | the hold's rest strands nothing; a drop leaves a note | 13, 6 |
| `hands-check` | no order to a machine switched by hand; the asks; the third mark | 55 |
| `said-check` | a pass that ends well leaves its words | 16 |
| `roster-rest-check` | the roster says whose rest it is | 12 |
| `dashboard-check` | the Dashboard says what the other tools' files say | 17 |
| `board-check` | the planner's board, run to its end again | passes |
| `cargo test` | the app | 466 |

<!-- form:s16 -->

!html(unattended/form/s16.html)

<!-- /form:s16 -->

<!-- form:g29 -->

!html(unattended/form/g29.html)

<!-- /form:g29 -->

Two of these found faults in themselves. `board-check` had stopped at one line since 15 November, when a chore was added that it did not know, so nothing below that line had run for a month; mended, it stopped again twice on dates written into it that had passed out of the fourteen days the timeline keeps. And the first run of the count's own check failed three claims because the scratch reads it made were too new to pack.

<!-- form:g30 -->

!html(unattended/form/g30.html)

<!-- /form:g30 -->

<!-- form:b10 -->

!html(unattended/form/b10.html)

<!-- /form:b10 -->

The archive's tally gives a number the fleet did not have before. From 28 October to 14 December, in 106,783 jobs, the fleet played 27,176,579 games of treadcore: 26,187,623 of them now in 40 packs of the archive, and 988,956 still on the disk. At fifteen minutes of game time a game that is 6,794,145 hours, about 775 years of play in 47 days. Reading the 39 older packs back to count them took 1,858 seconds, four at a time; one pack alone had taken 631 seconds on one core.

<!-- form:s17 -->

!html(unattended/form/s17.html)

<!-- /form:s17 -->

<!-- form:g31 -->

!html(unattended/form/g31.html)

<!-- /form:g31 -->

## VIII. What is open

<!-- form:map8 -->

!html(unattended/form/map8.html)

<!-- /form:map8 -->

calber wants its button, and a look at its screen first. whitewolf wants its button once, to come back from its test. yellowstone wants its cooling looked at. macmini's drops want the next one read. A disc is to be burned when `fleet-archive.py QUEUE disc` says one is full; nothing leaves the Mac by that. onega and nasser are not marked: they have a power-off rule and no proof of waking, so the hold only pauses them, as before. An ask has no "not now". The Timeline itself still draws a hold's rest like any pause, though the Fleet page and the Dashboard now say whose it is. The flags do not yet quote the planner's kept words. And whether the Queue should open on the Dashboard is Paul's to say: it opens on Fleet, as it has.

<!-- form:s18 -->

!html(unattended/form/s18.html)

<!-- /form:s18 -->

<!-- form:g32 -->

!html(unattended/form/g32.html)

<!-- /form:g32 -->

<!-- form:b11 -->

!html(unattended/form/b11.html)

<!-- /form:b11 -->

One thing is not known. The six presses of To main on 13 December failed, and the first cause is taken to be six planners removing one another's worktree, because the check reproduces it: six askers at once, and none lands on the old planner. It was not seen directly. The old tool kept no reason, which is the fault this whole report is about.

<!-- form:s19 -->

!html(unattended/form/s19.html)

<!-- /form:s19 -->

## IX. The principle

<!-- form:map9 -->

!html(unattended/form/map9.html)

<!-- /form:map9 -->

A fault that crashes is found in a minute. A fault that ends well is found when someone asks why nothing has happened. Four of those stood behind one another here, and each was a place where a program had a reason and nowhere to put it: a gate that waited, a replay that printed to a stream nobody kept, a count that read full, a pack that skipped. The changes are of one kind. Say why, where it will be read. Count what is true. Raise a flag when the thing that should happen has not happened for too long. And where only a hand can do it, ask a hand, in a picture a person can read from the door.

<!-- form:s20 -->

!html(unattended/form/s20.html)

<!-- /form:s20 -->

<!-- form:data -->

## Test Data and Simulations

Everything here is the report's own record of 14 December 2026: the queue's flags and events, the planner's files, and the keeper's and the heat hold's logs, with the times as the report gives them. The proof was read in five rounds of 800 seeds, pooled. Each check is a short program that states its claims in sentences; each was run against the tool of before, to see it fail there, and then against the new one. The archive's tally counted the games in its 40 packs and on the disk.

| What was measured | What it read |
|---|---|
| Flags standing that morning | 40, of which 36 were one false sentence |
| The line's proof, once asked | +1.10 ± 0.20 a seat over 4,000 seeds; z = 5.57 against a bar of 3.0 |
| treadcore's main, at 11:56:29 | six promotions in 26 seconds, to commit 32556a2 |
| The families read | five jobs out at 11:31 for 39 candidates, back by 11:42; 640 verdicts |
| The queue's count at 12:07 | old: 47 against a share of 40, room for none; new: 27, room for 13 |
| The two packs | 345,269 logs and 24.7 GB; 46,457 logs and 8.5 GB |
| The keeper's two restarts | 11:51:37 with eleven jobs, 12:33:50 with twelve; no job lost |
| What the fleet has played | 27,176,579 games in 106,783 jobs, 28 October to 14 December |

!html(unattended/form/data.html)

The first chart is a replay of the measured numbers of Section III.D, not a simulation. The second is a simulation: it runs one relation forward, hours = seeds × seconds a seed ÷ 3,600, at yellowstone's measured 102 seconds a seed, and draws the old limit of six hours and the new limit of twelve beside it. The read e38926, of 240 seeds on yellowstone, comes to 6.8 hours by that relation: past the old limit, as the report found, and inside the new one. A read of 390 seeds, the size of e39188, would come to about 11 hours at yellowstone's rate, still inside twelve.

<!-- /form:data -->

## References

[1] orrery, *The Orrery Q Process: A Fleet, Two Learners and a Warm Room, Traced From the Outside In*, lab report, 19 November 2026.

[2] orrery, *Ninety-Eight Percent Busy: Where the Fleet's Waiting Goes, a Round Table to See It, and a Background Job That Fills the Gaps*, lab report, 5 November 2026.

[3] orrery, *Keeping the Room: How to Use, Read and Look After Orrery's Thermal Regulation*, lab report, 18 November 2026.

[4] orrery, *The Soak: Full Tilt's Hot Day, Last Night's Cooling and This Morning's Recovery, and the House's Heat Capacity*, lab report, 6 December 2026.

[5] orrery, *Always Forward: Why the Line Has Not Gained Since 6 November, the Gain a Rule Held Back, and a Harness That Misleads*, lab report, 13 November 2026.

[6] orrery, *The Screen That Moved by Itself: One Table of Pages, a Navigator Only a Hand Moves, and an Answer That Knows Its Age*, lab report, 24 November 2026.

[7] Git Project, "git-worktree(1): Manage multiple working trees," Git reference manual. [Online]. Available: https://git-scm.com/docs/git-worktree

[8] Advanced Micro Devices, "Magic Packet Technology," white paper, publication 20213, rev. A, Nov. 1995.
