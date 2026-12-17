# The Cards Search, the CPUs Learn: One Shape for the Senses, Evolution in the Real Game, and Only a Credited Net Goes Back

*Paul Richeson · Lab Report — IEEE Format · 17 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: *Halfway to One Net* [1], which brought crucible's net into treadcore; *Eight Named Minds* [2], where the Duelist and the bridge began; *A Difficulty for Promotions* [3], the bar a generation must pass; *One Switch, Eight Slots* [4], the Pi rack whose boards now learn. This is a working report: its results section keeps a line for every judged run, and the sections on CPU speed stand open.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(cpu-evolution/form/seal.html)

**TL;DR.** The net's senses are now computed once, in crucible's 71-input shape, at no measurable cost, and the fleet's CPUs now evolve the net in the real game: the first trial made 11 new nets in 70 minutes on 20 machines. A net goes back to the cards only when 384 held-out seeds credit it.

**Question.** How can the CPUs, which alone can run the real game, improve the net the cards evolve, and send back only a net that is truly better?

**Summary.** By 17 December the rules search had found nothing for 51 hours, and crucible's nets had not been played in the real game since 3 December. Treadcore read the nets' senses in three layouts, and the newest net played with seven of its 71 senses at zero; they are now computed once, in crucible's shape, and a 48-seed census reads −0.93 ± 0.69 new against −1.21 ± 0.85 old, inside the noise. A sweep of the duel gate rose from −2.18 ± 1.18 at the trained gate to −0.63 ± 1.37 when the net took only the fights it was surest of: the net loses most fights it takes, so it must learn. The CPUs now evolve it by antithetic pairs on the same seeds, σ = 0.05, η = 0.02, 16 pairs a center; a pair took 25 s on macmini and about six minutes on a Pi, and the fleet finished 210 pairs in an hour. Runs are judged seed by seed on 384 held-out seeds, and a credited net goes to every island as a migrant. The first judgment, and the CPU's speed, are still to come; nothing yet has shown a net better than the rules. The first run, 29 centers in three hours, gained +0.76 against a paired error of 0.91 on 384 held-out seeds: not credited, and the loop began again from the cards.

!html(cpu-evolution/form/films.html)

<!-- /form:front -->

**Abstract.** A home fleet trains the brain of a tank game, treadcore, in two ways: its CPUs search the numbers of a hand-written rules brain, and its graphics cards (GPUs) evolve small neural nets in a simpler arena of their own, crucible. By 17 December 2026 the rules search had found nothing for 51 hours, and crucible's nets had not been played in the real game since 3 December. This report finds three causes and builds three fixes. Treadcore read the nets' senses in three layouts, and the newest net played with seven of its 71 senses at zero; the senses are now computed once, in crucible's own shape, and a census shows the change costs nothing measurable. A sweep of the net's confidence gate shows the net loses most fights it takes, so the gap is learning, not tuning. And the CPUs, which alone can run the real game, now improve the net there by evolution strategies, in jobs that fit a Raspberry Pi as well as a large machine; a net goes back to the cards only when held-out games credit it. The first trial made 11 new nets in 70 minutes on 20 machines. Its judgment, the expectations for each kind of generation, and the CPU's speed are kept here as they come.

*Index Terms*: evolution strategies, neuroevolution, antithetic sampling, common random numbers, Raspberry Pi, GPU, fleet computing, game AI, treadcore, crucible.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our computers teach a toy tank how to fight. The fast picture cards train little tank brains in a practice arena of their own. But for two weeks nobody tried those brains in the real game, and the real game counted the brain's senses a different way, so some of its senses were blank. We fixed that, so the brain now sees the same world in both places. Then we taught the ordinary computers, even the tiny ones in the rack, to make the brain better inside the real game: they nudge it a little one way and a little the other way, play the same games with each, and lean toward the side that did better. A brain goes back to the cards only after a fair test says it really got better. (Figs. P1 and P2.)

!html(cpu-evolution/form/pass1.html)

