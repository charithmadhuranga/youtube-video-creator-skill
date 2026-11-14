# Text and animation rules

These are the rules that make the videos read as one series: same type
scale, same motion language, everything centered, nothing popping.

## The text stack

`_text(s, size, color, *, bold, mono, align, max_width, break_words)` is the
only way text should be created:

1. **Greedy word wrap** to `max_width` units (Manim's `Text` does not wrap).
   `break_words=False` keeps over-long tokens intact — used by node labels,
   which then scale instead of splitting a word (`InferenceEngin / e` is a
   bug, never ship it).
2. **Per-line centering**: Manim left-aligns the lines of a multi-line
   `Text`. `_center_lines` splits glyphs at the largest y-gaps and shifts
   each line to x=0, so wrapped titles read as a centered block. (Only for
   `align="center"`; bullets are deliberately left-aligned rows.)
3. **Conservative char widths** (`_char_width`): 0.0085/0.0074 units per
   char per pt, calibrated from real `Text(...).width` probes and padded —
   sentences run wider than the lowercase probe, so wrapping errs early.
   If you change fonts, re-probe: `Text("...", font_size=32).width`.

## Type scale (1080p)

| element | size | notes |
|---|---|---|
| title text | 76 bold | + eyebrow 24 accent, sub 30 dim, rule |
| outro text | 58 bold | + sub 30 muted |
| statement | 56 bold | + sub 32 dim |
| stat value | 96 bold accent | + label 32 dim |
| beat heading | 28 bold accent, UPPERCASE | `_heading()` |
| bullets | 32 | rows left-aligned, dot + text |
| quote body | 36 | card + accent bar |
| pipeline step | 28 | inside boxes, shrink to fit |
| grid card | 26 | shrink to fit card width |
| code | 26 mono | line_spacing 1.3 |
| header title | 32 bold | badge 24, brand 24 bold |
| diagram node label | 16 bold → 11 min | auto-fit to box width (primary), 11 muted (detail) |

Changing the scale: edit sizes together and re-render one scene to compare —
never bump one element in isolation, the series must look uniform.

## Layout bands (Manim units, frame ≈ 14.22 × 8)

```
HEADER_Y      3.55   header badge/title/brand baseline
rule          3.11   header underline
CONTENT_TOP   2.85   top of content
CONTENT_BOTTOM -3.15 bottom of content
diagram band -3.15 … 2.8  (heading + diagram scaled to fit, centered)
```

Checks the probes enforce: content width ≤ 14.4, height ≤ 7.6, center within
(±7.3, ±4.1), top ≤ 3.3 for everything except `title` beats (which may reach
higher but still clear the rule).

## Animation language

**No progress bar.** The narration is the timeline; a bar adds noise and
dates the video. (If one exists from an earlier version, delete it — it is
not part of this framework.)

Entrance = `_enter_anim(beat, mob)`, dispatched per type:

- **Staggered, never simultaneous.** Multi-part beats use `LaggedStart`
  (lag 0.1–0.28) or sequential `FadeIn`s so parts arrive in reading order:
  heading → content → details.
- **Grow into place:** `FadeIn(..., scale=0.72–0.75)` for boxes/cards/nodes
  — they expand from slightly small instead of snapping.
- **Draw, don't fade, for lines:** connectors and rules use `Create`/`Draw-
  BorderThenFill` so geometry appears progressively.
- **Timing:** entrance `in_t = min(0.95, max(0.34, dur*0.34))`, fade-out
  `min(0.30, dur*0.25)`; if fade+entrance > 80% of the beat both are scaled
  down. The rest of the beat is a hold — motion never runs the whole window.
- **Bullets reveal across the window** (see `manim-beats.md`), not up front.
- **Scene exit:** one `FadeOut` of everything on screen, 0.6s — this is the
  tail that `-shortest` trims at mux time.

Frame-scan check (see `verification.md`): during a beat's first ~0.5s you
should see progressive opacity/position change across frames (e.g. red text
fading in over frames 4–11), never a single-frame pop and never a late pop
after the entrance window.

## Readability rules

- Card/bullet text is shorter than the narration covering it — the card is a
  headline, not a transcript.
- ≤ 6 bullets per beat, ≤ 12 words per bullet; if it doesn't fit, split the
  paragraph range into two beats.
- No text below 11pt-equivalent; if auto-fit pushes smaller, widen the box
  (diagram) or shorten the string.
- One idea per beat. If a paragraph range covers two ideas, that's two beats.
