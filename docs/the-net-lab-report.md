# The Net, Explained: 71 Senses, Two Layers of 48, a Gate on the Rules, and Evolution on the Cards

*Paul Richeson · Lab Report — IEEE Format · 7 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/report/the_net_sim.py` (this report's arithmetic: every net's size from its layer shapes, a forward pass by hand, the anchor's weights read from the vault, the judges' formulas), its output `docs/the-net/sim.json`, and `docs/the-net/form.json` (the front, the three passes, the diagrams and the test data); crucible `src/crucible.cu` (the net's forward pass, its gate, its training); treadcore `source/treadcore-brain/src/onenet.rs` (the same net on the CPU) and `documentation/SPEC-BRAIN-2.md` (the net's declaration and its 71 senses). The reports this one draws together: *The Orrery Q Process* [1], *Where the Tank Looks* [2] and *Every Test, and What It Says About the Nets* [3].

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(the-net/form/seal.html)

**TL;DR.** A tank in treadcore is driven by scripted rules and a small neural net beside them: 71 senses, two layers of 48 tanh units, six outputs and 6,102 weights, bred on the fleet's graphics cards rather than taught. Its newest milestone, M0083, has held since 30 November.

**Question.** What is the net that plays treadcore: what does it see, what does it do with what it sees, and how is it bred and judged?

**Summary.** The net is a 71-48-48-6 perceptron with tanh on every layer: 6,102 weights, of the 6,144 that fit beside a second net in a Pascal card's 48 KB. Every tenth of a second it reads 71 senses in nine groups (twelve rays, its body and the enemy's compass, the rules' own answer, the pillboxes, the route, three arcs, two memory cells and five whiskers) and answers with corrections to the rules' turn, throttle and fire, a gate that decides whether they are used, and two numbers it remembers. It is bred, not taught: on each card 2,048 nets play 256 runs a generation, the best quarter become parents, and every child's weights get Gaussian noise of σ 0.03; 1,357,324 generations ran in 37 days. Nearly all its units act as switches: 97.5% of M0083's first layer sits past ±0.99. A champion becomes a milestone only if it holds every floor of the 24-file gauntlet and steps forward. M0083 has held since 30 November, through 282 refusals. Why the newest candidates lose C7 and T3, and whether attention helps, are not yet known.

!html(the-net/form/films.html)

<!-- /form:front -->

**Abstract.** This report explains, from the outside in, the small neural net that drives a tank in treadcore and how the fleet makes it better. The net reads 71 numbers about the world every tenth of a second, passes them through two layers of 48 tanh units, and answers with six: corrections to the rules' turn, speed and fire, a gate that decides whether the corrections are used, and two numbers it remembers for the next step. It has 6,102 weights, and it is not trained by gradients: populations of 2,048 nets breed on the fleet's graphics cards, the best quarter become parents, and every child's weights are its parent's plus Gaussian noise of σ 0.03. A champion becomes a milestone only if it holds every gauntlet floor and steps forward. The newest milestone, M0083, has held since 30 November. The report gathers the numbers its sources give, checks the ones that can be computed (the weight counts, the anchor's file, the floors, the z of stated reads), and lists what is not known.

*Index Terms*: neural network, multilayer perceptron, neuroevolution, genetic algorithm, hybrid control, sensor ablation, statistical selection, treadcore.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** A tank in a game needs a driver. The game gives it a driver made of rules, like a driving teacher who always says what to do. Beside the teacher sits a tiny brain. Ten times every second it looks at its gauges: how far away the walls are, where the enemy is, and what the teacher just said. Then it chooses: let the teacher drive, or take the wheel and steer a little differently. Nobody teaches the tiny brain. Thousands of copies of it play games on big computer cards, and the ones that play best have children that are almost the same, each with a few tiny random changes. Now and then the best one is tested, and it becomes the new champion only if it forgot nothing the old champion could do. (Figs. P1 and P2.)

!html(the-net/form/pass1.html)

**For everyone.** The net is a small brain beside treadcore's scripted rules. Every tenth of a second it reads 71 numbers: twelve feelers round the hull, its own speed, armor and gun, the enemy's bearing, the rules' own answer, the nearest pillbox, the route ahead, how far it could drive each way, two numbers it remembered, and five whiskers. Two layers of 48 units turn them into six answers: three corrections to the rules' turn, speed and fire, a gate that says whether to use them, and two numbers to remember. Nobody trains it with examples. A program called crucible breeds it on the fleet's graphics cards: 2,048 nets each play 256 games, the best quarter have children, and each child is nudged at random. Every 100 generations the champion sits 24 fixed tests, and it becomes a milestone only if it loses no skill and does better. (Figs. P3 and P4.)

!html(the-net/form/pass2.html)

**For the engineer.** The net is crucible's think, a 71-48-48-6 perceptron: h₁ = tanh(W₁ x + b₁), h₂ = tanh(W₂ h₁ + b₂), y = tanh(W₃ h₂ + b₃), where x is the 71 senses, W₁, W₂ and W₃ are weight matrices of 48 × 71, 48 × 48 and 6 × 48, and b₁, b₂ and b₃ are their biases: 6,102 weights. With r the rules' turn, throttle and fire, the tank does a = clamp(r + y, −1, 1) on the first three outputs when the gate y₃ is above zero, and a = r otherwise; outputs 4 and 5 come back as inputs 62 and 63. Training is a genetic algorithm. A member's fitness is F = Σ fᵢ ÷ 256, the mean of the pay fᵢ of its 256 runs. The 16 best are kept; every other child's weights are θ + σε, with θ the weights of a parent drawn from the top 512, ε standard Gaussian noise and σ = 0.03. An election reads z = d ÷ se, a difference in mean score over its standard error. (Figs. P5 and P6.)

!html(the-net/form/pass3.html)

<!-- /form:passes -->

## I. What the Net Is For

<!-- form:map1 -->

!html(the-net/form/map1.html)

<!-- /form:map1 -->

**treadcore is a game of tanks, and its computer players need drivers.** A tank drives, turns and fires; it carries 24 shells, a gun that reaches 10 tiles and reloads in 4 seconds, 100 points of armor, and eyes that see 10 tiles. Neutral pillboxes shoot the nearest tank they can see within 8 tiles. A tile is 25 meters, and a tank's top speed is 4 tiles a second [11]. These are the game's own rules, compiled into crucible as constants [1].

<!-- form:s1 -->

!html(the-net/form/s1.html)

<!-- /form:s1 -->

**The game's players have two brains.** The first is written by hand: a brain with about 940 numbers in it (dials, switches and choices) that the fleet's CPUs tune [1]. The second is the net, a small learned brain that sits beside a set of scripted rules and may correct them [3]. This report is about the second.

<!-- form:s2 -->

!html(the-net/form/s2.html)

<!-- /form:s2 -->

**Why a net.** "Writing a good driver by hand is hard, so we breed one" [2]. On 28 October Paul asked: "Is there a neural net that we can train and retrain to keep its generations within itself? We need sensor data and a self-contained loop ... specifically targeted for a CUDA program that will stress the cards" [11]. crucible is the answer: a program that keeps the world, the senses, the net and the breeding on the graphics card, and reads a few numbers back each generation [11].

<!-- form:g1 -->

!html(the-net/form/g1.html)

<!-- /form:g1 -->

<!-- form:b1 -->

!html(the-net/form/b1.html)

<!-- /form:b1 -->

**The goal** is a tank that plays the way a good player does: it finds its way round walls and trees, takes a pillbox from outside the pillbox's reach, builds a base, and wins a duel. It learns this on the fleet's GPUs instead of having it written by hand, and every new version is measured against the one before [2].

<!-- form:g2 -->

!html(the-net/form/g2.html)

<!-- /form:g2 -->

**A net beside rules, not instead of them.** The scripted rules answer every step: crucible's scripted tank, steering along its route and firing when aimed. The net reads the world and the rules' answer together. If its gate is open, its corrections are added to the rules'; if shut, the rules drive alone. A fresh net with a shut gate already plays the rules, so learning starts from competent play [3].

<!-- form:g3 -->

!html(the-net/form/g3.html)

<!-- /form:g3 -->

## II. What It Sees

<!-- form:map2 -->

!html(the-net/form/map2.html)

<!-- /form:map2 -->

**Every 0.1 seconds the net reads 71 numbers, its senses** [2], [4]. Each is scaled to a small range: a nearness from 0 to 1, a bearing as its sine and cosine, a yes or no as 0 or 1. They come in nine groups, and their order is fixed.

<!-- form:s3 -->

!html(the-net/form/s3.html)

<!-- /form:s3 -->

| Group | Inputs | What they are |
|---|---|---|
| rays | 0–23 | twelve feelers round the hull, each the distance to an obstacle and to the enemy |
| body | 24–31 | its own speed, armor and gun (24–26); the enemy's armor and bearing, the compass (27–29); an enemy shell's nearness (30); a constant (31) |
| rules | 32–34 | what the scripted rules would do now: turn, speed, fire |
| pillbox rays | 35–46 | twelve rays to the pillboxes |
| slot | 47–54 | the nearest pillbox, and the gun's state |
| route | 55–58 | the waypoint's bearing (two), the route's length, whether the goal is walled off |
| arcs | 59–61 | how far it could drive turning left, straight, right, for 1.5 s |
| memory | 62–63 | the net's own two memory outputs from the step before |
| NEAR | 64–70 | five whiskers, the route's bend, the waypoint's distance |

<!-- form:g4 -->

!html(the-net/form/g4.html)

<!-- /form:g4 -->

<!-- form:g5 -->

!html(the-net/form/g5.html)

<!-- /form:g5 -->

<!-- form:g6 -->

!html(the-net/form/g6.html)

<!-- /form:g6 -->

*Table I. The 71 senses in nine groups, as* Every Test *gives them [3] (crucible's `sense`).*

**The rays.** Twelve rays leave the tank at its heading plus 30° times r. Ray r gives two numbers: the nearest wall, pillar or tank, and the enemy on that ray, each read as 1 − t ÷ 40, where t is the distance in tiles and 40 the ray's range. The enemy is seen only within 10 tiles, and not deep in trees beyond 3 [4].

<!-- form:g7 -->

!html(the-net/form/g7.html)

<!-- /form:g7 -->

**The body and the compass.** Its own speed over its top speed, its armor over its full armor, and whether its gun is ready. Then the enemy's armor and the sine and cosine of its bearing, given at any range, through walls and trees: the compass [4].

<!-- form:g8 -->

!html(the-net/form/g8.html)

<!-- /form:g8 -->

**The rules' own answer.** Inputs 32 to 34 are what the script or its errand decided this step, before the net is asked: turn, throttle and fire [4]. The net sees what it is correcting.

<!-- form:g9 -->

!html(the-net/form/g9.html)

<!-- /form:g9 -->

<!-- form:b2 -->

!html(the-net/form/b2.html)

<!-- /form:b2 -->

**The world around it.** Twelve more rays find live pillboxes not its own. The nearest pillbox gets a slot of its own: its bearing, nearness, reload and health, and "it has you", which is true inside its 8-tile ring with a clear line. Then its own shells over 24 and its reload over 4 seconds [4].

<!-- form:g10 -->

!html(the-net/form/g10.html)

<!-- /form:g10 -->

**The road ahead.** The route gives the next waypoint's bearing, the route's length over 40, and whether the goal is walled off; it is the straight line when the hull's way is clear, and otherwise a breadth-first search on 32 × 32 cells of 2 tiles. The three arcs are the share of 1.5 seconds the tank could drive turning one way, straight, or the other [4].

<!-- form:g11 -->

!html(the-net/form/g11.html)

<!-- /form:g11 -->

**Memory and NEAR.** Inputs 62 and 63 are the net's own outputs 4 and 5 from the step before: its only memory. The last seven, NEAR, came on 3 December: five whiskers, each the clear share of 4 tiles at the heading plus (k − 2) × 45°, the route's bend over π, and the waypoint's distance over 40 [4], [5].

<!-- form:g12 -->

!html(the-net/form/g12.html)

<!-- /form:g12 -->

<!-- form:b3 -->

!html(the-net/form/b3.html)

<!-- /form:b3 -->

**The senses are locked.** On 4 December Paul locked the 71 as they are ("Lock as is; test the compass"), as SENSES-71 [4]. A sense is added only at the end of its block, so an older net widens with zeros and plays as it did. A change to what any sense reports is a change of the brain's version, not a quiet edit [4].

<!-- form:s4 -->

!html(the-net/form/s4.html)

<!-- /form:s4 -->

## III. What It Does With Them

<!-- form:map3 -->

!html(the-net/form/map3.html)

<!-- /form:map3 -->

**The shape is 71 → 48 → 48 → 6, with tanh after every layer** [2], [11]. The net is a multilayer perceptron with no attention. Its forward pass, crucible's `think`, is three lines:

- h₁ = tanh(W₁ x + b₁), where x is the 71 senses, W₁ is a matrix of 48 rows by 71 columns and b₁ is 48 biases;
- h₂ = tanh(W₂ h₁ + b₂), where W₂ is 48 by 48 and b₂ is 48 biases;
- y = tanh(W₃ h₂ + b₃), where W₃ is 6 by 48 and b₃ is 6 biases.

<!-- form:g13 -->

!html(the-net/form/g13.html)

<!-- /form:g13 -->

Here tanh, the hyperbolic tangent, squeezes any number into the range −1 to 1, and h₁, h₂ and y are the first layer's 48 values, the second's 48, and the 6 outputs. Each sum begins at its bias and grows by fused multiply-adds in input order, on the GPU and on the CPU alike [11], [12].

<!-- form:s5 -->

!html(the-net/form/s5.html)

<!-- /form:s5 -->

**That is 6,102 weights**: 71 × 48 + 48 + 48 × 48 + 48 + 48 × 6 + 6. Two such nets, the learner and its opponent, fit in the 48 KB of a Pascal card's shared memory, and 71 inputs is the most that fit beside a second net at 48 units [3], [5]. The test data's Fig. T1 works this out for every shape the net has had.

<!-- form:g14 -->

!html(the-net/form/g14.html)

<!-- /form:g14 -->

**The six outputs** are y₀, a correction to the turn; y₁, to the throttle; y₂, to the fire; y₃, the gate; and the last two, outputs 4 and 5, the memory [2].

<!-- form:g15 -->

!html(the-net/form/g15.html)

<!-- /form:g15 -->

<!-- form:b4 -->

!html(the-net/form/b4.html)

<!-- /form:b4 -->

**The gate.** Call the rules' answer r = (r₀, r₁, r₂) and the tank's action a = (a₀, a₁, a₂). If y₃ is above 0, the tank does a = clamp(r + y, −1, 1), taken over the first three outputs one by one: a₀ = clamp(r₀ + y₀, −1, 1), and so on. Otherwise a = r, the rules alone [11]. The gate is the one place where what the tank sees decides how its parts combine [2].

<!-- form:g16 -->

!html(the-net/form/g16.html)

<!-- /form:g16 -->

**How the answer becomes a tank's action.** The turn is a heading error of a₀ × π. The speed is max(a₁, 0) × 4 tiles a second: treadcore's tank has no reverse. The tank fires when a₂ is above 0, its gun is ready, it has no shell of its own in flight, and it has a shell [1], [2], [11]. The memory is written back whatever the gate says: outputs 4 and 5 become inputs 62 and 63 of the next step [2].

<!-- form:g17 -->

!html(the-net/form/g17.html)

<!-- /form:g17 -->

**A watchdog on the gate.** On the pac-maze's empty gun, M0083 once opened its gate and asked for a full turn every step for 150 seconds, and spun on one spot. Now a net-made spin that holds the tank in place for 1.5 seconds shuts the gate for 2 seconds, and the rules drive the tank out [2], [11].

<!-- form:g18 -->

!html(the-net/form/g18.html)

<!-- /form:g18 -->

<!-- form:b5 -->

!html(the-net/form/b5.html)

<!-- /form:b5 -->

**Switches, not dials.** A tanh unit can act like a dimmer or like a light switch. Recomputed on a recorded trial, 97.5% of M0083's first-layer units and 98.5% of its second-layer units sat beyond ±0.99 over 1,292 steps [2]. A unit reads ±0.99 once its sum passes 2.65, and M0083's median first-layer sum is 66, about 25 times past that point [2]. On average about one first-layer unit changes sign each tenth of a second. The two memory cells sat at ±1 in 98.6% of 6,447 steps, so the memory is two bits [2]. The gate was open in 42% of M0083's steps on that trial [2].

<!-- form:s6 -->

!html(the-net/form/s6.html)

<!-- /form:s6 -->

**What it listens to is measured by taking senses away.** The sizes of the weights cannot say, because they grew as mutation alone would grow them (Section IV). So the census zeroes a group and replays the same dice. M0083 leans most on its body (0.34 of its gauntlet share lost), its memory (0.18) and its rays (0.15) [13]. Its rays turned by 30° cost it 0.064, shuffled 0.075; each ray slot has its own 48 weights, so a ray read in another slot is read as something else [2]. Of 100 errors put into its senses (noise, scale, offset and delay), 84 cost it at 2 standard errors or more: it reads levels, and a reading 50% off moves units across the point where they switch [2], [3].

<!-- form:g19 -->

!html(the-net/form/g19.html)

<!-- /form:g19 -->

**Attention, on trial.** ATTEND-plus turns the senses into 23 tokens plus 8 remembered moments, and four heads each learn which tokens to read for the step. It is built so that its generation 0 is M0083 itself: M0083's matrix expanded, the heads' columns at zero. It has 8,298 weights [3]. It reproduced all twelve recorded generations of a trial bit for bit, over 14,299 steps [2]. Its trial began on boburner at 19:54 on 4 December [13].

<!-- form:g20 -->

!html(the-net/form/g20.html)

<!-- /form:g20 -->

## IV. How It Learns

<!-- form:map4 -->

!html(the-net/form/map4.html)

<!-- /form:map4 -->

**By evolution, not by gradient descent** [2], [3]. No one tells a net what it did right. It learns only that its score was good enough to have children [2]. This is the genetic algorithm Such et al. showed can train deep nets for control: truncation selection, Gaussian mutation, an elite, and no crossover [14].

<!-- form:s7 -->

!html(the-net/form/s7.html)

<!-- /form:s7 -->

**One generation, on one card** [2], [11]:

1. **The population.** 2,048 nets, one CUDA block each, 256 threads a block, one run each.
2. **The runs.** Each net plays 128 duels of up to 1,200 steps, and 128 task runs drawn from the gauntlet's families (`--task-p 0.5`). Every run is in a world of its own.
3. **The opponent.** One a generation, for all of a member's duels: half the time a scripted bot, a fifth of the time a ladder milestone, otherwise a net from the hall of fame.
4. **The pay.** A duel pays hits given − hits taken + 2 for a win − 2 for a loss − 1 for a draw, plus 0.5 times its aim, 1 for a kill, 0.25 for a pillbox taken and 0.02 for each 10 seconds held. A member's fitness is the mean of its 256 runs.
5. **The next generation.** The 16 best are copied as they are. Every other child has one parent drawn evenly from the best quarter, 512 nets, and every one of its 6,102 weights gets Gaussian noise of σ 0.03.

<!-- form:g21 -->

!html(the-net/form/g21.html)

<!-- /form:g21 -->

**The slower loops.** Every 5 generations the champion joins a hall of fame of 4,096 kept on the card. A segment is 100 generations; it loads the island's saved population, runs, saves it, and ends with the champion examined [1], [2]. In the NEAR home a generation takes 98 to 144 seconds [2].

<!-- form:s8 -->

!html(the-net/form/s8.html)

<!-- /form:s8 -->

<!-- form:b6 -->

!html(the-net/form/b6.html)

<!-- /form:b6 -->

**The islands.** Three cards, calber, whitewolf and boburner, each breed their own population; a fourth lane, saskatchewan-cuda on saskatchewan's RTX 4060 Ti, was added at 22:47 on 4 December [13]. After each segment an island's newest champion goes to the others as an opponent and as a migrant, eight copies into the population, unless it would carry away a floor the receiver holds [2]. Each island's dice come from its own fixed seed mixed with the generation's number, so every generation differs and each can be played again [1].

<!-- form:g22 -->

!html(the-net/form/g22.html)

<!-- /form:g22 -->

**Homes.** The islands train in homes, one for each build of crucible's world and senses. A new home begins from its parent's milestones and population, widened with zero weights for the new senses [1]. Six homes have run: duel, hybrid, world, forest, maze and NEAR, 1,357,324 generations in 37 days [2]. The maze home alone played 247,632 generations of 524,288 runs each, about 130 billion runs [2].

<!-- form:g23 -->

!html(the-net/form/g23.html)

<!-- /form:g23 -->

**Mutation sets how far a weight moves; selection only which way.** Noise of σ 0.03 on every weight of every child, with nothing pulling a weight back, makes a weight wander as σ × √G after G mutations [1], [2]. The route, arc and memory weights started at zero on 7 November and stood at 8.1 to 8.8 per weight by 30 November; σ × √66,000 is 7.7 [2]. So the weights' sizes say how old a sense is, not how much it is used. Drifting weights make large sums, and large sums make switches [2].

<!-- form:g24 -->

!html(the-net/form/g24.html)

<!-- /form:g24 -->

<!-- form:b7 -->

!html(the-net/form/b7.html)

<!-- /form:b7 -->

**What the selection can see.** A bench scored the same 2,048 nets twice on two sets of dice. As training draws its dice, the two rankings had a rank correlation of −0.050, and the top quarters overlapped in 117 of 512, against 128 by chance. With common dice the correlation was 0.454 and the overlap 198 [2]. The members are near copies, so the dice decide the ranking [2]. A long run with common dice did not make better parents in 200 generations, though: neither run moved, and the dice made about seven-eighths of the best member's lead [13].

<!-- form:g25 -->

!html(the-net/form/g25.html)

<!-- /form:g25 -->

**The CPU line tunes the other brain's numbers.** On the fleet's CPUs, a trial moves one of the hand-written brain's numbers and plays it against today's brain on the same seeds, on 13 maps [1]. It is read in stages: a first read of 150 seeds, read-ons with rising bars, held-out reads on seeds nothing was chosen on, then families of situations with floors. A promoted trial joins the line, and the line is proved against main, 400 seeds a job, until z reaches 3; a generation must be worth at least 0.25 a seat [1]. On 15 November the trial w21532 moved one choice, `ladder`, from 0 to 3; its held-out reads pooled +0.47 ± 0.15 on 1,128 seeds (z 3.13), the proof read +0.59 ± 0.14 on 7,200 (z 4.27), and main moved to 81e0df3 at 22:47:05 [1]. The CPU line does not train the net's weights. Version 2 of the brain plans to put both trainers on one line with one election; that phase is next [4].

<!-- form:g26 -->

!html(the-net/form/g26.html)

<!-- /form:g26 -->

## V. How It Is Judged

<!-- form:map5 -->

!html(the-net/form/map5.html)

<!-- /form:map5 -->

**Training's own pay cannot say whether a net got better.** A member is paid against opponents drawn from the hall of fame and the ladder, which improve as the population does. In the maze home the mean pay stayed between 1.8 and 2.4 for four weeks while the ladder climbed from M0020 to M0083: the Red Queen of evolution [2], [15]. So the crucible keeps fixed measures beside the pay [2].

<!-- form:s9 -->

!html(the-net/form/s9.html)

<!-- /form:s9 -->

**The gauntlet.** 24 fixed tests in seven families: breach (B), combat (C), forest (F), keep (K), mazes (M), mazes that end in a pillbox's reach (N), and territory (T). The champion plays each file 256 times on the same runs as the standing milestone [1], [2].

<!-- form:g27 -->

!html(the-net/form/g27.html)

<!-- /form:g27 -->

**The floors.** A floor is the milestone's share of a file less 1 ÷ √256 = 0.0625 [2]. M0083 holds C7, a pillbox from outside its ring, at 0.945, and T3, take the ground and hold it, at 1.000 [13]; its floors are therefore about 0.88 and 0.94. A successor may lose no skill.

<!-- form:g28 -->

!html(the-net/form/g28.html)

<!-- /form:g28 -->

<!-- form:b8 -->

!html(the-net/form/b8.html)

<!-- /form:b8 -->

**The yardstick and the ladder.** The yardstick is a fixed scripted tank every champion duels; its win rate is the evidence of learning that the hall cannot give [11]. The ladder's exam plays 2,048 duels against each of the 8 ladder rungs [1].

<!-- form:g29 -->

!html(the-net/form/g29.html)

<!-- /form:g29 -->

**The z and the standard error.** Every comparison is read as z = d ÷ se, where d is the difference between the two nets' mean scores and se its standard error; for paired runs on the same dice, d is the mean of the run-by-run differences and se = s ÷ √n, with s their spread and n their count. A z of 2 is about 95% sure [2].

<!-- form:g30 -->

!html(the-net/form/g30.html)

<!-- /form:g30 -->

**The election.** At a segment's end the champion meets the newest milestone. It is made a milestone if it holds every floor, reads −2 z or more on the yardstick, and steps forward: the weighed gauntlet or the yardstick over the bar, or more than 2 se ahead head to head with the gauntlet not below zero. The bar starts at 2.0 z, rises 0.25 with each milestone to 3.0, and eases 0.25 for each hour without one, to 1.0 [2]. After 3 hours without a milestone, the window's best candidate that held every floor and stepped forward is forced in [2].

<!-- form:s10 -->

!html(the-net/form/s10.html)

<!-- /form:s10 -->

**The bridge, the game's own verdict.** At an election a champion also plays the real game, 192 seeds, against the net the game ships [1]. The two can disagree. On 15 November M0049 was forced in on the gauntlet and refused by the game, 8.84 ± 1.22 a seat worse than the shipped M0030 [1]. The game still ships M0030 [2].

<!-- form:g31 -->

!html(the-net/form/g31.html)

<!-- /form:g31 -->

<!-- form:b9 -->

!html(the-net/form/b9.html)

<!-- /form:b9 -->

**The record.** The ladder has 83 milestones, from boburner (40), calber (30) and whitewolf (13). Of 2,358 elections in the forest, maze and NEAR homes, 35 made a milestone by the rule; 33 more were forced in, and 15 came before the gauntlet's elections began [2]. M0083 was made on 30 November at generation 177,700, and by 4 December 282 candidates in a row had been refused [2]. The NEAR home's candidates beat M0083 head to head by 27.3 to 33.4 standard errors, and every one falls under the floors of C7 and T3 [2].

<!-- form:g32 -->

!html(the-net/form/g32.html)

<!-- /form:g32 -->

## VI. How It Got Here

<!-- form:map6 -->

!html(the-net/form/map6.html)

<!-- /form:map6 -->

**Two brains became one net.** Version 1 had two learned brains that shared treadcore's rules by number and nothing else: the learned tank on the CPU, 160 senses through 64 and 64 ReLU units to discrete heads, and crucible's net on the GPU [4].

<!-- form:s11 -->

!html(the-net/form/s11.html)

<!-- /form:s11 -->

| Date (2026) | What came |
|---|---|
| 28 October | crucible's duel home, 32-32-32-3: a bare arena [2], [11]. On the CPU the learned tank, 143 senses to 42 action scores through two layers of 64, about 16,000 numbers [9] |
| 30 October | the hybrid home, 35-32-32-4: the rules' answer as three senses, and the gate [2]. The CPU's six model slots read 18.9 to 22.3 a seat worse than the defaults [7] |
| 3 November | the world home, 55-48-48-4: treadcore's numbers, pillboxes, ore and the depot [2]. The CPU's nets registered in the nets explorer, a card each, with sizes such as 160-64-64-47 [8] |
| 6 November | the forest home for 7 hours; then the maze home, 64-48-48-6: the route, the arcs and the memory [2] |
| 10 November | M0030, the last net the game credited: +2.28 ± 0.98 a seat [1] |
| 30 November | M0083, boburner, generation 177,700 [2] |
| 3 December | the brain's version 2 declared: one net, two targets, one weights file (`TCNET2`); the CPU and GPU forward passes agree to 2.83 ten-millionths over 1,000 inputs [4], [5]. The NEAR home, 71-48-48-6, from 16:02 [2] |
| 4 December | SENSES-71 locked; M0083 the anchor, calber's segment 4348 the challenger; the first census; the ATTEND trial begun [4], [13] |
| 5 December | the trial's first four segments read, and the test of one item alone (D14) [13] |

*[Correction, 8 December 2026: The count is 47, not 42: the net's last layer holds 3,055 numbers, 64 weights and a bias for each of 47 scores (64 × 47 + 47), and treadcore's report on the net's pictures adds the scores up decision by decision to 47. The "about 16,000 numbers" beside it is right: 16,431.]*

<!-- form:g33 -->

!html(the-net/form/g33.html)

<!-- /form:g33 -->

<!-- form:g34 -->

!html(the-net/form/g34.html)

<!-- /form:g34 -->

<!-- form:g35 -->

!html(the-net/form/g35.html)

<!-- /form:g35 -->

*Table II. The versions, briefly.*

**Version 2 is one net with two targets** [4]. Its senses and actions are written once, as data; its weights are one file that both targets read; the CPU's `onenet.rs` and the GPU's `think` are held equal by tests, not by shared code. With crucible's senses, route and rules rebuilt in Rust, a GPU champion now drives a treadcore tank: M0020, M0054 and M0083 each play two minutes of a treadcore game, 1,200 moves, with no crash. They do not yet fight [5].

<!-- form:s12 -->

!html(the-net/form/s12.html)

<!-- /form:s12 -->

## VII. What Is Not Known

<!-- form:map7 -->

!html(the-net/form/map7.html)

<!-- /form:map7 -->

1. **Why the NEAR home loses C7 and T3.** Its candidates beat M0083 in duels by about thirty standard errors and fall under both floors. Taking NEAR's senses away does not win them back [2], [3]. Trained on C7 alone for 200 generations, a copy of an island climbed from 0.457 to 0.63 and stopped; on T3 alone, from 0.828 to 0.867. Today's shape can hold both, since M0083 plays them in it. The next test proposed is M0083 as a migrant with the normal mix [13].
2. **Whether attention trains better, faster, or at all.** The trial's first four segments read 0.811, 0.805, 0.809 and 0.802 on the gauntlet, flat to falling, under M0083's 0.843 [13]. The read at equal generations is due about 21 December, and Paul's decision on 22 December [13].
3. **Whether common dice make better parents**, not only steadier rankings. The long run says not in 200 generations, and the plateau is not explained by noisy ranking [13].
4. **Why the pillboxes taken fell**, from 0.3 a run early in the maze home to 0.05 to 0.07 in its last week [2].
5. **Why the gauntlet and the game disagree.** A GPU champion is elected by the gauntlet and judged by the game only afterwards [1]. The GPU champion at treadcore's wheel does not yet fight [5].
6. **How tolerant a net can be made.** M0083 holds its hardest files only while its senses are exactly as trained; noise in training (E5) is proposed, not built [2].

<!-- form:s13 -->

!html(the-net/form/s13.html)

<!-- /form:s13 -->

<!-- form:data -->

## Test Data and Simulations

The measurements are the net's own, as its sources made them. Its shape and size are read from crucible's source and from the anchor's own file in orrery's vault. Its training is counted from the islands' own tables over five weeks to 4 December. The switch shares come from recomputing M0083's units through its weights on a recorded trial. The gauntlet shares are 256 runs a file, paired run for run on the same dice. The forward passes were compared on 1,000 inputs.

| Measure | Value | Source |
|---|---|---|
| The net's shape | 71-48-48-6, tanh on every layer | crucible.cu; SPEC-BRAIN-2 [4], [11] |
| Weights | 6,102, of the 6,144 that fit beside a second net | Where the Tank Looks [2] |
| One generation | 2,048 nets × 256 runs; 16 kept, 512 parents, σ 0.03 | Where the Tank Looks, Table IV [2] |
| Generations played | 1,357,324 in six homes over 37 days | Where the Tank Looks [2] |
| M0083's units past ±0.99 | 97.5% of the first layer, 98.5% of the second | Where the Tank Looks [2] |
| M0083 on the gauntlet | mean 0.843; C7 0.945; T3 1.000 | the one plan, D14 [13] |
| Elections since M0083 | 282 refused in a row, to 4 December | Where the Tank Looks [2] |
| CPU and GPU forward passes | agree to 2.83 ten-millionths over 1,000 inputs | SPEC-BRAIN-2 [4] |

!html(the-net/form/data.html)

Both charts are computed by tools/report/the_net_sim.py. Fig. T1 is the size formula W = n × H + H + H² + H + H × m + m, for n inputs, H hidden units a layer and m outputs (crucible's NW_MLP), worked for each home's shape, and ATTEND-plus from crucible.cu's own layout. It gives back every count the sources state (2,340; 5,766; 6,102; 8,298), and it shows that 71 is the most inputs that fit beside a second net at 48 units: 74 would take 49,968 bytes of the 49,152. Fig. T2 is a simulation of mutation alone, 0.03 × √G after G generations, against M0083's own first-layer weights read from the vault (their sha256 e51b1df9edd0, as SPEC-BRAIN-2 gives it), grouped by the age the Orrery Q report gives each block. The route, arc and memory block measures 8.40 against 7.65, the world's 10.35 against 9.13; the oldest block, dated only as about generation 0, is 17.90 against 12.65, and a line that crosses islands has no exact count of its mutations. The script also works treadcore's own test of the forward pass by hand, a net of one unit a layer (x = 0.8 gives y = −0.5078, which as a gate would be shut), the floor (1 ÷ √256 = 0.0625), and the z of stated reads: 0.47 ÷ 0.15 = 3.13, as stated; 0.59 ÷ 0.14 = 4.21, where the Orrery Q report gives 4.27 from unrounded numbers.

<!-- /form:data -->

## References

[1] P. Richeson and Claude Code, "The Orrery Q Process: A Fleet, Two Learners and a Warm Room, Traced From the Outside In," orrery `docs/orreryq-lab-report.md`, 19 November 2026.

[2] P. Richeson and Claude Code, "Where the Tank Looks: Attention, a Locked Generation, and a World for Every Tank," orrery `docs/attention-lab-report.md`, 4 December 2026, fourth edition.

[3] P. Richeson and Claude Code, "Every Test, and What It Says About the Nets: the Compilers, the Card, the Census and the Training," orrery `docs/tests-lab-report.md`, 4 December 2026.

[4] P. Richeson and Claude Code, "The Brain, Version 2: One Net," treadcore `documentation/SPEC-BRAIN-2.md`, declared 3 December 2026; SENSES-71, 4 December 2026.

[5] P. Richeson and Claude Code, "Halfway to One Net: the Generations Timed, the Walls Mended, and a GPU Champion at Treadcore's Wheel," orrery `docs/one-net-mid-lab-report.md`, 3 December 2026.

[6] P. Richeson and Claude Code, "More Brains: Versions, Roles, Senses and a League of Models," orrery `docs/brains.md`, 29 October 2026.

[7] P. Richeson and Claude Code, "Many Versions of One Brain: What the A/B Found, and Whole-Number Choices of Rewritten Functions," orrery `docs/brain-versions-lab-report.md`, 30 October 2026.

[8] P. Richeson and Claude Code, "The Nets Explorer: Every Learned Net, Where It Has Been, and a Vault That Keeps Only on Request," orrery `docs/nets-lab-report.md`, 3 November 2026.

[9] P. Richeson and Claude Code, "Training the Learned Tank Anywhere, Playing It in Rust: the Design of the Learning Process," treadcore `documentation/LEARNING-DESIGN.md`, 28 October 2026.

[10] treadcore, "The brain's map," `documentation/BRAIN-MAP.md` (generated by `scripts/brainmap.py`; the entry for `net.rs`), treadcore main 2dcff0b, 4 December 2026.

[11] crucible, `src/crucible.cu`: the header, the world's constants (lines 240–277), `think` (1066–1095), the gate (1586–1609), a duel's pay (2916), `choose` and `breed` (3209–3232); treadcore main 2dcff0b, read 7 December 2026.

[12] treadcore, `source/treadcore-brain/src/onenet.rs`: the CPU's `think`, the `TCNET2` file, and the test `the_forward_pass_is_crucibles_think_by_hand`; treadcore main 2dcff0b.

[13] P. Richeson and Claude Code, "The One Plan," orrery `docs/plan.md`: the census of 4 December, M6's long run, the ATTEND trial (T1), and D14, 4–5 December 2026, with the commits that recorded them (21af4e6, 312e453, f508bc7).

[14] F. P. Such, V. Madhavan, E. Conti, J. Lehman, K. O. Stanley, and J. Clune, "Deep neuroevolution: Genetic algorithms are a competitive alternative for training deep neural networks for reinforcement learning," arXiv:1712.06567, 2017.

[15] L. Van Valen, "A new evolutionary law," *Evolutionary Theory*, vol. 1, pp. 1–30, 1973.

[16] Object Management Group, "Unified Modeling Language, version 2.5.1," OMG formal/17-12-05, 2017.
