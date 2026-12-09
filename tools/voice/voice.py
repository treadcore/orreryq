#!/usr/bin/env python3
"""voice.py -- orrery's narrator: the films' words, spoken on this Mac's GPU, in every YouTube kit.

    make voice                                   set it up once (tools/voice/setup.sh): espeak-ng, this Python, the models, a test
    tools/voice/run check                        ready or not, and what is missing; the kit builders ask this first
    tools/voice/run roster                       the voices in rotation, and which films each has read (docs/voices.json)
    tools/voice/run pick NAME [--voices N]       the voice(s) NAME is read in: a new film takes the next N in rotation
    tools/voice/run say "TEXT" [--voice V] [-o OUT.wav] [--play]          one line, to hear a voice
    tools/voice/run narrate CAPTIONS.vtt OUT.wav --name NAME [--length S] [--voice V]
                                                 the film's narration, each caption spoken at its own time; OUT.json records it
    tools/voice/run lines IN.json OUT.json       many short lines (chess calls): how long each is when spoken, cached
    tools/voice/run track IN.json OUT.wav --length S    those lines placed at their times, one file
    tools/voice/run mux FILM.mp4 AUDIO.wav OUT.mp4      the film with its voice: -16 LUFS, AAC 192k, 48 kHz stereo
    tools/voice/run hear OUT.wav                 Whisper listens to a narration and says which captions it could not hear

Paul, 6 December 2026: "It would be nice to have these recorded and use a rotation of voices ... Make its use part of
the directive: we follow the procedure for all YouTube export videos, for Parliament Chess too (and use voices to call
the moves, fully annotated)." The lab report is docs/voice-lab-report.md; the rules are docs/film-directive.md, "The voice".

THE RULES, AS THIS FILE KEEPS THEM:

1. THE WORDS ARE THE FILM'S. The voice reads the captions the film already wrote (captions.vtt), never a second script.
   A film of narration keeps its lengths: each caption is spoken from its own start, and a voice too slow for the room
   before the next caption is sped up, never past MAX_SPEED. A film of moves (Parliament Chess) is the other way round:
   the calls are measured first (`lines`) and a move holds as long as its call. Either way nothing is timed by hand.
2. ONE VOICE A FILM, IN ROTATION. ROSTER is the rotation. A film is read in the next voice when it is first voiced and
   keeps it after (docs/voices.json is the ledger, in the repository). A film of moves takes three: the narrator, White,
   Black, so a viewer learns which voice is which side.
3. SAID AS A PERSON SAYS IT. A code is spelled (M0083: "M zero zero eight three"), a project word is said as lexicon.tsv
   says, a cue mark or a Markdown star is never read. Kokoro drops a word it cannot find in silence (it said "M83"), so
   `hear` exists: it is the still of the sound track.
4. RECORDED. The narration is kept beside the film in the kit: narration.wav, and narration.json with the voice, the
   model and its revision, and every caption's time, speed and lateness. The page films in docs/ stay silent: they are
   kept under 15 MB, and a page has the captions.
5. THE SAME EVERY TIME. The models are pinned to a revision (MODELS), downloaded once by setup, and read offline after;
   a clip is cached by its engine, voice, revision, speed and words, so a second render of a kit costs nothing.

Engines: Kokoro-82M and KittenTTS nano 0.8 run on the GPU through MLX; tiny-voca-english runs on the CPU through ONNX
Runtime (its graph's unbounded shapes are refused by CoreML, so it has no GPU road; it does not need one, at 55 times
real time). This file runs in its own Python (tools/voice/pyproject.toml, uv.lock); the film scripts stay on the
standard library and call it through tools/voice/run.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LEDGER = ROOT / "docs" / "voices.json"
LEXICON = HERE / "lexicon.tsv"
CACHE = Path(os.environ.get("ORRERY_VOICE_CACHE", Path.home() / ".cache" / "orrery-voice"))
ESPEAK = "/opt/homebrew/lib/libespeak-ng.dylib"
os.environ.setdefault("PHONEMIZER_ESPEAK_LIBRARY", ESPEAK)
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")

SR = 24000            # every engine speaks at 24 kHz
MAX_SPEED = 1.35      # faster than this and a voice stops sounding like a person
MIN_SPEED = 0.92      # slower than this and it drawls
GAP = 0.08            # the least breath between two captions

MODELS = {  # engine -> (repository, revision): pinned, so a kit voiced next month sounds like one voiced today
    "kokoro": ("mlx-community/Kokoro-82M-bf16", "a71e4d38b236d968966a2002c4c895dbd12b1c3c"),
    "kitten": ("mlx-community/kitten-tts-nano-0.8", "f57e91b190ca3323aa94c7bbdde4565343d79588"),
    "tinyvoca": ("oddadmix/tiny-voca-english", "fdc1245c29917d7fc71192ebf7103370ca2a3195"),
}
HEAR = ("mlx-community/whisper-base.en-asr-fp16", "6f6b1006303f42201017eb63df3515512e14fe23")

ROSTER = [  # the rotation: engine:voice, and who it sounds like. A woman and a man by turns; the engines mixed.
    ("kokoro:af_heart", "American woman, warm (Kokoro)"),
    ("tinyvoca:nm2", "newsreader, man (tiny-voca)"),
    ("kokoro:bf_emma", "English woman (Kokoro)"),
    ("kitten:expr-voice-5-m", "man, bright (KittenTTS)"),
    ("tinyvoca:sf1", "storyteller, woman (tiny-voca)"),
    ("kokoro:am_michael", "American man (Kokoro)"),
    ("kitten:expr-voice-2-f", "woman, clear (KittenTTS)"),
    ("kokoro:bm_george", "English man (Kokoro)"),
    ("kokoro:af_bella", "American woman, bright (Kokoro)"),
    ("tinyvoca:sm3", "storyteller, man (tiny-voca)"),
]
TINYVOCA_VOICES = ["a000", "am6", "nf2", "nm2", "sf1", "sm3", "pf4", "pm2"]


def budget(text, speed=1.0):
    """The most seconds a line may take before it counts as rambling: three, and 0.8 a word, a number counted as the three
    words it is said as (9 December: a table of numbers, "Trial: 7.98, Baseline: 9.96", ran past 0.8 a written word, was
    taken for babble and said a comma at a time, at 49 words a minute: The Brain, Part 2, and Scalars)."""
    n = len(text.split()) + 2 * len(re.findall(r"\d+(?:[.,]\d+)*", text))
    return 3.0 + 0.8 * n / max(speed, 0.5)


def trimmed(a, keep=0.05):
    """A phrase without the silence an engine puts at each end, `keep` seconds left: phrases joined with their edges on
    left near a second of silence at every comma (9 December)."""
    import numpy as np
    if not a.size:
        return a
    k = np.where(np.abs(a) > 0.02 * float(np.abs(a).max()))[0]
    if not k.size:
        return a[:0]
    m = int(keep * SR)
    return a[max(0, k[0] - m): k[-1] + m]


KITTEN_CHUNK = 380   # under KittenTTS's own 400, past which it cuts at every period


def kitten_pieces(text, n=KITTEN_CHUNK):
    """A long line in pieces under `n` characters: whole sentences where they fit (cut only at a period with a space
    after it, never at a decimal point), a longer sentence at its commas and semicolons, a still longer clause at words."""
    out, cur = [], ""
    for sent in re.split(r"(?<=[.!?;:,])\s+", text.strip()):
        while len(sent) > n:
            cut = sent.rfind(" ", 0, n)
            cut = cut if cut > 0 else n
            if cur:
                out.append(cur)
                cur = ""
            out.append(sent[:cut].strip())
            sent = sent[cut:].strip()
        if cur and len(cur) + 1 + len(sent) > n:
            out.append(cur)
            cur = sent
        else:
            cur = (cur + " " + sent).strip()
    return [p for p in out + [cur] if p.strip()]


def say_err(*a):
    print(*a, file=sys.stderr, flush=True)


# ---- the words, as a person says them --------------------------------------------------------------------------------

DIGITS = "zero one two three four five six seven eight nine".split()


def lexicon():
    out = []
    if LEXICON.exists():
        for line in LEXICON.read_text().splitlines():
            if line.strip() and not line.startswith("#") and "\t" in line:
                word, said = line.split("\t", 1)
                out.append((re.compile(r"(?<![\w])%s(?![\w])" % re.escape(word.strip()), re.I), said.strip()))
    return out


_LEX = None


def spoken(text):
    """The words to give an engine: cue marks and Markdown gone, codes spelled, project words said as lexicon.tsv says."""
    global _LEX
    if _LEX is None:
        _LEX = lexicon()
    t = text.replace("|", " ").replace("*", "").replace("`", "").replace("_", " ")
    for pat, said in _LEX:
        t = pat.sub(said, t)
    # A code with a leading zero or a long run of digits is spelled: M0083 -> "M zero zero eight three".
    t = re.sub(r"\b([A-Za-z]{1,3})(0\d{2,}|\d{5,})\b",
               lambda m: " ".join(list(m.group(1).upper()) + [DIGITS[int(d)] for d in m.group(2)]), t)
    return re.sub(r"\s+", " ", t).strip()


# ---- the engines -----------------------------------------------------------------------------------------------------

def offline():
    os.environ["HF_HUB_OFFLINE"] = "1"


def snapshot(engine):
    from huggingface_hub import snapshot_download
    repo, rev = MODELS[engine] if engine in MODELS else HEAR
    return Path(snapshot_download(repo, revision=rev))


class Engines:
    """Each engine loaded once, when first asked for."""

    def __init__(self):
        self.loaded = {}

    def get(self, engine):
        if engine not in self.loaded:
            t0 = time.perf_counter()
            if engine == "tinyvoca":
                self.loaded[engine] = TinyVoca(snapshot("tinyvoca"))
            else:
                from mlx_audio.tts.utils import load_model
                repo, rev = MODELS[engine]
                self.loaded[engine] = load_model(repo, revision=rev)
            say_err("voice: %s loaded in %.1fs" % (engine, time.perf_counter() - t0))
        return self.loaded[engine]

    def synth(self, vid, text, speed=1.0):
        """The line said, and held to a sane length: an engine can ramble on a short line it does not understand (7
        December: "tools share nfs dot sh path net root", eight words, came back as half a minute of babble, which
        `hear` caught). Longer than three seconds and 0.8 of a second a word, the line is said again a phrase at a
        time; a phrase that still runs long is said by the steadiest voice, Kokoro's am_michael, and named here."""
        import numpy as np
        long = lambda a, t: len(a) / SR > budget(t, speed)  # noqa: E731
        a = self._synth(vid, text, speed)
        if not long(a, text):
            return a
        say_err("voice: %s ran %.1f s on %d words; said again a phrase at a time" % (vid, len(a) / SR, len(text.split())))
        pieces = [p for p in re.split(r"(?<=[.!?;:,])\s+", text.strip()) if p.strip()]
        if len(pieces) == 1:
            w = text.split()
            pieces = [" ".join(w[i:i + 5]) for i in range(0, len(w), 5)]
        out, gap = [], np.zeros(int(0.12 * SR), np.float32)
        for piece in pieces:
            b = self._synth(vid, piece, speed)
            if long(b, piece):
                steady = "kokoro:am_michael" if vid != "kokoro:am_michael" else "kokoro:af_heart"
                say_err("voice: %s still ran long on %r; said by %s" % (vid, piece[:60], steady))
                b = self._synth(steady, piece, speed)
            out += [trimmed(b), gap]
        return np.concatenate(out[:-1]) if out else np.zeros(0, np.float32)

    def _synth(self, vid, text, speed=1.0):
        import numpy as np
        engine, voice = vid.split(":", 1)
        m = self.get(engine)
        if engine == "tinyvoca":
            return m.synth(text, voice, speed)
        kw = {"lang_code": voice[0]} if engine == "kokoro" else {}

        def gen(t):
            parts = [np.array(r.audio, dtype=np.float32) for r in m.generate(text=t, voice=voice, speed=speed, **kw)]
            return np.concatenate(parts) if parts else np.zeros(0, np.float32)

        if engine == "kitten" and len(text) > KITTEN_CHUNK:
            # KittenTTS cuts a line over 400 characters at every period, a decimal point too: "Trial: 7.98" was said
            # "seven", a pause, "ninety-eight", and its 55 pieces carried 49 s of silent edges (9 December, The Brain,
            # Part 2). A long line is given to it a sentence at a time, never cut inside a number, and joined trimmed.
            breath = np.zeros(int(0.18 * SR), np.float32)
            out = []
            for piece in kitten_pieces(text):
                out += [trimmed(gen(piece)), breath]
            return np.concatenate(out[:-1]) if out else np.zeros(0, np.float32)
        try:
            return gen(text)
        except Exception as e:  # noqa: BLE001
            # KittenTTS's phonemizer can return nothing for a long line (7 December, a table read row by row): the line is
            # given a sentence at a time; a sentence it still cannot say is said in plain letters, or left out and named
            # here, so `hear` finds it.
            say_err("voice: %s failed on a line of %d words (%s); a sentence at a time" % (vid, len(text.split()), type(e).__name__))
            out, gap = [], np.zeros(int(0.12 * SR), np.float32)
            for piece in re.split(r"(?<=[.!?;:,])\s+", text.strip()):
                if not piece.strip():
                    continue
                a = None
                for t in (piece, re.sub(r"[^A-Za-z0-9 .,']+", " ", piece)):
                    try:
                        a = gen(t)
                        break
                    except Exception:  # noqa: BLE001
                        continue
                if a is None:
                    say_err("voice: %s could not say %r; left out" % (vid, piece[:80]))
                    continue
                out += [trimmed(a), gap]
            return np.concatenate(out[:-1]) if out else np.zeros(0, np.float32)


