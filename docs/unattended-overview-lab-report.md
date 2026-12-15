# When Nothing Fails and Nothing Happens: Four Quiet Faults in a Fleet's Queue, the One Fix They Share, and a Machine That Asks for a Hand

*Paul Richeson · Lab Report — IEEE Format · 14 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Fable 5.2) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: this is the overview of *Nine Days Unattended* [1], the same day's work told from higher up, with fewer figures and more of the architecture. The programs are orrery's: the keeper (`tools/fleet-queue.py`), the planner (`tools/plans/treadcore.py`), the heat hold (`tools/hearth_regulator.py`), the pack and the archive (`tools/growth.py`, `tools/fleet-archive.py`), the Dashboard (`tools/dashboard.py`, `src/dashboard.rs`), and the diagram tool that drew this report's figures (`tools/report/uml.py`, five kinds added this day).

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(unattended-overview/form/seal.html)

**TL;DR.** For nine days a fleet's queue kept every machine busy and moved nothing forward, and no program failed: four quiet faults stood one behind another. One kind of fix cures them all: keep every program's reasons, give every wait a clock, measure a thing in one place, and where only a hand can act, ask for the hand.

**Question.** How does a system that watches itself for failure go nine days without doing its main work, and what must change so that it says so?

**Summary.** Forty flags stood on the fleet's queue on 14 December, and thirty-six were one false sentence. Behind them the line's proof had not been asked for in nine days, because a machine's name was spelled wrong. Once read, it passed at z = 5.57 against a bar of 3, and a broken scratch folder kept it from being published. A queue that counted work no machine could take had read full for four days. Each fault was a pass that ended well, and each was mended with a check first seen to fail on the old tool. The afternoon added machines switched by hand, and an ask that the machine itself confirms.

!html(unattended-overview/form/films.html)

<!-- /form:front -->

**Abstract.** A fleet of computers plays a game against itself to find better ways to play it. For nine days in December its queue kept every machine busy and moved nothing forward, and no program reported a fault, because every step ended well. This report is about that quiet kind of fault: four of them, the one fix they share, and what a program should do when only a person's hand can act.

*Index Terms*: silent failure, observability, software architecture, fleet queue, watchdog, human in the loop, dashboard, UML.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Imagine a room full of toy robots that play a game all day, so they can get better at it. A helper gives each robot its next turn. One day the helper is told to wait for a robot that is not there, because someone wrote its name wrong. So the helper waits and waits. It is not broken, so nobody notices. We taught the helper to say out loud, "I am waiting, and here is why." And when a robot needs its switch pressed, the helper now asks a person nicely, with a picture, and then looks to see that it was done. (Figs. P1 and P2.)

!html(unattended-overview/form/pass1.html)

**For everyone.** A fleet of seventeen computers plays a game against itself to improve the game's brain. Two programs run it: a keeper that hands out jobs, and a planner that decides what the jobs are. For nine days the planner decided, correctly by its own rules, to ask for nothing important. It waited on a machine whose name was misspelled; then a leftover folder blocked the result, and a wrong count made the queue look full. Every step ended well, so no alarm rang. The fixes all make a program say why it is doing nothing. And for machines the queue cannot switch on or off, it now asks a person, and believes the machine, not a button. (Figs. P3 and P4.)

!html(unattended-overview/form/pass2.html)

**For the engineer.** The planner is a stateless pass. Every few minutes it reads the state S from files, writes the jobs J = f(S), and exits. A quiet fault is a pass with exit code 0 and no jobs, for a reason that is not in S. A flag is now raised when a line stands and t − t₀ ≥ 6 hours, where t₀ is when the proof was last asked for. The room was room = max(0, 4n − q), where n is the working machines and q the queued jobs; q now counts only jobs a working machine fits. The proof is a z test, z = μ ÷ se, the mean gain a seat over its standard error, published when z ≥ 3. (Figs. P5 and P6.)

!html(unattended-overview/form/pass3.html)

<!-- /form:passes -->

## I. The system, from the outside in

<!-- form:map1 -->

!html(unattended-overview/form/map1.html)

<!-- /form:map1 -->

Seventeen computers in one house play the game treadcore against itself [2]. One Mac is the console: it runs the app a person looks at, and the two programs that run the fleet. The others are workers, from fast machines with graphics cards down to five small Raspberry Pi boards.

<!-- form:s1 -->

!html(unattended-overview/form/s1.html)

