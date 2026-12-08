# Two Copal Machines Join the Fleet: Keys, Setup, Errands and Updates by Themselves

*Paul Richeson · Lab Report — IEEE Format · 29 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `docs/fleet-train.md` (the machines' bullets); `tools/machines.py`;
`tools/copal-node.sh`, `fleet-update.sh`, `fleet-auto-update.sh`,
`fleet-pull.sh`; `src/machines.rs`, `src/media.rs`. Commits `4daa764`,
`acbfc5e`.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(copal-machines/form/seal.html)

**TL;DR.** The Mac reached two new Copal machines, xinanjiang and jaguaribe, by sending its public key through saskatchewan, the one machine they trusted; both joined the queue as CPU lanes, and jaguaribe's 961 seeds an hour is about 18% of the fleet's rate before it. Joining exposed three faults in orrery, all fixed: all eight Linux machines now update daily and at boot and have a working power-off command.

**Question.** How did two Copal machines, locked down to SSH keys, join the fleet, and what had to change in orrery so that every machine can be set up, kept up to date and powered off?

**Summary.** Two machines with Copal's full install joined the fleet: xinanjiang, an i5-7200U laptop with 4 threads and 7 GB, and jaguaribe, two Xeon X5670s with 24 threads and 47 GB. Copal is locked down to SSH keys, and they trusted only saskatchewan's, so the Mac piped its public key through saskatchewan, which appended it on each new machine; no private key needed to move. Three earlier attempts failed on how the command was typed, and one copied the Mac's private key to saskatchewan, a copy that should be removed. Both joined the queue as CPU lanes: jaguaribe reads 961 seeds an hour (saskatchewan 2,158), about 18% of the fleet's rate before it, and xinanjiang built treadcore in 98 seconds. Joining exposed three faults in orrery, each now fixed: every setup recipe was Ubuntu's, and a Copal machine now has its own; the queue held a power-off command for whitewolf alone, so a fleet shutdown would have left five machines running, and every probe now keeps the command current; and the Media pane stopped at "the card ledger cannot be read", where it now walks through five steps. Two errands (update the packages, pull every project) and a recipe that updates each machine daily and at boot were added; its automatic runs hold back the NVIDIA driver and CUDA on Ubuntu (65 packages on boburner, 49 on calber and whitewolf). A test in containers caught that Busybox's install does not create a missing directory, which would have failed the recipe on every Copal machine. All eight Linux machines now update daily and at boot and have a working power-off command; 12 lanes run (9 CPU, 3 CUDA), and orrery's 352 tests pass.

!html(copal-machines/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. After the fleet's shutdown of 31 October, jaguaribe did no work until the morning of 1 November: its clock battery was dead, and the queue took it back by itself (*A Dead Clock Battery and an Expired Certificate*, 1 November). On 8 November, *Every Part's Firmware* made the daily update also run the firmware scan as root, with SMART, so "Update daily and at boot" must be applied again on each machine, and until then the Machines screen shows it "not applied"; docs/plan.md (4 December, K6) still lists that round for columbia, jaguaribe, bosporus and boburner. The power-off rule became the hold's switch: docs/calber-poweroff.md (26 November) counts 27 power-offs of jaguaribe and 17 of calber since 17 November, and calber hung at its power-off about one time in six (plan, CB4, still open). On 4 December, *Alpine CUDA Mode* put an NVIDIA card under Alpine on saskatchewan, where the automatic run, which holds NVIDIA back only on Ubuntu, may bring a newer NVIDIA driver source, from which the module is rebuilt at the next boot. A kernel waiting for its boot is now flagged by the queue's health (columbia's kernel 6.18.66, in the plan of 4 December). xinanjiang was on the bench by December: silent in *Taking the House* (3 December), and with no address on record, so only its power button wakes it (plan, 4 December). The probe on a schedule is still open (plan, Q4), and no later record says the private key copied to saskatchewan was removed.

<!-- /form:update -->

**Abstract.** Two machines with Copal's full install were added to the fleet:
- **xinanjiang** (192.168.8.217): an i5-7200U laptop, 4 threads, 7 GB;
- **jaguaribe** (192.168.8.245): two Xeon X5670s, 24 threads, 47 GB.

Copal is locked down to SSH keys, and only saskatchewan's key was on
them. Paul's own key reached them through saskatchewan, with no private
key needing to move. Both joined the queue as CPU lanes. jaguaribe now
reads 961 seeds an hour, about 18% more for the whole fleet.

Joining exposed three faults in orrery:
1. **Every setup recipe was Ubuntu's.** A Copal machine had no button
   but power-off, and Join sent it to a recipe marked "not for it".
2. **The queue knew one machine's power-off command, whitewolf's.** Join
   had copied each command once. A rule applied after joining was never
   seen, so a fleet shutdown would have left five machines running.
3. **The Media pane stopped at "the card ledger cannot be read"** when
   `answers.txt` described a standalone machine, with no way forward.

Each is fixed. There is a Copal setup recipe, two errands on every
machine (update the packages, pull every project), and a recipe that
keeps a machine up to date by itself, daily and at boot. The probe now
keeps the power-off command current, and the Media pane walks through
the steps. All eight Linux machines are now set to update daily and
have a working power-off command.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** The fleet is a team of computers that share out work from one list. Two new computers came to join it, but their doors were locked, and they opened only for one friend's key: saskatchewan's. So the Mac gave saskatchewan a copy of the half of its key that is safe to share, and saskatchewan carried it in and hung it by each door. Now the Mac walks in by itself. Then the newcomers got the same tools as the others and took their share of the work. On the way, three things turned out to be broken: the setup buttons knew only one kind of computer, the off switch worked for only one machine, and one screen stopped at a dead end. All three are fixed, and now every computer updates itself each night and each time it starts. (Figs. P1 and P2.)

!html(copal-machines/form/pass1.html)

**For everyone.** Paul works at the Mac, where orrery's Machines view shows every machine with a button for each setup recipe and errand. The two new machines, xinanjiang, a laptop, and jaguaribe, with two Xeon processors, run Copal, which lets in only the keys it already knows, and they knew only saskatchewan's. In order: the Mac sent its public key, the half that is safe to share, through saskatchewan, which logged into each new machine and added it; then each was made a fleet node, Join added it to the queue as a CPU lane, and a recipe set it to update itself daily and after each boot. On the way, three faults showed up: every setup recipe was Ubuntu's, the queue knew only whitewolf's power-off command, and the Media pane stopped at an error. Each is fixed, so a fleet shutdown now reaches every Linux machine, and no update restarts anything by itself. (Figs. P3 and P4.)

!html(copal-machines/form/pass2.html)

**For the engineer.** The parts: orrery on the Mac, whose Machines view offers the recipe that fits each system and whose probe reads every machine; saskatchewan, the hop the public key took, appending it to each new machine's authorized_keys, so no private key had to move; and on each machine, copal-node.sh and fleet-auto-update.sh. The node recipe checks each step first, so R² = R, where R is the recipe applied to a machine: running it twice is running it once. The probe now keeps c = r, where c is the power-off command in the machine's config.json entry and r the command its rule allows; Join had copied c once. An automatic run upgrades U = A − N, where A is the set of packages with upgrades and N the NVIDIA driver and CUDA packages held for the run (65 on boburner, 49 on calber and whitewolf); a run by hand upgrades U = A. jaguaribe's share is 961 ÷ F ≈ 0.18, where F is the fleet's census rate before it, both in seeds an hour. (Figs. P5 and P6.)

!html(copal-machines/form/pass3.html)

<!-- /form:passes -->

## I. Objective

<!-- form:map1 -->

!html(copal-machines/form/map1.html)

<!-- /form:map1 -->

1. Let Paul's Mac log into the two new machines.
2. Make them fleet nodes and join them to the queue.
3. Give a Copal machine the same setup buttons an Ubuntu machine has, and
   make every button in the Machines view lead somewhere.
4. Add errands for every machine: update the packages, pull the projects.
5. Keep every machine up to date by itself, daily and after a boot.
6. Turn the Media pane's dead end into steps a person can follow.

<!-- form:s1 -->

!html(copal-machines/form/s1.html)

<!-- /form:s1 -->

## II. Materials

<!-- form:map2 -->

!html(copal-machines/form/map2.html)

<!-- /form:map2 -->

| Item | Detail |
| --- | --- |
| New machines | xinanjiang, i5-7200U, 4 threads, 7 GB; jaguaribe, 2 × Xeon X5670, 24 threads, 47 GB, 438 GB disk; both Alpine 3.24 (Copal's full install), Rust 1.96.1, git, tmux, doas |
| The fleet | saskatchewan, columbia, nasser (Copal); boburner, calber, whitewolf (Ubuntu 24.04, NVIDIA, CUDA 12.9, driver 580); the Mac (the coordinator) |
| Test beds | colima on the Mac: `alpine:3.22` with OpenRC, `ubuntu:24.04` with systemd |
| The app | orrery's Machines view (`machines.rs`) and Media pane (`media.rs`); frames rendered with `--frame` |

<!-- form:s2 -->

!html(copal-machines/form/s2.html)

<!-- /form:s2 -->

<!-- form:g1 -->

!html(copal-machines/form/g1.html)

<!-- /form:g1 -->

<!-- form:g2 -->

!html(copal-machines/form/g2.html)

<!-- /form:g2 -->

## III. The key, through the one machine that was let in

<!-- form:map3 -->

!html(copal-machines/form/map3.html)

<!-- /form:map3 -->

The new machines trusted saskatchewan's key only. The method used sends
the Mac's **public** key along that trusted path:

<!-- form:g3 -->

!html(copal-machines/form/g3.html)

<!-- /form:g3 -->

```
ssh user@192.168.8.235 "ssh user@192.168.8.217 'cat >> ~/.ssh/authorized_keys'" < ~/.ssh/id_ed25519.pub
```

<!-- form:s3 -->

!html(copal-machines/form/s3.html)

<!-- /form:s3 -->

The Mac pipes its public key to saskatchewan. Saskatchewan logs into the
new machine with its own key and appends what it was given. After that
the Mac logs in directly.

<!-- form:g4 -->

!html(copal-machines/form/g4.html)

<!-- /form:g4 -->

<!-- form:b1 -->

!html(copal-machines/form/b1.html)

<!-- /form:b1 -->

Three attempts failed before this one, each on how a command was typed,
not on the lockdown:
- the loop was run on saskatchewan, so it tried to log into itself;
- a pasted line broke after `cat >>`, so the remote shell received an
  unfinished command;
- the two addresses were swapped, so the outer hop went to the machine
  that did not yet know the key.

<!-- form:g5 -->

!html(copal-machines/form/g5.html)

<!-- /form:g5 -->

One attempt did succeed unintentionally: the Mac's private key was copied
to saskatchewan as `~/.ssh/id_mac`. That copy is not needed, and it
should be removed (`ssh user@192.168.8.235 'rm ~/.ssh/id_mac'`).

<!-- form:s4 -->

!html(copal-machines/form/s4.html)

<!-- /form:s4 -->

**The lesson for the instructions:** commands pasted from a wrapped
message pick up line breaks. The working forms were one line, and short:
`ssh -t user@192.168.8.$h doas sh orrery-recipes/fleet-auto-update.sh`.

<!-- form:g6 -->

!html(copal-machines/form/g6.html)

<!-- /form:g6 -->

## IV. Making a Copal machine a node

<!-- form:map4 -->

!html(copal-machines/form/map4.html)

<!-- /form:map4 -->

**What a node needs.** Rust, git, tmux, the treadcore checkout, `~/fleet`
and the power-off rule. Copal's full install has all of these but the
checkout, `~/fleet` and the rule. For this first pair the checkout was
cloned by hand, and the two joined at once.

<!-- form:g7 -->

!html(copal-machines/form/g7.html)

<!-- /form:g7 -->

**The recipe** `copal-node.sh` (**Make it a fleet node (Copal)**) does the
same on any Copal machine. Each step is checked first, so running it
again is safe:
1. it installs the build tools missing from Alpine's own repositories;
2. as the user, it clones treadcore over HTTPS and makes `~/fleet`;
3. it adds the power-off rule.

<!-- form:s5 -->

!html(copal-machines/form/s5.html)

<!-- /form:s5 -->

It changes nothing else: no service, firewall or SSH setting, so
Copal's lockdown stays as it is. On both new machines it reported "the
build tools are there", found the checkout, and wrote the rule.

<!-- form:g8 -->

!html(copal-machines/form/g8.html)

<!-- /form:g8 -->

<!-- form:b2 -->

!html(copal-machines/form/b2.html)

<!-- /form:b2 -->

**Join's advice** now names the recipe that fits the machine's system:
`copal-node` on Alpine, `fleet-node` on Ubuntu.

<!-- form:s6 -->

!html(copal-machines/form/s6.html)

<!-- /form:s6 -->

## V. The power-off command, which only one machine had

<!-- form:map5 -->

!html(copal-machines/form/map5.html)

<!-- /form:map5 -->

A fleet shutdown (`shutdown-now`) powers each machine off by the command
in that machine's `config.json` entry. It leaves a machine without one
running, and says so.

<!-- form:g9 -->

!html(copal-machines/form/g9.html)

<!-- /form:g9 -->

Join copied the command into that entry at the moment of joining, from
the probe's reading. A rule applied after joining was never copied. When
every machine was probed on 29 October, the queue held a command for
whitewolf alone. Saskatchewan, boburner, columbia, calber and nasser all
had working rules, and the queue would have left every one of them
running.

<!-- form:s7 -->

!html(copal-machines/form/s7.html)

<!-- /form:s7 -->

**The fix** (`sync_poweroff`): every probe writes the command the
machine's rule allows into its entry, and removes it if the rule is gone.
After one probe of all machines, every machine but the Mac has its
command.

<!-- form:s8 -->

!html(copal-machines/form/s8.html)

<!-- /form:s8 -->

## VI. Errands: update the packages, pull the projects

<!-- form:map6 -->

!html(copal-machines/form/map6.html)

<!-- /form:map6 -->

| Button | Script | Root | What it does |
| --- | --- | --- | --- |
| Update the system's packages, **Run…** | `fleet-update.sh` | yes, typed in the machine's Sessions tile | `apk update` and `apk upgrade`, or `apt-get update` and `upgrade` |
| **Pull projects** | `fleet-pull.sh`, fed over ssh on stdin | no | every git checkout in the home, fast-forward only |

<!-- form:s9 -->

!html(copal-machines/form/s9.html)

<!-- /form:s9 -->

<!-- form:g10 -->

!html(copal-machines/form/g10.html)

<!-- /form:g10 -->

**An errand is not a state.** It has no "applied", only a last run, so the
recipe's state reads "ready to run" and its button says **Run…**, not
**Apply…**.

<!-- form:g11 -->

!html(copal-machines/form/g11.html)

<!-- /form:g11 -->

<!-- form:b3 -->

!html(copal-machines/form/b3.html)

<!-- /form:b3 -->

**Pull never merges, rebases, stashes or resets.** A checkout with
changes of its own, no upstream, or a branch that has diverged is left
as it is, and its line says so. The script is sent on stdin, so nothing
is left on the machine. Its lines go into the machine's log under "Done
here". jaguaribe's first pull: `code/treadcore: up to date (37b6b65)`.

<!-- form:s10 -->

!html(copal-machines/form/s10.html)

<!-- /form:s10 -->

**Neither restarts anything.** A new kernel waits for the next boot, and
the output says so.

<!-- form:g12 -->

!html(copal-machines/form/g12.html)

<!-- /form:g12 -->

## VII. Up to date by itself, daily and at boot

<!-- form:map7 -->

!html(copal-machines/form/map7.html)

<!-- /form:map7 -->

`fleet-auto-update.sh` (**Update daily and at boot**) is run once as
root. It installs `fleet-update.sh --auto` at `/usr/local/sbin` and
schedules it:

<!-- form:s11 -->

!html(copal-machines/form/s11.html)

<!-- /form:s11 -->

| System | Daily | After a boot |
| --- | --- | --- |
| Alpine (Copal) | busybox crond's `/etc/periodic/daily`, at 2:00; the root crontab is given Alpine's daily line if it lacks one | OpenRC's `local` service, `/etc/local.d/fleet-update.start`, after 2 minutes, in the background |
| Ubuntu | a systemd timer at 3:00, spread over an hour | the same timer, 5 minutes after the boot; a day missed while off is made up (`Persistent`) |

<!-- form:g13 -->

!html(copal-machines/form/g13.html)

<!-- /form:g13 -->

<!-- form:b4 -->

!html(copal-machines/form/b4.html)

<!-- /form:b4 -->

**The automatic runs hold back the NVIDIA driver and CUDA on Ubuntu.** A
driver upgraded under a running machine leaves its library out of step
with the module loaded. Every CUDA program then fails until the boot,
with "Driver/library version mismatch". Crucible's lanes would stop
overnight for an update no one chose that day. The packages are held for
the run and released after it. A package held before the run stays held.
A by-hand Run upgrades everything.

<!-- form:s12 -->

!html(copal-machines/form/s12.html)

<!-- /form:s12 -->

**Each run leaves one line** in `/var/log/fleet-update.log`. The probe
shows it as **updated**, and the daily job as **daily update**.
`--undo` takes it all away.

<!-- form:g14 -->

!html(copal-machines/form/g14.html)

<!-- /form:g14 -->

### Tests

In containers on the Mac, before any machine ran it:

| Test | Alpine 3.22 | Ubuntu 24.04 |
| --- | --- | --- |
| install | the files written, `local` in the default runlevel | the units pass `systemd-analyze verify` |
| an automatic run, a by-hand run | both up to date, both lines logged | up to date, logged |
| install again | the same files, no change | — |
| a root crontab with no daily line | Alpine's line added, once | — |
| `--undo` | every file gone, the log kept | — |
| the NVIDIA hold | — | a stand-in `nvidia-dummy-580` held during the run and released; a `libc6` held before stayed held |

<!-- form:g15 -->

!html(copal-machines/form/g15.html)

<!-- /form:g15 -->

<!-- form:g16 -->

!html(copal-machines/form/g16.html)

<!-- /form:g16 -->

<!-- form:b5 -->

!html(copal-machines/form/b5.html)

<!-- /form:b5 -->

**The first test caught a fault.** Busybox's `install` does not create a
missing directory, and `/usr/local/sbin` did not exist. That turned out
to be true on Copal too (saskatchewan and jaguaribe have none). Without
the test the recipe would have failed on every Copal machine. It now
makes the directory.

<!-- form:s13 -->

!html(copal-machines/form/s13.html)

<!-- /form:s13 -->

**On the machines:** all five Copal machines reported the daily job and
the boot run, and all three Ubuntu machines enabled their timers. The
Ubuntu timers fired at once, since each machine had been up longer than
five minutes. Each reported "apt up to date", with the NVIDIA packages
held back (65 on boburner, 49 on calber and whitewolf) and released.
calber's card still reports driver 580.178.04. The Copal machines' first
run is at 2:00.

<!-- form:s14 -->

!html(copal-machines/form/s14.html)

<!-- /form:s14 -->

## VIII. Media: the steps where there was a dead end

<!-- form:map8 -->

!html(copal-machines/form/map8.html)

<!-- /form:map8 -->

`answers.txt` in `~/code/copal-alpine-linux` had `COPAL_FLEET` empty: it
described one standalone machine. The pane read that as "the card ledger
cannot be read" and stopped.

<!-- form:g17 -->

!html(copal-machines/form/g17.html)

<!-- /form:g17 -->

<!-- form:b6 -->

!html(copal-machines/form/b6.html)

<!-- /form:b6 -->

It now shows the five steps, the one to take now lit:
1. the checkout (done);
2. **`make answers`**, the interview naming the fleet;
3. the image (`make img-BOARD`);
4. writing card 1 (`make sd-BOARD`, `ERASE` typed twice);
5. the next card (`make answers-node N=2`).

<!-- form:s15 -->

!html(copal-machines/form/s15.html)

<!-- /form:s15 -->

**Start the interview** runs `make answers` in the pane's own terminal,
the one `ERASE` already reaches. So the questions are answered by the
operator, typed there, and nothing is answered on their behalf. **Show
what is on file** runs `make answers-show` first, so a standalone answers
file is seen before the interview replaces it. Once a fleet is named, the
card table and its existing buttons take steps 3 to 5.

<!-- form:s16 -->

!html(copal-machines/form/s16.html)

<!-- /form:s16 -->

Rendered with `--frame`, the first version cut off three lines at the
right edge (the fault `docs/` calls the drawing traps), and they were
shortened. The interview itself has not yet been run through to the end:
its answers are the operator's to type.

<!-- form:g18 -->

!html(copal-machines/form/g18.html)

<!-- /form:g18 -->

## IX. Results

<!-- form:map9 -->

!html(copal-machines/form/map9.html)

<!-- /form:map9 -->

| Machine | Daily and at boot | Power-off in the queue | Recipes left |
| --- | --- | --- | --- |
| saskatchewan | yes | `doas -n /sbin/poweroff` | none |
| columbia | yes | `doas -n /sbin/poweroff` | none |
| nasser | yes | `doas -n /sbin/poweroff` | none |
| xinanjiang | yes | `doas -n /sbin/poweroff` | none |
| jaguaribe | yes | `doas -n /sbin/poweroff` | none |
| boburner | yes | `sudo -n /usr/bin/systemctl poweroff` | none |
| calber | yes | `sudo -n /usr/bin/systemctl poweroff` | none |
| whitewolf | yes | `sudo -n /usr/bin/systemctl poweroff` | none |

<!-- form:s17 -->

!html(copal-machines/form/s17.html)

<!-- /form:s17 -->

<!-- form:g19 -->

!html(copal-machines/form/g19.html)

<!-- /form:g19 -->

<!-- form:g20 -->

!html(copal-machines/form/g20.html)

<!-- /form:g20 -->

| Measure | Value |
| --- | --- |
| Lanes in the queue | 12, all running (9 CPU, 3 CUDA) |
| jaguaribe's census rate | 961 seeds an hour (saskatchewan 2,158), about 18% of the fleet's before it |
| xinanjiang | built treadcore in 98 s; no census finished yet |
| orrery's tests | 352 pass |

<!-- form:s18 -->

!html(copal-machines/form/s18.html)

<!-- /form:s18 -->

<!-- form:g21 -->

!html(copal-machines/form/g21.html)

<!-- /form:g21 -->

## X. Discussion

<!-- form:map10 -->

!html(copal-machines/form/map10.html)

<!-- /form:map10 -->

**A button that is absent is only honest if its absence has a way
forward.** The Machines view draws no button for a recipe that does not
fit, and that is right: a grayed button is a promise it cannot keep.
But a Copal machine then had nothing to press, and Join's own error sent
the operator to a recipe the view had just said was "not for it". The
fault was not the absent button. It was that no recipe fitted. Every
system the fleet runs now has one.

<!-- form:g22 -->

!html(copal-machines/form/g22.html)

<!-- /form:g22 -->

<!-- form:b7 -->

!html(copal-machines/form/b7.html)

<!-- /form:b7 -->

**A copy taken once is a copy that goes stale.** Join copied the
power-off command as a convenience, and nothing ever looked at it again.
The cost stayed invisible until a shutdown would have left five machines
on. The probe already read the truth every time it ran. The fix was to
keep the copy in step with it, not to read it more carefully once.

<!-- form:g23 -->

!html(copal-machines/form/g23.html)

<!-- /form:g23 -->

**An automatic update is a change no one chose that day.** So the
automatic runs do less than a person pressing Run. They never restart
anything, and they leave alone the one package set whose upgrade breaks a
running GPU. The by-hand run does everything, because a person running
it is there to restart.

<!-- form:s19 -->

!html(copal-machines/form/s19.html)

<!-- /form:s19 -->

**Still open:**
- **Kernel modules on Alpine.** An Alpine kernel upgrade replaces the
  running kernel's modules. Until the boot, a module not already loaded
  (a USB device plugged in later) cannot load. The log says a boot is
  due. The fleet does not yet act on that line.
- **Probe on a schedule.** The Machines view shows the last update only
  as of its last probe, and nothing probes on a schedule yet.
- **The copied private key** `~/.ssh/id_mac` on saskatchewan should be
  removed.

<!-- form:s20 -->

!html(copal-machines/form/s20.html)

<!-- /form:s20 -->

<!-- form:data -->

## Test Data and Simulations

The recipe that keeps a machine up to date was tested in containers on the Mac before any machine ran it: colima with Alpine 3.22 under OpenRC and Ubuntu 24.04 under systemd, for the install, an automatic and a by-hand run, a second install, a root crontab with no daily line, --undo, and the NVIDIA hold, with a stand-in package, nvidia-dummy-580, and a libc6 held before the run. Then on the machines: every machine was probed on 29 October, which read each one's power-off rule and found the queue holding a command for whitewolf alone; all five Copal machines reported the daily job and the boot run; the three Ubuntu timers fired at once, and each reported "apt up to date", with its NVIDIA packages held back and released. The census rates are the seeds each machine reads an hour, and orrery's own tests were run: 352 pass.

| Measure | Value |
|---|---|
| Lanes in the queue | 12, all running (9 CPU, 3 CUDA) |
| jaguaribe's census rate | 961 seeds an hour, about 18% of the fleet's before it |
| saskatchewan's census rate | 2,158 seeds an hour |
| xinanjiang | built treadcore in 98 s; no census finished yet |
| Power-off command in the queue | whitewolf alone before; all eight Linux machines after one probe |
| Daily and at boot | all eight Linux machines |
| NVIDIA packages held in the first automatic run | 65 on boburner; 49 on calber and whitewolf |
| orrery's tests | 352 pass |

!html(copal-machines/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the census rates in the table above, and Fig. T2 a replay of the power-off counts the report gives for the command and in its results. The report runs no model forward; its one computed figure is jaguaribe's share, 961 ÷ F ≈ 0.18 (Pass 3). The nearest thing it has to a simulation is its test bed: the update recipe ran first on stand-in machines, Alpine 3.22 and Ubuntu 24.04 containers on the Mac, with a stand-in NVIDIA package, and that run caught the one fault that would have failed the recipe on every Copal machine: Busybox's install does not create a missing directory.

<!-- /form:data -->

## References

[1] Alpine Linux wiki, "Alpine Linux package management" (`apk update`,
`apk upgrade`) and "cron" (busybox crond, `/etc/periodic`).

[2] OpenRC, "local" service: `/etc/local.d/*.start` at boot.

[3] systemd, `systemd.timer(5)`: `OnCalendar`, `OnBootSec`,
`RandomizedDelaySec`, `Persistent`.

[4] Debian, `apt-mark(8)`: `hold`, `unhold`, `showhold`.

[5] NVIDIA, "Driver/library version mismatch": the NVML error after a
driver upgrade without a reboot.

[6] orrery `docs/fleet-train.md`, the machines' bullets: Copal nodes,
errands, daily updates, the power-off command.