**For everyone.** The fleet trains treadcore's brain in two ways. Its CPUs search the numbers of a hand-written rules brain, and that search had found nothing for 51 hours. Its four graphics cards evolve small nets in crucible, a simpler arena, and the bridge that plays those nets in the real game had been dark since 3 December. Treadcore read the nets' senses in three layouts, so the newest net played with seven of its 71 senses at zero; the senses are now computed once, in crucible's shape, at no measurable cost. A sweep of the net's confidence gate shows it loses most fights it takes, so it must learn, not be tuned. So the CPUs, which alone run the real game, now evolve the net there, in jobs that fit a Raspberry Pi, and a net goes back to the cards only when held-out games credit it. (Figs. P3 and P4.)

!html(cpu-evolution/form/pass2.html)

**For the engineer.** A job is an antithetic pair: with noise ε drawn from a seed, it plays θ + σ × s × ε and θ − σ × s × ε, on the same seeds, and returns the Gladiator's two seat scores, F plus and F minus. The center θ is the net's 6,102 weights, σ = 0.05 is the noise size, and s holds each layer's spread of weights, multiplied weight by weight. Every n = 16 pairs, the center moves: θ becomes θ + η·s·g ÷ rms(g), with g = Σ uᵢ·ε, where u is a pair's centered rank, F plus minus F minus, from −0.5 to +0.5, rms(g) is the root mean square of g, and η = 0.02 is the step. A run is judged seed by seed: for each held-out seed, δ is the last center's score minus the first's; the gain is the mean of δ, its error is se = sd(d) ÷ √N over N = 384 seeds, where sd is the standard deviation, and a net is credited when the gain is more than se. (Figs. P5 and P6.)

!html(cpu-evolution/form/pass3.html)

<!-- /form:passes -->

## I. Two learners, and why neither was moving

<!-- form:map1 -->

!html(cpu-evolution/form/map1.html)

<!-- /form:map1 -->

The fleet has two learners. The first is the rules brain: about a hundred numbers (how far to chase, when to retreat, how much ore is enough) searched by "weights" jobs on every CPU. A change becomes a generation only when held-out games put it 2.50 standard errors above today's brain. Generation 70 passed on 14 December; on 17 December the bar had stood unmoved for 51 hours, at its easiest, and the planner's health check said: "the brain itself needs a change."

<!-- form:s1 -->

!html(cpu-evolution/form/s1.html)

<!-- /form:s1 -->

<!-- form:b1 -->

!html(cpu-evolution/form/b1.html)

<!-- /form:b1 -->

The second learner is crucible: four graphics cards, each an island of 2,048 nets that play duels against the hall of fame, breed the best and mutate the rest. Each island runs about 19 segments a day, of about 74 minutes each. Its champions are nets of 71 inputs, two hidden layers of 48, and 6 outputs: 6,102 weights. The bridge is meant to carry each new champion into treadcore as the Gladiator (style 17), a seat that lets the net take the fights it is confident of and leaves the rest to the rules, and to read it in the real game. That bridge had been dark since 3 December.

<!-- form:g1 -->

!html(cpu-evolution/form/g1.html)

<!-- /form:g1 -->

## II. One shape for the senses

<!-- form:map2 -->

!html(cpu-evolution/form/map2.html)

<!-- /form:map2 -->

Paul, 17 December: "Is there a way to do this without adding more sensors? In fact, crucible and treadcore sensors and input data should be the same size and shape."

<!-- form:s2 -->

!html(cpu-evolution/form/s2.html)

<!-- /form:s2 -->

The bridge waited for a function, `near_senses`, in one file of treadcore, and the newest nets' seven NEAR senses (five short whiskers and the bend of the route ahead) were never computed in the game. Treadcore had three layouts of senses: 160 for its own learned nets, 35, 55 or 64 in the bridge, and crucible's 71. Two copies of the same senses disagreed on 6,218 of 35,292 ray readings, 96% of them because one let a ray pass over water and the other did not.

<!-- form:g2 -->

!html(cpu-evolution/form/g2.html)

<!-- /form:g2 -->

The change, treadcore commit 426c227, computes crucible's 71 senses in one place (`onenet_route.rs`), adds the seven NEAR senses with tests that check hand-worked values, plays every crucible net through one loader, and deletes the duplicate copy. It also fixed a fault in team games: the net took an ally for the enemy. All 200 tests of the brain crate pass.

<!-- form:g3 -->

!html(cpu-evolution/form/g3.html)

<!-- /form:g3 -->

<!-- form:b2 -->

!html(cpu-evolution/form/b2.html)

<!-- /form:b2 -->

