# F15 on calber: Reading a BIOS List Correctly, the Firmware It Brought, CSM Off, and Nothing Left to Update

*Paul Richeson · Lab Report — IEEE Format · 7 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `docs/calber-power-cut-lab-report.md` (the outage); `docs/calber-bios-recovery-lab-report.md` (the CMOS clear and the settings); `docs/ram-speed-lab-report.md` (the memory at 3200, and §VI, the firmware survey this report finishes); `docs/calber-todo.md` (what is left).

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(calber-update-f15/form/seal.html)

**TL;DR.** On Gigabyte's list a letter marks a beta, so F15 (November 2021) is two years newer than the F15a calber ran. Flashed with Q-Flash on 7 November, it moved the BIOS's microcode from 0xCA to 0xEA and the Intel ME from 11.8.70.3626 to 11.8.81.3807; with CSM then off, the boot list fell from ten entries to two, and nothing is left to update.

**Question.** Is F15 a downgrade from calber's F15a, and once it is flashed, is any firmware left to update?

**Summary.** calber ran F15a, a beta of 28 November 2019. Gigabyte's list misleads twice: each release's notes stand above its version line, and a letter after the number marks a beta or interim build. So F15, of 29 November 2021, with "major vulnerabilities updates" and no way back, is the newest: newer than F15b (23 March 2021), whose only change, Resizable BAR, the GTX 1080 Ti cannot use. The zip came from Gigabyte's own file server (6,740,356 bytes), and the hash of its 16,777,216-byte image was checked on every copy. Paul flashed it with Q-Flash from a FAT32 USB stick on 7 November; the first time, Q-Flash listed only the two NVMe drives' EFI partitions. The flash moved the BIOS's own microcode from 0xCA to 0xEA and the Intel ME firmware from 11.8.70.3626 to 11.8.81.3807, so no separate ME update is needed. XMP Profile 1, set again, held 3200 MT/s (27,714 MB/s triad, 58.7 ns). With CSM off, the boot list fell from ten entries to two, no errors were logged, and every drive, the network and the GPU came up. fwupd, as user and as root, offers nothing; the running microcode (0x104), the kernel and every package are current, and Secure Boot was left in Setup Mode with no keys. One measurement is owed: the firmware time of an unattended boot, 11.8 s with CSM off before the power cut and 31.6 s with it on after the clear.

