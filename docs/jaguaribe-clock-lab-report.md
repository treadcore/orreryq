# A Dead Clock Battery and an Expired Certificate: Why jaguaribe Left the Fleet

*Paul Richeson · Lab Report — IEEE Format · 1 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `tools/orchestrate.py` (the guard); `tools/fleet-queue.py` (the retries);
`docs/copal-machines-lab-report.md` (how jaguaribe joined).

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(jaguaribe-clock/form/seal.html)

**TL;DR.** With the power off, jaguaribe's clock chip, on a dead battery, fell back to 2012, and chronyd stepped the clock forward 440,470,337.786 seconds (about 13.96 years) 26 seconds after boot. The SSH resets on all three Copal machines were a separate fault: an operator certificate that expired on 30 October, whose refusals drew OpenSSH 10.3's penalty drops.

**Question.** Why did jaguaribe leave the fleet after the shutdown of 31 October, and were the SSH resets seen on all three Copal machines part of the same fault?

**Summary.** jaguaribe, a Supermicro X8DTL with two Xeon X5670s, did no work from the fleet's shutdown on 31 October until the morning of 1 November. Paul found a CMOS error at the console and a dead clock battery. The machine's log shows it booted believing the date was 16 November 2012, its BIOS's own build date, and that chronyd stepped the clock forward 440,470,337.786 seconds, about 13.96 years, 26 seconds after boot; file times under /etc show two boots on the wrong clock, about 14 h 18 min apart. The date is now correct, and the chip and the system clock agree to the second, but the next loss of mains power will reset the chip again until the battery is replaced. The SSH resets were a second, separate fault: orrery's chat room dialed every machine every 4 seconds with an operator certificate that expired on 30 October; each refusal cost the Mac's address a penalty in OpenSSH 10.3, and sshd then dropped its connections, the keeper's among them: 104 drops on saskatchewan, 26 on columbia, 6 on jaguaribe. The three Ubuntu machines run OpenSSH 9.6 and logged none. With a guard against expired certificates in the chat room at about 07:59, the drops stopped; the certificate was renewed at 08:00, and there has been no refusal or drop since 08:00:24. A logging bug, a false "host back", had made the two faults look like one.

!html(jaguaribe-clock/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. On 2 November, *The Day's Difference* reports that the keeper's health check now reads the operator certificate and turns amber a day before it runs out: the warning Section VII asks for. On 4 December, docs/plan.md ("Where things stand", and K1) records that the operator certificate expired again at 10:28 and that Paul renewed it at 18:46 (Fleet, Renew, then Install), good until 3 January 2027. Neither the later reports nor the plan record jaguaribe's battery as replaced.

<!-- /form:update -->

**Abstract.** jaguaribe, a Supermicro X8DTL with two Xeon X5670s, did no work for 17 hours and 54 minutes
after the fleet's shutdown on 31 October. *[Correction, 7 December 2026: 17 hours and 54 minutes is the difference on the clock's face from 14:04 on 31 October to 07:58 on 1 November (Section III.B), but daylight time ended at 02:00 on 1 November, between the two: 14:04 PDT is 21:04 UTC and 07:58 PST is 15:58 UTC, so 18 hours and 54 minutes passed.]* Paul found a CMOS error at the console and a dead
clock battery. The machine's own log shows it booted believing the date was 16 November 2012,
and that chronyd stepped the clock forward 440,470,337.786 seconds, about 13.96 years, 26
seconds after boot. The date is now correct, and the system clock and the clock chip agree
to the second. It is not fixed for good: the next loss of mains power will reset the chip
again until the battery is replaced.

<!-- form:b1 -->

!html(jaguaribe-clock/form/b1.html)

<!-- /form:b1 -->

The logs also settled a second question. The SSH resets seen on all three Copal machines are
not a network fault. orrery's chat room dialed every machine every 4 seconds with an operator
certificate that expired on 30 October. Each refusal cost the Mac's address a penalty in
OpenSSH 10.3, and sshd then dropped connections from that address, the keeper's among them.
The three Ubuntu machines run OpenSSH 9.6, which has no such penalties, and logged none.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Inside every computer is a tiny clock with its own little battery, like a watch, so it knows the day even when it is unplugged. One of our computers, jaguaribe, had a battery that had run out. When the fleet was switched off and the power went away, its clock forgot the day and woke up sure it was many years ago. A helper program asked a clock on the internet and put the date right in less than half a minute. But the next time the power goes, it will forget again, until someone puts in a new battery. At the same time, something else was wrong. The Mac kept knocking on every computer's door with a pass that had run out. Three of the doors were a newer kind that shuts out anyone who knocks with a bad pass too often, so they turned the Mac away, even for real work. Two problems, not one. (Figs. P1 and P2.)

