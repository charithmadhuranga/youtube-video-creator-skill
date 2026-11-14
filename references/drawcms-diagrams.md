# DrawCMS diagrams — authoring and integration

Diagrams are authored as typed JSON specs in `.drawcms/`, validated by the
real DrawCMS engine, and rendered by the `architecture` beat straight from
the build receipt. **The receipt is the source of truth** for topology,
positions and connector routes — never hand-edit `.built.json`.

## The loop

```bash
# author .drawcms/<name>.json  (diagramType + nodes + edges + beats)
PY video/build.py diagram        # rebuilds every receipt, prints warnings
```

`build.py diagram` loops all specs (skipping `*.built.json`, `*.stash.json`,
`config.json`), reads `diagramType`, runs:

```
node ~/.agents/skills/drawcms/bin/drawcms.mjs build <type> <spec> --json
```

and writes `<name>.built.json`. **Zero warnings is the bar** — a warning
(`OVERLAPPING_ELEMENTS`, `CONNECTOR_LABEL_COLLISION`) means the canvas is
degraded; fix positions until it clears. The CLI path can be overridden with
`DRAWCMS_CLI`.

Authoring vocabulary (node/edge types per diagram type) lives in the
**drawcms skill** (`~/.agents/skills/drawcms/references/vocabulary.md`) —
name the technology first, then pick the closest mark (a Redis cache is
`infra-redis`, not a generic box). This skill only covers what the video
pipeline needs on top.

## Spec shape

```json
{
  "name": "MicroClassify training loop",
  "diagramType": "flowchart",          // architecture | flowchart | data-flow | ...
  "nodes": [
    { "id": "load", "label": "Load and transform - image batches",
      "type": "process",
      "position": { "x": 440, "y": 60 } }        // optional hand layout
  ],
  "edges": [
    { "source": "load", "target": "forward", "label": "batches" }
  ],
  "beats": [                                     // story steps for the receipt
    { "title": "...", "description": "...",
      "nodeIds": ["load"], "edgeIds": ["load>forward"] }
  ]
}
```

- **Omit `position`** for automatic layout (preferred for architecture /
  data-flow graphs).
- **Hand positions when you need a shape.** The engine *preserves* given
  positions and auto-sizes node widths from labels — used for flowchart
  snakes (row1 → row 2 back → row 3) and 2-row architecture layouts. Always
  re-check widths: an auto-sized wide node can touch its neighbour
  (`OVERLAPPING_ELEMENTS`) — nudge x until the build is clean.
- **Edge labels** are optional. Strip them when they collide with node text
  (a clean unlabeled diagram beats a labeled mess); the beats array keeps
  the semantic grouping.
- **Edge key** used by the video spec is `"<source>><target>"`.

## Wiring into beats

```python
{"type": "architecture", "paras": (10, 14),
 "diagram": "training-loop",          # spec stem; omit → first receipt
 "heading": "One training step",
 "nodes": ["load", "forward", "loss"],
 "edges": ["load>forward", "forward>loss"]}
```

- `nodes`/`edges` = the highlight subset for that beat (omit → everything
  highlighted). Walk through the diagram across beats: each beat lights the
  part the narrator is talking about while the rest dims.
- **≤ 4 highlighted edges** → edge labels show; beyond that they're hidden
  automatically (`_arch_style`). Design highlight subsets accordingly.
- **Consecutive beats on the same diagram with the same `heading`** reuse
  the on-screen wrapper: no re-entry, just an animated highlight transition.
  Keep the heading identical when you intend a walkthrough; change it when
  you want a fresh entrance.
- Diagrams render inside the content band via uniform scale
  (`_r_architecture`); node labels auto-fit their boxes (`_node_label`).
  You don't compensate for these in the spec — but see the label rules below.

## Layout rules that survive the engine + the band

1. **≤ 12 nodes per diagram** for video. The band fits ~13.9 × 5.95 units;
   denser graphs shrink past readability.
2. **Label format `Name - detail`**: primary bold, detail muted below.
   Keep the primary ≤ ~16 characters — narrow boxes shrink it to 11pt and a
   longer token still fits on one line, but legibility dies past that.
   Avoid tokens that need mid-word breaks (`InferenceEngine` is fine at
   11–16pt; `MicroClassifyApplicationEngine` is not).
3. **Flowcharts: hand-lay a snake.** Auto layout of a10-node flowchart
   collapses into one wide row of unreadable boxes. Give row 1
   (start→…), row 2 right-to-left (…→decide), row 3 (…) explicit
   `position`s with equal gaps; keep decision nodes (taller, h=192) clear of
   neighbours.
4. **Equalize gaps when a connector label must fit**: a 46px gap between
   boxes produces `CONNECTOR_LABEL_COLLISION` — widen to equal gaps.
5. **Routes must exist on every edge** — the renderer draws
   `data.diagramRoute.points`; a receipt with unrouted edges draws nothing
   between those nodes. `build.py diagram` output tells you the count.
6. **Auto layout is fine for data-flow/architecture graphs** — check the
   built node bounds (`position` + `style.width/height`) when warnings
   appear rather than hand-placing everything preemptively.

## Multi-diagram scenes

A scene may switch diagrams (different beats, different specs): the cache is
per name and the active node/edge/label maps swap with it. The heading wrapper
key includes the diagram, so switching diagrams always re-enters cleanly.

## Checklist before rendering

- [ ] `build.py diagram` → all specs `ok`, **0 warnings**, every edge routed
- [ ] Every `diagram` referenced in `segments.py` matches a spec stem
- [ ] Highlight subsets ≤ 4 edges when you want labels visible
- [ ] Same-heading walkthroughs confirmed consecutive in `segments.py`
- [ ] One full-res frame of each diagram beat inspected (labels inside
      boxes, heading below header rule, nothing clipped) — `verification.md`