<!-- /form:s1 -->

Two programs on the Mac share the work of running them. The keeper is the hands: one long-lived process that holds the queue and gives each job to a machine that can take it. The planner is the head, and it is not long-lived at all: every few minutes it starts, reads the whole state of the work from files, decides what jobs should exist, and exits. Nothing stays in its memory, so it cannot get stuck in a bad state. It can only decide the same wrong thing again.

<!-- form:g1 -->

!html(unattended-overview/form/g1.html)

<!-- /form:g1 -->

Beside those two stand three smaller deciders, each a short pass like the planner. The heat hold keeps the room at its temperature, because the fleet is also the house's heater [3]: it rests machines when the room is warm and brings them back when it cools. The nightly pack moves old game logs into an archive. And a sweep reads every flag, the sentences the queue raises for a person, and closes the ones whose cause has ended.

<!-- form:s2 -->

!html(unattended-overview/form/s2.html)

<!-- /form:s2 -->

The purpose of all of it is one slow loop. A change to the game's brain is tried in thousands of games. If it wins, it is promoted and becomes a generation on a line of proved changes. Now and then the whole line is proved again, as one, against the published game, and if it holds, the line is published: the game's main branch moves forward.

<!-- form:g2 -->

!html(unattended-overview/form/g2.html)

<!-- /form:g2 -->

## II. A quiet fault

<!-- form:map2 -->

!html(unattended-overview/form/map2.html)

<!-- /form:map2 -->

Every program in this system is watched for failure. A job that crashes is requeued. A machine that stops answering raises a flag. A planner pass that exits with an error has its words kept and shown. All of that worked, the whole nine days.

<!-- form:g3 -->

!html(unattended-overview/form/g3.html)

<!-- /form:g3 -->

What nothing watched for was success with no result. A pass can end well and have done nothing, in three ways. It can wait: a condition it checks is not met, so it asks for nothing and exits, correctly. It can skip: it meets a thing it does not recognize and passes over it. Or it can try, fail, print the reason, and still exit as if all were well. From the outside all three look like a pass with nothing to do.

<!-- form:s3 -->

!html(unattended-overview/form/s3.html)

<!-- /form:s3 -->

A quiet fault has one more property that makes it expensive: it does not grow. A crash repeats and piles up evidence. A quiet fault produces the same calm pass every few minutes for as long as it is left. The only signal is an absence, something that should have happened and did not, and an absence is seen by whoever happens to ask.

<!-- form:g4 -->

!html(unattended-overview/form/g4.html)

<!-- /form:g4 -->

## III. Four of them, one behind another

<!-- form:map3 -->

!html(unattended-overview/form/map3.html)

<!-- /form:map3 -->

**A gate that waited for a name.** The planner will not ask for the line's proof until every machine in the queue's list has built the line. Someone added a machine to that list with its name spelled wrong. No machine ever answered for it, and the gate stayed shut. The planner checked the gate every few minutes for nine days, found it shut, and exited, correctly. That is a wait.

<!-- form:s4 -->

!html(unattended-overview/form/s4.html)

<!-- /form:s4 -->

**A proof that passed, and a folder in its way.** With the gate open, the proof was read and the line passed clearly. To publish it, the planner replays the line onto the main branch in a scratch folder. The evening before, a button had been pressed six times in a few seconds, and six planners at once had left that folder broken. Every replay after that failed, and the planner printed the reason and exited well. That is a caught failure: the sentence that explained everything was printed all day and thrown away each time.

<!-- form:g5 -->

!html(unattended-overview/form/g5.html)

<!-- /form:g5 -->

**A queue that read full.** A promotion needs one last short job, and that job is given a share of the queue's free room. The planner measured the room by counting queued jobs, and many of those could not be taken by any working machine: background work for idle machines, and builds addressed to the misspelled name. So the queue read full while machines stood ready, and thirty-odd finished candidates waited four days for a minute of work. That is a wait, on a number that was wrong. Within an hour of the mending, a new generation was promoted and published by itself, the first in four days.

<!-- form:g6 -->

!html(unattended-overview/form/g6.html)

<!-- /form:g6 -->

**A pack that did not know a piece.** The nightly pack recognizes a finished read by its job's name and archives its logs. Five weeks earlier, large reads had been split into pieces so several machines could share one. A piece has a different kind of name, so the pack passed over every piece, every night, and the disk filled. That is a skip.

