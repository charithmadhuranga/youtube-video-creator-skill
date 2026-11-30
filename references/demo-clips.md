# Demo clips inside narrated tutorials

A tutorial chapter can cut to **specific moments of the screen-demo
recordings** while the narrator explains them: the real app, doing exactly
what the sentence says. This is not the finished demo video embedded whole.
Each clip is a short window (typically 3–15 s) of one section's raw
recording (`demo/recordings/<section>.mp4`, no captions or bumpers), played
only during the paragraph it belongs to. Everything else in the chapter
stays motion graphics.

```
narration/ch3.md                      demo/recordings/devices.mp4 (+ .json markers)
  ¶0 motion graphics                         │
  ¶1 <!-- demo: devices 4.2-12.2 -->  ───────┘ window 4.2–12.2 s, re-timed to ¶1
  ¶2 motion graphics
```

## 1. Cue syntax (in the narration markdown)

```markdown
<!-- demo: devices 4.2-12.2 label="Adding a light" -->
Let's add one. I open the Add light dialog and type a name …

<!-- demo: multi 10.7-21.3 paras=2 label="Controlling the other board" -->
I switch the DevKit's desk lamp off from here …

… and when I open the DevKit's own web app, the lamp is already off.
```

- `<section>`: a recording in `demo/recordings/` (`<section>.mp4`).
- `from-to`: seconds in that recording. Pick them from the recording's
  marker file (`<section>.json`, `captions[].t`): each caption marks the
  moment an action starts, so `caption[i].t … caption[i+1].t` is one action.
- `paras=N` (default 1): the cue covers N paragraphs starting at the next one.
- `label="…"`: shown next to the `LIVE DEMO` chip above the clip frame.
- Cues are HTML comments: never spoken, stripped by `read_paragraphs` (so
  timing ignores them) and by `verify_narration.py` (so the word-for-word
  audio check ignores them).

## 2. Writing narration for a clip

- **Describe what is on screen, in the order it happens**, in the present
  tense: "I open the dialog… the list only offers free outputs… I add it."
  The viewer hears the sentence while seeing the action.
- **One action per cue.** Split a long recording window into several cues on
  consecutive paragraphs rather than one long cue.
- **Length:** aim for ~2–2.5 spoken words per second of clip. The mux step
  re-times clips between 0.5× and 1.5× (`CLIP_SPEED_RANGE`); beyond that it
  trims (too long) or holds the last frame with a slow push-in (too short).
  Holds are fine on a *result* screen (a list, a status page), not mid-action.
- Concepts, architecture and lists stay as motion-graphic beats; cut to the
  demo where seeing the real UI explains faster than a diagram.
- Run `python templates/check_cues.py narration/ --recordings demo/recordings`
  while writing (estimates at 2.4 words/s) and again once the mp3s exist
  (exact): every cue's clip length, talk time, speed and hold.

## 3. Wiring the beats

```python
from timing import cue_beats, merge_beats

"ch3": {
    "id": "ch3", "number": 3, "title": "Devices",
    "script": "narration/ch3.md", "audio": "narration/ch3.mp3",
    "beats": merge_beats(
        [  # hand-written motion-graphic beats for the other paragraphs
            {"type": "bullets", "paras": (0, 2), "heading": "Five light types", "items": [...]},
            {"type": "statement", "paras": (5, 8), "text": "..."},
        ],
        cue_beats(ROOT / "narration/ch3.md", recordings="demo/recordings"),
    ),
},
```

`cue_beats` turns every cue into a `clip` beat; together with the hand-written
beats they must tile the script (`build.py schedule` enforces it, as always).
A `clip` beat can also be written by hand:
`{"type": "clip", "paras": (1, 2), "label": "...", "clip": {"src": "demo/recordings/devices.mp4", "from": 4.2, "to": 12.2}}`.

## 4. How it renders

- **Manim** draws the chapter header plus a 16:9 frame and the `LIVE DEMO`
  label (`_r_clip`); the frame sits at `theme.CLIP_BOX_PX` (1344×756 at
  288,210, below the header rule).
- **`build.py mux`** composites the footage into that box at the beat's
  scheduled time: trim `from-to`, re-time toward the beat length, hold/trim the
  remainder, slow push-in (`CLIP_PUSH_IN`), alpha fade in/out (`CLIP_FADE`),
  starting `CLIP_LEAD` s after the frame begins drawing. Then the narration is
  muxed as before. Chapters without clips are stream-copied as before.
- Re-recording a demo section changes its timing: re-check its cues
  (`check_cues.py`, marker JSON) before re-muxing.

## 5. Verify

- `python templates/clip_smoke_test.py --venv <venv>`: cue → clip beat →
  render → mux; footage visible in the box only during its beat.
- After `mux`, pull a frame from the middle of each clip beat
  (`schedule.json` gives `start`/`duration`) and check the footage matches
  the paragraph's words.
