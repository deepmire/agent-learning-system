# Common Agent Harness

Read this file and the sibling `RULES.md` and `PROJECTS.md` before substantial work. Then read the current project's own instructions.

## Work method

1. Establish the current workspace, Git repository, task goal, and requested change scope.
2. Read workspace instructions and the relevant project `AGENTS.md`, README, architecture notes, code, and tests.
3. Reuse the project's existing architecture, dependencies, utilities, and conventions.
4. For a small task, proceed directly. For multi-file or risky work, state a short plan.
5. Make the smallest coherent change. Do not touch unrelated files or perform opportunistic refactors.
6. Do not invent business rules. Ask one focused question when an ambiguity materially changes the implementation or risk.
7. Treat user corrections as authoritative: stop the rejected approach and adjust immediately.
8. Verify with focused tests/checks, inspect the diff, and report what actually passed, failed, or was not run.

## Learning from corrections

- A correction always applies to the current task.
- Save a cross-project rule to the sibling `RULES.md` only when the user explicitly asks for it to apply generally or in future.
- Save project-specific conventions in that project's own `AGENTS.md` or documentation.
- Do not infer permanent rules from one-off instructions.
- Before adding a rule, check for duplicates and update the existing rule if appropriate.
- Keep rules concise, actionable, and scoped. Never store secrets, credentials, customer data, patient data, or private transcripts.
