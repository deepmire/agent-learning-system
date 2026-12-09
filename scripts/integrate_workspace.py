#!/usr/bin/env python3
"""Add a pointer to a user-selected shared instructions directory."""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path
import sys

BEGIN = "<!-- SHARED-AGENT-WORKING:BEGIN -->"
END = "<!-- SHARED-AGENT-WORKING:END -->"


def make_block(shared_dir: Path) -> str:
    base = str(shared_dir)
    return f"""<!-- SHARED-AGENT-WORKING:BEGIN -->
## Shared Agent Working Instructions

Before substantial work, read:
- {base}/HARNESS.md
- {base}/RULES.md
- {base}/PROJECTS.md

Use {base}/skills/self-improving/SKILL.md when processing reusable corrections. Then read the relevant project README, AGENTS.md, and architecture notes. Project-specific instructions remain in the project.

<!-- SHARED-AGENT-WORKING:END -->"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--shared-dir", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    workspace = args.workspace.expanduser().resolve()
    shared_dir = args.shared_dir.expanduser().resolve()
    if not workspace.is_dir():
        print(f"Workspace does not exist: {workspace}", file=sys.stderr)
        return 2
    if not shared_dir.is_dir():
        print(f"Shared directory does not exist: {shared_dir}", file=sys.stderr)
        return 2

    target = workspace / "AGENTS.md"
    old = target.read_text(encoding="utf-8") if target.exists() else ""
    if old.count(BEGIN) != old.count(END) or old.count(BEGIN) > 1:
        print(f"Invalid or duplicated managed markers in {target}; refusing to edit", file=sys.stderr)
        return 1

    block = make_block(shared_dir)
    if old.count(BEGIN):
        before, rest = old.split(BEGIN, 1)
        _, after = rest.split(END, 1)
        new = before.rstrip() + "\n\n" + block + after
    else:
        new = old.rstrip() + ("\n\n" if old.strip() else "") + block + "\n"

    if new == old:
        print(f"UNCHANGED {target}")
        return 0
    if args.dry_run:
        print(f"WOULD_UPDATE {target}")
        return 0

    backup = shared_dir / "backups" / "workspace-integration" / dt.datetime.now().strftime("%Y%m%d-%H%M%S") / "AGENTS.md"
    if target.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(target.read_bytes())
    target.write_text(new, encoding="utf-8")
    print(f"UPDATED {target}")
    print(f"Backup: {backup}" if backup.exists() else "Created new workspace AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
