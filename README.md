# ALS — Agent Learning System

ALS (Agent Learning System) is a lightweight, cross-agent personal knowledge and continuous learning system.

**Regardless of which AI agent the user chooses, it can inherit the user's accumulated work experience, understand the user's working habits, accept the user's corrections, and continuously accumulate experience so that it increasingly understands and completes the user's work accurately.**

ALS does not try to become another agent or depend on a specific vendor. It uses a unified set of Markdown knowledge files, cross-agent discovery pointers, and a user-controlled learning process so knowledge can accumulate, be reused, and move with the user between agents.

## Core Principles

1. Knowledge belongs to the user, not to any particular agent.
2. Switching agents must not mean losing accumulated long-term experience.
3. User preferences, working habits, and technical experience should accumulate over time.
4. Agents must accept user corrections and identify reusable lessons within them.
5. New experience becomes permanent knowledge only after user approval.
6. Knowledge is organized into three scopes: Global, Workspace, and Project.
7. Markdown-first: lightweight, open, and portable.
8. No dependency on databases, a standalone runtime, background services, or vendor-specific features.

## How to Use

### 1. Get ALS

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system
```

### 2. Install for your user account and workspace

Run from the ALS repository directory:

```bash
bash install.sh --shared-dir "$HOME/.ALS" --workspace "/path/to/your/workspace"
```

Replace `/path/to/your/workspace` with your actual workspace root.

- `--shared-dir`: selects the shared ALS knowledge directory. The example uses `~/.ALS`; you may choose another location.
- `--workspace`: selects the workspace root. The installer adds workspace discovery pointers and creates `projects.md` if it does not already exist.
- Omit `--workspace` if you only want user-level Global knowledge integration.

The installer places shared workflow instructions, Global knowledge, and the learning Skill in the shared directory, then configures discovery pointers for supported agents. Existing user files are preserved where possible, and existing Skill paths are not overwritten. Cursor may need a restart or **Developer: Reload Window** to load the local plugin.

### 3. Let your agent use the knowledge

After installation, start working with a configured agent as usual. Before substantial work, the agent should read:

- `workflow.md` in the shared directory for common working practices and the learning process.
- `rules.md` in the shared directory for Global preferences and cross-workspace experience.
- `projects.md` at the current workspace root for Workspace conventions, experience, and the project map, when present.
- The current project's own `AGENTS.md`, README, and other documentation for Project-specific knowledge.

You do not need to copy these files into each agent's knowledge directory. Agent configuration files are discovery pointers; the Markdown files remain the single source of truth.

### 4. Learn continuously through everyday work

Assign tasks as usual and correct the agent directly whenever its approach differs from what you expect.

For example:

- “Use asynchronous interfaces consistently in this project; do not introduce a synchronous implementation.”
- “Before submitting code, run the existing tests.”
- “This requirement applies only to the current project; do not make it a global rule.”

The agent should:

1. Apply the correction immediately to the current task.
2. Decide whether it is one-time guidance or reusable Project, Workspace, or Global knowledge.
3. Check the destination file to avoid duplicate entries.
4. Explain the proposed lesson and where it should be saved.
5. **Wait for your approval** before writing it into the corresponding Markdown file.
6. Read and apply the saved lesson in relevant future tasks.

You can also explicitly say “remember this rule” or “save this as a global lesson.” One-time instructions should not be persisted, and project-specific experience should not be promoted to a global rule.

## Where Does Each Knowledge Scope Live?

| Scope | Location | Applies to |
|---|---|---|
| Global | `rules.md` in the shared directory | Across workspaces and projects |
| Workspace | `projects.md` at the workspace root | Projects within the current workspace |
| Project | The project's own `AGENTS.md` or documentation | The current project |

Always use the narrowest scope that correctly describes the lesson. Do not turn project-specific constraints into global rules.

## Agent Support and Operating Model

The installer currently configures user-level discovery for Codex, OpenCode, Pi, Grok, and Cursor, and workspace-level pointers for the corresponding supported environments. Other agents can also use ALS by referencing the same shared Markdown files from their native instruction files.

ALS uses **Soft Mode (pointer-based reading)**: it provides clear discovery pointers and working conventions, while each agent reads and follows the files. It does not rely on forced injection, hooks, a database, or background services. Instruction-following behavior may vary between agents.

## Knowledge Boundaries

- Never store passwords, API keys, access tokens, or other credentials.
- Never store patient/customer personal information or sensitive business data.
- Do not treat private conversation transcripts as knowledge-base content.
- Never write new experience into permanent knowledge files without user approval.

**The ultimate goal: users should cultivate one body of knowledge over time, rather than training every new agent from scratch.**
