---
name: youtube-video-creator-skill
description: Build three kinds of videos - (1) narration-synchronised Manim YouTube tutorial series from narration markdown + mp3 pairs (beats, timing against real audio, DrawCMS diagrams, mux, concat), (2) narration-free project screen demos of a web app, recorded with Playwright (animated cursor, click ripples, CDP screencast at 1080p30) and finished with professional Manim text animation - title card, numbered section bumpers, lower-third captions and spotlights timed to the recorded actions, music bed, YouTube chapters, and (3) vertical 1080x1920 shorts for TikTok, YouTube Shorts and Reels cut from the demo recordings, with a hook, kinetic pop-in text with accent emphasis blocks, focus crops with push-in, and an end-card call to action. Use when the user wants a tutorial video series, a product/project demo or screen recording of a web UI, a short/TikTok/Reel, or any combination.
license: MIT
metadata:
  version: "2.4"
  author: community
---

# YouTube video creator — tutorials and screen demos

Three modes share one palette and theme file:

| Mode | Input | Output | Read |
|---|---|---|---|
| **Tutorial** (narrated) | narration `.md` + `.mp3` per chapter | Manim motion-graphics chapters + full video, synced to the voice | this file → `references/workflow.md` |
| **Screen demo** (no narration) | a running web app + `demo.json` + `shots.mjs` | Playwright screen recording per section with animated captions, bumpers, title/outro, chapters | `references/screen-demo.md` |
| **Short** (vertical, no narration) | the demo's recordings + `short.json` | 1080×1920, ≤ 59 s: hook, kinetic pop-in text, focus crops, end-card CTA, cover image | `references/shorts.md` |

Engineering tutorials get **animated technical diagrams**: `circuit`
schematics (chips, MOSFETs, strips, buses with travelling signal pulses),
`chart`s (curves, live PWM, partition bars, byte layouts, timelines, queues)
and `flow`s (architecture and workflows with a moving token) →
`references/diagrams.md`.

A narrated tutorial can **cut to specific moments of the demo recordings**
while the narrator explains them: `<!-- demo: section from-to -->` cues in
the narration become `clip` beats → `references/demo-clips.md`.

Pick **short** for TikTok / YouTube Shorts / Reels: it is always cut from a
recorded screen demo, so record the demo first. Pick **screen demo** when the user wants to *show the product working* (a
demo, walkthrough, feature tour, README/landing video) or has no narration
yet. Pick **tutorial** when narration audio exists or the video must
*explain concepts*. A common sequence: record the demo first, write the
narration scripts from the same section list, then build the tutorial once
the audio is recorded (demo clips can serve as B-roll beats).

## Screen demo — fast path

1. Scaffold: copy `templates/demo/recorder` → `demo/recorder`,
   `templates/demo/video` → `demo/video`, and write `demo/demo.json` +
   `demo/shots.mjs` (start from `templates/demo/fixtures/`). Rebrand
   `demo_theme.py` from the app's design tokens.
2. Prove the toolchain: `python templates/demo_smoke_test.py --venv <venv>`.
3. Author one section at a time: `demo_build.py record <id> --headed` →
   `grid <id>` → `overlays <id>` → `compose <id>` → check frames.
4. `demo_build.py concat [--music bed.mp3]` → `final/<slug>.mp4` +
   `final/chapters.txt`.
5. Invariants (captions ≤ 7 words, before the action, never covering it, no
   secrets on screen, real state only) → `references/screen-demo.md`.

## Short — fast path

1. Record the screen demo (above). For a responsive app, also record a
   **mobile take** (`"mobile": true` spec, `--spec/--shots/--out`) so the
   short shows the app's real phone layout. `short_build.py` and `shorts.py`
   come with the demo template.
2. List the recorded markers (`demo/recordings/*.json`: caption times,
   spotlight boxes) and pick 7–10 beats with a visible change; write
   `demo/short.json` (start from `templates/demo/fixtures/short.json`).
3. `short_build.py plan [--spec short.mobile.json]` (≤ 59 s) → `all` → check
   one frame per beat, and scan for white frames (signalstats YAVG > 90).
