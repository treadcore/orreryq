# A Voice for Every Film: Three Small Engines on an M1, Captions Spoken at Their Own Seconds, Moves Called in Full, and a Dependency for Every Export

*Paul Richeson · Lab Report — IEEE Format · 6 December 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code (Claude Opus 5.5) as the team pair. Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and treadcore.

Companions: orrery `tools/voice/voice.py` (the narrator), `tools/voice/setup.sh` and `tools/voice/run` (`make voice`, and how the plain scripts reach it), `tools/voice/pyproject.toml` and `uv.lock` (its own Python), `tools/voice/lexicon.tsv` (how orrery's words are said); `tools/report/film.py` (`voiced`, and every lab report's kit spoken), `tools/report/parliament_film.py` (the moves called), `tools/montage.py` (the crucible montage and trailer narrated); `docs/voices.json` (the rotation's ledger); the directive, `docs/film-directive.md`, "The voice" and "A montage".

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(voice/form/seal.html)

**TL;DR.** Three small engines speak orrery's films on the M1: Kokoro-82M and KittenTTS nano on the GPU through MLX, at 8 and 14 times real time, and tiny-voca-english on the CPU at 55 times. Each caption is spoken from its own second and fitted to its room, so a film keeps its length; a card or a chess move holds until its words are said, and no export goes out silent.

**Question.** How can orrery's silent films be given a voice on the Mac, spoken at their own seconds, for every export to YouTube?

**Summary.** Every film orrery had made was silent. Measured on an M1 with 16 GB, three engines were kept: tiny-voca-english on the CPU through ONNX Runtime at 55 times real time (CoreML refused it on every compute unit), and KittenTTS nano at 14 times and Kokoro-82M at 8 times on the GPU through MLX; on MLX's CPU device, KittenTTS did not finish one sentence in five minutes. None of them reads a code, so the narrator spells a code first. The films are timed at 150 words a minute and deliver 124 to 136; the voices' own paces run from 123 to 198, so each caption is sped up or eased to fit its room. The first spoken kit, *endless*, placed 40 captions in its film of 183 s, the latest 1.85 s late, at −16.6 LUFS, with 5.3 % of its words heard wrong by Whisper. A Parliament Chess test film of 43.5 s called every move in three voices with no line late, at the cost of chess films three to four times longer. The first spoken read-along, *endless*'s page, ran 16 minutes 46 seconds with no line late. `make voice` sets the narrator up, in 55 s with the models present, and every export asks for it first.

!html(voice/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 8 December 2026.** Later work changed parts of this story. The same day, 6 December, *Everything Read* made the read-along read everything a person would read aloud, tables row by row and the references too (34 of *endless*'s 35 blocks, 1,669 words, where Section VIII's first spoken read-along said 26), and zoom each film to full screen; Section VIII's last paragraph points to it. On 7 December the directive's "Three voices" gave every read-along three voices from the rotation, the report in its own, every table in a second and every figure's and film's caption in a third, all three kept in the ledger under the report's name, where rule 2 of Section IV gives a film one; *How to Use Orrery*, 7 December, says the same of the page's Read aloud button. The read-along's bundle is still silent, as Section X says (*Everything Read*, Section XI).

<!-- /form:update -->

**Abstract.** Every film orrery has made was silent ("Sound. There is none," says the report that set the films going [10]). Nineteen lab-report films, the crucible montages and trailers, Parliament Chess's montage, trailer and generation reels: each one's narration scrolls in a corner for whoever reads it aloud, and nobody did. On 6 December Paul asked for a small text-to-speech model on the Mac's GPU, heard four of them, and then asked for them in the films: "It would be nice to have these recorded and use a rotation of voices", for every export to YouTube, "for Parliament Chess too (and use voices to call the moves, fully annotated)". This report sets down what was measured and what was built. **Three engines are used**, chosen by measurement on the M1: Kokoro-82M and KittenTTS nano run on the GPU through MLX, at 8 and 14 times real time once warm, and tiny-voca-english, which CoreML cannot compile, runs on the CPU at 55 times real time. **A film keeps its lengths**: each caption is spoken from its own second, and a voice is sped up or eased to fit the room before the next one. A card is the other way round and holds until its words are said, as does a move in Parliament Chess, whose calls are spoken and measured before a frame is drawn. **The voice is a dependency, not an option**: `make voice` sets it up once, every export asks for it before it starts, and nothing is put in `output/` silent. **The read-along speaks too**: a report's page is read aloud block by block in its report's voice, and the scroll waits for the words. The page films stay silent, under their 15 MB.

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Our computer makes little movies about what it finds out, but the movies were always quiet: the words just slid by in a corner, and nobody read them out. Paul asked for voices. Now three small talking programs live on the Mac, and they take turns: each movie gets its own voice and keeps it. The voice reads each line of words just when it shows up; if it talks too slowly, it hurries a little, and if it is too quick, it slows down a little, so the movie stays the same length. In the chess movies, every move is said out loud, and the board waits until the voice has finished. No movie goes out to YouTube without its voice, and a report's page can now read itself to you as it scrolls. (Figs. P1 and P2.)

!html(voice/form/pass1.html)

**For everyone.** Every film orrery made was silent: its narration scrolled in a corner for whoever would read it aloud. On 6 December Paul asked for a small text-to-speech engine on the Mac's GPU, heard four, and asked for them in every film for YouTube, in a rotation of voices, with every Parliament Chess move called. Three engines were measured and kept: Kokoro and KittenTTS on the GPU, tiny-voca on the CPU. A narrator in its own Python reads the captions the film already wrote, in the film's own voice from the rotation, a code spelled out first. Each caption is spoken from its own second and sped up or eased to fit before the next, so a film keeps its length; a card, or a chess move, holds until its words are said. Whisper listens back for words said wrong, and `make voice` makes the narrator a dependency: nothing goes out silent. (Figs. P3 and P4.)

!html(voice/form/pass2.html)

**For the engineer.** The narrator, `tools/voice/voice.py`, runs in its own uv environment; `film.py` knows only its verbs. An engine's speed is its real-time factor, x = S ÷ W, where S is the seconds of speech made and W the wall-clock seconds taken: tiny-voca, 9.8 ÷ 0.178 ≈ 55 on the CPU; Kokoro, 9.2 ÷ 1.1 ≈ 8 on the GPU. A caption is fitted to its room: v = min(H, max(L, a ÷ (0.94 × r))), where v is the speed, a the line's length at its own pace, r the seconds to the next caption (at least 0.3), and H and L the narrator's MAX_SPEED and MIN_SPEED; within 0.04 of 1 it is said as it is, and a line that still does not fit starts late. A film's delivered pace is p = 60 × N ÷ T, for N words in T seconds: *endless*, 377 in 183, gives 124. The track is leveled to −16 LUFS and limited under −2 dBFS. (Figs. P5 and P6.)

!html(voice/form/pass3.html)

<!-- /form:passes -->

## I. What was asked, in order

<!-- form:map1 -->

!html(voice/form/map1.html)

<!-- /form:map1 -->

**The request grew in six steps, and each one changed the design.** *[Correction, 8 December 2026: The table below lists seven of Paul's requests, one a row, from "A GPU-accelerated M1 Mac" to "Play the endless kit", not six.]*

| Paul | What it became |
|---|---|
| "A GPU-accelerated M1 Mac with a recent mini TTS speech file. For example ... KittenTTS ... or maybe tiny-voca-english ... What can you install to get this, and accelerated?" | three engines installed and measured (Section II); the accelerated road turned out not to be the obvious one |
| "Can you get it, and do a test?" | a test sentence through each engine, transcribed back by Whisper |
| "Say the alphabet spelled as a word." | Kokoro said nearly nothing: a word it cannot find is dropped in silence (Section V) |
| "I like the voices. They all sound nice. Give me some Tibetan wisdom: one sentence each, with a pause between." | four sayings in four voices from three engines: the rotation's first draft |
| "In the orrery ... Can we apply this speaking? The text of the video, I believe, runs at 110 wpm ... The text scrolls like a teleprompter. Also, it would be nice to have these recorded and use a rotation of voices." | the films' paces read from the code (Section III); the narrator (Section IV) |
| "Write a lab report and modify the directive for how to create a montage video ... Make it a build dependency, and add the configuration steps to the setup ... all YouTube export videos, for Parliament Chess too (and use voices to call the moves, fully annotated)." | this report; the directive's "The voice" and "A montage"; `make voice`; the calls (Section VI) |
| "Play the endless kit, and make the read-along with voices, please." | the page's read-along spoken in its report's voice (Section VIII) |

<!-- form:s1 -->

!html(voice/form/s1.html)

<!-- /form:s1 -->

## II. The engines, measured on an M1

<!-- form:map2 -->

!html(voice/form/map2.html)

<!-- /form:map2 -->

**On a model this small the GPU is not the fast road; on a model of 82 million weights it is the only one.** The machine is an M1 with 16 GB and macOS 26.7. Kokoro-82M [1] and KittenTTS [4] run through mlx-audio [2] on Apple's MLX [3]; tiny-voca-english [5] runs through ONNX Runtime. Each engine read the same sentence, warm, with the first call (which compiles Metal kernels) measured apart.

<!-- form:s2 -->

!html(voice/form/s2.html)

<!-- /form:s2 -->

| Engine | Size | Runs on | First call | Warm | Speed |
|---|---|---|---|---|---|
| tiny-voca-english (ONNX) | 4.5 M weights | CPU | 0.38 s | 178 ms for 9.8 s of speech | 55× real time |
| KittenTTS nano 0.8 (MLX) | 15 M | GPU | 2.2 s | 897 ms for 12.7 s | 14× |
| KittenTTS mini 0.8 (MLX) | 80 M | GPU | 3.7 s | 2.3 s for 11.2 s | 5× |
| Kokoro-82M (MLX, bf16) | 82 M | GPU | 6.5 s | 1.1 s for 9.2 s | 8× |

**tiny-voca has no GPU road.** ONNX Runtime 1.32 on macOS ships the CoreML execution provider [6], and it refused the model on every compute unit (GPU, Neural Engine, all), each with the same `narrowing_error`: the graph's attention and prosody stacks have unbounded dimensions, and CoreML's compiler will not take an unbounded dimension. It does not need one. Its card claims 322× on four threads of some other machine; the M1 gives 43× to 59× depending on threads, and 34× on one.

<!-- form:g1 -->

!html(voice/form/g1.html)

<!-- /form:g1 -->

**MLX does run on the GPU, and it is the whole of the speed.** KittenTTS nano, told to use MLX's CPU device, did not finish one sentence in five minutes, and the run was stopped before Kokoro's turn; on the GPU the sentence takes about a second. A first call in a fresh environment took 34 s once (the Metal kernels compiling) and about 6 s in every new process after, which is why the narrator speaks a whole film in one process and caches every line.

<!-- form:g2 -->

!html(voice/form/g2.html)

<!-- /form:g2 -->

<!-- form:b1 -->

!html(voice/form/b1.html)

<!-- /form:b1 -->

**Every engine reads chess squares and ordinary numbers; none reads a code.** Each read five sentences, and Whisper base [7] wrote down what it heard:

<!-- form:g3 -->

!html(voice/form/g3.html)

<!-- /form:g3 -->

| Said | Kokoro | tiny-voca | KittenTTS |
|---|---|---|---|
| "M0083 scored 0.843 against the champion." | "M83 scored 0.843 …" | "M0083 scored 0.843 …" | "MZN 83 scored 0.843 …" |
| "The knight on g1 goes to f3, check." | "… on G1 goes to F3, check." | the same | the same |
| "abcdefghijklmnopqrstuvwxyz." | 2.5 s of something else | a confident paragraph of nonsense | eight invented words |

The first row is the narrator's rule 3 (Section IV): a code is spelled before an engine sees it.

<!-- form:g4 -->

!html(voice/form/g4.html)

<!-- /form:g4 -->

## III. The pace: 110, 150, and what a viewer hears

<!-- form:map3 -->

!html(voice/form/map3.html)

<!-- /form:map3 -->

**Nothing in orrery runs at 110 words a minute.** Paul remembered 110; the code says three paces, each with its reason.

<!-- form:s3 -->

!html(voice/form/s3.html)

<!-- /form:s3 -->

| Pace | Where it is set | What it times |
|---|---|---|
| 150 | `film.py` `Timeline(wpm=150)`; all 19 storyboards' `"wpm": 150` | a lab report's narration: a scene is its words at 150, a breath of 0.8 s before and 1.8 s after |
| 170 | `parliament_film.py` `READ_WPM` | Parliament Chess's captions, "read, not heard" |
| 180 | `page.html` `WPM`; `teleprompt.py --wpm` | the page's read-along and the page films |

**What a viewer of a lab report's film gets is 124 to 136 words a minute**, words divided by length, because of the breaths and the scenes held longer for their pictures: *endless* 377 words in 3:03 (124), *process* 1,671 in 12:44 (131), *hearth-house* 1,050 in 7:44 (136). That is the number nearest the 110 remembered, and it is the one the voice has to live in.

<!-- form:g5 -->

!html(voice/form/g5.html)

<!-- /form:g5 -->

<!-- form:b2 -->

!html(voice/form/b2.html)

<!-- /form:b2 -->

**The voices' own paces bracket 150**, which is why a film keeps its lengths. On the 56 words of *process*'s cold open: Kokoro's English woman 198 words a minute, its American woman 181, its English man 177, its American man 166; tiny-voca's assistant and newsreader 155, its storytellers 148 and 123; KittenTTS 132 to 135. The slowest needs 1.22 times to keep up, the fastest leaves silence.

<!-- form:g6 -->

!html(voice/form/g6.html)

<!-- /form:g6 -->

## IV. The narrator

<!-- form:map4 -->

!html(voice/form/map4.html)

<!-- /form:map4 -->

**It lives in its own Python so that `tools/` does not.** The film scripts are plain Python on the standard library, run by whatever `python3` is first; MLX, ONNX Runtime and the phonemizers are 1.4 GB. So `tools/voice/` is a uv project with a lockfile, and the scripts reach it through `tools/voice/run`, a shell line that runs `voice.py` in that environment from anywhere. `film.py` knows only the verbs.

<!-- form:s4 -->

!html(voice/form/s4.html)

<!-- /form:s4 -->

**Its rules are five, and they are at the head of `voice.py`:**

1. **The words are the film's.** It reads the captions the film already wrote, or a card's words, or a move. There is never a second script.
2. **One voice a film, in rotation.** Ten voices from three engines, a woman and a man by turns. A film takes the next when it is first voiced and keeps it; `docs/voices.json` is the ledger. Parliament Chess takes three.
3. **Said as a person says it.** Cue marks and Markdown are removed, a project word is replaced from `lexicon.tsv`, and a code is spelled: `M0083` becomes "M zero zero eight three", `g012` "G zero one two".
4. **Recorded.** `narration.wav` and `narration.json` beside every voiced film: the voice, the model and its revision, every line's second, speed and lateness.
5. **The same every time.** Each model is pinned to a revision, downloaded by `make voice` and read offline after; a line is cached by its voice, revision, speed and words.

<!-- form:g7 -->

!html(voice/form/g7.html)

<!-- /form:g7 -->

<!-- form:b3 -->

!html(voice/form/b3.html)

<!-- /form:b3 -->

**A caption is fitted to its room**, the seconds from its start to the next caption's:

```python
def fitted(vid, text, room):
    """A line spoken to fit `room` seconds if it can: sped up to MAX_SPEED, or eased down to MIN_SPEED to fill."""
    a = clip(vid, text)
    said = a.size / SR
    target = max(room, 0.3) * 0.94
    speed = min(MAX_SPEED, max(MIN_SPEED, said / target))
    if abs(speed - 1.0) < 0.04:
        return a, 1.0
    return clip(vid, text, speed), speed
```

<!-- form:s5 -->

!html(voice/form/s5.html)

<!-- /form:s5 -->

A line that still does not fit starts late rather than over the next, and the record says by how much. The track is leveled to -16 LUFS by FFmpeg's EBU R 128 filter [8], its peaks held under -2 dBFS by a limiter, and joined to the picture as AAC at 48 kHz without encoding the picture again.

<!-- form:g8 -->

!html(voice/form/g8.html)

<!-- /form:g8 -->

<!-- form:b4 -->

!html(voice/form/b4.html)

<!-- /form:b4 -->

**`hear` is the still of the sound track.** Kokoro dropped "M0083"'s zeros and the alphabet without a sound, and a narration cannot be checked by watching a film at speed. So Whisper listens to each line's stretch of the track and the words it writes are scored against the words given, numbers said either way.

<!-- form:g9 -->

!html(voice/form/g9.html)

<!-- /form:g9 -->

## V. A lab report's kit, spoken

<!-- form:map5 -->

!html(voice/form/map5.html)

<!-- /form:map5 -->

**Every lab report's kit is spoken through one function.** `film.youtube` writes the kit's captions as before, then `voiced` reads them back into the film: `voice_ready` first (nothing is written if the narrator is missing), `narrate`, `mux`, and a line in the description saying whose voice it is and that no person spoke it. Every `NAME_film.py` reaches `film.youtube`, so each of the eighteen kits in `output/youtube/` is spoken the next time it is made.

<!-- form:s6 -->

!html(voice/form/s6.html)

<!-- /form:s6 -->

**The first was *endless*, 3:03**, read by Kokoro's American woman, the first in the rotation:

<!-- form:g10 -->

!html(voice/form/g10.html)

<!-- /form:g10 -->

| | |
|---|---|
| Captions | 40 |
| Spoken | 138 s of a 183 s film |
| Sped up / eased | 17 / 18 |
| Latest start | 1.85 s late, one caption |
| Loudness | -16.6 LUFS integrated, peak -4.4 dBFS |
| Made in | 40 s the first time; 8 s again, every line cached |
| Heard | 5.3 % of words wrong overall; three lines over a quarter |

The three were short titles: "the endless siege" heard as "the nlicage", "the stages first" as "the state is first", "the first trace" as "the first race". The first is a fault worth a lexicon line or a new word; the other two are Whisper base on two seconds of speech.

<!-- form:g11 -->

!html(voice/form/g11.html)

<!-- /form:g11 -->

## VI. Parliament Chess: every move called

<!-- form:map6 -->

!html(voice/form/map6.html)

<!-- /form:map6 -->

**A move is said in full**, from the recording alone (`call`): the move number on White's turn, the side, the piece — a crowned one named by what it was born as, a dethroned King as what it is now —, from and to, what it takes, en passant, a promotion, check or mate, and a Writ by its candidate. From a gauntlet game of the first generation, as `parliament_film.py calls` prints it:

```text
  29  Qxc3     15. White, Queen c4 to c3, takes the pawn.
  30  W@Ng8    Black files a Writ for the g8 Knight.
  32  Kf8      Black, the crowned Knight g8 to f8.
  50  Kc8      Black, the crowned pawn b7 to c8.
  53  Qc8#     27. White, Queen c6 to c8, checkmate.
```

<!-- form:g12 -->

!html(voice/form/g12.html)

<!-- /form:g12 -->

**Three voices**: the narrator reads every card and caption and each count's verdict as the board turns; White's caller and Black's call their own side's moves. A viewer learns the voices as they learn the colors.

<!-- form:s7 -->

!html(voice/form/s7.html)

<!-- /form:s7 -->

**A move holds as long as its call.** The film is laid out once to learn every line it will say; the lines are spoken and measured in one batch (`Voices.measure`, cached); the film is laid out again with each beat as long as its words, and only then drawn. Seven plies of that game around its election, with a cold card, made a test film:

<!-- form:s8 -->

!html(voice/form/s8.html)

<!-- /form:s8 -->

| Beat | Length | Said |
|---|---|---|
| ply 28 | 2.80 s | "Black, King c8 to b8." |
| ply 29 | 4.22 s | "15. White, Queen c4 to c3, takes the pawn." |
| ply 30 | 3.02 s | "Black files a Writ for the g8 Knight." |
| the count | 10.52 s | "Contested Coronation: the g8 Knight is King; White gains a Writ" |
| ply 32 | 3.44 s | "Black, the crowned Knight g8 to f8." |

43.5 s in all, 1,043 frames drawn in 34 s, nine lines placed in three voices with none late, and Whisper heard 6.6 % of the words wrong: "Knight" as "night" and "pawn d" as "pondy".

<!-- form:g13 -->

!html(voice/form/g13.html)

<!-- /form:g13 -->

<!-- form:b5 -->

!html(voice/form/b5.html)

<!-- /form:b5 -->

**The cost is length.** The montage's pace held a quiet move 0.80 s and ran long games' dull stretches at 0.30 s; called in full, a move is 2.5 to 4 s. A game of 60 plies that ran in about a minute now takes three or four. The trailer is the exception: a teaser of forty-five seconds, it calls only the moves it names. The archive keeps the silent master, and a reel laid out for other voices is drawn again rather than spoken out of time.

<!-- form:g14 -->

!html(voice/form/g14.html)

<!-- /form:g14 -->

## VII. A montage, narrated

<!-- form:map7 -->

!html(voice/form/map7.html)

<!-- /form:map7 -->

**A card holds until its words are said; a clip keeps its length.** The crucible montage is footage cut to its moments and cards between them. Its `add` already kept a running clock for the chapter marks, so it now keeps what is said there too: the title, how to read the film, each card and clip caption, each chapter's generation and record. A still's hold is measured from its words before it is encoded: a chapter card that stood 3.0 s stands 8.2 s ("Generation 12,345, the newest. 96 won, 30 lost."), the how-to-read card 20 s instead of 6, after its words were cut from 34 s. The narrator is asked first, before the lock and before any GPU island is asked for a trace, so a Mac without it costs a message and not an evening of the fleet.

<!-- form:s9 -->

!html(voice/form/s9.html)

<!-- /form:s9 -->

**Tested on montage 6, not made again.** A new montage traces its duels on a GPU island, which this report did not take. The narrator was run instead on the existing `treadcore-montage-0006.mp4` with its fourteen chapter marks as lines: 14 lines, none late, the film's 156.9 s unchanged and its voice joined.

<!-- form:g15 -->

!html(voice/form/g15.html)

<!-- /form:g15 -->

## VIII. The read-along, spoken

<!-- form:map8 -->

!html(voice/form/map8.html)

<!-- /form:map8 -->

**The page waits for the voice.** A report page's Read along button scrolls it at 180 words a minute, holds each figure for a look and plays each film; `teleprompt.py` films the same timeline from one photograph of the page. Spoken, it asks the page for that timeline and for each read block's words beside it (`READS`, found as the page's own `blocks()` finds them, and held to it by count and by where each read ends: if the page changes, the read-along stops rather than read out of step). Each block is spoken and measured, and its stretch of scroll is made as long as its words take, never shorter than the page's pace; the scroll moves through the block as it is read. It is read in the report's voice, the ledger's entry under the report's name, so the page and its film share one.

<!-- form:s10 -->

!html(voice/form/s10.html)

<!-- /form:s10 -->

**What a person would not read aloud is left to the eye**: tables, code, the companions and license lines under the title, the references. A citation mark is dropped, "Fig." is said "Figure", a path is said as its words ("tools voice run"), a middle dot or a dash is a pause, `−9.4` is "minus 9.4", `900 s` is "900 seconds". `teleprompt.py PAGE --lines` prints every block as it will be said before anything is rendered. **A film on the page plays with its own voice**: where the report's kit was spoken and is the film's length, its `narration.wav` is laid under the film where the page plays it.

<!-- form:g16 -->

!html(voice/form/g16.html)

<!-- /form:g16 -->

<!-- form:b6 -->

!html(voice/form/b6.html)

<!-- /form:b6 -->

**The first was *endless*:** 35 blocks, 26 of them spoken (1,166 words), the page's two films played (the report's film in its own narration), 16:46 at 1280 × 720 and 15 frames a second, 23 MB, read by Kokoro's American woman; no line late. Whisper heard 5.6 % of the words wrong, and one line over a quarter: the heading "Paul's to decide", heard as "pals to decide". The first render sat silent for 16 s on the references at the page's end; a spoken read-along now stops three seconds after the scroll can go no further and nothing is left to say. `check.py` also reported the trial film's stretch as frozen for 20 s: it is playing, its clock counting down, but small on the page and slow, under the checker's threshold. And its sound measured +1.0 dB at its truest peak after AAC, louder than the -1.5 that `loudnorm` aims at in one pass, so every mux now ends in a limiter at -2 dBFS: both *endless* films measure -4.4.

<!-- form:g17 -->

!html(voice/form/g17.html)

<!-- /form:g17 -->

**This was the first read-along, and it was not the last.** Later the same day Paul saw it and asked for the film on the page to be zoomed to full screen, and for everything to be read; the read-along became the standard every report gets. What it reads now, how it zooms, and the read-along of the report that argues it are *Everything Read* [11].

<!-- form:g18 -->

!html(voice/form/g18.html)

<!-- /form:g18 -->

## IX. The dependency, and the setup

<!-- form:map9 -->

!html(voice/form/map9.html)

<!-- /form:map9 -->

**`make voice` is the configure step.** It refuses anything but an Apple-silicon Mac, installs espeak-ng [9] (the phonemizer KittenTTS and Kokoro fall back on), ffmpeg and uv from Homebrew where they are missing, makes the narrator's Python from the lockfile, downloads the four models at their pinned revisions (Kokoro 372 MB, Whisper base 141 MB, tiny-voca 73 MB, KittenTTS nano 59 MB), and has every engine speak. With the models already present it takes 55 s. `make voice-check` and every exporter ask the same question; the answer names what is missing.

<!-- form:s11 -->

!html(voice/form/s11.html)

<!-- /form:s11 -->

**The game is not touched.** The Makefile's first line still holds: cargo builds orrery with no dependencies. The voice is a dependency of the films, and the Makefile, the README's "The voice: once a Mac" and the directive now say so.

<!-- form:g19 -->

!html(voice/form/g19.html)

<!-- /form:g19 -->

## X. What it costs, and what is open

<!-- form:map10 -->

!html(voice/form/map10.html)

<!-- /form:map10 -->

- **Not rendered here: a real Parliament Chess montage, and a new crucible montage.** The Parliament queue with its 5,824 recordings is not on this Mac, and a crucible montage needs a GPU island. Both were tested in parts: the calls and a 43.5 s film from a recording of the chess repository's own; the narrator on montage 6.
- **Not yet spoken: the footage reels, the trials, the lineage slideshows and the screen montages.** The directive lists them as not to be taken to YouTube until they are; each is one `film.voiced` call where its film is copied to `output/`.
- **The read-along's bundle is still silent.** `--bundle` writes the page as tiles and a small player for a browser; it does not yet play the narration with them.
- **Chess films are three to four times longer** with every move called. If that is too long for a montage, the words are what change (a shorter call in the long games' run), not the hold.
- **Kokoro drops a word it cannot find without a sound.** `hear` finds it; `lexicon.tsv` fixes it. Whisper base mishears homophones ("night", "race"), so a line it flags is listened to before it is believed.
- **The live planner starts montages itself.** It now gets a one-line failure, in the montage's own state, on a Mac without the narrator; on this Mac it is ready.
- **This report's own film** is attempted later, by the directive; its narration will be the first written to be heard.

<!-- form:s12 -->

!html(voice/form/s12.html)

<!-- /form:s12 -->

<!-- form:data -->

## Test Data and Simulations

Measured on the M1, with 16 GB and macOS 26.7: each engine reading the same sentence warm, its first call, which compiles the Metal kernels, timed apart; five sentences an engine, written down by Whisper base; the paces set in the code, and the words a minute three films deliver, their words divided by their length; each voice's own pace on the 56 words of *process*'s cold open; and the first spoken kit, *endless*, its 40 captions placed and each line scored by Whisper base. The chess calls were measured in one test film of 43.5 s, the montage narrator on montage 6, and the spoken read-along on *endless*'s page.

| What | Measured | Section |
|---|---|---|
| tiny-voca-english, CPU (ONNX) | 55× real time; 178 ms for 9.8 s of speech | II |
| KittenTTS nano 0.8, GPU (MLX) | 14×; 897 ms for 12.7 s | II |
| Kokoro-82M, GPU (MLX, bf16) | 8×; 1.1 s for 9.2 s | II |
| A lab report's film, as delivered | 124 to 136 words a minute | III |
| The voices' own paces | 123 to 198 words a minute | III |
| *endless*'s kit | 40 captions, latest 1.85 s late; 5.3 % of words heard wrong | V |
| The chess test film | 43.5 s, nine lines, none late; 6.6 % heard wrong | VI |
| `make voice`, models present | 55 s | IX |

!html(voice/form/data.html)

Fig. T1 is a replay of the measured speeds in Section II's table, as in the table above. Fig. T2 is computed, not measured: the speed v = 150 ÷ p each voice would be read at to keep the films' 150 words a minute, where p is that voice's own pace on *process*'s cold open (Section III); the slowest, tiny-voca's second storyteller at 123, gives the report's 1.22. It is drawn before `fitted`'s 0.94 margin and before the narrator's MAX_SPEED and MIN_SPEED, whose values the report does not give, so a bar is the need, not the speed a line was said at.

<!-- /form:data -->

## References

[1] hexgrad, "Kokoro-82M," Hugging Face, 2025. Available: https://huggingface.co/hexgrad/Kokoro-82M; converted for MLX as mlx-community/Kokoro-82M-bf16.

[2] P. Canuma and contributors, "mlx-audio: text-to-speech, speech-to-text and speech-to-speech on Apple silicon with MLX," GitHub, 2025–2026. Available: https://github.com/Blaizzy/mlx-audio

[3] Apple Machine Learning Research, "MLX: an array framework for Apple silicon," GitHub, 2023–2026. Available: https://github.com/ml-explore/mlx

[4] KittenML, "KittenTTS," GitHub, 2025–2026. Available: https://github.com/KittenML/KittenTTS

[5] oddadmix, "tiny-voca-english: a 4.54M-parameter eight-voice English text-to-speech model," Hugging Face, 2026. Available: https://huggingface.co/oddadmix/tiny-voca-english; after M. Nazeem, "tiny-voca" and "dizione."

[6] Microsoft, "CoreML Execution Provider," ONNX Runtime documentation. Available: https://onnxruntime.ai/docs/execution-providers/CoreML-ExecutionProvider.html

[7] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust speech recognition via large-scale weak supervision," in *Proc. ICML*, 2023.

[8] EBU, "Loudness normalisation and permitted maximum level of audio signals," EBU R 128, 2020; applied by FFmpeg's `loudnorm` filter.

[9] eSpeak NG contributors, "eSpeak NG," GitHub. Available: https://github.com/espeak-ng/espeak-ng

[10] P. Richeson and Claude Code, "A Film Beside Every Report," orrery `docs/film-lab-report.md`, 13 November 2026.

[11] P. Richeson and Claude Code, "Everything Read," orrery `docs/everything-read-lab-report.md`, 6 December 2026.
