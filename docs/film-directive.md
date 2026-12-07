# The Film Directive: Every Report Read Aloud, a Film Beside It, and Every Film for YouTube Spoken

*Orrery · treadcore.org · standing directive, from 13 November 2026; the voice, the read-along and the words from 6 December 2026 · MIT License, Copyright (c) 2026 Paul Richeson*

Paul, 13 November 2026: "It would be nice to have an animation script for each HTML and Markdown pair of lab reports from this point forward, as a general directive ... to follow up and attempt an animation after each lab report. We should definitely keep the animation scripts parallel to the documentation. Maybe have a separate YouTube (not GitHub) output folder for publishing."

Paul, 6 December 2026: "It would be nice to have these recorded and use a rotation of voices ... Make it a build dependency, add the configuration steps to the setup, and make its use part of the directive: we follow the procedure for all YouTube export videos, for Parliament Chess too (and use voices to call the moves, fully annotated)."

Paul, 6 December 2026, on the read-along: "When it does the video that scrolls the text while speaking it, its timing is perfect ... What I want fixed is to zoom in, or set the video that is playing to full screen in the recording: a zoom-to-full effect, then back to normal, continuing like it does." And: "This format: describe it ... reading the lab report, and reading the videos in the video, and progress and review: everything being read. This should be the new standard. Write the directive."

Paul, 6 December 2026, on the words: "Write into the directive to correct Paul's grammar and spelling in all documents. The output presented should be corrected, proper English with US spelling. Always."

This file is the directive and the prompt. The lab report that argues the films, with the code, is *A Film Beside Every Report* (`docs/film-lab-report.md`); the one that argues the voice is *A Voice for Every Film* (`docs/voice-lab-report.md`); the one that argues the read-along, and is itself read along, is *Everything Read* (`docs/everything-read-lab-report.md`).

## The directive, in one paragraph

**Every lab report from 6 December 2026 on is published as its read-along.** When a report's Markdown and its page are written, the same session films the page as it is read aloud: every word a person would read, in the report's voice, the page scrolling as the words go, every figure held while its caption is read, every film zoomed to full screen and played with its own voice. It hears the recording back, looks at the film, and says plainly what was made and what was found. The read-along is the one film every report gets.

**Every lab report from 13 November 2026 on is also followed by an attempt at its drawn film.** The same session writes the report's storyboard and film script beside it, renders stills to check it, renders the film if the machine has the time, builds its page and its YouTube kit, and says plainly what was rendered and what was only attempted. The film's script is kept in the repository parallel to the report; the finished film for publishing is kept outside it. When the drawn film exists, the read-along plays it where the page shows it.

**From 6 December 2026, every film that leaves for YouTube is spoken.** The read-alongs, the lab reports' kits, the crucible montages and trailers, and Parliament Chess's montages, trailers and reels are voiced on this Mac by orrery's narrator (`tools/voice/`), in a voice from a rotation, from the words the film already has; the recording is kept beside the film. The narrator is a dependency of every export: `make voice` sets it up once, and an export without it stops before it starts. The films for the pages stay silent.

**Every document is presented in correct English with US spelling, always**, and Paul's words are quoted corrected ("The words", below).

## Where things go

| What | Where | In the repository |
|---|---|---|
| The report | `docs/NAME-lab-report.md`, `docs/NAME-lab-report.html` | yes |
| **The read-along: the page filmed as it is read aloud**, its recording (`.narration.wav`, `.narration.json`) and its description line (`.txt`) | `output/youtube/NAME/NAME-read-along.mp4` | **no**: `output/` is ignored |
| The storyboard: the film as data | `docs/NAME/storyboard.json` | yes |
| The film's script, when the shared one is not enough | `tools/report/NAME_film.py` (on `tools/report/film.py`) | yes |
| The film's page, stills, captions, narration | `docs/NAME-film.html`, `docs/NAME/step-*.svg`, `captions.vtt`, `teleprompt.txt` | yes |
| The film for the page, silent | `docs/NAME/film.mp4`, 720p, under 15 MB | yes |
| The kit for YouTube: the 1080p film **with its voice**, title, description with chapters, captions, thumbnail, and the recording (`narration.wav`, `narration.json`) | `output/youtube/NAME/` (`ORRERY_OUTPUT` moves it) | **no** |
| Who read what: the rotation's ledger | `docs/voices.json` | yes |
| The narrator: its rules, its Python, its words | `tools/voice/voice.py`, `pyproject.toml`, `uv.lock`, `lexicon.tsv` | yes |
| The read-along's maker | `tools/report/teleprompt.py` (the timeline is the page's own, in `tools/report/page.html`) | yes |

