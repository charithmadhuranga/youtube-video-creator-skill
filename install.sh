#!/usr/bin/env bash
# Install youtube-video-creator-skill into agent skill directories.
#
#   ./install.sh              # symlink (default) into ~/.agents/skills + ~/.claude/skills
#   ./install.sh --copy       # copy instead of symlink
#   ./install.sh --cursor     # additionally write the Cursor rule
#   ./install.sh --project DIR  # also install as a project skill in DIR/.opencode/skill + DIR/.claude/skills
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="youtube-video-creator-skill"
MODE="symlink"
CURSOR=0
PROJECT=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --copy)     MODE="copy" ;;
    --cursor)   CURSOR=1 ;;
    --project)  PROJECT="$2"; shift ;;
    -h|--help)  sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 1 ;;
  esac
  shift
done

place() { # place <target-dir>
  local dir="$1"
  mkdir -p "$dir"
  local target="$dir/$NAME"
  if [[ -e "$target" || -L "$target" ]]; then
    rm -rf "$target"
  fi
  if [[ "$MODE" == "copy" ]]; then
    cp -r "$SRC" "$target"
    echo "copied  -> $target"
  else
    ln -s "$SRC" "$target"
    echo "linked  -> $target"
  fi
  # never ship local junk into the copies
  rm -rf "$target/__pycache__" "$target/templates/video/__pycache__" 2>/dev/null || true
}

# Agent Skills standard locations
place "$HOME/.agents/skills"     # OpenCode / generic agent-skills hosts
place "$HOME/.claude/skills"     # Claude Code (personal)

# Project-level installs
if [[ -n "$PROJECT" ]]; then
  place "$PROJECT/.opencode/skill"
  place "$PROJECT/.claude/skills"
fi

# Cursor rule adapter
if [[ "$CURSOR" == "1" ]]; then
  mkdir -p "$HOME/.cursor/rules"
  cp "$SRC/agents/cursor.mdc" "$HOME/.cursor/rules/youtube-video-creator.mdc"
  echo "cursor  -> $HOME/.cursor/rules/youtube-video-creator.mdc"
fi

echo
echo "done. Verify with:  ls $HOME/.agents/skills/$NAME/SKILL.md"
echo "agents that do not read skill directories: see $SRC/agents/AGENTS.md"
