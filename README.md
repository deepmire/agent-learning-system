# Shared Agent Workspace

A lightweight shared working setup for multiple coding agents in one workspace.

## Fixed location

The shared files live inside the workspace, not in the user's home directory:

```text
~/develop/
├── AGENTS.md
├── .agent-shared/
│   ├── HARNESS.md
│   ├── RULES.md
│   ├── PROJECTS.md
│   └── skills/
│       └── self-improving/
│           └── SKILL.md
├── agents/
├── audits/
└── ...
```

- `.agent-shared/HARNESS.md`: the common workflow every agent follows.
- `.agent-shared/RULES.md`: durable cross-project rules created from your reusable corrections.
- `.agent-shared/PROJECTS.md`: workspace directory map and pointers to project documentation.
- `.agent-shared/skills/self-improving/SKILL.md`: tells an agent how to react to corrections and update rules.

## Are scripts required?

No runtime scripts or database are required. The Skill is a Markdown instruction file read by the agent. The only script in this repository is an installer/helper that copies the shared files, adds a pointer to the workspace `AGENTS.md`, and optionally creates skill links for supported agent runtimes. Once installed, agents work by reading and editing Markdown files.

## Install into a workspace

Clone this repository anywhere, then run:

```bash
bash install.sh --workspace "$HOME/develop"
```

The installer creates `$HOME/develop/.agent-shared/`. It does not put the shared working rules under `~/.agent-learning-system`. It preserves an existing RULES.md and backs up files it changes.

## Agent setup

Each agent's global or workspace instruction should point to:

- `.agent-shared/HARNESS.md`
- `.agent-shared/RULES.md`
- `.agent-shared/PROJECTS.md`

If the agent supports Skills, expose `.agent-shared/skills/self-improving/` through its skill discovery path. The installer creates symlinks where known; if a runtime uses a different skill directory, configure that one path manually. The skill itself requires no companion Python script.

## Correction policy

- Apply every correction immediately to the current task.
- Persist a rule only when the user says it is general, should apply in future, or explicitly asks to save it.
- Put project-specific rules in that project's own instructions.
- Keep shared rules short, actionable, and free of secrets or private data.
- Edit an existing rule rather than duplicating it.