`NAME` is the report's own short name (`seeds`, `loop`, `process`). One name ties the report, the read-along, the storyboard, the script, the page and the kit, and one voice reads them all.

## The read-along: the standard

**The format.** A report's page at 1280 × 720, filmed from one photograph of the whole page, scrolled so that what is being read passes a reading line a third of the way down, and read aloud by the report's voice. Nothing in it is timed by hand: the page computes its own timeline (each block, each figure, each film in order), and the voice lengthens it.

1. **The page waits for the voice.** Each block is spoken and measured before a frame is drawn, and its stretch of scroll lasts as long as its words take to say, never less than the page's own reading pace (180 words a minute). The scroll moves through the block as it is read, so the line being heard is the line in view.
2. **Everything is read.** The title and byline, the credits line, every heading and paragraph, every list item, a table row by row (the row's name, then each cell after its column's heading), each figure's caption, each film's caption, and the references without their web addresses. Only code and the companions' list of files are left to the eye, at the page's pace: no one reads them aloud. A citation mark is dropped, "Fig." is said "Figure", a path is said as its words, a dot or dash between phrases is a pause, a minus is "minus", "900 s" is "900 seconds", "4x" is "4 times"; codes and project words are said as `tools/voice/lexicon.tsv` says.
3. **A figure is held for a look**, and its caption is read with it: a caption inside the figure while it is held, a caption under it as the next block.
4. **A film is zoomed to.** Its caption is said with the page in view; the view closes on the film until it fills the frame (one eased move, at subpixel steps); the film plays at its own size with its own voice, its kit's narration if its kit was spoken, or the sound it carries; it holds its last frame; the view opens back onto the page, and the reading goes on. The change between the film on the page and the film at full size is made only while the view is still, so nothing doubles.
5. **The video in the video.** A report about a film shows the film, and its read-along plays it, zoomed. A report about a read-along shows an excerpt of one, with its sound, and its own read-along plays that excerpt zoomed: a read-along inside a read-along. An excerpt of a spoken film keeps its sound on the page; that is the one page film with sound, and it stays under 15 MB.
6. **The end.** When the page can scroll no further and nothing is left to say, the film holds three seconds and stops.
7. **The review.** Before the render, `teleprompt.py PAGE --lines` prints every block as it will be said and every film as it will be introduced: read it as a still is looked at before a film. After it, `tools/voice/run hear OUT.narration.wav` (every block heard back and scored), `check.py film OUT.mp4 --sheet SHEET.png` (the film opens, is the size it says, has no black or frozen stretch the checker can see), and a look at the contact sheet and at the frames of each zoom in and out. The checker calls a small, slow film on the page frozen when it is playing; look before believing it.

```sh
make voice-check
python3 -I tools/report/teleprompt.py docs/NAME-lab-report.html --lines             # what it will say
python3 -I tools/report/teleprompt.py docs/NAME-lab-report.html output/youtube/NAME/NAME-read-along.mp4
tools/voice/run hear output/youtube/NAME/NAME-read-along.narration.wav               # heard back
python3 -I tools/report/check.py film output/youtube/NAME/NAME-read-along.mp4 --sheet /tmp/NAME-sheet.png
```

## The report that goes with every video: the form

Paul, 6 December 2026: "Every time we make YouTube, it should include our lab reports written IEEE style, with two diagrams per paragraph, animated and multi-pass, starting with ELI5 for laymen, to the technical engineer with formulas. Then show test data and simulations. Show the summary up front, with the title: TL;DR, Question, Summary, then the video. Von Glurt Approved. I want it a bit animated, with UML showing outside in: the big picture, then drill down." The rule is for every project on this computer (`~/.claude/CLAUDE.md`); in orrery it is made like this, and *Everything Read* is the first report in the form.