| Census, 48 seeds, 300 s games | Seat score against today's defaults |
|---|---|
| A: the 71-input challenger, new code | −0.93 ± 0.69 |
| B: the shipped Gladiator, new code | −1.00 ± 0.94 |
| C: the shipped Gladiator, old code | −1.21 ± 0.85 |

Table I. The one-shape change, read in the game. All three lie inside the noise of one another: the change costs nothing measurable, and the 71-input net plays at about the level of the rules.

<!-- form:g4 -->

!html(cpu-evolution/form/g4.html)

<!-- /form:g4 -->

The planner's bridge check now looks for the senses where they live, and the first bridge read since 3 December was queued within minutes of the push.

<!-- form:s3 -->

!html(cpu-evolution/form/s3.html)

<!-- /form:s3 -->

## III. When the net acts: the duel gate

<!-- form:map3 -->

!html(cpu-evolution/form/map3.html)

<!-- /form:map3 -->

The Gladiator takes a fight only when its gate output exceeds a dial, `duel_gate`. If the net were good in some fights and poor in others, some setting of the dial would put it ahead of the rules. Five censuses of 96 seeds each read the shipped Gladiator at five settings.

<!-- form:s4 -->

!html(cpu-evolution/form/s4.html)

<!-- /form:s4 -->

| duel_gate | What it means | Seat score |
|---|---|---|
| −0.5 | the net takes almost every fight | −2.14 ± 1.13 |
| 0 | the net's own gate, as trained | −2.18 ± 1.18 |
| 0.25 | | −1.55 ± 1.08 |
| 0.5 | | −1.33 ± 1.20 |
| 0.75 | only the fights it is surest of | −0.63 ± 1.37 |

Table II. The duel-gate sweep, 900 s games on every map.

The score rises steadily as the net is given fewer fights. No single step is outside the noise, but the trend across all five is one direction: today's net loses most fights it takes. So no dial setting will win on its own; the net must learn, and learn in the game it is judged in.

<!-- form:g5 -->

!html(cpu-evolution/form/g5.html)

<!-- /form:g5 -->

## IV. Evolution in the real game

<!-- form:map4 -->

!html(cpu-evolution/form/map4.html)

<!-- /form:map4 -->

Paul, 17 December: "Is there a way to get GPU-style net improvements on the CPU, such that we can improve the neural net using the Raspberry Pis, or in general the CPU tasks? ... We like to be able to use orrery to use 1, 2, or 4 cores on its power scaling."

<!-- form:s5 -->

!html(cpu-evolution/form/s5.html)

<!-- /form:s5 -->

Only the CPUs can run treadcore, and the net is small: 6,102 weights, 24 KB. The method is evolution strategies [5], the same family as crucible's own mutation [6]. The run keeps one net, the center θ. A job is a pair: θ plus a little noise, and θ minus the same noise, each played as the Gladiator against the rules on the same game seeds. Because both sides meet the same maps and the same luck, their difference is mostly the net's [7], [8].

<!-- form:g6 -->

!html(cpu-evolution/form/g6.html)

<!-- /form:g6 -->

For each pair, with noise ε drawn from a seed, the job returns two seat scores: the plus score P = F(θ + σ × s × ε) and the minus score M = F(θ − σ × s × ε). Here F is the seat score in the game, σ is the noise size (0.05), s holds each layer's spread of weights (about 4.7 to 13.5), and every product is taken weight by weight. Every n = 16 pairs make a new center:

<!-- form:g7 -->

!html(cpu-evolution/form/g7.html)

<!-- /form:g7 -->

<!-- form:b3 -->

!html(cpu-evolution/form/b3.html)

<!-- /form:b3 -->

new θ = θ + η × s × g ÷ rms(g), with g = Σ u × ε over the pairs,

where u is a pair's centered rank of its difference d = P − M among the batch (from −0.5 to +0.5), rms(g) is the root mean square of g, and η is the step (0.02). Ranks make the step indifferent to the scale of scores, and the normalization fixes the step's length.

<!-- form:g8 -->

!html(cpu-evolution/form/g8.html)

<!-- /form:g8 -->

A job plays its games on `$(nproc)` threads, and the queue makes `nproc` the machine's `cpus` setting, so the same job fits a Pi at 1, 2 or 4 cores or a machine of 16. Its memory is one game's: a whole Pi 4 uses 114 MB of 7.8 GB while it runs. A slow machine's pair still counts if its center is at most one behind, so no step waits for the slowest machine.