class TinyVoca:
    """tiny-voca-english through ONNX Runtime: one sentence a call, as its card says (at most 500 phonemes)."""

    def __init__(self, path):
        os.environ["DIZIONE_DATA"] = str(path / "phonemizer")
        sys.path.insert(0, str(path / "code"))
        import dizione
        import onnxruntime as ort
        ort.set_default_logger_severity(3)
        self.dizione = dizione
        self.sess = ort.InferenceSession(str(path / "onnx" / "model.onnx"), providers=["CPUExecutionProvider"])

    def synth(self, text, voice, speed):
        import numpy as np
        idx = TINYVOCA_VOICES.index(voice)
        one = lambda v: np.array([v], dtype=np.float32)  # noqa: E731
        gap = np.zeros(int(0.12 * SR), np.float32)
        out = []
        for s in re.split(r"(?<=[.!?;:])\s+", text.strip()):
            # A piece with no word in it ("|", "›", a dash left alone) is a pause, not a failed film (8 December: firmware).
            try:
                p = self.dizione.phonemize(s) if s.strip() else None
            except ValueError:
                p = None
            if not p or not p.ids:
                continue
            a, _ = self.sess.run(None, {
                "tokens": np.array([p.ids], np.int64), "stress": np.array([p.stress], np.int64),
                "voice": np.array([idx], np.int64), "speed": one(speed), "pitch_shift": one(0.0), "pitch_range": one(1.0)})
            out += [a[0].astype(np.float32), gap]
        return np.concatenate(out[:-1]) if out else np.zeros(0, np.float32)


