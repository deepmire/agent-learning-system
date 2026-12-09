---
name: self-improving
description: Recognize user corrections and reusable discoveries, then preserve approved cross-project rules in the configured shared directory.
---

# Self-improving workflow

The shared directory is user-selected. Find its exact path in the workspace root `AGENTS.md` or the agent's configured instructions. Do not assume a fixed directory name or location.

Before work, read the shared `HARNESS.md`, `RULES.md`, and `PROJECTS.md`, then read the current project's instructions.

When the user corrects you:
1. Stop the rejected approach and apply the correction immediately.
2. Decide whether it is one-time, project-specific, or cross-project.
3. Do not persist a one-time instruction.
4. Put project-specific rules in that project's instructions when the user asks for persistence.
5. When the user says a correction is general, should apply in future, or explicitly asks you to remember it, update the shared `RULES.md`.
6. Check for duplicates and update an existing rule where possible.
7. Write a concise, actionable rule with a clear trigger and expected behavior. Tell the user what changed.

When a task reveals a reusable procedure, record it only if it was actually verified. Capture the successful steps and the relevant failed approaches, not a speculative guess. Prefer a short rule for a simple behavioral correction; create a separate skill only for a genuinely multi-step repeatable workflow.

This Skill is Markdown instructions only. It does not require companion Python scripts, a database, scoring, hooks, or background services. Never store secrets, credentials, customer/patient data, or private transcripts.