<!-- form:g9 -->

!html(cpu-evolution/form/g9.html)

<!-- /form:g9 -->

## V. The fleet's speed

<!-- form:map5 -->

!html(cpu-evolution/form/map5.html)

<!-- /form:map5 -->

One pair is 32 games of 900 seconds of play: two censuses of 8 seeds, each seed a game for the Gladiator and one for the rules.

<!-- form:s6 -->

!html(cpu-evolution/form/s6.html)

<!-- /form:s6 -->

| Machine | Threads | Pairs | Median time for one pair |
|---|---|---|---|
| macmini | 10 | 99 | 25 s |
| boburner | 16 | 25 | 58 s |
| saskatchewan (2 lanes) | — | 38 | 66–68 s |
| calber | — | 18 | 70 s |
| whitewolf | — | 11 | 93 s |
| jaguaribe | — | 7 | 122 s |
| columbia | — | 1 | 108 s |
| xinanjiang | 2 | 1 | 205 s |
| amazon, yarra, pukaki, skagerrak, danube (Pi 4 class) | 2 | 10 | 353–370 s |

Table III. Pair times on the fleet, 09:34 to 10:37, 17 December. The Pis do a pair in about six minutes, so their pairs are never more than one center old.

The fleet finished 210 pairs in that hour, 3.4 a minute, with 16 in flight: a new center about every five minutes. Before the trial, one pair on this Mac on 4 threads took 94 s, and its two sides scored +0.81 and −4.97: noise of 5% of each layer's spread changes how the net plays enough to measure.

<!-- form:g10 -->

!html(cpu-evolution/form/g10.html)

<!-- /form:g10 -->

## VI. Judging: paired seeds, and enough of them

<!-- form:map6 -->

!html(cpu-evolution/form/map6.html)

<!-- /form:map6 -->

At the end of a run, the first and last centers each play the rules on the same held-out seeds. The credit was first the difference of two means, with the error of both. It is now taken seed by seed: for each seed played by both, the difference is d = L − F, the last center's score L minus the first center's score F; the gain is the mean of d, and its error is se = sd(d) ÷ √N, where sd is the standard deviation of d over the N seeds. The rules' own games are the same on both sides and cancel.

<!-- form:s7 -->

!html(cpu-evolution/form/s7.html)

<!-- /form:s7 -->

| Comparison, 96 seeds | Gain | Error, paired | Error, unpaired |
|---|---|---|---|
| gate 0 → 0.75 | +1.56 | 1.65 | 1.81 |
| gate 0.5 → 0.75 | +0.70 | 1.69 | 1.82 |
| gate −0.5 → 0 | −0.05 | 0.95 | 1.64 |

Table IV. What pairing buys, on the duel-gate censuses.

Pairing cut the error by 42% when two nets played alike and by only about 10% when they played differently, because the games then take different paths. So the judges also play 384 seeds, not 96: about eight minutes on a fast machine, and half the error again, since se falls as 1 ÷ √N. A net is credited when the mean of d is greater than se.

<!-- form:g11 -->

!html(cpu-evolution/form/g11.html)

<!-- /form:g11 -->

## VII. The loop with the cards

<!-- form:map7 -->

!html(cpu-evolution/form/map7.html)

<!-- /form:map7 -->

Paul, 17 December: "Build the GPU migrant loop next."

<!-- form:s8 -->

!html(cpu-evolution/form/s8.html)

<!-- /form:s8 -->

The two learners now form one loop. A run may begin from the cards' newest champion (any island but the ATTEND trial's, and none the game refused). When a run's last center is credited, it is copied beside crucible's islands and sent to every island as a migrant, one copy each segment: it joins the population and becomes a parent only if it ranks there. This is the rule the shipped net already keeps; in November a migrant sent in many copies once took a whole island and lost a skill it had held. Then the next run begins by itself: from the credited center, or, if nothing was credited, from the cards' newest champion again. Each verdict is a flag with its numbers.

<!-- form:g12 -->

!html(cpu-evolution/form/g12.html)

<!-- /form:g12 -->

<!-- form:b4 -->

!html(cpu-evolution/form/b4.html)

<!-- /form:b4 -->

