# The Screen That Moved by Itself: One Table of Pages, a Navigator Only a Hand Moves, and an Answer That Knows Less No Longer Erasing One That Knew More

*Paul Richeson · Lab Report — IEEE Format · 24 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery.

Companions: `src/route.rs` (the table of pages, the navigator, the log of every move); `src/feed.rs` (the queue's answer, taken once, a missing queue held); `tools/flags.py` and `tools/flags-check.py` (each open flag, over or standing, and the sweep that closes the ones that are over); the figures in `docs/navigation/`. Earlier accounts this one leans on: *The Orrery Q Process* (`docs/orreryq-lab-report.md`), which pictured every page, and *The Orange Queue* (`docs/orange-queue-lab-report.md`), which first read the keeper's status for its cost.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(navigation/form/seal.html)

**TL;DR.** The screens flipped because the keeper's status opened 314,978 job files and took 15 to 35 s against a timeout of 20 s, so about two answers in five had no queue and every page drew the same no-queue screen. One table of 39 pages, a navigator only a hand moves, and a feed that holds the last good queue ended it; the status now answers in about 5 s.

**Question.** Why did Orrery's screen change when nobody clicked, and what must a navigation module own so that only a hand moves it?

**Summary.** On 24 November Paul reported loading errors, screens that flip with no click, and strange buttons. Nothing moved the page; what it drew changed. The Queue, Results, Settings, Heat and Projects draw from one document, which asks the keeper for its status within 20 s; that status opened 314,978 job files and took 15 to 35 s, so about two answers in five had no queue, and one branch drew the same screen for every page until the next answer put it back. Of 57 pictures of the live window, the 36 from that document were one picture. Beside it stood a hierarchy written in four places that disagreed, one page number shared by three views, a staged recipe that threw the window to Sessions, and a log of 138 lines with no time. A navigator now keeps one table of 39 pages, moves only for a hand and logs every move; a feed parses each answer once and holds the last good queue; 451 tests pass. Of 111 open flags, 103 were over, and a sweep now closes such flags. The same morning the status was made to read each folder once (26.7 s to 8.0 s, about 5 s since), each census got its own folder, the purge freed 45.3 GB, and automatic restarts came back on; calber's five segments wait on Paul.

!html(navigation/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work changed one part of this story. At 16:28:57 the same day, after this report, Acknowledge all on the Flags page unpinned calber's five queued island segments, the move Section VII-B advised against; since 26 November an island segment keeps its pin when it is acknowledged. Both are told in *How to Use Orrery*, 7 December 2026 (UC6).

<!-- /form:update -->

**Abstract.** Paul reported, on 24 November 2026, that some screens of Orrery showed loading errors, that after a while the screens "flip" with no click, and that the buttons were strange. Nothing in the window moved the page by itself, and the flip was real: the page stayed where it was while drawing a different screen. The Queue, the Results, the Settings, the Heat and the Projects all draw from one document, `treadcore-view.py`'s. It asks the keeper for its status inside a timeout of 20 s. That status opened 314,978 job files and took 15 to 35 s, so about two answers in five came back with no queue. For each of those answers, every page of those views was drawn as the same no-queue screen, the keeper's switch left every header, and Projects said "no queue; start orrery with --queue". Of the 57 pictures taken of the live window, the 36 drawn from that document were all the same picture. The fault had three smaller neighbors. The hierarchy of pages was written in four places that disagreed, so the Queue chapter's column changed shape between its two views. The Queue, Results and Settings shared one page number. A recipe staged on a thread threw the window to Sessions whenever its ssh came back. Orrery's log had 138 lines, all "window open", none with a time. All of it is changed. The navigator, `src/route.rs`, keeps one table of 39 pages, moves only for a hand and logs every move with its time and cause. The feed, `src/feed.rs`, parses each answer once and holds the last good queue, saying so in a line. On the same no-queue answer the old binary drew the Idle screen and the new one draws the page asked for. The Watch chapter's Lab was failing for another reason: the `copal` launcher named a checkout that had moved; it now names `~/code/copal`. The 111 open flags were eight things. A sweep in the keeper's housekeeping now closes the 103 whose conditions have ended and leaves the 8 that need Paul. Promotion needs nobody: auto mode is on and promoted r0340 on 21 November. Later that morning, at Paul's word, the report's recommendations were carried out (Section X). The keeper's status reads each folder once and answers in about 5 s instead of 15 to 35. Every census has a folder of its own. The purge, which had been failing on every machine with many folders, freed 45.3 GB. Automatic restarts are on again. Of the 111 flags, only calber's five segments stand, beside one new one: boburner asks for a second boot.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Orrery is a window on Paul's computer that shows what all the other computers are doing. Every few seconds it asks a helper for the news, and then it draws the page Paul picked. But the helper had so many papers to read that it often ran out of time and came back with nothing. When the news came back empty, every page showed the same empty picture, so it looked as if the screen had jumped by itself. A little later the next news came, and the page came back. Nobody had moved it. Now, when the news comes back empty, the window keeps the last good news and says so. It only changes page when a hand clicks, and it writes down every move, with the time, so we can always check. (Figs. P1 and P2.)

!html(navigation/form/pass1.html)

**For everyone.** Orrery draws its whole window twelve times a second from what it holds, so a page changes in only two ways: a person changed it, or its document did. The Queue, Results, Settings, Heat and Projects all draw from one document, which asks the keeper, the program that runs the fleet's queue, for its status and waits 20 seconds. That status read every job file, several times over, and took 15 to 35 seconds, so about two answers in five had no queue in them. With no queue, one branch drew the same screen whatever page was chosen, and half a minute later the next answer put the page back: that was the flip. Three smaller faults stood beside it: the pages listed in four places that disagreed, one page number shared by three views, and a staged recipe that threw the window to Sessions. (Figs. P3 and P4.)

!html(navigation/form/pass2.html)

**For the engineer.** The parts: the loop in main.rs draws twelve frames a second, each F = draw(D, S, I), where F is the frame, D the documents the threads post, S the state a person set, and I the frame's input; so a page changes only when D or S does. treadcore-view.py runs the status with a timeout τ = 20 s, and the queue is null when T > τ, where T is the status's time. Five runs gave T = 28.4, 34.7, 15.8, 15.6 and 15.0 s, so p = 2/5, where p is the share of answers with no queue. Under cProfile, T = 27.2 s, 25.7 s of it in jobs_in, called 13 times. Now the feed holds the last queue when an answer has none, route.rs moves only by go(ask, by), and with each folder read once T is about 5 s against τ = 120 s, about twenty times T. (Figs. P5 and P6.)

!html(navigation/form/pass3.html)

<!-- /form:passes -->

## I. The question

<!-- form:map1 -->

!html(navigation/form/map1.html)

<!-- /form:map1 -->

Paul, 24 November, in four messages:

> Please look at the file structure. I get loading errors on some screens. Also, after a while, the screens flip. Perhaps we need to rework the hierarchy of tabs and pages. The buttons are strange. Can we create a module of navigation to fix updating, and observe the running logs of Orrery? And make sure that after updates and time... It seems that at random intervals the screen changes without me clicking anything. Please write a lab report. Investigate the problematic navigation and implement an improvement to it.

<!-- form:g1 -->

!html(navigation/form/g1.html)

<!-- /form:g1 -->

> The Watch button is broken. Please fix the file path.

<!-- form:g2 -->

!html(navigation/form/g2.html)

<!-- /form:g2 -->

<!-- form:b1 -->

!html(navigation/form/b1.html)

<!-- /form:b1 -->

> Look at all the flags. Address them one at a time, with suggestions forward. Should we acknowledge all our flags?

<!-- form:g3 -->

!html(navigation/form/g3.html)

<!-- /form:g3 -->

> Implement a solution for addressing the flags. Do I need to routinely address the flags, or promote manually?

<!-- form:g4 -->

!html(navigation/form/g4.html)

<!-- /form:g4 -->

So: what changes the screen when nobody clicks; which screens show errors and why; what is wrong with the hierarchy and the buttons; what a navigation module should own; what the log can be made to say; what each flag means; and whether a person must tend the flags or the promotions.

<!-- form:s1 -->

!html(navigation/form/s1.html)

<!-- /form:s1 -->

## II. What the reader needs

<!-- form:map2 -->

!html(navigation/form/map2.html)

<!-- /form:map2 -->

<!-- form:s2 -->

!html(navigation/form/s2.html)

<!-- /form:s2 -->

### A. How Orrery draws

Orrery is an immediate-mode program. Twelve times a second the loop in `main.rs` asks the platform for input, draws the whole window from what it holds, and shows it. A page is a function of three things: the documents read on threads (each page's command, run every 4 to 10 s, its answer posted for the loop to take), the state a person has set (a page number, a scroll, a field), and the frame's input. Nothing is kept between frames but that state. So **a page can change in two ways: its state changed, or its document did.** A person reading the window sees no difference between the two.

<!-- form:s3 -->

!html(navigation/form/s3.html)

<!-- /form:s3 -->

### B. The hierarchy

The header holds seven chapter tabs: Machines, Projects, Queue, Results, Watch, Fleet, then Settings outside the story. The steel column on the left holds the chapter's pages. A page is drawn by a *view* (`nav::View`, 15 of them), and three views draw many pages, each by number: the Queue, the Results and the Settings (`training.rs`). The Pipeline draws eight more pages by index. 39 pages in all.

<!-- form:s4 -->

!html(navigation/form/s4.html)

<!-- /form:s4 -->

### C. The log

`Orrery.app` starts the binary with the arguments in `Contents/Resources/arguments`, and `src/bundle.rs` appends its standard error to `~/Library/Logs/orrery.log`.

<!-- form:s5 -->

!html(navigation/form/s5.html)

<!-- /form:s5 -->

## III. Materials and method

<!-- form:map3 -->

!html(navigation/form/map3.html)

<!-- /form:map3 -->

1. The source, read for every assignment of the view and of each page number, and every place a page is drawn from a document.
2. The log, and the process table, at 10:00 on 24 November.
3. Every page pictured from the live queue by the program's own renderer (`tools/report/double-shots.sh` with `orreryq-shots.list`, 57 pictures at 1400 by 860), and compared.
4. The keeper's status timed five times as the window runs it, and once under `cProfile`.
5. The binary before the change, kept, so that one saved answer can be drawn by both.
6. The installed application opened on the new build at 10:34:37, and its log read while Paul used it.
7. The queue's 111 open flags, each read against the files the keeper keeps now.

<!-- form:s6 -->

!html(navigation/form/s6.html)

<!-- /form:s6 -->

## IV. What was observed

<!-- form:map4 -->

!html(navigation/form/map4.html)

<!-- /form:map4 -->

<!-- form:s7 -->

!html(navigation/form/s7.html)

<!-- /form:s7 -->

### A. The log said nothing

`orrery.log` held 138 lines, every one `orrery: window open, backing scale 2  posture: operator`. There was no time on any line, and the window wrote nothing about what it showed or why it changed. No launch agent restarts Orrery, and there was no crash report. A window that seemed to move by itself left no record either way.

<!-- form:s8 -->

!html(navigation/form/s8.html)

<!-- /form:s8 -->

### B. The status outruns its timeout

`treadcore-view.py` builds the document the five views draw. It runs `fleet-queue.py QUEUE status --json` with `timeout=20`; on a timeout, or on output that is not JSON, the document's `queue` is `null`. Timed as the window runs it:

<!-- form:s9 -->

!html(navigation/form/s9.html)

<!-- /form:s9 -->

| Run | 1 | 2 | 3 | 4 | 5 | in the view, 10:20 |
|---|---|---|---|---|---|---|
| seconds | 28.4 | 34.7 | 15.8 | 15.6 | 15.0 | 17.0 |

Two of five over 20 s. Under `cProfile` one status took 27.2 s. 25.7 s of it was `jobs_in`, called 13 times, which walks a folder of jobs and parses every file in it. 314,978 files were opened and parsed in one status, the `done/` folder (75,764 jobs) read several times over.

<!-- form:g5 -->

!html(navigation/form/g5.html)

<!-- /form:g5 -->

### C. One answer without a queue: every page the same screen

With `queue` null, `training::draw` had one branch. It drew the headline, three steps, the machines and the net, *whatever page the column had chosen*. Nets, Videos, Generations and Growth read nothing of the queue's, and they drew it too (Fig. 1). The shot script took its document once, and that document happened to lack the queue. So all 36 pictures drawn from it are the same picture: the Queue's About, Fleet and Runs, the six Heat panels, the 22 of the Results, the five of the Settings. Projects said "treadcore: no queue; start orrery with --queue". In the window the next answer, half a minute on, put each page back. **That is the flip.** The page never moved. What it was drawing did.

<!-- form:s10 -->

!html(navigation/form/s10.html)

<!-- /form:s10 -->

![Fig. 1. Four Results pages, one answer](navigation/four-pages-before.png)

*Fig. 1. Results, Generations; Results, Nets; Results, Videos; Results, Growth: four keys lit in the column, one screen drawn, from the live queue's answer of 24 November with no queue in it. Taken by the program's own renderer before the change.*

The header changed with it. The keeper's switch is drawn from the same answer (`keeper_lamp_of`), and with no queue it is None, so the switch and its lamp left every header and the header's readout slid right into their place.

<!-- form:g6 -->

!html(navigation/form/g6.html)

<!-- /form:g6 -->

### D. The column changed shape

The Queue chapter's pages are drawn by two views. The Queue view's column was its own numbers, `[0, 1, 20]` (Fleet, Runs, Heat), then the Pipeline's eight. The Pipeline view's column was Fleet and Runs, then its eight. So **Board was the fourth key on one and the third on the other**, and every key below it moved up a row under the pointer as the view changed (Fig. 2, left pair). A click on Board lit the key above the pointer; a second click at the same place went to Flow. Heat was also in two chapters, Machines and the Queue, each drawing it differently.

<!-- form:s11 -->

!html(navigation/form/s11.html)

<!-- /form:s11 -->

![Fig. 2. The Queue chapter's column](navigation/columns.png)

*Fig. 2. The Queue chapter's column as the Queue view and the Pipeline view drew it, before (left pair) and after (right pair).*

### E. Three views, one page number

The Queue, the Results and the Settings shared `training::State::page`. Each view checks that the number is one of its own and, if not, takes its first. Reading Nets (13), glancing at the Queue (which reset it to 0) and coming back opened Candidates. A chapter's tab always opened its first view, so the Queue tab after the Pipeline opened Fleet.

<!-- form:s12 -->

!html(navigation/form/s12.html)

<!-- /form:s12 -->

### F. The four tables

The hierarchy was written in `nav.rs` (each chapter's views), `training.rs` (three arrays of numbers and a table of names), `pipeline.rs` (its keys and the Queue's two), and `commands.rs`, the menu. The menu knew six page numbers and guessed the view from the number: `0 | 1 => Queue, 6 | 7 => Settings, _ => Results`. A menu item for After a cut, Long run or Ranges would have opened the Results and fallen back to Candidates.

<!-- form:s13 -->

!html(navigation/form/s13.html)

<!-- /form:s13 -->

### G. Work that moved the window

One code path changed the view without a hand. A recipe, a bench or a share staged on Machines, Bench, Storage or Fleet runs on a thread. When its ssh came back, the loop typed the command into the machine's Sessions tile and set `view = Sessions`: a minute or more after the click, over whatever page the person had gone on to. The other moves (tabs, keys, Command digits, the menu, a page's links) are a hand's. A Lab verb opening a terminal or a desktop arrives a second or two after the person pressed it, and is kept.

<!-- form:s14 -->

!html(navigation/form/s14.html)

<!-- /form:s14 -->

### H. The Watch chapter's Lab

The Lab reads `copal fleet state`. `~/.local/bin/copal` was written by `make install-fleet` in `~/code/copal-alpine-linux`, and that checkout is now `~/code/copal`: every read failed with `copal-fleet.sh: No such file or directory`, and the Lab showed the sentence instead of the room.

<!-- form:s15 -->

!html(navigation/form/s15.html)

<!-- /form:s15 -->

### I. The document parsed twelve times a second

The five views parsed the queue's 1.96 MB document on every frame they drew. macOS filed a CPU report on Orrery on 22 November: 90 s of CPU in 180 s, the heaviest stack in the drawing loop.

<!-- form:s16 -->

!html(navigation/form/s16.html)

<!-- /form:s16 -->

## V. What it means

<!-- form:map5 -->

!html(navigation/form/map5.html)

<!-- /form:map5 -->

1. **The flip and the loading error were one fault**: an answer that knew less (no queue) replaced one that knew more, and every page drew the difference as a different screen. Its cause is the keeper's status reading every job file, many times, inside a timeout it now exceeds. Its consequence was made worse by a page function with one branch for "no queue" whatever the page.
2. **The strange buttons were the hierarchy disagreeing with itself**: a column whose keys move between two views of one chapter, a page number three views share, a menu that guesses.
3. **The only move without a hand was the staged recipe's.** It is the one that most looks like "the screen changes without me clicking anything", and it comes a minute after the click that caused it.
4. **Nothing could be proved from the log**, because the log said nothing. Every claim above came from the source and from pictures; none of them could have come from a record of the window's own.

<!-- form:s17 -->

!html(navigation/form/s17.html)

<!-- /form:s17 -->

## VI. What was built

<!-- form:map6 -->

!html(navigation/form/map6.html)

<!-- /form:map6 -->

<!-- form:s18 -->

!html(navigation/form/s18.html)

<!-- /form:s18 -->

### A. `src/route.rs`: the navigation module

**One table.** `PAGES` is every page: its chapter, its key's word, the view that draws it and the view's number, 39 rows in the column's order. A chapter's column is its rows, whichever view draws it, so the Queue and the Pipeline draw one column, key for key (Fig. 2, right pair). Heat has one home, Machines. `training.rs`'s page lists, the Pipeline's keys, the menu's items and the line's about-keys are read from it, and a test fails if the menu leaves a page out or names one the table lacks.

<!-- form:s19 -->

!html(navigation/form/s19.html)

<!-- /form:s19 -->

**Only a hand moves the console.** A move is `go(ask, by)`: the ask is a page, a chapter or a view, and `By` is the hand, one of a chapter tab, a column key, a Command digit, the menu, a link on a page, or a notice pressed. There is no variant for work that finished, because there is no such move. The staged recipe now types its command and posts a `Notice`. It waits in the header's readout, a lamp and "boburner: its command waits in Sessions →", until it is pressed or Sessions is visited (Fig. 3).

<!-- form:g7 -->

!html(navigation/form/g7.html)

<!-- /form:g7 -->

**Every chapter and every page remembers.** A tab opens the page its chapter last showed, a view the page it last showed. The place is kept between runs in `~/Library/Application Support/Orrery/place`, by its words ("Results/Generations"), so an update that relaunches the window opens it where it was, and a page renamed or removed opens the default.

<!-- form:g8 -->

!html(navigation/form/g8.html)

<!-- /form:g8 -->

<!-- form:b2 -->

!html(navigation/form/b2.html)

<!-- /form:b2 -->

**Every move is written down**, with the time and its cause:

```text
orrery 2026-11-24 10:34:37 window open, backing scale 2  posture: operator
orrery 2026-11-24 10:34:37 opened on Queue › Fleet
orrery 2026-11-24 10:34:40 move Queue › Fleet -> Results › Candidates (chapter tab)
orrery 2026-11-24 10:34:41 move Results › Candidates -> Results › Generations (column key)
```

<!-- form:g9 -->

!html(navigation/form/g9.html)

<!-- /form:g9 -->

`nav.rs` still draws the strip, the column and the header; a tab, a key or a digit now leaves its ask in `ui.s.go` and the window's navigator takes it after the frame. The Lab, which draws its own header, shows the notice the same way.

<!-- form:g10 -->

!html(navigation/form/g10.html)

<!-- /form:g10 -->

### B. `src/feed.rs`: an answer taken once, a missing queue held

The thread numbers each answer; the loop parses an answer when its number is new, not on every frame. **An answer that knows less does not erase one that knew more**: with no queue, the last queue is kept, and every page that shows it says so in the warning color, "Held: the queue as read at 10:41:55, 45 s ago. The newest answer had none: fleet-queue.py status did not answer in 60 s." (Fig. 3). An answer that failed outright keeps the whole last picture. The log says when holding began and when it ended. A real change is not hidden: a keeper that stops still answers its status, with its queue and the state "stopped". The keeper's switch reads the held model, so it no longer leaves the header.

<!-- form:s20 -->

!html(navigation/form/s20.html)

<!-- /form:s20 -->

![Fig. 3. A held queue and a waiting notice](navigation/held-notice.png)

*Fig. 3. The Queue's Runs page with a held queue (the amber line under the headline) and a notice waiting in the header. Drawn by the renderer with `ORRERY_FRAME_HELD` and `ORRERY_FRAME_NOTICE`, the two new review knobs.*

### C. The pages draw whether or not the queue answered

`training::draw` now draws the page the column chose. A page that reads the keeper's status (Fleet, Runs, Found, Flags, Candidates, Keeper, Commits) says "This page reads the queue, and there is none to read yet" and why. The other pages draw from their own part of the answer. The no-queue screen is left to the Queue's Fleet page with no queue, which is what it was written for. Fig. 4 is one saved answer with `"queue": null`, drawn by the binary before and after.

<!-- form:s21 -->

!html(navigation/form/s21.html)

<!-- /form:s21 -->

![Fig. 4. Results, Nets, from an answer with no queue](navigation/nets-before-after.png)

*Fig. 4. The same answer (no queue) on Results, Nets: the old binary draws the Idle screen, the new one the register of 23 nets.*

### D. The rest

- `tools/plans/treadcore-view.py`: the status's timeout is 120 s, and the answer carries `queue_why` when the queue is missing and `status_s` when it is not. It was 60 s first. In the hour after, with Paul using the new window, one answer at 10:44:42 came back without its queue. The window held the queue of 10:43:29 and stayed on Generations, which is the change working as meant. A status timed at 10:48 took 81 s with the Mac's load average at 15, so 60 s was still too short.
- `--frame-view heat` draws Machines, Heat (its only home); the two shot lists that drew it as the Queue's page 20 use it.
- The window's log lines carry the time; the window's close is logged.
- `~/.local/bin/copal` rewritten by `make install-fleet` in `~/code/copal` (Fig. 5). Not in this repository: copal's own installer did it, as its comment says to when the checkout moves.

<!-- form:s22 -->

!html(navigation/form/s22.html)

<!-- /form:s22 -->

![Fig. 5. Watch, Lab](navigation/watch-lab.png)

*Fig. 5. Watch, Lab on the live fleet after the launcher was rewritten: nine machines, "no warden announcing" (the fleet's own state, not an error).*

## VII. The flags

<!-- form:map7 -->

!html(navigation/form/map7.html)

<!-- /form:map7 -->

<!-- form:s23 -->

!html(navigation/form/s23.html)

<!-- /form:s23 -->

### A. 111 flags, eight things

A flag is raised once a key, and the keys carry the hour, so a lane down for a night raised one flag an hour. On 24 November 111 were open:

| Kind | Open | What they said | Now | Over | Stand |
|---|---|---|---|---|---|
| host | 63 | a lane could not be reached, 17 to 20 Nov | every one of those lanes answers or was removed | 63 | 0 |
| heat | 29 | calber, nasser, xinanjiang, saskatchewan ran hot, 16 to 23 Nov | each under its limit or out of the queue | 29 | 0 |
| crucible | 6 | an island failed three segments, 17 to 18 Nov | all three islands at no failures, 171 and more segments on | 6 | 0 |
| size | 3 | the Mac's queue over 20 GB (twice), macmini's ~/fleet | the Mac 33.7 GB, macmini 21.5 GB, still over | 1 | 2 |
| boot | 2 | calber came back with 10, then 11, boot entries (the BIOS work of 17 to 18 Nov) | calber is out of the queue | 2 | 0 |
| watch | 2 | the planner had no pass in half an hour, 18 Nov | a pass takes 7 s, the last 14 s ago | 2 | 0 |
| stranded | 5 | x-calber-cuda-4048 to 4052 wait for calber-cuda | calber-cuda removed 23 Nov | 0 | 5 |
| restart | 1 | saskatchewan failed w23141 after its restart; automatic restarts off | still off | 0 | 1 |

<!-- form:s24 -->

!html(navigation/form/s24.html)

<!-- /form:s24 -->

### B. One at a time, with what to do next

1. **host (63).** The nights of 17 to 20 November. Nothing to do; they are over. *Forward:* the key carries the hour, so one night is ten flags. A flag per lane and episode, closed when the lane answers, would have been one. That change is the keeper's (`fleet-queue.py`) and is not made.
2. **heat (29).** The keeper already acted on each: the machine's lanes took nothing new until it read 8 degrees under. These were news, not questions. *Forward:* the sweep closes each when its machine cools. If one machine keeps returning (calber 12 times), look at its fans and paste; the hearth's full tilt of 18 November accounts for some of them.
3. **crucible (6).** Three failures in a row rest an island half an hour; each rested and ran on. *Forward:* nothing.
4. **size (2 stand).** The Mac's queue folder is 33.7 GB against a 20 GB limit (held-out reads 12.0 GB, the archive 7.4 GB, builds and promotions 4.1 GB). The Mac has 580 GB free. macmini's `~/fleet` is 21.5 GB, of which `out/` is 19.5 GB. *Paul decides:* purge on Results, Growth (two presses), or raise the limits. On the Mac a limit of 40 GB costs nothing real; macmini's `out/` is fetched results, and the purge is the right answer there.
5. **boot (2).** Calber's boot entries changed during its BIOS flash, as they were meant to. Over.
6. **watch (2).** The planner's slow afternoon of 18 November; a pass takes 7 s now. Over.
7. **stranded (5 stand).** Five segments of calber's island, kept for calber-cuda since Paul removed it on 23 November at 12:34. The island stands at generation 347,900. *Do not acknowledge these to clear them*: an acknowledgement unpins a stranded job (`Queue.unpin`) and lets any card take it, which would run calber's island's next segments on boburner's or whitewolf's card. Whether that carries the island's state with it is not checked here. *Paul decides:* Add calber back (its island resumes), or cancel the five if calber's island is finished.
8. **restart (1 stands).** Automatic restarts have been off since 18 November 14:57. That afternoon saskatchewan restarted for a new kernel, and the next job it failed, w23141, turned the switch off. **The restart was not the cause.** w23141 had also been started on macmini and was still running there (stopped as a leftover at 14:54). Since then saskatchewan's two lanes have failed 42 jobs (40 censuses) against about one on every other machine, and the logs say why. `saskatchewan` and `saskatchewan-2` share one checkout, and the census job's last lines take the newest folder under `build/census/` and delete it: one lane takes and deletes the other's running census ("pooled.txt: No such file or directory", "every map no seeds"). Two that start in the same second get one folder: "census-bin: Text file busy". *Forward:* the job command (`census_cmd` in `tools/plans/treadcore.py`, and two more like it) should give each job a folder of its own (a `BUILDDIR` per job with the checkout's `config.env` in it) and read back the folder `census.sh` names, not the newest one. That is the fleet's every census, and it is not changed here untested. Then `auto-restart on`: three machines wait on a reboot for a new kernel (boburner, columbia, saskatchewan). *Done the same morning, Section X-A; the census needed no `config.env`, only the folder.*

<!-- form:s25 -->

!html(navigation/form/s25.html)

<!-- /form:s25 -->

### C. Should we acknowledge all the flags?

No. Acknowledge all would close the 103 that are over, which is right. It would also unpin the five calber segments onto other cards, and close the restart flag without turning automatic restarts back on, which is the decision the flag stands for. That is why nobody pressed it, and why the red count on the Flags key had stopped meaning anything.

<!-- form:s26 -->

!html(navigation/form/s26.html)

<!-- /form:s26 -->

### D. The sweep: `tools/flags.py`

**A flag whose condition has ended is over; one that waits on a person stands.** Each kind is asked its own question of the files the keeper keeps (Section VII-A's "Now" column is the sweep's reading). An over flag is acknowledged as a person's Ack would be, with `by` saying why ("sweep: boburner-cuda answers (running)"), and nothing is deleted. A stranded or restart flag is never acknowledged by it. If the keeper's heartbeat is more than five minutes old the sweep closes nothing, because the files are not the present. `plan/flags.json` is its account: each flag, and for each standing one what deciding it means. The keeper's housekeeping runs `flags.py QUEUE sweep --do` every five minutes (`chores` in `tools/plans/treadcore.py`), so flags close themselves as their conditions end, and what stays on the Flags page is what needs a person. `tools/flags-check.py` proves it in 50 claims on a fake queue built from the flags of 24 November.

<!-- form:s27 -->

!html(navigation/form/s27.html)

<!-- /form:s27 -->

<!-- form:b3 -->

!html(navigation/form/b3.html)

<!-- /form:b3 -->

The first sweep the housekeeping ran, at 10:45:57, acknowledged 101 and left 10. Two of the ten were saskatchewan-2's "cannot be reached" flags, held because at that second its lane said `delivering`: it started its next job nineteen seconds later. The rule had asked for `running`, `idle` or `paused`. The keeper writes thirteen lane states and only `unreachable` means a lane cannot be reached, so the rule is now "any state but unreachable", a claim of its own holds it, and the next sweep closes those two.

<!-- form:g11 -->

!html(navigation/form/g11.html)

<!-- /form:g11 -->

### E. Must a person tend the flags, or promote?

**The flags, no**, except the eight that are decisions: after the sweep the Flags page holds only those. **Promotion, no.** Auto mode is on, the push to treadcore's main checks out, and the last promotion, r0340, was approved onto main at d3a3334 on 21 November. None has come since because nothing has passed the bar (held-out z 2.50, unmoved for 74 hours, the keeper's "difficulty" warning), not because one waits for a hand. Results' *Do it now* stays for the day Paul wants one sooner.

<!-- form:s28 -->

!html(navigation/form/s28.html)

<!-- /form:s28 -->

## VIII. Results

<!-- form:map8 -->

!html(navigation/form/map8.html)

<!-- /form:map8 -->

- `cargo test`: 451 passed, 1 ignored (437 before; 14 new: the table, the navigator, the notice, the kept place, the feed's four rules, the menu against the table).
- `tools/flags-check.py`: 50 claims, all true. On the live queue: 111 open, 103 over, 8 standing, as Section VII-A; the housekeeping's first sweep (10:45:57) acknowledged 101, and the widened lane rule reads the other two as over.
- Fig. 2 and Fig. 4, from the old and the new binary on the same inputs.
- The new build installed at 10:34 and opened by Paul. The log from then to 10:49:

```text
orrery 2026-11-24 10:34:37 window open, backing scale 2  posture: operator
orrery 2026-11-24 10:34:37 opened on Queue › Fleet
orrery 2026-11-24 10:34:40 move Queue › Fleet -> Results › Candidates (chapter tab)
orrery 2026-11-24 10:34:41 move Results › Candidates -> Results › Generations (column key)
orrery 2026-11-24 10:44:42 held: fleet-queue.py status did not answer in 60 s; the pages keep the queue of 10:43:29
orrery 2026-11-24 10:47:36 move Results › Generations -> Results › Algorhythm (column key)
orrery 2026-11-24 10:47:38 move Results › Algorhythm -> Results › Personas (column key)
orrery 2026-11-24 10:47:39 move Results › Personas -> Results › Gauntlet (column key)
orrery 2026-11-24 10:47:42 move Results › Gauntlet -> Results › Flags (column key)
```

  Every move is a column key or a tab, which are Paul's clicks. He left the window on Generations for thirteen minutes, and in that time it did not move. At 10:44:42 an answer came back without its queue, which before the change would have drawn the Idle screen there. This time the page held the queue of 10:43:29 and said so.

<!-- form:g12 -->

!html(navigation/form/g12.html)

<!-- /form:g12 -->

<!-- form:b4 -->

!html(navigation/form/b4.html)

<!-- /form:b4 -->

- Two runs of 75 s on the Queue page from the same installed arguments: the old binary used 12.5 s of CPU and 1.0 GB resident, the new 10.8 s and 0.41 GB. One run each, not a measurement to quote beyond "less".

<!-- form:s29 -->

!html(navigation/form/s29.html)

<!-- /form:s29 -->

## IX. What is not done, and what Paul decides

<!-- form:map9 -->

!html(navigation/form/map9.html)

<!-- /form:map9 -->

1. **The status's cost** (Section IV-B) is the root of the flip and is not changed: `fleet-queue.py` reads every job file up to thirteen times a status. Reading each folder once a status would take most of its 27 s away. A save to that file restarts the live keeper, so it waits for a session that can prove it on a scratch queue first. *Done the same morning, proved on a scratch copy first: Section X-B.*
2. **The two lanes on one checkout** (Section VII-B, item 8): the fix is described, not made. *Done: Section X-A.*
3. **A click that only brings the window forward** is delivered as a click (`mac.rs` hands every mouse-down to the page, the activating one too). On a Mac that click usually only focuses the window. It may have pressed a tab under the pointer. Unproved, and not changed: it needs a person's click to test, and the log now records the cause of any move, so a move "by a chapter tab" at the moment the window came forward would show it.
4. The place kept between runs is the page, not the state inside it (a tab within Generations, a scroll).
5. The flag keys that carry the hour (Section VII-B, item 1), the keeper's.
6. Paul decides: the size limits or a purge; calber's five segments; `auto-restart on` after the census fix. *He said "do the recommended action": the purge, the limit and the restarts are Section X-C and X-D. Calber's five segments are still his.*

<!-- form:s30 -->

!html(navigation/form/s30.html)

<!-- /form:s30 -->

## X. Addendum, 10:52 to 11:30: the recommended actions, carried out

<!-- form:map10 -->

!html(navigation/form/map10.html)

<!-- /form:map10 -->

Paul, 24 November, after reading the above: "Do the recommended action. Show me the lab report." The recommendations of Sections VII-B and IX were four, and each is below with how it was proved before it touched the live fleet. Calber's five segments stay Paul's: the report recommended no answer for them.

<!-- form:s31 -->

!html(navigation/form/s31.html)

<!-- /form:s31 -->

### A. A census folder of its own

`census.sh` writes to `$BUILDDIR/census/STAMP` and needs nothing else from the build folder (it does not read `config.env`), so each of the planner's three census commands now runs with `BUILDDIR=build/j/<job id>`, reads back the one folder in it, and removes only that. That covers a weights read (`census_cmd`), a census job (`census_job`) and a round's judge (`census_one`).

<!-- form:s32 -->

!html(navigation/form/s32.html)

<!-- /form:s32 -->

*The test.* Two censuses of 2 seeds were begun in one second on saskatchewan, in the shared checkout where its two lanes were running two real censuses. They were given the same timestamp, `20261124-105212`, which is the collision behind "Text file busy". Each landed in its own folder, both pooled, and the two live censuses in `build/census/` were untouched. The old command was not run there to show it failing, because its last line could have deleted a live census.

<!-- form:g13 -->

!html(navigation/form/g13.html)

<!-- /form:g13 -->

*The error the test caught.* The judge's template is formatted twice, the second time with exactly three names. The first version of its folder name added a fourth placeholder, which would have crashed the planner the next time it planned a judge round. Rendering all three commands from the planner's own functions found it. The judge's two censuses run one after the other, so they share one folder name.

<!-- form:g14 -->

!html(navigation/form/g14.html)

<!-- /form:g14 -->

<!-- form:b5 -->

!html(navigation/form/b5.html)

<!-- /form:b5 -->

The two queued jobs still carrying the old command (held-out pieces h2012-p1 and h1993-p1) were rewritten in place, each marked `rewritten`. Since then census jobs have finished on saskatchewan and saskatchewan-2 at the same time (e28853, e28856), and on boburner and macmini, every one with its result fetched.

<!-- form:g15 -->

!html(navigation/form/g15.html)

<!-- /form:g15 -->

### B. The keeper's status, each folder read once

`Queue.jobs_in` now remembers each folder for the length of one `status()` call. The memory belongs to the calling thread and is dropped when the call returns. The keeper itself never calls `status()`, and its lanes, which move jobs between folders every few seconds, read the disk every time as before.

<!-- form:s33 -->

!html(navigation/form/s33.html)

<!-- /form:s33 -->

*Proved on a scratch copy of `tools/` before the live file was touched:*

| Test | Old | New |
|---|---|---|
| status on the live queue | 26.7 s | 8.0 s |
| status on a still snapshot of the queue's folders | 50.8 s | 13.1 s |
| answers on the snapshot | | identical, but for clocks that moved between the runs and the copy's own "it runs older code" |
| `tools/fleet-queue-check.sh` (a real keeper, local lanes) | | PASS |
| `tools/restart-check.sh` (the handover) | | PASS |

Saved at 11:00:32. The keeper handed over at 11:02:51: the same process, 1280, now running code 074fc144a391, adopted all seven running jobs. The live status since then has taken 4.8, 5.2 and 5.7 s. The window's limit (`treadcore-view.py`, 120 s) is now about twenty times what a status takes.

<!-- form:g16 -->

!html(navigation/form/g16.html)

<!-- /form:g16 -->

### C. The purge, and why it had never freed the machines

The first press of the purge listed 46.2 GB: finished jobs' outputs older than three days that were already fetched to the Mac, and old commit builds. The second press freed 4.1 GB and said "outs failed" for columbia, macmini, whitewolf, boburner and saskatchewan. The purge sent each machine one `rm -rf -- PATH ...` of its 4,509 to 15,326 folders, and ssh hands that command over as a single argument to `sh -c` of 162 to 570 KB. Linux takes no single argument over 131,072 bytes, and saskatchewan's shell says so: "Argument list too long". Only machines with few outputs had ever been purged.

<!-- form:s34 -->

!html(navigation/form/s34.html)

<!-- /form:s34 -->

<!-- form:b6 -->

!html(navigation/form/b6.html)

<!-- /form:b6 -->

`tools/growth.py` now sends the paths on standard input to `xargs -0 rm -rf --`. `xargs -0` was checked on all five machines (busybox included), and a scratch folder of 20,000 entries, which would have been a 429 KB command, was removed whole. The second purge freed 45.3 GB: columbia 3.4, macmini 15.8, whitewolf 4.0, boburner 8.8, saskatchewan 13.3. *[Correction, 8 December 2026: The two purges together freed 4.1 + 45.3 = 49.4 GB, 3.2 GB more than the 46.2 GB the first press listed; the report does not give what the second purge listed, so the two figures are not reconciled here.]* macmini's `~/fleet` went from 21.5 GB to 5.6 GB.

<!-- form:g17 -->

!html(navigation/form/g17.html)

<!-- /form:g17 -->

The limit is one number for every place (`size_warn_gb`), and the Mac's queue, 33.8 GB, is the results the ledger reads. It is set to 40 GB (`fleet-tune.py QUEUE size_warn_gb 40`); the Mac has 580 GB free. Measured again: no place over.

<!-- form:g18 -->

!html(navigation/form/g18.html)

<!-- /form:g18 -->

### D. Automatic restarts, and the flags

`auto-restart on` was given at 11:27:33. The keeper restarts one machine at a time, after its job in hand, and turns itself off again, with a flag, if the machine fails a job after it comes back. That check stands. The 18 November failure was the census race, which A removes. The sweep now closes a restart flag once restarts are on again, since that is the decision the flag stood for (`tools/flags-check.py`, now 55 claims). Its run at 11:27 closed that flag and the last size flag.

<!-- form:s35 -->

!html(navigation/form/s35.html)

<!-- /form:s35 -->

**Of the 111 flags of the morning, five stand:** x-calber-cuda-4048 to 4052, calber's island waiting for calber. Paul decides: Add calber back, or cancel them.

<!-- form:g19 -->

!html(navigation/form/g19.html)

<!-- /form:g19 -->

<!-- form:b7 -->

!html(navigation/form/b7.html)

<!-- /form:b7 -->

A minute after restarts came back on (11:28:34) the keeper started its first: saskatchewan, for kernel 6.18.65, after its job in hand. It also raised a sixth flag of the same kind: "boburner was restarted because the packages ask for a boot, and it still says so". The first version of the sweep's rule would have closed it, because it closed every restart flag once restarts were on. The rule now closes only a failure's flag (`auto-restart-failed:`), and the check holds 55 claims. The flag is real. boburner has run 6.8.0-149 since 15 November, and 6.8.0-151 is installed and waiting (`/var/run/reboot-required`). The keeper does not restart a machine twice for the same words, so a person has to. Its NVIDIA driver is held for a by-hand update, so the restart is best done while someone can see the card come back: Restart on Queue, Fleet waits for its segment to end. Its update log names the waiting kernel as "6.8.0-52-generic", which is a text-sort error in the log line (52 sorts after 151); the kernel waiting is 151.

<!-- form:g20 -->

!html(navigation/form/g20.html)

<!-- /form:g20 -->

### E. Not done

- *Seen since, 11:31 to 11:39:* saskatchewan rebooted at 11:30:05 and was back at 11:31:32 (87 s), on 6.18.65. Its two lanes each began a census within a second of the other (w26591 at 11:31:39, w26592 at 11:31:40), in one checkout, the timing that had cost them 42 jobs, and both finished at 11:38 (423 and 425 s). The keeper's own check, every lane of the machine restarted last finishes a job and fails none, is met. The restart and the census fix are proved on the same two jobs.
- boburner's restart is Paul's (above); fleet-update's log sorts kernel versions as text.
- The film (`docs/navigation-film.html`) follows the report through Section IX, as first written. This addendum is not in it.
- A click that only brings the window forward is still delivered as a click (Section IX, item 3).

<!-- form:s36 -->

!html(navigation/form/s36.html)

<!-- /form:s36 -->

<!-- form:data -->

## Test Data and Simulations

What was measured: the keeper's status, timed five times as the window runs it, once in the view at 10:20 and once under cProfile; every page pictured from the live queue by the program's own renderer, 57 pictures; one saved answer with no queue, drawn by the old binary and the new; the log while Paul used the new build from 10:34 to 10:49; the 111 open flags, each read against the files the keeper keeps; cargo test and the flags check; and, in the addendum, the status before and after on the live queue and on a still snapshot, and the gigabytes the purge freed on each machine.

| Measure | Value | Source |
|---|---|---|
| The status, five runs | 28.4, 34.7, 15.8, 15.6, 15.0 s | Section IV-B |
| Job files opened in one status | 314,978 | cProfile |
| Pictures that were one picture | 36 of 57 | the renderer |
| Open flags: over, standing | 111: 103, 8 | Section VII-A |
| cargo test | 451 passed, 1 ignored | Section VIII |
| The status, live queue, old and new | 26.7 s and 8.0 s | Section X-B |
| The status, still snapshot, old and new | 50.8 s and 13.1 s | Section X-B |
| The second purge freed | 45.3 GB | Section X-C |

!html(navigation/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the measured numbers in Section IV-B's table: five statuses timed as the window runs it and one in the view at 10:20, against the timeout of 20 seconds; two of the five are over it. Fig. T2 is a replay of the measured numbers in Section X-B's table: the status before and after each folder was read once a status, on the live queue and on a still snapshot of the queue's folders.

<!-- /form:data -->

## References

[1] P. Richeson, "The Orrery Q Process," orrery `docs/orreryq-lab-report.md`, 19 November 2026. Every page pictured, and the shot list reused here.

[2] P. Richeson, "The Orange Queue," orrery `docs/orange-queue-lab-report.md`, 15 November 2026. The keeper's status and the lanes' dropped connections.

[3] P. Richeson, "The Same Application Tomorrow," orrery `docs/local-signing-lab-report.md`, 18 November 2026. The bundle, its arguments and its log.

[4] Apple Inc., "acceptsFirstMouse(for:)," NSView, AppKit documentation. Whether a view takes the click that activates its window.

[5] Python Software Foundation, "The Python Profilers," Python 3 documentation (`cProfile`, `pstats`).
