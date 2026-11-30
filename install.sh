#!/bin/sh
# GROUNDTRUTH installer for Claude Code and Codex (skill + runtime).
#
#   curl -fsSL https://raw.githubusercontent.com/larswillrich/groundtruth/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/larswillrich/groundtruth/main/install.sh | sh -s -- --project
#
# Default: installs the skill for the current user, for every agent found
#   Claude Code -> ~/.claude/skills/groundtruth
#   Codex       -> ~/.agents/skills/groundtruth
# --project: installs into ./.claude/skills and ./.agents/skills instead (commit it, and the whole team has it).
# Then pre-installs the Python runtime into ~/.groundtruth (skip with GROUNDTRUTH_SKIP_RUNTIME=1).
set -e

REPO="larswillrich/groundtruth"
REF="${GROUNDTRUTH_REF:-main}"
SCOPE="user"
[ "$1" = "--project" ] && SCOPE="project"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "→ Downloading GROUNDTRUTH skill ($REF) ..."
curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar -xz -C "$TMP"
SKILL_SRC="$(find "$TMP" -maxdepth 3 -type d -path '*/skills/groundtruth' | head -n 1)"
[ -n "$SKILL_SRC" ] || { echo "skill folder not found in download" >&2; exit 1; }

if [ "$SCOPE" = "project" ]; then
  TARGETS="./.claude/skills ./.agents/skills"
else
  TARGETS=""
  if command -v claude >/dev/null 2>&1 || [ -d "$HOME/.claude" ]; then TARGETS="$TARGETS $HOME/.claude/skills"; fi
  if command -v codex >/dev/null 2>&1 || [ -d "$HOME/.codex" ]; then TARGETS="$TARGETS $HOME/.agents/skills"; fi
  [ -n "$TARGETS" ] || TARGETS="$HOME/.claude/skills $HOME/.agents/skills"
fi

for dir in $TARGETS; do
  mkdir -p "$dir"
  rm -rf "$dir/groundtruth"
  cp -R "$SKILL_SRC" "$dir/groundtruth"
  chmod +x "$dir/groundtruth/scripts/gt"
  echo "✓ Skill installed: $dir/groundtruth"
  LAUNCHER="$dir/groundtruth/scripts/gt"
done

if [ -z "$GROUNDTRUTH_SKIP_RUNTIME" ]; then
  echo "→ Preparing runtime (one-time, ~30s) ..."
  GROUNDTRUTH_MANAGED_ONLY=1 "$LAUNCHER" --version || echo "! Runtime not installed yet; the skill will retry on first use." >&2
fi

cat <<'MSG'

GROUNDTRUTH is ready. Open Claude Code or Codex and say:

    "Run the GROUNDTRUTH demo"                    (synthetic bank programme)
    "Set up GROUNDTRUTH for my programme"         (bring your Jira export)

Claude Code: /groundtruth   ·   Codex: $groundtruth
MSG
