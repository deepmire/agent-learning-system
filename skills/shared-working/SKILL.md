---
name: self-improving
description: Follow the workspace's shared harness and learn reusable working rules from explicit user corrections.
---

# Self-improving workflow

The shared files are in the current workspace at `.agent-shared/`. Do not look for a home-directory ALS installation.

## Before a task

1. Read `.agent-shared/HARNESS.md`.
2. Read `.agent-shared/RULES.md` and `.agent-shared/PROJECTS.md`.
3. Read the current project's own instructions and relevant documentation.
4. Understand the task and its scope before editing.

## When the user corrects you

1. Stop the rejected approach. Do not argue for it or continue it.
2. Apply the correction to the current task immediately.
3. Decide where it belongs:
   - One-time instruction: use it now; do not save it.
   - Project-specific rule: update that project's own instructions only when the user asks for persistence.
   - Cross-project rule: update `.agent-shared/RULES.md` only when the user says it should be general, apply in future, or explicitly asks you to remember it.
4. Before writing, check whether an existing rule already covers it. Update that rule instead of adding a duplicate.
5. Write a short, imperative rule that says when it applies and what behavior is required. Remove project-specific details.
6. Tell the user exactly what rule you changed.

## Important

- This Skill is a Markdown instruction. It does not need a Python package, database, CLI, hook, scoring system, or background service.
- Do not save every conversation or every correction. Only save explicitly reusable guidance.
- Never place secrets, credentials, customer/patient data, or private conversation transcripts in shared files.