ENGINES = Engines()


def clip(vid, text, speed=1.0):
    """One line spoken, cached by everything that decides how it sounds. Leveled to the same loudness (-20 dBFS RMS)."""
    import numpy as np
    import soundfile as sf
    words = spoken(text)
    engine = vid.split(":", 1)[0]
    # kitten's clips keyed afresh on 9 December, when a table it said a comma at a time was found too slow (budget, trimmed)
    key = hashlib.sha1(json.dumps([vid, MODELS[engine][1], round(speed, 2), words] + (["pieces"] if engine == "kitten" else [])).encode()).hexdigest()
    path = CACHE / "clips" / key[:2] / (key + ".wav")
    if path.exists():
        a, _ = sf.read(path, dtype="float32")
        if not (words and a.size / SR > budget(words, speed)):
            return a
        say_err("voice: the cached clip for %r rambles (%.1f s); said again" % (words[:50], a.size / SR))
    a = ENGINES.synth(vid, words, speed) if words else np.zeros(0, np.float32)
    if a.size:
        rms = float(np.sqrt(np.mean(a ** 2))) or 1.0
        a = a * min(0.1 / rms, 0.95 / max(float(np.abs(a).max()), 1e-6))
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, a, SR, subtype="FLOAT")
    return a


def fitted(vid, text, room):
    """A line spoken to fit `room` seconds if it can: sped up to MAX_SPEED, or eased down to MIN_SPEED to fill."""
    a = clip(vid, text)
    said = a.size / SR
    target = max(room, 0.3) * 0.94
    speed = min(MAX_SPEED, max(MIN_SPEED, said / target))
    if abs(speed - 1.0) < 0.04:
        return a, 1.0
    return clip(vid, text, speed), speed


