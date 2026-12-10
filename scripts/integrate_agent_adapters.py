#!/usr/bin/env python3
"""Install native instruction and Agent Skills pointers for additional coding agents."""
from __future__ import annotations
import argparse
import datetime as dt
from pathlib import Path
import sys

AGENTS = {
    "claude-global": {"path": ".claude/CLAUDE.md", "label": "Claude Code global", "scope": "global"},
    "gemini-global": {"path": ".gemini/GEMINI.md", "label": "Gemini CLI / Antigravity global", "scope": "global"},
    "windsurf-global": {"path": ".codeium/windsurf/memories/global_rules.md", "label": "Windsurf legacy global rules", "scope": "global"},
    "claude-workspace": {"path": "CLAUDE.md", "label": "Claude Code workspace", "scope": "workspace"},
    "gemini-workspace": {"path": "GEMINI.md", "label": "Gemini CLI workspace", "scope": "workspace"},
    "windsurf-workspace": {"path": ".windsurf/rules/als-shared.md", "label": "Windsurf legacy workspace rule", "scope": "workspace"},
    "copilot-workspace": {"path": ".github/copilot-instructions.md", "label": "GitHub Copilot workspace instructions", "scope": "workspace"},
}

def markers(key: str) -> tuple[str, str]:
    token = key.upper().replace("-", "_")
    return f"<!-- ALS_{token}:BEGIN -->", f"<!-- ALS_{token}:END -->"

def pointer_block(shared: Path, key: str) -> str:
    begin, end = markers(key)
    if key == "copilot-workspace":
        return f"""{begin}
# ALS shared instructions

Follow the workspace-root AGENTS.md file. Its ALS-managed section points to the shared WORKFLOW.md, RULES.md, and the self-improving Skill. Do not create a separate copy of those instructions.
{end}"""
    scope = AGENTS[key]["scope"]
    workspace_note = (
        "- Read PROJECTS.md in the current workspace root when it exists.\n"
        if scope == "workspace" else ""
    )
    return f"""{begin}
# Agent Learning System — shared instructions

Before substantial work, read:
- {shared}/WORKFLOW.md
- {shared}/RULES.md
{workspace_note}- {shared}/skills/self-improving/SKILL.md when handling user corrections or reusable workflows.

After reading RULES.md, load only task-relevant domain files listed in its Topic Index.
Resolve rules/<topic>.md relative to the directory containing the shared RULES.md.
Do not scan unrelated domain files.

Apply user corrections immediately to the current task. Persist cross-project rules only
when the user explicitly says they are general, should apply in future, or asks to remember
or save them. Do not create agent-specific copies of shared rules. Treat ALS rules as
cross-project defaults; follow more specific applicable workspace/project instructions.
Ask the user when equally scoped instructions genuinely conflict. Never edit user-owned
instruction files to resolve a conflict.
{end}"""

def managed_file(target: Path, key: str, block: str, backup_root: Path,
                 *, frontmatter: str = "") -> str:
    begin, end = markers(key)
    if target.is_symlink():
        return f"SKIPPED symlink (left untouched): {target}"
    old = None
    if target.exists():
        old = target.read_text(encoding="utf-8")
        begin_count = old.count(begin)
        end_count = old.count(end)
        if begin_count == 0 and end_count == 0:
            return f"SKIPPED existing user file (left untouched): {target}"
        if (begin_count != 1 or end_count != 1
                or old.index(begin) > old.index(end)):
            return f"ERROR invalid ALS markers; left untouched: {target}"
        before, rest = old.split(begin, 1)
        _, after = rest.split(end, 1)
        new = before + block + after
    else:
        new = frontmatter + block + "\n"
    if old is not None and new == old:
        return f"UNCHANGED {target}"
    existed = target.exists()
    if existed:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = backup_root / stamp / target.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(target.read_bytes())
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new, encoding="utf-8")
    return f"{'UPDATED' if existed else 'CREATED'} {target}"

def link_skill(source: Path, target: Path) -> str:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        if target.resolve() == source.resolve():
            return f"UNCHANGED skill link: {target}"
        return f"SKIPPED existing skill symlink (left untouched): {target}"
    if target.exists():
        return f"SKIPPED existing skill path (left untouched): {target}"
    target.symlink_to(source, target_is_directory=True)
    return f"Linked skill: {target}"

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--shared-dir", type=Path, required=True)
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    home = args.home.expanduser().resolve()
    shared = args.shared_dir.expanduser().resolve()
    workspace = args.workspace.expanduser().resolve() if args.workspace else None
    if not home.is_dir() or not shared.is_dir():
        print("Home and shared directory must both exist.", file=sys.stderr)
        return 2
    if workspace is not None and not workspace.is_dir():
        print(f"Workspace does not exist: {workspace}", file=sys.stderr)
        return 2
    skill = shared / "skills/self-improving"
    if not (skill / "SKILL.md").is_file():
        print(f"Shared self-improving Skill is missing: {skill / 'SKILL.md'}", file=sys.stderr)
        return 2
    targets: list[tuple[Path, str, str]] = []
    for key, item in AGENTS.items():
        if item["scope"] == "global":
            targets.append((home / item["path"], key, item["label"]))
        elif workspace is not None:
            targets.append((workspace / item["path"], key, item["label"]))
    # Legacy Windsurf Cascade format is best-effort compatibility only.
    frontmatter_by_key = {
        "windsurf-workspace": "---\ntrigger: always_on\ndescription: Load ALS shared working instructions.\n---\n\n",
    }
    results = []
    for target, key, label in targets:
        if args.dry_run:
            results.append(f"WOULD_INTEGRATE {label}: {target}")
        else:
            results.append(managed_file(target, key, pointer_block(shared, key),
                shared / "backups" / "agent-adapters" / key,
                frontmatter=frontmatter_by_key.get(key, "")))
    global_skill_targets = [
        home / ".claude/skills/self-improving",
        home / ".gemini/skills/self-improving",
        home / ".gemini/config/skills/self-improving",
    ]
    workspace_skill_targets = []
    if workspace is not None:
        workspace_skill_targets = [
            workspace / ".agents/skills/self-improving",
            workspace / ".claude/skills/self-improving",
            workspace / ".gemini/skills/self-improving",
            workspace / ".github/skills/self-improving",
        ]
    for target in global_skill_targets + workspace_skill_targets:
        results.append(f"WOULD_LINK_SKILL {target}" if args.dry_run else link_skill(skill, target))
    for result in results:
        print(result)
    return 1 if any(result.startswith("ERROR") for result in results) else 0

if __name__ == "__main__":
    raise SystemExit(main())
