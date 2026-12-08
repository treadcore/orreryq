# How to Use Orrery: The Window and Its Seven Chapters, Fourteen Use Cases From Forty-One Days of Its Own Logs, and How Its Reports Become Videos

*Paul Richeson · Lab Report — IEEE Format · 7 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `docs/howto/usage.json` and `docs/howto/use-cases.md` (every count here, from the queue's own record); `docs/howto/live/` (46 frames of every page, drawn today); `docs/howto/form.json` (this report's form); `README.md`, `docs/FEATURE_GUIDE.md`, `docs/plan.md`, `docs/film-directive.md`, `docs/series.html`. The report to see first: *The Orrery Q Process* [11].

## Abstract

<!-- form:front -->

!html(howto/form/seal.html)

**TL;DR.** Orrery is one window onto one queue: in 41 days its keeper started 98,302 jobs and its lanes finished 97,189, 8,735 machine-hours, almost all with no one at the controls, while a person acted 474 times in 127 sittings. This report teaches the app from its live screens and from those logs.

**Question.** How do you use Orrery, and how has it actually been used, by whom and through which screens, according to its own logs and the pages it draws today?

**Summary.** Orrery is the console of Orreryq: a queue in one folder, a keeper that hands each free lane its next job over ssh, a planner read fresh each pass, 17 lanes on 11 machines, and a window of seven chapters. From 28 October to 7 December 2026, the queue's 242,703 events record 97,189 jobs done, 8,735 machine-hours, on every one of the 41 days; 30,262 planner passes; 82 of the 87 promotions asked by auto mode; and, since 17 November, 517 of the 556 machine moves made by the hearth controller, which holds the room's temperature with the fleet's heat. A person, Paul at the window or Claude at his word (the log does not say which), acted 474 times in 127 sittings, most often to pause, finish or add one machine (106 times) or to ask for a run (92); a person's actions fell from 145 in the first week to 32 in the week the hearth took over. Fourteen live frames, drawn today by Orrery.app's own renderer, show each chapter, and the report ends with how a lab report becomes a page that reads itself aloud, a video, and a place in the series.

