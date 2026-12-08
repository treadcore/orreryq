# Held Back on Purpose: the Versions a GTX 1080 Ti Can Run CUDA On, and Nix as a Way to Pin Them

*Paul Richeson · Lab Report — IEEE Format · 28 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: `docs/cuda-node-lab-report.md` (setting up calber);
`tools/cuda-node.sh`.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(pascal-versions/form/seal.html)

**TL;DR.** NVIDIA's 580 driver series and CUDA 12 are the last for Pascal, so calber's GTX 1080 Ti runs Ubuntu 24.04, driver 580 and CUDA 12.9, each held so an update cannot undo it. A probe showed the newest Burn, 0.22.1, still trains on the card: a net of the learned tank's shape cut its loss 23-fold in 200 Adam steps.

**Question.** Which versions, from the operating system to the training library, can calber's GTX 1080 Ti still run CUDA on, and can Nix pin them?

**Summary.** A GTX 1080 Ti is a Pascal card, compute capability 6.1, and NVIDIA is retiring Pascal: its 580 driver series is the last for the card and 590 drops it; CUDA 12 is the last toolkit to target it; and NVIDIA's repository for Ubuntu 26.04 has only CUDA 13.3 and 13.4, and no drivers. So calber runs Ubuntu 24.04.5 LTS rather than 26.04.1, driver 580.178.04 from Ubuntu's 580-server branch rather than 590, and CUDA 12.9.2 rather than 13. Each is held: the branch package only ever upgrades within 580, NVIDIA's repository is pinned to priority 100 so its drivers never replace Ubuntu's, the toolkit is the versioned cuda-toolkit-12-9, never the unversioned metapackages, and the release upgrade offered at login should be turned off. The training library was measured, not assumed: on 28 October, Burn 0.22.1 and CubeCL 0.11.3 ran on the card; a 256 × 256 matrix product agreed with the CPU to 5.96 millionths, and 200 Adam steps on a net of the learned tank's shape, 143 → 64 → 64 → 8, cut its loss from 1.0365 to 0.0446, 23-fold, in 4.02 s. Ubuntu 24.04 has standard support to April 2029, and a Turing or newer card would lift every hold. Nix can pin the build side (the Rust toolchain, the CUDA toolkit, the libraries) in a flake.lock, the same on every machine, but not the kernel driver, which stays the host's; the report proposes a flake for treadcore's GPU crate that must reproduce the probe's result.