# ---- the ledger: who reads what ------------------------------------------------------------------------------------

def ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text())
    return {"about": "Which voice reads which film's YouTube kit. tools/voice/voice.py keeps it; see docs/film-directive.md, "
                     "'The voice'. A film keeps its voices once given; the next film takes the next in the rotation.",
            "next": 0, "films": {}}


def pick(name, n=1, write=True):
    led = ledger()
    ids = [v for v, _ in ROSTER]
    have = led["films"].get(name, {}).get("voices", [])
    if len(have) >= n:
        return have[:n]
    got = list(have)
    k = led["next"]
    while len(got) < n:
        v = ids[k % len(ids)]
        k += 1
        if v not in got:
            got.append(v)
    if write:
        led["next"] = k % len(ids)
        led["films"][name] = {"voices": got, "given": time.strftime("%Y-%m-%d")}
        LEDGER.write_text(json.dumps(led, indent=1, sort_keys=False) + "\n")
    return got


# ---- captions, tracks, files ---------------------------------------------------------------------------------------

def vtt(path):
    def secs(s):
        h, m, x = s.strip().replace(",", ".").split(":") if s.count(":") == 2 else ["0"] + s.strip().split(":")
        return int(h) * 3600 + int(m) * 60 + float(x)
    cues, text = [], Path(path).read_text().replace("\r", "")
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.split("\n") if l.strip()]
        for i, l in enumerate(lines):
            if "-->" in l:
                a, b = l.split("-->")
                words = " ".join(lines[i + 1:]).strip()
                if words:
                    cues.append((secs(a), secs(b.split()[0]), words))
                break
    return sorted(cues)


