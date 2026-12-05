# Alpine CUDA Mode: an RTX 4060 Ti under Copal's Alpine, NVIDIA's Open Module Compiled on the Machine, CUDA 12.9 in a glibc Sandbox

*Paul Richeson (@Micro) · Lab Report — IEEE Format · 4 December 2026 · second edition (the first install)*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery.

Companions: `tools/alpine-cuda.sh`, the script this report records. `tools/machines.py` and `src/machines.rs` (the Machines screen's three Alpine CUDA recipes) and `tools/fleet-queue.py` (a host's `wrap`). `docs/cuda-node-lab-report.md` (the Ubuntu way, for the Pascal cards) and `docs/cuda-hybrid-lab-report.md` (one crucible source, CUDA 12 and 13) come before this one. Every command run as root also writes to `/var/log/alpine-cuda.log` on the machine.

---

## Abstract

saskatchewan has the fleet's fourth NVIDIA card: an RTX 4060 Ti 16 GB (AD106, Ada, compute 8.9). It had no driver, because the machine runs Copal, which is Alpine Linux, and NVIDIA's user-space driver is built for glibc while Alpine is musl. The fleet's other three cards are Pascal cards on Ubuntu 24.04. Paul asked for an honest effort to compile what is needed on Alpine, with Ubuntu as the fallback:

> "add this to orrery. an install upgrade to cuda script. and all the steps we use to deploy it. orrery whould have a fleet mangement screen where we can install the things to make this cuda. i just logged in, and am watching saskatchewan. tell me the commands. create a lab report about upgrading alpine with 4060 ti. Commands shown, summary of output snippts."

> "its ok. but provide a clear warning that the video display will be text only when Alpline Cuda mode manual compiles is on. you do have my permission to use glibc or any nice to have for rendering and desktop environments. We want a minimal setup, would similear to that on Ubuntu with Cuda. But this will be newer, and different, but we want to have a fleet orchestrated Orrery Process. Please document this. write lab reports. And Impliment all coding to change RTX 4060 TI on saskatchewan. Although if we fail, we might go to ubuntu, for now we make an honest effoect of compiling the needed items and enablilng the software to allow us to compile nvidia."

The approach splits the work in two. The kernel's half is NVIDIA's open kernel module [1], packaged by Alpine as `nvidia-src` in edge's testing repository [2]. It is compiled on the machine by akms [3] with Alpine's own gcc 15.2, for Alpine's linux-lts. The user's half is everything glibc: libcuda, nvidia-smi and nvcc. It lives in a sandbox at `/opt/cuda-root`, made from Ubuntu 24.04.5's base image [5] with CUDA 12.9 from NVIDIA's repository [6] and the driver's libraries from NVIDIA's own package [7]. bubblewrap [4] runs a command there, as the user who runs it, with the machine's `/home`, `/tmp` and `/dev` bound in.

**While the mode is on, saskatchewan's screen is text only** (Section IV). Everything else keeps working: ssh, the queue's lanes and the services.

By the time of writing, the module is built, 595.45.04 for 6.18.66-0-lts. It came after two failures that this report explains: a masked package, and a build aimed at the wrong kernel. The script that does the rest is written and staged on the machine. It is also a recipe on Orrery's Machines screen, with the warning shown before Apply. Its read-only check found the card, the kernel, the headers and the built module, and named what is missing: the firmware, the sandbox and the wrapper. Section IX lists what has not run yet: the boot into CUDA mode, the test, a census against the Pascal cards, and the queue lane, which is Paul's to add.

**The first install (second edition).** Paul ran the install at 18:55. The kernel's half finished: NVIDIA's 420 MB package was downloaded and its sha256 checked, the archive was unpacked (110 files), and the GSP firmware was put in place. The user's half stopped at its first `apt-get update`, with every Ubuntu repository reported as "not signed". The cause was not missing certificates. It was the sandbox's `/tmp`. bubblewrap makes a fresh `/tmp` that only root can write to, while apt checks each repository's signature as its own user, `_apt`, through a temporary file in `/tmp`. One flag fixes it, proved on the machine's own bubblewrap (Step 5). A second run picks up where the first stopped.

## I. Why a Fourth Card, and Why Alpine First