1. **Up front.** After the masthead, the heading `## Abstract: TL;DR, Question, Summary`; under it the Von Glurt seal (`!html(NAME/seal.html)`, the house's seal from `docs/site/seal.html` with the report's date), then **TL;DR.**, **Question.** and **Summary.** as paragraphs, then the video (`!html(NAME/films.html)`), then **Abstract.** and the Index Terms. (`build.py` makes everything above the first line starting `## Abstract` the masthead, and the read-along reads films and figures only in the body, so the front matter starts with that heading.)
2. **Three passes**, Section II: one paragraph for a five-year-old, one for everyone, one for the engineer with the formulas written out and every symbol named; each paragraph followed by its **two animated diagrams** (`!html(NAME/passN.html)`). A diagram is a short silent loop with its last frame as its poster, drawn as SVG frames through `film.py`, as `tools/report/everything_read_figs.py` draws them; the page plays it, and the read-along says its caption, zooms to it and plays it.
3. **UML, outside in.** Four levels, the big picture first: context (use cases), flow (activity), parts (components), time (timing, sequence or state). Every diagram carries a map of the four levels in its corner with its own level lit, so it shows where it sits in the whole.
4. **Test data and simulations**: a section of the measurements as tables, and a simulation, drawn from the same code that made the result wherever it can be, so the simulation is the work's own plan and not a model of it.
5. **Stills first.** Every diagram is rendered as stills and looked at before it is animated.

## Every report, the old ones too: the form given, the series, the sites

Paul, 7 December 2026: "Apply the rules of YouTube video, explainer with two diagrams per paragraph, fixing grammar and spelling, of all the lab reports, where each lab report can be read aloud automatically when clicking the read-aloud-and-scroll button. Also make the scrolling videos, one for every lab report ... also do the three-pass intro for ELI5, Explanation, Engineering Details like the directive says. Do this for each project report, synchronously, one at a time, and hosted in the static HTML site on git for treadcore, Orreryq, Orrery, Copal, Parliament Chess ... make it a coherent video series showing a dependency order and watch order ... create that index, and a general categorization system for all these reports and videos ... all voice narrated (also different voices for tables and figure descriptions from main content)."

1. **The catalog.** `docs/series/catalog.json` lists every lab report of the four projects (orrery `docs/*-lab-report.md`, treadcore `documentation/LAB-REPORT*.md`, Copal `docs/*lab-report.md`, Parliament Chess `docs/*lab-report.md`): its name, its folder, its page and its address on its site.
2. **The form, one report at a time.** A report written before the form is given it by `tools/report/form-brief.md`: its words corrected (`tools/report/usspell.py --fix --unknown`, then a reader), its masthead in house form, and `NAME/form.json` written beside it (TL;DR, Question, Summary; the three passes; six UML diagrams, outside in; the test data, with a chart and a simulation or a replay of its numbers, said for which it is). `tools/report/form.py` draws the diagrams (`tools/report/uml.py`: story, use case, activity, component, sequence, state, bars, line; every frame a function of its time, the map of the four levels in the corner) and puts the form into the report between its markers, leaving the report's own argument as it was.
3. **Three voices.** A read-along reads the report in its voice, every table in a second, every figure's and film's caption in a third, all three from the rotation (`docs/voices.json` keeps them under the report's name; the report's first voice is kept). The page's own **Read aloud** button does the same in the browser's voices: the report in one, the tables in a second, the figures in a third, the page scrolling through the reading line as each sentence is said, each film and diagram played to its end. Shift-click scrolls at reading pace without the voice.
4. **The queue.** `tools/report/produce.py queue` takes every report whose form is in it and whose read-along is not made, one at a time: its page, its lines (`output/youtube/NAME/NAME-lines.txt`), its read-along, heard back and looked over, each answer in `docs/series/produced.json`. It can be stopped and started again.
5. **The series.** `tools/report/series.py --build` writes `docs/series.md` and `docs/series.html`: the topics (the categorization: start here, the brain, the game, the fleet, the machines, the app, the house, the films, Copal, Parliament Chess), where to start, each topic's watch order, and the whole series in dependency order, each report after the ones it names as *watch first*.
6. **The sites.** A report's page goes on its own project's site, built by the same page and bar:

| Site | Repository and folder | How a page gets there |
|---|---|---|
| orreryq.com | orrery, the repository's root (`docs/` pages) | commit the page and its `NAME/form/`; `python3 tools/report/collect.py`; commit; push `main`; GitHub Pages builds it |
| treadcore.org | treadcore, the repository's root (`documentation/` pages; `reports/` for orrery's posted ones) | a branch in a worktree (never `~/code/treadcore` in place), the page, its records (CHANGELOG, journal, check-in), a pull request that Paul merges |
| copallinux.org | copal, `docs/` | commit the page and its folder on `main` from a worktree; push |
| vonglurt.github.io/parliamentchess | chess, `docs/` | a worktree (the planner commits and pushes `~/code/chess` each pass); fast-forward `main`; push with the `gh` credential helper |

## The words: corrected, in US English

1. **Every document is presented in correct English with US spelling, always**: the reports, this directive, the README, the pages, the YouTube descriptions, captions and narration, commit messages and comments. Color, gray, center, meter, license (noun and verb), defense, armor, behavior, favor, -ize and -yze, leveled, modeled, traveled, spelled, learned, program, catalog.
2. **Paul's words are quoted corrected.** Spelling, grammar, capitalization and punctuation are fixed; his meaning, his order and his voice are kept. A correction rewrites no more than it must; "..." marks what was left out; a number, a name or a decision is never changed by a correction.
3. **Code is not prose.** An identifier, a file name, a key in a file or a string the game shows keeps its spelling; the sentence around it is corrected.
4. **What was written before.** A document written before 6 December 2026 is corrected when it is next edited, and a whole correction of the older documents is its own piece of work, done when asked for.

## The order of work

1. **The report first**, in US English, Paul's words corrected. The film is made from a finished argument, never the other way.
2. **The page**: `python3 tools/report/build.py docs/NAME-lab-report.md docs/NAME-lab-report.html "SHORT" "EYEBROW"`, and its line in `tools/report/all.sh`.
3. **The storyboard.** One JSON file: the title and subtitle, the blocks and where they stand, each step with what moves, why, the rule, and its narration, the opening, the close, the credits. Start from `docs/process/storyboard.json`.
4. **The narration, read aloud once.** A scene is as long as its words at 150 words a minute. If a sentence is hard to say it is hard to hear: rewrite it. Hear a sentence you doubt in the film's voice: `tools/voice/run say "..." --play`.
5. **Stills before film.** `process_film.py still T OUT.png` for one moment of every kind of scene. Look at each. A full render is twenty minutes drawn and two hours in Blender; a still is a second.
6. **The film**, drawn: `process_film.py film`. In Blender when the report has a place or a recording worth standing in: `process_blend_film.py frames A B DIR`.
7. **The film's page**: `process_film.py page`. **The kit**: `process_film.py youtube MASTER.mp4`, which speaks the film as it makes the kit. Then `tools/voice/run hear output/youtube/NAME/narration.wav` and fix what it could not hear.
8. **The read-along, always** ("The read-along", above): after the kit, so the film plays in it with its voice; without one when no film was rendered.
9. **Say what happened.** Read along and heard; rendered and watched; rendered and only stills checked; attempted and not rendered; spoken and heard, or spoken and not heard. Never "done" for a film nobody has seen in motion.

## The method

1. **The words first.** Narration sets every length. A `|` in the narration is a cue, and the picture's moves are written against cues, never against seconds.
2. **One stage, drawn once.** Every block has one place for the whole film. Scenes move a camera and change what is lit.
3. **Every frame is a function of its time.** No state carries from frame to frame, so any frame renders alone, a still is a frame, and frames render a core each.
4. **A move gathers, goes and lands.** The source dips, the thing travels on an ease in and out with a trail, the destination swells. One thing moves at a time.
5. **Outside in.** The whole first, far off; then its few largest parts; then the borders between them; then inside, one loop at a time. Every step shows the path down to it and a small map of the whole.
6. **A border is an event.** Where something crosses from one territory to another the film marks it: a ring, a change of color, and the rule for crossing in words.
7. **A cold open.** Before the title, one true thing from the report that should not be possible, then why it is, then the question the film answers. From the report's own numbers, never invented.
8. **Words stand on a plate.** Nothing a viewer reads is laid straight over a moving picture. Text has fixed places: the step's words bottom left, the teleprompt bottom right, the path top left, the small map top right.
9. **The background follows the script.** If recordings play behind the diagram, the storyboard says which is lit while each step is told (`"field": "M0030"`).