def write_wav(path, a):
    import soundfile as sf
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, a, SR, subtype="PCM_16")


def place(items, length):
    """[(at, samples)] onto one track of `length` seconds. Returns the track and how late each item had to start."""
    import numpy as np
    end = max([length] + [at + a.size / SR for at, a in items])
    track = np.zeros(int(end * SR) + 1, np.float32)
    late, free = [], 0.0
    for at, a in items:
        start = max(at, free)
        i = int(round(start * SR))
        track[i:i + a.size] += a
        late.append(round(start - at, 3))
        free = start + a.size / SR + GAP
    return track, late


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


# ---- the verbs -------------------------------------------------------------------------------------------------------

def cmd_check(_a):
    missing = []
    if sys.platform != "darwin" or os.uname().machine != "arm64":
        missing.append("an Apple-silicon Mac (MLX runs on its GPU)")
    if not Path(ESPEAK).exists():
        missing.append("espeak-ng (brew install espeak-ng)")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        missing.append("ffmpeg (brew install ffmpeg)")
    try:
        import mlx.core as mx
        import mlx_audio  # noqa: F401
        import onnxruntime  # noqa: F401
        if "gpu" not in str(mx.default_device()):
            missing.append("MLX on the GPU (it says %s)" % mx.default_device())
    except Exception as e:  # noqa: BLE001
        missing.append("this Python's packages (%s): run make voice" % e)
    offline()
    for engine in list(MODELS) + ["hear"]:
        try:
            snapshot(engine)
        except Exception:  # noqa: BLE001
            missing.append("the %s model at its pinned revision: run make voice" % engine)
    if missing:
        say_err("voice: NOT READY -- missing: " + "; ".join(missing))
        return 1
    print("voice: ready (%d voices in rotation; models pinned; cache %s)" % (len(ROSTER), CACHE))
    return 0


