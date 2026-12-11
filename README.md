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

## Install

Clone the repository:

```bash
git clone https://github.com/deepmire/agent-learning-system.git
cd agent-learning-system
```

Install the Global Store and an optional Workspace Store:

```bash
bash install.sh --dual-store --workspace "$HOME/develop"
```

This uses `~/.als/` for Global knowledge and creates `<workspace>/.ALS/` for Workspace knowledge. For Global-only integration, omit `--workspace`. Preview the operation with `--dry-run`.

The installer preserves existing knowledge files and user-owned agent configuration. It does not automatically migrate data from the previous single shared-directory layout. Existing installations can continue using the legacy `--shared-dir` mode until migration is explicitly planned.

## Design principles

1. Knowledge belongs to the user, not to an agent vendor.
2. Changing agents must not mean starting over.
3. Corrections apply immediately; persistent learning requires user approval.
4. Store knowledge at the narrowest correct scope.
5. Keep project facts in the project.
6. Prefer Markdown and small deterministic tools.
7. Never claim that a pointer proves an agent read or applied knowledge.

See the [Core Protocol](PROTOCOL.md) for product boundaries, learning rules, the MVP, and red lines.
