# Commanding the Fleet: How the Buttons Were Made to Work, Layer by Layer

*Paul Richeson · Lab Report — IEEE Format · 30 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `src/orchestrate.rs` (the Fleet screen); `tools/orchestrate.py`,
`tools/fleet-select.py`, `tools/fleet-listener.sh`, `tools/fleet-exec.sh`;
the proofs `tools/fleet-listener-check.sh`, `tools/fleet-listener-live.sh`;
`copal fleet certify` in the Copal repository;
`docs/fleet-commanders-lab-report.md` (the history and the selection language).

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(fleet-orchestration/form/seal.html)

**TL;DR.** Every Fleet button rests on five links, from the operator's certificate to the verb's own work, and each was proved on its own in throwaway containers before a real machine was touched: 77 of 77 listener checks, 25 of 25 client tests and 25 of 25 tool checks, on stock Alpine 3.22 and stock Ubuntu 24.04. orrery's hand-written SSH client agrees with stock sshd; Control and Snapshot still do not work.

**Question.** How were the fleet's buttons made to work, and proved to work layer by layer, when the last layer needs a password typed on each real machine?

**Summary.** Every button is the same five links: an operator's certificate from the CA, the machine's host certificate from the same CA, sshd accepting the certificate for that account, the forced command taking the verb, and the verb doing its work. A failure anywhere reads as a button that does nothing, so each link was proved on its own against real software in throwaway containers before any machine was touched: 77 of 77 checks of the listener against a real sshd, 25 of 25 tests of orrery's own SSH client against that sshd, and 25 of 25 checks of the Fleet screen's tool, on stock Alpine 3.22 and stock Ubuntu 24.04. The riskiest question came out well: the hand-written client, which insists on one key exchange, one cipher and an Ed25519 host certificate, agrees with stock sshd on both systems, with no change to the daemons' ciphers. A rule was broken and restored: the first recipe signed certificates from orrery, against the rule that orrery never creates a credential, and signing moved to copal fleet certify. Every failure on the way was in the harness. The real screen found what no container could: Install sat inside a clickable row that took a slow press, after it had worked on six machines. On 30 October, messages through the Message button's path reached the real machines, and listener version 5 made Fleet Chat one room, hosted by orrery and proved across the real machines at 11:57. Control and Snapshot still do not work, and the screen says so.

