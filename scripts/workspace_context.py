#!/usr/bin/env python3
"""Print ALS scope hints for the current directory in a multi-repository workspace."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import subprocess

DOMAINS = {"agents", "audits", "bases", "checkers", "parsers", "qcetls"}

def git_root(path: Path):
    try:
        result = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
            check=True, capture_output=True, text=True, timeout=3,
        )
        return Path(result.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        return None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workspace", type=Path, default=Path.home() / "develop")
    p.add_argument("--cwd", type=Path, default=Path.cwd())
    args = p.parse_args()
    workspace = args.workspace.expanduser().resolve()
    cwd = args.cwd.expanduser().resolve()
    try:
        rel = cwd.relative_to(workspace)
    except ValueError:
        rel = None
    domain = rel.parts[0] if rel and rel.parts and rel.parts[0] in DOMAINS else None
    root = git_root(cwd)
    try:
        project_rel = root.relative_to(workspace).as_posix() if root else None
    except ValueError:
        project_rel = None
    project_scope = f"project:{project_rel}" if project_rel and project_rel != "." else None
    recommended = project_scope or (f"domain:{domain}" if domain else "candidate-review")
    print(json.dumps({
        "workspace": str(workspace),
        "cwd": str(cwd),
        "inside_workspace": rel is not None,
        "domain": domain,
        "git_repository_root": str(root) if root else None,
        "project_scope": project_scope,
        "recommended_scope": recommended,
        "als_home": os.environ.get("ALS_HOME", str(Path.home() / ".agent-learning-system")),
        "policy": "scope is a suggestion; do not auto-promote knowledge",
    }, ensure_ascii=False, indent=2))
if __name__ == "__main__":
    main()