4. Rules (hook first, ≤ 6-word headlines, one emphasis run, text only in the
   safe band, real footage, licensed music) → `references/shorts.md`.

---

# Tutorial mode — narration → Manim → DrawCMS

Turn a folder of narration scripts (one markdown + one mp3 per chapter) into a
chapter-per-video series plus one combined video, perfectly synchronised to the
narration:

```
my-series/
├── narration/            # one .md + one .mp3 per chapter
├── .drawcms/             # DrawCMS diagram specs + build receipts
├── video/                # the pipeline (from templates/video/)
│   ├── segments.py       # content spec: which beats cover which paragraphs
│   ├── timing.py         # paragraph → seconds allocation from real audio
│   ├── beats.py          # SegmentScene: renderers, animations, diagrams
│   ├── scenes.py         # one Manim scene class per segment
│   ├── theme.py          # palette + layout bands (rebrand this)
│   └── build.py          # diagram | schedule | render | mux | concat
├── schedule.json         # validated timeline (generated)
├── manim_build/          # rendered scenes (generated)
└── final/                # 01-*.mp4 … + full.mp4 (generated)
```

## When to use

- The user has (or wants to write) narration markdown + mp3 files and wants
  videos built from them.
- Rebuilding an existing series after narration fixes, content edits, or
  style changes.
- Adding chapters, re-timing beats, or adding DrawCMS diagrams to a series.

Do **not** use the tutorial mode for screen recordings or audio-less videos:
that is the screen-demo mode (`references/screen-demo.md`). Neither mode does
live-action editing.

## Prerequisites

| Tool | Needed for | Notes |
|---|---|---|
| Python ≥3.10 + venv/uv | everything | `uv venv .venv && uv pip install --python .venv/bin/python manim` (no Python headers on the system? see the failure table in `references/screen-demo.md`) |
| Manim Community (0.22.x) | rendering | `manim` binary inside `.venv/bin/` |
| ffmpeg + ffprobe | durations, mux, concat | on PATH |
| Node + DrawCMS CLI | diagrams (optional) | `~/.agents/skills/drawcms/bin/drawcms.mjs`; override with `DRAWCMS_CLI` |
| faster-whisper | narration verification (optional but recommended) | `uv pip install faster-whisper` |
| Node + Playwright (Chromium) | screen demos | reuse the project's e2e install via `DEMO_NODE_MODULES`, or `npm i -D playwright && npx playwright install chromium` |

## Fast path

Run everything from the project root (the folder holding `video/`).