!html(fleet-orchestration/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. On 1 November, *A Dead Clock Battery and an Expired Certificate* reports that the operator certificate expired at 19:30 on 30 October and that Fleet Chat's dial every 4 seconds, on the expired certificate, drew OpenSSH 10.3's penalty drops on the three Copal machines; the chat room no longer dials on an expired certificate, and the operator certificate now lasts 720 hours (thirty days), not 8, at Paul's asking, which settles Section VI's second item. On 2 November, *The Day's Difference* reports that the keeper's health check turns amber a day before the operator certificate runs out. On 18 November, *Keeping the Room* gave the Heat screen a power row whose On button wakes a machine by the wake packet: Section VI's fifth item, on another screen. On 4 December, docs/plan.md records that Paul renewed the operator certificate at 18:46 (Fleet, Renew, then Install), good until 3 January 2027, and the machines' host certificates with it, until 4 March 2027.

<!-- /form:update -->

**Abstract.** Paul asked that the Lab's buttons be made to work, proved, and given "a whole screen
dedicated to orchestrating, which describes its capabilities and CA." This report is the
process: what was tried in what order, and what each step can and cannot claim.

- **The proof is layered, because the last layer needs a password nobody here has.**
  Each layer was run against real software in throwaway containers before any machine
  was touched: 77 checks of the listener against a real sshd, 25 tests of orrery's own
  ssh client against that sshd, and 25 checks of the Fleet screen's tool, on stock
  Alpine 3.22 and stock Ubuntu 24.04.
- **The riskiest question came out well.** orrery's hand-written client speaks one
  narrow profile and the listener leaves each machine's sshd as stock. They agree on
  both systems, with no change to the daemons' ciphers.
- **A rule of the project was broken and then restored.** The first recipe signed
  certificates from orrery, against `docs/lockdown.md` §5. Signing moved to a new
  `copal fleet certify`.
- **The Fleet screen exists:** the authority, each machine, what each button can do
  and why not, a question to select by, verbs to what is lit, Install and Renew.
- **Not yet done:** the listener on the eight real machines. It is staged and needs
  the root password typed on each. *[Correction, 7 December 2026: Section IV says Install worked on six machines before it "stopped", and Section V shows the listener's Message and Chat verbs answered on 30 October by jaguaribe, boburner, xinanjiang, columbia and whitewolf; this line, Figure 1's caption ("all eight read amber") and Section VI, item 1, still put the listener on none of the eight.]* **Control and Snapshot still do not work**, and the
  screen says so (§VI).

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Paul has a room full of computers, and a Mac that tells them what to do. He wanted buttons on the Mac that really work: send a message, copy some words over, take a picture of a screen, switch a computer off. A button is like a chain of five links, and if any one link breaks, the button just does nothing. So each link was tested on its own, first on pretend computers that could be thrown away, so that a mistake could not hurt a real one. In the end, every test passed. Then the real computers found mistakes the pretend ones never could. Now all the computers can talk in one chat room, and before the Mac looks at a computer's screen, that computer says hello first. Two buttons still do not work, and the screen says so. (Figs. P1 and P2.)

!html(fleet-orchestration/form/pass1.html)

**For everyone.** Four parties meet at the Fleet screen: Paul at the Mac, who presses its buttons; the CA, the authority that signs every certificate; the machines, each running stock sshd and the listener, a forced command that takes only a fixed list of verbs; and the person at a machine, who can answer in Fleet Chat. Every button is the same five links: the operator's certificate, the machine's host certificate, sshd accepting the certificate for that account, the forced command taking the verb, and the verb doing its work. A failure anywhere reads as a button that does nothing, so each link was proved on its own, in order: reproduce the error; build the listener and try to break it; ask whether stock sshd offers what orrery's own client insists on; drive the screen's tool end to end; keep the rule that orrery never creates a credential; and draw the screen and look. Then the real machines. (Figs. P3 and P4.)

!html(fleet-orchestration/form/pass2.html)

**For the engineer.** The chain is a conjunction: a button works, B = 1, only if Lᵢ = 1 for every i from 1 to 5, where Lᵢ is link i holding. Links 1 and 2 are bounded in time: sshd accepts a certificate only while A ≤ N ≤ E, where A is its start, E its expiry and N the time now. An operator certificate has E − A = 8 hours, and the authority's border turns amber when E − N falls under 30 minutes; a host certificate lasts 90 days, amber under 14. orrery's client insists on one key exchange, one cipher and an Ed25519 host certificate, which stock sshd on both systems offers. Fleet Chat delivers at least once: orrery keeps the room's record and a position p for each machine; every 4 seconds, chat-sync sends every line after p, up to n, the room's length, and p moves only on acknowledgment. (Figs. P5 and P6.)

!html(fleet-orchestration/form/pass3.html)

<!-- /form:passes -->

## I. Objective

<!-- form:map1 -->

!html(fleet-orchestration/form/map1.html)

<!-- /form:map1 -->

A fleet commander is only as good as what stands behind its buttons. The objective
was not only working buttons but a way of *establishing* that they work, which a
person can repeat, and a screen where the state of it can be read at a glance.

<!-- form:s1 -->

!html(fleet-orchestration/form/s1.html)

<!-- /form:s1 -->

## II. The Chain

<!-- form:map2 -->

!html(fleet-orchestration/form/map2.html)

<!-- /form:map2 -->

Every button is the same five links. A failure anywhere reads as "the button does
nothing", so each link was proved on its own.

<!-- form:s2 -->

!html(fleet-orchestration/form/s2.html)

<!-- /form:s2 -->

| # | Link | Fails as | Proved by |
|---|---|---|---|
| 1 | an operator's certificate from the CA | `no operator certificate` | `copal fleet login`; shown on the screen |
| 2 | the machine's host certificate from the same CA | client refuses the machine | listener check; the client's refusal tests |
| 3 | sshd accepts the certificate for that account | `Permission denied` | listener check |
| 4 | the forced command takes the verb | `refused: ...` | listener check |
| 5 | the verb does its work | the line it returns | listener check; the tool's checks |

## III. Procedure

<!-- form:map3 -->

!html(fleet-orchestration/form/map3.html)

<!-- /form:map3 -->

<!-- form:s3 -->

!html(fleet-orchestration/form/s3.html)

<!-- /form:s3 -->

### A. Reproduce

Message, from the Mac: `error: no operator certificate`. Link 1 was missing, and, on
reading further, links 2 to 5 were too. The design was in `copal-prep.sh` and had never
been deployed on these machines, some of which did not come from that stage at all.

<!-- form:s4 -->

!html(fleet-orchestration/form/s4.html)

<!-- /form:s4 -->

### B. Build the node's half, and try to break it

`tools/fleet-listener-check.sh` installs the listener on a stock container, starts a
real sshd, and tries what must work and what must not. Refusals got as much attention
as verbs: a forced command that answers its verbs and also gives out a shell passes
every test of the verbs.

<!-- form:s5 -->

!html(fleet-orchestration/form/s5.html)

<!-- /form:s5 -->

### C. Ask the question only a handshake can answer

Terminal, Exchange and Send do not use OpenSSH on the Mac. They use `src/ssh.rs`, a
hand-written client that insists on one key exchange, one cipher, and an Ed25519 host
certificate. It had only been tested against an sshd configured by `orrery
--profile-sshd`. The listener deliberately does not apply that profile: narrowing the
daemon would affect every other login. So: **does stock sshd offer what the client
insists on?**

<!-- form:s6 -->

!html(fleet-orchestration/form/s6.html)

<!-- /form:s6 -->

<!-- form:b1 -->

!html(fleet-orchestration/form/b1.html)

<!-- /form:b1 -->

`tools/fleet-listener-live.sh` answers with the app's own code on this Mac, through a
published port, against an sshd configured only by the listener. It asks for a shell on
a terminal, and it confirms the refusals: a machine that is not the one asked for, a
CA that is not ours, a certificate the CA did not sign.

<!-- form:g1 -->

!html(fleet-orchestration/form/g1.html)

<!-- /form:g1 -->

### D. Drive the tool behind the screen

The same script then runs `tools/orchestrate.py` against the container: select by
system, version, package, fact, commit and date, each with a case that must select
nothing; send a message and read it back; a verb outside the list; a message with a
shell substitution in it.

<!-- form:s7 -->

!html(fleet-orchestration/form/s7.html)

<!-- /form:s7 -->

### E. Keep the rule

Reading `docs/lockdown.md` for a reference turned up its plain sentence: orrery never
creates a credential. The recipe's stage step did. The Copal repository gained `copal
fleet certify`, which reads a public key on stdin and writes a certificate, and the
recipe now calls that and carries the file. It was caught by reading, and no test would
have found it.

<!-- form:s8 -->

!html(fleet-orchestration/form/s8.html)

<!-- /form:s8 -->

### F. Draw it and look

A frame was rendered and read at each step, as `docs/` asks of anything that draws.
The first showed clipped machine names, versions and a clipped explanation, with every
test green.

<!-- form:s9 -->

!html(fleet-orchestration/form/s9.html)

<!-- /form:s9 -->

## IV. Results

<!-- form:map4 -->

!html(fleet-orchestration/form/map4.html)

<!-- /form:map4 -->

| Proof | Alpine 3.22 | Ubuntu 24.04 |
|---|---|---|
| Listener against real sshd (version 6) | 77 of 77 | 77 of 77 |
| orrery's client, listener-configured sshd (`ssh::live`, `sftp::`, `files::`) | 25 of 25 | 25 of 25 |
| The Fleet tool, end to end | 25 of 25 | 25 of 25 |

<!-- form:s10 -->

!html(fleet-orchestration/form/s10.html)

<!-- /form:s10 -->

The real fleet, read-only: `orchestrate.py survey` read all eight machines, the CA's
fingerprint and the operator's certificate correctly, and reported no listener and no
host certificate on any. That is the truth today.

<!-- form:g2 -->

!html(fleet-orchestration/form/g2.html)

<!-- /form:g2 -->

<!-- form:b2 -->

!html(fleet-orchestration/form/b2.html)

<!-- /form:b2 -->

**What failed on the way, and it was all the harness:**

| Failure | Cause | Lesson |
|---|---|---|
| Listener check, 8 on Alpine and 2 on Ubuntu | a bad line added to `doas.conf`; a tty check expecting the wrong message; a forwarding check that sent nothing | a refusal test must push real traffic |
| "no sshd" on both | the fixture was in `/tmp`, which colima does not share | keep fixtures under home |
| Two navigation tests | they named six chapters | updated on purpose: the seventh is this screen |

<!-- form:g3 -->

!html(fleet-orchestration/form/g3.html)

<!-- /form:g3 -->

**Copal's gate did not run.** `make lint` stops at its first step on this Mac, `sh -n
copal-prep.sh`, on bash syntax in a line this work did not touch; it fails the same with
the change set aside. `copal fleet certify` was checked by `dash -n` and by signing all
eight machines' certificates, not by the full gate, which should be run on Linux.

<!-- form:g4 -->

!html(fleet-orchestration/form/g4.html)

<!-- /form:g4 -->

<!-- form:b3 -->

!html(fleet-orchestration/form/b3.html)

<!-- /form:b3 -->

**What only the real screen found.** Install worked on six machines and then "stopped".
The button sat inside a clickable row, the row was asked second and took the press, so
only a click whose press and release fell in one frame reached Install; a slower one lit
the row. No container could show that. A test now clicks across two frames. The survey
also read every host certificate as absent, because `ssh-keyscan -c` prints no host
before the key: fixed, and read back from the real machines.

<!-- form:g5 -->

!html(fleet-orchestration/form/g5.html)

<!-- /form:g5 -->

**An unexplained flake.** `sftp::` tests fail now and then, a different one each time, on
about one run in four while the Mac is busy; each passes alone. Their directories are
unique, so it is not the shared-path cause the backlog names. The cause is not known.

<!-- form:g6 -->

!html(fleet-orchestration/form/g6.html)

<!-- /form:g6 -->

**What these containers cannot claim.** They are stock systems and not Paul's. Copal's
sshd has its own `AllowUsers` (handled and checked), a Hyprland desktop (the notification
is untested), and no real power-off has been run anywhere. `sftp::` and `files::` include
tests against a fake server, so Exchange and Send still want one run on a real machine.

<!-- form:g7 -->

!html(fleet-orchestration/form/g7.html)

<!-- /form:g7 -->

## V. The Fleet Screen

<!-- form:map5 -->

!html(fleet-orchestration/form/map5.html)

<!-- /form:map5 -->

![The Fleet screen, with sample data: three machines listening](fleet-screen.png)

*Figure 1. Sample data, to show the states. On the real fleet today all eight read amber.*

Chapter 6, between Watch and Settings, because it is the last step of the story: a
computer is added, given work, the work runs and is read, you look in, and you command.

<!-- form:s11 -->

!html(fleet-orchestration/form/s11.html)

<!-- /form:s11 -->

- **The authority, on top,** because it decides everything below: the CA's fingerprint,
  whose certificate this is and how long it has, how many machines listen. Its border
  turns amber under thirty minutes. **Renew** runs `copal fleet login`.
- **The question.** The same words as `fleet-select.py`, read by the same code, so the
  two cannot drift. `os=ubuntu idle`, `treadcore>=2026-10-29`, `has:tmux`, `or`. The
  chips are the common ones.
- **The machines.** A lamp for the listener, system, load, the treadcore commit and date,
  the host certificate's days. A click lights one by hand. **Install** copies the recipe
  and types the command in that machine's Sessions tile, for the password.
- **What the buttons can do.** Each with how many machines can do it and, if not all, why.
- **The verbs,** to what is lit, one line back from each machine. Reboot and Off ask first.

<!-- form:g8 -->

!html(fleet-orchestration/form/g8.html)

<!-- /form:g8 -->

The survey runs only while the screen is open: a console nobody is reading asks nothing.

<!-- form:g9 -->

!html(fleet-orchestration/form/g9.html)

<!-- /form:g9 -->

### Message, Clip, Save and Chat

Listener version 3 changed what a message does. The Fleet screen offers **Update** on a
machine running an older one.

<!-- form:s12 -->

!html(fleet-orchestration/form/s12.html)

<!-- /form:s12 -->

- **Message** is kept for the next login, as before; it also opens a chat window on a
  desktop, sends a notification, and writes a line on each terminal the user is logged
  in on, which says to answer with `fleet-chat`.
- **Chat is a terminal.** `fleet-chat` is one small program on every machine: a terminal
  is already input, paste and a scroll bar. A desktop gets it in a window (`xterm -sb`, or
  `gnome-terminal`); a headless machine's person runs it by hand. It cannot be opened on
  someone's tty unasked.
- **Clip** always writes `~/clipboard.txt`, the only clipboard a headless machine has, and
  the desktop's clipboard as well where there is one. It replaces that one file.
- **Save...** asks for a name and writes `~/fleet-inbox/NAME`. No paths, no dotfiles, no
  overwriting: it can add a file and change none.
- Clip and Save send what is typed, or the Mac's clipboard when nothing is, which is how
  several lines get there. 1 MiB at most.

<!-- form:g10 -->

!html(fleet-orchestration/form/g10.html)

<!-- /form:g10 -->

**What the survey changed.** Copal keeps its session in `/tmp/xdg-runtime-1000`, with a
random bus address, so the first version's notification could never have fired there. Version 3
reads the environment from the session's own process.

<!-- form:g11 -->

!html(fleet-orchestration/form/g11.html)

<!-- /form:g11 -->

<!-- form:b4 -->

!html(fleet-orchestration/form/b4.html)

<!-- /form:b4 -->

**A new authority, stated plainly.** A `fleet-operator` certificate could run a fixed list
of verbs. It can now also put any text on a clipboard, which a person may then paste into a
shell, and add files to one directory. A held certificate is worth more than it was.

<!-- form:g12 -->

!html(fleet-orchestration/form/g12.html)

<!-- /form:g12 -->

**Not proved by the containers.** They use stand-ins for the desktop. The real machines settled
most of it (below); the room across real machines waits for version 5 on them.

<!-- form:g13 -->

!html(fleet-orchestration/form/g13.html)

<!-- /form:g13 -->

### On the Real Machines

The first test messages, sent at 11:24 on 30 October through the path the Message button
uses. These are the machines' own screens. They show the build of that morning, before the
window was made to float and before Fleet Chat became one room (below).

<!-- form:s13 -->

!html(fleet-orchestration/form/s13.html)

<!-- /form:s13 -->

![jaguaribe, Hyprland: a chat window and the notification](fleet-shots/jaguaribe.png)

*Figure 2. jaguaribe, Copal on Hyprland. The chat window opened tiled, with tiny text, and
the notification covered its first line. None of that showed in a container.*

![boburner, GNOME: a chat window and the notification](fleet-shots/boburner.png)

*Figure 3. boburner, Ubuntu 24.04 on GNOME: `gnome-terminal` with its scroll bar.*

![xinanjiang: the chat window floating and centered](fleet-shots/xinanjiang.png)

*Figure 4. xinanjiang, after the fix, opened by hand with the new settings: floating, centered,
readable. Hyprland 0.54 had dropped the `windowrulev2` syntax of the first rule.*

A headless machine has no picture to take. whitewolf's terminal, in a tmux session, the reply
typed into the real `fleet-chat` by `tmux send-keys`:

```
Fleet chat on whitewolf. Type and press Return; Ctrl-C leaves.
18:24 orrery: Test message from orrery, please ignore. This opens the fleet chat.
18:27 whitewolf: hello from the headless machine, this is a real reply
18:27 orrery: got it, it's working. Thanks!
```

<!-- form:g14 -->

!html(fleet-orchestration/form/g14.html)

<!-- /form:g14 -->

Note 18:27 against the Mac's 11:27: the room now has one clock. **Clip** was read back on the
real machines: `wl-paste` on jaguaribe and `xclip` on boburner returned the text, and
`~/clipboard.txt` and `~/fleet-inbox/fleet-test.txt` held it on whitewolf.

<!-- form:g15 -->

!html(fleet-orchestration/form/g15.html)

<!-- /form:g15 -->

### Fleet Chat Is One Room

Paul, on seeing that: "It's not 1-on-1. It's Fleet Chat. Perhaps orrery will host the history."
So listener version 5 replaces the per-machine chats.

<!-- form:s14 -->

!html(fleet-orchestration/form/s14.html)

<!-- /form:s14 -->

- **orrery hosts the record,** `QUEUE/chat/room.log`, and a position for each machine. Every
  few seconds while orrery is open, one verb, `chat-sync`, gives a machine what it has not seen
  and takes what its person typed. While orrery is closed, lines wait in each machine's outbox.
- **The name and the time are written by orrery,** so no machine can speak as another.
- **A line is forgotten only when acknowledged,** so a dropped connection repeats and cannot lose.
- **Chat lines open nothing.** Message opens a window where it is sent; a Chat line just arrives
  in windows already open, or a fleet of eight would flash at every remark.
- **The poll is left out of the logs:** `copal-fleet.log`, sudo's journal and doas's log would
  otherwise gain a line per machine every four seconds.

<!-- form:g16 -->

!html(fleet-orchestration/form/g16.html)

<!-- /form:g16 -->

**Proved across the real machines at 11:57.** A Message from orrery, a reply typed into the real
`fleet-chat` on headless whitewolf through tmux, and a line from orrery's Chat path arrived alike
on boburner, jaguaribe, xinanjiang and columbia, in order, under one clock.

<!-- form:g17 -->

!html(fleet-orchestration/form/g17.html)

<!-- /form:g17 -->

![orrery's Chat page, with the real room](fleet-shots/room-orrery.png)

*Figure 5. orrery's Chat page drawn from the room's real record: a lamp for each machine in reach.*

![xinanjiang in the room](fleet-shots/room-xinanjiang.png)

*Figure 6. xinanjiang, Copal: the same lines, including whitewolf's.*

![boburner in the room](fleet-shots/room-boburner.png)

*Figure 7. boburner, Ubuntu on GNOME.*

**A picture found a fault here too.** boburner's room file was right while its screen still showed a
window from the older version, reading an abandoned log, and because that window counted as open,
no new one came. Those test windows were closed by hand. The listener now closes them itself when it
updates, which has passed in containers and not yet run on a real machine.

<!-- form:g18 -->

!html(fleet-orchestration/form/g18.html)

<!-- /form:g18 -->

<!-- form:b5 -->

!html(fleet-orchestration/form/b5.html)

<!-- /form:b5 -->

**Shot** reads a screen: `grim` on Hyprland, `import` on boburner, the terminals' text on a
headless machine. `fleet-shot` does the same at a machine's own prompt, into `~/fleet-shots`.
It is the most private verb here, so it announces itself. **Every Shot from the console first
says "Hello, you are being observed."** in the room and on the screen, opening the chat window
where there is a desktop, and writing to the terminals where there is not; a moment later the
picture is taken, so the window is in it. The hello is in the forced command, on the machine,
where no console can leave it out, and no picture is taken if it could not be said. It is
logged as well. Timbuktu's Observe raised the same concern. `fleet-shot` at a machine's own
prompt says nothing, because nobody is being watched.

<!-- form:g19 -->

!html(fleet-orchestration/form/g19.html)

<!-- /form:g19 -->

## VI. Discussion

<!-- form:map6 -->

!html(fleet-orchestration/form/map6.html)

<!-- /form:map6 -->

**Why this order.** The expensive mistake would have been a bad `sshd_config` on eight
machines, some without a screen. Containers cost minutes, and they found no fault in the
listener; that is the outcome wanted, not a wasted effort. `sshd -t` and a reload rather
than a restart remain the last defense.

<!-- form:s15 -->

!html(fleet-orchestration/form/s15.html)

<!-- /form:s15 -->

<!-- form:b6 -->

!html(fleet-orchestration/form/b6.html)

<!-- /form:b6 -->

**Still open, in the order they matter:**

1. **The real install.** Fleet → Install, a password, eight times. Then each button once,
   on one machine of each kind, and this report extended with what happened.
2. **Certificates last 8 hours.** Renew is one press, and the screen warns. Whether a
   working fleet wants longer is Paul's decision: a longer one is a longer theft window.
3. **Control:** boburner can use GNOME's RDP; calber and whitewolf have no desktop; the
   five Copal machines need a Wayland server, or Control must learn VNC.
4. **Snapshot** refuses, on purpose. It needs a decision about filesystems first.
5. **Power on** needs a switched port or Wake-on-LAN, and `fleet.toml` does not exist here.
6. **The Lab and the Fleet screen select separately.** The Lab still picks by eye.
7. **Host certificates last 90 days,** and nothing renews them yet; the screen turns the
   count amber under 14 days.
8. **"Idle"** means nothing is running, and the queue keeps everything running.

<!-- form:g20 -->

!html(fleet-orchestration/form/g20.html)

<!-- /form:g20 -->

<!-- form:data -->

## Test Data and Simulations

Every layer was run against real software in throwaway containers, stock Alpine 3.22 and stock Ubuntu 24.04, before any machine was touched. The listener check installs the listener on a stock container, starts a real sshd, and tries what must work and what must not; the live check runs the app's own SSH code on this Mac, through a published port, against an sshd configured only by the listener, and then drives the Fleet screen's tool end to end. The real fleet was read once, read-only, by the tool's survey. On 30 October, test messages went to the real machines at 11:24 through the Message button's path, and Fleet Chat was proved across them at 11:57. Every failure on the way was traced to its cause.

| What was measured | Result |
|---|---|
| Listener against real sshd (version 6) | 77 of 77 on Alpine 3.22 and on Ubuntu 24.04 |
| orrery's client, listener-configured sshd | 25 of 25 on each |
| The Fleet tool, end to end | 25 of 25 on each |
| Listener check failures on the way, all in the harness | 8 on Alpine, 2 on Ubuntu |
| The real fleet, read-only survey | all eight machines read; no listener and no host certificate on any |
| Install, on the real screen | worked on six machines, then "stopped" |
| sftp:: tests while the Mac is busy | about one run in four fails; each passes alone |
| Fleet Chat across the real machines, 11:57 | arrived alike on boburner, jaguaribe, xinanjiang and columbia, in order |

!html(fleet-orchestration/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the checks passed in the table above, the same on Alpine 3.22 and Ubuntu 24.04, and Fig. T2 a replay of the failures counted in Section IV, every one of them in the harness. The report runs no model forward; its one rate is the sftp flake, about one run in four while the Mac is busy, whose cause is not known.

<!-- /form:data -->

