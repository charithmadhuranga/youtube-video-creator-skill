# Technical diagrams: circuits, charts and flows

Three beat types for engineering tutorials (`video/diagrams.py`), all
data-driven, themed and animated: parts draw themselves on entry, then keep
*moving during the hold* (signal pulses, live waveforms, a token travelling a
workflow), so a 15-second paragraph never sits on a frozen slide.

| beat | use it for | spec |
|---|---|---|
| `circuit` | schematics, wiring, buses, signal paths | `circuits/<name>.json` |
| `chart` | curves, PWM, partition bars, byte layouts, timelines, queues, tick plots | inline in the beat |
| `flow` | architecture, pipelines, decisions, state machines | inline (reuse via a dict) |

Preview any list of beats without audio, fast:

```bash
PREVIEW=beats.json .venv/bin/manim render -ql --disable_caching video/preview.py Preview
# beats.json: {"title": "...", "number": 1, "beats": [{...beat..., "duration": 6}, ...]}
```

Smoke test: `python templates/diagram_smoke_test.py --venv <venv>`.

## circuit

```json
{"components": [
  {"id": "esp", "kind": "chip", "x": 0, "y": 0.6, "w": 3.2, "h": 4.0, "label": "ESP32",
   "sub": "WROOM-32E", "accent": "accent",
   "pins": {"left": ["GPIO4 SDA", "GPIO16 SCL"], "right": ["GPIO23 MDC"], "bottom": ["IO13"]}},
  {"id": "pca", "kind": "chip", "x": -5.2, "y": 2.2, "w": 2.5, "h": 1.6, "label": "PCA9685",
   "addr": "0x40", "pins": {"right": ["SDA", "SCL"]}},
  {"id": "eth", "kind": "block", "label": "Ethernet", "badge": "unverified", "pins": {"left": ["MDC"]}},
  {"id": "m0", "kind": "mosfet", "x": -1.2, "y": 1.3},
  {"id": "s0", "kind": "led_strip", "x": 2, "y": 2.6, "w": 3.2, "leds": 7, "label": "LED strip"},
  {"id": "psu", "kind": "psu", "x": 6.2, "y": 1.1, "label": "24 V DC"},
  {"id": "g0", "kind": "ground", "x": -1.065, "y": 0.35},
  {"id": "b1", "kind": "button", "align_y": "pcf.left.0", "align_port": "b", "x": -6}],
 "nets": [
  {"id": "sda", "from": "esp.left.0", "to": "pca.right.0", "sig": "i2c", "trunk_x": -2.9, "label": "SDA"},
  {"id": "ch0", "from": "pca.right.0", "to": "m0.g", "sig": "pwm"}]}
```

- **Kinds and ports.** `chip`/`block`: pins per side → ports `left.0`, `right.1`, …
  (`block` also has `left`/`right`/`top`/`bottom`). `mosfet`: `g`, `d`, `s`.
  `led_strip`: `minus` (left end), `plus` (right end). `relay`: `coil`, `com`,
  `no`. `psu`: `plus`, `minus` (facing left). `button`: `a`, `b`. `ground`:
  `top`. `terminal`: `0..n`. `label`: free text.
- **Coordinates** are Manim units around the origin; the whole circuit is
  scaled into the content band, so lay it out freely (≈ 14 × 7 units).
- **Routing.** Default: orthogonal elbow from each pin's exit direction.
  `trunk_x` / `trunk_y` route through a shared bus line (fan-out from one
  pin to many chips). `via` gives explicit points. `align_y` snaps a part
  vertically so its port is level with another part's pin (straight wires).
- **Signals.** `sig`: `i2c`, `pwm`, `power`, `gnd`, `gpio`, `data` (theme
  `SIG_*` colours, one meaning per colour across the series).
- **Per beat:** `focus` (component ids at full strength, others dimmed),
  `nets` (highlighted nets), `pulse` (nets carrying travelling dots,
  `reverse` for the other direction), `on` (`{"strip": 0.0–1.0 | "breathe"}`
  lights LED strips), `caption`. Consecutive beats on the same circuit and
  heading **restyle in place** instead of redrawing.
- `badge` on a part (e.g. `"unverified"`) marks facts not confirmed on real
  hardware. Say it in the video when it is true.

## chart (`kind`)

| kind | keys |
|---|---|
| `curve` | `x_range`, `y_range` `[min, max, step]`, `x_label`, `y_label`, `series` (`fn`: `cie`/`linear`, or `points`; `dashed`, `color`, `label`), `markers` (`x`, `y`, `label`, `off`), `vlines` |
| `steps` | like `curve`; series drawn as stairs, `ticks: true` dots per sample (e.g. a 20 ms control loop) |
| `pwm` | `duties` (glides between them live), `sub`; waveform + duty readout + a lamp whose glow follows the duty |
| `bars` | `segments` (`label`, `size`, `color`, `note`), `total` (e.g. flash partitions) |
| `fields` | `fields` (`label`, `bytes` int or text, `color`), `total` (packet / frame layouts) |
| `timeline` | `span`, `events` (`t`, `label`, `at`, `color`), `zones`, `play_s` (moving playhead) |
| `queue` | `slots`, `capacity`, `fill`: `full` (fills, then counts drops) or `flow` |

Add functions for `curve` in `diagrams.FUNCS`.

## flow

```python
{"type": "flow", "flow": "cmdpath", "heading": "From a tap to a duty cycle",
 "col_w": 3.3, "row_h": 1.7,
 "nodes": [{"id": "tap", "label": "Tap", "col": 0, "row": 0, "kind": "pill"},
           {"id": "api", "label": "HTTP handler", "sub": "validates", "col": 1, "row": 0, "sig": "data"},
           {"id": "ok", "label": "Valid?", "col": 1, "row": 1, "kind": "diamond"}],
 "edges": [["tap", "api"], ["api", "ok", "check"]],
 "active": ["api"], "route": ["tap>api"]}
```

- Grid layout: `col`/`row` (fractions allowed), `w` for wide boxes (layer
  bands), `dx`/`dy` nudges. Kinds: `box`, `diamond`, `pill`.
- Edges are straight when boxes overlap on an axis, an elbow otherwise; a
  label is the third element.
- `active` dims everything else; `route` (edge ids `a>b`) is the path the
  token travels during the hold. Same `flow` name + heading on consecutive
  beats → restyle in place (walk a process step by step).
- Keep rows ≤ 4–5 boxes at 1080p; wrap longer chains into a second row
  (snake: row 0 left→right, row 1 right→left). Six boxes in one row render
  too small to read.
- Do not draw an edge that has to pass through other boxes (e.g. a loop back
  to the start of a long row); say "repeat" in a pill instead.

## Rules that keep diagrams professional

1. **One idea per beat.** Reuse the same circuit/flow across consecutive
   paragraphs and move the focus, pulses and route with the narration.
2. **Text must not collide.** Chip titles sit in a band above the pins;
   labels are measured, not estimated; check a 1080p frame of every new
   diagram, not only 480p previews.
3. **Live motion must be safe.** Updaters freeze automatically when a beat
   fades out (rebuilding text mid-FadeOut crashes Manim's interpolation);
   live charts start moving only after their entrance.
4. **Render with `--disable_caching`.** Diagram motion is time-driven;
   Manim's cache only sees the starting state and would replay stale video.
5. **Redraw, don't paste.** Vendor block diagrams, wiring photos and
   datasheet figures are references: redraw them as themed schematics, and
   correct facts the project has verified (e.g. an I²C address).
