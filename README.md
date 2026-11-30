# youtube-video-creator-skill

A reusable coding-agent skill that builds three kinds of videos:

1. **Tutorials**: narration-synchronised Manim videos, one chapter per
   narration markdown + mp3 pair plus one combined video, with animated DrawCMS
   diagrams, centred typographic motion graphics and verified audio↔visual sync.
2. **Screen demos**: narration-free walkthroughs of a real web app. Playwright
   drives the UI (animated cursor, click ripples, human-speed typing) while a
   CDP screencast records crisp 1080p30. Manim adds professional text
   animation: a title card, numbered section bumpers, lower-third captions and
   spotlights timed to the recorded actions, an outro, an optional music bed
   and YouTube chapter timestamps.
3. **Shorts**: vertical 1080×1920 clips (≤ 59 s) for TikTok, YouTube Shorts and
   Reels, cut from the demo recordings: a hook in the first second, kinetic
   pop-in headlines with accent emphasis blocks, focus crops with a slow
   push-in over blurred footage, text kept inside the platform safe zone, and
   an end-card call to action plus a cover image.

Built from the pipeline used for the MicroClassify tutorial series
(14 chapters, 30:09) and packaged so any agent (OpenCode, Claude Code,
Cursor, Gemini, or anything that reads `AGENTS.md`) can rebuild or extend
videos the same way.

```
narration/*.md + *.mp3  ──►  verify (ASR)  ──►  beats spec (paragraph ranges)
        │                                              │
        └──────────── real audio durations ◄── timing.py ┘
                             │
                    Manim scenes (beats.py)
                             │        ▲
                    render 1080p30    │ DrawCMS receipts (.drawcms/)
                             │
                    mux narration ──► concat ──► final/01..N.mp4 + full.mp4
```

## What's inside

| Path | What it is |
|---|---|
| `SKILL.md` | The skill entry point: fast path + invariants (agents read this first) |
| `references/workflow.md` | End-to-end commands, project layout, iteration loops |
| `references/narration-sync.md` | ASR verification, paragraph model, timing math |
| `references/manim-beats.md` | Scene engine, beat vocabulary, adding beat types |
| `references/text-animation.md` | Type scale, centering, entrance-animation rules |
| `references/drawcms-diagrams.md` | Diagram spec authoring + video integration rules |
| `references/screen-demo.md` | Screen-demo mode: recorder API, spec, caption rules, failure table |
| `references/shorts.md` | Shorts mode: safe zones, short.json, kinetic text rules, failure table |
| `references/diagrams.md` | Circuit, chart and flow beats |
| `references/demo-clips.md` | Cut to specific demo moments inside narrated tutorials (`<!-- demo: … -->` cues) |
| `references/verification.md` | Probes, frame grids, bounds checks, failure table |
| `templates/video/` | The complete working pipeline (`beats`, `timing`, `segments`, `scenes`, `theme`, `build`) |
| `templates/fixtures/` | 3-chapter fixture narration for a first smoke run |
| `templates/.drawcms/` | Example architecture diagram spec |
| `templates/smoke_test.py` | Proves the scaffold: receipts → schedule → all beats build |
| `templates/verify_narration.py` | faster-whisper md↔mp3 word-for-word checker |
| `templates/demo/` | Screen-demo recorder, Manim overlays, build orchestrator, fixture app |
| `templates/demo_smoke_test.py` | End-to-end demo smoke test (record → overlays → compose → concat) |
| `agents/` | Per-agent adapters (OpenCode, Claude Code, Cursor, AGENTS.md, Gemini) |
| `install.sh` | Symlinks the skill into agent skill directories |

## Install

```bash
./install.sh                    # links into ~/.agents/skills and ~/.claude/skills
./install.sh --copy             # copies instead of symlinking
./install.sh --cursor           # also writes ~/.cursor/rules/youtube-video-creator.mdc
```

Per-agent details and manual steps: `agents/opencode.md`, `agents/claude.md`,
`agents/cursor.mdc`, `agents/AGENTS.md`, `agents/other-agents.md`.

## Quickstart (in a new project)

```bash
SKILL=~/.agents/skills/youtube-video-creator-skill
mkdir -p my-series/{narration,.drawcms,video}
cp -r "$SKILL/templates/video/."            my-series/video/
cp -r "$SKILL/templates/fixtures/narration/." my-series/narration/
cp -r "$SKILL/templates/.drawcms/."         my-series/.drawcms/
cd my-series
uv venv .venv && uv pip install --python .venv/bin/python manim

python "$SKILL/templates/smoke_test.py"     # prove the scaffold
python "$SKILL/templates/verify_narration.py" narration/   # once real mp3s land

# then: author segments.py beats → schedule → render → verify → mux → concat
PY() { .venv/bin/python; }
.venv/bin/python video/build.py schedule
.venv/bin/python video/build.py render intro --force
.venv/bin/python video/build.py mux --force
.venv/bin/python video/build.py concat
```

Full instructions: `SKILL.md` → `references/workflow.md`.

## Quickstart: screen demo

```bash
SKILL=~/.agents/skills/youtube-video-creator-skill
mkdir -p my-demo/demo && cd my-demo
cp -r "$SKILL/templates/demo/recorder" "$SKILL/templates/demo/video" demo/
cp "$SKILL/templates/demo/fixtures/"{demo.json,shots.mjs} demo/   # then edit for your app
uv venv .venv && uv pip install --python .venv/bin/python manim
npm i -D playwright && npx playwright install chromium   # or DEMO_NODE_MODULES=<repo>/node_modules

.venv/bin/python demo/video/demo_build.py record        # Playwright → demo/recordings/
.venv/bin/python demo/video/demo_build.py overlays      # Manim cards + caption tracks
.venv/bin/python demo/video/demo_build.py compose
.venv/bin/python demo/video/demo_build.py concat        # → demo/final/<slug>.mp4 + chapters.txt
```

Details: `references/screen-demo.md`.

## Animated circuits, charts and flows

Tutorial beats for engineering content: `circuit` (schematics from
`circuits/*.json`, nets coloured by signal, travelling pulses, glowing LED
strips), `chart` (CIE-style curves, live PWM, partition bars, packet layouts,
timelines, bounded queues, tick plots) and `flow` (architecture and
workflows with a moving token). Preview with `video/preview.py`; details in
`references/diagrams.md`.

## Demo clips inside tutorials

Put `<!-- demo: devices 4.2-12.2 label="Adding a light" -->` above a
narration paragraph and that window of `demo/recordings/devices.mp4` plays in
a framed box while the paragraph is spoken (`timing.cue_beats` +
`build.py mux`). Check fit with `templates/check_cues.py`. Details:
`references/demo-clips.md`.

## Quickstart: short (TikTok / YouTube Shorts / Reels)

After recording a screen demo:

```bash
cp "$SKILL/templates/demo/fixtures/short.json" demo/       # pick beats from demo/recordings/*.json
.venv/bin/python demo/video/short_build.py plan            # timeline, must be ≤ 59 s
.venv/bin/python demo/video/short_build.py all [--music bed.mp3]   # → demo/final/<slug>.mp4 + cover
```

Details: `references/shorts.md`.

## Requirements

Python ≥ 3.10, Manim Community 0.22.x (in `.venv`), ffmpeg/ffprobe, and — for
diagrams — Node + the `drawcms` CLI (`~/.agents/skills/drawcms`, override
with `DRAWCMS_CLI`). `faster-whisper` for narration verification. Screen
demos also need Node and Playwright with Chromium.

## License

MIT
