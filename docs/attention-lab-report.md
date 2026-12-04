# Where the Tank Looks: Attention, a Locked Generation, and a World for Every Tank

*Paul Richeson · Lab Report — IEEE Format · 4 December 2026*

Paul Richeson, treadcore.org; Claude Code (Claude Opus 5.5) as the pair, on the Mac. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/report/attention.py` (this report's numbers and figures: every milestone's first layer, a trace's hidden units, and the arithmetic of each design); the data, `docs/attention/data.json`. treadcore at f45bf75, read only; pull requests #3, #4 and #5 were merged this morning. The source Paul gave: Welch Labs, *How DeepSeek Rewrote the Transformer [MLA]* [3]. The reports before it: *Ready before the Fight*, *Taking the House*.

## Abstract

Paul asked three things. Can a generation and its senses be locked, so that work goes into improving them? How do the net's feedback mechanisms adapt, and how would attention change that? And should every tank have a world of its own?

The newest read of orrery answers the first. The world ladder has stood at M0083 for 4 days 8 hours, and the elections have refused 280 candidates in a row. The NEAR home's candidates beat M0083 head to head by 27 to 33 standard errors and on the yardstick by 4.4 to 5.7 z. Every one of them falls under two of M0083's gauntlet floors, C7 and T3. So a generation is already locked in practice, and so are the senses: the 71 inputs use 6,102 of the 6,144 weights that fit beside a second net in 48 KB of shared memory.

The net is a 71-48-48-6 perceptron. It corrects scripted rules through a gate and keeps two numbers of memory. Measured on a trace, 97.5% of its first-layer units sit at +1 or −1, and its memory holds two bits. Its weights grew as mutation's random walk predicts, every group of senses by the same amount, so their sizes cannot say what the net uses; taking a sense away and measuring can.

Attention adapted to a tank makes each thing it senses a token with a bearing, and gives each of four heads one query from the tank itself. DeepSeek's latent attention, with its absorbed matrices, fits the bottleneck crucible actually has, which is the shared-memory budget. It needs 5,370 weights and about 8,200 multiply-adds a step, against 6,000 today, and 64 floats of memory a tank. Ordinary multi-head and multi-query attention do not fit.

Every tank already plays in its own world: 524,288 of them a generation, each with its own pillboxes and their health. The shared pillbox Paul saw is in the films, which draw the followed run's pillboxes under every ghost. Two things the members of a generation do share slow selection, and both can be changed.

*Index Terms*: neuroevolution, attention, multi-head latent attention, permutation invariance, sensor ablation, parallel simulation.

!html(attention/films.html)

## I. What was asked

Paul, 4 December, after "merge 3 4 5 in order" (done at 08:30: three merge commits, 4da7125, 1d82591 and f45bf75, with the two defaults promotions already on main kept) and "i dont want to undo. i want to progress forward":

- "write a lab report. about the newest assessment. look at orrery. tell me. at this point. can we lock in a generation. and sensors. and work on improveing them."
- "Create a lab report. writeup. with explicit details how the feedback mechanisms in our neural net can adapt. how they are chosen to improve in the crucible. in fact. attention is all you need. describe a comparison of the methodologies used currently, with treadcore, neural net, and potential architectural advancements and impliementations."
- On the Welch Labs video: "Adapt it from word use to our specifc of input sensors. we want to varry the values permutations often and test."
- "Each tank gets its own world, in the criciple and gautlets and mazes, in those workds, we want to have them all parallel universes, where the turret and pillboxes are all parallel instanced, they do not share common health, but each each their own universe world health in its instance. We are speeding up learning by allowing many instances, rather than have them all compete in the same instance of shared world."

This report changes no code in treadcore. It reads the queue, the milestones, a trace and the source, and it proposes. Section XII lists what is Paul's to decide.

## II. The newest assessment

| What | Reading at 09:09, 4 December | Source |
|---|---|---|
| the world ladder | M0083 (boburner, generation 177,700), made 30 November 00:49; none since, 4 days 8 hours. 63 milestones came in the 23.3 days before it, 2.7 a day | `elect.tsv`, the milestone cards |
| elections | 280 in a row kept M0083: 273 in the maze home (30 November to 3 December 15:36), 7 in the NEAR home | both homes' `elect.tsv` |
| the maze home's candidates | daily mean gauntlet z −4.1 to −6.1, yardstick z about 0; head to head about 93% draws | `elect.tsv` |
| the NEAR home's candidates | yardstick z +4.35 to +5.66; head to head +27.4 to +33.4 se (win 0.54–0.56, loss 0.08–0.13); gauntlet z −11.4 to −15.6, mean share 0.80–0.81 against M0083's 0.843 | `elect.tsv` |
| the floors they miss | every one under C7, a pillbox from outside its ring (0.27–0.45 < 0.88), and T3, build a base (0.73–0.83 < 0.94); K3, M1, B1 and F3 now and then | `elect.tsv` |
| the islands | calber, whitewolf and boburner, in the NEAR home since 16:02 on 3 December; 7 segments finished in about 15 hours; at least 23 failed from 01:49 to 02:55 on the driver mismatch, restarted at 03:09; whitewolf's 3230 took 3 h 52 min of the 4 h limit | `plan/state.json`, the queue's events |
| a generation's play | 160–194 s before pull request #5, 90–108 s after; the islands take it on their next segment | LR 167 |
| the CPU line (the game's brain, 160 senses) | 38 promotions on main; 86e4bab and 4993005 on 3 December (census +2.34 ± 1.06 and +2.64 ± 1.00); rated flat against the 6 November main, +5.5 to +5.8 from 28 November to 2 December | treadcore's log, `plan/rating.json` |
| the trials (the maze home's 12 generations) | P3's house in 80 runs of 96 with READY (none before); P4's in 15; P5's 68 pillboxes against 32; P1 reaches the refugees, never home | *Ready before the Fight* [4] |

*Table I. orrery's state, read without changing anything. The game still ships M0030 as its Gladiator (13 November).*

The GPU line has not stopped improving. The NEAR home's nets beat M0083 in duels, the thing training pays most for, by about thirty standard errors. What holds the ladder still is the floors. Every NEAR candidate has lost two skills M0083 has: taking a pillbox from outside its ring, and building a base. The floors refuse any loss. Why NEAR's senses cost those two skills is not known. The islands' task files already weight C7 and T3 up to 11 times on calber.

## III. Can we lock a generation, and the senses?

Yes. In practice both are locked already. What is missing is the paperwork that lets improvement be measured against them.

**A generation.** The elections have held M0083 against 280 candidates, so it is the reference whether we name it or not. Locking it means three things:
1. A file with a hash, in a register. Today a GPU champion is 23,064 bytes of bare floats. `tools/nets.py` registers only the CPU's TCNET1 nets, so no M00xx appears in it.
2. M0083 named the *anchor*. Its gauntlet shares are already the floors. Its yardstick, its P1–P5 trials and its sense census (Section IX) become the baseline every change is read against.
3. A *challenger* beside it: the best NEAR candidate, calber's segment 4348 (generation 371,700, yardstick +5.66 z, head to head +33.4 se). It is the reference for the duel, the skill M0083 is beaten at.

Locking does not stop training. The islands keep searching, and a successor must still clear the anchor's floors.

**The senses.** The 71 inputs cannot grow under today's design. A `static_assert` requires two nets of 48 hidden units to fit 48 KB of shared memory: 6,144 floats each, and 6,102 are used. Locking them means three things:
1. The layout of Table III, by index and meaning.
2. The flags whose meanings feed it: CLEARANCE, `NEAR_RANGE` 4, READY and `ROUTE_NEAR_ONLY`.
3. `crucible.cu` pinned by a version change, brain-3. Each segment ships the live source today. That is how READY and the route's speedup reach the islands this morning without a version change. It is also how CLEARANCE changed what the route senses report on 3 December without changing the layout.

**What stands in the way.**
1. No NEAR net has held C7 and T3.
2. The live source ships with every segment.
3. GPU nets have no versioned file format; TCNET2 is unit U4, not done.
4. "A generation" means two things: the GPU net has 71 senses and the game's CPU net has 160. They share no election until U2 to U6.
5. The islands lost a night to the driver and one segment to the 4-hour limit.

**Two senses worth deciding before the lock.**
- Inputs 27 to 29 give the enemy's armour and the sine and cosine of its bearing at any range, through walls and trees (`crucible.cu`:945–953). The rays see the enemy only within 10 tiles, and not deep in a forest. The net has a compass to its enemy that the game's player does not.
- Crates, depots, ore and pellets are not sensed at all. They reach the net only through the route's goal.

**Recommended.** Lock M0083 as the anchor and calber 4348 as the challenger, and the 71 senses as they are, now. Improvement then goes three ways at once: measure what each sense is worth (Section IX), win back C7 and T3 in the NEAR home, and try the attention net on one island (Sections VII–VIII).

## IV. The net as it runs today

!html(attention/fig-today.html)

*Fig. 1. One step of crucible's NEAR build (0.1 s): 71 senses, two layers of 48, six outputs, the gate, and the loops around it. The saturation figures are measured in Section V.*

The net is a multilayer perceptron with no attention, 71 → 48 → 48 → 6, with tanh after every layer (`crucible.cu`:1005–1034). That is 6,102 weights and 6,000 multiply-adds a step.

It is *hybrid*. The scripted rules decide first, and their turn, throttle and fire are three of its inputs. The net answers with a correction for each and a gate. If the gate is open (`out[3]` > 0), the tank does clamp(rules + correction). If it is shut, the tank does the rules alone (`crucible.cu`:1282–1311). The turn is a heading error of out·π. The throttle has no reverse. Fire needs a ready gun, no own shell in flight, and a shell.

| Inputs | What | Kind |
|---|---|---|
| 0–23 | 12 rays, every 30°: the nearest wall, pillar or tank (to 40 tiles), and the enemy on that ray (within sight, 10) | raw, egocentric |
| 24–31 | own speed, armour, gun ready; the enemy's armour, the sine and cosine of its bearing (at any range), its shell's nearness; a constant 1 | raw; 27–29 unseen too |
| 32–34 | the rules' turn, throttle and fire | computed: the script or the errand |
| 35–46 | 12 pillbox rays: a live pillbox not its own, on that ray | raw |
| 47–54 | the nearest live pillbox: bearing, nearness, its reload, its health, "it has you"; own shells and reload | one fixed slot |
| 55–61 | the route: the waypoint's bearing, the route's length, the goal walled off; three arcs, the share of 1.5 s it can drive left, straight and right | computed: search on a 32×32 grid |
| 62–63 | the two memories, the net's own `out[4..5]` from the step before | the loop |
| 64–70 | NEAR: five whiskers (the clear share of 4 tiles at −90° to +90°), the route's bend, the waypoint's distance | computed |

*Table III. The 71 senses (`crucible.cu`:918–1001, 1219–1288). There is no variable-size set: one enemy, one pillbox, and rays.*

**The feedback mechanisms around the net**, each step:
1. **Memory**: `out[4..5]` comes back next step as inputs 62–63, written even while the gate is shut.
2. **The rules' errand** steers along the route to its goal: the enemy, a pillbox (stopping in the gun's reach to shell it), or a point. Under `GUARD_FIRST`, an enemy that is seen, in reach and in a clear line is fought first.
3. **The watchdog** (ANTI_SPIN): if a net-made spin holds the tank on the spot for 1.5 s, the gate is held shut for 2 s.
4. **READY**: low on armour or shells before a standing pillbox, and out of a fight, the route's goal becomes the depot until it is ready again.
5. **The route** is cached per tank and rebuilt only when it can have changed.

Treadcore's `OneNetBrain` runs the same net and loops in the game, its forward pass matching the GPU's to 2.83×10⁻⁷. It pads the NEAR inputs with zeros, and its champion "plays but does not yet fight" (SPEC-BRAIN-2).

## V. What the net does with its senses

Four measurements, all from files on the Mac.

**The hidden units are switches.** Trial 0028 traced M0083 on P4 for 8 runs. Every fifth step was read, 1,292 steps in all. At those steps, 97.5% of the first layer's 48 units and 98.5% of the second's sat beyond ±0.99, and the median first-layer sum before the tanh was 77. M0020 read 93.4%, 96.2% and 31. On run 0 an average of 1.06 first-layer units changed sign a step. The net works as a threshold net: 48 yes-or-no answers, of which about one changes each tenth of a second.

The check that this is the net that played: the memory it computes at each step equals the memory the trace recorded as the next step's input, to 7×10⁻⁶ over 2,147 steps.

**The memory is two bits.** Inputs 62 and 63 sat at ±1 in 98.6% of 6,447 steps, and all four of their sign patterns occur.

!html(attention/fig-senses.html)

*Fig. 2. Each of M0083's 64 inputs: the norm of the 48 first-layer weights that read it (blue), and M0025's (grey), the first net with all 64. Hover for each input. NEAR's 7 came after M0083, which is widened with zeros for them.*

**Every sense's weights are about the same size.** Inside each group the bars are nearly level. Rays, body and rules run about 90 to 135, the world 60 to 85, and route, arcs and memory 45 to 65. The last three groups started at zero at M0025 (7 November).

!html(attention/fig-drift.html)

*Fig. 3. Each group's norm per input at every milestone, M0001 to M0083, by the day it was made (one scale). All seven rise together. The early teeth are milestones of different islands' lines, made hours apart.*

**They grew as mutation alone would grow them.** Mutation adds Gaussian noise of σ 0.03 to every weight of every child, and nothing pulls a weight back. A weight on a child's line of descent therefore wanders as σ√k after k mutations. The route, arc and memory columns started at zero on 7 November. By 30 November they stood at 8.1 to 8.8 per weight. Twenty-three days at about 30 s a generation is some 66,000 generations on one island, and σ√66,000 is 7.7. The parent links do not give an exact count, because a line crosses islands and an elite skips its mutation, so this is the order of the thing, not a fit. The second sign is between milestones. Since M0050, every group has moved by nearly the same amount per weight (the cards' `moved`; M0083 against M0082, 3.56 to 3.84 in every group). Over the 64 milestones with 64 inputs, the median spread between groups is 16%. Selection decides which way a weight goes, but mutation sets how far, and the norms carry only the second.

So nothing in the weights' sizes says which senses M0083 uses. Section IX measures it the way that can: take a sense away and read what is lost. The same finding constrains attention. A dot product of drifting weights grows without bound, and a softmax of large numbers picks one thing and ignores the rest. In an evolved attention net, how sharply a head looks must be a gene of its own, with its keys and queries normalised [12] (Section VII).

## VI. How the crucible chooses

| Step | As built (`crucible.cu`) |
|---|---|
| the population | 2,048 nets, one CUDA block each; 256 threads a block, one run each: 128 duels of up to 1,200 steps, and 4 warps (128 threads) of task runs |
| a member's opponent | one a generation, for all its duels: 50% a scripted bot (aim 0.05–0.6, stand-off 4–9, one of six styles), 20% a ladder milestone (`--lad 0.2`), 30% the hall of fame (half the time one of its newest 16) |
| the dice | each duel's arena from the seed, the generation, the member and the thread; each task warp's file the same for every member, its dice the member's own |
| a duel's pay | hits given − hits taken + 2 a win − 2 a loss − 1 a draw (`--draw -1`) + 0.5·aim + 1 a kill + 0.25 a pillbox taken + 0.02 a 10 s held |
| a task's pay | 3 a pass, progress along the route (−1 to 1), hits, captures, holds, kills, stages, ammunition, pellets, ore |
| a member's fitness | the mean of its 256 runs |
| the next generation | the 16 best copied as they are (and scored again); every other child one parent drawn evenly from the best quarter (512), plus Gaussian noise of σ 0.03 on all 6,102 weights; no crossover; σ fixed |
| the hall of fame | the champion every 5 generations, 4,096 kept; other islands' champions imported and migrated |
| a milestone | the champion beats the newest milestone by more than 2 se, holds every gauntlet floor, reads −2 or more on the yardstick, and clears the bar on the weighed gauntlet or the yardstick |

*Table IV. One generation, and how a champion becomes a milestone (orrery `tools/plans/treadcore.py`).*

This is the genetic algorithm Such et al. [18] showed can train deep nets for control: truncation selection, Gaussian mutation, an elite, no crossover.

The net adapts at three timescales, and the crucible chooses at only one of them.

**Within a step**, today's net adapts by its gate alone. `out[3]` is the one place where what the tank sees decides how its parts combine: the rules alone, or the rules corrected. Every other weight is fixed for the run. The 48 switches of Section V are the net's whole description of the moment.

**Within a run**, it adapts by its loops: two bits of memory, the route's cache, READY's state and the watchdog's timers. Except the memory, these are the rules' loops, written by hand.

**Across generations**, the crucible adapts the genes, and this is where a mechanism is *chosen*. A child differs from its parent in all 6,102 weights at once. It survives if the mean of its 256 runs puts it among the best 512 of 2,048. Nothing gives credit to one weight, one unit or one loop. A change to the gate's weights is judged together with the noise in 6,101 others, and on one draw of opponent. That has a consequence for attention. Each kind of sense is read by one shared projection, used by every token of that kind, and a weight that acts in many places each step changes the fitness more each time it mutates. Few, shared weights are what evolution selects well. This is an argument, not a measurement.

## VII. Attention, in a tank's terms

The video [3] explains attention for words. Table V carries each step over to a tank's senses.

| In the video (words) | For the tank (senses) |
|---|---|
| a token: a word fragment | a thing sensed: a ray, a whisker, an arc, the enemy, the nearest pillbox, the waypoint, a moment remembered |
| the embedding, 768 numbers | a token's features (1 to 6 numbers), projected to a latent of 8, one projection a kind |
| position | bearing: every token has one, relative to the hull (the enemy's and the pillbox's are inputs already; a ray's is its slot × 30°) |
| queries and keys; their dot products | the tank's own state (11 numbers: armour, shells, the rules' three, the memories, …) makes each head's query; each token is a key |
| the 9×9 attention pattern, masked to its lower triangle | one row: one tank asking about 31 tokens. The video's KV-cache insight, that only the newest row is needed, is the whole of our case |
| the mask: no peeking at the next word | a sight mask: a token the tank cannot sense (an enemy beyond 10 tiles or deep in trees, a pillbox that is not there) gets a score of −∞ |
| ÷√d and the softmax | a temperature a head, as a gene in a range, over normalised queries and keys: drift (Section V) cannot then harden it into an argmax |
| the values, summed by the pattern | what a head reads: Σ_j a_hj c_j, 8 numbers |
| heads that specialise (modifiers, repeats) | heads free to specialise: one might track threats, one the way, one the resupply. Whether they do is for the crucible to find |
| W_O over the stacked heads | the first layer's columns, which read the four heads' 32 numbers |
| the KV cache | memory: the last 8 summaries, one each 0.5 s, kept as tokens: 4 s of past |
| multi-query, grouped-query | one key and value projection shared by every head |
| multi-head latent attention, with absorption | one 8-number latent a token, shared by every head; each head's key up-projection folded into its query, and each value up-projection into the first layer |
| RoPE, rotary positions (the video's note 5) | rotation by bearing: each pair of a latent turned by θ_j, 2θ_j, 3θ_j or 4θ_j, so a query can mean "something 30° to my left" |

*Table V. The video's attention carried over to the tank.*

**The weights come from the data.** The video's phrase for the step that matters is "a neural network where the weights are controlled by the data itself". Today's net weighs a pillbox ray the same whether the tank is fleeing, mending or sieging. The gate alone switches on the situation. Under attention, a head's weights over its tokens are recomputed every step from what the tank sees and what it is: a_hj = softmax_j(t_h q̂_h · ĉ_j). This is the within-step feedback the MLP lacks. The genes decide what a query and a key mean. The scene decides, each tenth of a second, where the tank looks.

**Why the latent, for us.** DeepSeek compressed keys and values into a shared latent to shrink the KV cache. The cache's memory reads were their bottleneck: 4 MB a token for DeepSeek-R1, 70 KB with MLA. Our context is short (31 tokens) and the cache is small either way (Fig. 4). Crucible's bottleneck is the 48 KB of shared memory that holds a member's weights and its opponent's, read by all 256 threads every step. The latent serves that budget. Every head reads one shared latent of 8 per token. Each kind of sense has one projection however many tokens it has. The up-projections cost nothing, because they are absorbed.

**Absorption is free under evolution.** DeepSeek trains the factors and multiplies them once after training: the score q_h·(U_h c_j) = (U_hᵀ q_h)·c_j, so U_hᵀ Q_h is stored as one matrix. Crucible has no gradient, so it never needs the factors. It evolves the absorbed matrix A_h = U_hᵀ Q_h directly, and the first layer's columns stand for W_O·U_v. What DeepSeek saves at inference, a neuroevolved net saves from the start.

## VIII. The designs compared

!html(attention/fig-cost.html)

*Fig. 4. Each design for the same 71 senses: weights (against the 6,144 that fit beside a second net), multiply-adds a step, and floats kept a tank. Counted from the shapes, not timed. The latent design includes its normalised queries and keys.*

| Design | Order of senses | Weights on data | Memory | Fits 48 KB | Evolved before |
|---|---|---|---|---|---|
| today: the MLP, fixed slots | fixed: a slot is a meaning | the gate only | 2 floats (2 bits, Section V) | yes, 6,102 | this crucible |
| Deep Sets [5]: one shared reader, summed | any order | no | none | yes | — |
| multi-head attention [1] | any order | yes | 512 floats | no, 7,478 | self-attention, yes [8] |
| multi-query [6] / grouped-query [7] | any order | yes | 128 floats | no, 6,470 | — |
| **latent, absorbed (MLA [2]), proposed** | any order | yes | 64 floats | **yes, 5,370** | its parts, yes [8], [9] |
| Perceiver [10]: a few latents read the inputs | any order | yes | in its latents | not counted | — |
| AttentionNeuron [9]: a neuron a sensor | inputs may be shuffled mid-run | yes | in its latents | not counted | evolution strategies, on some tasks |
| relational and entity nets [11], [13] | any order | yes | recurrent | far larger | gradient |
| gated transformer memory [14] | any order | yes | long | far larger | gradient |

*Table VI. The methods, today's and the candidates. "Evolved before" means trained without gradients in the work cited.*

Tang, Nguyen and Ha [8] evolved a self-attention agent with CMA-ES. Its attention chose which few patches of the screen to look at, and the bottleneck made it small enough to evolve. Tang and Ha [9] gave each sensor input its own copy of a shared neuron and joined them by attention, so the input order could be shuffled during an episode without harm. Both are close to what is proposed here: few weights, shared readers, attention as the bottleneck.

**The proposed net, ATTEND.** These are the equations behind Fig. 5. Every weight is a gene under Table IV's mutation, with no new machinery.

1. Tokens. A token j of kind κ has features x_j and bearing θ_j: c_j = R(θ_j)(P_κ x_j + e_κ). P_κ is 8 × f_κ, e_κ is 8, and R turns the latent's four pairs by θ, 2θ, 3θ and 4θ. There are six kinds: the ray, with 3 features (wall, enemy, pillbox); the whisker; the arc; the enemy (4); the pillbox (6); and the waypoint (6).
2. Memory. Every 5 steps, the mean of the heads' reads is pushed into a ring of 8, kept as tokens of a seventh kind, turned by their age.
3. Queries. Head h: q_h = A_h s + a_h, where s is the tank's 11 own values and A_h is 8 × 11 (absorbed).
4. Attention. a_hj = softmax_j(t_h q̂_h · ĉ_j) over the 23 sensed tokens and the 8 remembered ones. The hat is unit length. A token not sensed is masked. t_h is a temperature gene a head.
5. Reads. z_h = Σ_j a_hj c_j.
6. The tail is today's. h₁ = tanh(W₁[s; z₁; …; z₄] + b₁), with W₁ 48 × 43, then 48, then 6 outputs: turn, throttle and fire corrections, the gate, and two memories.

!html(attention/fig-attend.html)

*Fig. 5. ATTEND: 31 tokens a step, an 8-number latent each, a query a head from the tank itself, and today's tail.*

What it changes:
- A ray's lesson is every ray's. One projection reads all twelve, where today 24 ray inputs have 1,152 first-layer weights, each slot learning its own copy of "a wall ahead".
- The order of the tokens cannot matter: the softmax sums over them. A rotation of the ray slots is a test the MLP must fail and ATTEND cannot (Section IX).
- A new sense is a new kind of token: crates with 4 features cost 40 weights, not 4 × 48 = 192. The ceiling that froze the senses at 71 lifts by some 770 weights.
- It costs about 8,200 multiply-adds a step against 6,000. The net's share of a generation's time has never been timed. The bound from LR 167 is that net and world together are at most 55% of it, and the route at least 45%.

## IX. Senses varied often, and tested

"We want to vary the values, permutations often and test." Every test below reads the locked anchor on the gauntlet and P1–P5, with each variant and the anchor on the same dice, run for run. A difference is reported with its standard error, as the census does. E1 to E4 do not train. They run on one island between segments, never during one: the night of 3 December showed what sharing a card with a segment costs.

| Test | What is varied | What it answers |
|---|---|---|
| E1, the sense census | each group, then each input: zeroed; held at its mean over a trace; frozen 1 s stale | what M0083 uses; Section V shows that the weights cannot say |
| E2, values | noise, scale and offset a group, within ranges Paul sets; a delay of k steps; sight 10 → 8 or 12; NEAR's 4 tiles → 3 or 5 | how far each sense can be wrong before the anchor fails; which ranges matter |
| E3, permutations | the ray slots turned by 30°·k; left and right mirrored (rays r and 12 − r, whiskers, arcs, sines negated) on mirrored maps; the slots shuffled | prediction, written before the test: the MLP fails a turn and a shuffle, and passes a mirror only if it learned symmetry; ATTEND passes all three by construction |
| E4, new senses | crates, depots and ore as tokens; the enemy's compass (27–29) masked by sight | what a sense is worth, by adding it |
| E5, in training | E2's values and E3's permutations drawn afresh in every run [15] | a net that cannot lean on one layout or one calibration |

*Table VII. The tests, in order. E1 to E3, and E4's compass, need nothing built but a switch on the inputs. E4's new senses and E5 need ATTEND: the MLP has no room for another sense.*

## X. A world for every tank

| Place | Each its own world? | Where |
|---|---|---|
| training | yes: `Arena w` is a local of each thread; pillboxes, their health and owners, crates, ore and the depot's stock are each run's own | `crucible.cu`:2433, 1884–1959 |
| shared memory | holds the two nets' weights (read only) and the score counters, no world | `crucible.cu`:2394–2425 |
| the gauntlet, crucible's and treadcore's | yes: a fresh world a run | `crucible.cu`:2804–2836; `learn.rs`:1086 |
| the mazes, P1–P5 | yes: a thread and a fresh world a run; run k on the same dice for every generation | `crucible.cu`:2737–2745 |
| inside one duel or run | shared on purpose: the learner and its foe or guard contest the same pillboxes. It is the fight | `crucible.cu`:1529–1545 |
| treadcore's game | shared on purpose: one world holds every player and pillbox; it is the multiplayer game | `treadcore-sim` |
| **the films** | **no: one set of pillboxes, the followed run's, under every ghost** | `montage.py`:31, `gen_trial.py`:409–476 |

*Table VIII. Where tanks share a world.*

!html(attention/fig-worlds.html)

*Fig. 6. Left, a generation as crucible plays it: a block a member, a thread a run, each its own world (six members of 2,048 shown, eight runs of 256). Right, the films: one health bar a pillbox today, and a bar for each universe as proposed.*

The parallel universes Paul asks for are how crucible has always worked. It runs `play<<<2048, 256>>>`: 524,288 worlds a generation, none sharing a pillbox, a crate or a health. After pull request #5 that is about 4,850 runs a second on boburner and 5,800 on whitewolf. It is the same idea as GPU simulators built for learning [16]: many small worlds, one per thread.

The shared pillbox is the films'. `montage.py` says so: "The pillboxes are the followed duel's." It draws the crowd of ghosts, at Paul's request of 4 November, "a crowd of tanks on the same map because the pill boxes dont move", over one run's pillboxes. A ghost's shells change nothing on the screen. When the followed tank takes a crate or a pellet, it vanishes from under every ghost at once.

Three changes follow, in the order of their cost:
1. **The films draw every universe.** Under each pillbox, a thin health bar for each run drawn (Fig. 6, right), and each run's own crates and pellets. Or, for a few runs, a grid of small worlds side by side. This is orrery's work, with no change to training.
2. **The members compare like with like.** Two things are shared too little. Each member's duels are played on dice of its own. And one opponent is drawn per member per generation, so a member that drew a weak scripted bot is scored against a different test from one that drew a hall-of-fame net. Under truncation selection that luck is selected for. Common random numbers fix both: duel k on the same arena and against the same opponent for every member of a generation, as the task warps already do for their files. The measure first: score one population twice on two seeds, and take the rank correlation of the two scorings. That is how reliably selection picks today, and again with the change. It takes minutes on one card, between segments.
3. **More universes, or better ones.** A member's fitness is the mean of 256 runs, so its noise falls as 1/√256. Whether 256 runs for 2,048 members beats 128 runs for 4,096 is a question the same rank-correlation measure answers. Faster generations (pull request #5) already bought 44% more of them a day.

## XI. The plan, in order

1. **Lock** (no GPU time). Register M0083 and calber 4348: a hash, the card, and an entry in `tools/nets.py`, which learns GPU milestones. Write the 71 senses of Table III into treadcore's SPEC-BRAIN-2 as "SENSES-71", in a pull request. The version change that pins `crucible.cu` is brain-3.
2. **Measure the anchor**: E1, then E2 and E3 (Table VII), on one island between segments; each result a difference ± se on the same dice.
3. **Selection's reliability**: the rank-correlation measure, then common random numbers behind a switch (on by default, as the house's rule asks, once the gauntlet reads the same).
4. **Win back C7 and T3** in the NEAR home. The islands' task files already weight them; E1 on a NEAR candidate says which of NEAR's 7 senses cost them.
5. **ATTEND as a home of its own** (`R_ATTEND`, H 48), on one island for a week, against the NEAR home on the others. A new shape cannot start from M0083's weights exactly. It can start from M0083's tail (its second and third layers, and the first layer's columns for the tank's own 11 values), with the attention path's columns at zero. That is how the 55 → 64 widening started at M0025, but with the slot senses dropped it is not byte for byte. Read at equal generations: the gauntlet, the yardstick, E3, and the time a generation takes.
6. **QK-norm, temperature genes, and a pull on the weights**: a mutation that shrinks weights a little each generation, or a σ per group of genes that itself evolves [17]. These are numbers, so their ranges are Paul's.
7. **The films**: each universe's pillboxes.

## XII. Paul's to decide

1. M0083 as the anchor and calber 4348 as the challenger, or others.
2. The 71 senses locked as they are; and whether the enemy's compass (27–29) stays, unseen, in the lock.
3. Brain-3: a version change that pins `crucible.cu` for the islands.
4. The ranges for E2's variations and for the new temperature and shrinking genes (only Paul decrees numbers in RANGES).
5. One island for ATTEND for a week: a third of GPU training.
6. crate_reach: auto mode promoted 2.5 (4993005, 3 December), while the backlog listed it as Paul's.

## XIII. What is not known

- What M0083 uses: E1 has not run.
- Whether ATTEND trains better, faster or at all: nothing here is measured beyond the arithmetic of Fig. 4.
- The net's share of a generation's time: never timed alone, and at most 55%.
- Why the NEAR home's nets lose C7 and T3.
- How reliably selection picks today.
- How each thread's world splits between registers and local memory (`-Xptxas -v` would say).

## References

[1] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, "Attention is all you need," in *Proc. NeurIPS*, 2017, arXiv:1706.03762.

[2] DeepSeek-AI, "DeepSeek-V2: A strong, economical, and efficient mixture-of-experts language model," arXiv:2405.04434, 2024.

[3] Welch Labs, "How DeepSeek rewrote the Transformer [MLA]," video, YouTube, 5 March 2025. https://www.youtube.com/watch?v=0VLAoVGf_74

[4] orrery, *Ready before the Fight*, lab report, 3 December 2026; treadcore LR 166 and LR 167.

[5] M. Zaheer, S. Kottur, S. Ravanbakhsh, B. Póczos, R. Salakhutdinov, and A. Smola, "Deep sets," in *Proc. NeurIPS*, 2017, arXiv:1703.06114.

[6] N. Shazeer, "Fast transformer decoding: One write-head is all you need," arXiv:1911.02150, 2019.

[7] J. Ainslie, J. Lee-Thorp, M. de Jong, Y. Zemlyanskiy, F. Lebrón, and S. Sanghai, "GQA: Training generalized multi-query transformer models from multi-head checkpoints," in *Proc. EMNLP*, 2023, arXiv:2305.13245.

[8] Y. Tang, D. Nguyen, and D. Ha, "Neuroevolution of self-interpretable agents," in *Proc. GECCO*, 2020, arXiv:2003.08165.

[9] Y. Tang and D. Ha, "The sensory neuron as a transformer: Permutation-invariant neural networks for reinforcement learning," in *Proc. NeurIPS*, 2021, arXiv:2109.02869.

[10] A. Jaegle, F. Gimeno, A. Brock, A. Zisserman, O. Vinyals, and J. Carreira, "Perceiver: General perception with iterative attention," in *Proc. ICML*, 2021, arXiv:2103.03206.

[11] V. Zambaldi *et al.*, "Deep reinforcement learning with relational inductive biases," in *Proc. ICLR*, 2019, arXiv:1806.01830.

[12] A. Henry, P. R. Dachapally, S. Pawar, and Y. Chen, "Query-key normalization for transformers," in *Findings of EMNLP*, 2020, arXiv:2010.04245.

[13] O. Vinyals *et al.*, "Grandmaster level in StarCraft II using multi-agent reinforcement learning," *Nature*, vol. 575, pp. 350–354, 2019.

[14] E. Parisotto *et al.*, "Stabilizing transformers for reinforcement learning," in *Proc. ICML*, 2020, arXiv:1910.06764.

[15] J. Tobin, R. Fong, A. Ray, J. Schneider, W. Zaremba, and P. Abbeel, "Domain randomization for transferring deep neural networks from simulation to the real world," in *Proc. IROS*, 2017, arXiv:1703.06907.

[16] V. Makoviychuk *et al.*, "Isaac Gym: High performance GPU-based physics simulation for robot learning," in *Proc. NeurIPS Datasets and Benchmarks*, 2021, arXiv:2108.10470.

[17] H.-G. Beyer and H.-P. Schwefel, "Evolution strategies: A comprehensive introduction," *Natural Computing*, vol. 1, pp. 3–52, 2002.

[18] F. P. Such, V. Madhavan, E. Conti, J. Lehman, K. O. Stanley, and J. Clune, "Deep neuroevolution: Genetic algorithms are a competitive alternative for training deep neural networks for reinforcement learning," arXiv:1712.06567, 2017.
