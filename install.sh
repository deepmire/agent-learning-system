#!/usr/bin/env bash
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"

# The dual-store installer is additive; --shared-dir continues to use the legacy installer.
for arg in "$@"; do
  case "$arg" in
    --dual-store|--global-dir)
      exec python3 "$SRC/scripts/install_dual_store.py" "$@"
      ;;
  esac
done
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
      echo "Usage (new): bash install.sh --dual-store [--global-dir PATH] [--workspace PATH] [--dry-run]"
      echo "  --dual-store       Install the Global / Workspace ALS stores."
      echo "  --global-dir PATH  Global Store path (default: ~/.als)."
      echo "  --workspace PATH   Optional workspace root; creates <workspace>/.ALS."
      echo "Usage (legacy): bash install.sh --shared-dir PATH [--workspace PATH]"
      echo "  --shared-dir PATH  Use the previous single shared-directory layout."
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

for rel in WORKFLOW.md RULES.md templates/workspace/PROJECTS.md skills/self-improving/SKILL.md skills/self-improving/references/skill-authoring.md skills/self-improving/assets/SKILL.template.md skills/self-improving/LICENSE scripts/integrate_workspace.py scripts/integrate_agent_globals.py scripts/check_rules_health.py; do
  [[ -f "$SRC/$rel" ]] || { echo "Incomplete source checkout; missing: $rel" >&2; exit 2; }
done

# Migrate legacy shared filenames without discarding user-maintained content.
if [[ -f "$SHARED_DIR/HARNESS.md" && ! -e "$SHARED_DIR/WORKFLOW.md" && ! -L "$SHARED_DIR/WORKFLOW.md" ]]; then
  mv "$SHARED_DIR/HARNESS.md" "$SHARED_DIR/WORKFLOW.md"
  echo "Migrated shared HARNESS.md to WORKFLOW.md"
fi

install_if_missing() {
  local rel="$1"
  local destination="$2"
  mkdir -p "$(dirname "$destination")"
  if [[ -e "$destination" || -L "$destination" ]]; then
    echo "Preserved existing file: $destination"
  else
    cp "$SRC/$rel" "$destination"
    echo "Created: $destination"
  fi
}

install_if_missing "WORKFLOW.md" "$SHARED_DIR/WORKFLOW.md"
install_if_missing "RULES.md" "$SHARED_DIR/RULES.md"
# Domain rules live only in the user-selected shared directory; never copy or link them per agent.
mkdir -p "$SHARED_DIR/rules"
install_if_missing "skills/self-improving/SKILL.md" "$SHARED_DIR/skills/self-improving/SKILL.md"
install_if_missing "skills/self-improving/references/skill-authoring.md" "$SHARED_DIR/skills/self-improving/references/skill-authoring.md"
install_if_missing "skills/self-improving/assets/SKILL.template.md" "$SHARED_DIR/skills/self-improving/assets/SKILL.template.md"
install_if_missing "skills/self-improving/LICENSE" "$SHARED_DIR/skills/self-improving/LICENSE"

if [[ -n "$WORKSPACE" ]]; then
  if [[ -f "$SHARED_DIR/PROJECTS.md" && ! -e "$WORKSPACE/PROJECTS.md" && ! -L "$WORKSPACE/PROJECTS.md" ]]; then
    mv "$SHARED_DIR/PROJECTS.md" "$WORKSPACE/PROJECTS.md"
    echo "Moved legacy shared PROJECTS.md into workspace: $WORKSPACE/PROJECTS.md"
  fi
  install_if_missing "templates/workspace/PROJECTS.md" "$WORKSPACE/PROJECTS.md"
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
echo "Workspace project map: ${WORKSPACE:+$WORKSPACE/PROJECTS.md}"
echo "Cursor may require Developer: Reload Window or a restart to load its local plugin."
echo "No runtime database, hooks, or background service are required."