## The voice: the procedure for every film for YouTube

**The rules.** They are kept in code at the head of `tools/voice/voice.py` and `tools/report/film.py`; here they are in the order they bite.

1. **The words are the film's.** The voice reads what the film already shows: a page's words, a lab report's captions, a card's words, a clip's caption, a move. There is never a second script.
2. **The words still set every length.** In a film of narration the scenes keep their lengths: each caption is spoken from its own second, and a voice too slow for the room before the next caption is sped up, never past 1.35 times (eased down to 0.92 when it would leave a long silence). **A card is the other way round: it holds until its words are said**, as a block of a read-along holds until it is read, and a move in Parliament Chess holds as long as its call. The lines are spoken and measured before a frame is drawn, so nothing is timed by hand.
3. **One voice a film, in rotation.** A film is read in the next voice of the rotation (ten voices, three engines, a woman and a man by turns) when it is first voiced, and keeps it after; a report's read-along and its film share the report's voice. `docs/voices.json` is the ledger and is committed. Parliament Chess takes three: the narrator, White's caller and Black's, so a viewer learns which voice is which side.
4. **Said as a person says it.** A code is spelled (M0083: "M zero zero eight three"), a project word is said as `tools/voice/lexicon.tsv` says, a cue mark or a Markdown star is never read. Numbers are written in the narration as a person says them, as before.
5. **Recorded.** Beside every voiced film: its narration `.wav` and `.json`, with the voice, the model and its pinned revision, and every line's second, speed and lateness. The description says the voice is synthetic and whose it is.
6. **The same every time.** The models are pinned to a revision and read offline after `make voice`; a line is cached by its voice, revision, speed and words, so a film made again is the same film, its voice in seconds.
7. **A dependency, not an option.** Every export asks `tools/voice/run check` first and stops, before any island is asked for a trace and before anything is written, if the narrator is not ready. Nothing is put in `output/` silent. Every track is leveled to -16 LUFS with its peaks held under -2 dBFS.

**Every film for YouTube, and how it is spoken.**

| Film | Made by | Its voice | Where the spoken copy goes |
|---|---|---|---|
| **A report's read-along** | `teleprompt.py docs/NAME-lab-report.html OUT.mp4` (`--lines` first) | the whole page in its report's voice, block by block, the scroll waiting for the words; every film zoomed to full screen and played with its own voice; only code and the companions' file list left to the eye | `output/youtube/NAME/NAME-read-along.mp4`; `.narration.*` and `.txt` beside it |
| A lab report's film | `process_film.py youtube` (every `NAME_film.py`, through `film.youtube`) | its captions, each from its own second; one voice | `output/youtube/NAME/NAME.mp4`, `narration.*` beside it |
| A crucible montage | `tools/montage.py QUEUE make` | the title, how to read it, every card and clip caption, each chapter's generation and record; cards hold for their words | `output/treadcore-montage-NNNN.mp4`; `narration.*` in `archive/montages/NNNN/` |
| A crucible trailer | `tools/montage.py QUEUE trailer` | the same | `output/treadcore-trailer-NNNN.mp4`; `narration.*` in `archive/trailers/NNNN/` |
| Parliament Chess: the montage | `parliament_film.py QUEUE montage` | three voices: every card and caption, **every move called in full** | `output/parliament-montage-NNNN.mp4`; `narration.*` in `archive/parliament/montage-NNNN/` |
| Parliament Chess: the generations | `parliament_film.py QUEUE reels` | the same; a reel laid out for other voices is drawn again | `output/parliament-generations.mp4`; `narration.*` in `archive/parliament/gens/` |
| Parliament Chess: the trailer | `parliament_film.py QUEUE trailer` | the cards, and only the moves it names | `output/parliament-trailer-NNNN.mp4` |
| Footage reels, trials, lineage slideshows, screen montages | `footage.py`, `gen_trial.py`, `lineage_film.py`, `screen_montage.py` | **not yet spoken** | do not take one to YouTube until it is; voicing one is a `film.voiced(master, out, NAME, lines=...)` call where its film is copied to `output/` |

