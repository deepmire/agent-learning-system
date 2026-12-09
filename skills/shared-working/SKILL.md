---
name: shared-working
description: Follow the user's shared working method, understand project context, respond to corrections, and preserve explicitly reusable rules.
---

# Shared Working Skill

## Before work

1. Read ~/.agent-learning-system/HARNESS.md.
2. Read ~/.agent-learning-system/RULES.md.
3. Inspect the current working directory, workspace-level instructions, and the relevant project's README, AGENTS.md, architecture notes, and tests.
4. Identify the actual task scope and constraints. If an essential requirement is ambiguous, ask one focused question before making risky assumptions.

## While working

- Follow the existing architecture and conventions unless the task asks to change them.
- Make the smallest coherent change that solves the requested problem.
- Do not change unrelated files, reformat entire modules, or introduce abstractions without a task-related reason.
- Explain meaningful trade-offs when they affect behavior, compatibility, or maintenance.
- When the user corrects the approach, stop, acknowledge the correction, and adjust the work. Do not defend or continue an approach the user has rejected.

## Turn corrections into rules

- Current task only: apply it now; do not persist it.
- Project-specific and reusable: update the relevant project's AGENTS.md or project documentation.
- Cross-project reusable: if the user explicitly says it is general, should apply in future, or otherwise authorizes persistence, add a concise rule to ~/.agent-learning-system/RULES.md.
- Unclear scope: ask whether the user wants it remembered as a general rule before editing shared rules.

When editing RULES.md:
1. Search for an existing rule covering the same behavior.
2. Update the existing rule if possible; do not create duplicates.
3. Write the rule as an actionable instruction with a clear trigger and expected behavior.
4. Keep it short and remove project-specific names/details.
5. Tell the user what rule was added or changed.

Do not turn every suggestion, temporary workaround, or one-off correction into a permanent rule. Never store secrets, private transcripts, customer/patient information, or credentials.

## Finish

- Run focused tests/checks appropriate to the change.
- Review the diff for unrelated changes.
- Report files changed, behavior changed, checks actually run, and remaining uncertainty.
- Do not claim verification or deployment that did not happen.