def cmd_fetch(_a):
    for engine in list(MODELS) + ["hear"]:
        t0 = time.perf_counter()
        p = snapshot(engine)
        say_err("voice: %-8s %s (%.0fs)" % (engine, p, time.perf_counter() - t0))
    return 0


def cmd_test(_a):
    offline()
    line = "The gain was zero. M0083 scored zero point eight four three, and the knight on g1 goes to f3, check."
    worst, firsts = 0, {}
    for v, _ in ROSTER:
        firsts.setdefault(v.split(":")[0], v)   # one voice of each engine
    for vid in firsts.values():
        t0 = time.perf_counter()
        a = ENGINES.synth(vid, spoken(line))
        dt = time.perf_counter() - t0
        secs = a.size / SR
        ok = 3.0 < secs < 15.0 and float(abs(a).max()) > 0.01
        worst = worst or (0 if ok else 1)
        print("voice: %-24s %4.1fs of speech in %.2fs %s" % (vid, secs, dt, "ok" if ok else "WRONG"))
    return worst


def cmd_roster(_a):
    led = ledger()
    by = {}
    for name, f in led["films"].items():
        for v in f["voices"]:
            by.setdefault(v, []).append(name)
    for i, (v, who) in enumerate(ROSTER):
        mark = "->" if i == led["next"] % len(ROSTER) else "  "
        print("%s %2d  %-24s %-34s %s" % (mark, i + 1, v, who, ", ".join(by.get(v, [])) or "-"))
    return 0


def cmd_pick(a):
    print(" ".join(pick(a.name, a.voices, write=not a.dry)))
    return 0


def cmd_say(a):
    offline()
    import numpy as np
    vid = a.voice or ROSTER[0][0]
    t0 = time.perf_counter()
    out = clip(vid, a.text)
    say_err("voice: %s, %.1fs of speech in %.2fs" % (vid, out.size / SR, time.perf_counter() - t0))
    path = a.out or str(CACHE / "say.wav")
    write_wav(path, np.asarray(out))
    if a.play:
        subprocess.run(["afplay", path], check=False)
    return 0


