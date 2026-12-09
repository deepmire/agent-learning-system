#!/usr/bin/env bash
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${ALS_HOME:-$HOME/.agent-learning-system}"
INTEGRATE_WORKSPACE=0
WORKSPACE="$HOME/develop"

while (($#)); do
  case "$1" in
    --integrate-workspace) INTEGRATE_WORKSPACE=1; shift ;;
    --workspace) WORKSPACE="${2:?missing workspace path}"; shift 2 ;;
    -h|--help)
      cat <<'HELP'
Usage: bash install.sh [--integrate-workspace] [--workspace PATH]
Installs ALS into ALS_HOME (default ~/.agent-learning-system).
Workspace files are not changed unless --integrate-workspace is supplied.
HELP
      exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

# Fail before mutating the destination if this checkout is only a partial source export.
required=(
  "scripts/als.py"
  "adapters/run-hook.sh"
  "adapters/codex/hooks.json"
  "adapters/cursor/hooks.json"
  "adapters/opencode/als.ts"
  "adapters/pi/als.ts"
  "adapters/systemd/als-maintenance.service"
  "adapters/systemd/als-maintenance.timer"
  "knowledge/README.md"
  "templates/lesson.md"
  "sync.sh"
)
missing=()
for rel in "${required[@]}"; do
  [ -f "$SRC/$rel" ] || missing+=("$rel")
done
if (("${#missing[@]}" > 0)); then
  printf 'ALS source checkout is incomplete; refusing to install. Missing files:\\n' >&2
  printf '  - %s\\n' "${missing[@]}" >&2
  exit 2
fi

mkdir -p "$DEST"
for item in README.md AGENTS.md knowledge skills scripts templates adapters tests config sync.sh .gitignore; do
  if [ ! -e "$DEST/$item" ]; then
    [ ! -e "$SRC/$item" ] || cp -a "$SRC/$item" "$DEST/"
  else
    # Replace maintained code/config with a timestamped backup. Preserve user knowledge.
    case "$item" in
      scripts|adapters|templates|config)
        stamp="$(date +%Y%m%d-%H%M%S)"
        mkdir -p "$DEST/backups/installer-$stamp"
        cp -a "$DEST/$item" "$DEST/backups/installer-$stamp/"
        rm -rf "$DEST/$item"
        cp -a "$SRC/$item" "$DEST/"
        ;;
    esac
  fi
done

mkdir -p "$DEST"/knowledge/{inbox,validated,domains,projects,archive} "$DEST"/{backups,state}
chmod +x "$DEST/scripts/als.py" "$DEST/adapters/run-hook.sh"
export ALS_HOME="$DEST"

link_skill() {
  local target="$1"
  mkdir -p "$(dirname "$target")"
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo "SKIP existing $target"
  else
    ln -s "$DEST/skills/self-improving-agent" "$target"
    echo "LINK $target"
  fi
}
link_skill "$HOME/.agents/skills/self-improving-agent"
link_skill "$HOME/.cursor/skills/self-improving-agent"
link_skill "$HOME/.pi/agent/skills/self-improving-agent"
link_skill "$HOME/.config/opencode/skills/self-improving-agent"
link_skill "$HOME/.codex/skills/self-improving-agent"
link_skill "$HOME/.grok/skills/self-improving-agent"

write_if_absent() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [ -e "$dst" ]; then
    cp -n "$src" "$dst.als-example"
    echo "PRESERVED existing $dst (example at $dst.als-example)"
  else
    cp "$src" "$dst"
    echo "INSTALLED $dst"
  fi
}
write_if_absent "$DEST/adapters/codex/hooks.json" "$HOME/.codex/hooks.json"
write_if_absent "$DEST/adapters/cursor/hooks.json" "$HOME/.cursor/hooks.json"

mkdir -p "$HOME/.config/opencode/plugins"
if [ ! -e "$HOME/.config/opencode/plugins/als.ts" ]; then
  cp "$DEST/adapters/opencode/als.ts" "$HOME/.config/opencode/plugins/als.ts"
else
  echo "PRESERVED existing OpenCode ALS plugin"
fi

mkdir -p "$HOME/.pi/agent/extensions"
if [ ! -e "$HOME/.pi/agent/extensions/als.ts" ]; then
  cp "$DEST/adapters/pi/als.ts" "$HOME/.pi/agent/extensions/als.ts"
else
  echo "PRESERVED existing Pi ALS extension"
fi

for f in "$HOME/.config/opencode/AGENTS.md" "$HOME/.codex/AGENTS.md" "$HOME/.grok/AGENTS.md"; do
  if [ ! -e "$f" ]; then
    mkdir -p "$(dirname "$f")"
    cat > "$f" <<'RULE'
# Shared Agent Learning System
Read ~/.agent-learning-system/AGENTS.md and use the self-improving-agent Skill. Search validated knowledge before non-trivial work. At task end, extract supported reusable lessons as candidates. Never promote without explicit human approval.
RULE
  else
    echo "PRESERVED existing $f"
  fi
done

if command -v systemctl >/dev/null 2>&1 && systemctl --user show-environment >/dev/null 2>&1; then
  mkdir -p "$HOME/.config/systemd/user"
  cp "$DEST/adapters/systemd/als-maintenance.service" "$HOME/.config/systemd/user/als-maintenance.service"
  cp "$DEST/adapters/systemd/als-maintenance.timer" "$HOME/.config/systemd/user/als-maintenance.timer"
  systemctl --user daemon-reload
  systemctl --user enable --now als-maintenance.timer
  echo "Installed weekly systemd user timer (Monday 04:17)."
elif command -v crontab >/dev/null 2>&1; then
  CRON_LINE="17 4 * * 1 ALS_HOME=$DEST python3 $DEST/scripts/als.py maintenance >> $DEST/state/maintenance.log 2>&1"
  (crontab -l 2>/dev/null | grep -Fv "$DEST/scripts/als.py maintenance" || true; echo "$CRON_LINE") | crontab -
  echo "Installed weekly maintenance cron (Monday 04:17)."
else
  echo "No user systemd or crontab detected; maintenance must be run manually."
fi

if ((INTEGRATE_WORKSPACE)); then
  if [ -d "$WORKSPACE" ]; then
    python3 "$DEST/scripts/integrate_workspace.py" --workspace "$WORKSPACE"
  else
    echo "Workspace not found; skipping integration: $WORKSPACE" >&2
  fi
fi

cat <<EOF

ALS installed at: $DEST
Verify: python3 "$DEST/scripts/als.py" list
Search: python3 "$DEST/scripts/als.py" search "kubernetes image pull"
Workspace scope: python3 "$DEST/scripts/workspace_context.py"
Maintenance: python3 "$DEST/scripts/als.py" maintenance

Existing user configuration files were preserved.
Workspace AGENTS.md integration runs only when --integrate-workspace is supplied.
Restart agents to load native adapters.
EOF