!html(jaguaribe-clock/form/pass1.html)

**For everyone.** Four parties use jaguaribe: Paul at its console; the fleet's keeper, which sends it jobs over SSH; orrery's chat room on the Mac, which dials every machine every 4 seconds; and the time servers at pool.ntp.org. The board keeps the date in a clock chip that runs on a small battery, or on standby power, while the machine is off. In order: the fleet was shut down on 31 October and mains power went off; with a dead battery, the chip fell back to its BIOS's date in 2012; the machine booted on the wrong clock and never answered the keeper, and Paul found a CMOS error at its console; the boot that came back on 1 November was set right by chronyd, the clock service, 26 seconds after boot. Separately, the operator certificate had expired on 30 October. On the three Copal machines, OpenSSH 10.3 counted each refusal against the Mac and dropped its connections, the keeper's too. (Figs. P3 and P4.)

!html(jaguaribe-clock/form/pass2.html)

**For the engineer.** The parts: the clock chip, /sys/class/rtc/rtc0, keeps the date with the power off and sets the system clock at boot; chronyd, under makestep 1.0 3, steps the clock if it is over 1.0 s wrong in its first three updates, then rtcsync keeps the chip set. The step was D = T − S = 440,470,337.786 s, where T is pool.ntp.org's time and S the system clock's: D ≈ 13.96 years of 365.25 days. Inferred times count back on a steady chip: R ≈ B − (X − Y), where R is an event's real time, B the measured boot, X the chip's reading at that boot and Y its reading at the event. The second fault: sshd accepts a certificate only while A ≤ N ≤ E, where N is the time now, A the certificate's start and E its expiry, 19:30 on 30 October; past E, OpenSSH 10.3p1 refused each dial, penalized the Mac's address and dropped its connections. (Figs. P5 and P6.)

!html(jaguaribe-clock/form/pass3.html)

<!-- /form:passes -->

## I. Introduction

<!-- form:map1 -->

!html(jaguaribe-clock/form/map1.html)

<!-- /form:map1 -->

The fleet's keeper had reported jaguaribe unreachable since 31 October. An earlier reading in
this work described it as dropping off the network repeatedly. That was wrong: there were two
separate faults, and one logging bug that made them look like one.

<!-- form:s1 -->

!html(jaguaribe-clock/form/s1.html)

<!-- /form:s1 -->

## II. Method

<!-- form:map2 -->

!html(jaguaribe-clock/form/map2.html)

<!-- /form:map2 -->

Everything was read as the ordinary user, with no change to the machine:
`/var/log/messages`, `/sys/class/rtc/rtc0`, `/sys/class/dmi/id`, chrony's configuration, file
times under `/etc` and `~/.fleet-queue`, `/proc/stat`, and the queue's `events.jsonl`. The
other machines' logs and `ssh -V` were read for comparison.

<!-- form:g1 -->

!html(jaguaribe-clock/form/g1.html)

<!-- /form:g1 -->

<!-- form:b2 -->

!html(jaguaribe-clock/form/b2.html)

<!-- /form:b2 -->

**What could not be read.** `/var/log` on Copal is a tmpfs, so **every log from before this
boot is gone**. `dmesg` and `/var/lib/chrony` need root. A subnet sweep and a look at the
router's leases were refused by this session's permission system and not attempted again.

<!-- form:s2 -->

!html(jaguaribe-clock/form/s2.html)

<!-- /form:s2 -->

## III. Results

<!-- form:map3 -->

!html(jaguaribe-clock/form/map3.html)

<!-- /form:map3 -->

<!-- form:s3 -->

!html(jaguaribe-clock/form/s3.html)

<!-- /form:s3 -->

### A. The clock

