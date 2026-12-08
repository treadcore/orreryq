# Too Many Shots: Ammunition, Walls and Castles as Balance Levers in a Tank Game

*Paul Richeson · Lab Report — IEEE Format · 30 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: treadcore `source/treadcore-sim/src/rules.rs`, `source/treadcore-brain/src/front.rs`,
`source/treadcore-brain/src/ledger.rs`; orrery `tools/plans/treadcore.py`.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(balance/form/seal.html)

**TL;DR.** Less depot supply, walls, a castle limit and trip rewards cut shots only from 5.53 to 4.72 a tank-minute (1.9 standard errors, just under the bar of two), while strike drone hits rose from 63 to 95, and about 99% of shots were mortars. A 12-second mortar reload then halved shots to 2.74, with more strikes and more tanks destroyed.

**Question.** Can less ammunition, walls and castle limits answer an operator's complaint of too many shots in a tank game, and if not, what does?

**Summary.** An operator watching bot matches of treadcore, a tank game, reported too many shots. Game 3 answered with supply, walls and scoring: depots now make one item a second, shared, with a store of 20 of each kind, in place of an unlimited two shells and two drones a second per tank; a tank in a castle takes half damage from drones; each turret past two within 12 tiles adds half a reload to all; new rewards pay for full sorties, low returns, rotation between bases and standing castles; and a new sensor names the best base. Over eight 8-minute matches of 16 tanks on one map, naval, on the same seeds, shots fell from 5.53 to 4.72 per tank-minute: a drop of 0.80 with a paired standard error of 0.42, or 1.9 standard errors, just under the project's bar of two. Strike drone hits rose from 63 to 95 a match, 2.5 standard errors. About 99% of shots are indirect, which walls do not stop, and 20 pillboxes could supply up to 2 shells a second against about 1.7 from ten depots. The operator then chose a longer mortar reload: at 12 s, shots halved to 2.74 a tank-minute, but strike hits rose to 100 and tanks destroyed to 41, from 63 and 29 in the old game. With both new plans on as well, shots fell to 1.88 and strike hits rose to 170. No census has read these changes, and no person has played them.

