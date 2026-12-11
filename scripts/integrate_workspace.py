#!/usr/bin/env python3
"""Install workspace-level pointers for agents that use project instruction files."""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path
import sys

ROOT_BEGIN = "<!-- SHARED-AGENT-WORKING:BEGIN -->"
ROOT_END = "<!-- SHARED-AGENT-WORKING:END -->"
CURSOR_BEGIN = "<!-- SHARED-AGENT-CURSOR:BEGIN -->"
CURSOR_END = "<!-- SHARED-AGENT-CURSOR:END -->"
GROK_BEGIN = "<!-- SHARED-AGENT-GROK:BEGIN -->"
GROK_END = "<!-- SHARED-AGENT-GROK:END -->"


def managed_update(target: Path, begin: str, end: str, block: str, backup_dir: Path,
                   *, create: bool = True, append_unmanaged: bool = False) -> str:
    if target.is_symlink():
        return f"SKIPPED symlink (left untouched): {target}"
    if target.exists():
        old = target.read_text(encoding="utf-8")
    else:
        if not create:
            return f"SKIPPED missing: {target}"
        old = ""

    if old.count(begin) != old.count(end) or old.count(begin) > 1:
        return f"ERROR invalid managed markers; left untouched: {target}"
    if target.exists() and old.count(begin) == 0 and not append_unmanaged:
        return f"SKIPPED existing user file (left untouched): {target}"

    if old.count(begin):
        before, rest = old.split(begin, 1)
        _, after = rest.split(end, 1)
        new = before + block + after
    elif old.strip():
        new = old + ("" if old.endswith("\n") else "\n") + block + "\n"
    else:
        new = block + "\n"

    if new == old:
        return f"UNCHANGED {target}"

    if target.exists():
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = backup_dir / stamp / target.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(target.read_bytes())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new, encoding="utf-8")
    return f"UPDATED {target}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--shared-dir", type=Path, required=True)
    parser.add_argument("--global-dir", type=Path, help="Optional Global Store path")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    workspace = args.workspace.expanduser().resolve()
    shared_dir = args.shared_dir.expanduser().resolve()
    global_dir = args.global_dir.expanduser().resolve() if args.global_dir else None
    if not workspace.is_dir():
        print(f"Workspace does not exist: {workspace}", file=sys.stderr)
        return 2
    if not shared_dir.is_dir():
        print(f"Shared directory does not exist: {shared_dir}", file=sys.stderr)
        return 2

    base = str(shared_dir)
    global_lines = (
        f"- {global_dir}/WORKFLOW.md\n- {global_dir}/RULES.md\n"
        f"- {global_dir}/PROFILE.md when user preferences are relevant\n"
        if global_dir else ""
    )
    project_map_line = (
        f"- {base}/PROJECTS.md (fall back to workspace-root PROJECTS.md only for legacy workspaces)"
        if global_dir else "- `PROJECTS.md` in this workspace root, when present"
    )
    workspace_workflow_line = f"- {base}/WORKFLOW.md\n" if (global_dir is None or (shared_dir / "WORKFLOW.md").is_file()) else ""
    skill_path = (global_dir / "skills/self-improving/SKILL.md") if global_dir else (shared_dir / "skills/self-improving/SKILL.md")
    root_block = f"""{ROOT_BEGIN}
## Shared Agent Working Instructions

Before substantial work, read:
{global_lines}{workspace_workflow_line}
- {base}/RULES.md
{project_map_line}
{skill_path} when handling corrections or reusable workflows

After reading the relevant RULES.md files, identify task-relevant domains and read only the matching files
listed in its Topic Index. Resolve each rules/<topic>.md relative to the directory containing its own RULES.md, never relative to the current working directory. Do not scan unrelated domain files.

Then read the relevant project's README, AGENTS.md, and architecture notes. The Workspace Store contains only this workspace's shared knowledge and project map; Project facts stay in the project's native files. Agent-specific files are discovery pointers, not copies of rules.

Resolve instruction conflicts by following higher-priority safety/platform constraints, then
clear current-task instructions, then the most specific applicable local instruction. Treat ALS
rules as cross-project defaults. Ask the user when equally scoped instructions genuinely conflict.
Never modify user-owned instructions to resolve a conflict.

{ROOT_END}"""
    cursor_block = f"""{CURSOR_BEGIN}
# Shared Agent Working Instructions

Before substantial work, read:
{global_lines}{workspace_workflow_line}
- {base}/RULES.md
{project_map_line}

Load only task-relevant domain files listed in each applicable RULES.md Topic Index. Resolve each rules/<topic>.md path relative to the directory containing its RULES.md.

Then read the relevant project's native AGENTS.md, README, and task-relevant docs. Project facts remain in the project repository.

When handling a user correction or reusable workflow, also read:
{skill_path}

Apply corrections immediately. Follow the self-improving Skill to propose reusable lessons as pending candidates; never approve or persist a candidate without user approval. Do not create agent-specific copies of shared rules. Follow more specific applicable workspace/project instructions and ask when equally scoped instructions conflict.
{CURSOR_END}"""
    grok_block = f"""{GROK_BEGIN}
# Shared Agent Working Instructions

Before substantial work, read:
{global_lines}{workspace_workflow_line}
- {base}/RULES.md
{project_map_line}

Load only task-relevant domain files listed in each applicable RULES.md Topic Index. Resolve each rules/<topic>.md path relative to the directory containing its RULES.md.

Then read the relevant project's native AGENTS.md, README, and task-relevant docs. Project facts remain in the project repository.

When handling corrections or reusable workflows, read:
{skill_path}

Apply corrections immediately. Follow the self-improving Skill to propose reusable lessons as pending candidates; never approve or persist a candidate without user approval. Do not create agent-specific copies of shared rules.
{GROK_END}"""

    if args.dry_run:
        print(f"WOULD_UPDATE {workspace / 'AGENTS.md'}")
        print(f"WOULD_UPDATE {workspace / '.cursor/rules/shared-agent.mdc'}")
        print(f"WOULD_UPDATE {workspace / '.grok/rules/shared-agent.md'}")
        return 0

    backup_dir = shared_dir / "backups" / "workspace-integration"
    results = [
        managed_update(workspace / "AGENTS.md", ROOT_BEGIN, ROOT_END, root_block,
                       backup_dir / "AGENTS.md", append_unmanaged=True),
    ]

    cursor_path = workspace / ".cursor/rules/shared-agent.mdc"
    cursor_content = f"""---
description: Always load the user's shared agent working instructions.
globs:
alwaysApply: true
---

{cursor_block}
"""
    if cursor_path.is_symlink():
        results.append(f"SKIPPED symlink (left untouched): {cursor_path}")
    elif cursor_path.exists() and CURSOR_BEGIN in cursor_path.read_text(encoding="utf-8"):
        old = cursor_path.read_text(encoding="utf-8")
        if old.count(CURSOR_BEGIN) != 1 or old.count(CURSOR_END) != 1:
            results.append(f"ERROR invalid managed markers; left untouched: {cursor_path}")
        else:
            before, rest = old.split(CURSOR_BEGIN, 1)
            _, after = rest.split(CURSOR_END, 1)
            new = before + cursor_block + after
            if new == old:
                results.append(f"UNCHANGED {cursor_path}")
            else:
                stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                backup = backup_dir / stamp / cursor_path.name
                backup.parent.mkdir(parents=True, exist_ok=True)
                backup.write_bytes(cursor_path.read_bytes())
                cursor_path.write_text(new, encoding="utf-8")
                results.append(f"UPDATED {cursor_path}")
    elif cursor_path.exists() or cursor_path.is_symlink():
        results.append(f"SKIPPED existing user file (left untouched): {cursor_path}")
    else:
        cursor_path.parent.mkdir(parents=True, exist_ok=True)
        cursor_path.write_text(cursor_content, encoding="utf-8")
        results.append(f"CREATED {cursor_path}")

    grok_path = workspace / ".grok/rules/shared-agent.md"
    results.append(managed_update(grok_path, GROK_BEGIN, GROK_END, grok_block,
                                  backup_dir / "grok-rules"))
    for result in results:
        print(result)
    return 1 if any(result.startswith("ERROR") for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
