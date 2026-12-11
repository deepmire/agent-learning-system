---
name: self-improving
description: >-
  Use this skill at the start of substantial work and whenever the user corrects you,
  describes a working preference, or identifies a reusable lesson. Read and maintain
  the user's Global, Workspace, and Project knowledge in the centralized ALS stores.
license: MIT
metadata:
  version: "3.1"
---

# ALS — Self-improving workflow

ALS is the user's portable knowledge system. This Skill is the single learning entry point;
Markdown files in the configured ALS directories are the knowledge source of truth. Never
create agent-specific copies of user knowledge, and never create an .als directory inside
an individual project.

## 1. Load relevant knowledge

At the start of substantial work, identify the current workspace and project, then read the
applicable files that exist:

- **Global:** the user's ALS home, normally ~/.als/rules/global.md.
- **Workspace:** <workspace-root>/.als/workspace/knowledge.md.
- **Project:** <workspace-root>/.als/projects/<project-relative-path>/knowledge.md.

The global ALS home may be customized during installation. The workspace root is the
configured shared development workspace, not an individual repository. Project knowledge
is stored centrally under that workspace's .als/projects directory, using the project's
path relative to the workspace as its directory key. For example, project
<workspace-root>/services/api maps to
<workspace-root>/.als/projects/services/api/knowledge.md.

If the workspace root or global path is unknown, do not guess; ask the user or use an
explicitly configured path. Do not create .als directories inside project roots.

Read the narrowest applicable knowledge first, while retaining higher-scope defaults.
Project knowledge is valid only for that project. Workspace knowledge applies across
projects in that workspace. Global knowledge applies across workspaces.

## 2. Apply corrections immediately

When the user corrects an approach, stop the rejected approach and apply the correction to
the current task. Do not delay the correction while discussing whether to save it.

## 3. Classify the lesson

Choose the narrowest correct scope:

- **One-time:** applies only to the current request; do not persist it.
- **Project:** applies to one repository or project; save to
  <workspace-root>/.als/projects/<project-relative-path>/knowledge.md.
- **Workspace:** applies across projects in one workspace; save to
  <workspace-root>/.als/workspace/knowledge.md.
- **Global:** applies across workspaces and projects; save to the configured global
  .als/rules/global.md.

Do not promote a project lesson to Workspace or Global merely because it may be useful elsewhere.
If scope is unclear and materially affects future behavior, ask one focused question.

## 4. Propose before persisting

Before changing a knowledge file:

1. Read the destination file and check for an existing equivalent rule.
2. Prefer updating or refining an existing entry over adding a duplicate.
3. Show the concise proposed lesson and exact destination path.
4. Wait for the user's approval, unless the user explicitly instructed you to save or remember it.
5. After approval, write only the relevant knowledge file and verify the resulting content.

A correction is authoritative for the current task, but is not automatically permission to persist it.

## 5. Write useful knowledge

Knowledge should be concise, durable, actionable, and understandable without the original chat.
Record the rule or lesson, its scope, and relevant conditions. Avoid speculative conclusions,
temporary task state, raw conversation transcripts, and details that will quickly become stale.

Never store passwords, API keys, access tokens, private customer/patient information, or other
sensitive personal or business data. Do not copy source code or large documentation into ALS.

## 6. Reuse and maintain

For future relevant tasks, read and apply the appropriate knowledge. If a stored rule is
outdated, contradictory, or no longer useful, explain the proposed change and obtain approval
before modifying it. Keep one authoritative entry; do not mirror it into agent-specific files.

## Important limitation

Installing a Skill in an agent's discovery directory makes it discoverable; it does not
technically force every agent to invoke it on every turn. ALS remains Soft Mode: no hooks,
forced prompt injection, gate, standalone runtime, database, or background service.