!html(balance/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed parts of this story. On 2 November, *The Day's Difference* reports game 5: a pillbox that is hit loses the shells it held and is refilled by a depot of its side within 12 tiles, so pillboxes no longer stand as Table II leaves them. On 6 November, *Every Generation on Film* and *Round the Corner* report game 9, in which a wall falls to the gun: two direct hits aimed at a wall tile bring it and its neighbor down, and a mortar's splash still fells a wall at once. On 13 November, *Always Forward* reports that a seed's swing in the census, 4.6 to 5.3 a seat until then, rose to 10 to 12 when `advance_plan` forward and `mine_plan` raid became the defaults on the evening of 30 October, and settled at about 7 to 8 after game 8; it and *Winning Scalars* (20 November) record the search moving `mine_plan` from 2 to 1, raid to line, credited with +2.05 held out. No later report measures shots per tank-minute again.

<!-- /form:update -->

**Abstract.** An operator watching bot matches of a tank game reported too many shots being fired. We changed the game's supply, walls and
scoring in response, and measured the result. Depots now make one item a second, shared, in place of an unlimited
two shells and two drones a second per tank. Walls gain a second purpose: a tank inside a castle takes half damage from
drones. Turrets past two in one castle slow all of that castle's guns, and new rewards pay for whole supply trips, rotating
between bases, and standing castles. Over eight seeds of one map, shots fell from 5.53 to 4.72 per tank-minute, a difference
of 1.9 standard errors, which is just below our bar. Strike drone hits rose from 63 to 95 a match. We therefore have not solved
the reported problem. Nearly all shots are indirect, and our arithmetic suggests pillboxes can now supply more shells
than depots. We review how other games use walls and occlusion, and we state what to test next. No census of these changes has finished.

**Index Terms:** game balance, line of sight, real-time strategy, resource economy, reward shaping, simulation.

---

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Little tanks drive around a map and shoot at each other, and computers drive them all. Someone watching said: too much shooting! So we changed the game. The places where tanks fill up on shells, the depots, now hand out less, and everyone shares. A tank hiding inside its castle walls gets hurt less by the flying drones. Tanks get prizes for good trips out and back. Then we counted the shots. There were a few fewer, but not enough to be sure, and the drones hit more. Almost every shot was a lob, which flies over walls, so walls could not stop it. So we made the lobbing gun wait longer between shots. That cut the shots in half, but the drones got busier. Next, a real person needs to play it and say whether it is fun. (Figs. P1 and P2.)

!html(balance/form/pass1.html)

**For everyone.** Four parties are in this story. The operator, Paul, watched bot matches, named the levers and chose the rules; Claude wrote the code and ran the measurements; the rule brain drives every tank; and the fleet's search tunes the brain's numbers by the score each seat earns. Game 3 made depots make one item a second for all who draw on them, gave a tank in a castle half damage from drones, slowed a castle's guns past two, and paid new rewards for whole supply trips, rotation and standing castles. We played eight 8-minute matches of 16 tanks on one map, old game and new, on the same seeds, and counted. Shots fell 15%, too little to be sure, and strike drone hits rose by about half. Nearly every shot was a mortar, which walls do not stop. So the operator lengthened the mortar's reload: at 12 s, shots halved, but strikes and kills rose. (Figs. P3 and P4.)

!html(balance/form/pass2.html)

**For the engineer.** Shots are a rate, r = N ÷ (n × T): N shots in a match of n = 16 tanks over T = 8 minutes. A change is read as z = Δ ÷ SE, where Δ is the mean paired difference over the 8 seeds and SE its standard error: shots give 0.80 ÷ 0.42, about 1.9, under the bar of 2; strike hits 32 ÷ 13, about 2.5. Supply adds rates: 20 pillboxes at one shell in 10 s give 2 shells a second; ten depots at one item a second, round six kinds, give 10 ÷ 6, about 1.7. The hit rate h = hits ÷ shots stays between 0.26 and 0.31, so a 12-second reload cuts r to 2.74 without better aim. Shaping F = γP(s₁) − P(s₀), with P a potential over states, s₀ and s₁ the states before and after a step and γ the discount, leaves the best policy unchanged; these rewards are not of that form, so they can be farmed. (Figs. P5 and P6.)

!html(balance/form/pass3.html)

<!-- /form:passes -->

## I. Introduction

<!-- form:map1 -->

!html(balance/form/map1.html)

<!-- /form:map1 -->

A game's balance is partly a question of how much shooting it allows. If shots are free, position and timing stop mattering,
and if they are too scarce, a player spends the match driving to supply and not fighting. The operator asked for "a balance
play" that still allows shooting and stays fun.

<!-- form:s1 -->

!html(balance/form/s1.html)

<!-- /form:s1 -->

The operator named six levers: less ammunition; rewards for leaving a base full and returning low; rotation between bases;
a sensor for base ammunition, distance and direction; a soft limit on turrets and bases past two per castle; and walls that stop direct
shots and reduce drone damage. This report describes each, what it does, and what we measured.

<!-- form:g1 -->

!html(balance/form/g1.html)

<!-- /form:g1 -->

## II. How Other Games Treat Walls and Occlusion

<!-- form:map2 -->

!html(balance/form/map2.html)

<!-- /form:map2 -->

We searched for how comparable games use walls, cover and supply. Sources vary in quality, and several are community
wikis or forum posts, so we mark them. We did not play or test these games ourselves.

<!-- form:s2 -->

!html(balance/form/s2.html)

<!-- /form:s2 -->

**Table I. Walls and occlusion in other games.**

| Game | Rule | Lesson | Source quality |
|---|---|---|---|
| Bolo (1987) | Walls and trees block bullets; a tank enclosed in forest cannot be seen; trees are the builder's money | The direct ancestor of our rules | Project documents [1], [2] |
| Logo Bolo | Bases hold limited armor and ammunition that regenerate slowly | A precedent for a shared depot store | A re-creation's README [2] |
| Red Alert | Concrete walls block direct fire such as tank cannon; artillery and aircraft are unaffected | Walls that stop one class of weapon make weapon choice matter | Search summary of a community wiki [3] |
| Red Alert 2 | Some tanks fire over walls | Exceptions can carry a unit's identity | As above [3] |
| Company of Heroes 2 | Heavy cover reported as -50% damage, by direction; accuracy penalties in cover | A visible, large, simple bonus | Forum report and patch note [4]; no official source found |
| StarCraft: Brood War | About a 53% hit chance from low ground or under trees; sources disagree on the exact figure | Occlusion as a chance, not a wall | Community wikis [5], [6] |
| Age of Empires II | Palisades slow enemies and give early warning | Walls buy time and warning, not only protection | Community wiki [7] |

<!-- form:g2 -->

!html(balance/form/g2.html)

<!-- /form:g2 -->

Three patterns recur. Walls differ by weapon class, so a wall alone is not a complete answer. Cover works best when it is easy to see. And
walls often buy time as much as they reduce damage. For supply, a Cornell lecture frames resources as sources and sinks and warns that
underpriced actions get overused [8], which matches what we see. Deus Ex: Human Revolution shows the risk on the other side: cutting ammunition drew complaints
of scarcity [9].

<!-- form:g3 -->

!html(balance/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(balance/form/b1.html)

<!-- /form:b1 -->

For rewards, Ng, Harada and Russell show that shaping of the form γΦ(s′) − Φ(s) leaves optimal policies unchanged, and they
discuss agents looping to collect a bonus [10]. Our new rewards are not of that form. They change what the search prefers, on purpose, and so they can be farmed.

<!-- form:g4 -->

!html(balance/form/g4.html)

<!-- /form:g4 -->

## III. The Changes

<!-- form:map3 -->

!html(balance/form/map3.html)

<!-- /form:map3 -->

**Table II. What changed (game version 3).**

| Lever | Before | Now |
|---|---|---|
| Depot supply | 2 shells/s and 2 drones/s for each tank, unlimited | 1 item/s in all, round 6 kinds; store of 20 each, shared; starts empty |
| Pillboxes | Hold 8, regrow 1 per 10 s | Unchanged, at the operator's choice |
| Trees | Never regrew | Regrow after 2 minutes |
| Tank in a castle | No protection from drones | Half drone damage, with 8 walls within 6 tiles |
| Turrets past 2 within 12 tiles | Full rate | Each extra adds half a reload to all |
| `castle_inside` default | 6.53 | 2 |

<!-- form:s3 -->

!html(balance/form/s3.html)

<!-- /form:s3 -->

**Walls.** A wall already blocked flat shots and pillbox fire through line of sight. We left indirect shells unchanged, following Red
Alert's distinction, so walls do not make a castle immune. The 50% share is our starting figure, taken from the reported Company of Heroes 2 value, and
no test has tuned it.

<!-- form:g5 -->

!html(balance/form/g5.html)

<!-- /form:g5 -->

**The soft limit.** We read "castles of turrets and bases more than 2" as discouraging more than two guns in one castle. Nothing refuses a build.
Depots are fixed by the map and are not limited in play. Held score no longer counts guns past two in a group.
Depot holdings still count in full, so the limit on bases is weaker than the limit on turrets.

<!-- form:g6 -->

!html(balance/form/g6.html)

<!-- /form:g6 -->

<!-- form:b2 -->

!html(balance/form/b2.html)

<!-- /form:b2 -->

**Rewards.** Each is added to a seat's score, and so shapes what the fleet's search selects.

**Table III. New rewards.**

| Reward | Paid for | Weight | Guard against farming |
|---|---|---:|---|
| Full sortie | Leaving a base at 90% shells or more | 0.5 | Needs a shot fired since the last sortie |
| Low return | Reaching a base at 25% shells or less | 0.5 | Needs shells to be spent |
| Rotation | Reaching a base other than the last | 0.75 | That base must hold at least 5 shells |
| Castle | Each castle standing, over match length | 3.0 | Needs a gun among 8 walls; extra guns add nothing |
| Enemy base entry | Each visit | 0.5 | Once a visit; no guard against repeat visits |
| Raid | Mine laid past the battle line, then home alive | 1.5 | Needs the return |
| Mine hit | Hostile tank caught | 1.0 | None needed |

<!-- form:g7 -->

!html(balance/form/g7.html)

<!-- /form:g7 -->

These weights are starting guesses. A tank could still earn the low return by firing wildly, because the reward does not ask whether its
shots hit. The existing direct-hit reward does not cover mortars, which are nearly all the shots.

<!-- form:g8 -->

!html(balance/form/g8.html)

<!-- /form:g8 -->

**The sensor.** Four new inputs give the best base's shells, distance and bearing, where "best" means most shells for the road. The transform now
takes 153 inputs. The trained nets keep their 143, because every net on file was made for that shape, so they do not see this sensor. The rule brain uses it too:
`home_pick` sends a tank to the best base in place of the nearest, and it is on by default.

<!-- form:g9 -->

!html(balance/form/g9.html)

<!-- /form:g9 -->

**Battle lines and mines.** A line is where the nearest ground of ours is as far as the nearest of theirs. The choice `mine_plan` selects mines
on the approach, across the line, or a raid into an enemy base that lays one and runs. It stays off until a census reads it.

<!-- form:g10 -->

!html(balance/form/g10.html)

<!-- /form:g10 -->

## IV. Results

<!-- form:map4 -->

!html(balance/form/map4.html)

<!-- /form:map4 -->

We counted events over eight 8-minute matches of 16 tanks on one map (`naval`), on the same seeds, before the ammunition change (commit e34d762) and with every change above.

<!-- form:s4 -->

!html(balance/form/s4.html)

<!-- /form:s4 -->

**Table IV. Shooting per match (means over 8 seeds).**

| Measure | Old game | Game 3 | Change |
|---|---:|---:|---:|
| Shots per tank-minute | 5.53 | 4.72 | -15% |
| Direct shots | 7.6 | 4.8 | -37% |
| Indirect shots | 700 | 600 | -14% |
| Shells that hit something | 190 | 158 | -17% |
| Strike drone hits | 63 | 95 | +52% |
| Tanks destroyed | 29 | 35 | +22% |

<!-- form:g11 -->

!html(balance/form/g11.html)

<!-- /form:g11 -->

The drop in shots is -0.80 per tank-minute, with a paired standard error of 0.42 (1.9 standard errors), just under the project's bar of two, so we read it as likely but not established. The rise in strike hits is 32 with a standard error of 13 (2.5 standard errors), past the bar. The rise in tanks destroyed is 1.7 standard errors. (The commit message of 71f3578 gives 4.85 and 56, from arithmetic done by hand; the figures here are computed from the raw counts.)
A match is chaotic: one test's result swung from 0 to 8 seats answering a ping as the tree regrowth moved between 100 s and 180 s. Eight seeds of one map can only give a rough figure.

<!-- form:g12 -->

!html(balance/form/g12.html)

<!-- /form:g12 -->

<!-- form:b3 -->

!html(balance/form/b3.html)

<!-- /form:b3 -->

Three things stand out:

1. **Almost every shot is a mortar.** About 99% of shots are indirect. Walls stop direct fire, so walls do almost nothing about what the operator sees.
2. **Drones rose.** Strike hits increased by about half. We have not established why. Shots and strikes may be substitutes, and the kill count rose too, so the game may have grown more lethal, not less.
3. **Pillboxes may now be the larger source of shells.** With 20 pillboxes owned, regrowth could supply up to 2 shells a second across the map. Ten depots at one item a second, round six kinds, would make about 1.7. We did not count which source actually fed the shots, and refineries also supply shells.

<!-- form:g13 -->

!html(balance/form/g13.html)

<!-- /form:g13 -->

## V. Discussion: Allowing Shooting and Keeping It Fun

<!-- form:map5 -->

!html(balance/form/map5.html)

<!-- /form:map5 -->

The aim is not fewer shots for its own sake. A shot is fun when it was a choice, when it can hit, and when missing costs something. At 5 shots
a tank-minute, each tank fires once in about 12 seconds, and 16 tanks together fire over a shot a second. With about one shell in four hitting, the air is full of misses.

<!-- form:s5 -->

!html(balance/form/s5.html)

<!-- /form:s5 -->

Ammunition is a weak lever here because tanks start with 24 shells, and a mortar shot is cheap. Cutting supply further risks the Deus Ex result, in which players simply feel starved. Three options address the shot itself, and we would test them in this order:

<!-- form:g14 -->

!html(balance/form/g14.html)

<!-- /form:g14 -->

<!-- form:b4 -->

!html(balance/form/b4.html)

<!-- /form:b4 -->

1. **Price the mortar.** A longer reload or two shells a shot targets the 99% directly and leaves direct fire free.
2. **Reward hits, not firing.** Extend the hit reward to indirect shells, and pay a small cost for a miss. The low-return reward then cannot be earned by firing wildly.
3. **Count pillbox shells.** Measure each source's share before cutting anything. The operator kept pillboxes as they are, so this needs their decision.

<!-- form:g15 -->

!html(balance/form/g15.html)

<!-- /form:g15 -->

Walls may also need more. If mortars dominate, a castle's protection against drones matters less than whether anything protects against shells. Red Alert's answer is that nothing does, and the counter is to go out and kill the artillery. That suits a game about leaving the base.

<!-- form:g16 -->

!html(balance/form/g16.html)

<!-- /form:g16 -->

## VI. Update: The Mortar, Ranges and the Advance

<!-- form:map6 -->

!html(balance/form/map6.html)

<!-- /form:map6 -->

The operator chose a longer mortar reload. Table V compares reloads on the same 8 seeds and map. Hit rate is shells that hit a target, over all shots.

<!-- form:s6 -->

!html(balance/form/s6.html)

<!-- /form:s6 -->

**Table V. Mortar reload, means over 8 seeds.**

| Measure | Old game | 4 s, game 3 | 8 s | 12 s |
|---|---:|---:|---:|---:|
| Shots per tank-minute | 5.53 | 4.72 | 3.65 | 2.74 |
| Strike drone hits | 63 | 95 | 143 | 100 |
| Tanks destroyed | 29 | 35 | 50 | 41 |
| Hit rate | 0.27 | 0.26 | 0.29 | 0.30 |

We chose 12 s, because at 8 s strike drones took up much of the slack. Against the old game, 12 s halves the shots (-2.79, paired standard error 0.31). It also raises strike hits (+37.5, standard error 8.6) and tanks destroyed (+12.4, standard error 2.8). So the air is calmer but the game is more lethal, and whether that is fun needs a person to play it. The mortar and direct shot share one gun, so a lob also delays the direct shot. A reload is only a cap, and we picked among the values by this one map and these two figures, without a census.

<!-- form:g17 -->

!html(balance/form/g17.html)

<!-- /form:g17 -->

<!-- form:b5 -->

!html(balance/form/b5.html)

<!-- /form:b5 -->

**Ranges.** The operator replaced a fixed list of locked values with one general rule: every number may have a minimum and maximum, and nothing moves it outside them. Some limits are constraints of the simulator, and some are a person's ruling. A decree is simply min = max. The brain holds to the ranges whatever it is given, and the search no longer proposes what would be clamped. Today's one decree is `castle_inside` = 2.

<!-- form:g18 -->

!html(balance/form/g18.html)

<!-- /form:g18 -->

**The advance.** New rewards pay for each tile gained on a base not of one's side (0.25), far more with a chain on something (1.0 on top), for building near the line (0.5), and for each stage done within 90 s of a capture (3.0): a call for help, a chain, wood cut, road built. The tile count is a ratchet on the seat's best distance to each base, so driving back and forth earns nothing past the first gain. A tank can still farm it by dying and pushing toward a different base. The behavior itself, `advance_plan`, stays off until a census reads it, and the scenario `a-tank-takes-a-pillbox-and-advances` shows all four stages in one run, on one seed.

<!-- form:g19 -->

!html(balance/form/g19.html)

<!-- /form:g19 -->

## VII. Limits

<!-- form:map7 -->

!html(balance/form/map7.html)

<!-- /form:map7 -->

- **No census.** The fleet began reading game 4 only today. No reward weight, wall share or crowding figure has been tested.
- **One map, eight seeds, bots only.** No person has played this version, so we have no evidence yet on whether it is fun.
- **All changes measured together.** Table IV cannot say which change did what.
- **Workers not seen.** Base workers compile, but we have not seen them on screen.
- **Thin sources.** Several game rules come from wikis and forums, and we did not verify them in play.

<!-- form:s7 -->

!html(balance/form/s7.html)

<!-- /form:s7 -->

<!-- form:b6 -->

!html(balance/form/b6.html)

<!-- /form:b6 -->

**Both plans on.** The operator then made `advance_plan` forward and `mine_plan` raid the defaults, ahead of a census, and we measured the same 8 seeds again.

<!-- form:g20 -->

!html(balance/form/g20.html)

<!-- /form:g20 -->

**Table VI. With both plans on, against the 12 s reload alone.**

| Measure | 12 s, plans off | 12 s, plans on |
|---|---:|---:|
| Shots per tank-minute | 2.74 | 1.88 |
| Strike drone hits | 100 | 170 |
| Tanks destroyed | 41 | 47 |
| Hit rate | 0.30 | 0.31 |

<!-- form:g21 -->

!html(balance/form/g21.html)

<!-- /form:g21 -->

Shots fell again, but strike hits rose by 70%. Strikes are now about 70% as common as shells, so drones may be the next thing a player notices.

<!-- form:g22 -->

!html(balance/form/g22.html)

<!-- /form:g22 -->

## VIII. Conclusion

<!-- form:map8 -->

!html(balance/form/map8.html)

<!-- /form:map8 -->

The depot change alone did not clearly reduce shots. A 12 s mortar reload halves them, at the cost of more strikes and more tanks destroyed. Drones are now the next thing to watch, so a census of game 4 should read shots, strike hits and kills together, and a person should play it before we call it balanced.

<!-- form:s8 -->

!html(balance/form/s8.html)

<!-- /form:s8 -->

## Acknowledgment

Paul Richeson set the direction and chose the rules. Claude (Anthropic) wrote the code, ran the measurements and drafted this report.

<!-- form:g23 -->

!html(balance/form/g23.html)

<!-- /form:g23 -->

<!-- form:data -->

## Test Data and Simulations

We counted events over eight 8-minute matches of 16 tanks on one map, naval, on the same eight seeds for every version: the old game, before the ammunition change; game 3, with every change of Section III; the mortar reload at 8 s and at 12 s; and 12 s with both new plans on. Each figure is a mean over the 8 seeds, and a change is read as the paired difference over the seeds against its standard error, with the project's bar at two. The hit rate is shells that hit a target, over all shots. Bots only: no census and no person has read these versions.

| Measure | Old game | 4 s, game 3 | 8 s | 12 s | 12 s, plans on |
|---|---|---|---|---|---|
| Shots per tank-minute | 5.53 | 4.72 | 3.65 | 2.74 | 1.88 |
| Strike drone hits | 63 | 95 | 143 | 100 | 170 |
| Tanks destroyed | 29 | 35 | 50 | 41 | 47 |
| Hit rate | 0.27 | 0.26 | 0.29 | 0.30 | 0.31 |

!html(balance/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the shots per tank-minute measured in Tables IV, V and VI, and Fig. T2 a replay of the strike drone hits in the same tables. The report's computed figures are its supply arithmetic, 20 pillboxes at one shell in 10 s against ten depots at one item a second round six kinds (Pass 3), and its standard errors, each change read as a paired difference over the 8 seeds.

<!-- /form:data -->

## References

[1] "Bolo FAQ and MacBolo instructions," archived documentation. https://websites.umich.edu/~archive/mac/game/war/bolo/misc/recgamesbolofaq1.9.txt

[2] B. Kurtovic, "Logo Bolo: a re-envisioning of the classic tank game by Stuart Cheshire in NetLogo." https://git.benkurtovic.com/ben/lobo

[3] Command & Conquer Wiki, "Wall." https://cnc.fandom.com/wiki/Wall_(Tiberium_Alliances)

[4] Company of Heroes 2 community pages and forums. https://www.coh2.org/guides/5732/company-of-heroes-2-basic-concepts-and-glossary

[5] Liquipedia, "Terrain Features," StarCraft. https://liquipedia.net/starcraft/Terrain_Features

[6] StarCraft AI Wiki, "Chance to Hit." https://www.starcraftai.com/wiki/Chance_to_Hit

[7] Liquipedia, "Palisade Wall," Age of Empires. https://liquipedia.net/ageofempires/Palisade_Wall

[8] Cornell University CS 3152, "Balance," lecture slides, 2013. https://cs.cornell.edu/courses/cs3152/2013sp/lectures/07-Balance.pdf

[9] Game Informer, "Why is ammo so scarce in Deus Ex: Human Revolution," 2011. https://www.gameinformer.com/b/news/archive/2011/08/17/why-is-ammo-so-scarce-in-deus-ex-human-revolution.aspx

[10] A. Y. Ng, D. Harada and S. Russell, "Policy invariance under reward transformations: Theory and application to reward shaping," in *Proc. Int. Conf. Machine Learning*, 1999. https://mlanthology.org/icml/1999/ng1999icml-policy/
