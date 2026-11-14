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