def cmd_narrate(a):
    offline()
    cues = vtt(a.captions)
    if not cues:
        say_err("voice: no captions in %s" % a.captions)
        return 1
    vid = a.voice or pick(a.name)[0]
    length = a.length or cues[-1][1] + 2.0
    items, rows = [], []
    t0 = time.perf_counter()
    for i, (start, end, words) in enumerate(cues):
        nxt = cues[i + 1][0] if i + 1 < len(cues) else length
        audio, speed = fitted(vid, words, nxt - start - GAP)
        items.append((start, audio))
        rows.append({"t": round(start, 3), "until": round(nxt, 3), "said": round(audio.size / SR, 3), "speed": round(speed, 2),
                     "words": words})
    track, late = place(items, length)
    for r, l in zip(rows, late):
        r["late"] = l
    write_wav(a.out, track)
    rec = {"film": a.name, "voice": vid, "who": dict(ROSTER).get(vid, ""), "model": MODELS[vid.split(":")[0]][0],
           "revision": MODELS[vid.split(":")[0]][1], "captions": str(a.captions), "length": round(length, 3),
           "spoken": round(sum(r["said"] for r in rows), 1), "sped_up": sum(1 for r in rows if r["speed"] > 1.0),
           "slowed": sum(1 for r in rows if r["speed"] < 1.0), "latest": max(late), "past_end": round(max(0.0, track.size / SR - length), 2), "at_max_speed": sum(1 for r in rows if r["speed"] >= MAX_SPEED),
           "made": time.strftime("%Y-%m-%d %H:%M"), "cues": rows}
    Path(a.out).with_suffix(".json").write_text(json.dumps(rec, indent=1) + "\n")
    say_err("voice: %s read by %s: %d captions, %.0fs spoken in a %.0fs film, %d sped up, %d eased, latest %.2fs late (%.0fs)" % (
        a.name, vid, len(rows), rec["spoken"], length, rec["sped_up"], rec["slowed"], rec["latest"], time.perf_counter() - t0))
    return 0


def cmd_lines(a):
    """IN.json: [{"id", "text", "voice"}] -> OUT.json: {"id": seconds}. Spoken now so the next call is free."""
    offline()
    out = {}
    for it in json.loads(Path(a.inp).read_text()):
        out[it["id"]] = round(clip(it["voice"], it["text"], it.get("speed", 1.0)).size / SR, 3)
    Path(a.out).write_text(json.dumps(out) + "\n")
    return 0


def recorded(path):
    """A narration already made (a film's own narration.wav, laid under that film where a page plays it), as it is."""
    import numpy as np
    import soundfile as sf
    a, sr = sf.read(path, dtype="float32", always_2d=True)
    a = a.mean(axis=1)
    if sr != SR:
        a = np.interp(np.arange(0, a.size, sr / SR), np.arange(a.size), a).astype(np.float32)
    return a


def cmd_track(a):
    """IN.json: [{"at", "text", "voice", "speed"?} or {"at", "wav", "voice"}] -> one wav of --length seconds; OUT.json
    beside it records lateness. A "wav" row is a recording placed as it is: a film's own narration under that film."""
    offline()
    rows = sorted(json.loads(Path(a.inp).read_text()), key=lambda r: r["at"])
    items = [(r["at"], recorded(r["wav"]) if r.get("wav") else clip(r["voice"], r["text"], r.get("speed", 1.0))) for r in rows]
    track, late = place(items, a.length)
    write_wav(a.out, track)
    for r, l, (_, au) in zip(rows, late, items):
        r["late"], r["said"] = l, round(au.size / SR, 3)
    voices = sorted({r["voice"] for r in rows if r.get("voice")})
    Path(a.out).with_suffix(".json").write_text(json.dumps({
        "voices": voices, "models": {v: MODELS[v.split(":")[0]] for v in voices if v.split(":")[0] in MODELS}, "length": a.length,
        "latest": max(late or [0]), "made": time.strftime("%Y-%m-%d %H:%M"), "lines": rows}, indent=1) + "\n")
    say_err("voice: %d lines, %d voices, latest %.2fs late" % (len(rows), len(voices), max(late or [0])))
    return 0


# loudnorm in one pass aims at -1.5 dB true peak and can miss it (a 17-minute read-along measured +1.0 after AAC):
# a limiter at -2 dBFS after it holds the peaks under YouTube's -1 dBTP.
LIMIT = "alimiter=limit=0.794:attack=2:release=50:level=0"