| Evidence | Reading |
| --- | --- |
| Board and BIOS | Supermicro X8DTL, BIOS 2.1b, **dated 11/16/2012** |
| First log line this boot | `Nov 16 07:03:59` (2012) |
| chronyd, 07:56:22 | `System clock wrong by 440470337.786110 seconds`, then stepped |
| True boot time (`btime`) | 2026-11-01 07:55:56 PST |
| Chip against system, after | 0 s; `rtcsync` keeps the chip set while the machine runs |
| Time source | `pool.ntp.org`, `makestep 1.0 3` |

<!-- form:s4 -->

!html(jaguaribe-clock/form/s4.html)

<!-- /form:s4 -->

<!-- form:g2 -->

!html(jaguaribe-clock/form/g2.html)

<!-- /form:g2 -->

<!-- form:g3 -->

!html(jaguaribe-clock/form/g3.html)

<!-- /form:g3 -->

<!-- form:g4 -->

!html(jaguaribe-clock/form/g4.html)

<!-- /form:g4 -->

The date the clock fell back to is the BIOS's own build date. That is the usual sign of a chip
that lost its contents.

<!-- form:g5 -->

!html(jaguaribe-clock/form/g5.html)

<!-- /form:g5 -->

<!-- form:b3 -->

!html(jaguaribe-clock/form/b3.html)

<!-- /form:b3 -->

Files under `/etc` carry two wrong dates: 15 November 2012 at 16:46 PST, and 16 November at
07:03 PST. So there were **two boots on the wrong clock**, about 14 h 18 min apart.

<!-- form:g6 -->

!html(jaguaribe-clock/form/g6.html)

<!-- /form:g6 -->

### B. A probable timeline

| Real time | Event | Basis |
| --- | --- | --- |
| 31 Oct 14:02 | Last job, `w2224`, starts; its pid file is never removed | measured |
| 31 Oct 14:04 | `shutdown now` for the fleet | measured |
| 31 Oct about 16:52 | Mains back; the chip resets to 16:00 PST on 15 Nov 2012 (midnight UTC) | inferred |
| 31 Oct about 17:38 | A first boot on the wrong clock writes `/etc/hostname` | inferred |
| 1 Nov 07:55:56 | The boot that came back | measured |
| 1 Nov 07:56:22 | chronyd corrects the clock | measured |
| 1 Nov 07:58:01 | Rebuilt on `7a0ca91`, takes a census | measured |

