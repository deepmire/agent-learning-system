#!/usr/bin/env python3
"""Install the minimal ALS Global / Workspace stores without overwriting user files."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def install_if_missing(source: Path, target: Path, dry_run: bool) -> str:
    if target.exists() or target.is_symlink():
        return f"PRESERVED {target}"
    if dry_run:
        return f"WOULD_CREATE {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return f"CREATED {target}"


def ensure_dir(path: Path, dry_run: bool) -> str:
    if path.is_symlink():
        raise ValueError(f"Refusing symlinked store directory: {path}")
    if path.exists():
        if not path.is_dir():
            raise ValueError(f"Expected a directory but found another path: {path}")
        return f"EXISTS {path}"
    if not dry_run:
        path.mkdir(parents=True, exist_ok=True)
    return f"{'WOULD_CREATE' if dry_run else 'CREATED'}_DIR {path}"


def run_integration(script: Path, args: list[str], dry_run: bool) -> int:
    command = [sys.executable, str(script), *args]
    if dry_run:
        command.append("--dry-run")
    return subprocess.run(command, check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dual-store", action="store_true",
                        help="Select the Global / Workspace installation mode.")
    parser.add_argument("--global-dir", type=Path, default=Path.home() / ".als")
    parser.add_argument("--workspace", type=Path,
                        help="Optional workspace root; its store is created at <workspace>/.ALS.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    global_dir = args.global_dir.expanduser().absolute()
    workspace = args.workspace.expanduser().absolute() if args.workspace else None
    workspace_store = workspace / ".ALS" if workspace else None

    if workspace and not workspace.is_dir():
        print(f"Workspace does not exist: {workspace}", file=sys.stderr)
        return 2
    if workspace_store and (workspace_store == global_dir or global_dir in workspace_store.parents
                            or workspace_store in global_dir.parents):
        print("Global and Workspace stores must be separate directories.", file=sys.stderr)
        return 2
    if global_dir.is_symlink() or (workspace_store and workspace_store.is_symlink()):
        print("Refusing to install into a symlinked store root.", file=sys.stderr)
        return 2

    global_sources = [
        ("templates/global/PROFILE.md", "PROFILE.md"),
        ("templates/global/WORKFLOW.md", "WORKFLOW.md"),
        ("RULES.md", "RULES.md"),
        ("skills/self-improving/SKILL.md", "skills/self-improving/SKILL.md"),
        ("skills/self-improving/references/skill-authoring.md",
         "skills/self-improving/references/skill-authoring.md"),
        ("skills/self-improving/assets/SKILL.template.md",
         "skills/self-improving/assets/SKILL.template.md"),
        ("skills/self-improving/LICENSE", "skills/self-improving/LICENSE"),
    ]
    workspace_sources = [
        ("templates/workspace/PROJECTS.md", "PROJECTS.md"),
        ("RULES.md", "RULES.md"),
        ("templates/workspace/docs-INDEX.md", "docs/INDEX.md"),
    ]

    required = [ROOT / source for source, _ in global_sources + workspace_sources]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        print("Incomplete source checkout; missing: " + ", ".join(missing), file=sys.stderr)
        return 2

    results = [ensure_dir(global_dir, args.dry_run)]
    for name in ("rules", "candidates", "skills", "skills/self-improving"):
        results.append(ensure_dir(global_dir / name, args.dry_run))
    for source, relative in global_sources:
        results.append(install_if_missing(ROOT / source, global_dir / relative, args.dry_run))
    if not (global_dir / "CHANGELOG.md").exists():
        if args.dry_run:
            results.append(f"WOULD_CREATE {global_dir / 'CHANGELOG.md'}")
        else:
            (global_dir / "CHANGELOG.md").write_text("# Global Knowledge Changes\n\n", encoding="utf-8")
            results.append(f"CREATED {global_dir / 'CHANGELOG.md'}")

    if workspace_store:
        # A legacy root-level map remains the read-only fallback; do not shadow it with an empty template.
        legacy_map = workspace / "PROJECTS.md"
        if legacy_map.exists() and not (workspace_store / "PROJECTS.md").exists():
            workspace_sources = [item for item in workspace_sources if item[1] != "PROJECTS.md"]
        results.append(ensure_dir(workspace_store, args.dry_run))
        for name in ("rules", "candidates", "docs"):
            results.append(ensure_dir(workspace_store / name, args.dry_run))
        for source, relative in workspace_sources:
            results.append(install_if_missing(ROOT / source, workspace_store / relative, args.dry_run))
        if not (workspace_store / "CHANGELOG.md").exists():
            if args.dry_run:
                results.append(f"WOULD_CREATE {workspace_store / 'CHANGELOG.md'}")
            else:
                (workspace_store / "CHANGELOG.md").write_text(
                    "# Workspace Knowledge Changes\n\n", encoding="utf-8")
                results.append(f"CREATED {workspace_store / 'CHANGELOG.md'}")

    for result in results:
        print(result)
    if args.dry_run:
        print("DRY-RUN: no files or directories were created.")
        return 0

    global_status = run_integration(
        ROOT / "scripts/integrate_agent_globals.py",
        ["--home", str(Path.home()), "--shared-dir", str(global_dir)], False)
    if global_status:
        print("Global agent pointer integration failed.", file=sys.stderr)
        return global_status

    if workspace_store:
        workspace_status = run_integration(
            ROOT / "scripts/integrate_workspace.py",
            ["--workspace", str(workspace), "--shared-dir", str(workspace_store),
             "--global-dir", str(global_dir)], False)
        if workspace_status:
            print("Workspace agent pointer integration failed.", file=sys.stderr)
            return workspace_status

    skill_source = global_dir / "skills/self-improving"
    for target in (
        Path.home() / ".agents/skills/self-improving",
        Path.home() / ".codex/skills/self-improving",
        Path.home() / ".cursor/skills/self-improving",
        Path.home() / ".config/opencode/skills/self-improving",
        Path.home() / ".pi/agent/skills/self-improving",
    ):
        if target.exists() or target.is_symlink():
            print(f"PRESERVED existing Skill path: {target}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(skill_source, target_is_directory=True)
            print(f"LINKED {target} -> {skill_source}")

    print(f"ALS Global Store: {global_dir}")
    if workspace_store:
        print(f"ALS Workspace Store: {workspace_store}")
    print("Existing user files were preserved. No legacy data was migrated.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"Installation stopped safely: {exc}", file=sys.stderr)
        raise SystemExit(2)
