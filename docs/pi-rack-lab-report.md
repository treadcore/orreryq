# One Switch, Eight Slots: Sixteen Computers Found by Their Cables, a Fan Measured by Five Boards, and a Rack Only a Hand Can Switch

*Paul Richeson · Lab Report — IEEE Format · 16 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Fable 5.2) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: *When Nothing Fails and Nothing Happens* [1], which first asked a person to switch what only a hand can switch; *Keeping the Room* [2], whose hold and telemetry this report reads; *Where a CM4 Boots From* [3] and *A 32 GB Card Cannot Hold the Full Monty* [4], Copal's reports on these boards and their cards. This is a working report: the three installs and the fan's test are still to come, and their sections stand open.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(pi-rack/form/seal.html)

**TL;DR.** Sixteen computers are on, and the look-alike boards among them were named by pulling one network cable at a time. A 90 mm fan cooled every Raspberry Pi in the rack by 23 to 33 °C at the same work, but whether its air reaches every slot still needs a test.

**Question.** Which computer is which, does the new fan cool every board in the rack, and how should a rack be rested when only a hand can switch it?

**Summary.** Four of sixteen computers were off the network at eight in the morning, and all sixteen answered by 08:15. Two boards were first named too soon, from the first sign seen, and at least one of the names was wrong; pulling one network cable at a time then named the four look-alikes, in the order they stand. With the fan, the five boards' median processor temperatures fell from between 65.7 and 80.5 °C to between 34.5 and 49.3 °C, at the same load. Four of the boards share one power strip, and the whole rack is to have one switch, so a single board that shuts itself down can come back only by cutting power to the rest: Paul chose that a hot board rests and nothing powers off by itself, which is how the fleet already stands. Three more boards are still to be installed.

