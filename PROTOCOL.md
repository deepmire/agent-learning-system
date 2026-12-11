# ALS Core Protocol

## Purpose

ALS (Agent Learning System) is a lightweight, Markdown-first, cross-agent personal knowledge and learning system.

Its goal is that any compatible AI agent can inherit the user's accumulated work experience, understand the user's working habits, accept corrections, and become more effective over time.

Knowledge belongs to the user, not to an agent vendor. ALS is not an agent runtime, database, vector store, background memory service, or mandatory hook system.

## Knowledge scopes

| Scope | Store | Contains |
|---|---|---|
| Global | `~/.als/` by default | User preferences, general workflow, cross-workspace experience, general Skills |
| Workspace | `<workspace>/.ALS/` | Workspace conventions, shared technical knowledge, project map |
| Project | Native project files | Project architecture, business rules, tests, project-specific Skills |

Knowledge flows downward: **Global → Workspace → Project**.

Project knowledge stays in the project repository's native files (`AGENTS.md`, README, docs, tests, and native Skills). Projects do not get a separate `.ALS/` directory.

Promoting knowledge to a broader scope requires user approval, evidence that it is reusable, and removal of project-specific or sensitive information. The agent must not silently generalize a local exception.

## Four responsibilities

These are logical responsibilities, not four required directories or services:

- **Memory:** keep approved, reusable knowledge.
- **Learning:** recognize corrections, failures, and verified successes; propose reusable lessons.
- **Governance:** keep scope clear and make approval, review, and change history user-controlled.
- **Agent Integration:** help different agents discover and read the same knowledge.

The implementation stays Markdown-first and lightweight, using ordinary files and only small deterministic scripts where useful.

## Knowledge boundaries

- Global describes the user and practices that apply across workspaces.
- Workspace describes the current working environment and knowledge shared by its projects.
- Project describes only that project's facts, architecture, business behavior, and tests.
- User preferences and behavioral constraints are different: preferences describe how the user likes to work; rules describe what must or must not be done.
- Reusable rules/experience and technical reference documentation have distinct purposes.
- Do not store credentials, private conversations, patient/customer identifiers, or other sensitive data.
- When scopes or instructions conflict and the correct choice is unclear, ask the user.

## Learning and approval

1. Apply every correction to the current task immediately.
2. Decide whether the lesson is reusable and identify its proper scope.
3. If it is reusable, present it as a pending candidate.
4. Only the user can approve or reject a candidate.
5. After approval, write it to the approved destination and record the change.
6. If writing fails, keep it approved but not promoted; never claim it was saved.
7. A candidate approval does not by itself authorize unrelated project or user-file changes.

Create candidates for reusable corrections, recurring failures, verified successful approaches, explicit requests to remember, and durable agreements. Do not create them for one-off instructions, guesses, temporary issues, accidental approaches, or sensitive information.

## Governance

Scripts may check facts that can be determined reliably, such as scope labels, required identity, index paths, links, exact duplicates, and candidate approval state.

Agents and users remain responsible for semantic conflicts, whether a scope is appropriate, sensitivity review, approval decisions, and whether an outcome was genuinely verified.

A checker must not claim to understand meaning or detect every sensitive value.

## Agent read/write rules

- A Global pointer may refer only to the Global Store; it must never contain a workspace path.
- A Workspace pointer guides the agent from Global knowledge to Workspace knowledge, then to the relevant project's native instructions.
- Load user preferences when relevant; do not force every preference file into every task.
- Agent-native files contain discovery pointers and agent-specific configuration only, not duplicated shared rule bodies.
- Never overwrite or delete user knowledge without explicit authorization.
- A pointer is a request to read, not proof that the agent actually read or applied the knowledge.

## MVP

The first implementation should provide only:

1. The three scopes and their knowledge boundaries.
2. Minimal Global and Workspace stores and templates.
3. Basic deterministic checks for scope, identity, indexes, links, exact duplicates, and candidate state.
4. Global and Workspace agent pointers with markers, dry-run, and non-overwriting behavior.
5. A manual candidate → user approval → promotion workflow with a simple change log.
6. Clear installation and usage documentation.

Automatic migration, automated semantic conflict resolution, background session capture, behavior analytics, GUI, external memory services, and platform-specific integrations beyond the initial supported environments are not MVP requirements.

## Red lines

1. Never put a workspace path in a Global pointer.
2. Never let an agent approve its own candidate.
3. Never overwrite user knowledge without authorization.
4. Never conflate Saved, Retrieved, Applied, and Verified.
5. Never copy project knowledge into ALS.
6. Never create a project-level `.ALS/` directory.
7. Never maintain per-agent copies of shared rule bodies.
8. Never add databases, vector stores, background services, or an ALS runtime.
9. Never treat a soft pointer as proof of reading.
10. Never claim verification without evidence.

---

This protocol defines product boundaries and responsibilities. File schemas, installer internals, migration behavior, and upgrade mechanisms are implementation decisions and must not be treated as approved merely because they are technically possible.
