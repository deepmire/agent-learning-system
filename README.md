# Shared Agent Working System

A small, user-controlled set of Markdown instructions shared by multiple coding agents.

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
├── HARNESS.md
├── RULES.md
├── PROJECTS.md
└── skills/
    └── self-improving/
        ├── SKILL.md
        ├── LICENSE
        ├── references/skill-authoring.md
        └── assets/SKILL.template.md
```

- `HARNESS.md`: common workflow followed by every agent.
- `RULES.md`: cross-project rules explicitly approved by you.
- `PROJECTS.md`: workspace/project map.
- `skills/self-improving/SKILL.md`: how to apply corrections and decide what to preserve.

## Agent entry points installed

With `--workspace`, the installer creates or updates these project-level discovery files:

| Agent | Official discovery path | Purpose |
|---|---|---|
| Codex | `AGENTS.md` at workspace root | Project instructions |
| OpenCode | `AGENTS.md` at workspace root | Project instructions |
| Pi | `AGENTS.md` at workspace root | Project context |
| Grok Build (Terminal) | `AGENTS.md` and `.grok/rules/shared-agent.md` | Project instructions and TUI rules |
| Grok Build Agents Window | `.cursor/rules/shared-agent.mdc` | Always-applied project rule |
| Cursor | `.cursor/rules/shared-agent.mdc` | Always-applied project rule |

The installer also adds global pointers for Codex (`~/.codex/AGENTS.md`), OpenCode
(`~/.config/opencode/AGENTS.md`), Pi (`~/.pi/agent/AGENTS.md`), and Grok
(`~/.grok/AGENTS.md`). Cursor's supported file-backed global rule route is a local plugin
under `~/.cursor/plugins/local/shared-agent-working/`; the installer creates that plugin.
Cursor may need a window reload or restart after installation.

All pointer files contain only short instructions and the exact shared-directory path. They
do not duplicate the common rules. Existing user files are preserved: managed sections are
updated idempotently, unmanaged files at project-specific Cursor/Grok rule paths are skipped,
and backups are placed under the shared directory.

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

## Upstream Skill and license

The self-learning workflow is adapted from
[kulaxyz/self-learning-skills](https://github.com/kulaxyz/self-learning-skills), licensed under
MIT. Its recognition, deduplication, verification, Skill-authoring, and secret-safety ideas are
retained, while persistence is changed to match this project's policy: a cross-project rule is
written only after your explicit signal. The upstream MIT license is included with the Skill.

## Scripts

No runtime scripts, database, hooks, scoring, or background service are required. The Skill is
Markdown. The installer scripts only set up files and discovery pointers. You can edit all
shared instructions directly in your chosen directory.
