# Reading a Growing Game Brain: Terrain, Spectrum, Matrix and Sensor Views of a Fleet's Search

*Paul Richeson · Lab Report — IEEE Format · 30 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/analysis.py`, `src/analysis.rs`, `tools/plans/treadcore-view.py`;
`docs/algorhythm-lab-report.md`, `docs/brain-versions-lab-report.md`.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(analysis/form/seal.html)

**TL;DR.** From 1430 past reads, the terrain shows no hill above today's defaults and one interior maximum, at −0.183; the shipped net's first layer has 85% of its entries near zero, and the plain champions' weight norm grew from 118 to 563. These views say where to look; only a census proves a change.

**Question.** What can a fleet's own records show about the shape of its search and about what its game brain has become, and how far can each view be trusted?

**Summary.** Five analysis views were added to the console, all computed from existing records, with no new games and no added dependencies. The terrain, a precision-weighted Gaussian-kernel average of 1430 census reads with a constant that shrinks thin ground toward zero, shows no local maximum above today's defaults on six dial pairs: the height never exceeded +0.062, the one interior maximum, kite_in by castle_inside, stands at −0.183 with support 78, and lowering longshot_every and kite_in together costs up to about 6.7 points a seat. Shrinkage, an untested additive correction and reads that cluster where the search went make the absence of a peak weak evidence. Across 1091 plain champions the weight norm grew from 118.2 to 563.1, and across 45 hybrid champions from 14.3 to 58.3, with the first and last nets nearly unrelated in direction (cosines 0.27 and 0.02); that this growth produced skill is not shown. The shipped net's first layer, 143 by 64, has 85% of its entries near zero, a stable rank of 3.4 and an effective rank of 58. The hint inputs are the faintest group, at a mean norm of 0.38. Three follow-ups need games: a census at the interior maximum, a test of norm against strength, and an occlusion census of the sensor groups.

!html(analysis/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed this story in four places. Also on 30 October, *Too Many Shots* changed the game (version 3) and moved castle_inside's default from 6.53 to 2, where a decree now holds it: the one interior maximum found here, at castle_inside 9.23, stands on a dial the search no longer moves. On 1 November, *A Terrain for Each Dataset* rebuilt the Terrain tab, which by then drew on 76 to 109 reads, from rows that mostly carried no commit and a ledger that stopped on 28 October, with heights set by the gains promotions claimed; it now reads 2,675 reads from every census's own directory, counts on a pair only the reads that moved one of its two dials, and draws sixteen datasets. On 3 December the brain's version 2 was declared, one net for the CPU and the cards, and from 4 December the tank reads 71 senses through two layers of 48, not the shipped net's 143 inputs (*The Net, Explained*, 7 December). And on 4 December, *Where the Tank Looks* took up two of Section VI's follow-ups for a later net, M0083: its weights grew as mutation alone would grow them, so their sizes do not say which senses it uses, and its sense census measured that instead, by taking each group of senses away.

<!-- /form:update -->

**Abstract.** We add five analysis views to the console that runs a fleet's search over a tank game's brain: a fitness terrain
estimated from past census reads, a spectrogram of network weights across champions, a singular-value reading of each
weight matrix and of their product, a sensor map drawn as the tank's own compass, and a diagram of the fleet's
orchestration. All are computed from existing records, with no new games and no added dependencies. From 1430 reads, six
dial pairs show no local maximum above today's defaults; one interior maximum appears, at -0.183. This does not show
that none exists, because the estimator shrinks heights and rests on an additive correction we did not validate. The
shipped first-layer matrix has 85% of its entries near zero and a stable rank of 3.4 against an effective rank of 58.
Across 1091 plain champions the weight norm grew from 118 to 563, and we do not show that this growth produced skill.
These views suggest where to look. Only a census proves a change.

**Index Terms:** fitness landscape analysis, kernel regression, neural network visualization, singular value
decomposition, simulation-based search, visual analytics.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** A team of computers plays a tank game over and over, looking for a better way for the tank to think. Most of the time they ask just one thing: is this new way better than the old one? Paul wanted to see more than yes or no. So we made five new pictures, all from games already played. One is a map of hills, where high ground means the tank did better. One shows the tank's brain growing, a stripe for each new champion. One looks inside the brain's tables of numbers. One shows what the tank can hear, drawn like its own compass. And one shows the computers' work on its way. The map had no hill higher than where the tank stands now, and the brain's numbers had grown much bigger, but bigger is not the same as better. The pictures show where to look; only more games can prove it. (Figs. P1 and P2.)

!html(analysis/form/pass1.html)

**For everyone.** The fleet judges a candidate brain by a census: paired games against today's settings, on shared seeds, giving a gain in points a seat. Orrery, the console that runs the fleet, now also reads the records it already has in five ways, with no new games. The Terrain tab maps the gain over pairs of dials from 1430 past reads: no hill rises above today's defaults, and the one interior maximum stands at −0.183. The Spectrum tab follows the nets across champions: in 1091 plain champions, the weight norm grew from 118 to 563. The Matrices tab reads each layer of the shipped net: 85% of the first layer's entries are near zero. The Senses tab draws what the first layer hears, as the tank's own compass, and the hints are the faintest. The Fleet tab draws the road to main. Each view says where to look; only a census proves a change. (Figs. P3 and P4.)

!html(analysis/form/pass2.html)

**For the engineer.** The terrain measures a dial in doublings, x = log₂(v ÷ v₀), where v is its value in a read and v₀ is today's. On a 30 by 30 grid, its height is z = Σ kᵢ × wᵢ × dᵢ ÷ (Σ kᵢ × wᵢ + 2), where dᵢ is read i's gain, corrected for later promotions, wᵢ = 1 ÷ (sᵢ² + 0.25) is its precision weight from its standard error sᵢ, and kᵢ is a Gaussian kernel; the 2 pulls thin ground toward zero. A weight matrix with largest singular value s₁ has stable rank F² ÷ s₁², where F is its Frobenius norm; its effective rank counts the singular values above 0.01 s₁: 3.4 and 58 for the shipped first layer. Between the first champion and the last, cos θ = (a² + b² − δ²) ÷ (2 × a × b), where a and b are their norms and δ the drift between them: 0.27 for the plain lineage, 0.02 for the hybrid. (Figs. P5 and P6.)

!html(analysis/form/pass3.html)

<!-- /form:passes -->

## I. Introduction

<!-- form:map1 -->

!html(analysis/form/map1.html)

<!-- /form:map1 -->

The fleet evaluates a candidate by a census: paired games against the current defaults, on shared seeds, giving a gain
in points a seat and its standard error. Candidates that survive a sequential read, a held-out read and a families gate
are promoted. That machinery answers one question well: is this candidate better? It says little about the shape of
what is being searched, or what a net has become after a thousand champions.

<!-- form:s1 -->

!html(analysis/form/s1.html)

<!-- /form:s1 -->

<!-- form:b1 -->

!html(analysis/form/b1.html)

<!-- /form:b1 -->

The operator asked for that view: "I want 3D local maxima," "something like a spectrogram," "analysis of the matrix
tables, and their transform," and the input sensors "as it would be seen by the inputs." This report describes how those
views are computed, what they showed on the first reading, and how far each can be trusted.

<!-- form:g1 -->

!html(analysis/form/g1.html)

<!-- /form:g1 -->

## II. Prior Work

<!-- form:map2 -->

!html(analysis/form/map2.html)

<!-- /form:map2 -->

Fitness landscape analysis treats a search space as a surface and characterizes it. Pitzer and Affenzeller [1] and
Malan [2] survey the field. Local Optima Networks [3] compress a landscape to its optima and the moves between them, and
Search Trajectory Networks have been applied to neuroevolution [4]. Li et al. [5] plot two-dimensional loss surfaces
along random directions, using filter normalization so that plots of different nets can be compared. Martin and Mahoney
[6], [7] read the singular values of weight matrices through training, and describe phases of implicit
self-regularization. Zeiler and Fergus [8] map what a vision network attends to by occluding parts of its input.

<!-- form:s2 -->

!html(analysis/form/s2.html)

<!-- /form:s2 -->

<!-- form:b2 -->

!html(analysis/form/b2.html)

<!-- /form:b2 -->

We borrow a form from each, and three differences matter. Our terrain is estimated from reads the search had already
made, not from a designed grid. Our fitness is a noisy game result, not a differentiable loss. And our sensor view shows
weight magnitudes, not the occlusion test of [8]: it says what the first layer could hear, not what changes the tank's
behavior. "Spectrogram" is our analogy: time runs across, as in the audio form, but the vertical axis is singular-value
rank, not frequency.

<!-- form:g2 -->

!html(analysis/form/g2.html)

<!-- /form:g2 -->

## III. Method

<!-- form:map3 -->

!html(analysis/form/map3.html)

<!-- /form:map3 -->

<!-- form:s3 -->

!html(analysis/form/s3.html)

<!-- /form:s3 -->

### A. The fitness terrain

Each usable ledger row, with at least 12 seeds and a baseline at the plain defaults, gives a dial vector and a gain. The five
dials most often moved give six of their pairs. Each dial is measured in doublings from today's value, x = log2(v / v0),
limited to ±2.5. The surface on a 30 by 30 grid is a Gaussian-kernel average with an added constant in the denominator:

    z(x, y) = sum(k_i w_i d_i) / (sum(k_i w_i) + 2)

<!-- form:g3 -->

!html(analysis/form/g3.html)

<!-- /form:g3 -->

Here d_i is the read's gain, w_i = 1 / (s_i^2 + 0.25) is its precision weight, and k_i is the Gaussian kernel at
bandwidth one tenth of the wider axis, and no less than 0.15 doublings. The constant 2 pulls thinly supported ground toward zero, so one lucky read
cannot raise a hill. A local maximum is an interior grid point at least as high as its eight neighbors, with support of
2 or more.

<!-- form:s4 -->

!html(analysis/form/s4.html)

<!-- /form:s4 -->

Reads were taken against whatever the defaults were that day. To bring them to one baseline, we subtract the held-out
gains of every promotion since: d_i = raw d_i minus the sum of g_p. This assumes that gains add and that held-out gains
are unbiased. Neither has been tested here.

<!-- form:g4 -->

!html(analysis/form/g4.html)

<!-- /form:g4 -->

<!-- form:b3 -->

!html(analysis/form/b3.html)

<!-- /form:b3 -->

The surface is drawn by the painter's algorithm: isometric, back to front, in filled triangles, with quarter-point
terraces in place of contour lines. Height and color are floored at -3, because valleys near -7 otherwise flatten the
ground near today. Color fades where support is thin. The floor is a drawing choice, and the page says so.

<!-- form:g5 -->

!html(analysis/form/g5.html)

<!-- /form:g5 -->

### B. The weight spectrogram

For each champion file, up to 48 evenly spaced in time, we take the singular values of the 32 by 32 middle layer by Jacobi rotation in pure Python.
Each champion becomes a column, strongest direction at the top. Beside it we plot two lines over the whole net: the
norm |w_t| and the drift from the first champion |w_t - w_0|. A second heat map shows each promoted dial over
the promotions, in doublings from its first value.

<!-- form:s5 -->

!html(analysis/form/s5.html)

<!-- /form:s5 -->

### C. Matrix tables and their transform

For each layer W of the shipped net `bc2.bin` we report the largest singular value s1, the Frobenius norm,
the stable rank (Frobenius / s1)^2, the effective rank (the count of singular values above 0.01 s1), and the share of
entries under 1% of the largest entry. The product W3 W2 W1 gives a linear map from senses to outputs, reduced to a
grid of input groups by outputs. It ignores the activations, so it says what could reach an output if nothing bent.

<!-- form:s6 -->

!html(analysis/form/s6.html)

<!-- /form:s6 -->

### D. The senses and the fleet

The first 88 inputs are 8 compass sectors by 11 channels. We draw these as a disc with the tank's forward at the top and a ring per channel, each cell lit by the norm of its first-layer weights. The remaining inputs are drawn as
instruments, one bar per number. The Fleet tab draws the road from trial sources to main as boxes and arrows, with live
counts from the queue.

<!-- form:s7 -->

!html(analysis/form/s7.html)

<!-- /form:s7 -->

## IV. Results

<!-- form:map4 -->

!html(analysis/form/map4.html)

<!-- /form:map4 -->

Readings were taken on 30 October 2026 at 17:18, while only one machine could be reached, so the counts are a snapshot.

<!-- form:s8 -->

!html(analysis/form/s8.html)

<!-- /form:s8 -->

### A. Terrain

![The Terrain tab over longshot_every and kite_in](analysis/terrain.png)

*Fig. 1. Gain over today's defaults, floored at -3, from 1430 reads. Today's defaults stand at the ring. The bright corner is the floor, not a summit: red is loss.*

<!-- form:s9 -->

!html(analysis/form/s9.html)

<!-- /form:s9 -->

Across all six pairs the height never exceeded +0.062, and five pairs have no interior local maximum. The sixth,
`kite_in` by `castle_inside`, has one, at -0.183 with support 78, near `kite_in` 1.92 and `castle_inside` 9.23. Lowering
`longshot_every` and `kite_in` together costs up to about 6.7 points a seat, so the search's movement along that
direction looks well founded.

<!-- form:g6 -->

!html(analysis/form/g6.html)

<!-- /form:g6 -->

<!-- form:b4 -->

!html(analysis/form/b4.html)

<!-- /form:b4 -->

The tempting reading is that today's defaults sit at a local summit, and these data cannot carry it. Shrinkage and
smoothing lower true peaks. The promotion correction can push older reads downward by construction. A slice through two dials
averages over all the others. And the reads cluster where the search chose to go.

<!-- form:g7 -->

!html(analysis/form/g7.html)

<!-- /form:g7 -->

### B. Growth

![The Spectrum tab, hybrid islands](analysis/spectrum.png)

*Fig. 2. Hybrid champions: singular values by champion, weight norm, drift from the first, and the promoted dials below.*

**Table I. Growth across champions.**

| | Plain | Hybrid |
|---|---:|---:|
| Champions | 1091 | 45 |
| Norm, first to last | 118.2 to 563.1 | 14.3 to 58.3 |
| Drift from first | 543.2 | 59.7 |
| Cosine, first to last | 0.27 | 0.02 |
| Middle layer largest singular value, last | 127.0 | 14.2 |
| Middle layer smallest singular value, last | 1.44 | 0.14 |

<!-- form:s10 -->

!html(analysis/form/s10.html)

<!-- /form:s10 -->

The cosine is computed from the norms and drift by the law of cosines. In both lineages the norm grew about fourfold,
and the first and last nets are nearly unrelated in direction, the hybrid's almost orthogonal. *[Correction, 7 December 2026: The norm grew about fourfold in the hybrid lineage, 58.3 ÷ 14.3 = 4.08, but nearly fivefold in the plain one, 563.1 ÷ 118.2 = 4.76.]* Fig. 2 shows the whole
spectrum brightening together as the norm rises. Growth in scale alone could produce this, and it need not mean added
capacity. We have not compared norm with strength, nor have we normalized for scale, as [5] does when comparing nets.

<!-- form:g8 -->

!html(analysis/form/g8.html)

<!-- /form:g8 -->

### C. The matrices

![The Matrices tab for bc2.bin](analysis/matrices.png)

*Fig. 3. Singular values by layer, and the end-to-end map from groups of senses to outputs.*

**Table II. The layers of `bc2.bin`.**

| Layer | Size | Largest | Frobenius | Stable rank | Effective rank | Near zero |
|---|---|---:|---:|---:|---:|---:|
| 1 | 143 × 64 | 36.3 | 67.1 | 3.4 | 58 of 64 | 85% |
| 2 | 64 × 64 | 9.7 | 24.2 | 6.3 | 58 of 64 | 39% |
| 3 | 64 × 47 | 6.8 | 14.9 | 4.8 | 47 of 47 | 15% |

<!-- form:s11 -->

!html(analysis/form/s11.html)

<!-- /form:s11 -->

The gap between stable and effective rank says each layer has a few strong directions and many weak but non-zero ones.
Layers 1 and 2 each have six directions under the 1% line; layer 3 uses all 47. This is a description of the
matrix. It does not show that the weak directions are unused in play, and it does not identify any part as safe to prune.

<!-- form:g9 -->

!html(analysis/form/g9.html)

<!-- /form:g9 -->

### D. The senses

![The Senses tab](analysis/senses.png)

*Fig. 4. First-layer weight by sense, as the tank has it: forward at the top, a ring per channel, instruments at the right.*

**Table III. Mean first-layer weight norm by input group.**

| Group | Mean norm | | Group | Mean norm |
|---|---:|---|---|---:|
| Air | 8.36 | | Contacts | 2.90 |
| Body | 5.68 | | Shells | 2.20 |
| Compass | 3.60 | | Hints | 0.38 |
| Navigation | 3.57 | | | |

<!-- form:s12 -->

!html(analysis/form/s12.html)

<!-- /form:s12 -->

The hint inputs are the faintest group by an order of magnitude, and no input is fully silent. *[Correction, 7 December 2026: Against the next faintest group, Shells at 2.20, the hints' 0.38 is a factor of 5.8, short of ten; against the mean of the other six groups, 4.385, it is a factor of 11.5.]* Weight magnitude depends
on input scale, so an input with large values can matter with small weights. An occlusion test in the manner of [8],
blanking each group and running a census, would measure this directly, and we have not run it.

<!-- form:g10 -->

!html(analysis/form/g10.html)

<!-- /form:g10 -->

### E. The fleet

![The Fleet tab](analysis/fleet.png)

*Fig. 5. How the new fleet orchestrates: three sources of trials, one road to main, and the machinery around it.*

<!-- form:s13 -->

!html(analysis/form/s13.html)

<!-- /form:s13 -->

At this reading the road held 38 candidates waiting on a first read and 38 reading on, with 43 dropped, 9 passed, 2 waiting on a
held-out read, and 5 promoted. The transform trainer was at step 5 of 30, with no slot yet filled.

<!-- form:g11 -->

!html(analysis/form/g11.html)

<!-- /form:g11 -->

## V. Limits

<!-- form:map5 -->

!html(analysis/form/map5.html)

<!-- /form:map5 -->

- **Terrain.** The correction, the shrinkage and the sampling bias listed above all affect heights. Absence of a peak is
  weak evidence, and any peak needs a census.
- **Numerical care.** Our first routine stopped Jacobi after five sweeps and returned too many values for rectangular layers, reading rank 48 from 47 outputs. It now works on the smaller Gram matrix, to convergence, and returns known answers on small test matrices. Values near 1e-6 of the largest would still be unreliable, since squaring loses precision.
- **Linear readings.** Singular values and the end-to-end map ignore activations and the distribution of real inputs.
- **Comparing lineages.** Plain and hybrid nets differ in shape, input and age, so Table I describes each and does not rank them.
- **A snapshot.** One brain, one moment, one thinned fleet. We did not measure how these numbers vary between runs.

<!-- form:s14 -->

!html(analysis/form/s14.html)

<!-- /form:s14 -->

## VI. Conclusion

<!-- form:map6 -->

!html(analysis/form/map6.html)

<!-- /form:map6 -->

A fleet's records hold more than its verdicts. For no added games, the console now shows the terrain around today's
dials, how the nets have grown, what each matrix does, and what the first layer hears. The first reading suggests three
follow-ups: run a census at the one interior maximum, test whether norm growth tracks strength, and run an occlusion
census of the sensor groups, starting with the hints. Each is a question these views raised and only games can answer.

<!-- form:s15 -->

!html(analysis/form/s15.html)

<!-- /form:s15 -->

## Acknowledgment

Paul Richeson directed this work and chose the views. Claude (Anthropic) wrote the code and drafted this report.

<!-- form:data -->

## Test Data and Simulations

Every view was computed on 30 October 2026 at 17:18 from records the fleet already kept, with no new games, while only one machine could be reached, so every count is a snapshot. The terrain used 1430 census reads, each usable row with at least 12 seeds and a baseline at the plain defaults, averaged on a 30 by 30 grid for six pairs of the five most-moved dials. The spectrum took up to 48 champion files, evenly spaced in time, from 1091 plain and 45 hybrid champions, and found their singular values by Jacobi rotation in pure Python. The matrix tables and the senses read the three layers of the shipped net, bc2.bin; the fleet's counts came from the queue. No reading was repeated, so how these numbers vary between runs was not measured.

| View | What was read | Value |
|---|---|---|
| Terrain | Highest point over six dial pairs, from 1430 reads | +0.062 |
| Terrain | The one interior maximum, kite_in by castle_inside, support 78 | −0.183 |
| Terrain | Lowering longshot_every and kite_in together | costs up to about 6.7 points a seat |
| Spectrum | Weight norm, first to last: plain (1091 champions), hybrid (45) | 118.2 to 563.1; 14.3 to 58.3 |
| Spectrum | Cosine, first net to last: plain, hybrid | 0.27; 0.02 |
| Matrices | First layer of bc2.bin, 143 × 64: near zero, stable rank, effective rank | 85%; 3.4; 58 of 64 |
| Senses | Mean first-layer weight norm: strongest and faintest group | Air 8.36; Hints 0.38 |
| Fleet | Road to main: waiting, reading on, dropped, passed, held-out, promoted | 38, 38, 43, 9, 2, 5 |

!html(analysis/form/data.html)

Fig. T1 is not a simulation: it is a replay of the stable ranks in Table II of the report, with each layer's effective rank beside it. Fig. T2 is computed, not measured: it runs the terrain's estimator, z = Σ kᵢ × wᵢ × dᵢ ÷ (Σ kᵢ × wᵢ + 2), forward for ground where every nearby read has the same gain d. Then z = d × W ÷ (W + 2), where W, the sum of kᵢ × wᵢ, is the weight of the reads near the point, kᵢ their kernel and wᵢ their precision. It shows how the constant 2 holds a thinly supported hill down: at W = 2, half the gain is kept; at W = 16, about 0.89 of it.

<!-- /form:data -->

## References

[1] E. Pitzer and M. Affenzeller, "A comprehensive survey on fitness landscape analysis," in *Recent Advances in Intelligent Engineering Systems*. Springer, 2012.

[2] K. M. Malan, "A survey of advances in landscape analysis for optimisation," *Algorithms*, vol. 14, no. 2, 2021.

[3] G. Ochoa, S. Verel, F. Daolio, and M. Tomassini, "Local optima networks: A new model of combinatorial fitness landscapes," in *Recent Advances in the Theory and Application of Fitness Landscapes*. Springer, 2014.

[4] L. Sarti and G. Ochoa, "A NEAT visualisation of neuroevolution trajectories," in *Applications of Evolutionary Computation*. Springer, 2021.

[5] H. Li, Z. Xu, G. Taylor, C. Studer, and T. Goldstein, "Visualizing the loss landscape of neural nets," in *Advances in Neural Information Processing Systems*, 2018. arXiv:1712.09913.

[6] C. H. Martin and M. W. Mahoney, "Implicit self-regularization in deep neural networks: Evidence from random matrix theory and implications for learning," *J. Mach. Learn. Res.*, vol. 22, 2021. arXiv:1810.01075.

[7] C. H. Martin and M. W. Mahoney, "Traditional and heavy-tailed self regularization in neural network models," in *Proc. Int. Conf. Machine Learning*, 2019. arXiv:1901.08276.

[8] M. D. Zeiler and R. Fergus, "Visualizing and understanding convolutional networks," in *Proc. European Conf. Computer Vision*, 2014. arXiv:1311.2901.
