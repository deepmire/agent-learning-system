#!/usr/bin/env python3
"""Add a minimal pointer to the shared harness in a workspace-root AGENTS.md."""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path
import os
import sys

BEGIN = "<!-- SHARED-AGENT-WORKING:BEGIN -->"
END = "<!-- SHARED-AGENT-WORKING:END -->"
BLOCK = """<!-- SHARED-AGENT-WORKING:BEGIN -->
## Shared Agent Working Instructions

Before substantial work, read:
- ~/.agent-learning-system/HARNESS.md
- ~/.agent-learning-system/RULES.md

Then read the relevant project README, AGENTS.md, and architecture notes. Follow project-specific instructions for project-specific behavior. Keep reusable cross-project rules in the shared RULES.md only when the user explicitly asks to make a correction general or persistent.

<!-- SHARED-AGENT-WORKING:END -->"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    workspace = args.workspace.expanduser().resolve()
    if not workspace.is_dir():
        print(f"Workspace does not exist: {workspace}", file=sys.stderr)
        return 2

    target = workspace / "AGENTS.md"
    old = target.read_text(encoding="utf-8") if target.exists() else ""
    if old.count(BEGIN) != old.count(END) or old.count(BEGIN) > 1:
        print(f"Invalid or duplicated managed markers in {target}; refusing to edit", file=sys.stderr)
        return 1
    if old.count(BEGIN):
        before, rest = old.split(BEGIN, 1)
        _, after = rest.split(END, 1)
        new = before.rstrip() + "\n\n" + BLOCK + after
    else:
        new = old.rstrip() + ("\n\n" if old.strip() else "") + BLOCK + "\n"
    if new == old:
        print(f"UNCHANGED {target}")
        return 0
    if args.dry_run:
        print(f"WOULD_UPDATE {target}")
        return 0

    backup_root = Path(os.environ.get("ALS_HOME", str(Path.home() / ".agent-learning-system")))
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = backup_root / "backups" / "workspace-integration" / stamp / "AGENTS.md"
    if target.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(target.read_bytes())
    target.write_text(new, encoding="utf-8")
    print(f"UPDATED {target}")
    if target.exists():
        print(f"Backup: {backup}" if backup.exists() else "Created new workspace AGENTS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
