# Manim beats — scene architecture and the beat vocabulary

`video/beats.py` is the engine. One `SegmentScene` per chapter plays that
chapter's beats in order, synchronised to the narration schedule.

## Scene lifecycle

```python
def construct(self):
    seg = SEGMENTS[self.segment_id]
    self._schedule = build_schedule(seg, ROOT)   # real audio durations
    ...init diagram caches...
    self._draw_header(seg)                       # persistent chrome
    prev = None
    for beat in self._schedule["beats"]:
        mob = self._build_beat(beat, seg)        # renderer builds the art
        prev = self._play_beat(beat, mob, prev)  # fade prev, enter, hold
    self.play(*[FadeOut(m) for m in top], run_time=0.6)   # closing fade
```

- **Header chrome** (badge `CH NN` / `INTRO`, segment title, brand, rule) is
  drawn once and never animated; content lives below the rule
  (`HEADER_Y = 3.55`, content band `CONTENT_BOTTOM=-3.15 … 2.85`).
- **Dispatch** is by naming: `getattr(self, f"_r_{beat['type']}")`. Adding a
  beat type = adding a `_r_<type>` method. Unknown types raise immediately.
- **`_play_beat`** owns pacing for every beat type:
  - `fade_t = min(0.30, dur*0.25)` to clear the previous beat,
  - `in_t  = min(0.95, max(0.34, dur*0.34))` for the entrance — scaled down
    if fade+entrance would exceed 80% of the beat (never let motion eat the
    hold),
  - the remainder is `self.wait(remaining)` — the card holds while the
    narrator finishes the window.
- **`same = mob is prev`**: when a renderer returns the object already on
  screen (architecture wrapper reuse), there is no fade/entrance — only the
  highlight transition animates (`_arch_anim`). This is how consecutive
  diagram beats walk through a diagram without it re-entering.

## Beat vocabulary

| type | renderer | beat fields | entrance animation |
|---|---|---|---|
| `title` | `_r_title` | `eyebrow`, `text`, `sub` | staggered fade-up of eyebrow/text/rule/sub |
| `statement` | `_r_statement` | `text`, `sub` | fade-up, then sub |
| `bullets` | `_r_bullets` | `heading`, `items[]` | **revealed across the whole beat** (see below) |
| `pipeline` | `_r_pipeline` | `heading`, `steps[]` | boxes pop in, arrows `Create` after |
| `architecture` | `_r_architecture` | `diagram`, `heading`, `nodes[]`, `edges[]` | heading → nodes scale-pop → edges draw → labels (first beat); highlight tween (repeat beats) |
| `stat` | `_r_stat` | `value`, `label` | number then caption |
| `quote` | `_r_quote` | `text`, `source` | card outline `Create`, bar+text fill |
| `grid` | `_r_grid` | `heading`, `items[]`, `cols` | heading, then cards staggered `FadeIn(scale=0.75)` |
| `code` | `_r_code` | `heading`, `lines[]` | border-then-fill card, code fades in |
| `outro` | `_r_outro` | `text`, `sub` | rule `Create`, text fade-up |

All beats also carry `paras: [start, end)` — the only sync input.

### Bullets are special

`_r_bullets` stores the rows in `_pending_reveal`; `_play_bullets` then
reveals them one at a time spread across the beat's budget so the list fills
the narration window instead of appearing at once. If the window is too
short (<0.25s per item) it falls back to one block fade. After the reveal the
group is re-`add`ed so the next beat can `FadeOut` it as a unit.

## Diagram beats (circuit, chart, flow)

Animated technical diagrams for engineering tutorials, built in
`video/diagrams.py`: schematics with signal pulses, charts with live motion,
workflow grids with a travelling token. Consecutive beats on the same circuit
or flow restyle in place. Full guide: `references/diagrams.md`.

## Clip beats (demo footage)

`clip` beats play a window of a screen-demo recording in a framed 16:9 box
while the narration describes it. Manim draws only the frame + `LIVE DEMO`
label; `build.py mux` composites the footage. They are usually generated from
`<!-- demo: … -->` cues in the narration (`timing.cue_beats`). Full guide:
`references/demo-clips.md`.

## Architecture beats (DrawCMS)

```python
{"type": "architecture", "paras": (4, 6),
 "diagram": "training-loop",        # .drawcms/training-loop.built.json
 "heading": "One training step",
 "nodes": ["load", "forward"],      # highlight subset (default: all)
 "edges": ["load>forward"]}         # edge key = "source>target"
```

- The diagram is built once per scene from the DrawCMS **build receipt** and
  cached per name (`_arch_diagram`); node/edge/label maps are swapped when
  the active diagram changes, so a scene can show several diagrams.
- First architecture beat in a scene: nodes pop in, connectors `Create`
  themselves, labels fade in (`LaggedStart`, lag 0.1).
- Highlight rules live in `_arch_style`: highlighted nodes/edges get the
  accent colour at full opacity; everything else dims to background. Edge
  labels are shown **only when ≤ 4 edges are highlighted**.
- **Wrapper reuse:** consecutive beats with the *same* `diagram` + `heading`
  return the same on-screen wrapper → `_play_beat` sees `same` and animates
  only the highlight change. Change the heading and the diagram re-enters.
- Layout safety is automatic: `_r_architecture` scales the heading+diagram
  block into the content band and centers it; `_node_label` shrinks labels to
  their actual box width (no spill, no mid-word breaks). Authoring rules →
  `drawcms-diagrams.md`.

## Adding a new beat type

1. Write `def _r_mytype(self, beat, seg):` returning a `VGroup` centered in
   the content band (`group.move_to([0, y, 0])`), reading only `beat` fields.
2. Optionally add an entrance branch in `_enter_anim` (default is
   `FadeIn(mob, shift=UP*0.25)` — fine for many types).
3. If the beat has staggered children that should reveal over the beat
   window, follow the bullets pattern (`_pending_reveal` + a `_play_*`
   branch in `_play_beat`).
4. Prove it: the beats probe (in `verification.md`) must pass bounds checks
   for your new type.

Rules for renderers: no `self.play` inside `_r_*` (build only — playback is
`_play_beat`'s job), keep everything inside the content band, and use
`_text(...)` so wrapping/centering behave.

## Scene classes and build wiring

`video/scenes.py` — one trivial subclass per segment:

```python
class Ch07(SegmentScene):
    segment_id = "ch7"
```

`build.py` derives the scene name from the segment id (`ch7 → Ch07`,
`intro → Intro`, `end → End`) and renders with:

```
manim render --fps 30 --resolution 1920,1080 --media_dir manim_build \
    -v WARNING video/scenes.py Ch07
```

Rendered to `manim_build/videos/scenes/1080p30/<Scene>.mp4`.
