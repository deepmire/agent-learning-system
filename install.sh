#!/usr/bin/env bash
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE=""
while (($#)); do
  case "$1" in
    --workspace) WORKSPACE="${2:?Usage: bash install.sh --workspace PATH}"; shift 2 ;;
    -h|--help) echo "Usage: bash install.sh --workspace PATH"; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$WORKSPACE" ]] || { echo "Specify --workspace PATH" >&2; exit 2; }
WORKSPACE="$(cd "$WORKSPACE" && pwd)"
DEST="$WORKSPACE/.agent-shared"
for rel in HARNESS.md RULES.md PROJECTS.md skills/shared-working/SKILL.md scripts/integrate_workspace.py; do
  [[ -f "$SRC/$rel" ]] || { echo "Incomplete source checkout; missing: $rel" >&2; exit 2; }
done
mkdir -p "$DEST/skills/self-improving"
for rel in HARNESS.md PROJECTS.md; do
  [[ ! -f "$DEST/$rel" ]] || cp "$DEST/$rel" "$DEST/$rel.bak.$(date +%Y%m%d-%H%M%S)"
  cp "$SRC/$rel" "$DEST/$rel"
done
if [[ ! -f "$DEST/RULES.md" ]]; then cp "$SRC/RULES.md" "$DEST/RULES.md"; else echo "Preserved existing rules: $DEST/RULES.md"; fi
cp "$SRC/skills/shared-working/SKILL.md" "$DEST/skills/self-improving/SKILL.md"
python3 "$SRC/scripts/integrate_workspace.py" --workspace "$WORKSPACE"
for target in "$HOME/.agents/skills/self-improving" "$HOME/.codex/skills/self-improving" "$HOME/.cursor/skills/self-improving" "$HOME/.config/opencode/skills/self-improving" "$HOME/.pi/agent/skills/self-improving"; do
  mkdir -p "$(dirname "$target")"
  if [[ -e "$target" || -L "$target" ]]; then echo "Existing skill path left untouched: $target"; else ln -s "$DEST/skills/self-improving" "$target"; echo "Linked skill: $target"; fi
done
echo "Shared files installed in: $DEST"
echo "No runtime scripts, database, or background service are required."
