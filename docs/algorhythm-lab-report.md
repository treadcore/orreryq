# Algorhythm: Hybrid Programming of Game Agents by Monte Carlo Selection of Interchangeable Functions, Continuous Weights and Confidence-Gated Learned Transforms

*Paul Richeson · Lab Report — IEEE Format · 30 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: treadcore `bio.rs`, `patch.rs`, `weights.rs`, `commander.rs`; orrery `tools/plans/treadcore.py`,
`tools/fleet-versions.py`, `src/training.rs`; `docs/brain-versions-lab-report.md`, `docs/brains.md`.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(algorhythm/form/seal.html)

**TL;DR.** Algorhythm builds a game brain like a synthesizer patch: whole-number switches choose among hand-written functions, dials tune them, and a learned transform overrides the rules only when it is confident. Every new layer is silent by default, shown by identical results on nine scenario families; in a GPU test, a hybrid built the same way went from ties to about 60% wins while overriding on about 4% of steps.

**Question.** Can a game agent be built like a synthesizer patch, with hand-written functions chosen by switches, tuned by dials and overridden by a learned stage only when it is confident, while leaving today's brain unchanged until a choice proves itself?

**Summary.** Algorhythm treats treadcore's tank brain as a patch: 143 senses and 3 slow waves feed 122 dials; 6 whole-number choices and 18 on/off capabilities select which hand-written function runs; and a multi-step transform reads the senses and the rules' own answer and moves that answer only when its confidence passes a gate. The 6 choices, of 8, 4, 5, 5, 8 and 4 versions, and the 18 capabilities make 25,600 times 2 to the 18th, about 10 to the 9.8 programs before a dial is turned, so each version is read one at a time against today's defaults. A five-way ping switch, A to E, and a biorhythm input were built as worked examples. With every new layer at its default, nine scenario families read exactly as before, number for number, and all treadcore tests pass, with 12 new ones. A smoke test on one Mac, 9 seeds of 900-second games on three maps, showed that the new switches change games: the ping switch set to all read +2.16 ± 2.29, and +9.43 ± 3.19 on the naval map's three seeds; it did not show that they are stronger. In crucible, a GPU arena, a hybrid whose net overrides a scripted tank only when confident went from 5% wins at generation 24 to 61% on average over generations 2,000 to 3,000, overriding on about 4% of steps, while a plain net from scratch stayed at 4 to 5%. No transform has yet been trained to a result in treadcore, and the new choices have not been read over a full census.

