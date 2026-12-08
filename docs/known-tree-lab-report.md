# The Known Tree: Parliament Chess's Book as a B-tree, the Tree Its Nets Actually Played, Seven Styles of Branch by Rule, and What a Table of Solved Positions Would and Would Not Buy

*Paul Richeson · Lab Report — IEEE Format · 26 November 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 8 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery.

Companions: `tools/report/known_tree.py` (every number and figure here, and the tree Orrery's screen reads, `QUEUE/plan/lineage/parliament-chess.tree.json`); `docs/known-tree/numbers.json` (the numbers as data); the figures in `docs/known-tree/`. In the chess checkout, read and never written: `src/AI/KnownSpace.php` (the book), `src/AI/Search.php` (Book-Return Search), `src/AI/Players.php` (the levels and styles), `src/Engine/Position.php` (the count), and its own Report V in `docs/parliament-chess-lab-report.md`.

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(known-tree/form/seal.html)

**TL;DR.** The B-tree is not the limit: all 5,824 gauntlet games fit in 1,003 pages, three page reads a probe; but by the sixth ply 4,789 of those games stand alone, and a player given a book scored no differently than without one. Chess's solved endings are not true here either: a Writ is a pass, and at seven men a side could still file one in 2,298 of 2,299 games.

**Question.** Is a tree of known solved positions, with the general player steering toward it, the way to make Parliament Chess's players stronger?

**Summary.** Parliament Chess's book is one SQLite table keyed by position and move, which SQLite stores as one clustered B-tree. The Mac's own book is 6 pages; one built from all 5,824 gauntlet games of generations g002 to g031 is 1,003 pages in three levels, 153,774 rows, and any probe costs three page reads. The storage is not the limit; the reader is: the game loads every row, which at that size takes 224 MB against PHP's default limit of 128 MB. What the book holds is thin: by the sixth ply 4,789 of the 5,824 games stand on a line no other game shares, and only 2,307 of 153,501 learned moves were seen the three times the book needs before it plays one. No gauntlet move came from a book, none of 69,888 opening moves read. A player given a book scored 0.512 ± 0.015 against itself without one over 1,040 games; the book spoke for one or two moves of a game. Nothing in an opening or middle game is solved, and chess's ending tables are exact here only where neither side can file a Writ again: a Writ is also a legal pass, with which the game's own engine wins a king-and-pawn ending that chess draws, and at seven men a side could still file in 2,298 of 2,299 games. A table for this game is 41 times chess's at three men and 914 times at four. Seven rules each name a style of branch: 95 of the 400 two-ply openings take a name where chance would give about 14; the side that castles by move 15 scores 0.572 against 0.487; and the nets castle in 15 to 17% of their games where plain Medium castles in 6%. The advice: keep the B-tree as a record and an opening memory, read it by key, do not build toward solved positions, and make the style rules a measurement of every generation.

!html(known-tree/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Two of Section VI's recommendations were built the same afternoon on the chess checkout's main branch; they are told in its commit messages of 26 November 2026, not in a report. The book is read by key, one position at a time (commit 788b188): the fleet's book of 153,774 rows, which the old reader could not open under PHP's 128 MB, now plays in 43 MB, with every one of 618 test moves the same as the old reader's, at about 5 to 8% more CPU in long self-play. And every verdict now carries the seven style rates for the challenger's side, backfilled for the 30 generations decided before (commits 321830f and da4ecbd). Generations g032 to g041 were decided by 27 November with those rates; none was elected. Labels from theory positions have not been built.

<!-- /form:update -->

**Abstract.** Paul asked to see the B-tree's representation of state, whether a tree of known solved positions that the general player steers toward is the way to play Parliament Chess, how Easy, Medium, Hard and the nets are addressed if it is not, and whether branches with something in common can be named. This report measures each. The book is a SQLite table keyed by position and move, which SQLite stores as one clustered B-tree; three such files were opened page by page. The Mac's own is 6 pages. A book built for this report from all 5,824 gauntlet games of generations g002 to g031, by the game's own learner, is 1,003 pages in three levels, 153,774 rows at 154 a leaf, and any probe costs three page reads. The storage is not the limit. What it stores is: by the sixth ply 4,789 of the 5,824 games stand on a line no other game shares, and of the 153,501 moves that book learned, 2,307 were seen three times, the least it will play. The fleet's play has not used a book since generation g003's labels: every gauntlet game is two random plies and then search, with no book move among 69,888 opening moves read. A player given a book scored no differently from the same player without one: at Easy 0.524 ± 0.024 with theory and 0.507 ± 0.024 with the fleet's games as its book, at Medium 0.484 ± 0.037 and 0.525 ± 0.052; the book spoke for one or two moves of a game. Nothing in a chess opening or middle game is solved, and the tables that are exact for chess endings are exact here only where neither side can ever file a Writ again, because a Writ is also a legal way to pass the move: a king-and-pawn ending that chess draws is won here by the game's own engine with a Writ as the spare tempo. At the move a game first came down to seven men, a side still held a Writ and a man to name in 2,298 of 2,299 games. A table for this game is 41 times chess's at three men and 914 times at four. Seven styles of opening are defined, each one sentence a program applies; the side that castles by move 15 scores 0.572 against 0.487 for the side that does not, and the nets learned it: plain Medium castled in 6% of its games, the challengers of g022 to g031 in 19%. The recommendation is to keep the B-tree as a record and an opening memory, read it by key rather than whole, not to build toward solved positions, and to let the rules that name a style become measurements of every generation.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Parliament Chess is chess with one more rule: instead of moving a piece, a player may file a Writ, a paper that starts a vote for who wears the crown. The game keeps a notebook of the games it has played: where the pieces stood, which move came next, and who won. Paul asked: if the computer steered toward pages whose answers it already knew, would it play better? We looked inside the notebook. It is neat, and any page is found in three looks. But after the first few moves almost every game goes where no other game went, so the notebook almost never has the page a player needs. A player who used it won no more often. And the answer books chess has for the very end of a game are wrong here, because a Writ lets a player skip a turn. (Figs. P1 and P2.)

!html(known-tree/form/pass1.html)

**For everyone.** Four parties meet in this report: Paul, who asked; the bots in the Mac's lobby, the only players that use a book; the fleet's gauntlet, which judges each generation of the net in 200 games with no book; and the report's reader. When a bot thinks, it looks its position up in the book and plays a known move if there is one; if not, it searches, and at the search's edge it asks the book how that position went before. The book is one SQLite table, kept sorted as a B-tree; built from all 5,824 gauntlet games it is 1,003 pages, three page reads a look. But the games scatter: by the sixth half-move 82% are alone on their line. With a book, Easy and Medium scored within two errors of even against themselves without one. And a chess ending table is wrong here wherever a side can still file a Writ. (Figs. P3 and P4.)

!html(known-tree/form/pass2.html)

**For the engineer.** The table's primary key is (h, mv), WITHOUT ROWID, where h is the position's 64-bit Zobrist key and mv a move from it, so its B-tree is the table. Three levels reach N ≈ f² × r rows, where f ≈ 124 is an interior page's children and r ≈ 154 a leaf's rows: about 2.4 million. Search::choose plays KnownSpace::pick's move when it has one: theory weighted four to one, a learned move only when its games n ≥ 3 and its score is at least 0.45. Otherwise alpha-beta runs to the level's depth, and blend pulls each leaf's score toward the position's record by w = n / (n + 24), where n is the games through it, once n reaches 4. Only 1.5% of learned rows were seen three times. A book arm's z = (s − 0.5) / se, where s is its score and se its standard error; no arm reached 2. (Figs. P5 and P6.)

!html(known-tree/form/pass3.html)

<!-- /form:passes -->

## I. The question

<!-- form:map1 -->

!html(known-tree/form/map1.html)

<!-- /form:map1 -->

Paul, 26 November 2026:

> Also, I want to see the B-tree state representation. Perhaps write a separate lab report about using the B-tree of known solved solutions for chess, and the general AI will assist in achieving those states, to place them in the solution state on the binary tree. If we don't use this way, please advise how the different AIs (Easy, Medium, Hard and neural nets) are addressed. If the state or branches on the trees have commonality, then let's attempt to name the style of branch.

<!-- form:g1 -->

!html(known-tree/form/g1.html)

<!-- /form:g1 -->

So, four questions. What does the B-tree hold, and what does it look like? Is a tree of solved positions, with the general player steering into it, the way to make this game's players stronger? If not, how is each player made today? And do branches share enough to be named?

<!-- form:s1 -->

!html(known-tree/form/s1.html)

<!-- /form:s1 -->

## II. What the reader needs

<!-- form:map2 -->

!html(known-tree/form/map2.html)

<!-- /form:map2 -->

<!-- form:s2 -->

!html(known-tree/form/s2.html)

<!-- /form:s2 -->

### A. Three trees share one word

**The game tree** is every position reachable from the start, each joined to the positions one move away. At the start a side has 20 moves; in a middle game about 30. It is not a binary tree: a node has as many children as there are legal moves, and it is not strictly a tree, since two move orders can reach one position.

<!-- form:g2 -->

!html(known-tree/form/g2.html)

<!-- /form:g2 -->

**The B-tree** is how a database keeps rows sorted on disk so that any row is found in a few page reads [1]. A page holds many keys. An interior page holds keys and the page numbers of its children; a leaf holds the rows. Its shape says how many rows there are and how big a page is, and nothing about chess: a row for a position at move 3 and a row for a position at move 14 lie side by side if their keys happen to sort together.

<!-- form:g3 -->

!html(known-tree/form/g3.html)

<!-- /form:g3 -->

<!-- form:b1 -->

!html(known-tree/form/b1.html)

<!-- /form:b1 -->

**The known space** is the game's name for what it remembers of the game tree: which positions were seen, which moves were played from them, and how those games ended. `src/AI/KnownSpace.php` keeps it in one table,

<!-- form:g4 -->

!html(known-tree/form/g4.html)

<!-- /form:g4 -->

```
CREATE TABLE known (h INTEGER, mv TEXT, w INTEGER, d INTEGER, l INTEGER, theory INTEGER, ply INTEGER,
                    PRIMARY KEY (h, mv)) WITHOUT ROWID;
```

where `h` is the position's 64-bit Zobrist key [2] and `mv` a move from it. `WITHOUT ROWID` makes the primary key's B-tree the table itself, so the rows of one position's moves are neighbors on one leaf [3]. THE B-TREE IS THE SHELF AND THE GAME TREE IS THE BOOK ON IT: this report draws both, and the second is the one with chess in it.

<!-- form:s3 -->

!html(known-tree/form/s3.html)

<!-- /form:s3 -->

The key is the position, not the path to it: the pieces on their squares, the side to move, the castling rights, an en passant file, each side's Writs in hand and whether each has an election pending (`Position::hash`). It does not hold who has worn the crown or when a side last held a count, so past move 10 two different states can share a key. The book stops at ply 30.

<!-- form:g5 -->

!html(known-tree/form/g5.html)

<!-- /form:g5 -->

### B. What the book does when a player thinks

`Search::choose` is Book-Return Search, three steps:

1. **In the book, play from it.** `KnownSpace::pick` draws among the known moves, a theory move weighted four times a learned one. A learned move is offered only after three games, and only if it has scored 0.45 or better.
2. **Out of it, search.** Alpha-beta to the level's depth, a captures-only quiescence search, one-ply check extensions.
3. **At the search's edge, ask again.** `KnownSpace::blend` pulls a leaf's score toward the recorded outcome of that position once four games have passed through it, by `n / (n + 24)`.

<!-- form:s4 -->

!html(known-tree/form/s4.html)

<!-- /form:s4 -->

The book is seeded by `KnownSpace::theory`, thirty opening lines of 10 to 16 plies (273 moves), and grown by `learn`, which adds the first 30 plies of a finished game with a win, draw or loss for the side that moved.

<!-- form:g6 -->

!html(known-tree/form/g6.html)

<!-- /form:g6 -->

### C. What "solved" means, and what is

A position is solved when its value under best play by both sides is known. Checkers is solved from the start: a draw, shown in 2007 after eighteen years of computing [4]. Chess is not, and Shannon's 1950 estimate of its game tree, about 10^120 lines, is the usual reason given [5]. What chess does have is retrograde tables for endings: start from every mate, work backwards one move at a time, and every position with few enough men gets its exact value [6]. The Syzygy tables hold every chess position of seven men or fewer, about 1 GB to five men, about 150 GB to six, and 16 to 18 TB to seven [7]; the Lomonosov seven-man tables of 2012 took 140 TB.

<!-- form:s5 -->

!html(known-tree/form/s5.html)

<!-- /form:s5 -->

So "known solved solutions for chess" exist at one end of the game only, and there by exhaustion, not by play. Section IV-I asks whether they are true of this game.

<!-- form:g7 -->

!html(known-tree/form/g7.html)

<!-- /form:g7 -->

### D. The gauntlet

A generation of Parliament Chess's net is judged by 200 games against the champion of the day, 25 jobs of 8 games on the fleet's PHP lanes. Each game begins with two plies drawn at random (`--opening-random 2`), so no two generations are judged on one opening, and is played with `--no-book`. Each recording keeps every move, the position after it, and who chose it (`random`, `search` or `book`). Those recordings, 5,824 of them from 30 generations, are this report's corpus.

<!-- form:s6 -->

!html(known-tree/form/s6.html)

<!-- /form:s6 -->

## III. Materials and method

<!-- form:map3 -->

!html(known-tree/form/map3.html)

<!-- /form:map3 -->

**The corpus.** `QUEUE/results/pc-gNNN-gauntlet-*/pc-out/*/*.json`, generations g002 to g031: 5,824 games, 691,422 plies (118.7 a game). White won 2,732, Black 2,482, 610 were drawn; White's share is 0.5215. 5,214 ended in checkmate. The champion was plain Medium with no net through g005, then generation g005 through g015, then g015, by the planner's own record of what was elected (`QUEUE/parliament/generations.json`).

<!-- form:s7 -->

!html(known-tree/form/s7.html)

<!-- /form:s7 -->

**Three books.** (1) The Mac's own, `~/code/chess/data/book/known.sqlite`, grown by its lobby. (2) Theory alone, seeded fresh by `bin/book.php stats` into a folder of this report's. (3) A book of all 5,824 games, built by the game's own `bin/book.php learn` with `PC_DATA_DIR` pointing at a folder in the queue (`QUEUE/plan/lineage/known-tree/fleet`). Nothing was written in the chess checkout. Each file was read page by page through SQLite's `dbstat` table [8], from a copy.

<!-- form:g8 -->

!html(known-tree/form/g8.html)

<!-- /form:g8 -->

**Where books are.** Read-only `ssh` to seven fleet machines, a `find` for `known.sqlite`.

<!-- form:g9 -->

!html(known-tree/form/g9.html)

<!-- /form:g9 -->

<!-- form:b2 -->

!html(known-tree/form/b2.html)

<!-- /form:b2 -->

**The tree.** A trie of the games by move, six plies deep, with wins, draws and losses at every node; the positions by their FEN (board, side, castling, en passant), to count where move orders meet.

<!-- form:g10 -->

!html(known-tree/form/g10.html)

<!-- /form:g10 -->

**Styles.** Seven rules, each a sentence about one side's moves (Table VI), applied to both sides of every game: 11,648 sides. A branch is named by a rule when the rule holds for the sides under it more often than in the corpus, by a margin chance would reach less than once in two hundred (the exact binomial tail), and the rule furthest over names it.

<!-- form:g11 -->

!html(known-tree/form/g11.html)

<!-- /form:g11 -->

**Book against no book.** A player given a book against the same player without one, from the start position, colors alternating, on the Mac, four processes: Easy for 400 games with each book, Medium for 160 with theory alone and 80 with the fleet's book (`known_tree.py --play`). The Mac was shared with the keeper and other work, which is why Medium's second arm is the shorter.

<!-- form:g12 -->

!html(known-tree/form/g12.html)

<!-- /form:g12 -->

**Solved positions.** The count's rules read from `Position::poll` and `Position::count`; one ending played by the game's engine with elections on and off (`--pass`); every game's Writs in hand followed move by move and checked against the recording's last position; a count of the states a table would hold.

<!-- form:g13 -->

!html(known-tree/form/g13.html)

<!-- /form:g13 -->

## IV. Results

<!-- form:map4 -->

!html(known-tree/form/map4.html)

<!-- /form:map4 -->

<!-- form:s8 -->

!html(known-tree/form/s8.html)

<!-- /form:s8 -->

### A. The B-tree as stored

!html(known-tree/fig-btree.html)

*Fig. 1. The book of all 5,824 gauntlet games as SQLite stores it. One root page, eight interior pages, 993 leaves, every leaf a tick. The lit path is one probe: three pages read to find every known move from one position. The opened leaf shows five real neighbors: four moves from one position (Nc3, d3, d4 and e4, with wins, draws and losses for the side that moved), then the first row of the next key, a position six plies later in some other game. The file counts plies from 0.*

**Table I. Three books, page by page**

| | The Mac's own | Theory alone | All 5,824 gauntlet games |
|---|---|---|---|
| File | 24,576 bytes | 16,384 bytes | 4,108,288 bytes |
| Pages of 4,096 bytes | 6 | 4 | 1,003 |
| Levels (page reads a probe) | 2 | 2 | 3 |
| Interior pages | 1 | 1 | 9 (the root and 8) |
| Leaf pages | 4 | 2 | 993 |
| Rows (position, move) | 541 | 273 | 153,774 |
| Positions | 508 | 244 | 147,113 |
| Rows a leaf | 134.5 | 136.0 | 153.9 |
| Bytes a row | 22.5 | 23.9 | 21.0 |
| Leaves full | 84% | 90% | 91% |
| Learned rows seen three times or more | 0 of 268 | none learned | 2,307 of 153,501 |

A row is about 21 bytes: an eight-byte key, a four-letter move, five small numbers. A leaf holds about 154 and an interior page about 124 children, so three levels reach about 2.4 million rows and a fourth about 300 million. Every game the fleet has played fits in three page reads; every game it could play in a year fits in four. THE B-TREE IS NOT WHAT LIMITS A BOOK.

<!-- form:s9 -->

!html(known-tree/form/s9.html)

<!-- /form:s9 -->

<!-- form:b3 -->

!html(known-tree/form/b3.html)

<!-- /form:b3 -->

One thing about how the game reads it is. `KnownSpace::load` reads every row into a PHP array when the book is opened, and `pick` and `blend` then look in the array. At 541 rows that is nothing. At 153,774 rows the array took 224 MB and 0.30 s to load, against PHP's default limit of 128 MB: `bin/book.php learn` learned all 5,824 games, wrote the file, and died on its last line, the one that loads it back (`Allowed memory size of 134217728 bytes exhausted`, `KnownSpace.php` line 47). A book the size of the fleet's play cannot be opened by the server as the code stands. A B-tree exists so that nobody has to read it whole.

<!-- form:g14 -->

!html(known-tree/form/g14.html)

<!-- /form:g14 -->

### B. Where the books are, and who reads them

**Table II. Who plays from a book**

| Player or job | Book | How it was established |
|---|---|---|
| A bot in the Mac's lobby, the net's player included | yes: `Players::make($spec, Players::book(), …)`, `Api.php` line 335 | the code; the Mac's book has 268 learned rows from lobby games |
| The classics' reader | no | `tools/classics.php`: "No book" |
| Label games, g003 | yes on the three machines whose PHP has SQLite, no on the rest | a 16,384-byte book, the size of theory alone, on whitewolf, boburner and calber under g003's code (`2f1743bbcd`) and under no other generation's; none on columbia, saskatchewan, jaguaribe or bosporus, whose PHP has no SQLite (asked of columbia's) |
| Label games, g004 on | no | `plan.json`: `"book": false`, so `--no-book`; from g005 the Rust labeler, which has no book |
| Gauntlet games, every generation | no | `--no-book` in `orrery-gen.php`; of the first 12 plies of 5,824 games, 11,648 moves are `random`, 58,240 `search`, none `book` |

The three fleet books are the size of the seed: g003's label games read theory and taught the book nothing. That one generation was also labeled two ways at once, with theory on three machines and without it on four, which nobody chose. The only book that has learned anything is the Mac's, and none of its 268 learned moves has been seen three times, so none has ever been played from it. EVERY BOOK MOVE ANY PLAYER OF THIS GAME HAS MADE CAME FROM THE THIRTY LINES OF THEORY.

<!-- form:s10 -->

!html(known-tree/form/s10.html)

<!-- /form:s10 -->

### C. The tree the nets played

!html(known-tree/fig-icicle.html)

*Fig. 2. The game tree of the 5,824 gauntlet games, six plies deep. Width is games. The first two rows are the gauntlet's random plies: twenty first moves, four hundred replies, about 14.6 games each. From the third row the nets choose. A block is colored by White's share of the games through it once three games have passed; the pale mass is everything seen once or twice.*

**Table III. How the tree fans out**

| Ply | Lines | Positions | Lines three games share | Games alone on their line |
|---|---|---|---|---|
| 1 | 20 | 20 | 20 | 0 |
| 2 | 400 | 400 | 400 | 0 |
| 3 | 1,730 | 1,670 | 787 | 624 |
| 4 | 3,498 | 3,219 | 524 | 2,313 |
| 5 | 4,494 | 4,199 | 276 | 3,683 |
| 6 | 5,225 | 4,938 | 114 | 4,789 |
| 8 | 5,665 | 5,535 | 19 | 5,533 |
| 10 | 5,779 | 5,726 | 3 | 5,739 |
| 12 | 5,809 | 5,790 | 1 | 5,796 |

From one of the 400 openings the nets gave a median of four different third plies in fourteen games, the commonest taking 47% of them. Two plies later nothing is common. By ply 6, 82% of the games are alone; by ply 10, 98.5%. THE KNOWN TREE IS A BUSH: A TRUNK TWO PLIES TALL, AND THEN ONE GAME A TWIG. This is with every game played by the same search at the same depth with a net of the same shape, which is as alike as players get.

<!-- form:s11 -->

!html(known-tree/form/s11.html)

<!-- /form:s11 -->

### D. How fast the known thins

!html(known-tree/fig-thin.html)

*Fig. 3. Of the moves the book of 5,824 games learned at each ply, the share seen three times or more. Plies 1 and 2 are the random moves, which every opening repeats. The nets' own moves begin at ply 3.*

The book's own rules need three games before a learned move is played and four through a position before its outcome bends a search. Of 153,501 learned rows, 2,307 pass the first test (1.5%), and 1,419 also pass the test of having scored 0.45. Of 147,113 positions, 1,830 pass the second (1.2%). Of those 1,830, 244 are theory's own. From the ninth ply on the book of 5,824 games offers 33 moves in all. At ply 16 no line holds three games, and at ply 20, where the game's own rules begin (no Writ may be filed before move 10), none holds two.

<!-- form:s12 -->

!html(known-tree/form/s12.html)

<!-- /form:s12 -->

### E. Transpositions: why the key is the position

**Table IV. Where move orders meet**

| Ply | Lines | Positions | Positions reached by two orders or more | Games standing in one |
|---|---|---|---|---|
| 3 | 1,730 | 1,670 | 60 | 506 (8.7%) |
| 4 | 3,498 | 3,219 | 264 | 991 (17.0%) |
| 5 | 4,494 | 4,199 | 258 | 794 (13.6%) |
| 6 | 5,225 | 4,938 | 235 | 608 (10.4%) |
| 8 | 5,665 | 5,535 | 116 | 256 (4.4%) |
| 10 | 5,779 | 5,726 | 51 | 106 (1.8%) |

At ply 4 one game in six stands in a position some other game reached by different moves. The widest meeting found: the position after e4, e6, Nc3 and Nc6 was reached by four orders in six games (`Nc3 e6 e4 Nc6`, `e4 e6 Nc3 Nc6`, `e4 Nc6 Nc3 e6`, `Nc3 Nc6 e4 e6`). A book keyed by path would hold those as four strangers. Keyed by position they are one row group on one leaf, and their outcomes pool. That is the whole case for `h` being the Zobrist key, and it is a real 8 to 17% in the plies where the book has anything to say.

<!-- form:s13 -->

!html(known-tree/form/s13.html)

<!-- /form:s13 -->

### F. Left to themselves, the nets do not walk the theory

Eleven of the 400 random openings are the first two plies of a theory line (e4 e5, e4 c5, e4 e6, e4 c6, e4 d5, e4 d6, d4 d5, d4 Nf6, d4 f5, c4 e5, Nf3 d5): 154 games.

<!-- form:g15 -->

!html(known-tree/form/g15.html)

<!-- /form:g15 -->

**Table V. Games still on a theory line, and what the net played next**

| At ply | Games on theory | Played theory's move | Share |
|---|---|---|---|
| 3 | 154 | 36 | 23% |
| 4 | 36 | 16 | 44% |
| 5 | 16 | 12 | 75% |
| 6 | 12 | 4 | 33% |
| 7 | 4 | 3 | 75% |
| 8 | 3 | 0 | 0% |

A net standing on theory plays theory's next move about one time in four at the first chance, and no game of 154 was still on a line at ply 8. A two-ply search with a 200-game-old net does not find 2. Nf3 by itself. That is neither praise nor blame: theory's moves are good for reasons ten plies deep, and this player sees two.

<!-- form:s14 -->

!html(known-tree/form/s14.html)

<!-- /form:s14 -->

### G. Seven styles, each a rule

**Table VI. The rules, and how the side that fits one fares (11,648 sides)**

| Style | The rule: one side's moves | Sides | Scores, with | without | Difference |
|---|---|---|---|---|---|
| Castled keep | It castles by its fifteenth move. | 15.7% | 0.572 | 0.487 | +0.086 (7.2 errors) |
| Early trades | Three or more of its first ten moves are captures. | 11.9% | 0.550 | 0.493 | +0.057 (4.2) |
| Open center | It moves both its d-pawn and its e-pawn two squares within its first ten moves. | 22.8% | 0.539 | 0.489 | +0.050 (4.8) |
| Knights first | Two of its moves 2 to 5 are knight moves. | 30.5% | 0.511 | 0.495 | +0.016 (1.7) |
| Queen raid | Its Queen leaves its home square in its moves 2 to 6. | 25.9% | 0.490 | 0.503 | −0.013 (−1.3) |
| King walk | Its King steps, without castling, in its moves 2 to 12. | 12.7% | 0.474 | 0.504 | −0.029 (−2.2) |
| Flank storm | Three or more of its first ten moves push a pawn on the a, b, g or h file. | 32.8% | 0.478 | 0.511 | −0.032 (−3.5) |
| *Files a Writ* | *It files at least one Writ in the game.* | 33.9% | 0.360 | 0.572 | −0.211 (−23.7) |
| *Moves the crown* | *One of its counts ends in a Coronation, a Contested Coronation or a Royal Swap.* | 17.8% | 0.470 | 0.506 | −0.036 (−3.2) |

A side's first move was drawn at random and counts toward the pawn rules, because the drawn move is the branch; the Queen, knight and King rules read only what the net chose. A side can fit several rules. The last two rows are the game's politics, not opening styles, and are here for scale.

<!-- form:g16 -->

!html(known-tree/form/g16.html)

<!-- /form:g16 -->

The classical virtues score: castle, take the center, and the side that does scores five to nine points in a hundred more. Pushing flank pawns and walking the King cost three. These are associations in games between near-equal players, not experiments: a side that is already winning also finds it easier to castle. The largest number in the table is the Writ's. THE SIDE THAT FILES A WRIT SCORES 0.360. That is not the Writ losing games; the side that is losing files (each piece lost hands it a Writ, and a threatened King wants to be elsewhere). The chess checkout's own crown theory (`docs/data/crown-theory.json`, 1,712 Writs) found the same from the other end: a Writ filed when the count is already won moves the crown 79% of the time, and the rest 5.5%.

<!-- form:s15 -->

!html(known-tree/form/s15.html)

<!-- /form:s15 -->

<!-- form:b4 -->

!html(known-tree/form/b4.html)

<!-- /form:b4 -->

!html(known-tree/fig-styles.html)

*Fig. 4. The four hundred openings, White's first move down, Black's reply across, each named by the rule that holds under it furthest over its corpus rate, or Mixed where none does. Letters repeat the color.*

**Table VII. The styles as names of branches (400 two-ply openings, median 14 games each)**

| Style | Branches | Games | White's share | Files a Writ | Crown moves | Strongest examples |
|---|---|---|---|---|---|---|
| Mixed | 305 | 4,372 | 0.529 ± 0.007 | 55% | 31% | |
| Queen raid | 30 | 458 | 0.524 ± 0.021 | 59% | 34% | d4 c5, e4 d5, b3 c6, c4 b5 |
| Knights first | 25 | 377 | 0.480 ± 0.024 | 52% | 31% | d4 d5, a4 d5, e4 e5, a4 h6 |
| Early trades | 12 | 172 | 0.430 ± 0.035 | 57% | 36% | Nh3 f6, g4 f5, d3 b5, g4 e5 |
| Flank storm | 12 | 185 | 0.481 ± 0.034 | 48% | 28% | b4 g5, b4 b6, h3 b6, h4 b6 |
| Open center | 11 | 200 | 0.535 ± 0.032 | 54% | 32% | f3 a6, e4 h5, e4 b6, f3 Nh6 |
| Castled keep | 3 | 40 | 0.550 ± 0.073 | 40% | 25% | Nc3 e5, e3 e5, Nc3 a6 |
| King walk | 2 | 20 | 0.550 ± 0.103 | 45% | 35% | a3 f5, f4 Nc6 |

Ninety-five of the 400 openings take a name; chance alone, seven rules tried at one in two hundred, would name about 14. So the names are mostly real, and most branches have none. Some are what a chess player would guess (after 1. e4 d5 the Queen comes out to recapture: Queen raid; 1. b4 g5 is a flank storm by both sides). At the first ply the same test names 15 of the 20 first moves: c3 and c4 are Queen raids (the c-pawn opens her diagonal), g4, g3, b4 and a3 flank storms, e4, d4 and f3 open centers, Nc3 and Nh3 castled keeps, a4, h4, e3 and h3 knights first (a wasted pawn move, and the nets develop).

<!-- form:g17 -->

!html(known-tree/form/g17.html)

<!-- /form:g17 -->

A branch's name says how the game under it is played. It says little about who wins it: every style's White share is within two errors of the corpus's 0.5215 but one, Early trades at 0.430 ± 0.035, which is 2.6 errors under with seven compared: a lead to follow, not a finding. THE STYLE OF A SIDE PREDICTS THE RESULT; THE STYLE OF A BRANCH DESCRIBES THE MANNER.

<!-- form:g18 -->

!html(known-tree/form/g18.html)

<!-- /form:g18 -->

<!-- form:b5 -->

!html(known-tree/form/b5.html)

<!-- /form:b5 -->

!html(known-tree/fig-gens.html)

*Fig. 5. How often each rule holds for the challenger's side, generation by generation, g003 to g031. The dashed lines are the two elections. Each panel carries the rate over g003 to g012 and over g022 to g031, and how many errors apart they are.*

**Table VIII. The champions and the challengers, by rule**

| Player | Sides | Castled keep | Open center | Queen raid | Flank storm | King walk | Files a Writ |
|---|---|---|---|---|---|---|---|
| Plain Medium, no net (champion to g005) | 632 | 6.2% | 18.2% | 32.3% | 25.8% | 12.3% | 24.4% |
| g005 (champion, g006 to g015) | 1,992 | 16.1% | 20.0% | 18.5% | 35.9% | 11.9% | 35.8% |
| g015 (champion, g016 to g031) | 3,200 | 15.2% | 25.9% | 26.0% | 34.3% | 13.0% | 34.2% |
| Every challenger | 5,824 | 16.8% | 22.5% | 27.8% | 31.6% | 12.9% | 34.1% |

Do later generations adopt a style or leave it? One, clearly: castling. The hand-written evaluation castles in 6% of its games; every net castles in 15 to 17%, and among challengers the rate rose from 14.4% over g003 to g012 to 19.3% over g022 to g031 (4.1 errors). It is also the rule with the largest score beside it in Table VI. The Queen raid drifted up, 26.0% to 29.4% (2.4 errors), against its sign in Table VI. Nothing else moved by two errors. The nets' Writs came with the nets (24% of plain Medium's sides file, 34 to 36% of a net's) and have not changed since.

<!-- form:g19 -->

!html(known-tree/form/g19.html)

<!-- /form:g19 -->

### H. A book against no book

**Table IX. The same player with a book, against itself without one (from the start position, colors alternating)**

| Level | Book | Games | The book side's share | Errors from even | Book moves a game | Last book ply, mean |
|---|---|---|---|---|---|---|
| Easy | theory alone | 400 | 0.524 ± 0.024 | +1.0 | 0.81 | 1.1 (never past 5) |
| Easy | all 5,824 gauntlet games | 400 | 0.507 ± 0.024 | +0.3 | 1.49 | 2.5 (never past 6) |
| Medium | theory alone | 160 | 0.484 ± 0.037 | -0.4 | 1.18 | 1.9 (never past 7) |
| Medium | all 5,824 gauntlet games | 80 | 0.525 ± 0.052 | +0.5 | 1.74 | 3.0 (never past 8) |

No arm is two errors from even, and the 1,040 games together give the book side 0.512 ± 0.015. The last two columns say why. With theory alone the book side made 0.8 book moves a game at Easy and 1.2 at Medium, and its last came on average before the second ply: the other player has no book and leaves theory at once, and a book is only as long as both sides stay in it. With the fleet's 5,824 games as its book the side made 1.5 and 1.7, the last at ply 2.5 and 3.0 on average and never past ply 8: Fig. 2's bush, seen from the player's seat. THE BOOK DID NOT MAKE ITS PLAYER STRONGER, AND HAD LITTLE CHANCE TO: IT SPOKE FOR ONE OR TWO MOVES OF A GAME OF 124 PLIES. What this does not measure: Hard, a net's player, the frontier blend apart from the book move, or a book grown from many times more games.

<!-- form:s16 -->

!html(known-tree/form/s16.html)

<!-- /form:s16 -->

### I. Solved positions: when a chess table is true here, how often that is, and what one for this game would cost

**When.** RULES.md says that after every count the board is an ordinary chess position, and it is. But a table of chess endings is a table of values *with chess's moves*, and this game has one more move.

<!-- form:g20 -->

!html(known-tree/form/g20.html)

<!-- /form:g20 -->

First, the count. `Position::poll` lets a count change the board only if the side has, besides its King and its Candidate, a voter that is not under attack and stands nearer the Candidate: a pawn for a Royal Swap, a Knight, Bishop or Rook (or, the College tied, the Queen as Speaker) for a coronation. With an empty chamber both chambers back the Incumbent, and the count is a Defeat. So a side of two men can never move its crown.

<!-- form:g21 -->

!html(known-tree/form/g21.html)

<!-- /form:g21 -->

Second, the Writ itself. Filing costs the whole turn and moves nothing. A SIDE THAT CAN FILE CAN PASS, AND CHESS ENDINGS ARE DECIDED BY WHO MUST MOVE. White King d5, pawn d4; Black King d7; White to move (`8/3k4/8/3K4/3P4/8/8/8 w`). Chess: a draw, Black holds the opposition. Here the pawn is unattacked and has never been crowned, so with a Writ in hand `W@d4` is among White's five legal moves. Played by the game's own search at nine plies a side:

<!-- form:g22 -->

!html(known-tree/form/g22.html)

<!-- /form:g22 -->

```
elections on    Ke5 Kc8 d5 Kd7 d6 Kd8 Ke6 Ke8 W@d6 Kd8 d7 Kc7 Ke7 Kc6 d8=Q
elections off   Ke5 Kc8 d5 Kd7 d6 Kd8 Kd5 Kd7 Ke5 Kd8 ... d7+ Kd8 Kc5 Kxd7    draw
```

At the moment chess has White in zugzwang (King e6, pawn d6, Black King e8), White files a Writ for the pawn, the count fails for want of a voter, Black has had to move, and the pawn queens. The table's draw is a win.

<!-- form:g23 -->

!html(known-tree/form/g23.html)

<!-- /form:g23 -->

<!-- form:b6 -->

!html(known-tree/form/b6.html)

<!-- /form:b6 -->

So, exactly:

- **A chess table's value is exact here when neither side can ever file a Writ again.** A side can file with a Writ in hand, five full moves since its last count, its King not in check, and a man to name: not the King, not a Queen, never crowned, not attacked. A side whose men besides the King are all Queens, or have all worn the crown, never can. King and Queen against King is chess.
- **A side with no Writ in hand is not out of them.** One comes back with every Knight, Bishop, Rook or Queen it loses, and from the other side's Contested Coronation.
- **When only one side can ever file, the table's value is a floor for that side.** It may always decline to file, and then the game is chess; filing can only add to what it has. A chess win stays a win, a chess draw is at least a draw.
- **When both can, the table says nothing certain.**

<!-- form:s17 -->

!html(known-tree/form/s17.html)

<!-- /form:s17 -->

**How often.** Each game's Writs in hand were followed move by move (one to start, one for each piece lost, one from a Contested Coronation, three at most, one spent by filing); the result agrees with the recording's own last position in 5,778 of 5,824 games, and the 46 that differ are not explained.

<!-- form:g24 -->

!html(known-tree/form/g24.html)

<!-- /form:g24 -->

**Table X. The 2,299 games that came down to seven men (39% of all; the median at ply 109)**

| | Games | Share |
|---|---|---|
| At the move seven men were first reached: a side holds a Writ and a man it could name (by the man's type) | 2,298 | 99.96% |
| Writs in hand at that move, mean a side | 2.83 of 3 | |
| At the game's end, by the Ledger: neither side has a man it could ever name (a chess table is exact) | 434 | 18.9% |
| At the end: one side only (the table is that side's floor) | 1,286 | 55.9% |
| At the end: both sides | 579 | 25.2% |

The Syzygy tables begin to speak at seven men. At that move, in every game but one, somebody could still file. By the end of those games four in five still had a side that could. And a side arrives at the ending rich in Writs because it arrives poor in pieces: 2.83 of a possible 3.

<!-- form:g25 -->

!html(known-tree/form/g25.html)

<!-- /form:g25 -->

<!-- form:b7 -->

!html(known-tree/form/b7.html)

<!-- /form:b7 -->

**What a table for this game would hold.** Beyond where the men stand, a state of this game carries, for each side that still has a man to name: its Writs in hand (0 to 3), its term (0 to 5 full moves since its last count), whether an election is pending and for whom, and for each man whether it has worn the crown. A pawn may stand on any of the 64 squares, since an election can leave one on its first or last rank. Counted loosely and by the same rule for both games (no symmetry, no legality):

<!-- form:g26 -->

!html(known-tree/form/g26.html)

<!-- /form:g26 -->

**Table XI. States a table must hold**

| Men | Chess | This game | Times chess | At a byte a state |
|---|---|---|---|---|
| K Q v K | 499,968 | 499,968 | 1 | 0.5 MB |
| K R v K | 499,968 | 24,498,432 | 49 | 24 MB |
| K P v K | 387,072 | 24,498,432 | 63 | 24 MB |
| K R v K R | 30,498,048 | 73,225,813,248 | 2,401 | 73 GB |
| K R P v K R | 1.4 × 10^9 | 1.5 × 10^13 | 10,696 | 15 TB |
| Every class to 3 men | 4.8 × 10^6 | 2.0 × 10^8 | 41 | 0.2 GB |
| Every class to 4 men | 1.4 × 10^9 | 1.3 × 10^12 | 914 | 1.3 TB |
| Every class to 5 men | 2.7 × 10^11 | 1.1 × 10^15 | 4,244 | 1.1 PB |
| Every class to 6 men | 3.8 × 10^13 | 5.3 × 10^17 | 13,946 | |

Three men is an afternoon on one machine and is the table where the Writ as a pass changes values. Four men, loosely counted, is the size of calber's whole array; symmetry and legality would cut it several-fold, and it is a project. Five is out of this fleet's reach. And the games do not live there: 24% of them ever reach five men.

<!-- form:g27 -->

!html(known-tree/form/g27.html)

<!-- /form:g27 -->

## V. How each player is addressed today

<!-- form:map5 -->

!html(known-tree/form/map5.html)

<!-- /form:map5 -->

**Table XII. The players**

| Player | Search | Evaluation | Which near-best move | Move order | Measured |
|---|---|---|---|---|---|
| Easy | 1 ply, quiescence | hand-written (`Evaluator`) | any within 60 centipawns of the best, at random | captures first | about 500 nodes, 16 ms a move |
| Medium | 2 plies, quiescence, check extensions | hand-written | any within 12 centipawns | captures first | about 6,800 nodes, 47 to 67 ms |
| Hard | 3 plies | hand-written | the best only | captures first | about 82,500 nodes, 0.6 to 0.8 s; won both demo games against Medium |
| Whig, Monarchist, Populist | any level | a Writ in hand worth 18, 0 or 8; a Populist adds 90 for each crown passed | | a Monarchist's Writs are never generated | styles of politics, not of strength |
| `+net` | any level | 65% hand-written, 35% the first value net | | | Report V of the chess checkout |
| `+net2` (every generation, the champion) | Medium's 2 plies | hand-written plus the net's correction (the residual of a three-ply teacher), at most 800 centipawns either way | any within 12 centipawns | quiet moves and Writs by the net's policy | g005 beat plain Medium 0.570; g015 beat g005 0.6175 |
| `+net2policy` | Medium's | hand-written | | by the policy | an ablation |
| The book | before any search | | drawn among known moves, theory four times as likely | | lobby only (Table II) |

Every level is one search with one number changed: its depth. Every net is Medium with a different function at the leaves and a better guess at which move to try first. The strength ladder is, in order of what it costs: a ply of depth (Hard's third ply is twelve times Medium's nodes), then the net's correction to the evaluation, then the policy's ordering, which buys depth back by cutting earlier. THE BOOK IS NOT ON THE LADDER: it changes which opening is played and not how well.

<!-- form:s18 -->

!html(known-tree/form/s18.html)

<!-- /form:s18 -->

<!-- form:b8 -->

!html(known-tree/form/b8.html)

<!-- /form:b8 -->

Two things this game addresses that chess programs do not: a Writ is scored by running its count exactly inside the search, so the search sees Writ, reply, count and evaluation in three plies; and a Writ is never the random pick among near-best moves, only ever the best outright.

<!-- form:g28 -->

!html(known-tree/form/g28.html)

<!-- /form:g28 -->

## VI. Discussion: the advice

<!-- form:map6 -->

!html(known-tree/form/map6.html)

<!-- /form:map6 -->

**Is a tree of solved positions, with the player steering into it, the way?** No, for three measured reasons and one of principle.

<!-- form:s19 -->

!html(known-tree/form/s19.html)

<!-- /form:s19 -->

The principle: nothing is solved where this game is played. Chess has exact values only for seven men or fewer, reached by exhausting them backwards, and a Parliament Chess game spends its first hundred plies above that.

<!-- form:g29 -->

!html(known-tree/form/g29.html)

<!-- /form:g29 -->

The first measurement: those tables are not true of this game where it reaches them. A Writ is a pass, and at seven men somebody can still file in every game but one of 2,299.

<!-- form:g30 -->

!html(known-tree/form/g30.html)

<!-- /form:g30 -->

The second: a tree of *known* positions, as distinct from solved ones, does not accumulate. 5,824 games by near-identical players share two plies and then scatter; 1.5% of what a book learns from them is seen three times. What Paul describes, a general player assisting play toward states already placed in the tree, is what `blend` does at every leaf of every search when a book is present. It has almost nothing to steer toward.

<!-- form:g31 -->

!html(known-tree/form/g31.html)

<!-- /form:g31 -->

The third: where it does steer, it does not help (Table IX).

<!-- form:b9 -->

!html(known-tree/form/b9.html)

<!-- /form:b9 -->

**What the B-tree is good for, then.** Three things, and it should be kept for them. *An opening memory for people:* thirty lines of theory make the lobby's bots open like chess players, which is the game's joke (every move FIDE). *A record:* this report's tree, its styles and its transpositions are all read from positions and outcomes; `QUEUE/plan/lineage/parliament-chess.tree.json` is that record for Orrery's screen, and it can be drawn again after every generation. *Exact endings, where exact:* a three-man table for this game is 0.2 GB and would be the first solved thing the game owns, with the Writ's spare move in it.

<!-- form:g32 -->

!html(known-tree/form/g32.html)

<!-- /form:g32 -->

**What to change in the book.** Read it by key. `pick` needs one position's rows: `SELECT … WHERE h = ?`, three page reads. `blend` needs only positions four games have passed through, 1.2% of them here: load those. As it stands a book of the fleet's size takes 224 MB to open and the default PHP cannot open it.

<!-- form:g33 -->

!html(known-tree/form/g33.html)

<!-- /form:g33 -->

<!-- form:b10 -->

!html(known-tree/form/b10.html)

<!-- /form:b10 -->

**What the styles are for.** They are measurements a generation can carry. The fleet elects a net on one number, its score against the champion. Table VIII says the nets changed how they play in ways that number does not show, and one of those ways, castling, is the rule with the largest score beside it. The seven rates and the two politics rates cost nothing to compute from gauntlet games already kept, and would let a verdict say not only "0.485, not elected" but "castles less than the champion, raids more". Whether to *reward* a style in training, as Writs and promotions are rewarded now, is a separate decision and should wait for a read of whether the association in Table VI survives being aimed at.

<!-- form:g34 -->

!html(known-tree/form/g34.html)

<!-- /form:g34 -->

**What makes players stronger.** Depth and the net, as now. The cheapest untried step this report can point to is in Table V: a net on theory plays theory's move one time in four. If the opening matters (and Table VI's castling and center rows say the first fifteen moves do), then label games that start from theory positions rather than from four random plies (the labeler's default, and it labels from ply 8) would put those positions in front of the trainer, which is a way to give the nets the book's knowledge without giving them the book.

<!-- form:g35 -->

!html(known-tree/form/g35.html)

<!-- /form:g35 -->

## VII. What was checked

<!-- form:map7 -->

!html(known-tree/form/map7.html)

<!-- /form:map7 -->

| Claim | How it was checked |
|---|---|
| The page counts and levels of each book | SQLite's `dbstat`, on a copy; the CLI's `PRAGMA page_count` agrees |
| No gauntlet move came from a book | the `source` of each of the first 12 plies of all 5,824 recordings; and `--no-book` in the planner's command |
| Which fleet machines hold a book | `find` over `ssh` on seven machines, read only; xinanjiang and nasser are off the fleet and were not asked |
| The Writs in hand at seven men | followed from the moves; equal to the recording's last position in 5,778 of 5,824 games |
| The Writ is a legal pass in K P v K | `Position::legalMoves` on the position, and the engine's own play with elections on and off (`known_tree.py --pass`) |
| A two-man side never moves its crown | read from `Position::poll`; not played out |
| The styles are not chance | the exact binomial tail at 1 in 200, seven rules: about 14 of 400 branches by chance, 95 named |
| The tree file for Orrery | 600 nodes, children by games, scores from White's side; read back and walked |
| The references | [4], [5], [6] and [7] looked up on 26 November 2026 |

<!-- form:s20 -->

!html(known-tree/form/s20.html)

<!-- /form:s20 -->

## VIII. Not done, and open

<!-- form:map8 -->

!html(known-tree/form/map8.html)

<!-- /form:map8 -->

- **No table was built.** The three-man table for this game is costed, not computed. The claim that a two-man side's count is always a Defeat is read from the code and was not exercised by a test.
- **The floor rule (one side can file, so the chess value is its floor) is an argument, not a proof checked by machine.**
- **Hard was not played with and without a book.** At 0.7 s a move a game is over a minute; the Mac was shared with the keeper and three other jobs.
- **The frontier blend was not separated from the book move.** Table IX reads both together.
- **The styles are associations.** No game was played with a style imposed. Early trades as a branch (0.430 for White) is one comparison of seven.
- **The champion of each gauntlet is taken from the planner's record of elections,** not read from the net file each job was sent.
- **46 games' Writs do not reconstruct.** The rule missing from the reconstruction is not found.
- **The Zobrist key leaves out the Ledger and the term.** How often two states share a key between plies 19 and 30 was not counted.
- **Nothing was changed in the chess checkout.** Reading the book by key, the styles in a verdict, and labels from theory positions are recommendations.
- **The film is attempted and not rendered.** Its storyboard is `docs/known-tree/storyboard.json`: 17 scenes, six minutes, drawn by the shared script with `FILM_DIR=docs/known-tree python3 tools/report/orreryq_film.py`. The figures were photographed for it (`known_tree.py --pictures`) and one still of every scene was rendered and looked at. No frame of it has been seen in motion; its page and its YouTube kit are not built.

<!-- form:s21 -->

!html(known-tree/form/s21.html)

<!-- /form:s21 -->

<!-- form:data -->

## Test Data and Simulations

The corpus is every gauntlet recording of generations g002 to g031 in the queue: 5,824 games, 691,422 plies, each move kept with who chose it. Three books were read page by page through SQLite's dbstat table, from copies: the Mac's own, theory alone, and one built from all 5,824 games by the game's own learner. Seven fleet machines were asked over read-only ssh whether they hold a book. On the Mac, Easy and Medium each played with a book against themselves without one, 1,040 games from the start position, colors alternating. Every game's Writs in hand were followed move by move and checked against the recording's last position, and the states a table must hold were counted.

| Measured | Result |
|---|---|
| The book of all 5,824 games | 1,003 pages, 3 levels, 153,774 rows |
| Games alone on their line at ply 6 | 4,789 of 5,824 (82%) |
| Learned rows seen three times or more | 2,307 of 153,501 (1.5%) |
| Gauntlet opening moves from a book | none of 69,888 |
| Book against no book, 1,040 games | 0.512 ± 0.015 |
| Seven-man games where a side could file | 2,298 of 2,299 |
| Castled keep: score with, without | 0.572, 0.487 |
| A table for this game, times chess's | 41 at 3 men, 914 at 4 |

!html(known-tree/form/data.html)

Fig. T1 is a replay of the measured numbers in Table IX. Fig. T2 is computed, not measured: KnownSpace::blend's rule from Section II-B, w = n / (n + 24), run forward over n, the games that have passed through a position, from 4, where blend begins, to 96. At n = 24 a leaf's score is pulled halfway to the position's record. In the book of 5,824 games only 1,830 of 147,113 positions reach n = 4 at all (Section IV-D), so almost every leaf of a search feels no pull.

<!-- /form:data -->

## References

[1] R. Bayer and E. McCreight, "Organization and maintenance of large ordered indexes," *Acta Informatica*, vol. 1, no. 3, pp. 173–189, 1972.

[2] A. L. Zobrist, "A new hashing method with application for game playing," Univ. of Wisconsin, Madison, Tech. Rep. 88, 1970.

[3] SQLite, "Clustered Indexes and the WITHOUT ROWID Optimization," sqlite.org/withoutrowid.html.

[4] J. Schaeffer, N. Burch, Y. Björnsson, A. Kishimoto, M. Müller, R. Lake, P. Lu, and S. Sutphen, "Checkers is solved," *Science*, vol. 317, no. 5844, pp. 1518–1522, Sep. 2007.

[5] C. E. Shannon, "Programming a computer for playing chess," *Philosophical Magazine*, ser. 7, vol. 41, no. 314, pp. 256–275, Mar. 1950.

[6] K. Thompson, "Retrograde analysis of certain endgames," *ICCA Journal*, vol. 9, no. 3, pp. 131–139, 1986.

[7] R. de Man, Syzygy endgame tablebases, github.com/syzygy1/tb; the seven-man set completed with B. Guo, 2018. Sizes as given by the Chess Programming Wiki, "Syzygy Bases," and Wikipedia, "Endgame tablebase," read 26 November 2026.

[8] SQLite, "The DBSTAT Virtual Table," sqlite.org/dbstat.html.

[9] P. Richeson, "Parliament Chess: Lab Reports I–XIII," parliamentchess `docs/parliament-chess-lab-report.md`, November 2026. Report V, Book-Return Search; Report III, the balance census.