The fleet trains crucible on three Pascal cards: calber's 1080 Ti, whitewolf's 1080 and boburner's 1070 Ti. All three are sm_61, on Ubuntu 24.04 with CUDA 12.9 and NVIDIA's 580 driver, which is the last series that serves Pascal. saskatchewan's 4060 Ti is a generation the open modules serve. With 16 GB, it has more memory than any of the three.

Ubuntu was the known road: `tools/cuda-node.sh` already names 26.04 and the 595 branch for a Turing-or-later card. It would mean reinstalling a machine that is a working Copal desktop and a fleet CPU node: 24 threads that run the queue's censuses. The Alpine road keeps the machine as it is and adds CUDA beside it. If it fails, nothing is lost but the attempt. `alpine-cuda.sh revert --all` takes it all away, and Ubuntu is still there to install.

## II. The Machine

Read on 4 December over ssh, as the user (`alpine-cuda.sh check` and orrery's probe):

| | |
| --- | --- |
| System | Alpine Linux 3.24.4 (Copal), x86_64; edge's testing repository tagged `@testing` |
| Processor | 13th Gen Intel Core i7-13700F, 24 threads; 63 GB memory |
| Card | `0000:01:00.0`, PCI id 10de:2805: NVIDIA AD106 [GeForce RTX 4060 Ti 16GB]. Ada, so the open modules serve it (they start at Turing, 0x1e00) |
| Kernel | linux-lts 6.18.66-0-lts since the boot at 15:28:29; headers there (`linux-lts-dev`) |
| Compiler | gcc (Alpine 15.2.0) |
| Display before | nouveau, with Hyprland and Xwayland on it; Copal starts the desktop on tty1 at login when `/etc/copal/autostart-desktop` exists |
| Firmware framebuffer | the kernel has `CONFIG_DRM_SIMPLEDRM=y`, `CONFIG_SYSFB_SIMPLEFB=y` and `CONFIG_FB_EFI=y`: the console has somewhere to go when nouveau does not load |
| Initramfs | `features="ata base ide scsi usb virtio ext4 nvme"`, no `kms`: nouveau is not loaded before the root file system, so a modprobe.d block is enough |
| bubblewrap | 0.12.0, not setuid; unprivileged user namespaces work (`bwrap --ro-bind / / --dev /dev --proc /proc true` succeeded as the user) |

## III. The Design: Two Halves

!html(alpine-cuda/d-001.html)

The split follows what each half needs. Diagram 1 shows it.

**The kernel's half has no glibc in it.** NVIDIA's open kernel modules are GPL/MIT C compiled against the kernel's headers. Alpine's `nvidia-src` ships the source, and akms builds it the way DKMS would, inside its own bubblewrap sandbox as an unprivileged user. Beside the module goes **GSP firmware**. The open module starts the card by loading `gsp_ga10x.bin` from `/lib/firmware/nvidia/VERSION/` [1]. Alpine's `linux-firmware-nvidia` carries nouveau's firmware (`ad106/` and the rest) but not the proprietary-driver GSP image for 595.45.04, which only NVIDIA's `.run` contains. The script cuts that out of the `.run` (sha256 checked). The module makes no device files itself, because on glibc systems a setuid helper does that. A small boot service makes them with `mknod`: `nvidiactl` is 195,255, `nvidia0` is 195,0, and `nvidia-uvm` takes the major `/proc/devices` gives it.

**The user's half is all glibc.** libcuda talks to the module through ioctls on those device files, and nvcc and its host compiler are ordinary Linux programs. Rather than port them, they run in a distribution they were built for. Ubuntu 24.04.5's base image (sha256 pinned from cdimage's SHA256SUMS) becomes `/opt/cuda-root`. In it, apt installs `g++`, `make` and two packages by name from NVIDIA's repository, `cuda-nvcc-12-9` and `cuda-cudart-dev-12-9`. The repository is reached by its keyring package, with the same sha256 pin as `cuda-node.sh`. **CUDA 12.9, not 13**, because that is what the three Pascal cards compile crucible with. The same toolkit on all four cards keeps one source compiling one way, and a census can then compare an Ada answer with a Pascal one.

**The halves must agree in one place, and exactly.** libcuda must be the version of the module loaded. A 595.45.04 module with any other libcuda refuses with "Driver/library version mismatch". The script therefore keeps each version's libraries in their own folder, `/opt/cuda-root/opt/nvidia/VERSION/`, and `cuda-run` picks the folder that matches `/sys/module/nvidia/version`. An upgraded driver waiting for its boot then breaks nothing: the old folder serves until the new module loads.

**`cuda-run COMMAND`** is a short shell script. It runs `bwrap` with the sandbox read-only as `/`. It binds in the machine's `/home`, `/tmp`, `/mnt`, `/var/tmp`, `/dev`, `/proc` and `/sys`, plus its `resolv.conf`, `hosts`, `passwd` and `group`. It sets `PATH` and `LD_LIBRARY_PATH` to the toolkit and the driver folder, and uses `--die-with-parent`. It makes no new session and no PID namespace, so the queue's process-group kill still reaches every process in a job. A `nvidia-smi` on the machine's own PATH calls it, so orrery's probe, copal-tm and the login banner read the card as they do on Ubuntu.

## IV. The Warning: a Text-Only Screen

Paul asked for it to be clear, so it is printed by the script, written into the modprobe file, shown in red on the Machines screen and in the confirmation (Figs. 1 and 2), and here:

```
  +-----------------------------------------------------------------------------+
  |  WARNING: ALPINE CUDA MODE MAKES THIS MACHINE'S SCREEN TEXT ONLY.            |
  |                                                                             |
  |  From the next boot nouveau is blocked and NVIDIA's own module drives the   |
  |  card. NVIDIA's graphics libraries are glibc programs and Alpine is musl:   |
  |  no desktop (Hyprland, X) can use the card. The screen shows the kernel's   |
  |  text console, and Copal's desktop autostart is set aside, so tty1 is a     |
  |  plain login. ssh, the queue's lanes and every service keep working.        |
  |                                                                             |
  |  To have the desktop back:  sudo sh alpine-cuda.sh revert   and boot.       |
  +-----------------------------------------------------------------------------+
```

The reason is the same split as Section III, now on the graphics side. A Wayland compositor needs the card's GBM and EGL libraries, and NVIDIA's are glibc libraries loaded into the compositor's own process. A compositor sandboxed beside them was considered and not built: Paul's permission covers it, but the fleet asks saskatchewan for computation, not pictures. The console stays on the framebuffer the firmware set up (`simpledrm`), and `nvidia-drm` is not loaded. `/etc/alpine-cuda.conf` has a second choice, `CONSOLE=nvidia`. It loads `nvidia-drm modeset=1 fbdev=1`, which gives a text console at the card's full resolution and is still text only. Copal's autostart is moved to `/etc/copal/autostart-desktop.before-cuda`, so a login on tty1 is a shell, not a desktop failing to start. `revert` puts it back.

## V. The Steps, the Commands and What They Said

**Step 1, the package is masked.** Paul ran:

```
$ sudo apk add linux-lts-dev nvidia-src
ERROR: unable to select packages:
  nvidia-src-595.45.04-r0:
    masked in: @testing
    satisfies: world[nvidia-src]
```

saskatchewan's `/etc/apk/repositories` has edge's testing repository with a tag (`@testing http://dl-cdn.alpinelinux.org/alpine/edge/testing`). apk takes a package from a tagged repository only when it is asked for with the tag. That keeps the rest of the system on 3.24's stable packages, which is how it should be.

**Step 2, the module built for the wrong kernel.**

```
$ sudo apk add linux-lts-dev nvidia-src@testing
...   (linux-lts 6.18.65 -> 6.18.66, linux-lts-dev 6.18.66, akms 0.3.0, nvidia-src 595.45.04)
akms: building nvidia/595.45.04-r0 for 6.18.66-0-lts
... /lib/modules/6.18.65-0-lts/build: No such file or directory
akms: ERROR: Failed to build module nvidia/595.45.04-r0 for 6.18.66-0-lts
...   (the same again from the second trigger)
OK: 17.0 GiB in 2967 packages
```

The packages went in. Asking for `linux-lts-dev` upgraded the kernel to 6.18.66 too, because the headers must match the kernel package. akms then built for the kernel just installed, as it is meant to: its `current_installed_kernel` reads `/usr/share/kernel/lts/kernel.release`, not `uname -r`. It passed `kernel_srcdir=/usr/src/linux-headers-6.18.66-0-lts` to the build. **The build did not use it.** Alpine's `AKMBUILD` for nvidia-src has `build() { make modules $MAKEFLAGS }` and no `SYSSRC`. NVIDIA's makefile, given no `SYSSRC`, finds the kernel by `uname -r`, and that was still 6.18.65, whose headers were not there. So the failure is in packaging, not in the source or the compiler. Passing `SYSSRC="$kernel_srcdir"` in the AKMBUILD would fix it. Two ways around it work today: build after the boot, when `uname -r` is the new kernel, or have a boot service build when the running kernel has no module. The script does both.

**Step 3, the boot and the build.** saskatchewan booted at 15:28:29 into 6.18.66. Then:

```
$ uname -r
6.18.66-0-lts
$ sudo akms install all
$ sudo akms status
6.18.66-0-lts   nvidia  595.45.04-r0    installed
$ modinfo -k 6.18.66-0-lts -F version nvidia
595.45.04
```

The five modules were written at 15:31:55, three and a half minutes after the boot, login included: `nvidia.ko.gz` (15.4 MB), `nvidia-uvm.ko.gz` (16.0 MB), `nvidia-drm`, `nvidia-modeset` and `nvidia-peermem`. They are in `/lib/modules/6.18.66-0-lts/kernel/extra/akms/`. nouveau still drove the screen, with 26 users of it, so nothing had changed for the desktop.

**Step 4, the script's check.** `tools/alpine-cuda.sh` was copied to `~/orrery-recipes/` on the machine, which is what the Machines screen's Apply does, and run as the user:

```
$ sh alpine-cuda.sh check
==> alpine-cuda.sh check, 2026-12-05T00:02:27Z, on saskatchewan
    system      Alpine Linux v3.24 (3.24.4), x86_64
    card        0000:01:00.0 10de:2805 (Ada) NVIDIA Corporation AD106 [GeForce RTX 4060 Ti 16GB] (rev a1)
    kernel      6.18.66-0-lts, headers there
    source      nvidia-src 595.45.04
    module      built for 6.18.66-0-lts: 595.45.04; loaded: no (nouveau is)
    firmware    /lib/firmware/nvidia/595.45.04: missing
    sandbox     /opt/cuda-root: missing
    user space
    cuda-run    missing
    CUDA mode   off: nouveau drives the screen
    boot        no alpine-cuda service
```

Everything the kernel's half needs is there except the firmware, and none of the user's half exists yet. This is the state Step 5 starts from.

**Step 5, the first install: the kernel's half done, apt stopped.** Paul ran it at 18:55 (02:55 UTC):

```
$ cd ~/orrery-recipes
$ sudo sh alpine-cuda.sh
doas (user@saskatchewan) password:
==> The kernel's half: NVIDIA's open module, built for 6.18.66-0-lts
    $ apk add linux-lts-dev akms nvidia-src@testing
OK: 17.0 GiB in 2967 packages
    nvidia 595.45.04 is built for 6.18.66-0-lts
    downloading NVIDIA's driver package, about 420 MB
    NVIDIA-Linux-x86_64-595.45.04.run: sha256 cd496549…8f5e, checked
    the .run's archive starts at line 1019
    unpacked: 110 files in /var/cache/alpine-cuda/nvidia-595.45.04
    firmware /lib/firmware/nvidia/595.45.04: gsp_ga10x.bin gsp_tu10x.bin
==> The user's half: /opt/cuda-root (Ubuntu 24.04.5 base, CUDA 12.9)
    ubuntu-base-24.04.5-base-amd64.tar.gz: sha256 e77b6f10…0c86, checked
    Ubuntu 24.04.5 LTS in /opt/cuda-root
    [sandbox] $ apt-get update -q
Get:2 http://archive.ubuntu.com/ubuntu noble InRelease [256 kB]
Err:2 http://archive.ubuntu.com/ubuntu noble InRelease
  Couldn't create temporary file /tmp/apt.conf.rdTfGN for passing config to apt-key
E: The repository 'http://archive.ubuntu.com/ubuntu noble InRelease' is not signed.
```

The same two lines came for all four repositories: noble, noble-updates, noble-backports and noble-security. `sudo` on Copal is `doas`, which asked for the password.

1. **Everything before apt worked as designed.** The package and the base image matched their pinned sha256s. The `.run` was cut at line 1019, as found by hand in Step 3. The firmware for the GSP (the card's own processor, which the open module needs) is in place.
2. **The downloads worked too.** Every `Get:` line fetched its file. What failed was the step after it, the signature check.
3. **The cause.** apt does not check a signature as root: it hands the work to its own unprivileged user, `_apt`, and passes the check its settings in a temporary file in `/tmp`. The script's sandbox (`inside()`) mounts a fresh `/tmp` with `bwrap --tmpfs /tmp`, and bubblewrap makes that mode 0755, root's. `_apt` cannot write there, so the check never ran, and a repository whose signature was never checked is reported as "not signed". Paul's first reading was missing CA certificates. Those are not involved yet: Ubuntu's repositories are read over plain http and trusted by their GPG signatures. `ca-certificates` comes in with the first install, before NVIDIA's https repository is added.
4. **The fix.** `--perms 1777 --tmpfs /tmp`: the sandbox's `/tmp` gets the mode every `/tmp` has, writable by all and sticky. Proved on the machine's own bubblewrap (0.12.0), as the user:

```
$ bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp stat -c "%a %U" /tmp
755 user
$ bwrap --ro-bind / / --dev /dev --proc /proc --perms 1777 --tmpfs /tmp stat -c "%a %U" /tmp
1777 user
```

The base image's own `/tmp` is 1777 too, so the sandbox now matches the image it was made from. orrery 2c11b45; the staged copy was replaced and its sha256 checked against orrery's (9ec21b8d…).
5. **A second run picks up where the first stopped.**
   - The package, the base image and the firmware are kept, and checked rather than downloaded again.
   - The base is not unpacked again (`/opt/cuda-root/etc/os-release` is there).
   - The first thing it runs is the same `apt-get update`.

   Nothing of CUDA mode was switched on: nouveau, the desktop and the boot are as they were.

**Step 6, the install again (to run).** As root, on the machine:

```
cd ~/orrery-recipes
sudo sh alpine-cuda.sh          # resumes: apt, CUDA 12.9, the driver's libraries, cuda-run, then CUDA mode on
sudo reboot                     # CUDA mode starts: the screen comes back text only
sudo sh ~/orrery-recipes/alpine-cuda.sh test
```

Section IX says what each is expected to print. Its output goes to `/var/log/alpine-cuda.log`, where this report will read it.

## VI. The Script: tools/alpine-cuda.sh

One POSIX shell script that busybox's `sh` runs. Every step checks before it acts, so a second run is safe. A run after `apk upgrade` is the upgrade. With no step named, it runs check, module, sandbox, wrap and switch, then test if the module is already loaded.

| Step | Root | What it does |
| --- | --- | --- |
| `check` | no | the card and its generation from the PCI id, the kernel and headers, the module built and loaded, the firmware, the sandbox, cuda-run, the mode, the boot service |
| `module` | yes | `apk add linux-lts-dev akms nvidia-src@testing` (adds the tagged testing line if missing); refuses a pre-Turing card and a non-lts kernel; builds with `akms install all` only when the installed kernel is the running one (else says to boot); fetches NVIDIA's `.run` for the module's version (sha256 pinned for 595.45.04, NVIDIA's own `.sha256sum` for a version it does not know) and copies its `gsp_*.bin` into `/lib/firmware/nvidia/VERSION/` |
| `sandbox` | yes | Ubuntu 24.04.5's base into `/opt/cuda-root` (sha256 pinned); inside, as root through bubblewrap: `apt-get install g++ make ca-certificates xz-utils zstd`, the cuda-keyring (sha256 pinned), `cuda-nvcc-12-9 cuda-cudart-dev-12-9`; the driver's CUDA libraries and nvidia-smi into `/opt/nvidia/VERSION`, their soname links by Ubuntu's `ldconfig -n` |
| `wrap` | yes | `/usr/local/bin/cuda-run`, and `/usr/local/bin/nvidia-smi` through it |
| `switch` | yes | `/etc/modprobe.d/alpine-cuda.conf` (blacklist, `modeset=0`, `install nouveau /bin/false`); the desktop autostart set aside; `/usr/local/sbin/alpine-cuda-boot` and the OpenRC service `alpine-cuda` in the default runlevel; the warning |
| `test` | no | nvidia-smi through cuda-run; a CUDA program compiled for the card's compute capability (read from nvidia-smi) and run: the card's properties and a million sums checked on the host; crucible built from `~/code/treadcore/crucible` with its own Makefile, which reads `sm_89` from nvidia-smi |
| `upgrade` | yes | `apt-get upgrade` inside the sandbox, then module and sandbox again |
| `revert` | yes | the mode off from the next boot: modprobe file removed, autostart back, service out of the runlevel; `--all` also removes the sandbox, the cache, the firmware, the wrapper and the packages |

The `.run` is unpacked without running it. makeself's header says where the archive starts (`skip=1019` in 595.45.04), and the archive is zstd-compressed tar. Reading the 40 KB header over HTTP showed both before anything was downloaded. Two things on saskatchewan changed the script before it ran there. `sha256sum` is GNU coreutils, which has no `-s`, so every check uses `-c` with its output discarded. The boot service builds in the foreground after `sshd`, so the machine can be reached over ssh during a rebuild after a kernel upgrade.

## VII. Orrery: the Machines Screen and the Queue

The Machines screen lists a machine's recipes, and each says whether it is for this machine, whether it is applied, and what it will do. Three were added for Alpine CUDA mode (Fig. 1):

- **Alpine CUDA mode** (`alpine-cuda`): for Alpine, and only for a card the open modules serve. A recipe marked `needs: nvidia-open` reads the card's PCI id from a new probe key, `nvidia_dev`, so a Pascal card on a Copal machine is "not for it". It is "applied" when the mode is on, the sandbox has CUDA, and cuda-run is there (the new probe keys `cuda_mode`, `cuda_root` and `cuda_run`). Under it, in red, the first clause of its warning.
- **Test Alpine CUDA** (`alpine-cuda-test`) and **Alpine CUDA mode off** (`alpine-cuda-off`): errands, run when wanted.

![Fig. 1. saskatchewan on the Machines screen: the three Alpine CUDA recipes among its others, the mode "not applied", its warning in red under it, and the Ubuntu-only recipes "not for it".](alpine-cuda/machines-recipes.png)

A recipe now carries a `warning`. The confirmation shows it in full, in red, above everything else, before the machine's name is typed to confirm (Fig. 2). Its long lines now wrap, where before they ran off the pane, which Fig. 2 also shows.

![Fig. 2. The confirmation for Alpine CUDA mode: the text-only warning first, then what it will do, the file and its sha256, and the command typed into saskatchewan's Sessions tile, where Paul types the password.](alpine-cuda/machines-confirm.png)

**The queue.** A lane in `config.json` can now carry `"wrap"`. `fleet-queue.py` runs that lane's jobs as `WRAP bash -c 'JOB'` inside the usual wrapper: the renice, the CPU limiter, the pid file and the process group. `machines.py cuda-lanes add saskatchewan` gives the saskatchewan-cuda lane `"wrap": "/usr/local/bin/cuda-run"` when the probe found cuda-run and no host CUDA. A job run through a stand-in wrapper on the Mac kept its quoting, its `$BASHPID` and its exit status. No lane has a wrap yet, so every current job runs exactly as before. The keeper took the change at its handover restart at 16:14:37. A lane on the machine can only see what is in the sandbox. crucible's segment and bench commands use bash, make, flock, tee, coreutils and `hostname`, and Ubuntu's base has all of them.

## VIII. Upgrades: a New Kernel, a New Driver, Ubuntu's Updates

**A new kernel** (`apk upgrade` brings linux-lts and linux-lts-dev together). akms's trigger tries to build for it and fails as in Step 2, because the running kernel is the old one. At the next boot the `alpine-cuda` service finds no module for the running kernel. It runs `akms install all` (Step 3's build was done within three and a half minutes of the boot, login included), then loads the module and makes the device files. It logs to `/var/log/alpine-cuda.log` and to syslog as `alpine-cuda`.

**A new driver** (`nvidia-src` moves on in testing). The module is rebuilt as above. Then `alpine-cuda.sh` (or `upgrade`) fetches that version's `.run`, installs its firmware beside the old, and adds `/opt/nvidia/NEW`. Until the boot, cuda-run keeps using the old folder, because the old module is the one loaded.

**Ubuntu's updates in the sandbox**: `alpine-cuda.sh upgrade` runs apt's upgrade there. Nothing upgrades the sandbox by itself, so it changes only when someone runs it. The machine's daily `fleet-update.sh --auto` upgrades apk's packages and so may bring a new nvidia-src. Its boot run then rebuilds the module. The sandbox's user space waits for the next run of the script, and until then `cuda-run` says so in one line: "the module loaded is X and /opt/cuda-root has no user space for it".

## IX. What Is Not Done Yet

- **The rest of the install, the boot and the test have not run.** Step 6 is staged and waiting for Paul. The `.run` and Ubuntu's base are already downloaded and checked (Step 5). Expected: apt's packages, the compiler and CUDA 12.9's nvcc and runtime; then the warning box and "Boot to take it up". After the boot, `alpine-cuda.sh test` should print the card through nvidia-smi, "NVIDIA GeForce RTX 4060 Ti, sm_89, 34 SMs, 16.0 GiB; driver CUDA 13.x, runtime 12.9", and "0 of 1048576 sums wrong", then crucible's `make which` saying `card sm_89, CUDA 12`. None of that is measured until it runs, and the GSP firmware load (`dmesg | grep NVRM`) is the step most likely to need a second look.
- **A census against the Pascal cards** has not been asked. The same net on the same seed through the gauntlet on saskatchewan and on calber, `census-anchor-1`'s switches at seed 20261204 with 256 runs, would show whether sm_89 answers what sm_61 answers. Different hardware can round differently and so take a different path. Nobody knows yet whether crucible's answers are bit-for-bit across architectures, and the census is how to find out.
- **The lane is not added.** `cuda-lanes add saskatchewan` is Paul's decision. The trial stays on boburner, and calber and boburner keep their places. How the planner starts a fourth island's first segment is to be read in `tools/plans/treadcore.py` before the lane is added, not assumed.
- **The desktop in CUDA mode** (a compositor in the sandbox, or software rendering on simpledrm) was considered and not built.
- **The AKMBUILD fix** (`SYSSRC="$kernel_srcdir"`) has not been sent to Alpine's aports. The boot service makes it unnecessary here.
- **If it fails**, the fallback is Ubuntu 26.04 from Copal's boot menu with `tools/cuda-node.sh`, the 595 server branch and CUDA 13.4 [6], as that script already describes for a Turing-or-later card.

## Changes in this edition

- **Second edition (4 December, 19:10):** Step 5 is the first install. The kernel's half finished; apt stopped at its signature check, because the sandbox's `/tmp` was root's. Its cause, the one-flag fix proved on the machine, and why a second run resumes. The install to run is now Step 6. The abstract and Section IX are changed to match.

## References

[1] NVIDIA, "NVIDIA Linux open GPU kernel module source," GitHub, release 595.45.04. https://github.com/NVIDIA/open-gpu-kernel-modules

[2] Alpine Linux, aports, `testing/nvidia-src`. https://gitlab.alpinelinux.org/alpine/aports/-/tree/master/testing/nvidia-src

[3] J. Jirutka, "akms: Alpine Kernel Module Support," version 0.3.0. https://github.com/jirutka/akms

[4] "bubblewrap: low-level unprivileged sandboxing tool," version 0.12.0. https://github.com/containers/bubblewrap

[5] Canonical, "Ubuntu Base 24.04.5," and its SHA256SUMS. https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/

[6] NVIDIA, "CUDA Installation Guide for Linux," CUDA 12.9 and 13. https://docs.nvidia.com/cuda/cuda-installation-guide-linux/

[7] NVIDIA, "Linux x64 (AMD64/EM64T) Display Driver 595.45.04," `NVIDIA-Linux-x86_64-595.45.04.run` and its `.sha256sum`. https://us.download.nvidia.com/XFree86/Linux-x86_64/595.45.04/