!html(pi-rack/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 16 December 2026.** The top row is being filled, one hands-free SD card at a time, with no screen and no keyboard (how-to: copal docs/headless-card.md). Yarra installed itself and finished at 15:37; it takes slot 1C. Danube started at 16:24 and installs now; it goes to 1B when it has finished. A third card goes straight into the board in 1A. Paul: "I'll plug that one in, cowboy, right into the rack at 1A. So the one we are working on (danube) will go to 1B, and this next new SD card will go to 1A." Yellowstone, in 1D, skipped 168 packages at its install on 11 December, because the console level left Alpine's community collection off; new cards turn it on in stage 1, and yellowstone waits for its three stages to run again.

<!-- /form:update -->

**Abstract.** On the morning of 16 December, four of a home fleet's sixteen computers were off the network, and the computers wore no labels. The four were brought back and the five Raspberry Pis named, the look-alike boards by pulling one network cable at a time. A 90 mm fan had gone into the rack that holds the Raspberry Pis, and the boards' own sensors show what it did. Four of the boards share a power strip that only a hand can switch, and the whole rack is to have one switch, which sets how a hot rack must be rested. This report gives the method, the measurements and their limits, the rule Paul chose for the shared switch, and open sections for three boards still to be installed.

*Index Terms*: Raspberry Pi, fleet, labeling, cooling, thermal time constant, telemetry, shared power, nouveau, Copal.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Imagine eight little shelves with five tiny computers on them, and nobody wrote their names down. So we play a game. We unplug one string and ask, "Who went quiet?" Only one computer stops talking, and now we know its name! We stick the name on. The little computers were also hot, like a car in the sun, so Paul gave them a fan. Now they are much cooler. And they all share one light switch. If we turn off one, we turn off everybody. So when they get too hot, we let them take a nap first. (Figs. P1 and P2.)

!html(pi-rack/form/pass1.html)

**For everyone.** A house runs sixteen computers that play a game against themselves all day. Four had dropped off the network, and four of the smallest look alike. A program on the Mac called to all sixteen every second while Paul pulled one network cable at a time, and the one that stopped answering was the one in hand. The same small boards write down their own temperature every five seconds. Those notes show that when the new fan started, every board cooled by 23 to 33 degrees for the same work. But the rack is to have one switch, worked by hand, and a board that shuts itself down cannot wake up alone. So the safe answer to heat is rest, and the switch is the last step, by hand. (Figs. P3 and P4.)

!html(pi-rack/form/pass2.html)

**For the engineer.** Treat a board as one store of heat. Its steady rise over the air is ΔT = P × R, where P is the power it turns to heat and R is its thermal resistance to the air. After a change it nears its new level T₁ as T(t) = T₁ + (T₀ − T₁) × e^(−t ÷ τ), where T₀ is the old level, t the time since the change, and τ = R × C, with C the board's heat capacity [6]. At equal load P is nearly equal, so the ratio of rises, after over before, is the ratio of the resistances. Over the room's probe it is 0.43 for yellowstone, 0.42 for ijssel, 0.36 for skagerrak, 0.42 for pukaki and 0.21 for zambezi. The measured τ with the fan is 91, 141 and 117 seconds for the first three. The air at the rack was not measured, so the ratios are provisional. (Figs. P5 and P6.)

!html(pi-rack/form/pass3.html)

<!-- /form:passes -->

## I. The fleet and the rack

<!-- form:map1 -->

!html(pi-rack/form/map1.html)

<!-- /form:map1 -->

Sixteen computers play the game treadcore against itself [1], and a Mac keeps the queue that gives them their jobs. Five of the sixteen are Raspberry Pis: four Compute Module 4 boards and one Raspberry Pi 3 Model B. They stand in a rack of two rows of four, and since this morning each slot and each board has a name and a label.

<!-- form:s1 -->

!html(pi-rack/form/s1.html)

<!-- /form:s1 -->

| Row | A | B | C | D |
|---|---|---|---|---|
| 1, top | empty | empty | empty | yellowstone |
| 2, bottom | ijssel | zambezi | skagerrak | pukaki |

Paul, 16 December: "Can you place them all on a single-switch Pi rack? A human can only switch the rack on and off, and we should switch it off when it overheats, or at least [let it] sit dormant. We have 3 more Pi installs to do; eventually we will have the top row filled with Raspberry Pi 4s ... I also installed a 90 mm fan in the Pi rack. I want to see if the airflow is getting everywhere, measured."

<!-- form:g1 -->

!html(pi-rack/form/g1.html)

<!-- /form:g1 -->

## II. Sixteen computers, found and named

<!-- form:map2 -->

!html(pi-rack/form/map2.html)

<!-- /form:map2 -->

At eight in the morning twelve of the sixteen answered. Nasser and xinanjiang, two Acer laptops, had been silent since 22:07 the evening before, and pukaki since 22:08. Zambezi went between 07:49:44, its last temperature reading, and 07:51:47, when the queue took its job back. By 08:15 all sixteen answered.

<!-- form:s2 -->

!html(pi-rack/form/s2.html)

<!-- /form:s2 -->

**Two names were given too soon.** At 08:14 one dark board was plugged back in, zambezi answered first, and the pair called that board zambezi. But ijssel, zambezi, skagerrak and pukaki had all started between 08:13:44 and 08:14:01: the power strip had gone off and on under all of them, and the first to answer proved nothing. At 08:24 skagerrak went silent, and was named as the board in Paul's hand. Two seconds later yellowstone went too, and yellowstone was the one Paul had unplugged.

<!-- form:g2 -->

!html(pi-rack/form/g2.html)

<!-- /form:g2 -->

**The test that settled it moves one thing.** A watcher pings all sixteen computers every second. Paul pulls one network cable and leaves it out. The name that goes silent is the board, if all fifteen others still answer. The board keeps its power, and nothing else on the strip is touched.

<!-- form:s3 -->

!html(pi-rack/form/s3.html)

<!-- /form:s3 -->

| Out | Back | The only one of sixteen silent | Its slot |
|---|---|---|---|
| 08:29:59 | 08:31:59 | pukaki | 2D |
| 08:32:26 | 08:34:52 | skagerrak | 2C |
| 08:35:19 | 08:40:02 | zambezi | 2B |
| 08:41:25 | 08:41:49 | ijssel | 2A |

The four names came out in the order of the bottom row, from right to left, and Paul gave the rack's map afterward. So the order is a second, separate sign that the names are right. The test also caught a wrong cable: at 08:40 a cable was said to be out, all sixteen still answered, and ijssel's own record showed its link had not moved.

<!-- form:g3 -->

!html(pi-rack/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(pi-rack/form/b1.html)

<!-- /form:b1 -->

**What it cost.** Between 08:13 and 08:42 the queue took ten jobs back from the Pis and gave them out again: six after a loss of power, and four after a network cable was pulled. No job was lost, but each had to be given out again. Zambezi also lost its power once, at 08:38, while its cable was out. A board to be named should be paused first, and that is the one change to make to the method.

<!-- form:g4 -->

!html(pi-rack/form/g4.html)

<!-- /form:g4 -->

## III. The fan

<!-- form:map3 -->

!html(pi-rack/form/map3.html)

<!-- /form:map3 -->

The boards write their temperature to a file every five seconds, so the fan's effect was already recorded when it was asked for. Nobody wrote down when the fan was switched on. Three boards that stayed up all began to cool within 19 seconds of one another, at 07:51:20, 07:51:38 and 07:51:39. That is taken here as the moment the fan started. Asked whether he turned it on at about 07:50, Paul answered: "Yes, about then."

<!-- form:s4 -->

!html(pi-rack/form/s4.html)

<!-- /form:s4 -->

<!-- form:g5 -->

!html(pi-rack/form/g5.html)

<!-- /form:g5 -->

| Board | Slot | Before, °C | After, °C | Fall, °C | Readings after |
|---|---|---|---|---|---|
| yellowstone | 1D | 80.5 | 49.3 | 31.2 | 324 |
| ijssel | 2A | 71.0 | 44.7 | 26.3 | 343 |
| zambezi | 2B | 66.7 | 34.5 | 32.2 | 225 |
| skagerrak | 2C | 77.4 | 44.7 | 32.7 | 227 |
| pukaki | 2D | 65.7 | 42.3 | 23.4 | 284 |

Each number is a median of the processor's temperature, only from readings with the board about half busy, from 42 to 62 percent, and up for at least five minutes. Before is 05:00 to 07:45 that morning. For pukaki, which was off then, it is 16:00 to 22:00 the day before, when it last ran. After is 08:15 to 08:52. The processors' median clock speeds were the same before and after.

<!-- form:g6 -->

!html(pi-rack/form/g6.html)

<!-- /form:g6 -->

**Every board cooled, by 23 to 33 °C.** The least helped is pukaki, at the right end of the bottom row, and the hottest is still yellowstone, alone in the top row. Yellowstone is a different chip, so its 49 °C cannot be set against the others' 45. Zambezi's reading is the thinnest: 225 readings, about 19 minutes, with a restart in the middle.

<!-- form:g7 -->

!html(pi-rack/form/g7.html)

<!-- /form:g7 -->

**It ends a real problem.** A Pi rests when its processor reaches 85 °C. Between 10 and 16 December, yellowstone had reached it six times, the last time for 351 minutes, and skagerrak sixteen times. Fully busy in the small hours of 16 December, yellowstone had sat at a median of 84.8 °C. With the fan, no board has been above 59 °C.

<!-- form:g8 -->

!html(pi-rack/form/g8.html)

<!-- /form:g8 -->

<!-- form:b2 -->

!html(pi-rack/form/b2.html)

<!-- /form:b2 -->

**A chip's temperature is not airflow.** A sensor says how warm a chip is, and that depends on its work, its heat sink and the air's own temperature as well as on the air's speed. One reading shows the limit: pukaki's drive reads 21.8 °C while the room's probe reads 26.1 °C. Either that sensor reads low, or the air at the rack is cooler than the air at the probe. So the falls can be trusted, and the rises above the room cannot yet.

<!-- form:g9 -->

!html(pi-rack/form/g9.html)

<!-- /form:g9 -->

**The test that would answer Paul's question.** Give every board the same load. Run 30 minutes with the fan on, 30 with it off, and 30 with it on again, with a thermometer in the air at the fan's inlet. Compare the rise of each board over that inlet. Then do it again with the top row full, because three empty slots are three open windows, and filling them will change where the air goes. A strip of tissue held at each slot shows, at once, whether air moves there.

<!-- form:s5 -->

!html(pi-rack/form/s5.html)

<!-- /form:s5 -->

## IV. One switch for the rack

<!-- form:map4 -->

!html(pi-rack/form/map4.html)

<!-- /form:map4 -->

A Raspberry Pi that has shut itself down stays down until its power goes off and on, and these boards hear no wake packet. On a shared strip, that switch belongs to every board on it: to four today, by Paul's word, and to the whole rack in his plan. To bring back one board, a hand must cut the power of all the others. So no single board should ever be powered off by a program. The record shows the strip at work: on 15 December yellowstone, ijssel, zambezi and skagerrak all started within four seconds of one another, at 22:04. This morning yellowstone did not restart with the others, so it may have moved to another outlet.

<!-- form:g10 -->

!html(pi-rack/form/g10.html)

<!-- /form:g10 -->

**What is true today.** All five boards are marked as never switched: the heat hold sends them no power-off and asks nobody. Each board already rests by itself at 85 °C. It finishes its job, takes nothing new, and returns at 77 °C. Resting is the dormant state Paul asks for, and no hand is needed to leave it.

<!-- form:g11 -->

!html(pi-rack/form/g11.html)

<!-- /form:g11 -->

<!-- form:b3 -->

!html(pi-rack/form/b3.html)

<!-- /form:b3 -->

**Paul chose rest only.** Given three ways for the rack to answer heat, he took the first: a hot board stops taking work and sits idle, and nothing powers off by itself. That is how the fleet already stands. Each of the five boards rests at 85 °C, and each is marked as never switched, so nothing had to be built. The wider plan below was proposed and not chosen. It is kept for the day the rack is full. The queue would learn that the boards are one rack with one switch, and answer heat in three steps. First, one hot board rests, as now. Second, if two boards are hot at once, the whole rack rests, because two at once points to the fan or the room, not to one board. Third, if a resting rack still warms for ten minutes, every board saves its work and shuts down, and only then is a person asked to switch the strip off. The rack would come back only by a hand.

<!-- form:s6 -->

!html(pi-rack/form/s6.html)

<!-- /form:s6 -->

**Two things need no program.** Label the strip, since it was cut under running boards this morning. And never switch it off first: a board shut down cleanly keeps its files, and one whose power is cut may not. The disks of pukaki and zambezi both had to be recovered when they started again at 08:14.

<!-- form:g12 -->

!html(pi-rack/form/g12.html)

<!-- /form:g12 -->

## V. The laptop that would not start

<!-- form:map5 -->

!html(pi-rack/form/map5.html)

<!-- /form:map5 -->

Xinanjiang, an Acer Aspire E5-575G, turns itself off, and Paul found that it starts again only after its power is pulled. This morning it also hung while starting: twice in a row, once at the step that waits for the hardware to be named, and once at a black screen. It has two graphics chips, one by Intel and one by NVIDIA.

<!-- form:g13 -->

!html(pi-rack/form/g13.html)

<!-- /form:g13 -->

**One line of the boot menu got past it.** Copal's menu has a line made for such laptops, "Copal Linux (Intel graphics only: two-GPU laptops)" [5]. It adds `modprobe.blacklist=nouveau nouveau.modeset=0`, which keeps the open NVIDIA driver from loading. With it the laptop started at the first try. That points to the driver. It does not prove it, for it is one start, and the same laptop had started without the line before.

<!-- form:s7 -->

!html(pi-rack/form/s7.html)

<!-- /form:s7 -->

**Why it turns off is not known, and its logs cannot say.** Copal keeps `/var/log` in memory, to spare the cards, so a loss of power erases the record of what led to it. The same is true of the Pis: why pukaki and zambezi went off is unknown too. What is known of the laptop is little. Its charger works, its battery holds 74 percent of what it was made to hold, and on 20 November its processor read 90 to 91 °C at full load. It is on and paused now, so if it turns off while idle, heat from work is not the cause.

<!-- form:g14 -->

!html(pi-rack/form/g14.html)

<!-- /form:g14 -->

**Nasser is paused as well.** It is the older Acer, and its fan waits to be cleaned. Both laptops are on, idle, and answering.

<!-- form:g15 -->

!html(pi-rack/form/g15.html)

<!-- /form:g15 -->

## VI. The installs to come

<!-- form:map6 -->

!html(pi-rack/form/map6.html)

<!-- /form:map6 -->

Three more boards will fill the top row, and they get Copal's console level: text only, no desktop, the level made for a fleet member [4]. Paul: "I will be doing fleet console installs instead of [the] full monty." When that level was written, it had not been run on a Pi, so the first of these three is also its first test.

<!-- form:g16 -->

!html(pi-rack/form/g16.html)

<!-- /form:g16 -->

| Slot | Name | Board | Starts from | Card made | Installed | Joined the fleet |
|---|---|---|---|---|---|---|
| 1A | open | open | open | open | open | open |
| 1B | open | open | open | open | open | open |
| 1C | open | open | open | open | open | open |

**One of the three starts from its own memory.** A Compute Module with eMMC, storage soldered to the board, has no working card slot. Its eMMC is written from another computer: a jumper on the carrier is set, a USB cable joins the two, and Raspberry Pi's `rpiboot` makes the eMMC appear as a disk [3]. Copal has no command for this yet, and `rpiboot` is not on the Mac. The steps will be written here as they are done.

<!-- form:s8 -->

!html(pi-rack/form/s8.html)

<!-- /form:s8 -->

**Hands first.** Paul: "I will be crawling around, and have to be safe around power." Switch the strip off, and pull its plug from the wall, before a hand goes between the boards, and only after the boards have been shut down. Keep cables off the floor where a knee can catch one. A network cable may be pulled live. A power cable should not be.

<!-- form:g17 -->

!html(pi-rack/form/g17.html)

<!-- /form:g17 -->

## VII. What is open

<!-- form:map7 -->

!html(pi-rack/form/map7.html)

<!-- /form:map7 -->

Five things are open. The airflow test, now and with the top row full. Why xinanjiang turns off, and why pukaki and zambezi did. A place for logs that a power cut cannot erase. The three installs. And this report has no film and no voice yet, because the films of another project are using the voice, and because the work it tells is not finished.

<!-- form:g18 -->

!html(pi-rack/form/g18.html)

<!-- /form:g18 -->

The morning's lesson is about evidence. Twice a name was given because the first sign was taken for the answer. Four names were proved when one thing was moved and everything else was seen to stay still. The fan's question wants the same test: one thing moved, and the rest held.

<!-- form:g19 -->

!html(pi-rack/form/g19.html)

<!-- /form:g19 -->

<!-- form:data -->

## Test Data and Simulations

Each board writes its processor's temperature, its load and its clock every five seconds, and the Mac gathers the lines. The table's fan rows are medians at equal load, from 05:00 to 07:45 before and 08:15 to 08:52 after; pukaki's before is from the day before. The time to cool is how long a board took to finish 63 percent of its fall, read from a running median of five readings.

| What was measured | What it read |
|---|---|
| Computers answering at 07:59, and at 08:15 | 12 of 16, then 16 of 16 |
| Boards named by one network cable | 4 of 4 |
| Largest fall with the fan | skagerrak, 32.7 °C |
| Smallest fall with the fan | pukaki, 23.4 °C |
| Time to cool, 63 percent of the fall | yellowstone 91 s, skagerrak 117 s, ijssel 141 s |
| The room's probe, before and after | 26.35 °C, then 26.1 °C |
| Jobs given out again, 08:13 to 08:42 | 10 |

!html(pi-rack/form/data.html)

The first chart is a replay of the measured numbers in the fan's table, not a simulation. The second is a simulation. It runs T(t) forward from the fan's level back to the old one, with each board's measured time to cool made longer by the ratio of its rises, because a board without moving air has more thermal resistance and so a longer τ: 215 seconds for yellowstone, 325 for skagerrak and 343 for ijssel. It assumes one store of heat and half load. In it, yellowstone is at 73 °C after five minutes and 79 after ten. So a fan that fails would show within minutes, and at half load no board would reach 85 °C.

<!-- /form:data -->

## References

[1] orrery, *When Nothing Fails and Nothing Happens: Four Quiet Faults in a Fleet's Queue, the One Fix They Share, and a Machine That Asks for a Hand*, lab report, 14 December 2026.

[2] orrery, *Keeping the Room: How to Use, Read and Look After Orrery's Thermal Regulation*, lab report, 18 November 2026.

[3] Copal Linux, *Where a CM4 Boots From: The Card Starts It, the NVMe Runs It, and Only Pulling the Power Wakes a Stuck Drive*, lab report, 9 December 2026.

[4] Copal Linux, *A 32 GB Card Cannot Hold the Full Monty: Where the Space Went, a Text-Only Fleet Member, and What Else Fits a Small Card*, lab report, 11 December 2026.

[5] Copal Linux, *The Console on a Screen That Is Not There: A Two-GPU Laptop, and Reaching It over SSH*, lab report, 27 October 2026.

[6] T. L. Bergman, A. S. Lavine, F. P. Incropera, and D. P. DeWitt, *Fundamentals of Heat and Mass Transfer*, 7th ed. Hoboken, NJ, USA: Wiley, 2011, ch. 5.
