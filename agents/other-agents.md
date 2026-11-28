# Other agents

For agents without a skill directory convention, this skill ships two
always-on artifacts: `agents/AGENTS.md` (the distilled rules) and the
`templates/` pipeline. Wire them in per tool:

## Universal: AGENTS.md (Codex, Amp, Jules, opencode-style AGENTS hosts)

Copy the skill's `agents/AGENTS.md` into the repository root as `AGENTS.md`
(or `NOTES.md` if the root file exists — prepend instead of overwriting).
Agents that auto-read `AGENTS.md` then get the rules every session:

```bash
cp youtube-video-creator-skill/agents/AGENTS.md my-series/AGENTS.md
```

## Gemini CLI

Append the contents of `agents/AGENTS.md` to the project `GEMINI.md`
(create it if absent):

```bash
cat youtube-video-creator-skill/agents/AGENTS.md >> my-series/GEMINI.md
```

## Cursor

```bash
./install.sh --cursor     # writes ~/.cursor/rules/youtube-video-creator.mdc
# or project-scoped:
cp agents/cursor.mdc my-series/.cursor/rules/youtube-video-creator.mdc
```

The rule is `alwaysApply: false` with a description — Cursor offers it when
the task matches (building/rebuilding narration videos).

## Windsurf

```bash
cp agents/AGENTS.md my-series/.windsurfrules
```

## Aider

```bash
cat agents/AGENTS.md >> my-series/CONVENTIONS.md
# then: aider --read CONVENTIONS.md
```

## Cline / Roo Code

Put `agents/AGENTS.md` in `.clinerules/` (Cline) or `.roo/rules/` (Roo):

```bash
mkdir -p my-series/.clinerules
cp agents/AGENTS.md my-series/.clinerules/youtube-video-creator.md
```

## Any agent at all

The skill is plain files: point the agent at the folder and say
"follow `SKILL.md` in this folder". Nothing in the pipeline depends on a
specific harness — `templates/` is runnable with any Python ≥ 3.10.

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