!html(calber-update-f15/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work changed parts of this story. On 8 November, *Every Part's Firmware* scanned the fleet and found every part of calber current, F15 among them. The power cut of 8 November cleared calber's settings a second time: the note on calber's power-off, of 26 November, reads CSM on again in the boot record, where this report left it off, finds calber's boot list at ten or eleven entries (the eleventh a USB card reader), and names the management engine's driver, on the ME flashed here, as one of four suspects in a power-off that hangs about one time in six. calber's checklist, named among this report's companions, was removed on 4 December; its open items are in the one plan, docs/plan.md: the firmware time of an unattended boot, still expected near 12 s (CB5); confirming AC BACK, reading the PCB revision and exporting the settings profile to USB (K7); and the memory change in the fleet's own jobs (CB3).

<!-- /form:update -->

**Abstract.** calber ran BIOS F15a, a beta from November 2019. Gigabyte lists two releases after it:
- **F15b** (March 2021) adds only Resizable BAR, which the GTX 1080 Ti cannot use;
- **F15** (November 2021) carries "major vulnerabilities updates" and cannot be rolled back.

F15 looks older than F15a, but it is two years newer: on Gigabyte's lists a letter marks a beta or interim build, and the plain number is the finished release.

F15 was downloaded from Gigabyte's own server, its image checked by hash, and flashed with Q-Flash from a USB stick on 7 November. The flash changed three things:

| | Before | After |
| --- | --- | --- |
| BIOS | F15a, 11/28/2019 | **F15, 11/13/2021** |
| Microcode built into the BIOS | 0xCA | 0xEA |
| Intel ME firmware | 11.8.70.3626 | **11.8.81.3807** |

The ME update came inside the BIOS image, so no separate ME update is needed. XMP Profile 1, set again after the flash, still runs the memory at 3200 MT/s (27,714 MB/s triad, 58.7 ns).

With CSM then turned off, the boot list fell from ten entries to two, and the legacy table left the kernel log. No errors were logged at boot. Every drive, the network and the GPU came up.

Afterwards nothing is left to update:
- fwupd, as user and as root, offers nothing for the drives or the TPM;
- the CPU microcode (0x104), the kernel and every package are current.

The UEFI revocation list that fwupd offered before the flash is moot now: the flash left Secure Boot in Setup Mode with no keys at all, and Secure Boot is off. One measurement is still owed: how long an unattended boot spends in firmware.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Inside every computer is a small program that starts it up each time it is switched on, before anything else can run. The company that made calber's board keeps a list of new versions of that program, and the names are a puzzle: the one called F15 looks older than the one called F15a, but it is really two years newer. The trick is to read the dates, not the letters. We fetched the newest from the company itself, checked that every copy was exactly the same file, and put it on a little memory stick. calber copied it in and woke up with newer programs inside. Then we switched off an old helper it did not need, and its list of ways to start shrank from ten to two. After that, nothing was left to update. (Figs. P1 and P2.)

!html(calber-update-f15/form/pass1.html)

**For everyone.** Four parties are in this story: Paul, at calber's console and in its BIOS setup; Gigabyte, whose support page lists the board's releases and whose file server holds them; Q-Flash, the flasher built into the BIOS; and Linux on calber, which checked every claim. In order: read Gigabyte's list by its dates and choose F15, not F15b, whose only change, Resizable BAR, the GTX 1080 Ti cannot use; download the zip from Gigabyte's own server and record the image's hash; copy the image to a FAT32 USB stick and check the hash there; flash with Q-Flash, which the first time listed only the NVMe drives' EFI partitions, so the image went there too, and the second time found the stick; set XMP and the boot order again and, once Linux showed CSM still on, turn it off. Then read everything back. The BIOS brought a newer ME with it, and nothing is left to update. (Figs. P3 and P4.)

!html(calber-update-f15/form/pass2.html)

**For the engineer.** The file: the zip is 6,740,356 bytes, and 6,740,356 ÷ 1,048,576 ≈ 6.43, the page's 6.43 MB counted in binary megabytes of 1,048,576 bytes; the image inside is 16,777,216 bytes, exactly 16 of them. Each copy c, on the stick, both EFI partitions and the download, was accepted only if H(c) = H₀, where H is SHA-256 and H₀ the image's recorded hash. Q-Flash wrote it and reset NVRAM: the settings, the boot list and the Secure Boot keys. At boot the BIOS applies its own microcode, b = 0xEA, and the kernel's early loader applies Ubuntu's, u = 0x104, only if it is newer, so the running revision is r = max(b, u) = 0x104. The ME moved from 11.8.70.3626 to 11.8.81.3807 inside it. CSM's cost is Δt = t₁ − t₀ = 31.6 − 11.8 = 19.8 s, where t₁ is the firmware time with CSM on, after the clear, and t₀ with it off, before the cut. (Figs. P5 and P6.)

!html(calber-update-f15/form/pass3.html)

<!-- /form:passes -->

## I. Introduction

<!-- form:map1 -->

!html(calber-update-f15/form/map1.html)

<!-- /form:map1 -->

The memory report's firmware survey (§VI) left the BIOS as the one open item. A third-party index had shown F15a as the board's last release; another copy showed an F15 from 2021. Gigabyte's own page refused automated reads (HTTP 403), so Paul read it himself and pasted it: "I present this." He had downloaded the F15b zip. Then he asked: "What, do you want F15? Is that a downgrade?" And: "Wow. Confusing."

<!-- form:s1 -->

!html(calber-update-f15/form/s1.html)

<!-- /form:s1 -->

The work this report records:
1. read the list correctly, and choose a version;
2. get the file and prove it is the file;
3. flash it, set calber up again, and check every claim from Linux;
4. answer "Is there any more firmware to update?"

<!-- form:g1 -->

!html(calber-update-f15/form/g1.html)

<!-- /form:g1 -->

## II. Gigabyte's List, Read Correctly

<!-- form:map2 -->

!html(calber-update-f15/form/map2.html)

<!-- /form:map2 -->

Two things on Gigabyte's BIOS list mislead.

<!-- form:s2 -->

!html(calber-update-f15/form/s2.html)

<!-- /form:s2 -->

**On the page, each release's notes stand above its version line, not below it.** A reader who expects a version's notes to follow it pins each paragraph on the wrong release. They belong to the version below them: F12's notes, for example, match the F12 entry in an independent copy.

<!-- form:g2 -->

!html(calber-update-f15/form/g2.html)

<!-- /form:g2 -->

<!-- form:b1 -->

!html(calber-update-f15/form/b1.html)

<!-- /form:b1 -->

**The names do not sort by date.** A letter after the number marks a beta or interim build. The plain number is the release.

<!-- form:g3 -->

!html(calber-update-f15/form/g3.html)

<!-- /form:g3 -->

| Version | Date | Gigabyte's notes | For calber |
| --- | --- | --- | --- |
| F15a | Nov 28, 2019 | "Workaround beta BIOS to improve Kingston DDR4-2666 stability … Add NTFS format support for Q-Flash" | what it ran |
| F15b | Mar 23, 2021 | "Enable Resizable Base-Address Register (Resizable-BAR) option to enhance GPU performance" | nothing: Pascal cards cannot use Resizable BAR |
| **F15** | **Nov 29, 2021** | "Major vulnerabilities updates … Credits to Assaf Carlsbad and Itai Liba from SentinelOne. Introduce capsule BIOS support starting this version. Customers will NOT be able to reverse to previous BIOS version." Checksum 1683 | **the one to flash** |

Three things agree that F15 is the newest:
- **its date**;
- **its place at the top of a list that runs newest first**;
- **its note that there is no way back.**

<!-- form:g4 -->

!html(calber-update-f15/form/g4.html)

<!-- /form:g4 -->

That note only makes sense for the latest release. **Go by the dates, not the letters.**

<!-- form:g5 -->

!html(calber-update-f15/form/g5.html)

<!-- /form:g5 -->

The third-party index cited in the recovery report had shown F15a as the last. It was wrong, and that report now says so.

<!-- form:g6 -->

!html(calber-update-f15/form/g6.html)

<!-- /form:g6 -->

## III. Method

<!-- form:map3 -->

!html(calber-update-f15/form/map3.html)

<!-- /form:map3 -->

<!-- form:s3 -->

!html(calber-update-f15/form/s3.html)

<!-- /form:s3 -->

### A. The file

| | |
| --- | --- |
| Source | `download.gigabyte.com/FileList/BIOS/mb_bios_z370-aorus-gaming-wifi_f15.zip`, Gigabyte's own file server, which answered where its web page refused |
| Zip | 6,740,356 bytes (the page says 6.43 MB), Last-Modified 6 December 2021; sha256 `1038a5ac…ba85e6` |
| Inside | `Z370AOGW.F15` (16,777,216 bytes, 6 Dec 2021), `Efiflash.exe` and `autoexec.bat` (a DOS flasher, for a legacy boot stick), `readme.txt` (the flasher's switches, among them `/DB`, "update both main & backup BIOS") |
| Image | sha256 `ca83dfd1fab52d33720ad496ad2a1c89a6400b986aa377e459a78db1bdd8c5aa` |

<!-- form:s4 -->

!html(calber-update-f15/form/s4.html)

<!-- /form:s4 -->

Only the image and the readme were taken out of the zip, into their own folder (`~/Downloads/z370-bios-f15/`). Q-Flash, in the BIOS, needs only the image. Paul's earlier F15b download is the same server's file: its size matched the server's to the byte.

<!-- form:g7 -->

!html(calber-update-f15/form/g7.html)

<!-- /form:g7 -->

### B. Onto something Q-Flash can read

The Mac has only USB-C and calber's ports are USB-A, so the stick went into calber, and everything after was done there. A careful check found it first. calber's six SATA SSDs, `sda` to `sdf`, hold an unmounted btrfs raid10 array, and nothing may write to them. The stick was the 7.5 GB "UDisk" at `/dev/sdh`, removable, on USB. It was already FAT32 on an MBR table, so nothing was erased:
- the image was copied to its top level and its hash checked there;
- at Paul's asking, the music already on the stick (MIDI style folders and macOS's hidden `._*`, `.fseventsd` and `.Spotlight-V100`) was moved into `MUSIC/`, leaving the image alone at the top.

<!-- form:s5 -->

!html(calber-update-f15/form/s5.html)

<!-- /form:s5 -->

**The first time, Q-Flash did not list the stick.** It listed two other disks: the FAT32 EFI partitions of the two NVMe drives. So the image was copied to the top of both, hash checked, with `sudo cp`:
- `nvme1n1p1`, the EX950 boot drive's, mounted at `/boot/efi`;
- `nvme0n1p1`, the EX900's, which also holds another system's Limine boot loader.

<!-- form:g8 -->

!html(calber-update-f15/form/g8.html)

<!-- /form:g8 -->

<!-- form:b2 -->

!html(calber-update-f15/form/b2.html)

<!-- /form:b2 -->

**The second time, the stick was listed,** and Paul flashed from it. Why it was missing the first time is not known. **Q-Flash reads a FAT32 EFI partition as readily as a stick**: a fallback worth remembering when a stick does not show. The copies stay where they are (Paul: "No cleanup needed."). A file at the top of an EFI partition does not affect booting.

<!-- form:g9 -->

!html(calber-update-f15/form/g9.html)

<!-- /form:g9 -->

### C. After the flash

Paul set XMP Profile 1 and the boot order (ubuntu on the 2 TB drive first). After a check from Linux showed CSM was still on, he went back and set:
- CSM Support **Disabled**;
- Full Screen LOGO Show off;
- AC BACK;
- Network Stack (PXE) off;
- a settings profile saved as "F15".

<!-- form:s6 -->

!html(calber-update-f15/form/s6.html)

<!-- /form:s6 -->

Each claim in Section IV was then read from calber over SSH, without root, or from Paul's `sudo dmidecode`.

<!-- form:g10 -->

!html(calber-update-f15/form/g10.html)

<!-- /form:g10 -->

## IV. Results

<!-- form:map4 -->

!html(calber-update-f15/form/map4.html)

<!-- /form:map4 -->

| | F15a, before | F15, after | Read from |
| --- | --- | --- | --- |
| BIOS | F15a 11/28/2019 | **F15 11/13/2021** (built two weeks before Gigabyte posted it) | kernel `DMI:` line, `/sys/class/dmi/id` |
| Microcode inside the BIOS | 0xCA | 0xEA | dmidecode type 221; kernel "Updated early from" |
| Microcode running | 0x104 | 0x104 (Ubuntu's `intel-microcode`, loaded over the BIOS's) | `/proc/cpuinfo` |
| **Intel ME firmware** | 11.8.70.3626 | **11.8.81.3807** | `/sys/class/mei/mei0/fw_ver`; dmidecode type 221 |
| Memory | 3200 MT/s, triad 27,686 MB/s, 61.5 ns | 3200 MT/s, **triad 27,714 MB/s, 58.7 ns** | dmidecode; `ram-bench`'s programs |
| Boot entries | 10, among them old named entries (Windows, Qubes, debian, endeavouros, XCP-ng, Commodore) and, with CSM on, legacy entries for every disk | **2**: `ubuntu` (current, first) and the EX900's `UEFI OS` | `efibootmgr` |
| CSM | on (the legacy MP table in the kernel log) | **off** (no MP table) | kernel log |
| Firmware TPM | on | on (F15's default; fwupd lists it, 303.12.0.0) | ACPI TPM2 table; fwupd |
| Secure Boot | off | off, and in **Setup Mode with no keys**: no PK, KEK, db or dbx | `mokutil --sb-state`; efivars |
| Errors this boot | none of note | none (only the usual "SGX disabled" notice) | `journalctl -p err` |
| Hardware | | six SATA SSDs, both NVMe, network up, GPU at PCIe gen 3 ×16, no GPU errors | `lsblk`, `ip`, `nvidia-smi`, kernel log |

<!-- form:s7 -->

!html(calber-update-f15/form/s7.html)

<!-- /form:s7 -->

The flash wiped the boot list of its old entries, and turning CSM off removed the legacy ones: the two changes are separate. In dmidecode, the board's version string changed from `x.x` to `Default string`, so the PCB revision still has to be read off the board.

<!-- form:s8 -->

!html(calber-update-f15/form/s8.html)

<!-- /form:s8 -->

<!-- form:g11 -->

!html(calber-update-f15/form/g11.html)

<!-- /form:g11 -->

<!-- form:b3 -->

!html(calber-update-f15/form/b3.html)

<!-- /form:b3 -->

**Not measured yet:** how long a normal boot spends in firmware. The first boot after the flash read 2 min 40 s, and the one after the CSM change 8 min 4 s, each including Paul's time in setup. Before the power cut, with CSM off, it was 11.8 s. After the clear, with CSM on, 31.6 s.

<!-- form:g12 -->

!html(calber-update-f15/form/g12.html)

<!-- /form:g12 -->

## V. Nothing Left to Update

<!-- form:map5 -->

!html(calber-update-f15/form/map5.html)

<!-- /form:map5 -->

| What | Now | Updates |
| --- | --- | --- |
| BIOS | F15, Gigabyte's newest | none. Gigabyte does not publish to fwupd: future BIOSes come through Q-Flash |
| Intel ME | 11.8.81.3807 | none needed; it came with F15 |
| CPU microcode | 0x104 | `intel-microcode` is current |
| Kernel | 7.0.0-42 | current |
| Ubuntu packages | | none. Paul applied the one waiting (`libsqlite3-0` 2.8 → 2.9) at 11:36 |
| NVMe drives (EX900 R0802E0, EX950 42A0S63C), six SATA SSDs (SBFM61.2), TPM | | none: `fwupdmgr get-updates` and `sudo fwupdtool get-updates` both say so |
| UEFI dbx | none: Secure Boot has no keys | moot while Secure Boot is off |
| NVIDIA driver | 580.178.04 | held on purpose for the Pascal card |

<!-- form:s9 -->

!html(calber-update-f15/form/s9.html)

<!-- /form:s9 -->

`sudo fwupdtool get-updates` printed three warnings, all harmless:
- **The capsule plugin "failed to get screen size"** because the NVIDIA driver provides no `/dev/dri/card0`. It wants the size only to draw a picture during a capsule update.
- **`/dev/sdg`, "No medium found",** twice: the empty USB card reader.

<!-- form:g13 -->

!html(calber-update-f15/form/g13.html)

<!-- /form:g13 -->

<!-- form:b4 -->

!html(calber-update-f15/form/b4.html)

<!-- /form:b4 -->

**If Secure Boot is ever wanted:** install the factory default keys in the BIOS first. Then `sudo fwupdmgr refresh --force && sudo fwupdmgr update` brings the revocation list up to date.

<!-- form:g14 -->

!html(calber-update-f15/form/g14.html)

<!-- /form:g14 -->

**Routine checks, as admin:**

```
sudo fwupdmgr refresh --force
fwupdmgr get-updates
sudo apt update && sudo apt upgrade
```

`sudo fwupdmgr update` only when `get-updates` lists something.

<!-- form:s10 -->

!html(calber-update-f15/form/s10.html)

<!-- /form:s10 -->

## VI. CSM, and Why It Is Off

<!-- form:map6 -->

!html(calber-update-f15/form/map6.html)

<!-- /form:map6 -->

The Compatibility Support Module makes UEFI firmware act as an old PC BIOS. It is there for things made before UEFI:
- **video cards with only a legacy video BIOS** (roughly those from before 2012). With CSM off, such a card shows nothing until the operating system's driver loads;
- **disk and network controllers whose boot code is legacy only**;
- **old operating systems and DOS tools**, such as the `Efiflash.exe` in Gigabyte's own zip.

<!-- form:s11 -->

!html(calber-update-f15/form/s11.html)

<!-- /form:s11 -->

calber needs none of it. Ubuntu boots the UEFI way (`\EFI\UBUNTU\SHIMX64.EFI`). The 1080 Ti carries a UEFI graphics driver (GOP), as every GeForce 10-series card does. And CSM was off before the power cut, with nothing missing.

<!-- form:s12 -->

!html(calber-update-f15/form/s12.html)

<!-- /form:s12 -->

<!-- form:b5 -->

!html(calber-update-f15/form/b5.html)

<!-- /form:b5 -->

Leaving it on cost four things:
- **time**: 11.8 s of firmware before the cut against 31.6 s after the clear turned it on;
- **a boot list** padded with a legacy entry for every disk;
- **more startup code to stall in**, which is how the power cut's hang happened;
- **Secure Boot and Resizable BAR are blocked**, though calber uses neither.

<!-- form:g15 -->

!html(calber-update-f15/form/g15.html)

<!-- /form:g15 -->

Paul: "All right, you convinced me."

<!-- form:g16 -->

!html(calber-update-f15/form/g16.html)

<!-- /form:g16 -->

## VII. Discussion

<!-- form:map7 -->

!html(calber-update-f15/form/map7.html)

<!-- /form:map7 -->

1. **Read a vendor's list by its dates, and check which line a note belongs to.** Both of Gigabyte's habits, notes above versions and lettered betas that sort after their release, point the eye the wrong way. The safe readings are the date and the vendor's own remark that there is no way back.
2. **Take the file from the vendor's server and record its hash.** The page refused a script while the file server answered. The size and the date on the page confirm the file. The hash proves that the stick, the two EFI partitions and the download all held the same bytes.
3. **A BIOS flash is a reset of everything kept in NVRAM:** the settings (XMP included), the boot list, and here the Secure Boot keys too. The settings were set again by hand and saved as a profile, "F15". The boot list rebuilt itself from the drives. Nothing used the keys.
4. **The ME came inside the BIOS.** The third-party list's separate ME 12 file was, as far as I know, for Z390-class chips. Following it would have meant flashing the wrong ME for this chipset. Reading the version before and after (`/sys/class/mei`) settled that no separate update was needed.
5. **Q-Flash can read a FAT32 EFI partition** when it does not see a stick.

<!-- form:s13 -->

!html(calber-update-f15/form/s13.html)

<!-- /form:s13 -->

## VIII. What Is Left

<!-- form:map8 -->

!html(calber-update-f15/form/map8.html)

<!-- /form:map8 -->

- [ ] An unattended reboot (`sudo reboot`, calber is out of the queue), then `systemd-analyze`: the firmware time with CSM off on F15, expected near 12 s.
- [ ] Add calber back to the queue in Orrery. Its island resumes at generation 282,500. Then `tools/job-speed.py` after a day, for the memory report.
- [ ] Optional: the thermal log (`sh tools/thermal-log.sh calber install`), for the liquid loop's heat soak.

<!-- form:s14 -->

!html(calber-update-f15/form/s14.html)

<!-- /form:s14 -->

## IX. Limitations

<!-- form:map9 -->

!html(calber-update-f15/form/map9.html)

<!-- /form:map9 -->

- Why Q-Flash missed the stick the first time is unknown. It may have been the port or the timing.
- AC BACK, the logo and PXE cannot be read from Linux. That they are set is Paul's report.
- Gigabyte publishes one paragraph of notes for F15. What else changed inside it beyond the microcode and the ME is not known.
- The ME reading is a version number. Which advisories 11.8.81 closes is not checked here.

<!-- form:s15 -->

!html(calber-update-f15/form/s15.html)

<!-- /form:s15 -->

<!-- form:data -->

## Test Data and Simulations

Every claim in Section IV was read from calber over SSH as the ordinary user, or from Paul's sudo dmidecode, on 7 November: the BIOS from the kernel's DMI line and /sys/class/dmi/id; the microcode from dmidecode type 221, the kernel's early-load line and /proc/cpuinfo; the ME from /sys/class/mei/mei0/fw_ver; the memory with ram-bench's programs; the boot list with efibootmgr; CSM from the kernel log's MP table; Secure Boot with mokutil and the EFI variables; errors with journalctl; and updates with fwupdmgr get-updates as the user and fwupdtool get-updates as root. Every copy of the image was checked by SHA-256. The firmware time of an unattended boot on F15 was not measured: the two boots after the flash each include Paul's time in setup.

|  | F15a, before | F15, after |
|---|---|---|
| BIOS | F15a 11/28/2019 | F15 11/13/2021 |
| Microcode inside the BIOS | 0xCA | 0xEA |
| Microcode running | 0x104 | 0x104 |
| Intel ME firmware | 11.8.70.3626 | 11.8.81.3807 |
| Memory at 3200 MT/s | triad 27,686 MB/s, 61.5 ns | triad 27,714 MB/s, 58.7 ns |
| Boot entries | 10 | 2 |
| CSM | on | off |
| Firmware time at boot | 11.8 s with CSM off before the cut; 31.6 s with CSM on after the clear | not measured yet |

!html(calber-update-f15/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the boot entries in Section IV's table, ten before and two after; Fig. T2 is a replay of the memory's one-load latency there, 61.5 ns on F15a and 58.7 ns on F15, both at 3200 MT/s, with each one's triad in its note. The report runs no model. The only arithmetic in this form is in Pass 3: the zip's size in binary megabytes, 6,740,356 ÷ 1,048,576 ≈ 6.43, and CSM's cost in firmware time, 31.6 − 11.8 = 19.8 s.

<!-- /form:data -->

## References

[1] Gigabyte, "Z370 AORUS GAMING WIFI (Rev. 1.0), Support, BIOS" (F1 to F15). [Online]. Available: https://www.gigabyte.com/Motherboard/Z370-AORUS-GAMING-WIFI-rev-10/support#Support-Bios

[2] Gigabyte, F15 BIOS archive. [Online]. Available: https://download.gigabyte.com/FileList/BIOS/mb_bios_z370-aorus-gaming-wifi_f15.zip

[3] Station-Drivers, "Z370 AORUS GAMING WIFI" (a third-party copy of Gigabyte's list). [Online]. Available: https://www.station-drivers.com/index.php/en/bios-news/13-gigabyte-bios-drivers/234-intel-z370-serie-300/1975-z370-aorus-gaming-wifi