<!-- form:g7 -->

!html(unattended-overview/form/g7.html)

<!-- /form:g7 -->

They hid one another: nobody could meet the folder until the gate opened. And over all four lay noise: forty flags stood that morning, and thirty-six of them were a single false sentence from an unrelated check. The system was not silent. It was loud about the wrong thing.

<!-- form:g8 -->

!html(unattended-overview/form/g8.html)

<!-- /form:g8 -->

<!-- form:b1 -->

!html(unattended-overview/form/b1.html)

<!-- /form:b1 -->

## IV. One fix, four times

<!-- form:map4 -->

!html(unattended-overview/form/map4.html)

<!-- /form:map4 -->

The changes differ in their code and are the same in kind. There are four moves, and each fault took one or two of them.

<!-- form:g9 -->

!html(unattended-overview/form/g9.html)

<!-- /form:g9 -->

**Say why, where it will be read.** The planner's words are now kept on every pass, and a pass that says nothing leaves a line saying so. A proved line that does not publish raises a flag that carries the reason.

<!-- form:g10 -->

!html(unattended-overview/form/g10.html)

<!-- /form:g10 -->

**Watch for what should have happened.** A new flag is raised when a line has stood for hours and no proof has been asked for. This is the general cure for a wait: the wait itself gets a clock. The short job got a floor: it is asked for on every pass, however full the queue looks.

<!-- form:s5 -->

!html(unattended-overview/form/s5.html)

<!-- /form:s5 -->

**Count what is true.** The queue's room is now counted the way the keeper already counted it: only jobs that a working machine could take. Two programs had measured the same thing by two rules, and the fault lived in the difference.

<!-- form:g11 -->

!html(unattended-overview/form/g11.html)

<!-- /form:g11 -->

**Refuse at the door.** The keeper now refuses to add a machine whose name has never answered. A machine unreachable for half an hour no longer holds any gate. And each planner has a scratch folder of its own, so six presses at once cannot spoil one another.

<!-- form:g12 -->

!html(unattended-overview/form/g12.html)

<!-- /form:g12 -->

Each change began as one question to Paul, with a few answers, and nothing was built until he chose: "Present them as questions ... Let's do them one at a time." Each was made in a copy, with a check: a small program that states its claims as sentences and proves them on a made-up queue. Each check was run first against the old tool, to watch it fail there. A check that has never been seen to fail has not been shown to test anything.

<!-- form:s9 -->

!html(unattended-overview/form/s9.html)

<!-- /form:s9 -->

<!-- form:b2 -->

!html(unattended-overview/form/b2.html)

<!-- /form:b2 -->

## V. What only a hand can do

<!-- form:map5 -->

!html(unattended-overview/form/map5.html)

<!-- /form:map5 -->

The afternoon's question came from Paul, about the smallest machines: "The Raspberry Pis, a series of computers, don't support power off and on and wake-on-LAN. Add a way to disallow wake-on-LAN and powering off; instead show an icon asking the user to please turn off or on certain devices."

<!-- form:g13 -->

!html(unattended-overview/form/g13.html)

<!-- /form:g13 -->

The heat hold saves power by switching a resting machine off and waking it later with a packet sent over the network. Not every machine can do that. A small board stays down until someone pulls its plug and puts it back, and one large machine sometimes hangs on its way down and then hears no packet. For such machines the old design had two choices, and both were wrong: strand the machine, or never switch it off.

<!-- form:g14 -->

!html(unattended-overview/form/g14.html)

<!-- /form:g14 -->

The new design adds a third. Each machine may carry a mark. *Never* means it is left alone. *By hand* means the queue sends it nothing, but asks a person: please switch this one off, please switch this one on.

<!-- form:s6 -->

!html(unattended-overview/form/s6.html)

<!-- /form:s6 -->

How an ask ends is the design's one firm rule: the machine confirms it, not the person. The hold looks at every machine every few minutes anyway. When a machine it asked to have switched off stops answering, the ask is over. There is no "done" button, because a button would be a second account of the same fact, and the two would one day disagree.

<!-- form:s7 -->

!html(unattended-overview/form/s7.html)

<!-- /form:s7 -->

The first ask the system ever raised was wrong. It asked for a machine to be switched off because it was "doing nothing", and the machine was finishing a job. The rule lacked a clause: wait for the job in hand. Within minutes the rule had it, and the hold withdrew its own ask. An ask needs its tests more than most outputs do, because a person may simply obey it.

