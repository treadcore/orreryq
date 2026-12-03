# calber's Power-Off: What the Record Says, and What Will Catch the Rest

*Paul Richeson · a note, 26 November 2026 · MIT License, Copyright (c) 2026 Paul Richeson*

Paul, 26 November: "Something about the way calber is restarting makes it stuck at the screen 'Service Poweroff' and then crashes at a shutdown screen. I wonder if its the video card needing to be unloaded with its CUDA job before we shutdown."

This is a note, not a report: the cause is not found. It says what the records already rule out, what no record can say, the kit that will say it at the next hang, and what changed in the hold meanwhile.

## The record

The hold switches a machine off when the room is too warm: `machine NAME finish`, wait until its jobs in hand end and it leaves the queue, then the machine's own rule over ssh, here `sudo -n /usr/bin/systemctl poweroff`. It brings it back with a wake packet. `QUEUE/hearth/power.log` has every order since 17 November:

| Machine | Power-offs | Woke by the next packet | Deaf to the packet until a hand | Back another way |
|---|---|---|---|---|
| bosporus | 25 | 25 | 0 | 0 |
| jaguaribe | 27 | 27 | 0 | 0 |
| **calber** | **17** | **13** (32 to 52 s, once 112 s) | **2** | 2 |

The two that left calber deaf: **19 November 12:18** (four packets that afternoon, none answered; back by a hand at 19:08, 6 h 50 min later) and **23 November 13:03** (six packets in twenty-six hours; back by a hand on the 24th at 18:57, 29 h 54 min later). Of the two "another way", 18 November 15:18 was back at 16:17 with no power-on order on record, and **26 November 05:47** is the one Paul saw: the screen standing at the power-off line, no packet ever sent, brought back by hand at 08:48. A MACHINE THAT HANGS AT ITS POWER-OFF NEVER REACHES THE STATE A PACKET WAKES IT FROM, which is what "deaf" is, and when calber does go down the packet has woken it thirteen times in thirteen. So the count is two hangs by the record and a third by eye, in seventeen: about one in six.

## What the record rules out

**The CUDA job.** The card read 0 % at the last telemetry sample before every one of the seventeen orders, the hung ones and the clean ones alike: the hold finishes the machine first, and the segment has ended and saved. The card had last worked 33 s and 84 s before the two deaf power-offs, and a median 44 s before the thirteen clean ones (19 s to three hours). Nothing is running on the card when calber is told to go.

**That does not clear the card's driver.** The four NVIDIA modules (580.178.04, Ubuntu's prebuilt ones, no DKMS) stay loaded to the end, and the kernel calls the driver's shutdown code on its way down whether a job ran or not. Paul's suspicion, moved one step: not the job, possibly the module. It is one of four suspects below.

**The kernel update.** The two deaf power-offs were on 7.0.0-43, the one seen by eye on 7.0.0-44. `dpkg` holds every kernel and NVIDIA package fully installed and its audit is empty. `/var/crash/linux-modules-nvidia-580-server-7.0.0-44-generic.0.crash` (25 November 03:10 UTC) is the record of that package's install going wrong once during the update; whatever it was, the package is whole now and the module loads. It is root's to read (`sudo head -60` of it), and worth one look.

**Anything the telemetry or the journal can see before the stop.** Uptime before the order (0 to 90 hours), the card's idle watts (66 W and 21 W at the two deaf ones; 63 to 67 W and once 21 W at the clean ones), its temperature, how long the CPU had been idle: none separates the hung from the clean. Every boot's journal ends the same way, two to three seconds after the order: the sessions stopped, `nvidia-persistenced` stopped, the NFS server stopped, `md127 stopped`, the EFI partition unmounted, `Reached target poweroff.target`, `systemd-shutdown: Sending SIGTERM to remaining processes`, `Journal stopped`. All seventeen.

**A crash the kernel knew of.** The boot after each hang shows no filesystem recovery and no array resync, so the disks were clean and synced when it stopped. And pstore's EFI backend is loaded at every boot (systemd-pstore asks for it) and `/var/lib/systemd/pstore` is empty: a kernel panic or oops leaves a dump there. Whatever "crashes at a shutdown screen" looked like, the kernel did not record a panic. It is a silent stop. (With one caution: a dump can fail to write.)

## What no record says

THE JOURNAL STOPS BEFORE THE PART THAT HANGS. After its last line come, in order: systemd-shutdown (kill what is left, unmount, detach the array, run its hooks), then the kernel's power-off: every driver's shutdown, the other processors parked, the line `reboot: Power down`, and the firmware asked for S5. Four suspects sit in that stretch and nothing written so far tells them apart:

1. the NVIDIA driver's shutdown;
2. `mei_me`, the management engine's driver, with a long record of hanging shutdowns on Intel boards and a management engine reflashed here on 7 November (11.8.81, with BIOS F15);
3. systemd-shutdown's own last steps: the six-disk array, the NFS server's leftovers, the `mdadm` and `fwupd` hooks;
4. the firmware not cutting power when asked. The boot record reads `CSM on` again since the cut of 8 November cleared the settings a second time; the F15 report left it off.

