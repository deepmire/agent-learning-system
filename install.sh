#!/usr/bin/env bash
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
GLOBAL_DIR=""
WORKSPACE=""
PROJECT=""

while (($#)); do
  case "$1" in
    --global-dir) GLOBAL_DIR="${2:?Usage: bash install.sh [--global-dir PATH] [--workspace PATH] [--project PATH]}"; shift 2 ;;
    --shared-dir) GLOBAL_DIR="${2:?Usage: bash install.sh [--global-dir PATH] [--workspace PATH] [--project PATH]}"; shift 2 ;;
    --workspace) WORKSPACE="${2:?Usage: bash install.sh [--global-dir PATH] [--workspace PATH] [--project PATH]}"; shift 2 ;;
    --project) PROJECT="${2:?Usage: bash install.sh [--global-dir PATH] [--workspace PATH] [--project PATH]}"; shift 2 ;;
    -h|--help)
      echo "Usage: bash install.sh [--global-dir PATH] [--workspace PATH] [--project PATH]"
      echo "  --global-dir PATH  Global ALS home (default: ~/.als)."
      echo "  --shared-dir PATH  Legacy alias for --global-dir."
      echo "  --workspace PATH   Optional workspace root; creates .als/workspace/knowledge.md."
      echo "  --project PATH     Optional project root; creates .als/projects/knowledge.md."
      exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

GLOBAL_DIR="${GLOBAL_DIR:-$HOME/.als}"
mkdir -p "$GLOBAL_DIR"
GLOBAL_DIR="$(cd "$GLOBAL_DIR" && pwd)"
if [[ -n "$WORKSPACE" ]]; then
  [[ -d "$WORKSPACE" ]] || { echo "Workspace does not exist: $WORKSPACE" >&2; exit 2; }
  WORKSPACE="$(cd "$WORKSPACE" && pwd)"
fi
if [[ -n "$PROJECT" ]]; then
  [[ -d "$PROJECT" ]] || { echo "Project does not exist: $PROJECT" >&2; exit 2; }
  PROJECT="$(cd "$PROJECT" && pwd)"
fi

for rel in skills/self-improving/SKILL.md skills/self-improving/LICENSE templates/global/rules.md templates/workspace/knowledge.md templates/project/knowledge.md; do
  [[ -f "$SRC/$rel" ]] || { echo "Incomplete source checkout; missing: $rel" >&2; exit 2; }
done

install_if_missing() {
  local source="$1" destination="$2"
  mkdir -p "$(dirname "$destination")"
  if [[ -e "$destination" || -L "$destination" ]]; then
    echo "Preserved existing path: $destination"
  else
    cp "$source" "$destination"
    echo "Created: $destination"
  fi
}

# Migrate legacy global knowledge without deleting or overwriting the old file.
if [[ ! -e "$GLOBAL_DIR/rules/global.md" && ! -L "$GLOBAL_DIR/rules/global.md" ]]; then
  if [[ -f "$GLOBAL_DIR/rules.md" ]]; then
    install_if_missing "$GLOBAL_DIR/rules.md" "$GLOBAL_DIR/rules/global.md"
    echo "Migrated legacy rules.md by copy; the original was preserved."
  elif [[ -f "$GLOBAL_DIR/RULES.md" ]]; then
    install_if_missing "$GLOBAL_DIR/RULES.md" "$GLOBAL_DIR/rules/global.md"
    echo "Migrated legacy RULES.md by copy; the original was preserved."
  else
    install_if_missing "$SRC/templates/global/rules.md" "$GLOBAL_DIR/rules/global.md"
  fi
fi

install_if_missing "$SRC/skills/self-improving/SKILL.md" "$GLOBAL_DIR/skills/self-improving/SKILL.md"
install_if_missing "$SRC/skills/self-improving/LICENSE" "$GLOBAL_DIR/skills/self-improving/LICENSE"

# Expose one authoritative Skill through each supported user-level discovery directory.
for target in \
  "$HOME/.agents/skills/self-improving" \
  "$HOME/.claude/skills/self-improving" \
  "$HOME/.codex/skills/self-improving" \
  "$HOME/.cursor/skills/self-improving" \
  "$HOME/.config/opencode/skills/self-improving" \
  "$HOME/.pi/agent/skills/self-improving"; do
  mkdir -p "$(dirname "$target")"
  if [[ -L "$target" ]]; then
    current="$(readlink "$target")"
    if [[ "$current" == "$GLOBAL_DIR/skills/self-improving" ]]; then
      echo "Already linked: $target"
    else
      echo "Preserved existing Skill link: $target -> $current"
    fi
  elif [[ -e "$target" ]]; then
    echo "Preserved existing Skill path: $target"
  else
    ln -s "$GLOBAL_DIR/skills/self-improving" "$target"
    echo "Linked Skill: $target"
  fi
done

if [[ -n "$WORKSPACE" ]]; then
  WORKSPACE_ALS="$WORKSPACE/.als"
  mkdir -p "$WORKSPACE_ALS/workspace" "$WORKSPACE_ALS/projects"
  workspace_knowledge="$WORKSPACE_ALS/workspace/knowledge.md"
  if [[ ! -e "$workspace_knowledge" && ! -L "$workspace_knowledge" ]]; then
    if [[ -f "$WORKSPACE/projects.md" ]]; then
      install_if_missing "$WORKSPACE/projects.md" "$workspace_knowledge"
      echo "Migrated workspace projects.md by copy; the original was preserved."
    elif [[ -f "$WORKSPACE/PROJECTS.md" ]]; then
      install_if_missing "$WORKSPACE/PROJECTS.md" "$workspace_knowledge"
      echo "Migrated workspace PROJECTS.md by copy; the original was preserved."
    else
      install_if_missing "$SRC/templates/workspace/knowledge.md" "$workspace_knowledge"
    fi
  fi
  echo "Workspace knowledge: $workspace_knowledge"
fi

if [[ -n "$PROJECT" ]]; then
  project_knowledge="$PROJECT/.als/projects/knowledge.md"
  install_if_missing "$SRC/templates/project/knowledge.md" "$project_knowledge"
  echo "Project knowledge: $project_knowledge"
fi

echo
echo "Global ALS home: $GLOBAL_DIR"
echo "Global knowledge: $GLOBAL_DIR/rules/global.md"
echo "Skill source: $GLOBAL_DIR/skills/self-improving"
echo "Knowledge files are created only when absent; existing user content is preserved."
echo "Agent Skill discovery does not guarantee automatic invocation in every agent."
echo "No hooks, forced injection, database, or background service are installed."
