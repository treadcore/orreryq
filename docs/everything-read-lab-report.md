# Everything Read: The Page Read Aloud as It Scrolls, Every Film Zoomed to Full Screen in Its Own Voice, the Read-Along as the Standard, and This Report Read by Its Own Method

*Paul Richeson · Lab Report — IEEE Format · 6 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/report/teleprompt.py` (the read-along: what is said, the timeline the voice lengthens, the zoom), `tools/report/page.html` (the page's own timeline, `window.teleprompt`), `tools/voice/voice.py` (the narrator: `track`, `hear`, `mux`), `tools/report/check.py` (the film looked over by a program), `tools/report/everything_read_figs.py` (this report's animated diagrams and its simulation); `docs/film-directive.md`, "The read-along" and "The words"; `~/.claude/CLAUDE.md`, the rules for every project on this computer; this report's read-along, `output/youtube/everything-read/everything-read-read-along.mp4`. The report before it: *A Voice for Every Film* [1].

## Abstract: TL;DR, Question, Summary

!html(everything-read/seal.html)

**TL;DR.** A lab report's page is now its own YouTube video: read aloud in one voice as it scrolls, every word a person would read, every film on it zoomed to full screen and played in its own voice, nothing timed by hand. It is the standard for every report from today.

**Question.** Can a lab report become a spoken film of itself, made by one command with every word read and every film inside it played up close, and is it good enough to be the standard?

**Summary.** Yes. The read-along of *The Endless Siege* is 17:38: 34 of its page's 35 blocks read (1,669 words) and both its films' captions, each film zoomed to full screen and played in its own voice, made in about ten minutes on this Mac with no storyboard. Whisper heard 6.1 % of its words wrong. The format had four faults on its way here, and each was fixed in code so it stays fixed: a silent end, a peak over the loudness limit, a doubled picture during the zoom, a quarter of the page left unread. This report follows the new form Paul set for every video for YouTube, on every project: this summary first, then the video, then the argument three times, from a five-year-old to an engineer, two animated diagrams to each paragraph, then the test data and the simulation. Its own read-along is about thirty-three minutes long and plays, inside it, a read-along of another report, inside which that report's film plays.

!html(everything-read/films.html)

**Abstract.** If you are hearing this sentence, you are inside the thing this report describes. A lab report's page is filmed as it is read aloud: the page scrolls as the words go, in one voice, at the pace the voice sets, and when the reading reaches a film, the view closes on the film until it fills the screen, the film plays with its own voice, and the view opens back onto the page. On 6 December Paul heard the first one and said its timing was perfect; he asked for the film to be zoomed to, for everything to be read, and for the format to be the new standard, and then for every video for YouTube, on every project on this computer, to come with a lab report in a fixed form. This report describes the format three times, at three depths, with animated UML diagrams from the outside in; measures its effects on the report it was first made for (*The Endless Siege* [2]); records the rules Paul added the same evening; and is itself read along by the method it describes.

*Index Terms*: text to speech, read-along, teleprompter, video zoom, UML, documentation as film, self-reference.

## I. What was asked

**The request came in six messages, each after seeing the last result.** Paul's words are quoted corrected for spelling and grammar, as the directive now requires (Section VII).

| Paul, 6 December | What it became |
|---|---|
| "Play the endless kit, and make the read-along with voices, please." | the page's read-along spoken in its report's voice; *endless* first [1] |
| "Almost perfect. When it does the video that scrolls the text while speaking it, its timing is perfect. Good job. What I want fixed is to zoom in, or set the video that is playing to full screen in the recording: a zoom-to-full effect, then back to normal, continuing like it does." | the zoom (Section V) |
| "This format: describe it. Write a lab report about the effects of this lab report, and reading the lab report, and reading the videos in the video, and progress and review: everything being read. This should be the new standard. Write the directive, and the lab report about doing it. Also make a video about doing just this. Be meta." | everything read (Section IV); this report; the directive's "The read-along"; this report's own read-along (Section VIII) |
| "Also write into the directive to correct Paul's grammar and spelling in all documents. The output presented should be corrected, proper English with US spelling. Always." | the directive's "The words" (Section VII) |
| "Apply this computer-wide: every time we make YouTube, it should include our lab reports written IEEE style, with two diagrams per paragraph, animated and multi-pass, starting with ELI5 for laymen, to the technical engineer with formulas. Then show test data and simulations. Show the summary up front, with the title: TL;DR, Question, Summary, then the video. Von Glurt Approved. I want it a bit animated, with UML showing outside in: the big picture, then drill down." | `~/.claude/CLAUDE.md`; this report's form: the seal, the summary, the passes (Section II), the test data and simulation (Section VI) |

## II. Three passes: for a five-year-old, for everyone, for the engineer

**Like you are five.** A grown-up writes down what they found out, and then the computer reads it to you, out loud, while the page moves up so the words you hear are the words you see; when it comes to a little movie in the page, the movie grows until it fills the whole screen, plays with its own voice, and then shrinks back into its place, and the reading goes on (Fig. 1, Fig. 2).

!html(everything-read/pass1.html)

**For everyone.** Three people use a read-along, and the outermost diagram, UML's use cases [6], is theirs: Paul writes the report; the narrator, a synthetic voice on this Mac, reads it aloud and is then heard back by a speech recognizer to catch what it said badly; the viewer watches, and sees every film on the page up close (Fig. 3). One level in is what happens to each block of the page in turn, a flow with four roads: words are said while the page waits for them; a figure is held while its caption is read; a film has its caption said, is zoomed to, plays in its own voice, and is zoomed away from; and at the end the picture holds three seconds and stops (Fig. 4).

!html(everything-read/pass2.html)

**For the engineer.** Two levels in are the parts (Fig. 5): the page's own `timeline()` in headless Chrome gives the blocks in order with their words; `teleprompt.py` says each block (`said()`), has `voice.py` speak and measure it on Kokoro-82M on the GPU through MLX or tiny-voca on the CPU through ONNX Runtime, lengthens the timeline (`spoken_timeline()`), and has FFmpeg slide a crop down one photograph of the page and close the view on each film with `perspective`; `voice.py` lays the lines into one track, levels it and joins it to the picture. The innermost level is time (Fig. 6). A block lasts d = max(d_page, 0.25 + s + 0.5) seconds, where d_page is the page's own reading time at 180 words a minute and s is the measured length of its spoken words. The zoom's progress is u(t) = min(clip((t − t_in)/Z), clip((t_out + Z − t)/Z)), with Z = 0.9 s, t_in when the view begins to close and t_out when it begins to open; it is eased as e(t) = u²(3 − 2u), which has no jolt at either end; and the four corners of the source that land on the frame's corners are C(t) = (1 − e)F + eR, where F is the frame and R the film's rectangle widened to the frame's shape. The film at full size fades in over 0.3 s after the view lands and out before it opens, so the two pictures of the film are never both moving.

!html(everything-read/pass3.html)

## III. The format, described

**A read-along is a report's page, filmed as it is read aloud.** What a viewer sees is the page itself at 1280 × 720, light as the page is, scrolled so that the words being heard pass a reading line a third of the way down the screen. What a viewer hears is one voice, the report's, from the narrator's rotation. Nothing is laid over the page but the films it plays. In the order a viewer meets them: the title, the byline and the credits line; each block, read as it scrolls past the reading line; each figure, held for a look, with its own caption read when it carries one; each film, its caption said, zoomed to, played, zoomed from; the references, without their web addresses; and the end, three seconds after the last word.

**One timeline, the page's own, lengthened by the voice.** The page already knew how to read itself: its Read along button walks its blocks in order, gives each its reading time at 180 words a minute, holds each figure for a look, and plays each film to its end. The read-along asks headless Chrome for that timeline and for the words of each block beside it, holds the two to each other (by count, and by where each read ends; if the page's code changes, the read-along stops rather than read out of step), speaks every block, measures it, and makes its stretch of scroll as long as the words take, never shorter than the page's own pace.

## IV. Everything read

**The first read-along left a quarter of the page to the eye; this one leaves only what no one reads aloud.** On *endless*, the first version spoke 26 of the page's 35 blocks (1,166 words) and left tables, the credits line, the companions and the references silent. Paul asked for "everything being read". It now speaks 34 of 35 blocks (1,669 words) and both films' captions; the one block left to the eye is the companions' list of files.

| Block | How it is said |
|---|---|
| Title, byline, credits line | as written |
| Companions | left to the eye: a list of files is not read aloud |
| Heading | without its Roman numeral |
| Paragraph, list item, quotation | as written; a citation mark dropped |
| Table | row by row: the row's name, then each cell after its column's heading |
| Figure | held for a look; a caption it carries read while it is held |
| Film or animated diagram | its caption said, less what is true only on the page ("no sound"); then zoomed to |
| Code | left to the eye |
| Reference | its number and its words, without "Available:" and the address |

**A table is read the way a person reads one aloud.** Table I of *endless* has three columns, Value, Now and Why; its first row is said "endless, Now: a file switch (P5 has it), Why: the stages done, the run goes on to its time." The headings repeat in every row, which is how a listener who cannot see the table keeps their place.

**The marks a page has and a voice does not are said as words**: the abbreviation of "figure" in full, a path as its words ("tools voice run"), a dot or a dash between phrases as a pause, a minus sign as "minus", a unit of seconds and a multiple in full, a number sign as "number", struck-through text without its marks, and a formula as an engineer reads one aloud ("the larger of", "equals", "squared", "over"). Codes and project words are the narrator's own business, as before: M0083 is spelled out, treadcore is "tread core". `teleprompt.py PAGE --lines` prints all of it before anything is rendered.

## V. The video in the video

**The view closes on the film; the film is not pasted over the page.** A film on the page is a rectangle about 490 pixels wide; the zoom is one move of the view from the whole frame to that rectangle, made by FFmpeg's `perspective` filter [4] from four corners that move by fractions of a pixel each frame (Fig. 6's C(t)), so it does not jitter as whole-pixel crops do. The page, the film's poster and the film itself grow together, because they are one picture.

**A film is sharp at full screen because it is played twice.** The film on the page, enlarged two and a half times, is soft; so the film is also laid over the whole frame at its own size, faded in once the zoom has landed and out before it opens. The first test did both fades while the view was still moving, and showed a double image; now the change is made only while the view is still (Fig. 7).

![Nine moments of a twelve-second test of the zoom: closing on the poster, landed, the film sharp at full screen, its last frame held, opening back onto the page](everything-read/zoom.png)

*Fig. 7. The zoom, tested on six seconds of the endless film: closing on the poster, landed, the film sharp at full screen, its last frame held, opening, and the page again.*

**A film plays with its own voice.** A report's film is silent on its page and spoken in its YouTube kit; where the kit was spoken and is the film's length, its narration is laid under the film where the read-along plays it. A film that carries its own sound, like the video at the top of this report, is played with that sound. An animated diagram has none, and plays in silence after its caption is said.

**This report's video is a read-along.** At its top is forty-six seconds of the read-along of *endless*: the page being read, the view closing on the endless film, the film in its own narration, the view opening, the reading going on. This report's own read-along plays it where the page shows it, zoomed to full screen: a read-along inside a read-along, inside which a third film plays, a strange loop of the kind Hofstadter drew [7]. Three voices are heard at three depths: this report's, the endless report's, and the endless film's, which is the endless report's voice too, because a report and its film share one.

## VI. Test data and simulations

**The test data: every pass of the endless read-along**, at 1280 × 720 and 15 frames a second, from the same page, each heard back by Whisper base [5] and looked over by `check.py`.

| Pass | Length | Spoken | Size | Heard wrong | Found |
|---|---|---|---|---|---|
| first | 17:05 | 26 of 35 blocks, 1,166 words | 23.7 MB | 5.6 % | 16 s silent at the end; peaks at +1.0 dB |
| the end trimmed, peaks limited | 16:46 | the same | 23.6 MB | 5.6 % | a page film called frozen that is playing |
| everything read, films zoomed to | 17:38 | 34 of 35 blocks, 1,669 words, 2 film captions | 31.1 MB | 6.1 % | 13 s still at the end while the last references are read |

**The simulation is the film's own plan.** Before a frame is drawn, the read-along is laid out in full: every block's measured words, every figure's hold, every film's zoom, and where the page stands at every second. Fig. 8 draws that plan for *endless* from the same functions the film is rendered from, so it is not a model of the read-along but the read-along before its pictures. Its shape is the format's: a steady descent while the page is read, steps where a figure or a heading is passed, and a long level stretch, from 2:27 to 7:12, where the page stands still while the two films play at full screen.

![The endless read-along's plan: where the page stands at each second, colored by what is happening](everything-read/sim.png)

*Fig. 8. The read-along of The Endless Siege, simulated before a frame was drawn: the page's position against time; blue while words are read, yellow while a film is zoomed to; a tick for each of the 38 lines the voice says.*

**The result, seen.** `check.py film --sheet` draws thirty moments of the finished film, one every 35 seconds (Fig. 9): the page from its title down, the endless film and the trial at full screen, the page again, the references.

![The endless read-along at thirty moments](everything-read/sheet.jpg)

*Fig. 9. The read-along of The Endless Siege at thirty moments: the page from its title, both films at full screen, the references.*

**Its effects.** A viewer hears the report at the voice's own pace, about 154 words a minute while words are being read; the page's 180 is the least it waits. The cost is the machine's, not a person's: about ten minutes on this Mac for a seventeen-minute film, most of it the encoder. That is what makes it a standard rather than an occasion. The drawn film keeps its place: it is the read-along's best figure.

## VII. The words, corrected

**Paul's words are now quoted corrected.** Until this evening the reports quoted him as he typed, with every slip kept ("gaunlet", "infinatly", "readlong"). He asked that his grammar and spelling be corrected in all documents, and that what is presented be correct English with US spelling, always. The directive's "The words" and the rules for every project on this computer say how: every document in correct English with US spelling; Paul's words quoted with spelling, grammar, capitalization and punctuation fixed and his meaning, order and voice kept; no number, name or decision changed by a correction; code left as it is spelled; an older document corrected when it is next edited.

| As typed | As quoted |
|---|---|
| "make readlong with voices please" | "Make the read-along with voices, please." |
| "this this format . describe it." | "This format: describe it." |
| "write into the directive to correct pauls grammer and spelling" | "Write into the directive to correct Paul's grammar and spelling" |
| "apply this computer user wide, everytime we make youtube" | "Apply this computer-wide: every time we make YouTube" |

**The directive itself was the first document corrected**: its British spellings ("colour", "licence", "spelt", "round what") are now American and its quotes corrected; so were *A Voice for Every Film* and the comments written with it.

## VIII. Reading this report

**This report was read along by the method it describes, and the numbers here are from the pass before the one you may be watching.** A read-along's length is measured after it is made, and a report that states its own read-along's length changes that length by stating it. So the report was written, read along, measured, and the numbers below written in; then it was read along again, a few seconds longer for these sentences.

| | |
|---|---|
| Voice | tiny-voca's newsreader (`tinyvoca:nm2`), the next in the rotation, so this report is not read in the voice of the one it plays; 148 words a minute while it reads, against Kokoro's 154 on *endless* |
| Blocks | 65 of the page's 66 (the companions left to the eye), the seal's caption, three figures' captions and seven films' captions: 76 lines, 4,251 words |
| Length | 32:53 at 1280 × 720, 64.5 MB, -16.1 LUFS, peaks at -4.3 dBFS, no line late |
| Films | the video at the top, and the six animated diagrams, each zoomed to |
| Heard wrong | 4.5 % of words; eight lines over a quarter, nearly all names: Richeson (heard "Rickerson", Whisper's ear more than the voice), Von Glurt, orrery (said "ory" by this voice), FFmpeg |
| Found | five still stretches: three figures held while long captions were read, the video's long caption before its zoom, the references at the page's end. For this pass the captions were shortened, two captions whose italics showed as stars on the page were mended, and FFmpeg is said "F F M peg" |

**Inside this report's read-along, the reading stops seven times**: six times for its diagrams, which play in silence, and once for the video at the top, in which another voice reads another report and stops for its own film. And once it does not stop at all: here, where the sentence you are hearing is the sentence on the reading line.

## IX. Progress and review

**Progress, in order**, on 6 December: the narrator made a dependency of every export to YouTube [1]; the endless kit spoken; the first read-along, which left tables and references to the eye; its silent end trimmed and its peaks limited; the zoom, tested on six seconds and fixed for doubling; everything read; the directive rewritten with the read-along as the standard and the words corrected; the rules for every project on this computer; this report, its animated diagrams and its simulation; its read-along.

**Review, as the format now does it every time:**

| Check | Before or after | What it caught today |
|---|---|---|
| `teleprompt.py PAGE --lines` | before | strike-through marks, "#1", a minus sign, "× 3", "900 s", "4x"; a listing that crashed before printing the films' captions |
| stills of every diagram | before | text that faded out instead of in, a label under a box, a loop drawn over a title, a formula into its note |
| frames at the zoom | after a test render | the double image during the fades |
| `tools/voice/run hear` | after | the lines it could not hear (Section VI) |
| `check.py film --sheet` | after | the silent end; a small film called frozen while it plays; the last references read while the page stands at its end |
| loudness (`ebur128`) | after | a peak at +1.0 dB, now held under -2 dBFS in every film |

## X. The standard

**Every lab report from 6 December 2026 on is published as its read-along**, by the directive (`docs/film-directive.md`, "The read-along"), which keeps the drawn film of the older one [3]: build the page; print what will be said and read it; render the read-along into `output/youtube/NAME/`; hear it; check it with a contact sheet and look at the sheet and at each zoom; say what was found. When a drawn film is made, the read-along is made after its kit, so the film plays in it with its voice. **On every project on this computer** (`~/.claude/CLAUDE.md`), a video for YouTube comes with its lab report in IEEE style, in this report's form: the Von Glurt seal, TL;DR, Question and Summary, then the video; the argument in three passes from a five-year-old to an engineer with the formulas, two animated diagrams to each paragraph, in UML from the outside in; then the test data and the simulations. Everything is presented in correct English with US spelling.

## XI. What is open

- **Two diagrams to a paragraph is kept for the passes.** This report gives two animated diagrams to each paragraph of its three passes (six in all); the paragraphs of its other sections carry tables, figures of data, or none. If Paul means every paragraph of a report, the other sections need about forty more.
- **The older read-alongs and reports.** Only *endless* and this report have read-alongs, and only this report has the new form; every other report gets them when it is next touched, or all at once when asked (about ten minutes of machine time each for the read-along; the diagrams are a person's and a session's work).
- **The older documents' words.** The British spellings and uncorrected quotes of the reports before 6 December stay until each is next edited, or a correction of all of them is asked for.
- **The page's own Read along button** does not speak or zoom; it is the reader's tool, and the voice is the video's.
- **The bundle player** (`--bundle`) is still silent and does not zoom.
- **The checker's still-picture test** calls the page at its end still while the last references are read; the picture is still and the voice is not. A reading mark that moves with the voice there would answer it.
- **A sentence the voice cannot say**, a code the lexicon does not know, is still found only by `hear`, after the render.

## References

[1] P. Richeson and Claude Code, "A Voice for Every Film," orrery `docs/voice-lab-report.md`, 6 December 2026.

[2] P. Richeson and Claude Code, "The Endless Siege," orrery `docs/endless-lab-report.md`, 3 December 2026.

[3] P. Richeson and Claude Code, "A Film Beside Every Report," orrery `docs/film-lab-report.md`, 13 November 2026.

[4] FFmpeg developers, "perspective," FFmpeg Filters Documentation. Available: https://ffmpeg.org/ffmpeg-filters.html#perspective

[5] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust speech recognition via large-scale weak supervision," in *Proc. ICML*, 2023.

[6] Object Management Group, "Unified Modeling Language, version 2.5.1," OMG formal/17-12-05, 2017.

[7] D. R. Hofstadter, *Gödel, Escher, Bach: An Eternal Golden Braid*. New York: Basic Books, 1979.