## What will say it

**A photograph, which costs nothing.** calber's console is the firmware's own framebuffer and its kernel command line has no `quiet`, so the kernel's last lines are on the screen when it hangs. If the last line reads `reboot: Power down`, it is the firmware (4). If it stops on a line that names a device, that is the driver. NEXT TIME IT IS FOUND STUCK, PHOTOGRAPH THE SCREEN BEFORE HOLDING THE BUTTON.

**The kit, once, as root** (`tools/fleet-poweroff-trace.sh`; its header is the full account):

```
sh tools/fleet-root-round.sh --poweroff-trace calber
```

It asks for calber's password in your terminal and runs `fleet-poweroff-trace.sh arm` there. From then on each power-off leaves two marks in the firmware's variable store, where they survive a stop that reaches no disk: a mark written by systemd-shutdown's last hook, and the kernel's own last messages, which `printk.always_kmsg_dump` has it hand to pstore after every driver has shut down and `Power down` is printed, immediately before the firmware is asked. The boot after reads both and writes one line. After the next hang (the hold now raises a flag of kind `power` when a packet is not answered; see below), bring calber back and read it:

```
ssh user@calber sh orrery-recipes/fleet-poweroff-trace.sh status
```

| The line for the hung stop says | It hung in |
|---|---|
| hook reached, and the kernel reached "Power down" | the firmware (4): BIOS settings, not Linux |
| hook reached, NO DUMP | a driver's shutdown (1 or 2): unload one and see |
| hook NOT REACHED, no dump | systemd-shutdown before its hooks (3) |

The ordering it relies on is the kernel's `kernel_power_off()` as its source has had it for years (drivers, then "Power down", then the dump, then the firmware); if a clean power-off's line ever reads NO DUMP, the reading is off on this kernel and the line says so by being wrong for a stop known to be clean.

**Then one suspect at a time.** `sudo sh orrery-recipes/fleet-poweroff-trace.sh unload nvidia` has the hook take the card's four modules out before the kernel is asked, so the driver's shutdown never runs; `unload mei` does the same for `mei_me`; `none` puts it back. At one hang in six, a suspect is not cleared by a few good nights: SIXTEEN CLEAN POWER-OFFS IN A ROW are needed before "it stopped" is better than a one-in-twenty chance of luck (0.82 to the sixteenth), about four days at the hold's pace. One hang with a suspect unloaded acquits it at once. The first hang's line may make this unnecessary, by pointing at the firmware or at systemd-shutdown instead.

The kit writes about 4 KB to the variable store at each power-off and clears it at each boot. `sudo sh orrery-recipes/fleet-poweroff-trace.sh remove` when the answer is known.

## What changed in the hold (26 November)

The hold decides nothing differently. It says more.

- **A power-off has an outcome now** (`tools/hearth.py`, `power_history`): woke by the packet, stranded (no packet answered before a hand), back another way, or waiting. `hearth.py QUEUE status` ends with the count for any machine a power-off has left deaf, and the plan's power list carries it.
- **An unanswered packet after a power-off raises a flag**, kind `power`, once an incident: the machine wants its button, and its screen is to be looked at first. Until now the hold wrote "not woken again yet" in its own log and waited three hours to ask again; on the 19th and the 23rd nobody was told. `tools/flags.py` closes the flag when the machine answers again.
- **`power.log` is written by the order itself**, not by whoever launched it, so an order seen through by hand is on record.

**Whether calber should be powered off at all meanwhile is Paul's to decide, and the switch exists:** `python3 -I tools/hearth.py QUEUE machine calber wol off` marks it as not known to wake, and the hold then only pauses its lanes and never powers it off (`wol on` undoes it). Powered off, calber sheds about 63 W more than paused; stranded, it has cost its lanes 7, 30 and 3 hours. The recommendation: LEAVE IT POWERING OFF WHILE THE TRACE IS ARMED, because a hang is now the thing wanted, it is flagged within the first unanswered packet, and each one caught is an answer; mark it `wol off` if the trace is not going to be armed, or once it is removed without a cure.

## Beside it: the card reader in the boot list

calber's standing flag of this morning, "boot entries 10 -> 11", was its third in three boots (11, 10, 11). The eleventh entry is `Boot000B Generic STORAGE DEVICE 9451`, a USB card reader the firmware lists when it is plugged in. `tools/boots.py` now reads the list by name: loaders (flagged when one changes), devices (a removable one coming or going is said, never flagged), and the machine's own fixed disks (flagged when one is gone or new, so a dead disk does not go quiet with its entry). The flag was closed by the sweep with that sentence.

## Not done

- The kit is not installed: it needs root, and root is Paul's.
- Nothing here was tested by powering calber off. The trace's hook and its reading at boot are proved on a stand-in tree (`tools/fleet-poweroff-trace-check.sh`, run on calber's own shell as the user: PASSED); `arm` and `remove` are read, not run.
- The idle card draws 63 to 67 W at 0 % on most days and 21 W on two. It did not separate the hangs, and it is 42 W for every idle hour: its own question.
- The crash report in `/var/crash` is unread.