**A move said in full** (`parliament_film.py calls RECORDING.json` prints every one; read them before a render): the move number on White's turn, the side, the piece — a crowned one by what it was born, a dethroned King as what it is now —, from and to, what it takes, en passant, a promotion, check or mate, and a Writ by its candidate:

> 15\. White, Queen c4 to c3, takes the pawn. · Black files a Writ for the g8 Knight. · Black, the crowned Knight g8 to f8. · 27\. White, Queen c6 to c8, checkmate.

## A montage: how one is made

A montage is not a lab report's film. Its pictures are the game's own play, cut to the moments worth seeing, and its words are the cards and captions over them. These are the rules it keeps, from Paul's words of 4 and 5 November (the head of `tools/montage.py` has them whole) and of 26 November for Parliament Chess (the head of `tools/report/parliament_film.py`).

1. **The chapters are earned.** A crucible montage covers the generations since the last one, a chapter a milestone the fleet judged better than every one before it, thinned to twelve with the first and last kept. Parliament Chess's games are chosen by a written rule (`HOW`, in the file and in the data) that reads only what a recording holds, with a quota so one trick does not fill the film.
2. **Like against like.** Every chapter's champion plays the same duels from the same start, so duel *d* is the same contest in every chapter. The other duels are ghosts at the same moment; the champions before it ride in lavender, the older the fainter.
3. **The cut.** A kill shot or a pillbox fight from 1.0 s before to 0.5 s after; the kill shot again at half speed and closer; the hardest win and a loss. When the generation changes, its title holds the upper right for 0.25 s.
4. **The line first.** Before the chapters, the game's own brain: the last generations committed, each as its chain of jobs, the dials it moved, every try of its promotion and what mended it.
5. **Spoken.** The narrator says the title, how to read the film, every card, every clip's caption and each chapter's generation and record. A card holds until its words are said; a clip keeps its length, so its caption stays short. Parliament Chess calls every move in full in three voices (above).
6. **Kept twice.** The archive keeps the silent master and the recording (`archive/.../NNNN/`); `output/` gets the spoken film and its description with chapter marks, for a person to take to YouTube.

```sh
make voice-check                                         # the narrator first
python3 -I tools/montage.py QUEUE make                   # crucible: the generations since the last montage
python3 -I tools/montage.py QUEUE trailer                # crucible: the line's newest generations
python3 -I tools/report/parliament_film.py QUEUE select  # Parliament Chess: choose the games by the rule
python3 -I tools/report/parliament_film.py QUEUE still board OUT.png   # look before rendering
python3 -I tools/report/parliament_film.py QUEUE montage # the excellent games, every move called
python3 -I tools/report/parliament_film.py QUEUE reels   # a reel a generation, and all of them as one
tools/voice/run hear QUEUE/archive/montages/NNNN/narration.wav   # then listen, as for a kit
```

## Style

- **Drawn films** follow 3Blue1Brown: near-black ground, its blue, green and yellow, yellow kept for what the eye should go to, words written on a letter at a time, a faint plane under the figures, a yellow rectangle around what has just landed.
- **Narration** is plain and exact: short sentences, a number said the way a person says it, one idea a sentence, the wonder left to the facts.
- **The voice** is the narration's, not a performance: one voice a film, its pace the narration's own, the calls of a game brisk and complete.
- **A read-along** is the page itself, nothing laid over it but the films it plays: the reader's eye and the voice on the same line.
- **Blender films** are the same film in a place: the diagram as slabs and blocks, arrows as tubes, charts as boards standing beside it, recordings reenacted on fields behind it, and everything read parented to the camera one unit in front of the lens.

## Titles, credits, license

