# Narration sync — verification, paragraphs, and timing math

Sync has two halves: the **content** must match (script = what the mp3 says)
and the **timing** must match (each beat's seconds = the narration it covers).
This file covers both.

## 1. Verify md ↔ mp3 before anything else

Use the bundled tool (needs `uv pip install --python .venv/bin/python
faster-whisper`):

```bash
python "$SKILL/templates/verify_narration.py" narration/ --json sync.json
```

```
pair                       ratio  verdict
----------------------------------------------
intro                      0.987  MATCH
ch1                        0.974  MATCH
...
all pairs match
```

- It transcribes each mp3, normalises both sides (lowercase, punctuation
  stripped) and computes a word-sequence ratio. **≥ 0.93 = match**; typical
  good pairs land 0.95–1.00.
- Below threshold: either the recording changed or the markdown changed.
  Print both sides (the tool shows the first 18 words) and reconcile them.
- Run it *before* `build.py schedule`, and again after **any** narration or
  script edit. A mismatch makes every downstream timing number meaningless.

Common false alarms:

- **Numbers**: ASR says "four thousand and fifty nine", script says "4059".
  Write numbers as spoken.
- **Emphasis/Markdown**: `*important*`, `**bold**`, `- bullets`, speaker
  labels — the mp3 never says them. The script is narration text only.
- **Headings**: `# ch1` lines are ignored on both sides (the verifier drops
  `#` lines; `timing.read_paragraphs` drops them too).

Audio is decoded with ffmpeg and passed to faster-whisper as samples, so a
PyAV version pinned by Manim in the same venv never breaks verification.

A recording that fails with a low ratio often contains **another chapter's
narration** (e.g. the previous chapter read first). Transcribe with word
timestamps around the boundary, find the silence (`silencedetect`), and
build a trimmed working copy (keep the original untouched).

## 2. The paragraph model

HTML comments in the markdown are never spoken: they hold demo-clip cues
(`<!-- demo: section from-to -->`, see `demo-clips.md`) and notes. Both the
paragraph splitter and `verify_narration.py` strip them.


`timing.read_paragraphs(md)`:

1. Drop heading lines (`^#{1,6}`).
2. Split on blank lines → paragraphs.
3. Flatten whitespace inside each paragraph (so line wrapping doesn't skew
   character counts).

One paragraph = one unit of narration time. Author scripts with **short
paragraphs** (1–3 sentences): they are the resolution of your sync. A 200-word
paragraph is one timing block — you cannot put a visual change inside it.

## 3. Timing math

There are no word timestamps in the source material, so each beat gets a
share of the real audio duration proportional to its characters:

```
beat_duration = audio_duration * (chars_in_beat / chars_in_script)
```

- Exact at segment level by construction (slices tile the script ⇒ durations
  sum to the audio duration; float drift is absorbed into the last beat).
- Within a beat it assumes uniform speech rate. Real speech varies (~1.5–2.6
  words/s), so expect ±1–2s drift inside long beats, mostly around pauses.
- That is fine for motion graphics (beats run 5–30s). For tighter sync, swap
  `timing.py` for a forced aligner (aeneas, whisper word timestamps): the
  rest of the pipeline only consumes `{"start", "duration"}`.

`build.py schedule` enforces the tiling invariant and writes `schedule.json`
with each beat's `start`, `duration`, and the exact `narration` it covers —
read that narration text when judging whether a beat's visuals fit its window.

## 4. Choosing `paras` ranges

- **Tile, never overlap.** `[0,3), [3,5), [5,8)…` — `schedule` fails loudly
  otherwise (it prints beat index + expected paragraph).
- **Cut where the topic changes**, not where sentences happen to end. The
  beat's visual should still be on screen when the narrator moves on.
- **Match density to speech.** Fast dense narration → more, shorter beats;
  slow emphasis → let one statement beat hold a long window.
- **Beat text ≤ narration.** The card is a headline for what is being said,
  not a transcript. If the card takes longer to read than the window, the
  pacing feels broken even when the sync is perfect.
- Re-timing is cheap: edit `paras`, run `schedule`, `render <id> --force`,
  `mux --force`, `concat`. Nothing else changes.

## 5. Mux-level sync checks

- `build.py mux` uses `-shortest`: the scene video carries a ~0.6s fade tail
  past the audio, which is trimmed. Audio never gets padded.
- After concat, `ffprobe` the total: it should be within ~1s of
  `schedule.json`'s `total_audio`.
- Spot-check sync in the final file: pick a sentence start from
  `schedule.json` (beat `start` + a few seconds) and confirm the visual for
  that beat is on screen at that time (`ffmpeg -ss <t> -frames:v 1`).
