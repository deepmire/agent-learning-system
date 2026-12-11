# Agent Learning System (ALS)

**[简体中文](README.zh-CN.md) · [Core Protocol](PROTOCOL.md)**

ALS is a lightweight, Markdown-first personal knowledge and learning system shared across AI agents.

> **Learn once. Carry your experience to every agent.**

ALS aims to let any compatible agent inherit your accumulated work experience, understand your working habits, accept your corrections, and become more effective over time. Your knowledge belongs to you—not to the vendor or memory system of a particular agent.

## The learning loop

```text
User task
   ↓
Agent reads relevant personal, workspace, and project knowledge
   ↓
Agent performs the work
   ↓
User correction / reusable failure / verified success
   ↓
Pending candidate
   ↓  user approval
Approved knowledge is saved at the right scope
   ↓
Any compatible agent can reuse it later
```

Corrections are applied to the current task immediately. Reusable lessons become long-term knowledge only with user approval.

## Three knowledge scopes

| Scope | What belongs here |
|---|---|
| **Global** — `~/.als/` | Your preferences, general workflow, cross-workspace experience, general Skills |
| **Workspace** — `<workspace>/.ALS/` | Workspace conventions, shared technical knowledge, project map |
| **Project** — native project files | Project architecture, business rules, tests, project-specific Skills |

Knowledge flows downward: **Global → Workspace → Project**. Project-specific knowledge stays in the project repository. A project does not need its own `.ALS/` directory.

## Four responsibilities

- **Memory:** preserve approved knowledge.
- **Learning:** turn useful corrections and experience into candidates.
- **Governance:** keep scope and approval under user control.
- **Agent Integration:** let different agents discover and read the same knowledge.

These are logical responsibilities, not separate services or mandatory directories.

## What ALS is—and is not

ALS is:
- Portable Markdown knowledge, independent of a specific agent vendor.
- A user-controlled way to accumulate preferences, working practices, and reusable experience.
- A lightweight learning process that accepts corrections without silently promoting guesses.

ALS is not:
- An agent runtime or orchestration framework.
- A database, vector store, or background memory service.
- A system that captures every conversation or automatically saves everything.
- A replacement for project documentation or an agent's native tools and configuration.

## Current implementation status

The existing installer is the earlier single-shared-directory implementation. It does **not yet implement the complete Global / Workspace / Project protocol** described above. The three-scope protocol is the target for the ongoing upstream refactor.

Until the refactor is released, use the installation instructions and behavior documented for the current code. Do not assume the new default paths or candidate workflow are already implemented.

## Current installer (legacy layout)

The current installer uses a user-selected shared directory:

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system

bash install.sh \
  --shared-dir "$HOME/agent-config/my-rules" \
  --workspace "$HOME/develop"
```

For global integration only, omit `--workspace`. Existing user files are preserved; managed pointer regions use markers, and conflicting unowned files are skipped. The current installer is not a Global/Workspace dual-store installer.

## Design principles

1. Knowledge belongs to the user, not to an agent vendor.
2. Changing agents must not mean starting over.
3. Corrections apply immediately; persistent learning requires user approval.
4. Store knowledge at the narrowest correct scope.
5. Keep project facts in the project.
6. Prefer Markdown and small deterministic tools.
7. Never claim that a pointer proves an agent read or applied knowledge.

See the [Core Protocol](PROTOCOL.md) for the approved product boundaries, learning rules, MVP, and red lines.