!html(howto/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later the same day, 7 December, two things changed what this report says (orrery's git log). Section VII's last sentence was overtaken that afternoon: the page was committed with the series index at 15:58 and pushed to main, the road to orreryq.com in Section VII's table; its read-along has not yet been filmed. And the form that Section VI describes grew. From 16:39 a report's form also holds two diagrams for each section of its body and one for each subsection; cards between paragraphs where the story turns, said as "So far ... Next"; corrections beside a number that does not add up, the number itself never changed; and an update like this one. Each numbered section opens with a "Where we are" card, and the film's text is set almost twice as large. From 20:23 one or two diagrams sit under every paragraph, played in place as the page is read, neither zoomed to nor captioned aloud. The form brief, tools/report/form-brief.md, tells both in its sections 3.6 and 3.7, and this report now has them.

<!-- /form:update -->

**Abstract.** This is the user's guide to Orrery, the program that runs Orreryq's fleet, written from two kinds of evidence and nothing else: the program's own drawing of its pages, made today from the live queue, and the queue's own record, 242,703 events from 28 October to 7 December 2026. It says what Orrery is and who uses it; how to build it and begin a session; what each of the window's seven chapters shows; fourteen use cases with their real counts; the patterns of use; how a report becomes a page that reads itself aloud, a video and a place in the series; how a page reaches its site; and what is not known.

*Index Terms*: user guide, operator console, job queue, fleet scheduling, use cases, event log analysis, read-along video.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Picture a room full of computers that play a tank game, all day and all night, to find out which way of playing is best. They share one list of jobs. A helper program, the keeper, gives each computer its next job the moment it is free. When the answer comes back, another helper, the planner, reads it and writes the next jobs. Orrery is the window where a person watches all of this: which computer is busy, which is resting, and what was found. Most of the time nobody needs to press anything. Now and then Paul presses a button: let this computer rest, bring that one back, try this idea. The computers' warmth even heats the house. And everything they find is written up as a report that reads itself aloud and becomes a video. (Figs. P1 and P2.)

!html(howto/form/pass1.html)

**For everyone.** Three kinds of actor use Orrery. The first is a person: Paul, the operator, at the window, or Claude, in a session, typing the same commands at his word; the log cannot tell the two apart. The second is the programs that do the work: the keeper, which hands each free lane its next job over ssh and copies the answer back, and the planner, read fresh each pass, which decides what the jobs are. The third is the hearth controller, which pauses, resumes, finishes and adds machines to hold the room at its target. A job's road is always the same: the planner writes it into the queue's folder, a free lane takes it, the machine runs it, the answer comes back, the planner reads it, and what holds goes on toward a promotion, which auto mode asks for by itself. The window's seven chapters follow that road: Machines, Projects, Queue, Results, Watch, Fleet and Settings. (Figs. P3 and P4.)

!html(howto/form/pass2.html)

**For the engineer.** The keeper asks the planner for a pass when q, the count of jobs a CPU lane could take, falls below L, the low water (7), and g, the seconds since the last pass, is over 20; and whenever g passes 300. A lane's busy share is D = Σtᵢ ÷ T, where tᵢ is its time on job i in a window T. Over the record, T = 965.7 hours, N = 97,189 jobs done and H = 8,735 machine-hours: the rate λ = N ÷ T ≈ 100.6 jobs an hour, the mean job W = H ÷ N ≈ 5.4 minutes, and the lanes busy on average B = λW = H ÷ T ≈ 9.0. A trial passes its held-out read at z ≥ 3 − e, where e is the ratchet's ease, at most 0.5; the line reaches main at z = d ÷ se ≥ 3, where d is its margin over main and se its standard error. (Figs. P5 and P6.)

!html(howto/form/pass3.html)

<!-- /form:passes -->

## I. What Orrery Is, and Who Uses It

<!-- form:map1 -->

!html(howto/form/map1.html)

<!-- /form:map1 -->

**Orrery is one window onto one queue.** Orreryq is the project: the fleet of ordinary machines that trains the bots of treadcore, a tank game, with its site at orreryq.com. The program is still called `orrery`, and on this Mac it is installed as Orrery.app [1]. Every job is a file in one folder, `~/code/treadcore/build/queue/grove`, and every answer comes back as a file: there is no server, no database and no message bus [1]. The same queue also runs crucible's islands on CUDA cards and Parliament Chess's net generations [2].

<!-- form:s1 -->

!html(howto/form/s1.html)

<!-- /form:s1 -->

| Piece | Where | What it does |
|---|---|---|
| The queue | `~/code/treadcore/build/queue/grove` | a job a file, with the folders `results`, `flags` and `runs`, and `events.jsonl`, the record this report counts |
| The keeper | `tools/fleet-queue.py` | hands each free lane its next job over ssh and copies the answer back; syncs every machine every 300 s; runs the chores every 60 s |
| The planner | `tools/plans/multi.py` | reads every result and writes the next jobs; read fresh each pass, so a change needs no restart |
| The lanes | 15 in `config.json`; 17 have run a job, on 11 machines | CPU lanes play treadcore's census; four CUDA lanes run crucible's islands |
| The hearth controller | `tools/hearth.py` | since 17 November, holds the room's temperature with the fleet's heat |
| The console | `src`, Orrery.app | one window, with a button for each thing a person may do and none for anything else |

<!-- form:g1 -->

!html(howto/form/g1.html)

<!-- /form:g1 -->

<!-- form:g2 -->

!html(howto/form/g2.html)

<!-- /form:g2 -->

**Who uses it.** From 28 October to 7 December 2026 [6], a person acted 474 times in 127 sittings, on 29 of the 41 days. The keeper started 98,302 jobs, and itself 55 times. The planner made 30,262 passes and asked for 268 runs by itself. The lanes finished 97,189 jobs, 8,735 machine-hours. The hearth controller made 517 machine moves from 17 November.

<!-- form:g3 -->

!html(howto/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(howto/form/b1.html)

<!-- /form:b1 -->

**The log does not say whether Paul or Claude acted.** It names the hand only for acknowledgments and purges, so the rest was inferred [6]. The hearth controller is credited with a machine event within 60 seconds of its own log line naming that machine; the keeper with what it writes by itself; and a person with everything else: Paul at the window, or Claude in a session typing the same verb at his word. Of the acknowledgments that carry a name, 18 say "operator", 5 "user", 3 "claude" and 2 "orrery session, Paul: fix it and resume".

<!-- form:g4 -->

!html(howto/form/g4.html)

<!-- /form:g4 -->

**Every button is a verb a person could type**: `tools/fleet-queue.py QUEUE VERB`, or `tools/fleet-verbs.py` for the verbs that only run a tool, so that a new button does not restart the keeper [5]. A press and a typed verb leave the same event. Without the `--operator` flag and an operator key, the window opens in the gallery posture: the same pages, and no verb to call [1], [3].

<!-- form:g5 -->

!html(howto/form/g5.html)

<!-- /form:g5 -->

## II. Getting It Running

<!-- form:map2 -->

!html(howto/form/map2.html)

<!-- /form:map2 -->

The Makefile is the front door [12]:

```sh
make build        # cargo build --release, under tools/mem-guard.sh on a Mac
make install      # ~/.local/bin/orrery; on a Mac also /Applications/Orrery.app
make install OPTIONS='--operator paul --fleet grove --queue DIR'
make sign-check   # signed by this Mac's identity, so macOS's grants survive an install
make voice        # the narrator for every film: espeak-ng, its own Python (1.4 GB), the models (650 MB)
make voice-check  # is the narrator ready
```

<!-- form:s2 -->

!html(howto/form/s2.html)

<!-- /form:s2 -->

**Orrery has no dependencies.** Its `Cargo.toml` names no dependencies, and cargo is all it needs [1]. The films are the exception: no kit for YouTube is made without the narrator, which `make voice` sets up once [7].

<!-- form:g6 -->

!html(howto/form/g6.html)

<!-- /form:g6 -->

**Opening it.** Orrery.app opens with the options it was last installed with, and it starts the keeper unless a person stopped it (the verb `autostart`). The header then says "keeper running", with a Stop button beside it (Fig. 1).

<!-- form:g7 -->

!html(howto/form/g7.html)

<!-- /form:g7 -->

<!-- form:b2 -->

!html(howto/form/b2.html)

<!-- /form:b2 -->

**A session starts with health** [4]:

1. Run `python3 tools/fleet-queue.py ~/code/treadcore/build/queue/grove health`, or open Settings, Keeper (Fig. 14). A BAD line comes before anything else.
2. Read Section 1 of `docs/plan.md`, and compare it with what health says now.
3. Take Paul's items to him first, then the work, top-down.
4. Keep the plan's rules, in its Section 6.

<!-- form:g8 -->

!html(howto/form/g8.html)

<!-- /form:g8 -->

**Where things are** [4]: the live queue, `~/code/treadcore/build/queue/grove`; the keeper and the planner, `tools/fleet-queue.py` and `tools/plans/treadcore.py`, both live, so edit a copy, test it, and copy it in; machines and recipes, `tools/machines.py`; report pages, `tools/report/all.sh`; the one plan, `docs/plan.md`.

<!-- form:g9 -->

!html(howto/form/g9.html)

<!-- /form:g9 -->

**Moving around.** Command and a digit opens a chapter: 1 Machines, 2 Projects, 3 Queue, 4 Results, 5 Watch, 6 Fleet, 7 Settings, in the order of the work [1]. The rail down the left holds a chapter's pages; a page's lamp is green when it has news and red when it wants a person [2].

<!-- form:g10 -->

!html(howto/form/g10.html)

<!-- /form:g10 -->

## III. The Screens, Chapter by Chapter

<!-- form:map3 -->

!html(howto/form/map3.html)

<!-- /form:map3 -->

**Every picture here was drawn today**, 7 December 2026, at about 15:06, by the installed Orrery.app's own `--frame` renderer from the live queue, through `tools/report/double-shots.sh` with `SHOTS=tools/report/feature-shots.list`: 46 frames at 1,400 by 860 pixels. Orrery.app was not open. These are not grabs of a window on the screen; they are the program's own drawing of each page from the live state, with the window's own drawing code. Fourteen are shown.

<!-- form:s3 -->

!html(howto/form/s3.html)

<!-- /form:s3 -->

### The page a person uses most, and what every page has

![Queue, Fleet: the queue's totals and switches, then a row for each machine with its job and its buttons](howto/live/3-fleet.png)

*Fig. 1. Queue, Fleet: 38 queued, 8 running, 97,116 done; a row a machine, with its job now and its buttons; three machines unreachable, two on the bench.*

**The header** holds the seven chapters, the fleet and how many machines answer ("7 of 11"), and the keeper's switch. **About this screen**, the line under it, opens six short answers: what the screen does, where it ties in, why it is drawn this way, what to look for, what is simulated, and why it helps. **Inspector on** means that pointing at almost anything says what it is, where its number came from and which file holds it (Fig. 5) [2].

<!-- form:g11 -->

!html(howto/form/g11.html)

<!-- /form:g11 -->

**Queue, Fleet** (Fig. 1) is where a person acts most. Its head is the queue's state, the last job finished, the last sync and the newest change read, with four switches for the whole fleet: Stop adding, Collect results and stop now, Sync now, and Shut the fleet down. Then a row a machine: columbia paused; nasser, xianjiang and bosporus unreachable ("its lane waits, and takes work when it answers"); xinanjiang and jaguaribe removed ("Add brings it back with its old settings"). A row's buttons are its CPU limit, Restart, Finish then out, Pause or Resume, Stop now and Remove, and the footer says what each does.

<!-- form:s4 -->

!html(howto/form/s4.html)

<!-- /form:s4 -->

### Machines and Projects

![Machines: the fleet's machines on the left, jaguaribe's probe and recipes on the right](howto/live/1-machines.png)

*Fig. 2. Machines, with jaguaribe selected: what its probe read, and each setup recipe as applied, not applied, not for it, or ready to run.*

**Machines** adds a computer: probe it, apply a recipe, join it to the queue. In Fig. 2, jaguaribe reads Alpine Linux v3.24 on a Xeon X5670, 24 threads, no GPU; its CUDA recipes read "not for it", PHP for Parliament Chess "not applied", and a package update "ready to run". **Apply is hard to press on purpose**: the machine's name must be typed, and the command runs in a terminal of its own, where the operator types the password; orrery never holds one [1]. The chapter's other pages: **Media**, the cards and images; **Storage**, the disks and shares; **Bench**, which layout of a machine's spare disks is fastest; **Firmware**, every part's firmware against its maker's; **Heat**, the temperatures and watts, and the Hearth, where the room's target and the controller's mode are set.

<!-- form:s5 -->

!html(howto/form/s5.html)

<!-- /form:s5 -->

<!-- form:b3 -->

!html(howto/form/b3.html)

<!-- /form:b3 -->

![Projects: three project cards, each machine's switch for each project, and crucible's ladder](howto/live/2-projects.png)

*Fig. 3. Projects: treadcore on the CPUs, crucible on the GPUs, Parliament Chess; each machine's switch for each project; crucible's ladder at the foot.*

**Projects** says which machine works on what (Fig. 3): a card a project, with its own Pause and Stop now; a switch for each machine and project; crucible's ladder of milestones, M0076 to M0083. Its verb, `assign NAME PROJECT on` or `off`, was used 14 times: 12 for crucible, 2 for Parliament Chess [6].

<!-- form:g12 -->

!html(howto/form/g12.html)

<!-- /form:g12 -->

### Queue: Runs, and the Pipeline's eight pages

![Queue, Runs: the kinds of run to ask for, and every run with how it ended](howto/live/3-runs.png)

*Fig. 4. Queue, Runs: the rotation's line, a button for each kind of run, and every run with how it ended.*

**Runs** asks for a one-off run, cancels one or accepts one (Fig. 4). The rotation reads "ON, one of each in turn". On the left, a button for each kind: spsa, tune, census, parts, switches, roundrobin, record, gauntlet, train, school, clips, families, promote; a run asked here goes first. On the right, every run: the placement runs `r0346` to `r0360` asked for a treadcore session on 2 December, `r0368` failed in red, and the newest promotions, each with a To main button.

<!-- form:s6 -->

!html(howto/form/s6.html)

<!-- /form:s6 -->

![Queue, Board: the line's tasks as a Gantt chart and a kanban, with the inspector open over one task](howto/live/0-inspector.png)

*Fig. 5. Queue, Board, with the inspector over one task: its state, machines, expected time and its source, what it waits on, and the file that holds it.*

**Board** is the whole line as tasks, a Gantt chart over a kanban, with the next essential task in red: "Build the generation. 9 depend on it" (Fig. 5). The inspector, over "Read on until decided", says it is running on calber and macmini, takes about 6 minutes ("the median the fleet measured in the last day"), waits on the search, and comes from `plan/pipeline.json`. **Flow** traces one real trial through the stages.

<!-- form:g13 -->

!html(howto/form/g13.html)

<!-- /form:g13 -->

![Queue, Timeline: six hours of every lane, measured left of now and forecast right of it, with the fleet's watts below](howto/live/3-timeline.png)

*Fig. 6. Queue, Timeline: six hours of every lane, colored by stage, a forecast from medians to the right of now, and the fleet's watts underneath.*

**Timeline** is every lane at six zooms, from the hour to months (Fig. 6). Left of now is measured; right of now is a forecast from medians, drawn hollow. Under it, the fleet's watts: 932 watts now, of 1,657 watts at full tilt. **Queued** lists what waits and runs, each with why: today, the build of `d584315` waits on each of the three unreachable machines.

<!-- form:g14 -->

!html(howto/form/g14.html)

<!-- /form:g14 -->

<!-- form:b4 -->

!html(howto/form/b4.html)

<!-- /form:b4 -->

![Queue, Values: the numbers that set how hard a generation is, with ranges, defaults and buttons](howto/live/3-values.png)

*Fig. 7. Queue, Values: the numbers that set how hard a generation is, each with its range and default; two are marked moved.*

**Values** holds the numbers that set how hard a generation is: "A press is live at the next plan, about a minute; no job restarts" (Fig. 7). Two are moved: Ease now, 0.45 errors (default 0.50), and Queue depth a machine, 2 jobs (default 4). A person moved a value 24 times, from 1 to 24 November, 9 of them back to the default [6].

<!-- form:g15 -->

!html(howto/form/g15.html)

<!-- /form:g15 -->

![Queue, Blame: every machine around the queue and its planner, with its busy and help shares](howto/live/3-blame.png)

*Fig. 8. Queue, Blame: every machine at a round table around the queue and its planner, with its busy and help shares over six hours.*

**Blame** answers who waits on whom (Fig. 8): "No machine waits on another: each wait is its own queue, its build, or the planner." Each box gives a machine's busy share and its help share, the small reads it took from the queue. A red arrow is the only real blame; a busy share under 90% is time to find [2]. **Lineup** gives every chain its own Gantt rows: today 138 trials, 12 going and 126 dead ends.

<!-- form:g16 -->

!html(howto/form/g16.html)

<!-- /form:g16 -->

![Queue, Hit Parade: today's tally, a row a lane and a column a kind of job](howto/live/3-parade.png)

*Fig. 9. Queue, Hit Parade, today: 1,242 jobs done, none failed, 82 an hour; a row a lane, a column a kind of job, a bar a day.*

**Hit Parade** tallies every job handed off, a row a lane and a column a kind, with the share that came back done (Fig. 9). Today: 1,242 done, 100.0% came back done, 82 an hour, 14.2 kWh over 15 hours. *[Correction, 7 December 2026: The record counts 984 jobs done on 7 December to 15:16 (the table under Test Data), 258 fewer than the Hit Parade's 1,242 for the same day. The Hit Parade also counts each planner pass as a job done, in a row of its own for the orchestrator (the treadcore planner's tally, tools/plans/treadcore.py); in the record, the jobs done and the planner's passes of 7 December reach 1,242 together at 15:05, just before the planner's pass of 15:06 that these frames show.]* Look for a share under 99% in amber or red [2].

<!-- form:g17 -->

!html(howto/form/g17.html)

<!-- /form:g17 -->

### Results: what the fleet found

Fourteen pages, under one headline: "grove found: 18 candidates (0 on today's defaults), 1496 improvements; auto mode on", beside the button Do it now: sync, promote, push.

<!-- form:s7 -->

!html(howto/form/s7.html)

<!-- /form:s7 -->

![Results, Generations, Roads: the GPU's road and the CPU's road to the game](howto/live/4-generations.png)

*Fig. 10. Results, Generations, Roads: the GPUs' road in blue, the CPUs' in orange, a box a stage with today's numbers, and no wire between them.*

**Generations** (Fig. 10) draws the two roads into the game. On the GPUs: a segment of 100 generations; a milestone that holds every floor and clears the bar (1.00 z today); a bridge read as the Gladiator; a net file on main. On the CPUs: a trial; its reads on 55 seeds, then about 190, then 400 no search has seen; 9 families, 22 gauntlets and 168 tests; the line, 4 generations on it; and main, reached at z of 3 or more (the last proof, z 3.86). No GPU number reaches the line's dials [1].

<!-- form:g18 -->

!html(howto/form/g18.html)

<!-- /form:g18 -->

<!-- form:b5 -->

!html(howto/form/b5.html)

<!-- /form:b5 -->

![Results, Flags: nothing needs attention](howto/live/4-flags.png)

*Fig. 11. Results, Flags, today: nothing needs attention; every flag is acknowledged.*

**Flags** is what needs a person, each acknowledged with a press. Fig. 11 is the page empty, as the record says: of 4,352 flag files, 916 needed a person, and none of those is open [6].

<!-- form:g19 -->

!html(howto/form/g19.html)

<!-- /form:g19 -->

![Results, Videos: the films in orrery's output folder, newest first](howto/live/4-videos.png)

*Fig. 12. Results, Videos: 65 films, newest first; trailer 17 selected, with its description and the text file to paste.*

**Videos** lists the 65 films in orrery's output folder, 411.1 megabytes, each with Open and Show (Fig. 12); selected is trailer 17, made on 6 December, 30 seconds long, with "the title, description and chapter marks, to paste". The other pages: Candidates, Found, Net, Nets, Growth (Measure and Purge), Lineage, Recordings (Keep, Drop), Montage, Algorhythm, Personas and Gauntlet [2].

<!-- form:g20 -->

!html(howto/form/g20.html)

<!-- /form:g20 -->

### Watch, Fleet and Settings

![Watch, Sessions: a terminal for each machine, each a tmux session](howto/live/5-sessions.png)

*Fig. 13. Watch, Sessions: a terminal for each machine, each a tmux session that outlives orrery; columbia's waits at a password prompt.*

**Sessions** is a terminal for each machine (Fig. 13). columbia's tile holds a recipe's command, stopped at its password prompt: this is where the operator types the password that orrery never holds. **Lab** is the room as a tile a machine. **Fleet, Orchestrate** says who may command the fleet: the certificate authority, the operator's certificate (651 hours left today), machines selected by a question, and verbs that report per machine. **Fleet, Chat** was used once, on 30 October, for test messages [6].

<!-- form:g21 -->

!html(howto/form/g21.html)

<!-- /form:g21 -->

![Settings, Keeper: every check a line, and the buttons Plan now, Sync now and Restart the keeper](howto/live/7-keeper.png)

*Fig. 14. Settings, Keeper: health in the window, every check a line with its lamp, and the buttons Plan now, Sync now and Restart the keeper.*

**Keeper** is health in the window (Fig. 14): "4 things want a look: boots, machines, boots, difficulty", then the keeper (pid 974 since 10:16, on the code on disk), the heartbeat, the certificate, the planning (a pass takes 27 s), the lanes (8 of 15 running), the line and the bar. **Plan now** asks the planner for work at the next beat; **Sync now** gathers every machine's record; **Restart the keeper** hands the running jobs to a new keeper on the code on disk. The chapter's other pages: After a cut, Long run, Ranges (only Paul decrees) and Commits.

<!-- form:s8 -->

!html(howto/form/s8.html)

<!-- /form:s8 -->

## IV. The Use Cases, From the Logs

<!-- form:map4 -->

!html(howto/form/map4.html)

<!-- /form:map4 -->

**Fourteen ways Orrery has been used**, read from the record of 28 October to 7 December 2026 [6]; "a person" is Paul, or Claude at his word.

<!-- form:s9 -->

!html(howto/form/s9.html)

<!-- /form:s9 -->

| Use case | Who | Where | What the logs show |
|---|---|---|---|
| UC1. Let the fleet run by itself | keeper, planner, lanes | header switch; Fleet, Timeline, Hit Parade | 98,302 started, 97,189 done, 8,735 machine-hours; jobs done on all 41 days |
| UC2. Promote in auto mode | planner, keeper | Candidates; Runs; Do it now | 87 promotion runs, 82 by auto mode; 43 generations archived |
| UC3. Pause and resume a machine | a person; the hearth | Fleet: Pause, Resume | a person 23 and 30; the hearth 112 and 127 |
| UC4. Take a machine out and back | a person; keeper; hearth | Fleet: Finish then out, Remove, Add | a person: 22, 10, 21; the keeper completed 156 Finishes, median 7.0 minutes |
| UC5. Ask for work, or take it back | a person | Runs; Plan now; `stop-job` | 92 runs asked, 10 canceled, 44 Plan now, 64 queued jobs stopped |
| UC6. Acknowledge flags | a person; keeper; sweep | Results, Flags | 916 needed a person, none open; 28 by a person, 430 by the keeper |
| UC7. Hold the room with the fleet's heat | hearth; a person sets its mode | Machines, Heat, Hearth | 12 mode changes; 517 machine moves |
| UC8. Cool a hot machine | keeper | Machines, Heat; `temps` | 319 hot, 315 cooled |
| UC9. Ride out a lost machine or a cut | keeper; autostart | Settings, After a cut | 549 jobs put back; 4 returns after a cut |
| UC10. Change the keeper's code | Claude; keeper; Restart | Settings, Keeper | 38 restarts for new code; 275 jobs handed over, none run twice |
| UC11. Restart machines after updates | keeper; a person | Fleet: Restart | 10 restarts, back in 72 to 316 s |
| UC12. Steer values and projects | Paul decides | Values; Projects | 24 values moved; 14 project assignments |
| UC13. Clear disks, make films | the chores | Growth, Recordings, Montage | 126 of 129 purges, 151.0 GB; 18 montages, 17 trailers |
| UC14. Stop the whole fleet | a person | Fleet: the four switches | 18 times, all 28 to 31 October; none since |

<!-- form:g22 -->

!html(howto/form/g22.html)

<!-- /form:g22 -->

<!-- form:g23 -->

!html(howto/form/g23.html)

<!-- /form:g23 -->

<!-- form:g24 -->

!html(howto/form/g24.html)

<!-- /form:g24 -->

<!-- form:g25 -->

!html(howto/form/g25.html)

<!-- /form:g25 -->

<!-- form:b6 -->

!html(howto/form/b6.html)

<!-- /form:b6 -->

Five of them in full: the one that is nearly all of the work, and four a person meets most.

<!-- form:g26 -->

!html(howto/form/g26.html)

<!-- /form:g26 -->

### UC1. Let the fleet run by itself

- **Actor and trigger:** the keeper, the planner and the lanes; a lane comes free, or the jobs a CPU lane could take fall under the low water mark (7).
- **Steps in Orrery:** none by a person, who watches Queue, Fleet, the Timeline and the Hit Parade.
- **What the logs show:** 97,189 jobs done on 17 lanes, on every one of the 41 days; 30,262 planner passes. Weights jobs, the census's reads, were 77,192 of them. Jobs done a week fell from 28,931 (week of 2 November) to 11,366 (week of 30 November) while the machine-hours held between 1,400 and 1,692: the jobs grew longer.
- **Example:** on 7 December at 15:06:39, saskatchewan-2 finished `e36605` after 260.7 s and started `w33404` in the same second.
- **Outcome:** the fleet works around the clock without a person.

<!-- form:s10 -->

!html(howto/form/s10.html)

<!-- /form:s10 -->

### UC3 and UC4. Pause one machine, or take it out and bring it back

- **Actor and trigger:** a person, and since 17 November the hearth; maintenance, a hot or failing machine, or a run that must wait.
- **Steps in Orrery:** Queue, Fleet (Fig. 1): Pause and Resume; Finish, then out; Remove; Add. The verb is `machine NAME`, with `pause`, `resume`, `finish`, `remove` or `add`.
- **What the logs show:** a person made 106 machine moves: 23 pauses, 30 resumes, 22 Finishes, 10 Removes, 21 Adds. The keeper completed 156 Finishes, a median 7.0 minutes after the request.
- **Example:** on 5 December at 06:54:02, saskatchewan-cuda was paused for a test; at 09:57:26, on Paul's "resume it", it was resumed and took segment `x-saskatchewan-cuda-0011` in the same second.
- **Outcome:** no job is lost, and a machine on the bench comes back with its old settings.

<!-- form:s11 -->

!html(howto/form/s11.html)

<!-- /form:s11 -->

### UC6. Read and acknowledge flags

- **Actor and trigger:** a person; the keeper; the flag sweep. A red lamp on a page's rail.
- **Steps in Orrery:** Results, Flags: Acknowledge, or Acknowledge all. Acknowledging a job stranded on a paused or removed machine rehomes it.
- **What the logs show:** 18 presses of Acknowledge all (247 flags) and 10 single ones; the keeper cleared 430 itself, and 114 sweeps 233 more.
- **Example:** on 24 November at 16:28:57, Acknowledge all unpinned five queued island segments, `x-calber-cuda-4048` to `4052`. Since 26 November an island segment keeps its pin.
- **Outcome:** every flag that needed a person was answered (Fig. 11).

<!-- form:s12 -->

!html(howto/form/s12.html)

<!-- /form:s12 -->

### UC7. Hold the room's temperature with the fleet's heat

- **Actor and trigger:** the hearth controller, with Paul setting its mode; the room against its target of 26.7 °C (80.1 °F), read about every 5 minutes.
- **Steps in Orrery:** Machines, Heat, Hearth: the target's buttons, Act, Full tilt and Back to advise; the verb `hearth mode`, with `act`, `full`, `advise` or `off`. The controller acts only through the queue's own commands.
- **What the logs show:** 12 mode changes, all by a person (act 7, full tilt 5); 517 machine moves by the controller, 132, 214 and 152 a week.
- **Example:** on 7 December at 15:07:12 its log says "too cold and not rising, 235 W to add: whitewolf-cuda takes work again", and the queue says "machine resume whitewolf-cuda" in the same second.
- **Outcome:** since 17 November the hearth has made 517 of the 556 machine moves.

<!-- form:s13 -->

!html(howto/form/s13.html)

<!-- /form:s13 -->

### UC9. Ride out a lost machine or a power cut

- **Actor and trigger:** the keeper; ssh to a machine fails, or the house loses power.
- **Steps in Orrery:** none, unless the Mac is off; then opening Orrery starts the keeper, and Settings, After a cut says what the cut did.
- **What the logs show:** 438 "host unreachable", 415 "host back", 549 jobs put back; four returns after a cut, each started by autostart.
- **Example:** on 5 December the Mac booted at 10:15:12, and at 10:16:45 autostart started the keeper, pid 974, which put back 12 jobs. It is the keeper of Fig. 14, still running.
- **Outcome:** the work resumes with no action but opening the console.

<!-- form:s14 -->

!html(howto/form/s14.html)

<!-- /form:s14 -->

## V. How It Is Actually Used

<!-- form:map5 -->

!html(howto/form/map5.html)

<!-- /form:map5 -->

**Almost everything runs unattended**: 98,302 jobs, 30,262 planner passes, 82 of the 87 promotions, 430 stranded flags cleared by the keeper, 319 heat cutbacks, 549 jobs put back from lost machines, 275 jobs handed across keeper restarts, 126 of the 129 purges, 18 montages and 17 trailers, and since 17 November, 517 machine moves by the hearth [6].

<!-- form:s15 -->

!html(howto/form/s15.html)

<!-- /form:s15 -->

**A person acts in sittings.** The 474 actions came in 127 sittings (actions under 30 minutes apart), about 3.7 a sitting, on 29 of the 41 days. The busiest hours were 16:00 (59 actions), 12:00 (53) and 18:00 (48); 345 of the 474 fell between 09:00 and 18:59. Friday had the most, 137.

<!-- form:g27 -->

!html(howto/form/g27.html)

<!-- /form:g27 -->

**Hands-on fell as the fleet learned to run itself.** A person's actions a week went 145, 109, 69, 32, 49, 70. The first two weeks were for building and testing; from 17 November the hearth took over the machine moves (Fig. T1).

<!-- form:g28 -->

!html(howto/form/g28.html)

<!-- /form:g28 -->

<!-- form:b7 -->

!html(howto/form/b7.html)

<!-- /form:b7 -->

**What a person does most** (Fig. T2): machine moves (106), runs asked (92), queued jobs stopped (64), Plan now (44), acknowledgments (28), values moved (24), project assignments (14) and hearth mode changes (12).

<!-- form:g29 -->

!html(howto/form/g29.html)

<!-- /form:g29 -->

**Some things were tried and left.** Chat was used once, approval by hand once (4 November), and the fleet-wide stops last on 31 October. Since then a person has acted on one machine or one job at a time.

<!-- form:g30 -->

!html(howto/form/g30.html)

<!-- /form:g30 -->

**So use it the way it has been used.** Open the window and let it start the keeper. Read health first. Look at Flags for anything red. Act on one machine at a time on Queue, Fleet, and ask for a run when there is a question to read. Move a value only on Paul's word, and leave the rest to the keeper, the planner and the hearth.

<!-- form:g31 -->

!html(howto/form/g31.html)

<!-- /form:g31 -->

## VI. The Reports, the Videos and the Series

<!-- form:map6 -->

!html(howto/form/map6.html)

<!-- /form:map6 -->

**A lab report is one question, answered in IEEE form**: `docs/NAME-lab-report.md`, with its title, masthead, byline, companions, Abstract, sections in Roman numerals and References, in US English, Paul's words quoted corrected [7].

<!-- form:s16 -->

!html(howto/form/s16.html)

<!-- /form:s16 -->

**Its form is written as data and drawn.** `docs/NAME/form.json` holds the front, the three passes with two diagrams each, and the test data. `tools/report/form.py` draws the diagrams with `tools/report/uml.py`, outside in, each a short silent loop, and puts the form into the report between its markers [8].

<!-- form:g32 -->

!html(howto/form/g32.html)

<!-- /form:g32 -->

**The page.** A report's line in `tools/report/all.sh` names its title and eyebrow, and `build.py` makes its page; `produce.py page NAME` does the same for one report, and `collect.py` lists every page in `docs/reports.html` [7].

<!-- form:g33 -->

!html(howto/form/g33.html)

<!-- /form:g33 -->

<!-- form:b8 -->

!html(howto/form/b8.html)

<!-- /form:b8 -->

**The page reads itself aloud.** Its bar has a Read aloud button: the page scrolls as it is read in the browser's voices, the report in one, the tables in a second, the figures' captions in a third, each film and diagram played as it is reached. Escape, the wheel or a touch stops it; **Shift-click scrolls at reading pace without the voice** (`tools/report/page.html`).

<!-- form:g34 -->

!html(howto/form/g34.html)

<!-- /form:g34 -->

**The video is the page, read along.** `tools/report/teleprompt.py` films the page as orrery's narrator reads it, a voice from a rotation of ten on three engines, the ledger in `docs/voices.json`; each film is zoomed to full screen and played. `produce.py lines NAME` prints what will be said before the render; `tools/voice/run hear` hears it back after. The read-along goes to `output/youtube/NAME`, outside the repository, for Paul to take to YouTube [7], [9].

<!-- form:g35 -->

!html(howto/form/g35.html)

<!-- /form:g35 -->

**The series.** `tools/report/series.py --build` writes `docs/series.md` and `docs/series.html` from `docs/series/catalog.json`: ten topics, where to start, and each topic's watch order, each report after the ones it names to watch first [10]. This report is in Start here, after *The Orrery Q Process* [11].

<!-- form:g36 -->

!html(howto/form/g36.html)

<!-- /form:g36 -->

## VII. Deployment: How a Page Reaches Its Site

<!-- form:map7 -->

!html(howto/form/map7.html)

<!-- /form:map7 -->

| Site | Repository | How a page gets there |
|---|---|---|
| orreryq.com | orrery, the repository's root | commit the page and its `NAME/form` folder; `python3 tools/report/collect.py`; commit; push `main`; GitHub Pages builds it |
| treadcore.org | treadcore | a branch in a worktree; the page and its records; a pull request that Paul merges |
| copallinux.org | copal, `docs` | commit on `main` from a worktree; push |
| Parliament Chess | chess, `docs` | a worktree; fast-forward `main`; push with the `gh` credential helper |

<!-- form:s17 -->

!html(howto/form/s17.html)

<!-- /form:s17 -->

<!-- form:b9 -->

!html(howto/form/b9.html)

<!-- /form:b9 -->

The table is the directive's [7]. **What is never done:** a video is never uploaded; it waits in the `output` folder for Paul. `~/code/treadcore` is never edited in place: it is the live queue's checkout, and its `crucible` folder ships to the islands. `~/code/chess` is never edited in place either, because the planner commits and pushes it each pass. Root is Paul's, and reboots, queue changes and mode changes are his word [4]. This report's page is built here, and is not committed, pushed or filmed.

<!-- form:g37 -->

!html(howto/form/g37.html)

<!-- /form:g37 -->

## VIII. What Is Not Known, and What Is Open

<!-- form:map8 -->

!html(howto/form/map8.html)

<!-- /form:map8 -->

- **Who pressed what.** The record does not tell Paul from Claude, except in 5 acknowledgments; every "person" count here is the two together.
- **The hearth's moves are inferred** from its own log, whose times carry no dates; the dates were rebuilt from the clock passing midnight [6].
- **Where Heat lives.** The use-case notes place Heat under Queue; the program's page table, `src/route.rs`, and today's Machines frame place it under Machines. This report follows the program. No frame shows Bench, Firmware, Heat or After a cut: the shot list has no line for them.
- **Two counts of jobs done.** The Queue pages say 97,116 at about 15:11; the record says 97,189 by 15:16. They were read minutes apart and by different counts, and are not reconciled here.
- **The sync interval.** `config.json` sets 300 s; the Keeper page's note under Sync now says "each half hour". Which is meant was not checked. *[Correction, 7 December 2026: Checked since: the keeper reads its sync interval from config.json, 300 s here, and takes its own default of 1,800 s, the half hour, only when config.json sets none (tools/fleet-queue.py); the note on the Keeper page is fixed text that names that default (src/training.rs). The record agrees with 300 s: 9,920 syncs (use-cases.md) in 965.7 hours, which is 3,476,520 s, is one every 350 s on average, and on 7 December they came five minutes apart (15:01:04, 15:06:04, 15:11:12).]*
- **A lane that cannot run.** `xianjiang` is in `config.json`, but its name does not resolve, and it has never run a job; the machine that ran jobs is `xinanjiang`, now on the bench.
- **Two frames not checked against the window**: Projects shows Parliament Chess with "no plan", and every Lab tile reads "off bus".
- **This report's diagrams** were looked at as stills; their motion, and its read-along, were not checked.

<!-- form:s18 -->

!html(howto/form/s18.html)

<!-- /form:s18 -->

<!-- form:data -->

## Test Data and Simulations

What was counted, and how. The record is the queue's own, events.jsonl in ~/code/treadcore/build/queue/grove: 242,703 lines from 28 October 2026 at 09:34:56 to 7 December 2026 at 15:16:00, read from a copy frozen at that time, with the hearth controller's hold.log, the flag and run files, keeper.log and the git log of orrery. A job's machine-hours are counted in the week it finished. Weeks are ISO weeks, Monday first: the first holds the five days from 28 October, the last one partial day. A person is every action that the keeper, the planner and the hearth controller did not write themselves.

| Week of | Jobs done | Machine-hours | Minutes a job | Lanes busy | A person's actions | Hearth moves |
|---|---|---|---|---|---|---|
| 26 October (from 28 October) | 11,484 | 663 | 3.5 | 6.0 | 145 | 0 |
| 2 November | 28,931 | 1,663 | 3.4 | 9.9 | 109 | 0 |
| 9 November | 19,664 | 1,692 | 5.2 | 10.1 | 69 | 0 |
| 16 November | 13,355 | 1,603 | 7.2 | 9.5 | 32 | 132 |
| 23 November | 11,405 | 1,400 | 7.4 | 8.3 | 49 | 214 |
| 30 November | 11,366 | 1,567 | 8.3 | 9.3 | 70 | 152 |
| 7 December (to 15:16) | 984 | 147 | 9.0 | 9.6 | 0 | 19 |

!html(howto/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the person and hearth columns of the table above for the five full weeks from 2 November, and Fig. T2 a replay of a person's actions by kind (Section V). Two columns of the table are computed, not counted, each from one stated formula: minutes a job, W = 60 × H ÷ N, and lanes busy, B = H ÷ T, where H is the week's machine-hours, N its jobs done and T its hours (168 for a full week, 110.4 for the first and 15.3 for the last). They show what the bare counts hide: the jobs grew from about 3.5 minutes to over 8 while the machine-hours a week held between 1,400 and 1,692, so the fall in jobs a week after early November was longer jobs, not fewer hours of work. No model is run forward here.

<!-- /form:data -->

## References

[1] P. Richeson and Claude Code, "Orreryq — the Orrery Queue," orrery `README.md`, 6 December 2026.

[2] P. Richeson and Claude Code, "Orreryq — feature guide," orrery `docs/FEATURE_GUIDE.md`, 6 November 2026, last changed 2 December 2026.

[3] P. Richeson and Claude Code, "The museum interface," orrery `docs/console.md`, 11 September 2026.

[4] P. Richeson and Claude Code, "The Plan: Where Everything Stands, and What Comes Next," orrery `docs/plan.md`, 4 December 2026, Sections 0, 1, 5 and 6.

[5] P. Richeson and Claude Code, orrery `tools/fleet-queue.py` (4 December 2026) and `tools/fleet-verbs.py` (3 December 2026), their docstrings.

[6] P. Richeson and Claude Code, "How Orrery Is Used: Use Cases From Its Own Logs," orrery `docs/howto/use-cases.md` and `docs/howto/usage.json`, 7 December 2026.

[7] P. Richeson and Claude Code, "The Film Directive," orrery `docs/film-directive.md`, 13 November 2026, last changed 7 December 2026.

[8] P. Richeson and Claude Code, "The Form Brief," orrery `tools/report/form-brief.md`, 7 December 2026.

[9] P. Richeson and Claude Code, "Everything Read," orrery `docs/everything-read-lab-report.md`, 6 December 2026.

[10] P. Richeson and Claude Code, "The Series," orrery `docs/series.md`, 7 December 2026.

[11] P. Richeson and Claude Code, "The Orrery Q Process: A Fleet, Two Learners and a Warm Room, Traced From the Outside In," orrery `docs/orreryq-lab-report.md`, 19 November 2026.

[12] P. Richeson and Claude Code, orrery `Makefile`, 6 December 2026.

[13] Object Management Group, "Unified Modeling Language, version 2.5.1," OMG formal/17-12-05, 2017.
