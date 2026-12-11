#!/usr/bin/env bash
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
SHARED_DIR=""
WORKSPACE=""
while (($#)); do
  case "$1" in
    --shared-dir) SHARED_DIR="${2:?Usage: bash install.sh --shared-dir PATH [--workspace PATH]}"; shift 2 ;;
    --workspace) WORKSPACE="${2:?Usage: bash install.sh --shared-dir PATH [--workspace PATH]}"; shift 2 ;;
    -h|--help)
      echo "Usage: bash install.sh --shared-dir PATH [--workspace PATH]"
      echo "  --shared-dir PATH  User-chosen directory for shared workflow, rules, and Skills."
      echo "  --workspace PATH   Optional workspace root for local project map and agent pointers."
      exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$SHARED_DIR" ]] || { echo "You must choose a shared directory with --shared-dir PATH" >&2; exit 2; }
SHARED_DIR="$(mkdir -p "$SHARED_DIR" && cd "$SHARED_DIR" && pwd)"
if [[ -n "$WORKSPACE" ]]; then WORKSPACE="$(cd "$WORKSPACE" && pwd)"; fi
for rel in workflow.md rules.md templates/workspace/projects.md skills/self-improving/SKILL.md skills/self-improving/LICENSE scripts/integrate_workspace.py scripts/integrate_agent_globals.py; do
  [[ -f "$SRC/$rel" ]] || { echo "Incomplete source checkout; missing: $rel" >&2; exit 2; }
done

# Migrate legacy shared filenames without discarding user-maintained content.
if [[ ! -e "$SHARED_DIR/workflow.md" && ! -L "$SHARED_DIR/workflow.md" ]]; then
  if [[ -f "$SHARED_DIR/WORKFLOW.md" ]]; then
    mv "$SHARED_DIR/WORKFLOW.md" "$SHARED_DIR/workflow.md"
    echo "Migrated shared WORKFLOW.md to workflow.md"
  elif [[ -f "$SHARED_DIR/HARNESS.md" ]]; then
    mv "$SHARED_DIR/HARNESS.md" "$SHARED_DIR/workflow.md"
    echo "Migrated shared HARNESS.md to workflow.md"
  fi
fi
if [[ ! -e "$SHARED_DIR/rules.md" && ! -L "$SHARED_DIR/rules.md" && -f "$SHARED_DIR/RULES.md" ]]; then
  mv "$SHARED_DIR/RULES.md" "$SHARED_DIR/rules.md"
  echo "Migrated shared RULES.md to rules.md"
fi
install_if_missing() {
  local rel="$1" destination="$2"
  mkdir -p "$(dirname "$destination")"
  if [[ -e "$destination" || -L "$destination" ]]; then
    echo "Preserved existing file: $destination"
  else
    cp "$SRC/$rel" "$destination"
    echo "Created: $destination"
  fi
}
install_if_missing "workflow.md" "$SHARED_DIR/workflow.md"
install_if_missing "rules.md" "$SHARED_DIR/rules.md"
install_if_missing "skills/self-improving/SKILL.md" "$SHARED_DIR/skills/self-improving/SKILL.md"
install_if_missing "skills/self-improving/LICENSE" "$SHARED_DIR/skills/self-improving/LICENSE"
if [[ -n "$WORKSPACE" ]]; then
  if [[ ! -e "$WORKSPACE/projects.md" && ! -L "$WORKSPACE/projects.md" ]]; then
    if [[ -f "$WORKSPACE/PROJECTS.md" ]]; then
      mv "$WORKSPACE/PROJECTS.md" "$WORKSPACE/projects.md"
      echo "Migrated workspace PROJECTS.md to projects.md"
    elif [[ -f "$SHARED_DIR/projects.md" ]]; then
      mv "$SHARED_DIR/projects.md" "$WORKSPACE/projects.md"
      echo "Moved shared projects.md into workspace: $WORKSPACE/projects.md"
    elif [[ -f "$SHARED_DIR/PROJECTS.md" ]]; then
      mv "$SHARED_DIR/PROJECTS.md" "$WORKSPACE/projects.md"
      echo "Migrated legacy shared PROJECTS.md into workspace: $WORKSPACE/projects.md"
    fi
  fi
  install_if_missing "templates/workspace/projects.md" "$WORKSPACE/projects.md"
  python3 "$SRC/scripts/integrate_workspace.py" --workspace "$WORKSPACE" --shared-dir "$SHARED_DIR"
fi
python3 "$SRC/scripts/integrate_agent_globals.py" --home "$HOME" --shared-dir "$SHARED_DIR"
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
echo "Workspace project map: ${WORKSPACE:+$WORKSPACE/projects.md}"
echo "Cursor may require Developer: Reload Window or a restart to load its local plugin."
echo "No runtime database, hooks, or background service are required."