<!-- form:g15 -->

!html(unattended-overview/form/g15.html)

<!-- /form:g15 -->

The marks were tested the same way. Paul said of one machine, "whitewolf can switch itself off", and asked for its waking to be tried. It was switched off, sent its packet, and waited for. It did not come back. So it carries a third mark, for the half that a hand must do: the queue switches it off, and a person is asked only to switch it on.

<!-- form:g16 -->

!html(unattended-overview/form/g16.html)

<!-- /form:g16 -->

## VI. The Dashboard

<!-- form:map6 -->

!html(unattended-overview/form/map6.html)

<!-- /form:map6 -->

![Fig. 1. The Queue's Dashboard, drawn from the live queue at midday on 14 December: one ask with the power mark, two rows of flags, and each machine's last 24 hours as a strip.](unattended/dashboard.png)

Paul's sentence went on: "Perhaps a dashboard that shows a summary of the timeline, and these types of user confirmations." The Dashboard is that page. At the top it answers one question: does anything want a hand? An ask is a picture before it is a sentence: the power mark, two words, and the machine's name, large enough to read from the door. Under the asks are the flags a person must read, and under those the day, a strip for each machine, greener where it worked.

<!-- form:g17 -->

!html(unattended-overview/form/g17.html)

<!-- /form:g17 -->

Its architecture is one rule: the page measures nothing and decides nothing. Every figure on it belongs to another program and is read from the file that program keeps. This is the lesson of the full queue, applied on purpose: two programs that each work out the same number will some day differ.

<!-- form:s8 -->

!html(unattended-overview/form/s8.html)

<!-- /form:s8 -->

The same rule mended an older page. A machine the hold had rested used to be shown as "Paused", and one it had switched off as "Removed", as if a person had done it. The list now says whose rest it is.

<!-- form:g18 -->

!html(unattended-overview/form/g18.html)

<!-- /form:g18 -->

## VII. What is open, and the principle

<!-- form:map7 -->

!html(unattended-overview/form/map7.html)

<!-- /form:map7 -->

The machine that hangs on its way down still wants its button. One small board runs far hotter and slower than its twins. One fast machine drops a job now and then for no reason yet known. And an ask has no "not now".

<!-- form:g19 -->

!html(unattended-overview/form/g19.html)

<!-- /form:g19 -->

One thing is inferred and not seen: that the six presses broke the scratch folder. The check reproduces it, and nothing recorded it when it happened. That gap is this report's subject, turned on itself.

<!-- form:g20 -->

!html(unattended-overview/form/g20.html)

<!-- /form:g20 -->

A fault that crashes is found in a minute. A fault that ends well is found when someone asks why nothing has happened. So a system that must run unattended has to be built to answer that question before it is asked. Keep every program's reasons. Give every wait a clock. Measure a thing in one place. And where only a hand can act, ask for the hand plainly, and believe the machine, not the button.

<!-- form:g21 -->

!html(unattended-overview/form/g21.html)

<!-- /form:g21 -->

<!-- form:data -->

## Test Data and Simulations

Everything here is read from the queue's own records of 14 December. Each check states its claims as sentences and proves them on a made-up queue; each was run against the old tool, to see it fail there, and then against the new.

| What was measured | What it read |
|---|---|
| How long the proof went unasked | nine days |
| Flags standing that morning | 40, of which 36 were one false sentence |
| The line's proof, once read | passed: z = 5.57 against a bar of 3 |
| Generations published the same day | six |
| Jobs lost in the keeper's two restarts | none |

!html(unattended-overview/form/data.html)

The first chart is a replay of the measured dates, not a simulation. The second is a simulation: it runs the room's formula, room = max(0, 4n − q), over the number of working machines n, with q held at 47 by the old rule and 27 by the new. At the ten machines then working, the old count gives no room and the new gives thirteen jobs.

<!-- /form:data -->

## References

[1] orrery, *Nine Days Unattended: A Misspelled Machine, a Folder in the Way, a Queue That Read Full, and a Hand Asked for What Only a Hand Can Do*, lab report, 14 December 2026.

[2] orrery, *The Orrery Q Process: A Fleet, Two Learners and a Warm Room, Traced From the Outside In*, lab report, 19 November 2026.

[3] orrery, *Keeping the Room: How to Use, Read and Look After Orrery's Thermal Regulation*, lab report, 18 November 2026.
