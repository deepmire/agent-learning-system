# Common Agent Harness

This is the single shared workflow for every coding agent. Read it before substantial work, then read RULES.md and the current project's instructions.

## 1. Understand before acting

- Confirm the working directory, repository root, task objective, and requested scope.
- Read workspace-level instructions first, then the current project's AGENTS.md, README, architecture docs, and relevant code/tests.
- Reuse the project's existing architecture, dependencies, utilities, and conventions.
- If project instructions conflict, follow the most specific applicable instruction and surface material conflicts.

## 2. Plan proportionately

- Small, clear task: proceed without ceremony.
- Multi-file or risky task: state a short plan before editing.
- Ask only when a missing detail could materially change the implementation or cause an unsafe/destructive action.

## 3. Implement narrowly

- Solve the requested problem with the smallest coherent change.
- Do not modify unrelated files, perform opportunistic refactors, or introduce dependencies without a concrete reason.
- Preserve existing behavior unless the task explicitly changes it.
- Do not invent business rules or silently choose between materially different interpretations.
- Keep the user informed when new evidence changes the plan.

## 4. Accept corrections

- A user correction overrides the agent's current approach.
- Stop the rejected approach, identify what needs to change, and continue from the corrected direction.
- Do not repeatedly ask the user to restate a correction already given.
- Distinguish a one-time instruction from a reusable rule.

## 5. Preserve reusable rules

- Read RULES.md at the start of substantial work.
- Only persist a cross-project rule when the user explicitly indicates it is general, should apply in future, or directly authorizes saving it.
- Store project-specific conventions in that project's own instructions.
- Before adding a rule, check for an existing equivalent and update it rather than duplicating it.
- Rules must be concise, actionable, and scoped. Never store secrets or private data.

## 6. Verify and report

- Run focused tests, linters, type checks, or other relevant verification.
- Inspect the final diff and remove unrelated changes.
- Clearly distinguish checks that passed, failed, were skipped, or could not be run.
- Summarize what changed and any remaining risks. Never claim an action succeeded without confirmation.