The runs come in stages. With `layers=out`, a run varies only the output layer, 294 weights, among them the gate's row; the duel-gate sweep says when the net acts is the gap, and evolution's step is noisier the more weights it varies [5], [9]. The run after it, `then=all`, frees all 6,102.

<!-- form:g13 -->

!html(cpu-evolution/form/g13.html)

<!-- /form:g13 -->

## VIII. What to expect from generations

<!-- form:map8 -->

!html(cpu-evolution/form/map8.html)

<!-- /form:map8 -->

Each learner makes generations at its own pace, and each pace is measured, not assumed.

<!-- form:s9 -->

!html(cpu-evolution/form/s9.html)

<!-- /form:s9 -->

| Learner | A generation is | Pace, 16–17 December | What decides it |
|---|---|---|---|
| Rules search (CPUs) | a promotion of the rules' numbers | none in 51 h; 1,174 trials and reads a day | held-out z ≥ 2.50 |
| crucible (GPUs) | a segment's champion; a milestone | 76 segments a day on 4 cards, median 74 min | the island's own exam and gauntlet |
| Evolution (CPUs) | a center; a judged run | a center about every 5 min at 16 lanes (about 10 min at 8); a judgment every 3 h | paired held-out gain > its error |

Table V. Three paces of generation.

**What we expect.** At 8 lanes, the standing share, the loop makes about 140 centers a day and 8 judgments. Evolution's progress per center is small and noisy by design: each center moves every free weight by about η × s, 2% of a layer's spread. During the trial, the mean of the pairs' scores rose by +0.13 ± 0.07 a center over 11 centers, from −3.3 to −1.2. That slope is about two standard errors and is a mean of noisy nets, not of the center, so it is a hint, not a result. A judgment is the result.

<!-- form:g14 -->

!html(cpu-evolution/form/g14.html)

<!-- /form:g14 -->

<!-- form:b5 -->

!html(cpu-evolution/form/b5.html)

<!-- /form:b5 -->

**What would count as success.** A run credited, its net carried to the cards, and a later bridge read in which the Gladiator plays the rules to a draw or better: a seat score of 0 or more, against −0.93 today.

<!-- form:g15 -->

!html(cpu-evolution/form/g15.html)

<!-- /form:g15 -->

**What would make us change course.** Three runs in a row not credited would say the step is too small or the noise too large for the games' noise; the remedies, in order, are more seeds a pair, the output-layer stage, and a smaller σ. A credited net that the islands never rank would say crucible's arena and the real game disagree about what is good, which is the next loop to build: sending the maps a net still loses back to the islands as tasks.

<!-- form:g16 -->

!html(cpu-evolution/form/g16.html)

<!-- /form:g16 -->

## IX. Results, kept

<!-- form:map9 -->

!html(cpu-evolution/form/map9.html)

<!-- /form:map9 -->

Paul, 17 December: "Keep results." Every judged run writes a line to `plan/es-ledger.tsv`, kept for good; this section is rebuilt from it.

<!-- form:s10 -->

!html(cpu-evolution/form/s10.html)

<!-- /form:s10 -->

| Run | Started from | Layers | Centers | First | Last | Gain (paired) | Error | Seeds | Credited |
|---|---|---|---|---|---|---|---|---|---|
| r0381 | crucible challenger calber-4348 (71 inputs) | all | 29 | −1.28 ± 0.64 | −0.52 ± 0.64 | +0.76 | 0.91 | 384 | no |

Table VI. The ledger of judged runs. First and Last are each center's seat score against the rules on the same 384 held-out seeds; the gain and its error are taken seed by seed.