0. **Scaffold.** Copy `templates/video/` → `video/`, `templates/fixtures/`
   contents → `narration/`, `templates/.drawcms/` → `.drawcms/`. Create the
   venv and install manim. Prove it works before touching content:
   `python templates/smoke_test.py` (from this skill's folder).
1. **Verify narration.** Transcribe every mp3 with faster-whisper and diff it
   against the markdown word-for-word; fix mismatches *before* building
   visuals. → `references/narration-sync.md`
2. **Author the content spec.** For each segment, split the script into
   paragraphs and give every beat a `paras: [start, end)` range. The ranges
   must **tile the script exactly** — `build.py schedule` enforces it.
   Beat text must be shorter than the narration it covers.
   → `references/manim-beats.md`
3. **Validate timing.** `.venv/bin/python video/build.py schedule` → all
   segments `OK`, total duration = sum of mp3s. Fix any tiling error now.
4. **DrawCMS diagrams (optional).** Author typed JSON specs in `.drawcms/`,
   build receipts, drive them with `architecture` beats that highlight subsets
   per beat. → `references/drawcms-diagrams.md`
5. **Preview, then render one scene first.** Iterate on visuals with
   `video/preview.py` or `manim -ql` of a chapter and a contact sheet of one
   frame per beat; then `build.py render intro --force`, check a 1080p
   frame of every new diagram, then render the rest. → `references/verification.md`
6. **Verify.** Beats probe, frame grid, full-res crops of every diagram
   beat, bounds checks. → `references/verification.md`
7. **Mux + concat.** `build.py mux --force` then `build.py concat`
   (`concat` always rebuilds). Check final durations with ffprobe.
8. **Iterate.** After any code/content change: `render <ids> --force` →
   `mux --force` → `concat`. Renders are skipped when outputs are current,
   so a restart is always safe — but **mux must be forced after a re-render**
   or you ship stale video with new audio.

Detailed command reference and layout rationale → `references/workflow.md`.

## Invariants (never violate these)

1. **Paragraph ranges tile the script.** `[0,a), [a,b), … [z,n)` with no gaps
   or overlaps. Timing derives from this; a gap = a silent stretch with no
   visuals, an overlap = double-counted seconds.
2. **Beat text ≤ narration.** The narrator says more than the card shows.
   Cards that read longer than the audio feel wrong even when sync is exact.
3. **No progress bar.** The narration audio is the timeline; a bar adds
   noise and dates the video.
4. **Centered, sized text.** Multi-line text is centered per line (Manim
   left-aligns lines by default — `_text`/`_center_lines` handle this).
   Keep the type scale in `references/text-animation.md`.
5. **Animations stagger; they never pop.** Entrances are progressive
   (LaggedStart / scaled FadeIn), fit inside ~34% of the beat, and the rest
   of the beat is a hold. The final beat fades out with a ~0.6s tail.
6. **Diagrams stay in their band.** Heading + diagram fit below the header
   rule (`_r_architecture` scales them in). Node labels must fit inside
   their boxes (auto-fit in `_node_label`); no mid-word breaks.
7. **Edge labels only when ≤4 edges are highlighted** (built into
   `_arch_style`); more than that and the diagram becomes unreadable.
8. **DrawCMS receipts are the source of truth** for diagram topology and
   layout — never hand-edit `.built.json`; edit the spec and rebuild.
9. **Force mux after re-render.** `render --force` alone leaves `final/`
   stale.

## Skill layout

| Path | Purpose |
|---|---|
| `references/workflow.md` | End-to-end pipeline, commands, iteration loops |
| `references/narration-sync.md` | ASR verification, paragraph rules, timing math |
| `references/manim-beats.md` | Beat vocabulary, scene architecture, adding beat types |
| `references/text-animation.md` | Type scale, centering, entrance-animation rules |
| `references/drawcms-diagrams.md` | Spec authoring, integration, layout rules |
| `references/screen-demo.md` | Screen-demo mode: recorder API, demo.json, captions, invariants, failure table |
| `references/shorts.md` | Shorts mode: layout safe zones, short.json, kinetic text, rules, failure table |
| `references/diagrams.md` | Circuit, chart and flow beats: spec formats, routing, motion, rules |
| `references/demo-clips.md` | Demo footage inside narrated tutorials: cue syntax, writing narration for clips, clip beats, compositing |
| `references/verification.md` | Probes, frame grids, bbox checks, failure table |
| `templates/` | Drop-in pipeline code + fixture narration + smoke test |
| `templates/demo/` | Screen-demo recorder (`recorder/record.mjs`), Manim overlays + build (`video/`), shorts (`video/shorts.py`, `video/short_build.py`), fixture app/spec/shots/short |
| `templates/video/diagrams.py` | Circuit / chart / flow builders (entrance, restyle, live motion) |
| `templates/video/preview.py` | Render any beat list without audio (`PREVIEW=beats.json manim -ql …`) |
| `templates/diagram_smoke_test.py` | Renders one beat of every diagram kind and checks each shows content |
| `templates/check_cues.py` | Lists every demo cue: clip length vs talk time, speed, hold/trim |
| `templates/clip_smoke_test.py` | Proves cue → clip beat → render → mux with footage in the frame |
| `templates/demo_smoke_test.py` | Proves the demo + shorts toolchain: record → overlays → compose → concat → grid → short |
| `agents/` | Adapters for OpenCode, Claude Code, Cursor, AGENTS.md |
| `install.sh` | Symlink this skill into `~/.agents/skills` and `~/.claude/skills` |
