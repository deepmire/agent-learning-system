# Shared Agent Working System

A small set of shared Markdown instructions for multiple coding agents.

## User chooses the shared directory

There is no fixed directory name or required location. Create a directory wherever you want, give it any name, and pass its path to the installer. Examples:

- `~/develop/.my-agent-rules`
- `~/agent-config/shared`
- `/mnt/d/team/agent-standards`

The chosen directory contains:

```text
<your-shared-directory>/
├── HARNESS.md
├── RULES.md
├── PROJECTS.md
└── skills/
    └── self-improving/
        └── SKILL.md
```

- `HARNESS.md`: common work method.
- `RULES.md`: reusable rules learned from your corrections.
- `PROJECTS.md`: workspace directory map and pointers to project documentation.
- `skills/self-improving/SKILL.md`: how the agent recognizes and records reusable corrections.

## Scripts

No runtime scripts, database, hooks, or background service are required. The Skill is a Markdown instruction. The installer is optional setup automation; it copies files and can add a pointer to a workspace's root `AGENTS.md`.

## Install

Clone this repository, create the shared directory you want, then pass its exact path:

```bash
mkdir -p "$HOME/agent-config/my-rules"
bash install.sh --shared-dir "$HOME/agent-config/my-rules"
```

Optionally connect a workspace root so its `AGENTS.md` points to the shared files:

```bash
bash install.sh --shared-dir "$HOME/agent-config/my-rules" --workspace "$HOME/develop"
```

The installer preserves an existing `RULES.md` and backs up the other managed files before replacing them. The workspace integration uses the exact shared-directory path you supplied. The same Skill is linked into common agent skill discovery directories where possible; existing paths are left untouched.

## How corrections become rules

- Apply every correction immediately to the current task.
- One-off corrections are not saved.
- Project-specific rules belong in that project's instructions.
- Cross-project rules are added to `RULES.md` when the user says they are general, should apply in future, or explicitly asks to save them.
- Check for duplicates, update existing rules, and keep rules short and actionable.
- Never store secrets or private customer/patient information.

## Agent configuration

Each agent should read the shared directory path referenced by the workspace root `AGENTS.md` (or configured directly in its own instructions). Agent-specific harness configuration should contain only runtime/tool differences, not another copy of the common workflow.