**The first judgment, 17 December, 12:45.** In three hours the trial made 29 centers from 533 pairs. On 384 held-out seeds its last center scored −0.52 ± 0.64 against the rules, and its first −1.28 ± 0.64: a gain of +0.76, against a paired error of 0.91. That is less than one error, so it was not credited, and the cards were not sent it. Two things in it are worth keeping. The direction agrees with the trial's slope (Section VIII). And pairing bought nothing this time (0.91 paired, 0.905 unpaired): after 29 centers the two nets play different games from the same seeds, as Table IV foretold for nets far apart. The loop then began again from the cards' newest champion (saskatchewan's island), with the output layer alone: run r0383.

## X. CPU speed: where the time goes

<!-- form:map10 -->

!html(cpu-evolution/form/map10.html)

<!-- /form:map10 -->

Paul, 17 December: "Continue to inspect the execution speed on CPU: is there any RAM trick, or shared memory, or threading trick, to increase speed? Like a profiler, and removing routines that are unnecessary and slow." A sampling profiler on one game found where the time goes. Running the bots takes 82% and stepping the world 17%. Within that, building each seat's observation takes 43%: every tank of a side worked out what its side can see, every tick, though the answer is the same for all of them. A tile search through a slowly hashed set took 8.7%, a weight's description was parsed again on every call 5.5%, and route finding 6 to 8%. The census's own bookkeeping and logging, the routines Paul asked about, cost under 1%: removing them would gain nothing.

<!-- form:s11 -->

!html(cpu-evolution/form/s11.html)

<!-- /form:s11 -->

| Change, same seeds | Instructions | Scores |
|---|---|---|
| Today's game (426c227) | 622.4 G | reference |
| Settings counted once; the tile search on a reused grid | 536.5 G (−14%) | identical |
| One sight a side a tick, each tank's own units added back | 461.4 G (−26%) | identical |
| Terrain and shore reads kept until the map changes | 421.2 G (−32%) | identical |
| Link-time optimization, one code unit | 623.6 G (0%) | identical |
| jemalloc in place of musl's allocator, on yarra (a Pi 4) | 25.3–26.3 s → 22.6 s (−12%) | identical |

Table VII. What the profile led to. Instructions are counted, not timed, because the Mac was loaded during the runs.

Memory and threading tricks offered nothing: a census process peaks at 14 to 26 MB and starts in 0.1 s, so the work is all computation, and sharing memory between games or running more games than cores cannot help. Before the changes went to the fleet, the old game and the new played 96 Gladiator seeds and 48 seeds of a weights trial, and all 183 score lines matched, with no differences. Two faults were fixed with them: the census started its eight probe seeds at once even on a machine set to one or two cores, and one log figure (`pillbox_life`) summed in an order that changed from run to run. They are treadcore d604282, with jemalloc installed on every Alpine machine.

## XI. One world: the senses and the arena

Paul, 17 December: "The computation in the GPU and CPU should be of the same sensors, nets, and inputs. How much do they differ?"

<!-- form:s12 -->

!html(cpu-evolution/form/s12.html)

<!-- /form:s12 -->

The net was proven the same on 3 December: crucible's forward pass and treadcore's agree to 2.83 × 10⁻⁷. The senses are computed twice, in CUDA and in Rust, and were now checked the same way: treadcore writes situations, a new crucible mode computes the 71 senses for each on a card, and the two are compared input by input. On 620 situations both worlds describe exactly, all 71 agree to 2.2 × 10⁻⁶, after two fixes on treadcore's side: it measured the room around a wall as a circle where crucible grows a square (up to 0.41 tile more room on the diagonals, which explained all 60 whisker and arc differences), and it kept tanks 1.4 tiles from the map's edge where crucible keeps 1.0. What is left is four route ties on a tile's edge (CUDA's fast math), the bearing to a dead enemy, and one shot over water. These are treadcore 3fb5a3d.

| Input | Overlap | Arena | Game |
|---|---|---|---|
| shells | 0.11 | mean 0.997 | mean 0.72 |
| ready | 0.17 | 0.98 | 0.15 |
| reload | 0.19 | 0.01 | 1.30; 57% above 1 |
| pillbox health | 0.23 | 1.00 | 0.43 |
| pillbox near | 0.23 | never zero | zero 69% of the time |

Table VIII. The world gap: the same net's inputs in 2,048 arena duels and in 12 seeds of the game. Overlap is the histogram overlap, 1 for the same spread, 0 for none.

The code is one; the worlds are not. In the arena the tank is fully loaded, in the open, one against one; in the game it is half empty, walled in, and fires a mortar whose 12 s reload reaches the net through the gun's input. Whiskers touch a wall in about 1% of arena steps and 35% of game steps; there is no way to the enemy in 0.5% of arena steps and 34% of game steps. In its own arena the champion stands still 91% of the time. Paul, 17 December: "Uniformity, unity, perhaps even something like scrolling terrain for the windows. I don't want to slow down the computation, but we do need them to represent the same world." So the arena is being changed, on its own branch and against a budget of 5% of its speed: duel starts drawn like the game's, 64 × 64 windows cut from the game's real maps, the game's true hull of 0.75 tile on both sides, and the reload meaning what it means in the game.