- **A report** keeps the house form: `# Title: Three or Four Clauses`, then `*Paul Richeson · Lab Report — IEEE Format · DATE*`, the byline and license line, Companions, Abstract, sections in Roman numerals, References in IEEE style.
- **A film** takes the report's subject as its title and ends on its credits:

  > Orrery · treadcore.org
  > Paul Richeson: producer, animator, writer, coder, implementer, developer, founder
  > Team pair: Claude Code (the model's name)
  > MIT License · Copyright (c) 2026 Paul Richeson

  These are the storyboard's `credits`; the close holds twelve seconds so they can be read, and the YouTube description carries the same four lines, and after them the narration's: "Narration: a synthetic voice (…), made on this Mac by orrery's narrator, tools/voice. No person spoke it." A read-along reads the report's own byline and license line at its start.

## What not to do

- Do not time a scene by hand. Change the words.
- Do not render a film to find a mistake a still would show, nor a read-along to find one `--lines` would show.
- Do not test a verb that pushes or publishes with a flag you have not read the code for.
- Do not put the 1080p master or a read-along in the repository, nor anything over 15 MB on a page.
- Do not upload. The kit and the read-along are for a person to take to YouTube.
- Do not claim motion was checked when only stills were.
- Do not put a silent film in `output/`, and do not voice a page's film: the page has its captions, and its 15 MB. (An excerpt of a spoken film keeps the sound it has.)
- Do not hold a card, a block or a move by hand to fit a voice. Its words set it; if it is too long, change the words.
- Do not give a film a voice outside the rotation, nor change a voiced film's voice: the ledger is the record.
- Do not claim a narration was heard when it was only spoken: `hear` it.
- Do not leave to the eye what a person would read aloud.
- Do not present Paul's words, or any document, uncorrected or in British spelling.

## The prompt

Paste this after a lab report is written, with `NAME` set:

```text
The lab report docs/NAME-lab-report.md is written. Now make its read-along and attempt its film,
by docs/film-directive.md. Every word in US English; Paul's words corrected.

1. Give the report its form (docs/film-directive.md, "The report that goes with every video"): the
   seal, TL;DR, Question, Summary and the video up front; three passes, each paragraph with two
   animated UML diagrams, outside in; the test data and a simulation. Build the page. Read docs/process/storyboard.json and write docs/NAME/storyboard.json: the report's
   argument as blocks and arrows (or its own figures as scenes), each step with what moves, why, the
   rule, and a narration of 30 to 50 words in plain exact sentences. Open cold on one true number from
   the report that should not be possible. Close on its principle and the credits.
2. If the shared script cannot draw it, write tools/report/NAME_film.py on tools/report/film.py: every
   frame a function of its time, scenes as long as their narration, cues for every move.
3. Render one still of every kind of scene and look at each. Fix what is wrong. Then render the film
   (drawn; in Blender too if the report has a place or a recording to stand in).
4. Build the film's page (docs/NAME-film.html) and the YouTube kit (output/youtube/NAME/): make
   voice-check first; the kit is spoken as it is made. Then hear its narration and fix any caption
   it could not hear.
5. The read-along: teleprompt.py docs/NAME-lab-report.html --lines, read it and fix what would be
   said wrong; render output/youtube/NAME/NAME-read-along.mp4; hear it; check it with a contact
   sheet and look at the sheet and at each zoom.
6. Commit the scripts, the storyboard, the pages, the 720p film and docs/voices.json; never the
   master or the read-along.
7. Report what was rendered, what was only checked as stills, how long each film is, whose voice
   read it, what hear found, and what is open.
```

And this for the read-along alone, for a report that has a page:

```text
Make the read-along of docs/NAME-lab-report.html by docs/film-directive.md, "The read-along".
make voice-check; --lines and read every block; render it; hear it; check it with a contact sheet
and look at the sheet and at each film's zoom. Report its length, its voice, what hear found,
and what the checker said and whether it was right.
```

And this before a montage, with the queue set:

```text
Make the montage by docs/film-directive.md, "A montage" and "The voice". make voice-check first.
Look at a still of every kind of card before the render. After it, hear the narration and read
the description in output/. Report how long it is, whose voices read it, what hear found, and
whether anything was left out of output/.
```
