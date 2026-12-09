#!/usr/bin/env bash
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${ALS_HOME:-$HOME/.agent-learning-system}"
WORKSPACE=""

while (($#)); do
  case "$1" in
    --integrate-workspace)
      WORKSPACE="${2:?Usage: --integrate-workspace PATH}"
      shift 2
      ;;
    -h|--help)
      echo "Usage: bash install.sh [--integrate-workspace WORKSPACE_PATH]"
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

required=(HARNESS.md RULES.md AGENTS.md README.md skills/shared-working/SKILL.md)
for rel in "${required[@]}"; do
  [[ -f "$SRC/$rel" ]] || { echo "Incomplete source checkout; missing: $rel" >&2; exit 2; }
done

mkdir -p "$DEST"
for rel in HARNESS.md AGENTS.md README.md; do
  if [[ -f "$DEST/$rel" ]]; then
    cp "$DEST/$rel" "$DEST/$rel.bak.$(date +%Y%m%d-%H%M%S)"
  fi
  cp "$SRC/$rel" "$DEST/$rel"
done

# RULES.md is user-owned learning. Create it once; never overwrite it on upgrade.
if [[ ! -f "$DEST/RULES.md" ]]; then
  cp "$SRC/RULES.md" "$DEST/RULES.md"
else
  echo "PRESERVED existing shared rules: $DEST/RULES.md"
fi

mkdir -p "$DEST/skills/shared-working"
cp "$SRC/skills/shared-working/SKILL.md" "$DEST/skills/shared-working/SKILL.md"

for target in \
  "$HOME/.agents/skills/shared-working" \
  "$HOME/.codex/skills/shared-working" \
  "$HOME/.cursor/skills/shared-working" \
  "$HOME/.config/opencode/skills/shared-working" \
  "$HOME/.pi/agent/skills/shared-working"; do
  mkdir -p "$(dirname "$target")"
  if [[ -e "$target" || -L "$target" ]]; then
    echo "PRESERVED $target"
  else
    ln -s "$DEST/skills/shared-working" "$target"
    echo "LINKED $target"
  fi
done

if [[ -n "$WORKSPACE" ]]; then
  python3 "$SRC/scripts/integrate_workspace.py" --workspace "$WORKSPACE"
fi

echo
echo "Installed shared instructions at: $DEST"
echo "Configure each agent to read:"
echo "  $DEST/HARNESS.md"
echo "  $DEST/RULES.md"
