# Shared Storage, Reconsidered: Ceph for the Recordings and Builds, rsync and sftp, and Why Nothing Needs Deciding Yet

*Paul Richeson · Lab Report — IEEE Format · 4 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `docs/storage-lab-report.md` (29 October: the survey of the fleet's 45 disks, the one way through for each job, the plan for a small Ceph); `tools/storage.py`, `tools/recordings.py`, `tools/growth.py`; orrery commit `3ab85d0` (the sftp test).

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(storage-options/form/seal.html)

**TL;DR.** Nothing needs deciding yet: recipes that drop proved recordings, pruned builds and a flag at 20 GB already answer the full disks, and at 18:28 on 4 November the whole fleet's training data was 33.7 GB, with no place over the limit. Ceph at three copies would need three NVMe the fleet does not have free, and a third node on 10 Gb.

**Question.** Would a Ceph mount holding the recordings and builds at three copies on NVMe, or rsync in place of sftp, solve the problem of disks filled by recordings and builds, or does nothing need deciding yet?

**Summary.** On the morning of 4 November calber held 114.5 GB of recordings and whitewolf 18.9 GB: the rules playing, recorded to train nets by imitation, beside old builds on every machine. Three changes that day answered it: a recording is dropped once a recipe proves it can be made again byte for byte (two runs worth 87.5 GB were dropped), builds are pruned when main moves (the first prune freed 45.3 GB), and any place over 20 GB raises a flag. At 18:28 the whole fleet's training data was 33.7 GB, with no place over the limit. sftp is sound: its one failing test, about one full run in five, was two tests naming their temporary folders by the clock, fixed with a counter (four full runs, 397 tests passed each). rsync is on the seven Linux machines that answered; the Mac has Apple's openrsync. Ceph wants three monitors, about 4 GB of memory for each storage daemon, and links of 10 Gb; no NVMe in the fleet is free, so three would be added, leaving about 0.85 TB usable at three copies from drives of 1 TB, or 1.7 TB from drives of 2 TB. Only boburner and whitewolf are cabled at 10 Gb: jaguaribe's card has no cable, and calber would hold every write to about 110 MB/s. The Mac can reach Ceph only as a client, through an SMB or NFS gateway. Keeping copies by how replaceable the data is would store the recordings and builds once, since a recipe remakes them exactly. Nothing is decided.

!html(storage-options/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this picture. On 7 November, *The Share and the Wire* shared calber's six SSDs, as mdadm RAID10 with ext4, over NFS and measured the share from the machines that use it: every 1 GbE client reached 117 MB/s, a sixteenth of the array's 1.9 GB/s; whitewolf and boburner carried 9,380 Mb/s between them on 10 GbE; and jaguaribe's 10 GbE card was still without a link. Section II's flag at 20 GB was raised again later: the queue folder was 40 GB on 19 November (*Winning Scalars*), and on 24 November the Mac's queue folder alone was 33.7 GB and macmini's ~/fleet 21.5 GB, with Paul to choose between a purge and higher limits (*The Screen That Moved by Itself*). docs/plan.md still lists, under Q6, cabling jaguaribe's ConnectX card at 10 Gb and Ceph with cephadm on the Ubuntu nodes, once three NVMe are added, as open.

<!-- /form:update -->

**Abstract.** On the evening of 4 November Paul asked four questions in a row: whether rsync would do better than sftp, whether there is another way than sftp, whether a Ceph mount between the servers could hold the largest data, with the recordings and builds in CephFS at three copies on NVMe, and whether that would solve the problem at all. This report sets out what was found and the options; **nothing is decided**. The problem that started it, disks filled by recordings and builds, is already answered: recordings are dropped once a recipe proves they can be made again, builds are pruned when main moves, and a flag is raised when any place passes 20 GB. At 18:28 on 4 November the whole fleet's training data was 33.7 GB, with no place over the limit. sftp is sound; its one failing test was a fault in the test, fixed. rsync is on every fleet machine but the Mac, which has Apple's openrsync. *[Correction, 7 December 2026: Table II shows rsync on seven fleet machines, the four Alpine and the three Ubuntu, and openrsync on the Mac; macmini did not answer, so its rsync was not checked.]* Ceph would hold the recordings and builds with three copies, but no NVMe in the fleet is free (every one holds a system or someone's data), three drives would have to be added, and the third node would either need a cable or slow every write to 1 Gb. Ceph runs on Linux only; the Mac would reach it through a gateway, and cannot usefully be part of the cluster. A replication plan that keeps copies by how replaceable the data is would store the recordings and builds once, since a recipe remakes them exactly. The report ends with what would bring the question back.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our computers record games being played, to teach a small computer brain how to play, and they keep old copies of the game as well. One day the recordings filled one computer's disk, like a toy box so full the lid will not shut. Paul wondered about one big shared box that keeps three copies of everything, in case one copy breaks. But these toys can be made again: each recording has a recipe, and the same recipe makes the very same recording. So the computers keep the recipe, check it once, and throw the recording away, and they tidy up old games when a new one comes. Now every box has room, and nothing needs to be bought or built yet. (Figs. P1 and P2.)

!html(storage-options/form/pass1.html)

**For everyone.** On the morning of 4 November one machine, calber, held 114.5 GB of recordings, the rules playing, recorded to train nets by imitation, and old builds of the game lay on every machine. Three changes that day answered it: a recording is dropped once its recipe, the build and the seeds, is proved by making one shard again and finding it equal byte for byte; builds are pruned when main moves; and any place over 20 GB raises a flag. That evening the fleet's training data was 33.7 GB in all. Paul then asked about rsync, about another way than sftp, about a Ceph mount holding the recordings and builds at three copies on NVMe, and whether that would solve the problem. sftp is sound, and rsync is there for large copies. Ceph would work, but no NVMe is free and only two machines are cabled at 10 Gb, so the report lists the options and decides nothing. (Figs. P3 and P4.)

!html(storage-options/form/pass2.html)

**For the engineer.** A recording's recipe keeps the build, the seeds and hᵢ, the SHA-256 of each shard i; one shard is made again, and the shards are deleted only if r = hᵢ, where r is the new shard's SHA-256. Ceph would keep n = 3 copies, and every write would wait for all three, so w ≤ L, where w is the write rate and L the slowest of the three nodes' links: about 110 MB/s with calber's 1 Gb as the third. Usable space is U = f × N × C ÷ n, where N is the number of drives, C each drive's size and f = 0.85 the full ratio: three 1 TB NVMe give about 0.85 TB. Erasure coding with k data and m parity chunks keeps E = k ÷ (k + m) of raw space: 4 + 2 keeps 67% and survives two failures, but needs k + m = 6 machines with Ceph drives. (Figs. P5 and P6.)

!html(storage-options/form/pass3.html)

<!-- /form:passes -->

## I. The question

<!-- form:map1 -->

!html(storage-options/form/map1.html)

<!-- /form:map1 -->

Paul's words, in the order they came:

> How about rsync?

<!-- form:g1 -->

!html(storage-options/form/g1.html)

<!-- /form:g1 -->

> Is there any other sftp solution? I have given up on rsync; sorry, I thought it was a good idea.

<!-- form:g2 -->

!html(storage-options/form/g2.html)

<!-- /form:g2 -->

> What I had in mind was a Ceph mount between the servers for the largest size. Can we consider the Ceph mount, part of the fleet? What can the Mac do with the Ceph mount? Can it even be part of the server, for the right size? Is there a better replication strategy?

<!-- form:g3 -->

!html(storage-options/form/g3.html)

<!-- /form:g3 -->

> The recordings and builds, on CephFS x3. Prefer NVMe.

<!-- form:g4 -->

!html(storage-options/form/g4.html)

<!-- /form:g4 -->

> Would this solve our problem? Seems like sftp is fine. What can you do to delay?

<!-- form:g5 -->

!html(storage-options/form/g5.html)

<!-- /form:g5 -->

> Talk about these suggestions. Lab report. Nothing decided yet.

<!-- form:s1 -->

!html(storage-options/form/s1.html)

<!-- /form:s1 -->

## II. What the problem was, and what already answers it

<!-- form:map2 -->

!html(storage-options/form/map2.html)

<!-- /form:map2 -->

On the morning of 4 November one machine, calber, held 114.5 GB of recordings and another, whitewolf, 18.9 GB: the rules recorded playing, a few hundred bytes a decision, for training nets by imitation. Old builds of the game lay beside them on every machine. Three changes the same day answered it:

- **Recordings are dropped once a recipe is proved.** A recording is a function of the program that made it and the seeds it played, so orrery keeps the build, the seeds and the SHA-256 of every shard, makes one shard of each build again, and deletes the shards only when the copy is equal byte for byte. A sweep every six hours does the same for new runs; a run marked *keep* stays. Calber went from 114.5 GB to 6.5 GB; two runs worth 87.5 GB were dropped.
- **Builds are pruned when main moves,** except those a recipe still needs. The first prune freed 45.3 GB.
- **Sizes are measured,** and a place over 20 GB raises a flag (Results, Growth; Settings, Long run).

<!-- form:s2 -->

!html(storage-options/form/s2.html)

<!-- /form:s2 -->

<!-- form:g6 -->

!html(storage-options/form/g6.html)

<!-- /form:g6 -->

<!-- form:b1 -->

!html(storage-options/form/b1.html)

<!-- /form:b1 -->

*Table I. Measured on 4 November at 18:28 (Results, Growth): every place under the 20 GB limit, no warnings.*

| Machine | Where | Size | Most of it |
|---|---|---|---|
| mac | the queue | 12.9 GB | game logs of the reads: first reads 4.7, read-ons 3.5 |
| mac | treadcore build/ | 4.5 GB | the census and gauntlet builds |
| mac | the Mac's lane | 0.7 GB | its job outputs |
| macmini | ~/fleet | 3.4 GB | job outputs 2.6 |
| saskatchewan | ~/fleet | 3.1 GB | job outputs 2.8 |
| calber | ~/fleet | 2.6 GB | job outputs 1.5 |
| boburner | ~/fleet | 2.4 GB | job outputs 1.9 |
| whitewolf | ~/fleet | 1.4 GB | job outputs 0.9 |
| jaguaribe | ~/fleet | 1.3 GB | job outputs 0.9 |
| columbia | ~/fleet | 1.1 GB | job outputs 0.8 |
| bosporus | ~/fleet | 0.4 GB | job outputs 0.2 |
| **all** | | **33.7 GB** | |

## III. Moving files: sftp, scp, rsync, and the rest

<!-- form:map3 -->

!html(storage-options/form/map3.html)

<!-- /form:map3 -->

orrery's Files pane speaks SFTP itself, over SSH, with nothing installed on either end. Its one failing test (*a directory lists with sizes and kinds and no dot entries*, about one full run in five) was a fault in the test: two tests on threads of one process named their temporary folders by the clock, a Mac's clock moves a microsecond at a time, and two tests handed the same folder listed each other's files. A counter in the name fixed it (`3ab85d0`; four full runs, 397 tests passed each). SFTP itself was never at fault.

<!-- form:s3 -->

!html(storage-options/form/s3.html)

<!-- /form:s3 -->

<!-- form:b2 -->

!html(storage-options/form/b2.html)

<!-- /form:b2 -->

*Table II. rsync on the fleet, 4 November.*

| Machine | rsync |
|---|---|
| saskatchewan, columbia, jaguaribe, bosporus (Alpine) | 3.5.0, protocol 3 |
| calber, boburner, whitewolf (Ubuntu) | 3.2.7, protocol 3 |
| the Mac | openrsync, protocol 29 (Apple's, a subset of the options) |
| macmini | did not answer |

*Table III. The ways to move a file, and what each is for.*

| Way | Good for | Cost |
|---|---|---|
| **SFTP** (orrery's own) | browsing: list, open, save one file in the Files pane | none; built |
| **scp** (in use) | a file or a few | none; on every machine |
| **rsync** | large copies: resumes a broken transfer, sends only what changed, compresses text | on the fleet; the Mac's openrsync takes only the common options (`-a --partial -z`), or Homebrew's rsync |
| **tar over SSH** | a whole folder of many small files, as one stream | none; Alpine's and macOS's tar both do it |
| **NFS share** (orrery's Storage view) | a folder every machine sees, so nothing is copied | built; the Storage view stages it |
| **SSHFS** | a remote folder mounted on the Mac | macFUSE, a kernel extension on the Mac |

The connections are shared (SSH ControlMaster for the fleet hosts since 4 November), so each copy reuses an open connection. Nothing in this section is slow enough today to change.

<!-- form:g7 -->

!html(storage-options/form/g7.html)

<!-- /form:g7 -->

## IV. Ceph for the recordings and builds, three copies on NVMe

<!-- form:map4 -->

!html(storage-options/form/map4.html)

<!-- /form:map4 -->

**What Ceph needs** [1], [2]: three monitors at least, an odd number, for a quorum; about 4 GB of memory for each storage daemon (OSD), and 1 to 2 GB for each monitor and manager; whole devices for the OSDs; and links of 10 Gb between the nodes, since every write waits for all three copies. Its deployment tool, cephadm, wants systemd and containers [3], so it runs on the Ubuntu machines; on Alpine, Ceph's packages exist but the setup is by hand, a procedure the Alpine wiki marks as work in progress [4].

<!-- form:s4 -->

!html(storage-options/form/s4.html)

<!-- /form:s4 -->

<!-- form:b3 -->

!html(storage-options/form/b3.html)

<!-- /form:b3 -->

**No NVMe in the fleet is free.** The survey of 4 November (Machines, Storage; as the user, nothing changed):

<!-- form:g8 -->

!html(storage-options/form/g8.html)

<!-- /form:g8 -->

*Table IV. Every NVMe in the fleet.*

| Machine | NVMe | Use now |
|---|---|---|
| boburner | Crucial P3, 4 TB | the system |
| whitewolf | Samsung 950 PRO, 256 GB | the system |
| calber | HP EX950, 2 TB | the system |
| calber | HP EX900, 1 TB | encrypted (LUKS): someone's data |
| saskatchewan | Samsung 980 PRO, 2 TB | the system |
| saskatchewan | Samsung 980 PRO 1 TB; Crucial P3 4 TB | mounted as data volumes |
| columbia | FORESEE, 512 GB | the system |

So the plan of 29 October stands: three NVMe would be added, one a node.

<!-- form:g9 -->

!html(storage-options/form/g9.html)

<!-- /form:g9 -->

*Table V. What three copies leave, with the 85% full ratio kept free.*

| Drives | Raw | Usable |
|---|---|---|
| 3 × 1 TB | 3 TB | about 0.85 TB |
| 3 × 2 TB | 6 TB | about 1.7 TB |

Against Table I's 33.7 GB, 1 TB drives are ample while recordings are dropped; 2 TB would hold recordings kept instead.

<!-- form:g10 -->

!html(storage-options/form/g10.html)

<!-- /form:g10 -->

<!-- form:b4 -->

!html(storage-options/form/b4.html)

<!-- /form:b4 -->

*Table VI. Where the three would go.*

| Node | Link | Memory | Notes |
|---|---|---|---|
| boburner | 10 Gb | 31 GB | Ubuntu, cephadm |
| whitewolf | 10 Gb (its fast port is .195) | 63 GB | Ubuntu, cephadm |
| jaguaribe | 10 Gb card, **not cabled** | 47 GB | Alpine: Ceph by hand |
| calber | 1 Gb | 63 GB | Ubuntu, cephadm; every write held to about 110 MB/s |

**One gain beyond space.** With builds on storage every machine sees, the fleet could build each treadcore commit once for each system (an Alpine build and an Ubuntu build differ) and share it. Today each machine builds its own.

<!-- form:s5 -->

!html(storage-options/form/s5.html)

<!-- /form:s5 -->

## V. The Mac and Ceph

<!-- form:map5 -->

!html(storage-options/form/map5.html)

<!-- /form:map5 -->

**A client, through a gateway.** macOS has no supported CephFS client. A Ceph node can serve the file system over SMB (Samba) or NFS (Ceph's own NFS service, NFS-Ganesha), and the Mac mounts that, in the Finder or with `mount`.

<!-- form:s6 -->

!html(storage-options/form/s6.html)

<!-- /form:s6 -->

**Not a server.** Ceph's daemons do not run on macOS, only in a Linux virtual machine. An OSD in a VM on the Mac would share its 16 GB of memory and its one SSD, sit on 1 Gb, and set off a recovery across the cluster each time the Mac restarts for an update. The Mac does better as the coordinator, its own data backed up to wherever the fleet keeps copies.

<!-- form:s7 -->

!html(storage-options/form/s7.html)

<!-- /form:s7 -->

## VI. Replication: copies by how replaceable the data is

<!-- form:map6 -->

!html(storage-options/form/map6.html)

<!-- /form:map6 -->

Three copies of everything spends the most space on what matters least. The data falls into three kinds.

*Table VII. Copies by kind.*

| Kind | What | Where it could live | Copies |
|---|---|---|---|
| small and irreplaceable | the queue's archive, the films, the nets' vault, configuration | CephFS at three copies, or ZFS with snapshots | 3, and git for the code |
| large and reproducible | recordings (each with its proved recipe), builds, traces | one large pool | 1: a recipe remakes them exactly |
| large and irreplaceable | media and datasets on boburner's Hexamir | ZFS RAID-Z2, shared over NFS | 2: a nightly snapshot copied to the Asustor |

<!-- form:s8 -->

!html(storage-options/form/s8.html)

<!-- /form:s8 -->

The recordings and builds Paul named are the second kind. Three copies would protect bytes a recipe can already remake; one copy and the recipe is the cheaper protection.

<!-- form:g11 -->

!html(storage-options/form/g11.html)

<!-- /form:g11 -->

<!-- form:b5 -->

!html(storage-options/form/b5.html)

<!-- /form:b5 -->

**Erasure coding** keeps parity in place of whole copies: a pool of 4 data and 2 parity chunks keeps 67% of its raw space and survives two failures [5]. A CephFS data pool can be erasure-coded (its metadata pool stays replicated) [6]. To survive a whole machine lost, each chunk must sit on its own machine: six machines with Ceph drives for 4+2, where the fleet has three on 10 Gb. *[Correction, 7 December 2026: Table VI has two machines cabled at 10 Gb, boburner and whitewolf, and a third, jaguaribe, with a 10 Gb card not cabled; Section VIII says cabling it makes a third 10 Gb machine. The three counts jaguaribe's card: two are on 10 Gb today.]*

<!-- form:g12 -->

!html(storage-options/form/g12.html)

<!-- /form:g12 -->

**The Supermicro as the large pool.** The X8DT3-LN4F that came back on 3 November has 48 GB of memory, 24 threads and a drive cage behind an add-in LSI card. ZFS in RAID-Z2 on its cage, shared over NFS, would be the large pool of Table VII without Ceph. Its links are four 1 Gb ports, which can be bonded.

<!-- form:s9 -->

!html(storage-options/form/s9.html)

<!-- /form:s9 -->

## VII. What would bring the question back

<!-- form:map7 -->

!html(storage-options/form/map7.html)

<!-- /form:map7 -->

None of these holds today. Any one would:

1. Recordings are to be **kept** long-term instead of dropped once their recipe is proved.
2. The shared data passes **a few hundred GB**, or a place keeps raising the 20 GB flag after a sweep and a prune.
3. **Three Ubuntu nodes have 10 Gb,** so Ceph would run at its speed.
4. A machine's loss would cost **data with no copy and no recipe.**

<!-- form:s10 -->

!html(storage-options/form/s10.html)

<!-- /form:s10 -->

## VIII. Discussion

<!-- form:map8 -->

!html(storage-options/form/map8.html)

<!-- /form:map8 -->

*Table VIII. The options, side by side; none chosen.*

| Option | It costs | It gains | Today |
|---|---|---|---|
| Keep what is built (recipes, sweeps, prunes, the 20 GB flag) | nothing | the space problem stays answered | in place |
| rsync for the large copies | a fallback to scp where it is absent | resumable, change-only copies | not needed at 33.7 GB |
| CephFS ×3 on NVMe for recordings and builds | three NVMe, a cable or a slow third node, about 4 GB of memory a node, a cluster to keep | three copies; builds shared once a system | not needed; no free NVMe |
| ZFS RAID-Z2 on the Supermicro, over NFS | the cage's drives, an HBA in IT mode | one large pool, two failures survived | possible once the cage's drives are counted |
| Copies by kind (Table VII) | a rule written down | the most protection for the space | a matter of policy |

<!-- form:s11 -->

!html(storage-options/form/s11.html)

<!-- /form:s11 -->

**One step costs nothing whichever way this goes:** cabling jaguaribe's 10 Gb port makes a third 10 Gb machine, which NFS uses today and Ceph would need tomorrow.

<!-- form:s12 -->

!html(storage-options/form/s12.html)

<!-- /form:s12 -->

<!-- form:b6 -->

!html(storage-options/form/b6.html)

<!-- /form:b6 -->

**What this report does not do.** It formats no disk, buys nothing, and changes no setting. It records the options and the evidence so that the choice, when it comes, starts from here.

<!-- form:g13 -->

!html(storage-options/form/g13.html)

<!-- /form:g13 -->

<!-- form:data -->

## Test Data and Simulations

What was measured: the size of every place the fleet keeps its training data, read on 4 November at 18:28 from Results, Growth (Table I); which rsync each fleet machine has, on 4 November (Table II); and every NVMe in the fleet with its use, from the Machines, Storage survey, read as the user with nothing changed (Table IV). The sftp fix was tested by four full runs of the test suite, 397 tests passing each time. Ceph's needs come from its documentation, and the space three copies leave (Table V) is arithmetic on the drive sizes.

| Measure | Value | Where |
|---|---|---|
| calber's recordings, morning of 4 November | 114.5 GB | Section II |
| whitewolf's recordings, the same morning | 18.9 GB | Section II |
| Two runs dropped with proved recipes | 87.5 GB | Section II |
| The first build prune | 45.3 GB freed | Section II |
| The fleet's training data, 18:28 | 33.7 GB, no place over 20 GB | Table I |
| The sftp test after the fix | four full runs, 397 tests passed each | Section III |
| Usable at three copies, 3 × 1 TB and 3 × 2 TB | about 0.85 TB and 1.7 TB | Table V |
| Erasure coding, 4 + 2 | 67% of raw space, two failures survived | Section VI |

!html(storage-options/form/data.html)

Fig. T1 is a replay of the measured numbers in Table I: the eight largest places, with the flag at 20 GB drawn across. Fig. T2 is computed, not measured: the usable space of Table V from U = f × N × C ÷ n, with N = 3 drives of C = 1 TB or 2 TB, n = 3 copies and f = 0.85, which leaves about 0.85 TB of 3 TB raw and 1.7 TB of 6 TB. No other run was made: the report measures sizes and versions, and its Ceph figures are arithmetic and documentation.

<!-- /form:data -->

## References

[1] Ceph Documentation, "Hardware recommendations." https://docs.ceph.com/en/latest/start/hardware-recommendations/

[2] Ceph Documentation, "Monitor config reference" (monitors, quorum). https://docs.ceph.com/en/latest/rados/configuration/mon-config-ref/

[3] Ceph Documentation, "cephadm." https://docs.ceph.com/en/latest/cephadm/

[4] Alpine Linux Wiki, "CEPH" (work in progress). https://wiki.alpinelinux.org/wiki/CEPH

[5] Ceph Documentation, "Erasure code." https://docs.ceph.com/en/latest/rados/operations/erasure-code/

[6] Ceph Documentation, "Create a Ceph file system" (erasure-coded data pools). https://docs.ceph.com/en/latest/cephfs/createfs/
