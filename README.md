# Shared Agent Working System

**[简体中文](README.zh-CN.md)**

A lightweight, user-controlled workflow and learning layer shared by multiple coding agents. ALS gives agents one common way to approach work and preserve explicitly approved lessons across projects. It **does not replace an agent's own harness/runtime**.

## How it works

ALS is installed by adding small **instruction pointers** to the instruction files an agent already discovers. Those pointers tell the agent where the shared ALS files live. When the agent loads those instructions for a task, it is expected to read the referenced workflow and rules, then follow them alongside its existing workspace and project instructions.

The flow looks like this:

```text
Agent starts / loads its native instructions
        |
        v
Agent global instruction pointer
        |
        +----> Shared WORKFLOW.md
        |
        +----> Shared RULES.md
        |
        v
Workspace instruction file (when installed)
        |
        +----> Workspace PROJECTS.md
        |
        v
Relevant project instructions (AGENTS.md, README, architecture docs)
        |
        v
Agent performs the task using its own harness, tools, hooks and MCPs
        |
        v
User correction? Apply it immediately to the current task
        |
        v
If explicitly approved as persistent, save it at the right scope
        |
        v
Other agents read the same shared rule on later tasks
```

This is **instruction-driven integration**, not a background service. ALS does not inject context into an agent, intercept every tool call, or force the agent to comply. The agent's own instruction-discovery behavior determines when pointers are loaded; the pointer then asks the agent to read the shared files. Skill availability likewise does not mean a Skill is automatically invoked on every task.

## ALS and the agent's existing harness

Keep the distinction clear:

| Layer | Responsibility | Examples |
|---|---|---|
| Agent harness/runtime | Runs the agent and manages context, tool execution, permissions, state and orchestration | Agent loop, Hooks, MCP servers, Commands, native Skills |
| ALS shared workflow | Describes the common way agents should approach tasks | `WORKFLOW.md` |
| ALS shared learning | Defines how corrections and reusable procedures are handled | `RULES.md`, `self-improving` Skill |
| Workspace/project instructions | Describe the current workspace and the individual project's constraints | Workspace `AGENTS.md`, `PROJECTS.md`, project `AGENTS.md`, README |

ALS does not replace, copy, or take ownership of an agent's Hooks, MCPs, Commands, Skills, settings, or runtime. Those remain configured and executed by the agent itself. Project-specific instructions also remain in their existing repositories. ALS adds shared guidance alongside them; it is not a new agent runtime or orchestration framework.

## What is in the shared directory?

Choose any directory name and location. There is no required global path:

```text
<your-shared-directory>/
├── WORKFLOW.md
├── RULES.md
├── rules/                 # domain rule files are created here as needed
└── skills/
    └── self-improving/
        ├── SKILL.md
        ├── LICENSE
        ├── references/
        │   └── skill-authoring.md
        └── assets/
            └── SKILL.template.md
```

- **`WORKFLOW.md`** — the common task workflow: establish context, read relevant instructions, make focused changes, respond to corrections, verify work and report actual results. It describes a work procedure; it is not a runtime harness.
- **`RULES.md`** — concise, domain-independent cross-project rules explicitly approved by the user, plus a `Topic Index` for domain rules. Keep the suggested 80-line budget soft, not a write limit.
- **`rules/<topic>.md`** — optional cross-project technical experience, loaded only when the current task matches the Topic Index. Paths are resolved relative to the shared `RULES.md` directory; no per-agent copies or links are created.
- **`skills/self-improving/SKILL.md`** — instructions for applying corrections, deciding their scope, and preserving verified multi-step procedures as Skills.

The shared directory is the single source of truth for cross-workspace workflow, rules and shared Skills. Agent-specific pointer files contain paths and brief directions, not copies of these documents.

## Install

Clone the repository (or use an existing checkout), then run the installer.

### Install for your user and one workspace

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system

