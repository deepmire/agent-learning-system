#!/usr/bin/env bash
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
SHARED_DIR=""
WORKSPACE=""

while (($#)); do
  case "$1" in
    --shared-dir)
      SHARED_DIR="${2:?Usage: bash install.sh --shared-dir PATH [--workspace PATH]}"
      shift 2
      ;;
    --workspace)
      WORKSPACE="${2:?Usage: bash install.sh --shared-dir PATH [--workspace PATH]}"
      shift 2
      ;;
    -h|--help)
      echo "Usage: bash install.sh --shared-dir PATH [--workspace PATH]"
      echo "  --shared-dir PATH  User-chosen directory for all shared instructions and rules."
      echo "  --workspace PATH   Optional workspace root for project-level agent pointers."
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

[[ -n "$SHARED_DIR" ]] || { echo "You must choose a shared directory with --shared-dir PATH" >&2; exit 2; }
SHARED_DIR="$(mkdir -p "$SHARED_DIR" && cd "$SHARED_DIR" && pwd)"
if [[ -n "$WORKSPACE" ]]; then
  WORKSPACE="$(cd "$WORKSPACE" && pwd)"
fi

for rel in HARNESS.md RULES.md PROJECTS.md skills/self-improving/SKILL.md skills/self-improving/references/skill-authoring.md skills/self-improving/assets/SKILL.template.md skills/self-improving/LICENSE scripts/integrate_workspace.py scripts/integrate_agent_globals.py; do
  [[ -f "$SRC/$rel" ]] || { echo "Incomplete source checkout; missing: $rel" >&2; exit 2; }
done

mkdir -p "$SHARED_DIR/skills/self-improving/references" "$SHARED_DIR/skills/self-improving/assets"
for rel in HARNESS.md PROJECTS.md; do
  if [[ -f "$SHARED_DIR/$rel" ]]; then
    cp "$SHARED_DIR/$rel" "$SHARED_DIR/$rel.bak.$(date +%Y%m%d-%H%M%S)"
  fi
  cp "$SRC/$rel" "$SHARED_DIR/$rel"
done
if [[ ! -f "$SHARED_DIR/RULES.md" ]]; then
  cp "$SRC/RULES.md" "$SHARED_DIR/RULES.md"
else
  echo "Preserved existing rules: $SHARED_DIR/RULES.md"
fi

cp "$SRC/skills/self-improving/SKILL.md" "$SHARED_DIR/skills/self-improving/SKILL.md"
cp "$SRC/skills/self-improving/references/skill-authoring.md" "$SHARED_DIR/skills/self-improving/references/skill-authoring.md"
cp "$SRC/skills/self-improving/assets/SKILL.template.md" "$SHARED_DIR/skills/self-improving/assets/SKILL.template.md"
cp "$SRC/skills/self-improving/LICENSE" "$SHARED_DIR/skills/self-improving/LICENSE"

if [[ -n "$WORKSPACE" ]]; then
  python3 "$SRC/scripts/integrate_workspace.py" --workspace "$WORKSPACE" --shared-dir "$SHARED_DIR"
fi

# Install agent-global discovery pointers. Existing files are backed up before managed edits.
python3 "$SRC/scripts/integrate_agent_globals.py" --home "$HOME" --shared-dir "$SHARED_DIR"

# Portable Agent Skills discovery links; never replace an existing path.
for target in "$HOME/.agents/skills/self-improving" "$HOME/.codex/skills/self-improving" "$HOME/.cursor/skills/self-improving" "$HOME/.config/opencode/skills/self-improving" "$HOME/.pi/agent/skills/self-improving"; do
  mkdir -p "$(dirname "$target")"
  if [[ -e "$target" || -L "$target" ]]; then
    echo "Existing skill path left untouched: $target"
  else
    ln -s "$SHARED_DIR/skills/self-improving" "$target"
    echo "Linked skill: $target"
  fi
done

echo
echo "Shared instructions installed at: $SHARED_DIR"
echo "Cursor may require Developer: Reload Window or a restart to load its local plugin."
echo "No runtime database, hooks, or background service are required."