*[Correction, 7 December 2026: The two inferred times in this table, 16:52 and 17:38, are on standard time (PST), counted back from the boot at 07:55:56 PST on 1 November, which is 15:55:56 UTC. The chip ran about 15 hours and 4 minutes from its reset (16:00 on its 2012 clock) to that boot (about 07:04), which puts the reset at about 00:52 UTC on 1 November. The clocks of 31 October, which read 14:02 and 14:04 above, were on daylight time, seven hours behind UTC: the reset was about 17:52 PDT, and the first boot, 17:38 PST, was about 18:38 PDT. The report does not say on which clock saskatchewan's "about 16:52", below, was read.]*

<!-- form:s5 -->

!html(jaguaribe-clock/form/s5.html)

<!-- /form:s5 -->

<!-- form:g7 -->

!html(jaguaribe-clock/form/g7.html)

<!-- /form:g7 -->

<!-- form:g8 -->

!html(jaguaribe-clock/form/g8.html)

<!-- /form:g8 -->

<!-- form:g9 -->

!html(jaguaribe-clock/form/g9.html)

<!-- /form:g9 -->

The inferred times count back from the measured boot, and assume the chip ran steadily. saskatchewan
also booted about 16:52, which fits but does not prove it. Why the 17:38 boot never answered the
keeper is unknown: its logs died with it. A BIOS waiting for a key at a CMOS error, which is
what Paul saw, would explain the hours after it. It does not explain that boot itself.

<!-- form:g10 -->

!html(jaguaribe-clock/form/g10.html)

<!-- /form:g10 -->

### C. What the wrong clock can break

Between boot and the step, 26 seconds here, `sshd` was already listening and the clock was 14
years behind. Reasoned from how these checks work, and not tested: a certificate is not yet valid
to it, HTTPS fails for `git fetch` and for packages, and a census stamped then sorts as 2012. If
the internet were down at boot, all of that would last until it returned. Here it did no harm. Nine
files in `/etc` keep 2012 dates, harmlessly, and the build ran after the step.

<!-- form:s6 -->

!html(jaguaribe-clock/form/s6.html)

<!-- /form:s6 -->

### D. The SSH resets

| Machine | OpenSSH | Refused certificates in its log | Penalty drops |
| --- | --- | --- | --- |
| saskatchewan | 10.3p1 | 338 in 29 minutes | 104 |
| columbia | 10.3p1 | 82 in 7 minutes | 26 |
| jaguaribe | 10.3p1 | 24 in 3 minutes | 6 |
| calber, boburner, whitewolf | 9.6p1 | 0 in an hour | 0 |

<!-- form:s7 -->

!html(jaguaribe-clock/form/s7.html)

<!-- /form:s7 -->

<!-- form:g11 -->

!html(jaguaribe-clock/form/g11.html)

<!-- /form:g11 -->

The log lines are exact:

<!-- form:g12 -->

!html(jaguaribe-clock/form/g12.html)

<!-- /form:g12 -->

    error: Refusing certificate ID "user@users-iMac.lan" ... Certificate invalid: expired
    drop connection #0 from [192.168.8.143]:60164 ... penalty: failed authentication

<!-- form:b4 -->

!html(jaguaribe-clock/form/b4.html)

<!-- /form:b4 -->

The certificate lasted to 30 October 19:30. Keeper events of "host unreachable", from 29 October
to that time and from then until today:

| Machine | Before | After |
| --- | --- | --- |
| saskatchewan | 2 | 91 |
| columbia | 2 | 34 |
| jaguaribe | 2 | 14 |
| calber | 2 | 1 |
| boburner | 3 | 0 |

<!-- form:g13 -->

!html(jaguaribe-clock/form/g13.html)

<!-- /form:g13 -->

The windows are about equal in length, though the fleet was stopped for part of each.

<!-- form:g14 -->

!html(jaguaribe-clock/form/g14.html)

<!-- /form:g14 -->

### E. The false "host back"

A lane waiting on a machine logs "host back" whenever the wait ends, including when a keeper
restart ends it. The entries for jaguaribe at 07:12 and 07:16 on 1 November were this: it was
off. The health line "every machine answers" at about 07:13 was probably the same. Not yet mended.

<!-- form:s8 -->

!html(jaguaribe-clock/form/s8.html)

<!-- /form:s8 -->

## IV. Changes Made

<!-- form:map4 -->

!html(jaguaribe-clock/form/map4.html)

<!-- /form:map4 -->

1. **The date.** Nothing was needed by hand: chronyd had corrected it, and the chip with it.
2. **`tools/orchestrate.py`.** The chat room and the minute's survey no longer dial on an expired certificate.
   Measured: with the chat room's guard in at about 07:59, penalty drops stopped on all three machines (last at 07:58:58
   and 07:59:07) and refusals fell from one every 4 s to about one a minute, the survey's. The certificate was renewed at
   08:00, and there has been no refusal or drop since 08:00:24, nor any keeper "unreachable" since 07:19. The survey's
   guard went in at 08:01, after the renewal, so it **has not been seen working against an expired certificate**.
