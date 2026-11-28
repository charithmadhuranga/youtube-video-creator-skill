# Claude Code (Claude)

Claude Code discovers Agent-Skills-standard folders containing a `SKILL.md`
in:

```
~/.claude/skills/youtube-video-creator-skill/SKILL.md          # personal
<project>/.claude/skills/youtube-video-creator-skill/SKILL.md  # project
```

## Install

```bash
./install.sh                # personal: ~/.claude/skills + ~/.agents/skills
./install.sh --project .    # also <project>/.claude/skills
```

Or manually:

```bash
mkdir -p ~/.claude/skills
cp -r youtube-video-creator-skill ~/.claude/skills/
```

Verify: start a new Claude Code session and run `/skills` (or ask
"what skills are available?") — `youtube-video-creator-skill` should be
listed with its description.

## Invocation

- Skills are matched by the `description` frontmatter: ask for things like
  "build videos from my narration markdown and mp3s", "re-render chapter 3
  with the fixed narration", "add DrawCMS diagrams to this series".
- Or invoke explicitly: "use the youtube-video-creator skill to ...".

## Claude Code specifics

- The skill loads its `SKILL.md` into context on match; follow its fast path
  and open only the `references/` file needed for the current step (they are
  deliberately separate to keep context small).
- For multi-step builds, prefer delegating long renders to a background
  task/`run_in_background` and verify with the probes when they finish.
- `agents/AGENTS.md` in this skill is the same core instruction set — paste
  it into a repo's `CLAUDE.md` if you want the rules always-on without the
  full skill.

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
