# The Form Brief: Giving One Lab Report Its Form, Its Words Corrected, and Its Diagrams

*orrery `tools/report/form-brief.md` · the brief for whoever gives an existing lab report the form every video's report takes (a person, or Claude working on one report at a time) · from 7 December 2026 · MIT License, Copyright (c) 2026 Paul Richeson*

Paul, 7 December 2026: "Apply the rules of YouTube video, explainer with two diagrams per paragraph, fixing grammar and spelling, of all the lab reports ... also do the three-pass intro for ELI5, Explanation, Engineering Details like the directive says." The form is `~/.claude/CLAUDE.md` and `docs/film-directive.md`, "The report that goes with every video". This brief is how it is put into a report that already exists, without touching the report's own argument.

You are given ONE report: `REPORT` (a Markdown path) and its `NAME`. Work only on that report and the files named here. Do not commit, push, or touch any other report. Do not render the read-along (the queue does that after you).

## 1. Read the whole report first

Read every line of `REPORT`. Note its title, date, question, findings and every number. Also read `docs/series/catalog.json` (every report's name, title and date) so you can name the reports a viewer should see first.

## 2. Correct the words, in US English

1. `python3 -I tools/report/usspell.py REPORT --fix --unknown` changes the British spellings it knows, in prose only, and lists the words the US dictionary does not know.
2. Read that list. Most are the project's own words (treadcore, calber, boburner, jaguaribe, worktree): leave them. Fix the real typos with the Edit tool, one by one.
3. **Paul's quoted words are corrected**: spelling, grammar, capitalization and punctuation; his meaning, order and voice kept; "..." for what is left out; a number, a name or a decision never changed. Quotes are usually introduced as `Paul, DATE: "..."` or in tables of what was asked.
4. Fix clear grammar mistakes in the prose (a missing word, a wrong agreement, a doubled word). **Do not restyle.** The house voice is deliberate: plain, short, declarative sentences, numbers exact. Change no number, no finding, no code, no identifier, no file name, no command, no string a program shows, no cited title in the References.
5. **The masthead in house form.** Line 3 reads `*Paul Richeson · Lab Report — IEEE Format · DATE*` (add "Paul Richeson · " if it is missing; keep the date). The byline paragraph under it names Paul and the pair: if it lacks them, make it `Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.` Keep any model name the report already gives ("Claude Code (Claude Fable 5.2) as the pair" stays, with "team pair"); never guess one. A report outside orrery says its own project in "MIT licensed, as ...".
6. Keep a list of what you changed; you will report it.

## 3. Write `docs/NAME/form.json` (for a report outside `orrery/docs`, the `NAME/` folder beside the report)

```json
{
 "name": "NAME",
 "category": "one of: start-here, the-brain, the-game, the-fleet, the-machines, the-app, the-house, the-films, copal, parliament-chess",
 "series_title": "a short title for the index, four to seven words",
 "one_line": "one sentence: what a viewer learns from this video",
 "prereqs": ["NAME of a report to watch first", "..."],
 "keywords": ["five to eight index terms"],
 "tldr": "one or two sentences: the finding, with its number",
 "question": "the one question the report answers, ending in a question mark",
 "summary": "one paragraph: what was found, with its numbers, in the report's own figures",
 "passes": [
  {"text": "PASS 1, like you are five", "diagrams": [D1, D2]},
  {"text": "PASS 2, for everyone", "diagrams": [D3, D4]},
  {"text": "PASS 3, for the engineer", "diagrams": [D5, D6]}
 ],
 "data": {
  "text": "one paragraph: what was measured and how",
  "table": {"head": ["...", "..."], "rows": [["...", "..."]]},
  "charts": [C1],
  "simulation": "one paragraph: what the animated chart shows and how it was made (see 3.4)"
 }
}
```

**3.1 The front.** TL;DR, Question and Summary come straight from the report: its findings and its numbers. Invent nothing. If the report answers several questions, ask the one its title asks.

**3.2 The three passes.** One paragraph each, 70 to 160 words, the same argument three times, each deeper:

- **Pass 1, like you are five**: no jargon, no numbers beyond counting, a picture a child can hold (machines playing a game, a house kept warm, a page that reads itself). True, not cute.
- **Pass 2, for everyone**: the working picture a layperson needs: who does what, in what order, what was found and why it matters. Name the parts plainly.
- **Pass 3, for the engineer**: the exact mechanism, **with formulas written out and every symbol named** in the sentence ("z = (μ₁ − μ₀) / se, where μ₁ is ..., μ₀ is ..., se is ..."). Use the report's own formulas and numbers. If the report has none, write the true relations its mechanism obeys (a rate, a mean and its standard error, a sum of times, a bound), only what the report supports; never an invented constant.
- Mention the pass's two figures as "(Figs. P1 and P2.)", "(Figs. P3 and P4.)", "(Figs. P5 and P6.)" at the end of each paragraph, or leave it to the tool, which adds them.
- Use Unicode for math in the text (μ, σ, Σ, √, ≤, ≥, ×, −, ², ₀, ₁); the read-along says =, ≤, ≥, ², ×, −, ≈, →, ± aloud.

**3.3 The six diagrams, UML from the outside in.** Each `D` is a diagram for `tools/report/uml.py`: read its docstring for every kind and field. The order is fixed:

| Pass | D | kind | level |
|---|---|---|---|
| 1 | D1 | `story`: 3 to 5 panels, an icon and three to six words each: the whole thing as a picture | context |
| 1 | D2 | `story` or `usecase`: a second picture, a different side of it (what goes in and comes out; before and after) | context |
| 2 | D3 | `usecase`: the actors (people, programs, machines) and what each uses the system for; the system's name | context |
| 2 | D4 | `activity`: the flow, start to end, with a decision where the report has one; edge labels short | flow |
| 3 | D5 | `component`: the programs, files and machines, and what each hands the next; put the pass's formulas in `"formulas"` | parts |
| 3 | D6 | `sequence` (messages in order, in time) or `state` (states and transitions): the innermost level; formulas here too if useful | time |

Rules for every diagram, or it will not fit: `title` at most about 55 characters; `caption` one plain sentence, under 25 words, that will be read aloud ("UML activity, one level in: ..."); labels short (one to four words; a node's `sub` a file or a number, under 28 characters); **story** 3 to 5 panels; **usecase** at most 4 actors and 6 cases; **activity** at most 9 steps, with one `start` and one `end`; **component** at most 7 parts; **sequence** at most 5 lifelines and 9 messages; **state** at most 6 states; `formulas` at most 3, each `[formula, "what it means, under 60 characters"]`, the formula under 50 characters. Icons for story panels: person, people, computer, laptop, server, gpu, cpu, tank, brain, net, chart, graph, document, book, film, speaker, house, flame, thermometer, clock, disk, network, chess, crown, gear, check, cross, queue, box, plug, lightning, bug, wrench, globe, eye, dice, flag, star, lock, key, cloud, battery, fan, ram, terminal, code, map, trophy, seal, wave, sun, snow, camera, mail, arrow, loop, scale, dna, shield, pin, power, search, list, target, robot, usb.

Every diagram must be true to the report: its actors, steps, parts and messages are the report's own, named as the report names them.

**3.4 The test data and the simulations.** `text`: what was measured, how, how often. `table`: the report's key measurements, 3 to 8 rows, numbers exactly as the report gives them. `charts`: one or two `bars` or `line` diagrams (uml.py) of numbers from the report only, `"title"` and `"caption"` as above, with `"unit"` for bars. `simulation`: say plainly what the chart is. If it is computed from a formula the report states (a model run forward, a fitted curve), say so and name the formula: that is a simulation. If it is the report's measured numbers drawn again, say "a replay of the measured numbers in Table N", not a simulation. Never invent data.

**3.6 The body: diagrams in every section, corrections inline, an update.** Paul, 7 December: "We need many more diagrams per page, and corrections inline, maybe an update paragraph if needed." Three more keys in form.json:

```json
 "sections": [
  {"heading": "II. Method", "diagrams": [D, D]},
  {"heading": "A. The clock", "after": "The first words of the paragraph it draws", "diagrams": [D]}
 ],
 "corrections": [{"find": "exact words in the report", "note": "what does not add up, with the arithmetic"}],
 "bridges": [{"after": "first words of a paragraph", "done": "what was just told", "next": "what comes now", "icon": "clock"}],
 "update": "what changed after the report was written, and where that is told"
```

- **sections**: every `##` section of the report's own body (I., II., ... and the appendices that are prose) gets **two** diagrams, and every `###` subsection **one**; a section that is only a reference list, a code listing or one sentence may have none. `heading` is the heading's exact text without the `#`s. They go after the section's first paragraph, or after the paragraph that starts with `after` (use it to put a diagram beside what it draws). Choose the kind that draws what the section says: a method as an `activity`, a design as a `component`, an exchange as a `sequence`, a lifecycle as a `state`, who-does-what as a `usecase`, an idea as a `story`, the section's own numbers as `bars` or `line`. The same size rules as 3.3; every one true to its section, named as the section names things, with a caption that will be read aloud. They are Figs. S1, S2, ... in order. A typical report has 15 to 30 of them.
- **corrections**: a number that demonstrably does not add up (arithmetic, units, a time zone, two places in the report that disagree) is never changed; it is followed by `*[Correction, DATE: ...]*`. `find` is a short exact phrase from the report's own text that ends where the note should go (a number in a table puts the note after the table). The note says plainly what is wrong and shows the arithmetic ("30 × 6.4 MB a second is 192 MB a second, more than the 150 measured"). Only what you can show; no guesses about the cause.
- **bridges** (Paul: "like it's a visual story ... intermittent reminders during the read ... a separation of the two concepts between two paragraphs as a separator"): `[{"after": "first words of a paragraph", "done": "what was just told", "next": "what comes now", "icon": "clock"}]`. Each puts a separator card after that paragraph, with an icon and "So far: ... Next: ...", which the read-along says in its figure voice. Put one where the story turns from one idea to the next inside a section: about one for every three to five paragraphs of the body, never two in a row, never just before a heading. `done` and `next` three to nine plain words each, true to the paragraphs around it; `icon` from the list in 3.3. (Each numbered section also opens with a "Where we are" card, drawn by form.py from the headings: nothing to write.)
- **update**: if later work changed what the report says (a later report in the catalog on the same machine, program or question; `docs/plan.md`), one paragraph of what changed, when, and where it is told ("The signing was replaced on 18 November by ...: see *Local Signing*, 18 November 2026."). Search for it: grep the later reports' Markdown for this report's subject words. Leave `update` out if nothing changed.

**3.7 A diagram under every paragraph.** Paul, 7 December, as the films were being made: "We need to add more diagrams for every document we are about to record. Every paragraph: add a diagram, maybe two." Write `docs/NAME/paragraphs.json` beside form.json: a list, in the report's order, of `{"after": "the paragraph's first 6 to 10 words", "diagrams": [D] or [D, D]}`.

- Every prose paragraph and every list of the report's own body gets one (two when it holds two ideas, a before and after, or a number worth a chart beside its story). A list is one block, anchored at its first item. Skip a one-line lead-in to a table, a list or code, and a paragraph a section's diagrams already follow. A table or a listing may have one, anchored at the prose before it. `after` must be in prose or a list item, never a heading, a table row or code.
- They show at half the column (drawn at 640 by 360, about 580 pixels wide in the film's 1280): at most 5 panels or nodes, labels of 4 words or fewer, sub-labels short or none, a title of 6 words or fewer, at most 4 lifelines. Vary the kinds; outside in within a section; do not repeat the section diagrams.
- On the page they loop in place; the read-along plays them in place as the page scrolls past while the paragraph is read, neither zoomed to nor captioned aloud, so the caption (one sentence from the paragraph) is for the eye. They are Figs. D1, D2, ...; form.py puts them between `<!-- form:gN -->` markers. Look at them at the film's size: `magick montage docs/NAME/form/g*.png -tile 3x4 -geometry 580x326+3+3 SHEET.png`.

**3.5 The index.** `category` from the list; `prereqs`: zero to three NAMEs from the catalog that a viewer should watch first to follow this one (older reports this one builds on; never a later one); `series_title` and `one_line` for the index page.

## 4. Draw, look, fix

1. `python3 -I tools/report/form.py REPORT --still` draws the posters: `docs/NAME/form/p1.png` ... `p6.png`, `t1.png`, and the sections' `s1a.png`, `s1b.png`, ... Montage them to look at them a sheet at a time: `magick montage docs/NAME/form/*.png -tile 2x4 -geometry 640x360+3+3 /tmp-dir/sheet-%d.png` (in your scratchpad).
2. **Look at every one** (open the PNG). Fix what is wrong by changing the words in form.json, not the drawing code: a label cut off or too small, boxes crowded, an arrow through text, a panel word wrapped badly, an empty picture. Draw again and look again.
3. When they are right: `python3 -I tools/report/form.py REPORT` draws the loops and puts the form into the report between its markers (`<!-- form:front -->`, `<!-- form:update -->`, `<!-- form:passes -->`, `<!-- form:sN -->`, `<!-- form:data -->`). Run it again after any change to form.json; it replaces only what lies between its markers.
4. `python3 -I tools/report/produce.py page NAME` builds the page, then `python3 -I tools/report/produce.py lines NAME` writes what the voice will say (`output/youtube/NAME/NAME-lines.txt`). Read the new blocks (the front, the passes, the data) as they will be said; fix any word that would be said wrong (a formula the reader cannot say, a symbol with no words).

## 5. Report back

In under 250 words: the typos and grammar you fixed (a short list), how many US spellings the tool changed, the TL;DR, the category and prereqs, how many section diagrams and paragraph diagrams (and under how many paragraphs), each correction (the phrase and the arithmetic), the update if any (and its source), anything in the report you could not make into the form and why, and anything that looked wrong in the diagrams that you could not fix.
