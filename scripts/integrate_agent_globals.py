#!/usr/bin/env python3
"""Install global instruction pointers for Codex, OpenCode, Pi, Grok, and Cursor."""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
import sys

BEGIN = "<!-- SHARED-AGENT-GLOBAL:BEGIN -->"
END = "<!-- SHARED-AGENT-GLOBAL:END -->"
CURSOR_BEGIN = "<!-- SHARED-AGENT-CURSOR-PLUGIN:BEGIN -->"
CURSOR_END = "<!-- SHARED-AGENT-CURSOR-PLUGIN:END -->"


def pointer_block(shared: Path, agent: str) -> str:
    base = str(shared)
    return f"""{BEGIN}
## Shared Agent Working Instructions ({agent})

Before substantial work, read:
- {base}/WORKFLOW.md
- {base}/RULES.md
- {base}/PROFILE.md when user preferences are relevant

After reading RULES.md, identify task-relevant domains and read only matching files from its Topic Index. Resolve rules/<topic>.md relative to the shared RULES.md directory, not the workspace. Do not scan unrelated domain files.

When handling user corrections or reusable workflows, also read:
{base}/skills/self-improving/SKILL.md

Apply every correction immediately. Follow the self-improving Skill to propose reusable lessons
as pending candidates. Never approve or persist a candidate without user approval. Keep
project-specific knowledge in the project's native files. The Global Store is the source of
truth for cross-workspace knowledge; do not maintain agent-specific copies.
Treat ALS rules as cross-project defaults; follow more specific applicable workspace/project
instructions and ask the user when equally scoped instructions genuinely conflict. Never edit
user-owned instruction files to resolve a conflict.

{END}"""


def update_pointer(target: Path, block: str, backup_root: Path, agent: str) -> str:
    if target.is_symlink():
        return f"SKIPPED symlink (left untouched): {target}"
    if target.exists():
        old = target.read_text(encoding="utf-8")
        if old.count(BEGIN) != old.count(END) or old.count(BEGIN) > 1:
            return f"ERROR invalid managed markers; left untouched: {target}"
        if old.count(BEGIN) == 0:
            new = old + ("" if old.endswith("\n") else "\n") + block + "\n"
        else:
            before, rest = old.split(BEGIN, 1)
            _, after = rest.split(END, 1)
            new = before + block + after
        if new == old:
            return f"UNCHANGED {target}"
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = backup_root / agent.lower() / stamp / target.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(target.read_bytes())
    else:
        new = block + "\n"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new, encoding="utf-8")
    return f"UPDATED {target}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--shared-dir", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    home = args.home.expanduser().resolve()
    shared = args.shared_dir.expanduser().resolve()
    if not home.is_dir() or not shared.is_dir():
        print("Home and shared directory must both exist.", file=sys.stderr)
        return 2

    targets = [
        (home / ".codex/AGENTS.md", "Codex"),
        (home / ".config/opencode/AGENTS.md", "OpenCode"),
        (home / ".pi/agent/AGENTS.md", "Pi"),
        (home / ".grok/AGENTS.md", "Grok"),
    ]
    results = []
    if args.dry_run:
        for target, agent in targets:
            print(f"WOULD_UPDATE {target} ({agent})")
        print(f"WOULD_CREATE {home / '.cursor/plugins/local/shared-agent-working'}")
        return 0

    backup_root = shared / "backups" / "global-agent-integration"
    for target, agent in targets:
        results.append(update_pointer(target, pointer_block(shared, agent), backup_root, agent))

    # Cursor's documented global file-backed rule mechanism is a local plugin,
    # not ~/.cursor/rules. Never overwrite an existing plugin with this name.
    plugin_dir = home / ".cursor/plugins/local/shared-agent-working"
    manifest = plugin_dir / ".cursor-plugin/plugin.json"
    rule_file = plugin_dir / "rules/shared-agent.mdc"
    if plugin_dir.is_symlink():
        results.append(f"SKIPPED symlinked Cursor plugin directory: {plugin_dir}")
    elif plugin_dir.exists() and not manifest.exists():
        results.append(f"SKIPPED existing Cursor plugin directory without our manifest: {plugin_dir}")
    elif manifest.exists() and not rule_file.exists():
        results.append(f"SKIPPED existing Cursor plugin missing managed rule: {plugin_dir}")
    else:
        plugin_dir.mkdir(parents=True, exist_ok=True)
        if not manifest.exists():
            manifest.parent.mkdir(parents=True, exist_ok=True)
            manifest.write_text(
                '{\n  "name": "shared-agent-working",\n'
                '  "description": "Loads the user-selected shared agent working instructions.",\n'
                '  "version": "1.0.0",\n'
                '  "author": { "name": "Local user configuration" },\n'
                '  "rules": ["rules/*.mdc"]\n}\n',
                encoding="utf-8",
            )
            results.append(f"CREATED {manifest}")
        else:
            try:
                manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
                if manifest_data.get("name") == "shared-agent-working" and "rules" not in manifest_data:
                    manifest_data["rules"] = ["rules/*.mdc"]
                    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                    backup = backup_root / stamp / "cursor-plugin.json"
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    backup.write_bytes(manifest.read_bytes())
                    manifest.write_text(json.dumps(manifest_data, indent=2) + "\n", encoding="utf-8")
                    results.append(f"UPDATED {manifest}")
            except (OSError, ValueError):
                results.append(f"SKIPPED invalid Cursor plugin manifest: {manifest}")
        block = f"""{CURSOR_BEGIN}
Before substantial work, read:
- {shared}/WORKFLOW.md
- {shared}/RULES.md

After reading RULES.md, load only task-relevant domain files listed in its Topic Index. Resolve rules/<topic>.md relative to the shared RULES.md directory; do not scan unrelated domain files.

When handling corrections or reusable workflows, read:
{shared}/skills/self-improving/SKILL.md

Apply corrections immediately. Follow the self-improving Skill to propose reusable lessons as
pending candidates. Never approve or persist a candidate without user approval. Do not keep
agent-specific copies of shared rules. Treat ALS rules as cross-project defaults; follow more
specific applicable workspace/project instructions and ask when equally scoped instructions
conflict. Never edit user-owned instruction files to resolve a conflict.
{CURSOR_END}"""
        frontmatter = """---
description: Always load the user's shared agent working instructions.
globs:
alwaysApply: true
---

"""
        if rule_file.is_symlink():
            results.append(f"SKIPPED symlinked Cursor plugin rule: {rule_file}")
        elif rule_file.exists():
            old = rule_file.read_text(encoding="utf-8")
            if old.count(CURSOR_BEGIN) != 1 or old.count(CURSOR_END) != 1:
                results.append(f"SKIPPED existing Cursor rule without valid managed markers: {rule_file}")
            else:
                before, rest = old.split(CURSOR_BEGIN, 1)
                _, after = rest.split(CURSOR_END, 1)
                new = before + block + after
                if new != old:
                    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                    backup = backup_root / stamp / "cursor-shared-agent.mdc"
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    backup.write_bytes(rule_file.read_bytes())
                    rule_file.write_text(new, encoding="utf-8")
                    results.append(f"UPDATED {rule_file}")
                else:
                    results.append(f"UNCHANGED {rule_file}")
        else:
            rule_file.parent.mkdir(parents=True, exist_ok=True)
            rule_file.write_text(frontmatter + block + "\n", encoding="utf-8")
            results.append(f"CREATED {rule_file}")

    for result in results:
        print(result)
    return 1 if any(result.startswith("ERROR") for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
