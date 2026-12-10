# Shared Agent Working System

A small, user-controlled set of Markdown instructions shared by multiple coding agents. It provides a common **workflow and rule layer**; it does not replace each agent's actual harness/runtime.

## One shared directory, chosen by you

There is no fixed directory name or required location. Create a directory wherever you want,
give it any name, and pass its exact path to the installer:

```bash
mkdir -p "$HOME/agent-config/my-rules"
bash install.sh --shared-dir "$HOME/agent-config/my-rules" --workspace "$HOME/develop"
```

The shared directory contains:

```text
<your-shared-directory>/
├── WORKFLOW.md
├── RULES.md
└── skills/
    └── self-improving/
        ├── SKILL.md
        ├── LICENSE
        ├── references/skill-authoring.md
        └── assets/SKILL.template.md
```

- `WORKFLOW.md`: common task-execution workflow and behavioral conventions.
- `RULES.md`: cross-project rules explicitly approved by you.
- `skills/self-improving/SKILL.md`: how to apply corrections and decide what to preserve.

The workflow file is deliberately not called `HARNESS.md`: an actual agent harness is the
runtime/orchestration layer that manages the agent loop, tools, context, state, and permissions.
This project supplies shared instructions that an existing harness can load; it does not
implement or replace that runtime.

## Workspace-specific project map

When `--workspace` is supplied, the installer creates a `PROJECTS.md` in that workspace only
if one does not already exist. It is a starter index for that workspace's directories and
repositories. Existing maps are preserved. Different workspaces maintain independent maps.

```text
<workspace>/
├── AGENTS.md       # workspace instructions and shared-directory pointer
├── PROJECTS.md     # this workspace's project map
└── <project repositories>/
```

The global shared directory never contains a workspace-specific project map. Global agent
pointers load only `WORKFLOW.md` and `RULES.md`; workspace pointers additionally direct agents
to the current workspace's own `PROJECTS.md`.

## Agent entry points installed

With `--workspace`, the installer creates or updates these project-level discovery files:

| Agent | Official discovery path | Purpose |
|---|---|---|
| Codex | `AGENTS.md` at workspace root | Workspace and project instructions |
| OpenCode | `AGENTS.md` at workspace root | Workspace and project instructions |
| Pi | `AGENTS.md` at workspace root | Workspace and project context |
| Grok Build (Terminal) | `AGENTS.md` and `.grok/rules/shared-agent.md` | Workspace instructions and TUI rules |
| Grok Build Agents Window | `.cursor/rules/shared-agent.mdc` | Always-applied workspace rule |
| Cursor | `.cursor/rules/shared-agent.mdc` | Always-applied workspace rule |

The installer also adds global pointers for Codex (`~/.codex/AGENTS.md`), OpenCode
(`~/.config/opencode/AGENTS.md`), Pi (`~/.pi/agent/AGENTS.md`), and Grok
(`~/.grok/AGENTS.md`). Cursor's supported file-backed global rule route is a local plugin
under `~/.cursor/plugins/local/shared-agent-working/`; the installer creates that plugin.
Cursor may need a window reload or restart after installation.

All pointer files contain only short instructions and the exact shared-directory path. They
do not duplicate the common rules. Existing user files are preserved: managed sections are
updated idempotently, unmanaged files at project-specific Cursor/Grok rule paths are skipped,
and backups are placed under the shared directory.

## Installation and updates

The installer is non-destructive for shared content: it creates missing starter files but
preserves existing `WORKFLOW.md`, `RULES.md`, Skills, and workspace `PROJECTS.md`. On upgrade,
it migrates a legacy shared `HARNESS.md` to `WORKFLOW.md`, and moves a legacy shared
`PROJECTS.md` into the selected workspace when that workspace does not already have one.
Existing destination files always take precedence. To adopt a newer default, review the
repository version and merge it into your copy deliberately.

## How corrections become rules

- Apply every correction immediately to the current task.
- One-off corrections are not saved.
- Project-specific persistent rules belong in that project's own instructions.
- Cross-project behavioral corrections go into shared `RULES.md` only when you say they are
  general, should apply in future, or explicitly ask to remember/save them.
- Simple corrections are rules, not Skills.
- Create a separate Skill only for a genuinely multi-step, reusable workflow that has a passing
  verification check, a named failure pattern, and at least one ruled-out dead end.
- Check for duplicates and update existing rules rather than creating competing copies.
- Never store secrets, credentials, private transcripts, or customer/patient data.

## Third-party attribution

The `self-improving` Skill adapts selected ideas and materials from the
[`kulaxyz/self-learning-skills`](https://github.com/kulaxyz/self-learning-skills) project.
Attribution, upstream project details, license information, and the adaptation notice are
maintained in the repository-level
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md), not in the Skill instructions or its
Agent-facing description.

## Scripts

No runtime database, hooks, or background service are required. The Skill is Markdown. The
installer scripts only set up files and discovery pointers. You can edit all shared instructions
directly in your chosen directory.
