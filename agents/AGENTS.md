# AGENTS.md — build narration-synchronised Manim videos

You are building chapter-per-video series from narration markdown + mp3
pairs using the `youtube-video-creator-skill` pipeline (Manim render, DrawCMS
diagrams, ffmpeg mux/concat).

The full skill lives at `~/.agents/skills/youtube-video-creator-skill/`
(fallback: wherever this file's repository stores it). Read its `SKILL.md`
first, then only the reference for the step you are on:

| Task | Read |
|---|---|
| Scaffolding, commands, iteration loops | `references/workflow.md` |
| Script/audio verification, paragraph timing | `references/narration-sync.md` |
| Beat types, scene engine, playback pacing | `references/manim-beats.md` |
| Type scale, centering, animation language | `references/text-animation.md` |
| DrawCMS specs + diagram beats | `references/drawcms-diagrams.md` |
| Probes, frame grids, failure table | `references/verification.md` |

## Project layout

```
narration/<id>.md + <id>.mp3   # one pair per chapter
.drawcms/<name>.json            # diagram specs (+ .built.json receipts)
video/segments.py               # beats with paras: [start,end) ranges
video/timing.py beats.py scenes.py theme.py build.py
schedule.json  manim_build/  final/   # generated
```

## Non-negotiable rules

1. Beat `paras` ranges must tile each script exactly — never overlap, never
   gap. `video/build.py schedule` validates; run it after every change.
2. Verify md↔mp3 with `templates/verify_narration.py` before trusting any
   timing (threshold 0.93). Re-verify after ANY narration or script edit.
3. Beat/card text is shorter than the narration it covers.
4. No progress bar. Multi-line text is centered per line (use `_text`).
5. Diagrams come only from `.drawcms/*.built.json` receipts — edit the spec,
   run `build.py diagram`, target **0 warnings** with every edge routed.
6. Consecutive architecture beats reuse the wrapper only when `diagram` and
   `heading` are identical (highlight walkthrough); otherwise it re-enters.
7. Verify with the beats probe + one composite frame grid BEFORE muxing.
8. After any re-render: `build.py mux --force` then `build.py concat`.
   Plain `mux` skips existing outputs and ships stale video.

## Standard command sequence

```bash
.venv/bin/python video/build.py schedule
.venv/bin/python video/build.py diagram
.venv/bin/python video/build.py render <ids> --force
.venv/bin/python video/build.py mux --force
.venv/bin/python video/build.py concat
```

Render format is fixed: 1920×1080 @ 30fps. Keep `theme.py` branding and the
type scale consistent across the whole series — uniformity is the style.

## Screen demos (no narration)

For a narration-free product demo of a web app (Playwright recording,
animated cursor, Manim title/section cards, lower-third captions and
spotlights, music bed, YouTube chapters) follow `references/screen-demo.md`:
scaffold `templates/demo/` into `demo/`, write `demo.json` + `shots.mjs`, then
`demo/video/demo_build.py record → overlays → compose → concat`. Prove the
toolchain first with `templates/demo_smoke_test.py --venv <venv>`.

## Shorts (TikTok / YouTube Shorts / Reels)

Vertical 1080x1920 shorts are cut from a recorded screen demo: write
`demo/short.json` (beats from `demo/recordings/*.json` marker times, focus
crops, `*emphasis*` headlines), then `demo/video/short_build.py all`.
Rules and layout safe zones: `references/shorts.md`.