!html(pascal-versions/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work kept every hold and saw one at work. Recommendation 1 and the first half of open item 2 were done the same day, in tools/fleet-login.sh with its cuda role rather than in cuda-node.sh: *A CUDA Node for the Fleet* (28 October) has it set Prompt=never on calber, under a login banner that names what is held and warns against do-release-upgrade. Also on 28 October, treadcore's *From Spare Cores to the Official Net* put the card to training the tank's net and met a limit the probe had not: CubeCL refused a buffer of 3.7 GB, so no single upload goes above 2 million samples. On 29 October, *One Source for Two CUDAs* put Ubuntu 24.04 and 26.04 in one table in tools/cuda-node.sh, reading the card's generation from its PCI ID before any driver: on 26.04 a card older than Turing stops the run, and a newer one takes the 595-server branch and CUDA 13.4. The same day, *Two Copal Machines Join the Fleet* had the daily update hold the NVIDIA packages back on its automatic runs. On 7 November, calber's reports still show driver 580.178.04, "held on purpose for the Pascal card" (*F15 on calber*). On 4 December, docs/plan.md records boburner and whitewolf back from a boot on 580.196.07, from 580.178.04: a move within the 580 series, as Section III's hold allows. The same day, *Alpine CUDA Mode* and *Two Worlds on One Kernel* ran CUDA 12.9 under Copal's Alpine on saskatchewan's RTX 4060 Ti, through NVIDIA's open module 595.45.04 and a sandbox of Ubuntu 24.04's glibc, not Nix; so Section VII's "a Copal node has no NVIDIA driver" now holds only for a card older than Turing, which the open module refuses. No later report, nor docs/plan.md, takes up the Nix experiment or the CubeCL exit noise.

<!-- /form:update -->

**Abstract.** A GTX 1080 Ti is a Pascal card (compute capability 6.1), and NVIDIA is
retiring Pascal. Almost every version on the CUDA node calber was chosen
*older* than the newest, because the newest would not run CUDA on this card:
Ubuntu 24.04 rather than 26.04, driver series 580 rather than 590, CUDA 12.9
rather than 13. This report records each held-back version, the evidence
that forced it, how it is held so an update cannot undo it, and what will
end it. It then considers Nix (a flake, or `nix shell`) as a way to pin the
*build* dependencies (the Rust toolchain, the CUDA toolkit, the libraries a
GPU program links) per project and per commit, leaving the kernel driver to
the host, which is where it has to stay.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our computer calber has a graphics card that does lots of little sums at once, and we use it to teach the game's tank to think. The card is old now. The company that makes it is saying goodbye to cards its age, and its newest helper programs will not work with it. So, on purpose, we chose the last helpers that still do: an older system, an older driver, an older toolkit. Then we tied each one down, so an update cannot swap it for a newer one that would not work. We gave the card a small test, and it still learns well. Last, we looked at Nix, a box that keeps the exact tools a program was built with, so it can be built the same way years from now. One piece must stay outside the box: the driver, which belongs to the computer itself. (Figs. P1 and P2.)

!html(pascal-versions/form/pass1.html)

**For everyone.** Four parties use calber's CUDA stack. Paul holds each version, and should turn off the new Ubuntu release offered at login; apt and update-manager offer newer packages and releases; the trainer, a Burn program, runs its kernels on the card; and Nix, proposed, would build that program with a pinned toolchain. NVIDIA is retiring Pascal: its 580 driver series is the last for the card, CUDA 12 is the last toolkit to target it, and its repository for Ubuntu 26.04 has CUDA 13 only and no drivers. So each layer goes one of two ways. If the newest still runs on the card, it is taken: Rust 1.99.1, Burn 0.22.1. If not, the last that does is taken and held by its package: Ubuntu 24.04, driver 580, CUDA 12.9. Whether Burn still ran on the card was not settled by its documentation, so it was measured there, and it does. (Figs. P3 and P4.)

!html(pascal-versions/form/pass2.html)

**For the engineer.** The parts, as the probe ran them: Burn 0.22.1 chooses its device at run time; CubeCL 0.11.3 generates each kernel, and NVRTC, from CUDA 12.9.2, compiles it for the card; libcuda, the user-space driver from 580.178.04, must match the loaded kernel module exactly: it comes from the host, and a flake.lock can pin only what lies above it. The card's compute capability is c = 6.1; every hold lifts for c ≥ 7.5, a Turing card or newer. The probe's tests: the largest difference, max |G − C|, must be under 0.001, where G is the 256 × 256 product on the GPU and C the same on the CPU; it was 5.96 millionths. And L₁ must be under 0.8 × L₀, where L₀ is the loss before training and L₁ after 200 Adam steps on a 143 → 64 → 64 → 8 net: L₀ ÷ L₁ = 1.0365 ÷ 0.0446, about 23, in 4.02 s, first compiles included. (Figs. P5 and P6.)

!html(pascal-versions/form/pass3.html)

<!-- /form:passes -->

## I. Objective

<!-- form:map1 -->

!html(pascal-versions/form/map1.html)

<!-- /form:map1 -->

1. Say, for each layer from the kernel to the training library, which
   version calber runs and why not the newer one.
2. Say how each is held, and what to watch.
3. Weigh Nix flakes and `nix shell` for the build dependencies.

<!-- form:s1 -->

!html(pascal-versions/form/s1.html)

<!-- /form:s1 -->

## II. Why Pascal forces old versions

<!-- form:map2 -->

!html(pascal-versions/form/map2.html)

<!-- /form:map2 -->

| Evidence | Where it came from |
| --- | --- |
| NVIDIA's **580** driver series is the last for Maxwell, Pascal and Volta; **590** drops them | NVIDIA's deprecation notice, reported by Phoronix and others (July 2025) |
| **CUDA 12.x** is the last toolkit for those architectures; CUDA 13 does not target them | the same notice; and on calber `nvcc` 12.9 itself warns: "Support for offline compilation for architectures prior to `sm_75` will be removed in a future release" |
| NVIDIA's apt repository for **Ubuntu 26.04** has `cuda-toolkit-13-3` and `13-4` only, and no driver packages | read from `developer.download.nvidia.com/compute/cuda/repos/ubuntu2604/x86_64/`, 27 October 2026 |
| NVIDIA's repository for **Ubuntu 24.04** has drivers 550 to **580** and `cuda-toolkit-12-5` to **`12-9`** (and 13.x) | `.../ubuntu2404/x86_64/`, the same day |
| Arch moved Pascal off its default NVIDIA packages with 590 | reported when calber still ran Omarchy, which is part of why it was replaced |

<!-- form:s2 -->

!html(pascal-versions/form/s2.html)

<!-- /form:s2 -->

<!-- form:g1 -->

!html(pascal-versions/form/g1.html)

<!-- /form:g1 -->

<!-- form:g2 -->

!html(pascal-versions/form/g2.html)

<!-- /form:g2 -->

## III. The versions, layer by layer

<!-- form:map3 -->

!html(pascal-versions/form/map3.html)

<!-- /form:map3 -->

| Layer | On calber | Newer one not taken | Why | Held by |
| --- | --- | --- | --- | --- |
| OS | **Ubuntu 24.04.5 LTS** | 26.04.1 LTS (offered at login: "New release '26.04.1 LTS' available") | NVIDIA's CUDA 12 packages exist for 24.04, not 26.04 | not upgrading (see VI: the prompt should be turned off) |
| Kernel | 7.0.0-38-generic (24.04's HWE kernel) | — | the newest 24.04 offers; Ubuntu builds and signs the NVIDIA module for each of its kernels | Ubuntu's `linux-modules-nvidia-580-server-generic-hwe-24.04`, which follows the kernel |
| Driver | **580.178.04** (`580-server` branch, Ubuntu's) | 590 and later | 590 drops Pascal | a branch package: `580-server` only ever upgrades within 580; NVIDIA's repository pinned to priority 100 so its drivers never replace Ubuntu's |
| CUDA toolkit | **12.9.2** (`nvcc` 12.9.86) | 13.0 to 13.4 | CUDA 13 does not target Pascal | the versioned package `cuda-toolkit-12-9`, never the unversioned `cuda` or `cuda-toolkit` metapackages |
| Compute capability | `sm_61` | — | the card's | `nvcc -arch=native` |
| Rust | 1.99.1 (rustup, user's) | — | current; nothing about Pascal holds it | rustup, per user |
| Training library | **Burn 0.22.1**, CubeCL 0.11.3, CUDA backend | — | the newest, and **it runs on compute 6.1** (V) | `tools/burn-probe/Cargo.lock`, which records every crate's version as it ran |

<!-- form:g3 -->

!html(pascal-versions/form/g3.html)

<!-- /form:g3 -->

<!-- form:g4 -->

!html(pascal-versions/form/g4.html)

<!-- /form:g4 -->

<!-- form:b1 -->

!html(pascal-versions/form/b1.html)

<!-- /form:b1 -->

`ubuntu-drivers` recommends `nvidia-driver-470` for the card. That is an
*older* series and was not taken: 580 is newer, still supports Pascal, and is
what CUDA 12.9 needs.

<!-- form:s3 -->

!html(pascal-versions/form/s3.html)

<!-- /form:s3 -->

## IV. What ends each hold

<!-- form:map4 -->

!html(pascal-versions/form/map4.html)

<!-- /form:map4 -->

- **Driver 580:** security updates for a retired series stop at some point
  NVIDIA announces; after that the card is a security question, not a CUDA
  one. Watch NVIDIA's driver support notes.
- **Ubuntu 24.04:** standard support to April 2029.
- **CUDA 12.9:** nothing ends it on this card; it ends the *software*: a
  library that requires CUDA 13 (a newer Burn, PyTorch build or cuDNN) will
  not run here. Each such library is a version to hold too.
- **The card itself:** a Turing or newer card (compute 7.5 and up) lifts
  every hold in this report.

<!-- form:s4 -->

!html(pascal-versions/form/s4.html)

<!-- /form:s4 -->

## V. Burn on Pascal: the probe

<!-- form:map5 -->

!html(pascal-versions/form/map5.html)

<!-- /form:map5 -->

Burn's CUDA backend does not ship precompiled kernels; CubeCL generates
them at run time and compiles them with NVIDIA's runtime compiler (NVRTC),
for the card in front of it. Whether that path still accepts `sm_61` is not
something the documentation settles, so it is measured: a Rust program on
calber (`~/code/burnprobe`), Burn 0.22.1 with `cuda` and `autodiff`:

<!-- form:g5 -->

!html(pascal-versions/form/g5.html)

<!-- /form:g5 -->

1. a 256x256 matrix product on the GPU, compared with the same product
   done on the CPU (ok if the largest difference is under 1e-3);
2. 200 Adam steps on a net of the learned tank's shape (143 -> 64 -> 64 ->
   8) fitting a fixed random target (learning if the loss falls by more than
   a fifth). *[Correction, 7 December 2026: The learned tank's net of this date is 143 → 64 → 64 → 47, with 47 outputs, not 8: treadcore's "Lab report: from spare cores to the official net" (28 October 2026), Section VII, stores it as 16,431 numbers. The probe's net has the tank's 143 inputs and two layers of 64, but its last layer holds 64 × 8 weights and 8 biases, 520 numbers, against 64 × 47 and 47, 3,055: 13,896 numbers in all, not 16,431 (the probe's source, tools/burn-probe, ends in a layer of 64 to 8).]*

<!-- form:g6 -->

!html(pascal-versions/form/g6.html)

<!-- /form:g6 -->

<!-- form:b2 -->

!html(pascal-versions/form/b2.html)

<!-- /form:b2 -->

Result, on calber, 28 October 2026 (`tools/burn-probe`, with its
`Cargo.lock`):

```
matmul 256x256 on the GPU: largest difference from the CPU 5.96e-6 -> ok
step   0: loss 1.0365
step  50: loss 0.7537
step 100: loss 0.3458
step 150: loss 0.1229
200 Adam steps in 4.02 s: loss 1.0365 -> 0.0446 -> learning
```

<!-- form:s5 -->

!html(pascal-versions/form/s5.html)

<!-- /form:s5 -->

**Burn 0.22.1 and CubeCL 0.11.3 run on `sm_61`.** The arithmetic agrees
with the CPU to 6e-6, and a net of the learned tank's shape cut its loss
23-fold in 200 steps on the card; the 4.02 s includes CubeCL compiling its
kernels for the card the first time.

<!-- form:g7 -->

!html(pascal-versions/form/g7.html)

<!-- /form:g7 -->

<!-- form:b3 -->

!html(pascal-versions/form/b3.html)

<!-- /form:b3 -->

Two things learned on the way:

- **Burn 0.22 changed its API.** Tensors no longer carry their backend as a
  type parameter (`Tensor<2>`, not `Tensor<B, 2>`); the device is chosen at
  run time (`Device::cuda(0).autodiff()`), and `Linear` and the optimizer
  are not generic. The probe was first written for the older API and did not
  compile; it was rewritten from 0.22's own README and source.
- **After the program ends,** a CubeCL worker thread panics eight times with
  `CUDA_ERROR_DEINITIALIZED`: it is still running while the CUDA driver shuts
  down. The results and the exit status (0) are not affected; it is noise
  at exit, to be quieted in the trainer (by synchronizing and dropping the
  device's work before `main` returns).

<!-- form:s6 -->

!html(pascal-versions/form/s6.html)

<!-- /form:s6 -->

Had it failed, the alternatives were weaker than expected: Burn 0.22.0
deprecated its LibTorch backend ("will be removed in a future release"),
leaving an older Burn and CubeCL pinned to the last versions that worked, or
a newer card.

<!-- form:g8 -->

!html(pascal-versions/form/g8.html)

<!-- /form:g8 -->

## VI. Recommendations

<!-- form:map6 -->

!html(pascal-versions/form/map6.html)

<!-- /form:map6 -->

1. **Turn off the release upgrade prompt** on calber (`Prompt=never` in
   `/etc/update-manager/release-upgrades`), so 26.04 is not taken by
   accident; `tools/cuda-node.sh` should do it for a Pascal card.
2. **Never install the unversioned `cuda` or `cuda-toolkit` metapackages** on
   it: they would pull CUDA 13.
3. **Record the version of everything a GPU program links** (Burn, CubeCL,
   the CUDA libraries) beside its results, as the census records its binary.

<!-- form:s7 -->

!html(pascal-versions/form/s7.html)

<!-- /form:s7 -->

## VII. Nix: pinning the build dependencies

<!-- form:map7 -->

!html(pascal-versions/form/map7.html)

<!-- /form:map7 -->

<!-- form:s8 -->

!html(pascal-versions/form/s8.html)

<!-- /form:s8 -->

### What it would pin, and what it cannot

| | Nix can pin it | Why |
| --- | --- | --- |
| Rust toolchain, `cargo`, `pkg-config`, C libraries | yes | ordinary packages |
| CUDA toolkit pieces (`nvcc`, `cudart`, `nvrtc`, cuBLAS) | yes | nixpkgs packages NVIDIA's redistributable CUDA by version (a `cudaPackages_12_x` set); unfree, so `allowUnfree` and `cudaSupport` must be set |
| The kernel driver and `libcuda.so` | **no, on Ubuntu** | the user-space driver must match the loaded kernel module exactly; it comes from the host. A Nix shell on a non-NixOS host is pointed at the host's driver libraries (a wrapper such as nixGL, or the host's `libcuda` on `LD_LIBRARY_PATH`) |

<!-- form:s9 -->

!html(pascal-versions/form/s9.html)

<!-- /form:s9 -->

<!-- form:g9 -->

!html(pascal-versions/form/g9.html)

<!-- /form:g9 -->

### Flake or `nix shell`

| | `nix shell` / `nix-shell -p ...` | a flake (`flake.nix` + `flake.lock`) with a `devShell` |
| --- | --- | --- |
| What it is | a shell with the named packages, for now | the project's dependencies, declared in the repository |
| Pinned | to whatever nixpkgs the machine has | to one nixpkgs commit, in `flake.lock`, in git |
| Same on every machine | no | yes: `nix develop` on calber, the Mac, a fleet node gives the same toolchain |
| Good for | trying something once | treadcore's GPU crate, so a result can be rebuilt with the exact toolchain that made it |

<!-- form:s10 -->

!html(pascal-versions/form/s10.html)

<!-- /form:s10 -->

<!-- form:g10 -->

!html(pascal-versions/form/g10.html)

<!-- /form:g10 -->

### Why it fits this project

- **It is the census's own rule, for toolchains.** treadcore freezes the
  census binary because a different build plays different matches; a
  `flake.lock` freezes the toolchain the same way, and the commit that made
  a result names it.
- **It holds old versions after the world moves on.** nixpkgs will drop
  CUDA 12 in time; a locked flake keeps the commit that had it, and that is
  exactly the Pascal problem.
- **It does not touch apt.** The driver stays Ubuntu's (held as in III); the
  build world lives in `/nix/store` beside it, and can be removed.
- **On Copal too, for build dependencies.** Nix runs on Alpine (musl) and
  can provide glibc toolchains there; not CUDA, since a Copal node has no
  NVIDIA driver.

<!-- form:s11 -->

!html(pascal-versions/form/s11.html)

<!-- /form:s11 -->

### Costs

- Nix's store is large, and a first `nix develop` with CUDA downloads
  gigabytes.
- Unfree CUDA packages are not in the public binary cache's free set, so
  they are fetched from NVIDIA's redistributables; the attribute names and
  which CUDA versions a nixpkgs commit carries must be checked at the pinned
  commit, not assumed.
- Another tool to learn and keep; and the driver half stays outside it,
  which is where most of the CUDA trouble lives.

<!-- form:s12 -->

!html(pascal-versions/form/s12.html)

<!-- /form:s12 -->

### Proposed experiment

A `flake.nix` for treadcore's GPU crate: Rust (pinned), `cudaPackages_12_x`
with `nvcc` and `nvrtc`, `pkg-config`; the host's driver libraries passed
in; `nix develop` on calber builds the same Burn program as the probe, and
the probe's result must match. If it does, the GPU work is built that way
from then on.

<!-- form:s13 -->

!html(pascal-versions/form/s13.html)

<!-- /form:s13 -->

## VIII. Open items

<!-- form:map8 -->

!html(pascal-versions/form/map8.html)

<!-- /form:map8 -->

1. Done: the Burn probe (V).
2. The release upgrade prompt off on calber, and in `cuda-node.sh`.
3. The Nix experiment (VII).
4. The CubeCL exit noise, in the trainer.

<!-- form:s14 -->

!html(pascal-versions/form/s14.html)

<!-- /form:s14 -->

<!-- form:data -->

## Test Data and Simulations

Two kinds of evidence. The versions were read on calber itself, in NVIDIA's apt repositories for Ubuntu 26.04 and 24.04 on 27 October 2026, and in NVIDIA's deprecation notice. The training library was measured once, on calber on 28 October 2026, by a Rust program, tools/burn-probe, with Burn 0.22.1 and CubeCL 0.11.3 on the CUDA backend; its Cargo.lock records every crate's version as it ran. The probe ran two tests: a 256 × 256 matrix product on the GPU, compared with the same product on the CPU, which passes if the largest difference is under 0.001; and 200 Adam steps on a net of the learned tank's shape, 143 → 64 → 64 → 8, fitting a fixed random target, which passes if the loss falls by more than a fifth. The loss was printed every 50 steps.

| Probe output | Value | Reads as |
|---|---|---|
| matmul 256 × 256, largest difference from the CPU | 5.96 millionths | ok: under 0.001 |
| loss at step 0 | 1.0365 | the start |
| loss at step 50 | 0.7537 |  |
| loss at step 100 | 0.3458 |  |
| loss at step 150 | 0.1229 |  |
| loss after 200 Adam steps | 0.0446 | learning: 23-fold lower |
| time for the 200 steps | 4.02 s | includes compiling the kernels the first time |

!html(pascal-versions/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the loss the probe printed every 50 steps, in the table above, and Fig. T2 a replay of its first and last values, against the test's line at four fifths of the starting loss of 1.0365, about 0.829; the loss is under that line by step 50 and ends 23-fold lower. The report runs no model forward. Its computed figures are the 23-fold fall, 1.0365 ÷ 0.0446, and the matrix product checked against the CPU's.

<!-- /form:data -->

