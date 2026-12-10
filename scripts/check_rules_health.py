#!/usr/bin/env python3
"""Deterministic structural checks for a user's shared ALS rules directory."""
from __future__ import annotations

import argparse
from pathlib import Path
import re

DEFAULT_BUDGET = 80
INDEX_HEADING = "## Topic Index"
TICK = chr(96)
INDEX_PATH_RE = re.compile(re.escape(TICK) + r"(rules/[^\s" + re.escape(TICK) + r"]+\.md)" + re.escape(TICK))
RULE_ITEM_RE = re.compile(r"^\s*(?:[-*+] |\d+\. )(.+?)\s*$")


def inspect(shared_dir: Path, budget: int = DEFAULT_BUDGET) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    rules_file = shared_dir / "RULES.md"
    rules_dir = shared_dir / "rules"

    if not rules_file.is_file():
        return ([f"ERROR: missing {rules_file}"], warnings)

    lines = rules_file.read_text(encoding="utf-8").splitlines()
    if not any(line.startswith("# ") for line in lines):
        errors.append("ERROR: RULES.md must contain a level-one heading")
    if INDEX_HEADING not in lines:
        errors.append(f"ERROR: RULES.md must contain {INDEX_HEADING!r}")

    index_text = ""
    if INDEX_HEADING in lines:
        start = lines.index(INDEX_HEADING) + 1
        next_heading = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
        index_text = "\n".join(lines[start:next_heading])

    declared: set[str] = set()
    for match in INDEX_PATH_RE.finditer(index_text):
        relative = match.group(1)
        candidate = Path(relative)
        if candidate.is_absolute() or ".." in candidate.parts or len(candidate.parts) != 2:
            errors.append(f"ERROR: unsafe Topic Index path: {relative}")
            continue
        if candidate.parts[0] != "rules":
            errors.append(f"ERROR: Topic Index path must start with rules/: {relative}")
            continue
        declared.add(relative)
        target = (shared_dir / candidate).resolve()
        try:
            target.relative_to(shared_dir.resolve())
        except ValueError:
            errors.append(f"ERROR: Topic Index path escapes shared directory: {relative}")
            continue
        if not target.is_file():
            errors.append(f"ERROR: indexed domain file does not exist: {relative}")

    if rules_dir.exists() and not rules_dir.is_dir():
        errors.append("ERROR: rules path exists but is not a directory")
    domain_paths = sorted(rules_dir.glob("*.md")) if rules_dir.is_dir() else []
    actual = {path.relative_to(shared_dir).as_posix() for path in domain_paths}
    for orphan in sorted(actual - declared):
        errors.append(f"ERROR: unindexed domain file: {orphan}")

    rule_items: dict[str, list[str]] = {}
    files = [rules_file, *domain_paths]
    for file_path in files:
        file_lines = file_path.read_text(encoding="utf-8").splitlines()
        relative = file_path.relative_to(shared_dir).as_posix()
        if file_path == rules_file and INDEX_HEADING in file_lines:
            index_start = file_lines.index(INDEX_HEADING)
            file_lines = file_lines[:index_start]
        if file_path.parent == rules_dir:
            if not any(line.startswith("# ") for line in file_lines):
                errors.append(f"ERROR: {relative} must contain a level-one heading")
            if not any(RULE_ITEM_RE.match(line) for line in file_lines):
                errors.append(f"ERROR: {relative} must contain at least one Markdown rule-list item")
        for line_number, line in enumerate(file_lines, 1):
            match = RULE_ITEM_RE.match(line)
            if not match:
                continue
            normalized = " ".join(match.group(1).split()).casefold()
            if normalized:
                rule_items.setdefault(normalized, []).append(f"{relative}:{line_number}")

    for locations in rule_items.values():
        if len(locations) > 1:
            errors.append("ERROR: exact duplicate rule entry: " + ", ".join(locations))

    if len(lines) > budget:
        warnings.append(
            f"WARNING: RULES.md has {len(lines)} lines; suggested soft budget is {budget}. "
            "This does not block writes."
        )
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shared-dir", type=Path, required=True,
                        help="Directory containing the shared RULES.md and rules/ directory")
    parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET,
                        help=f"Soft RULES.md line budget (default: {DEFAULT_BUDGET})")
    args = parser.parse_args()
    if args.budget < 1:
        parser.error("--budget must be positive")
    shared_dir = args.shared_dir.expanduser().resolve()
    errors, warnings = inspect(shared_dir, args.budget)
    for message in errors + warnings:
        print(message)
    if not errors and not warnings:
        print("OK: shared rules structure is healthy")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