3. Earlier today, in `tools/fleet-queue.py`: retries on ssh's failure, so a reset cannot lose a finished census.
4. **The operator certificate lasts 720 hours (thirty days), not 8**, at Paul's asking. It is adjustable: `copal fleet
   login --hours N` once, or a number in the fleet's `cert-hours` file for every login and Orrery's Renew. The price is
   stated in `docs/lockdown.md`: a stolen operator key holds the fleet for up to that long.

<!-- form:s9 -->

!html(jaguaribe-clock/form/s9.html)

<!-- /form:s9 -->

The queue took jaguaribe back by itself, with no change to any record.

<!-- form:g15 -->

!html(jaguaribe-clock/form/g15.html)

<!-- /form:g15 -->

## V. What Needs a Person

<!-- form:map5 -->

!html(jaguaribe-clock/form/map5.html)

<!-- /form:map5 -->

1. **Replace the battery.** On this board that is most likely a CR2032; check the holder before
   buying. Then confirm the date in the BIOS.
2. **If the BIOS offers it, stop it from halting on errors**, so that a machine with no one at it still boots.
3. **Decide how long the operator certificate should last.** Thirty days by Paul's decision (Section IV).
   Shorter is safer if the Mac is ever lost: write hours in `~/.copal/fleets/grove/cert-hours`, then press Renew.

<!-- form:s10 -->

!html(jaguaribe-clock/form/s10.html)

<!-- /form:s10 -->

No `ssh-copy-id` is needed anywhere: the fleet's user key is accepted on every machine read here.

<!-- form:g16 -->

!html(jaguaribe-clock/form/g16.html)

<!-- /form:g16 -->

<!-- form:b5 -->

!html(jaguaribe-clock/form/b5.html)

<!-- /form:b5 -->

Until the battery is in, leave the machine's mains power on, since the chip is kept by standby power.

<!-- form:g17 -->

!html(jaguaribe-clock/form/g17.html)

<!-- /form:g17 -->

## VI. Limitations

<!-- form:map6 -->

!html(jaguaribe-clock/form/map6.html)

<!-- /form:map6 -->

- The battery's death is Paul's reading at the console, and the logs agree. It was not measured.
- Other machines' batteries were not tested. Their chips agree with their clocks, but `rtcsync` makes
  that so on any running machine. Only a boot after a power loss shows a weak battery. saskatchewan and
  columbia keep under an hour of log, so an old step would no longer be there to find.
- The penalties are shown to happen and to drop connections. How much of each unreachable count they
  explain was not separated from the machines' real absences.
- The penalty settings themselves (`sshd -T`) need root and were not read; the behavior is in the log.

<!-- form:s11 -->

!html(jaguaribe-clock/form/s11.html)

<!-- /form:s11 -->

## VII. Future Work

<!-- form:map7 -->

!html(jaguaribe-clock/form/map7.html)

<!-- /form:map7 -->

- Persistent logs on Copal: this report's central question could not be answered because they vanish at each boot.
- Mend the false "host back".
- The guard covers the chat room. The minute's survey and button presses still dial as they did. *[Correction, 7 December 2026: Section IV, item 2, says the minute's survey no longer dials on an expired certificate: its guard went in at 08:01. The two places disagree about the survey.]*
- A warning before the thirty days run out: the guard stops the penalties, but the chat room then goes quiet.

<!-- form:s12 -->

!html(jaguaribe-clock/form/s12.html)

<!-- /form:s12 -->

<!-- form:data -->

## Test Data and Simulations

Everything was read as the ordinary user, with no change to the machine: jaguaribe's /var/log/messages, its clock chip in /sys/class/rtc/rtc0, its board in /sys/class/dmi/id, chrony's configuration, file times under /etc and ~/.fleet-queue, /proc/stat for the boot time, and the queue's events.jsonl; the other machines' logs and ssh -V for comparison. The clock's evidence is in single log lines: the first line of this boot, Nov 16 07:03:59 (2012), and chronyd's at 07:56:22, wrong by 440,470,337.786110 seconds; after the step, the chip and the system clock differed by 0 s. The refusals and penalty drops were counted in each machine's sshd log, over the minutes it still kept. The keeper's "host unreachable" events were counted in two windows of about equal length: from 29 October to the certificate's expiry at 19:30 on 30 October, and from then to 1 November. Nothing from before this boot could be read on Copal: its /var/log is a tmpfs.

| Machine | OpenSSH | Refused certificates in its log | Penalty drops | "Host unreachable" before | "Host unreachable" after |
|---|---|---|---|---|---|
| saskatchewan | 10.3p1 | 338 in 29 minutes | 104 | 2 | 91 |
| columbia | 10.3p1 | 82 in 7 minutes | 26 | 2 | 34 |
| jaguaribe | 10.3p1 | 24 in 3 minutes | 6 | 2 | 14 |
| calber | 9.6p1 | 0 in an hour | 0 | 2 | 1 |
| boburner | 9.6p1 | 0 in an hour | 0 | 3 | 0 |
| whitewolf | 9.6p1 | 0 in an hour | 0 | not counted | not counted |

!html(jaguaribe-clock/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the penalty drops in the table above, and Fig. T2 a replay of its "host unreachable" counts after the expiry. The report's own computed figures are the step in years, 440,470,337.786 s ≈ 13.96 years of 365.25 days, and the inferred times in its timeline, counted back on the chip from the measured boot, R ≈ B − (X − Y) (Pass 3), on the assumption that the chip ran steadily (Section III.B).

<!-- /form:data -->

