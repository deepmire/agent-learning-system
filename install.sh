#!/usr/bin/env bash
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="${ALS_HOME:-$HOME/.agent-learning-system}"
mkdir -p "$DEST"
for item in README.md AGENTS.md knowledge skills scripts templates adapters tests sync.sh .gitignore; do
  if [ ! -e "$DEST/$item" ]; then cp -a "$SRC/$item" "$DEST/"; else
    # Upgrade code/adapters/templates, preserve user knowledge and custom AGENTS.md.
    case "$item" in
      scripts|adapters|templates)
        stamp="$(date +%Y%m%d-%H%M%S)"; mkdir -p "$DEST/backups/installer-$stamp"; cp -a "$DEST/$item" "$DEST/backups/installer-$stamp/"; rm -rf "$DEST/$item"; cp -a "$SRC/$item" "$DEST/";;
    esac
  fi
done
mkdir -p "$DEST"/{knowledge/inbox,knowledge/validated,knowledge/domains,knowledge/projects,knowledge/archive,backups,state}
chmod +x "$DEST/scripts/als.py" "$DEST/adapters/run-hook.sh"
export ALS_HOME="$DEST"

link_skill() { local target="$1"; mkdir -p "$(dirname "$target")"; if [ -e "$target" ] || [ -L "$target" ]; then echo "SKIP existing $target"; else ln -s "$DEST/skills/self-improving-agent" "$target"; echo "LINK $target"; fi; }
link_skill "$HOME/.agents/skills/self-improving-agent"
link_skill "$HOME/.cursor/skills/self-improving-agent"
link_skill "$HOME/.pi/agent/skills/self-improving-agent"
link_skill "$HOME/.config/opencode/skills/self-improving-agent"
link_skill "$HOME/.codex/skills/self-improving-agent"
link_skill "$HOME/.grok/skills/self-improving-agent"

write_if_absent() { local src="$1" dst="$2"; mkdir -p "$(dirname "$dst")"; if [ -e "$dst" ]; then cp -n "$src" "$dst.als-example"; echo "PRESERVED existing $dst (example at $dst.als-example)"; else cp "$src" "$dst"; echo "INSTALLED $dst"; fi; }
# Codex hooks.json: user-level native hook file.
write_if_absent "$DEST/adapters/codex/hooks.json" "$HOME/.codex/hooks.json"
# Cursor and Grok Build Agents Window use compatible hooks.json schema; install Cursor user hooks.
write_if_absent "$DEST/adapters/cursor/hooks.json" "$HOME/.cursor/hooks.json"
# Grok Build uses Cursor-compatible skills/rules and may import Cursor hooks; user hooks are read from ~/.cursor/hooks.json.
# OpenCode plugin: place source in global plugin discovery folder.
mkdir -p "$HOME/.config/opencode/plugins"
if [ ! -e "$HOME/.config/opencode/plugins/als.ts" ]; then cp "$DEST/adapters/opencode/als.ts" "$HOME/.config/opencode/plugins/als.ts"; else echo "PRESERVED existing OpenCode ALS plugin"; fi
# Pi extension
mkdir -p "$HOME/.pi/agent/extensions"
if [ ! -e "$HOME/.pi/agent/extensions/als.ts" ]; then cp "$DEST/adapters/pi/als.ts" "$HOME/.pi/agent/extensions/als.ts"; else echo "PRESERVED existing Pi ALS extension"; fi
# Rules: never overwrite an existing file.
for f in "$HOME/.config/opencode/AGENTS.md" "$HOME/.codex/AGENTS.md" "$HOME/.grok/AGENTS.md"; do
  if [ ! -e "$f" ]; then mkdir -p "$(dirname "$f")"; cat > "$f" <<'RULE'
# Shared Agent Learning System
Read `~/.agent-learning-system/AGENTS.md` and use the `self-improving-agent` Skill. Search validated knowledge before non-trivial work. At task end, extract supported reusable lessons as candidates. Never promote without explicit human approval.
RULE
  else echo "PRESERVED existing $f"; fi
done

# Weekly maintenance: prefer a user systemd timer, fall back to crontab.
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
  echo "No user systemd or crontab detected; run als.py maintenance manually or enable systemd in WSL."
fi

cat <<EOF

ALS installed at: $DEST
Verify: python3 "$DEST/scripts/als.py" list
Search: python3 "$DEST/scripts/als.py" search "kubernetes image pull"
Review: python3 "$DEST/scripts/als.py" dedupe
Maintenance: python3 "$DEST/scripts/als.py" maintenance

Agent restart required for native adapters. Existing user config files were preserved.
Cursor/Grok shared hook file: ~/.cursor/hooks.json (Grok Build Agents Window imports Cursor-compatible hooks).
OpenCode plugin and Pi extension were copied to their native global directories.
Codex hooks require reviewing/trusting the hook configuration in Codex before use.
EOF