def cmd_mux(a):
    film, audio, out = Path(a.film), Path(a.audio), Path(a.out)
    tmp = out.with_name(out.stem + ".voicing" + out.suffix)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(film), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000," + LIMIT + ",apad", "-ac", "2", "-c:a", "aac",
           "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(tmp)]
    subprocess.run(cmd, check=True)
    os.replace(tmp, out)
    say_err("voice: %s, %.1fs, with its voice (%d KB)" % (out, duration(out), out.stat().st_size // 1024))
    return 0


ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def number_words(n):
    """An integer as it is said, for comparing what Whisper writes (32) with what the script says (thirty two)."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " and " + number_words(n % 100))
    for size, word in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= size:
            return number_words(n // size) + " " + word + ("" if n % size == 0 else " " + number_words(n % size))
    return str(n)


def plain_words(s):
    """Words to compare: lower case, numbers said, 'and' and punctuation gone, apostrophes closed up."""
    s = spoken(s).lower().replace("'", "").replace("’", "").replace(",", "")
    s = re.sub(r"\d+", lambda m: " " + number_words(int(m.group())) + " ", s)
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", s).split() if w != "and"]


def cmd_hear(a):
    """Whisper listens to each caption's stretch of a narration and scores the words it heard against the words given."""
    offline()
    import numpy as np
    import soundfile as sf
    from mlx_audio.stt.utils import load_model
    rec = json.loads(Path(a.audio).with_suffix(".json").read_text())
    track, sr = sf.read(a.audio, dtype="float32")
    asr = load_model(HEAR[0])
    norm = plain_words
    tmp = CACHE / "hear.wav"
    rows = [r for r in (rec.get("cues") or rec.get("lines")) if r.get("words") or r.get("text")]  # not a recording laid in
    bad, total_err, total_words = [], 0, 0
    for r in rows:
        at = r["t"] + r.get("late", 0) if "t" in r else r["at"] + r.get("late", 0)
        said = r.get("said") or 3.0
        seg = track[int(at * sr): int((at + said + 0.25) * sr)]
        sf.write(tmp, seg, sr)
        heard, ref = norm(asr.generate(str(tmp)).text), norm(r.get("words") or r.get("text"))
        d = list(range(len(heard) + 1))
        for i, w in enumerate(ref, 1):
            prev, d[0] = d[0], i
            for j, h in enumerate(heard, 1):
                prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (w != h))
        err = d[-1] / max(1, len(ref))
        total_err += d[-1]
        total_words += len(ref)
        if err > a.worst:
            bad.append((err, at, " ".join(ref), " ".join(heard)))
    print("voice: heard %d lines, %.1f%% of words wrong overall; %d lines over %.0f%%" % (
        len(rows), 100.0 * total_err / max(1, total_words), len(bad), 100 * a.worst))
    for err, at, ref, heard in sorted(bad, reverse=True)[:a.show]:
        print("  %5.1f%% at %6.1fs  said: %s\n%22s heard: %s" % (100 * err, at, ref, "", heard))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("fetch")
    sub.add_parser("test")
    sub.add_parser("roster")
    p = sub.add_parser("pick")
    p.add_argument("name")
    p.add_argument("--voices", type=int, default=1)
    p.add_argument("--dry", action="store_true", help="say which, write nothing")
    p = sub.add_parser("say")
    p.add_argument("text")
    p.add_argument("--voice")
    p.add_argument("-o", "--out")
    p.add_argument("--play", action="store_true")
    p = sub.add_parser("narrate")
    p.add_argument("captions")
    p.add_argument("out")
    p.add_argument("--name", required=True)
    p.add_argument("--length", type=float)
    p.add_argument("--voice")
    p = sub.add_parser("lines")
    p.add_argument("inp")
    p.add_argument("out")
    p = sub.add_parser("track")
    p.add_argument("inp")
    p.add_argument("out")
    p.add_argument("--length", type=float, required=True)
    p = sub.add_parser("mux")
    p.add_argument("film")
    p.add_argument("audio")
    p.add_argument("out")
    p = sub.add_parser("hear")
    p.add_argument("audio")
    p.add_argument("--worst", type=float, default=0.25, help="list lines with more than this share of words wrong")
    p.add_argument("--show", type=int, default=12)
    a = ap.parse_args()
    return globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
