# OpenCode

OpenCode discovers Agent-Skills-standard folders containing a `SKILL.md`.
This skill is installed to (or symlinked from):

```
~/.agents/skills/youtube-video-creator-skill/SKILL.md     # personal (default)
<project>/.opencode/skill/youtube-video-creator-skill/    # project-level
```

## Install

```bash
./install.sh                 # symlinks into ~/.agents/skills
./install.sh --project .     # also into ./.opencode/skill for one repo
```

Verify: restart OpenCode (or run `/reload`) and the skill should appear in
the available-skills list as `youtube-video-creator-skill`.

## Invocation

- **Automatic**: the skill's `description` triggers when the user asks to
  build/rebuild/extend narration-driven tutorial videos ("turn these mp3 and
  markdown files into videos", "re-render after the narration fix", "add a
  diagram to chapter 5").
- **Explicit**: `use the youtube-video-creator-skill to ...`

## Notes for OpenCode sessions

- On activation, read `SKILL.md` fully; it is a bounded fast path — only open
  the `references/` file for the current step.
- Run commands from the project root; use `.venv/bin/python` for `build.py`.
- Use the `drawcms` skill (separately installed) for anything beyond the
  diagram-spec basics in `references/drawcms-diagrams.md`.
- Probes and frame-grid snippets in `references/verification.md` are
  copy-paste ready; composite grids into ONE image and read it once (parallel
  image reads can go stale).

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