## XII. Limits

<!-- form:map12 -->

!html(cpu-evolution/form/map12.html)

<!-- /form:map12 -->

<!-- form:map11 -->

!html(cpu-evolution/form/map11.html)

<!-- /form:map11 -->

Table I's censuses used 300 s games and Tables II to IV used 900 s games, so their numbers are not on one scale. The pairs' mean score is a mean of perturbed nets and is worse than the center by an unknown amount. The trial's two-hour limit was raised to three because the lanes were busy when it was asked for. One pair arrived too late to count. Nothing in this report has yet shown a net better than the rules. The first judgment's center was trained before the whisker fix of Section XI, so it learned on walls read a little wrong.

<!-- form:s13 -->

!html(cpu-evolution/form/s13.html)

<!-- /form:s13 -->

<!-- form:data -->

## Test Data and Simulations

Each pair is 32 games of 900 seconds of play: two censuses of 8 seeds, each seed a game for the Gladiator and one for the rules. The queue recorded every pair's machine and time from 09:34 to 10:37 on 17 December, while 210 pairs finished; Table III gives each machine's median time for one pair. The duel gate was read by five censuses of 96 seeds each, one at each setting, and the one-shape change by three censuses of 48 seeds.

| Machine | Threads | Pairs | Median time for one pair |
|---|---|---|---|
| macmini | 10 | 99 | 25 s |
| boburner | 16 | 25 | 58 s |
| saskatchewan (2 lanes) | — | 38 | 66–68 s |
| calber | — | 18 | 70 s |
| whitewolf | — | 11 | 93 s |
| jaguaribe | — | 7 | 122 s |
| columbia | — | 1 | 108 s |
| xinanjiang | 2 | 1 | 205 s |
| amazon, yarra, pukaki, skagerrak, danube (Pi 4 class) | 2 | 10 | 353–370 s |

!html(cpu-evolution/form/data.html)

The first chart is a replay of the measured numbers in Table II. The second is a simulation: it carries two paired errors of Table IV, 1.65 and 0.95 at 96 seeds, forward to 384 seeds by the report's own rule that se falls as 1 ÷ √N, so se(N) = se(96) × √(96 ÷ N). At 384 seeds each error is half what it was at 96, which is why the judges play 384.

<!-- /form:data -->

## References

[1] P. Richeson, "Halfway to One Net: the Generations Timed, the Walls Mended, and a GPU Champion at Treadcore's Wheel," orrery lab report, 3 Dec. 2026.

[2] P. Richeson, "Eight Named Minds: Bot Styles, a Transform the Game Reads, and the Bridge from Crucible," orrery lab report, 1 Nov. 2026.

[3] P. Richeson, "A Difficulty for Promotions: How Often the Brain Should Change, Measured," orrery lab report, 29 Oct. 2026.

[4] P. Richeson, "One Switch, Eight Slots: Sixteen Computers Found by Their Cables, a Fan Measured by Five Boards, and a Rack Only a Hand Can Switch," orrery lab report, 16 Dec. 2026.

[5] T. Salimans, J. Ho, X. Chen, S. Sidor, and I. Sutskever, "Evolution strategies as a scalable alternative to reinforcement learning," arXiv:1703.03864, 2017.

[6] F. P. Such, V. Madhavan, E. Conti, J. Lehman, K. O. Stanley, and J. Clune, "Deep neuroevolution: Genetic algorithms are a competitive alternative for training deep neural networks for reinforcement learning," arXiv:1712.06567, 2017.

[7] D. Brockhoff, A. Auger, N. Hansen, D. V. Arnold, and T. Hohm, "Mirrored sampling and sequential selection for evolution strategies," in *Parallel Problem Solving from Nature, PPSN XI*, Springer, 2010, pp. 11–21.

[8] A. M. Law, *Simulation Modeling and Analysis*, 5th ed. New York, NY, USA: McGraw-Hill, 2015.

[9] D. Wierstra, T. Schaul, T. Glasmachers, Y. Sun, J. Peters, and J. Schmidhuber, "Natural evolution strategies," *J. Mach. Learn. Res.*, vol. 15, pp. 949–980, 2014.
