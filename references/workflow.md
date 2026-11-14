# Workflow — from narration folder to finished video

All commands run from the project root (the folder that contains `video/`).
`PY` below means `.venv/bin/python`.

## 1. Scaffold

```bash
SKILL=~/.agents/skills/youtube-video-creator-skill   # or the cloned folder
mkdir -p my-series/{narration,.drawcms,video}
cp -r "$SKILL/templates/video/."     my-series/video/
cp -r "$SKILL/templates/fixtures/narration/." my-series/narration/
cp -r "$SKILL/templates/.drawcms/."  my-series/.drawcms/
cd my-series
uv venv .venv
uv pip install --python .venv/bin/python manim
```

Prove the scaffold works before writing any content:

```bash
"$SKILL/templates/smoke_test.py"        # or: python .../smoke_test.py
```

The smoke test generates silent fixture mp3s, builds DrawCMS receipts, validates
the schedule, and builds every beat (skipping gates whose tools are missing).

## 2. Add your narration

For each chapter `chN`:

- `narration/chN.md` — a heading line (`# chN`) then the script in
  blank-line-separated paragraphs. One paragraph = one "unit" of narration;
  keep them short (1–3 sentences) so beats can be timed precisely.
- `narration/chN.mp3` — the recorded narration for that script.

**Verify before building anything** (see `narration-sync.md`): transcribe each
mp3 and diff against the markdown. Narration edits and script edits drift
apart silently — this is the single highest-value check in the pipeline.

Register the segment in `video/segments.py`: add the id to `ORDER`, add a
`SEGMENTS[id]` entry with `script`/`audio` paths and its beats, and add a
scene class in `video/scenes.py`:

```python
class Ch07(SegmentScene):
    segment_id = "ch7"
```

`build.py scene_name` maps `chN → ChNN`, `intro → Intro`, `end → End`; other
id shapes need a tweak in that function.

## 3. Author beats (the only sync input)

Split each script into paragraphs (that is automatic — `timing.read_paragraphs`
does it: heading dropped, split on blank lines). Give every beat a half-open
paragraph range; the ranges must tile the script:

```python
{"type": "bullets", "paras": (4, 7), "heading": "...", "items": [...]},
{"type": "statement", "paras": (7, 9), "text": "..."},
```

Then validate:

```bash
PY video/build.py schedule
```

```
seg     audio   beats  sync check
------------------------------------
intro   96.67s      7         OK
...
TOTAL  1809.26s = 30:09   (14 segments)
```

Any tiling mistake fails here with the exact beat and paragraph number.
The schedule writes `schedule.json` — read it to see each beat's `start`,
`duration`, and the `narration` text it covers; that is what you check sync
against.

## 4. Diagrams (optional)

Author specs in `.drawcms/*.json`, then:

```bash
PY video/build.py diagram     # rebuilds every receipt, warns on engine issues
```

Point architecture beats at them (`"diagram": "<spec stem>"`). Full rules →
`drawcms-diagrams.md`.

## 5. Render

```bash
PY video/build.py render intro --force    # always start with one scene
# inspect frames (verification.md), then:
PY video/build.py render                  # the rest, skipped if current
```

- 1080p30; ~15–60s per scene depending on beat count.
- `--force` is required to re-render an existing output; without it renders
  are skipped, which is what you want during first-time bulk builds.

## 6. Verify

Beats probe + frame grid + full-res crops → `verification.md`. Do this before
muxing; it is much cheaper to fix than to discover in the final video.

## 7. Mux + concat

```bash
PY video/build.py mux --force     # FORCE after any re-render (see below)
PY video/build.py concat          # always rebuilds final/full.mp4
```

Mux copies the video stream and encodes narration to AAC 192k with
`-shortest` (scenes carry a ~0.6s fade tail past the audio). Concat is a
stream copy of `01-*.mp4 … N-*.mp4` in `ORDER`.

**The classic stale-output bug:** `render --force` then plain `mux` skips
every chapter that already has an output — you ship old video with new
narration (or vice versa). Rule: *any* re-render ⇒ `mux --force`.

## 8. Iteration loops

| Change | Re-run |
|---|---|
| Narration audio re-recorded | ASR verify → `schedule` → `render <ids> --force` → `mux --force` → `concat` |
| Script text edited (same mp3!) | ASR verify (script must still match audio) → `schedule` → `render <ids> --force` → `mux --force` → `concat` |
| Beat ranges / text / layout only | `schedule` → `render <ids> --force` → `mux --force` → `concat` |
| `beats.py` / `theme.py` changed | `render --force` → `mux --force` → `concat` |
| Diagram spec edited | `diagram` → `render <ids with arch beats> --force` → `mux --force` → `concat` |

Cleaning outputs: delete `manim_build/` for a full re-render, delete
`final/*.mp4` to rebuild muxes. Old numbering-scheme files left behind in
`final/` are harmless but confusing — remove them when you spot them.

## Expected totals

`schedule` prints the authoritative total (sum of mp3 durations). The final
`full.mp4` should be within ~1s of it (the `-shortest` trim). Compare:

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 final/full.mp4
```