!html(algorhythm/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. On 1 November, *The Double Report* corrected the transform's size to 942 numbers, not 918: four base senses had joined its inputs on 30 October, making 3 × (153 + 3) + 3 = 471 numbers a step, over 2 steps. It also told that `bio` was promoted from off to square by generation r0073 and then undone, with generations 1 to 4, by an anchor. The same day, *Eight Named Minds* made the game read a transform: slot 1 ships in the binary as the style Overrider, which read +0.28 ± 0.72, near zero, as expected so early in its training; and it built the bridge from crucible, so a GPU champion plays in real matches. On 4 November, *Fifty-Four Idle Minutes* records the ping style switch moved from 0 to 2, `warn`, as the night's one promotion (census +2.05 ± 1.31, held out +0.69 ± 0.44); on 5 November, *Three Generations, Filmed* names it main's last generation, r0186.

<!-- /form:update -->

**Abstract.** We describe Algorhythm, a design for game agents in which a person writes many interchangeable
functions for each decision, and a population of Monte Carlo simulations chooses among them. Control flows through
three layers, drawn by analogy with a frequency-modulation modular synthesizer: continuous weights act as analog
dials, whole-number enumerations act as rotary switches selecting exactly one function, and a final learned
transform, which reads the agent's senses and the deterministic function's own answer, may override that answer when
it is confident. The transform may be several steps, and at all zeros it leaves the rules unchanged. We report the
design's evolution on a working fleet of nine machines, its implementation in the tank game treadcore, a new
five-way pinging function as a worked example of A/B/C/D/E selection, and a biorhythm input. All of the new layers are
silent by default, verified by identical results on nine scenario families. We have not yet finished training a transform or
measured the new choices over a full census, and we report those as open. The closest prior work we found is
Programming by Optimization and residual policy learning. We found no system combining all of these in this form,
and our search was not exhaustive.

**Index Terms:** algorithm configuration, game AI, hybrid intelligence, Monte Carlo evaluation, programming by
optimization, residual learning, sequential testing.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** A tank in a computer game needs a brain to choose what to do. You can write its rules by hand: they play well from the start, but they never get better by themselves. Or a computer can learn, but it starts out knowing nothing. Paul's idea is to build the brain like a music synthesizer. For each job there are several hand-written ways to do it, and a switch picks one, like the knob that picks a sound. Dials make each way a little more or a little less. Then the computers play many pretend games and listen for which settings win. Last, a small learning part may nudge the tank's move, but only when it is sure. When it is not sure, it stays quiet, and the rules play just as they always did. (Figs. P1 and P2.)

!html(algorhythm/form/pass1.html)

**For everyone.** Four parties use Algorhythm. Paul writes many interchangeable functions for each decision and reads the brain on Orrery's Algorhythm page. The fleet, nine machines, tests each choice in a census: one team on trial settings against the rest, on paired seeds, so two settings meet the same games. A player plays the brain in treadcore, the tank game, and a person's pings are always answered. In a game the signal runs one way: the tank's senses and three slow waves go in; dials, continuous numbers such as the engage odds, scale; switches, whole numbers such as the ping style, choose exactly one function; the rules give a deterministic answer; and the learned transform may move that answer when it is confident. With every new layer at its default, nine scenario families read exactly as before. In crucible, a GPU arena, the same kind of gate took a hybrid from ties to about 60% wins. (Figs. P3 and P4.)

!html(algorhythm/form/pass2.html)

**For the engineer.** Six whole-number choices of 8, 4, 5, 5, 8 and 4 versions and 18 on/off capabilities give N = 25,600 times 2 to the 18th, about 10 to the 9.8 programs before a dial turns, where N counts the programs, so each version is read alone against today's defaults. The transform reads x: 143 senses, 3 waves and the rules' answer, a direction of 2 and a distance. With y₀ = 0, step k gives y(k+1) = y(k) + tanh(A(k)[x; y(k)] + b(k)), where A(k) is 3 outputs by 152 inputs and b(k) its 3 biases: 459 numbers a step; two steps make the 918 the trainer moves. The move m becomes m + r(a, d) only if c ≥ θ, where a, d and c are the last step's across, down and confidence, θ the patch confidence dial and r the patch reach dial. At zero weights tanh(0) = 0: the rules play unchanged. SPSA moves all 918 at one paired census a step. (Figs. P5 and P6.)

!html(algorhythm/form/pass3.html)

<!-- /form:passes -->

## I. Introduction

<!-- form:map1 -->

!html(algorhythm/form/map1.html)

<!-- /form:map1 -->

Writing game AI usually forces a choice. Hand-written rules are legible and start out competent, but they stop
improving when their author does. A learned network can improve without limit, but starts at nothing. In this fleet
the difference is stark: the hand-written brain beats every learned model we have by about twenty points a seat.

<!-- form:g1 -->

!html(algorhythm/form/g1.html)

<!-- /form:g1 -->

<!-- form:b1 -->

!html(algorhythm/form/b1.html)

<!-- /form:b1 -->

Paul Richeson's proposal is to stop choosing, and to think of a program as a synthesizer. *"Analog dials (weights)
... used between the provided functions. Some functions are like a switch dial on a synth, making 0–7 of the sounds
of that dial."* The author supplies many of each component. Generally any combination should run; some work better
than others, and as with FM sounds, certain patches make the whole greater than the sum. A Monte Carlo of simulated
games is the ear that decides.

<!-- form:s1 -->

!html(algorhythm/form/s1.html)

<!-- /form:s1 -->

## II. Prior Work

<!-- form:map2 -->

!html(algorhythm/form/map2.html)

<!-- /form:map2 -->

**Programming by Optimization.** The nearest work we found is Hoos's Programming by Optimization [1]. Its central idea
is the one here: treat a program as a large space of programs, avoid committing prematurely to design choices, and let
an optimization procedure choose. That work targets algorithm design generally, usually for runtime or solution
quality on problem instances, rather than agents in an adversarial game.

<!-- form:s2 -->

!html(algorhythm/form/s2.html)

<!-- /form:s2 -->

**Algorithm selection and configuration.** Rice posed choosing an algorithm for a problem as a formal question in 1976
[2]. SMAC [3] extended automated configuration from few numerical parameters to many categorical ones, the same mix of
dials and switches used here. Our search does not use SMAC's models; it uses a fit for dials and exhaustive A/B for
switches.

<!-- form:g2 -->

!html(algorhythm/form/g2.html)

<!-- /form:g2 -->

**Residual learning.** Silver et al. [4] and Johannink et al. [5] improve a hand-designed controller by learning a
correction added to its output, rather than learning from nothing. Our transform stage is this idea, with two
additions: a confidence gate, and several steps.

<!-- form:g3 -->

!html(algorhythm/form/g3.html)

<!-- /form:g3 -->

**Programmatic policies.** Verma et al. [6] go in the opposite direction, searching for a program that imitates a
trained network. It shares the belief that programs and networks should be combined.

<!-- form:g4 -->

!html(algorhythm/form/g4.html)

<!-- /form:g4 -->

**Sequential testing in engines.** Chess engines proved the methodology of testing every change on many games:
Stockfish's Fishtest runs SPRT over distributed volunteers' machines [7]. Our sequential read and held-out reads are
from that tradition. Population Based Training [8] jointly optimizes models and hyperparameters in a population, and is
the nearest learned counterpart to a fleet.

<!-- form:g5 -->

!html(algorhythm/form/g5.html)

<!-- /form:g5 -->

**Synthesis.** Chowning's FM synthesis [9] gives the analogy its vocabulary. Horner et al. [10] used genetic algorithms
to find FM parameters, a direct precedent for searching a synthesizer's patch space by simulation. This name also comes
from there: the DX7 calls each of its operator arrangements an algorithm.

<!-- form:g6 -->

!html(algorhythm/form/g6.html)

<!-- /form:g6 -->

<!-- form:b2 -->

!html(algorhythm/form/b2.html)

<!-- /form:b2 -->

**What we believe is different.** Not any one layer. It is the whole arrangement: a person writing many interchangeable
functions, whole-number selection under a game's Monte Carlo, continuous dials over them, and a learned override that
reads the rules' own answer. We call this novel with caution: the search here was brief, and the parts have a long
history. A proper literature review would be needed before any such claim in a real publication.

<!-- form:g7 -->

!html(algorhythm/form/g7.html)

<!-- /form:g7 -->

**Is there a name?** We found no single established name for the exact combination. The closest for the core idea is
Programming by Optimization [1]. Hyper-heuristics select among low-level heuristics [13], and neural architecture search
chooses among operations, though DARTS relaxes that choice into a blend during search [14], which ours never does. We call
the method *patch programming* and the system Algorhythm. Both are working titles. A web search found no established use of
"patch programming" as a method's name, though "patch" usually means a software fix. "Algorhythm" is already in use, by
Algorhythm Holdings, a Nasdaq-listed AI company (https://pitchbook.com/profiles/company/41050-54), and algorhythms.ai, a
generative music tool (https://algorhythms.ai/), among others, so it would need a trademark check, not yet done, before any
commercial use. It fits because the Yamaha DX7 calls each of its 32 operator arrangements an algorithm
(https://www.righto.com/2021/12/yamaha-dx7-chip-reverse-engineering.html).

<!-- form:g8 -->

!html(algorhythm/form/g8.html)

<!-- /form:g8 -->

**The claim, stated precisely.** Choosing among implementations by optimization is not itself new. What we did not find is
the combination: many hand-written implementations of each decision, whole-number switches and continuous dials optimized
together, selection by paired Monte Carlo games, and a learned stage that overrides the rules' answer only when confident.

<!-- form:g9 -->

!html(algorhythm/form/g9.html)

<!-- /form:g9 -->

## III. Evolution to This Phase

<!-- form:map3 -->

!html(algorhythm/form/map3.html)

<!-- /form:map3 -->

1. **Fixed rules.** A hand-written Commander.
2. **Dials.** About 120 numbers it scales by, tuned by a fit over censuses: a census being one team on trial settings
   against the rest, on paired seeds. Promotion by held-out reads, then scenario families.
3. **Switches.** 18 on/off capabilities.
4. **Enumerations.** `ladder`, `roles` and `model`, each a whole number choosing a version.
5. **A learned league.** Nets in seven slots, and a separate GPU population, crucible.
6. **The verification of 30 October** (`docs/brain-versions-lab-report.md`). No switch could be promoted, owing to two
   faults; mended, pings off became the first, at +1.99 a seat.
7. **Algorhythm,** this paper: functions treated as a patch, with the learned stage placed *after* the rules rather
   than instead of them.

<!-- form:s3 -->

!html(algorhythm/form/s3.html)

<!-- /form:s3 -->

## IV. The Design

<!-- form:map4 -->

!html(algorhythm/form/map4.html)

<!-- /form:map4 -->

<!-- form:s4 -->

!html(algorhythm/form/s4.html)

<!-- /form:s4 -->

### A. The signal path

```text
senses + waves ─► DIALS ─► SWITCHES ─► THE RULES ─► TRANSFORM (steps) ─► THE MOVE
  143 + 3         122       6 + 18     one function   confidence-gated
```

**Dials** (weights) are continuous: `ping_warn_reach`, `engage_odds`. **Switches** are whole numbers:
`Settings::choice` rounds and clamps, and each site is one `match`, so exactly one function runs. **The rules** are
deterministic: the same seed plays the same game, so two settings are compared on the same seeds. **The transform**
may then move the answer.

<!-- form:s5 -->

!html(algorhythm/form/s5.html)

<!-- /form:s5 -->

### B. How the variables compound

Three kinds of compounding are at work, and they differ in cost.

<!-- form:s6 -->

!html(algorhythm/form/s6.html)

<!-- /form:s6 -->

**Multiplicative choice.** Each switch multiplies the programs available. Today's brain has 6 choices (8, 4, 5, 5, 8 and
4 versions) and 18 on/off capabilities: 25,600 x 2^18, about 10^9.8 programs before a dial is turned. **This cannot be
searched exhaustively, and it is not.** Each version is read against today's defaults, one at a time.

<!-- form:g10 -->

!html(algorhythm/form/g10.html)

<!-- /form:g10 -->

**Dials that mean different things by position.** A dial scales the function a switch chose. `ping_warn_flee` does
nothing unless `ping_style` carries warnings. That is the synthesizer's behavior: a filter knob is silent if nothing
is routed through it. It also has a cost in this method: a dial that does nothing reads as an exact zero, which is
indistinguishable from noise to a fit unless flagged. The fleet now flags exact-zero reads.

<!-- form:g11 -->

!html(algorhythm/form/g11.html)

<!-- /form:g11 -->

<!-- form:b3 -->

!html(algorhythm/form/b3.html)

<!-- /form:b3 -->

**Interactions found by promotion.** A promoted version becomes the baseline, so the next read is conditional on it. A
pair that helps only together is invisible to one-at-a-time reads, unless one of the pair happens to get promoted. This
is the method's largest blind spot, and precisely what the FM analogy says matters most: *some patches are greater than
the sum.* Wide trials and the transform are partial answers. Explicitly testing pairs of switches is a natural next step.

<!-- form:g12 -->

!html(algorhythm/form/g12.html)

<!-- /form:g12 -->

### C. A/B/C/D/E: pings as a worked example

`ping_style` is a five-way rotary switch over how a team communicates. What Paul asked for, each in the functions, is
below. Pings were a single undifferentiated "come here"; now each carries a kind: help, caution, info, warning or
defend.

<!-- form:s7 -->

!html(algorhythm/form/s7.html)

<!-- /form:s7 -->

| Position | Name | Calls | Comes when | Expect it to work when |
|---|---|---|---|---|
| A (0) | `as_built` | the switch `pings` decides; all are help | as built | the baseline: the rules as they stand |
| B (1) | `help` | outnumbered only | a help call within `ping_help_reach` | calls are rare and mean something, unlike the old pings |
| C (2) | `warn` | warnings and cautions, nobody is summoned | a warning moves a tank `ping_warn_flee` away; a caution drops a nearby rally | the army is better spread than massed |
| D (3) | `defend` | only a base under attack | a defense within `ping_defend_reach`, held `ping_defend_hold` times as long | bases decide games |
| E (4) | `all` | whatever it saw: defend, help, warn, caution, info | by each kind | the team uses more information than it loses in chatter |

**Each may lose, and that is fine.** The earlier read showed that a team with no pings beats one where every ping is a
summons. That might mean communication has no value here, or that this one kind of it was bad: **`help` is the test of
the second.** The dials stay in play: if `help` wins at a reach of 60, the fit can find whether 40 is better.

<!-- form:g13 -->

!html(algorhythm/form/g13.html)

<!-- /form:g13 -->

**Combinations that do not work** are expected. `warn` with a large `ping_warn_flee` may scatter a team; `all` with
`roles = three_guards` may leave no one to answer. They run, they read badly, and they are not promoted.

<!-- form:g14 -->

!html(algorhythm/form/g14.html)

<!-- /form:g14 -->

<!-- form:b4 -->

!html(algorhythm/form/b4.html)

<!-- /form:b4 -->

**A person is always answered.** Whatever the bots do among themselves, a human's ping now works, with the kind the
person gives it. Previously, promoting pings off made bots ignore people. A census has no people in it, so this cannot
change a census.

<!-- form:g15 -->

!html(algorhythm/form/g15.html)

<!-- /form:g15 -->

### D. Intuition: a biorhythm sense

`bio` is a switch over wave shape: off, sine, triangle, square or saw. Three waves run in the ratio 23:28:33, each seat at
its own phase, set in time by `bio_period`, and they swing `engage_odds` by `bio_amount`; the same waves are inputs to the
transform.

<!-- form:s8 -->

!html(algorhythm/form/s8.html)

<!-- /form:s8 -->

<!-- form:b5 -->

!html(algorhythm/form/b5.html)

<!-- /form:b5 -->

**A note on the name.** Biorhythm *theory* as a claim about people has been reviewed and found unsupported [11], [12].
Nothing here depends on that theory. To a tank this is an LFO: a slow, deterministic oscillator from the synthesizer's
own kit, varying how bold each tank is over time. It might help by keeping a team's tanks from all making the same choice
at once. The census will say, and it may well say no.

<!-- form:g16 -->

!html(algorhythm/form/g16.html)

<!-- /form:g16 -->

### E. The transform, and multi-step

Each Move the rules decide passes through, if `patch` chooses a slot:

```text
x    = senses (143) ; waves (3) ; the rules' answer (direction 2, distance 1)
y[0] = 0
y[k+1] = y[k] + tanh( A[k] [x ; y[k]] + b[k] )
if y[n].confidence >= patch_confidence:  move += (y[n].across, y[n].down) * patch_reach
```

<!-- form:s9 -->

!html(algorhythm/form/s9.html)

<!-- /form:s9 -->

**Multi-step** means each step reads the steps before: one may propose and the next correct, a chain rather than one
matrix, much as operators in FM feed each other. **At all zeros, nothing changes,** which is the property taken from
residual learning [4], [5]: training starts where the rules are. And it is a **gate, not a blend:** the transform stays
silent until confident, which is "up to the AI net to override if it's confident".

<!-- form:g17 -->

!html(algorhythm/form/g17.html)

<!-- /form:g17 -->

<!-- form:b6 -->

!html(algorhythm/form/b6.html)

<!-- /form:b6 -->

**Only the chosen one runs.** At `patch = 0` no senses are read for it and no time is spent. The same goes for each
ping style and each wave.

<!-- form:g18 -->

!html(algorhythm/form/g18.html)

<!-- /form:g18 -->

**What reads what.** The learned nets in `model` replace the rules entirely, and every slot loses by about 20 a seat. The
transform inherits the rules' strength. We expect that to matter, and it is not yet shown.

<!-- form:g19 -->

!html(algorhythm/form/g19.html)

<!-- /form:g19 -->

### F. The inspector

The Results chapter gains an **Algorhythm** page, drawn from the brain's own `weights.rs`, so it cannot describe a
different brain: the signal path, left to right; each switch as a rotary with its position lit; the waves, plotted; each
dial's movement from before the fleet's first promotion, in doublings; and each transform as a block of 3 outputs by 152
inputs, with bands marking senses, waves, the rules' answer and the steps so far. A step is the "64 by something" block:
it reads like the net's layers, and it is laid out with the same colors. The Net page's matrices are also larger.

<!-- form:s10 -->

!html(algorhythm/form/s10.html)

<!-- /form:s10 -->

![The Algorhythm page, from the real brain](fleet-shots/algorhythm.png)

*Fig. 1. The real brain as of this paper: all switches at version 0 and no transform trained.*

## V. Implementation

<!-- form:map5 -->

!html(algorhythm/form/map5.html)

<!-- /form:map5 -->

| Part | Where | State |
|---|---|---|
| `PingKind` carried by the sim, old clients' pings being help | treadcore-sim | built, tested |
| `ping_style` and seven dials; what each kind does | `commander.rs` | built, tested |
| A person is always answered | `commander.rs` | built, tested |
| `bio`, three waves | `bio.rs` | built, tested |
| Multi-step transform, gate, slots from `CENSUS_PATCHES` | `patch.rs` | built, tested; **no slot filled** |
| Exact-zero flag; a patch asked for only when trained | `treadcore.py` | built |
| Inspector, version tracker | `training.rs`, `fleet-versions.py` | built |
| Training a transform: SPSA over its numbers, a census a step, on the fleet | `treadcore.py`, `patch_run` | built; its start is proven to play the rules' own games (+0.00 ±0.00 over 4 seeds), a large random patch −11.65 ±4.93. **No result yet** |
| Promoting a transform | | **not built:** the game has no file for a slot, so it waits for a person |
| Fleet reads of the new choices | `treadcore.py` | running; too few reads to report |
| Hybrid crucible: the net overrides a scripted tank | crucible `HYBRID=1` | built, tested, on three GPU islands |
| crucible reading treadcore's senses | | **not built:** its arena, senses and net differ |

<!-- form:s11 -->

!html(algorhythm/form/s11.html)

<!-- /form:s11 -->

The trainer is SPSA over the transform's 918 numbers, because a step costs one paired census however many numbers there
are. Each step is noisy, so a step's own reading is not the judge: the finished transform goes in a slot and is read like
any version. crucible cannot train it, because crucible's arena has its own senses and net.

<!-- form:g20 -->

!html(algorhythm/form/g20.html)

<!-- /form:g20 -->

## VI. Results

<!-- form:map6 -->

!html(algorhythm/form/map6.html)

<!-- /form:map6 -->

**The current brains are intact.** With all new layers at their defaults, the nine scenario families read exactly as
before the change, number for number (319/400, 400/400, 326/400, 400/400, 998/1000, 993/1000, 1000/1000, 997/1000,
812/1000). All treadcore tests pass, with 12 new ones in the brain: each kind does what it says; a style hears only what it carries; a
person is answered; a zero patch changes nothing; an unconfident patch changes nothing and a confident one does; a later
step reads an earlier one.

<!-- form:s12 -->

!html(algorhythm/form/s12.html)

<!-- /form:s12 -->

**The new switches are alive.** A smoke test on one Mac, 9 seeds, 900-second games on three maps, against the defaults:

<!-- form:g21 -->

!html(algorhythm/form/g21.html)

<!-- /form:g21 -->

| Trial | Every map | By map |
|---|---|---|
| `ping_style = all` | +2.16 ±2.29 | industry −2.03 ±2.99, island −0.93 ±1.92, naval **+9.43 ±3.19** |
| `bio = sine` | −0.69 ±1.02 | industry +0.90, island +0.07, naval −3.03 |
| `bio = sine`, `bio_amount = 0.8` | +0.24 ±0.65 | industry +0.28, island −0.35, naval +0.79 |
| `engage_odds = 0.9`, for scale | −1.29 ±1.40 | industry +2.52, island −0.58, naval −5.81 |

These show that games change, and no more: the fleet's own first read is 55 seeds, and its bar is two held-out reads of 400.
The naval figure is three seeds. It is worth reading properly, not worth believing yet.

<!-- form:g22 -->

!html(algorhythm/form/g22.html)

<!-- /form:g22 -->

<!-- form:b7 -->

!html(algorhythm/form/b7.html)

<!-- /form:b7 -->

**A trap we fell into.** A first smoke test used 300-second games on one map, and even `engage_odds` read exactly zero: in
five minutes those tanks barely fight. A switch must be judged by full-length games, and an exact zero on a short test
means little.

<!-- form:g23 -->

!html(algorhythm/form/g23.html)

<!-- /form:g23 -->

**Nothing here is a measurement of strength yet.** We do not know that typed pings, intuition or a transform are better
than what they extend.

<!-- form:g24 -->

!html(algorhythm/form/g24.html)

<!-- /form:g24 -->

### A first test of confident overrides

crucible is a separate, fast GPU arena with simple tanks. It was given the same structure: a scripted tank decides, a net reads
the senses and that answer and gives a correction and a confidence, and below zero the gate stays shut. Each population trained
against varied opponents; its best net was then read against the fixed scripted tank.

<!-- form:s13 -->

!html(algorhythm/form/s13.html)

<!-- /form:s13 -->

| Generation | Hybrid win/draw/loss | Plain, from scratch | Hybrid overrides |
|---|---|---|---|
| 24 | 5/89/5% | 5/6/89% | 0.2% |
| 99 | 22/70/8% | 5/4/91% | 9.3% |
| 299 | 37/53/10% | 4/7/88% | 4.6% |
| 1,000 to 2,000, mean | 58/34/8% | not run | about 4% |
| 2,000 to 3,000, mean | 61/32/7% | not run | 4.4% |

With its gates almost always shut, the hybrid ties the rules, as designed; it then gains while overriding on few steps. The rows
to 299 are one 300-generation run of each kind; the later rows are a separate 3,000-generation hybrid run on another seed.

<!-- form:g25 -->

!html(algorhythm/form/g25.html)

<!-- /form:g25 -->

<!-- form:b8 -->

!html(algorhythm/form/b8.html)

<!-- /form:b8 -->

**Limits.** One simple arena and one fixed opponent, which is the very rule the hybrid builds on, so some of the gain may exploit
that rule. Wins level off near 60% from about generation 1,000. Plain islands did eventually reach about 95% against this opponent
after over 100,000 generations, so the advantage shown is mostly how fast the hybrid starts, and where it ends is not shown.
Its nets cannot be moved to treadcore, whose senses differ, and its transform is one step. This supports the design. It does not
show that a transform will help in treadcore.

<!-- form:g26 -->

!html(algorhythm/form/g26.html)

<!-- /form:g26 -->

## VII. Discussion

<!-- form:map7 -->

!html(algorhythm/form/map7.html)

<!-- /form:map7 -->

**Limitations.** One-at-a-time reads miss the interactions the analogy prizes most. A 10^9.8 space is sampled very
sparsely. A census of bots cannot value what a person wants, as pings showed. Every switch position costs seeds, and most
positions so far have read as nothing. And the transform is exposed to overfitting a score, where a person's idea of good
play may be different.

<!-- form:s14 -->

!html(algorhythm/form/s14.html)

<!-- /form:s14 -->

<!-- form:b9 -->

!html(algorhythm/form/b9.html)

<!-- /form:b9 -->

**Future work.** Train a first transform; read `ping_style` and `bio` on the fleet; find why `ladder = hunt_first` plays
identical games; test pairs of switches; per-seat or per-role patches, so that each tank in a team truly takes its own path
through the code; rewritten functions such as `target_pick`; connect crucible.

<!-- form:g27 -->

!html(algorhythm/form/g27.html)

<!-- /form:g27 -->

## VIII. Conclusion

<!-- form:map8 -->

!html(algorhythm/form/map8.html)

<!-- /form:map8 -->

Algorhythm treats a game agent as a patch: many functions by hand, dials and switches set by simulation, a learned stage
that may override when it is sure. The structure is in place and proven silent. What it can actually achieve remains to
be measured.

<!-- form:s15 -->

!html(algorhythm/form/s15.html)

<!-- /form:s15 -->

## Acknowledgment

The design, the synthesizer analogy and the requirements are Paul Richeson's. Implementation and drafting by Claude.

<!-- form:data -->

## Test Data and Simulations

Three sets of measurements stand behind the report. First, the check that nothing changed: the nine scenario families were read with every new layer at its default and compared with their reads before the change, number for number, and treadcore's tests were run, with 12 new ones in the brain. Second, a smoke test on one Mac: 9 seeds of 900-second games on three maps, three seeds a map, each trial against the defaults; an earlier one of 300-second games on one map was set aside when even engage_odds read exactly zero. Third, crucible, a fast GPU arena with simple tanks: each population trained against varied opponents, and its best net was then read against the fixed scripted tank, at generations 24, 99 and 299 of one 300-generation run of each kind, and as means over a separate 3,000-generation hybrid run on another seed.

| Generation | Hybrid: won, drawn, lost | Plain, from scratch: won, drawn, lost | Hybrid overrides |
|---|---|---|---|
| 24 | 5, 89, 5% | 5, 6, 89% | 0.2% |
| 99 | 22, 70, 8% | 5, 4, 91% | 9.3% |
| 299 | 37, 53, 10% | 4, 7, 88% | 4.6% |
| 1,000 to 2,000, mean | 58, 34, 8% | not run | about 4% |
| 2,000 to 3,000, mean | 61, 32, 7% | not run | 4.4% |

!html(algorhythm/form/data.html)

Neither chart is a simulation of a model. Fig. T1 is a replay of the hybrid's wins in the table above, and Fig. T2 a replay of its first three rows for both kinds, drawn left to right. The games behind them are the simulations: crucible's populations played them on the GPU, and the smoke test's 9 seeds were games of treadcore on one Mac. The report's own computed figures are the size of the search, 25,600 times 2 to the 18th, about 10 to the 9.8 programs, and the transform's numbers: 3 outputs by 152 inputs, plus 3 biases, make 459 a step (Pass 3).

<!-- /form:data -->

## References

[1] H. H. Hoos, "Programming by optimization," *Commun. ACM*, vol. 55, no. 2, pp. 70–80, Feb. 2012. https://www.cs.ubc.ca/~hoos/PbO/Literature/Hoos12.bib

[2] J. R. Rice, "The algorithm selection problem," *Advances in Computers*, vol. 15, Academic Press, 1976. https://docs.lib.purdue.edu/cstech/68

[3] F. Hutter, H. H. Hoos and K. Leyton-Brown, "Sequential model-based optimization for general algorithm configuration," in *Proc. LION*, Springer, 2011, pp. 507–523. https://www.springerprofessional.de/en/sequential-model-based-optimization-for-general-algorithm-config/3787338

[4] T. Silver et al., "Residual policy learning," arXiv:1812.06298, 2018. https://arxiv.org/abs/1812.06298

[5] T. Johannink et al., "Residual reinforcement learning for robot control," arXiv:1812.03201, 2018. https://arxiv.org/abs/1812.03201

[6] A. Verma et al., "Programmatically interpretable reinforcement learning," in *Proc. ICML*, PMLR 80:5045–5054, 2018. https://arxiv.org/abs/1804.02477

[7] "Fishtest FAQ," official-stockfish. https://github.com/official-stockfish/fishtest/wiki/Fishtest-faq ; "Sequential Probability Ratio Test," Chessprogramming wiki. https://chessprogramming.org/Sequential_Probability_Ratio_Test

[8] M. Jaderberg et al., "Population based training of neural networks," arXiv:1711.09846, 2017. https://arxiv.org/abs/1711.09846

[9] J. Chowning, "The synthesis of complex audio spectra by means of frequency modulation," *J. Audio Eng. Soc.*, vol. 21, no. 7, pp. 526–534, 1973. https://ccrma.stanford.edu/papers/synthesis-of-complex-audio-spectra-means-of-frequency-modulation

[10] A. Horner, J. Beauchamp and L. Haken, "Machine tongues XVI: Genetic algorithms and their application to FM matching synthesis," *Computer Music J.*, vol. 17, no. 4, 1993. https://labs.sonicfield.org/library/machine-tongues-xvi-genetic-algorithms-and-their-application-to-fm-matching-synt

[11] "Biorhythm (pseudoscience)," Wikipedia. https://en.wikipedia.org/wiki/Biorhythm_(pseudoscience)

[12] T. Hines, review of biorhythm studies, as described in [11]; the original was not read for this paper.

[13] E. K. Burke et al., "Hyper-heuristics: a survey of the state of the art," 2013. https://eprints.nottingham.ac.uk/28281/

[14] H. Liu, K. Simonyan and Y. Yang, "DARTS: Differentiable architecture search," *ICLR*, 2019. https://arxiv.org/abs/1806.09055
