---
name: self-improving
description: Learn reusable working rules from explicit user corrections in the shared workspace.
---

# Self-improving workflow

The shared files live at `.agent-shared/` in the current workspace.

Before work, read:
- `.agent-shared/HARNESS.md`
- `.agent-shared/RULES.md`
- `.agent-shared/PROJECTS.md`
- The current project's own instructions and documentation.

When corrected:
1. Stop the rejected approach and apply the correction immediately.
2. If it is a one-time instruction, do not save it.
3. If it is project-specific, save it in that project's instructions only when asked.
4. If the user says it is general, should apply in future, or explicitly asks you to remember it, update `.agent-shared/RULES.md`.
5. Check for duplicates first; update an existing rule where possible.
6. Write a concise, actionable rule. Tell the user what changed.

This Skill is only a Markdown instruction. It does not require companion runtime scripts, a database, hooks, scoring, or background services. Never store secrets, credentials, customer/patient data, or private transcripts.