mkdir -p "$HOME/agent-config/my-rules"
bash install.sh \
  --shared-dir "$HOME/agent-config/my-rules" \
  --workspace "$HOME/develop"
```

Replace both example paths with the locations you want to use.

### Install global integration only

If you want the shared workflow available across your agent's workspaces but do not want to integrate a particular workspace yet:

```bash
bash install.sh --shared-dir "$HOME/agent-config/my-rules"
```

This installs the shared files, global instruction pointers and supported Skill discovery links. It does not create a workspace `PROJECTS.md` or workspace-level pointer. You can add a workspace later by running the installer again with `--workspace /path/to/workspace`.

### What the installer changes

The installer creates missing shared files, ensures the shared `rules/` directory exists, and adds pointers through the supported discovery routes. Existing rules and Topic Index content are preserved; the installer does not create per-agent `rules/` links or copies:

| Agent | Global discovery integration | Workspace integration (when `--workspace` is supplied) |
|---|---|---|
| Codex | `~/.codex/AGENTS.md` | Workspace-root `AGENTS.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` | Workspace-root `AGENTS.md` |
| Pi | `~/.pi/agent/AGENTS.md` | Workspace-root `AGENTS.md` |
| Grok Build (Terminal) | `~/.grok/AGENTS.md` | Workspace-root `AGENTS.md` and `.grok/rules/shared-agent.md` |
| Cursor | Local plugin under `~/.cursor/plugins/local/shared-agent-working/` | `.cursor/rules/shared-agent.mdc` |
| Claude Code | `~/.claude/CLAUDE.md` | Workspace-root `CLAUDE.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` | Workspace-root `GEMINI.md` |
| Google Antigravity | Shared `~/.gemini/GEMINI.md` | Workspace `AGENTS.md` / `GEMINI.md` |
| GitHub Copilot | Personal instructions remain client-managed | Workspace `AGENTS.md` and `.github/copilot-instructions.md` |
| Windsurf Cascade (legacy) | `~/.codeium/windsurf/memories/global_rules.md` | `.windsurf/rules/als-shared.md` |
| Grok Build Agents Window | Uses Cursor-compatible rule integration | `.cursor/rules/shared-agent.mdc` |

The installer also creates native Skill discovery links for supported agents, including Claude Code, Gemini CLI, Antigravity, and Copilot workspace skills. Copilot personal instructions are not modified because their location is client-managed. Windsurf support targets legacy Cascade rule files only; see [Agent compatibility](docs/agent-compatibility.md) for version caveats and exact paths. Cursor may require a window reload or restart before its local plugin/rules are loaded.

The exact behavior still depends on each agent's supported instruction-discovery mechanism and configuration. The installer can create a pointer, but it cannot guarantee that every agent version, launch mode, or custom runtime will load or obey it. Check the agent's own documentation and verify the instructions are visible in its active context when integrating a new or customized agent.

### What is changed in your workspace?

When `--workspace` is provided, the installer adds a managed ALS section to the workspace-root `AGENTS.md`, creates `PROJECTS.md` only if it does not already exist, and configures supported workspace rule entry points.

Example:

```text
<workspace>/
├── AGENTS.md             # workspace instructions + ALS pointer
├── PROJECTS.md           # this workspace's own project map
├── checkers/
│   └── document_checker/
│       ├── AGENTS.md     # project-specific instructions
│       └── ...
└── other-projects/
```

The workspace `PROJECTS.md` is local to that workspace. It is not placed in the global shared directory, because different workspaces have different project structures. The installer creates a starter template; you should fill it with the actual directory and repository map for that workspace.

Global pointers refer to shared `WORKFLOW.md` and `RULES.md`. Workspace pointers additionally ask the agent to read that workspace's `PROJECTS.md` when present and then the relevant project's own instructions.

## What happens when an agent performs a task?

For example, suppose you open Codex in a workspace and ask it to modify a checker project:

1. **Load native instructions.** Codex starts using its own runtime and loads the global/workspace instructions supported by its current launch context.
2. **Discover ALS.** The ALS pointer tells Codex the exact shared directory and asks it to read `WORKFLOW.md` and `RULES.md`. The Topic Index then routes only relevant domain rules, resolved relative to the shared `RULES.md` directory.
3. **Establish workspace context.** If workspace integration is installed, Codex reads the workspace `AGENTS.md` and `PROJECTS.md`.
4. **Establish project context.** Codex reads the relevant project's `AGENTS.md`, README, architecture notes, code and tests.
5. **Execute using its own harness.** Codex plans and performs the task with its own tools, Hooks, MCP servers, Commands and Skills, following the applicable instructions from each layer.
6. **Apply corrections immediately.** If you correct its approach, it should stop the rejected approach and adjust the current task without first interrupting work to write documentation.
7. **Preserve only approved lessons.** If you approve a cross-project lesson, domain-independent rules go in `RULES.md`; technical experience goes in the matching `rules/<topic>.md`; project-only conventions stay in that project's instructions. Before writing, the agent checks the target and updates an existing rule when possible. A one-off instruction is not saved.
8. **Verify and report.** The agent runs relevant checks, reviews its changes and reports what passed, failed or was not run.

The instructions are intended to work together, not to erase one another. ALS supplies cross-project working conventions; workspace and project files supply local context and constraints. The agent must still resolve any genuine conflict according to its instruction hierarchy and ask when an ambiguity materially affects the task.

## Non-destructive integration and instruction conflicts

ALS must coexist with the user's existing workspace and agent configuration. It is not allowed to take ownership of unrelated instruction files.

### File ownership policy

| Existing target | Installer behavior |
|---|---|
| Workspace-root `AGENTS.md` | Preserve all existing text and append or update only the ALS-managed marker section. Back up the original before changing it. |
| Global agent instruction file (for example, `~/.codex/AGENTS.md`) | Preserve all existing text and append or update only the ALS-managed marker section. Back up the original before changing it. |
| Workspace Cursor/Grok rule file at an ALS integration path | Create only when absent. If an unmarked user file already exists, skip it unchanged and report the skip. |
| Existing Cursor local plugin or plugin rule without valid ALS ownership markers | Leave it untouched; do not adopt or overwrite it. |
| Workspace `PROJECTS.md` | Create from the template only when absent; preserve an existing workspace map. |
| Shared `WORKFLOW.md`, `RULES.md` and Skill files | Create only when absent; preserve user-customized files on reinstall. |
| Project-level `AGENTS.md` and project rules | Never modify them as part of workspace integration. |

ALS-managed sections are delimited by explicit markers. On reinstall, ALS may replace only the content inside its own valid marker pair. Text outside that region remains user-owned. If markers are missing, duplicated, or malformed in a file ALS already manages, installation reports an error and leaves that file unchanged. Symlinks and conflicting pre-existing agent-specific files are skipped rather than followed or replaced.

A skipped integration means ALS has not been added through that particular entry point. The installer reports the path and reason; it does not silently overwrite the file to make installation appear successful. Users can choose another supported integration path or manually reconcile the conflict.

### Instruction conflicts

ALS provides cross-project defaults; it does not override the user's local project or workspace requirements.

- System, platform and safety constraints remain highest priority.
- A clear instruction in the user's current task takes precedence over a standing convention, unless it conflicts with a higher-priority safety or platform constraint.
- Apply the most specific relevant instruction to the scope being changed. Project-specific requirements govern that project; workspace requirements govern the workspace; ALS rules are general defaults across projects.
- A local instruction that intentionally differs from an ALS general rule is not automatically an error. Follow the applicable local requirement for that project without changing the shared rule.
- If two applicable instructions at the same scope genuinely conflict, or their intent cannot be reconciled safely, ask the user before making a consequential choice.
- Never edit or delete user-owned instructions to resolve a conflict. Never promote a project-specific exception into shared `RULES.md` unless the user explicitly authorizes that broader scope.

## How corrections become shared learning

- Apply every user correction to the current task immediately.
- Do not turn a one-time request into a permanent rule.
- Put a persistent project-specific convention in that project's `AGENTS.md` or documentation, when persistence is authorized.
- Put a domain-independent cross-project rule in shared `RULES.md`, or reusable domain/toolchain experience in shared `rules/<topic>.md`, only when the user says it is general, should apply in future, or explicitly asks to remember/save it.
- A simple behavioral correction is a rule, not a Skill.
- Create a dedicated Skill only for a genuinely multi-step, reusable procedure with a passing verification check, a named failure pattern and at least one ruled-out dead end.
- Check the destination file semantically before writing; update an existing rule rather than creating competing copies.
- Load domain files only when their Topic Index entry matches the current task. Paths are relative to the shared `RULES.md` directory.
- Run rule GC only when the user explicitly asks. Show a proposal and diff, then wait for approval before editing. The local health checker validates structure and exact duplicates; it does not judge meaning or freshness.
- Never store secrets, credentials, customer/patient data or private conversation transcripts.

Because all agents point to the same shared directory, a rule written there becomes available to other agents the next time they load and read that file. There is no automatic cross-agent message broadcast or live context synchronization.

## Execution tracking and limitations

The current project is a Markdown instruction and installation system, **not an execution-monitoring platform**.

- It does not independently record whether an agent actually read a file.
- It does not collect every prompt, tool call, Hook or MCP invocation.
- It does not create a central task timeline or correlate corrections with code changes.
- It does not automatically verify that an agent followed the workflow.
- It does not run a background daemon, database or central event collector.

Agents may have their own session histories, logs and tool traces; Git records code changes; and the shared files show the current learning outcome. These are separate sources today, not a unified ALS audit trail. Do not treat an instruction pointer or an agent's statement that it read a file as independent proof of execution.

## Updates, preservation and migration

The installer follows the [non-destructive integration policy](#non-destructive-integration-and-instruction-conflicts): it creates missing files, preserves user-owned content, updates only valid ALS-managed marker regions, skips conflicting unowned agent-specific files, and backs up files before managed edits.
- A legacy shared `HARNESS.md` is migrated to `WORKFLOW.md`.
- A legacy shared `PROJECTS.md` is moved into the selected workspace if that workspace does not already have one. An existing destination takes precedence.

The installer does not overwrite your customized shared instructions when you update the repository checkout. To adopt newer defaults, review the repository version and merge changes into your own shared files deliberately.

## Third-party attribution

The `self-improving` Skill is adapted from
[`kulaxyz/self-learning-skills`](https://github.com/kulaxyz/self-learning-skills).

- **Upstream project:** `kulaxyz/self-learning-skills`
- **Upstream copyright holder:** `kulaxyz`
- **License:** MIT
- **Retained license notice:** [`skills/self-improving/LICENSE`](skills/self-improving/LICENSE)
- **Adapted material:** selected ideas and materials for learning from user corrections, deduplication, workflow verification, Skill authoring, and secret safety.

ALS changes the upstream approach to fit its user-controlled model: corrections are applied immediately to the current task, but cross-project rules are persisted only after an explicit user signal. Dedicated Skills are created only for verified, multi-step reusable procedures.

See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for the complete third-party notice.

## Scripts and implementation

The installer and integration scripts only set up files and discovery pointers. There is no
runtime database, daemon or mandatory Hook. You can edit the shared Markdown files directly
in your chosen directory.

Run the deterministic local rule health check with:

```bash
python3 scripts/check_rules_health.py --shared-dir "$HOME/agent-config/my-rules"
```

It checks Topic Index paths, orphan domain files, basic Markdown conventions, exact duplicate
rule entries, and the soft line budget. A budget overrun is a warning only. Semantic overlap,
conflicts and rule freshness remain agent-reviewed decisions. The checker is not a CI gate.
