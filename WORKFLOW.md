# Common Agent Workflow

Read this file and the sibling `RULES.md` before substantial work. Then read the current
workspace and project instructions. RULES.md is the shared hot zone; its Topic Index routes to
domain rules stored beside it in the shared directory.

## Work method

1. Establish the current workspace, Git repository, task goal, and requested change scope.
2. Read workspace instructions, including the workspace-level `PROJECTS.md` when present, and
   the relevant project's `AGENTS.md`, README, architecture notes, code, and tests.
3. Reuse the project's existing architecture, dependencies, utilities, and conventions.
4. For a small task, proceed directly. For multi-file or risky work, state a short plan.
5. Make the smallest coherent change. Do not touch unrelated files or perform opportunistic refactors.
6. Do not invent business rules. Ask one focused question when an ambiguity materially changes the implementation or risk.
7. Treat user corrections as authoritative: stop the rejected approach and adjust immediately.
8. Verify with focused tests/checks, inspect the diff, and report what actually passed, failed, or was not run.

## Shared rule loading

1. At task start, read the shared sibling RULES.md.
2. Identify the technical domains materially involved in the current task.
3. Read only the matching files declared in RULES.md under ## Topic Index.
4. Resolve every rules/<topic>.md path relative to the directory containing the shared RULES.md, never relative to the workspace or current working directory.
5. Do not read unrelated domain files. If the index does not cover the task, do not enumerate the entire rules/ directory.

The shared directory is the single source of truth. Domain rules are cross-project experience,
not project-local instructions. Do not create agent-specific copies or links of the rules/
directory.

## Instruction scope and conflict handling

- Follow system, platform, and safety constraints first.
- A clear instruction in the user's current task overrides a standing convention unless a higher-priority constraint prevents it.
- Apply the most specific relevant instruction to the current scope: project-specific requirements for that project, workspace requirements for that workspace, and ALS rules as cross-project defaults.
- A local exception does not require changing the shared ALS rule.
- If applicable instructions at the same scope genuinely conflict, or the intended behavior cannot be reconciled safely, ask the user before making a consequential choice.
- Never modify or delete user-owned instruction files to resolve a conflict.
- Never promote a project-specific exception into shared `RULES.md` without explicit user authorization.

## Learning from corrections

- A correction always applies to the current task.
- Save a cross-project rule only when the user explicitly asks for it to apply generally or in future.
- Route project-specific conventions to that project's own AGENTS.md or documentation.
- Route cross-project, domain-specific technical experience to the matching shared rules/<topic>.md file; create a focused file when it is independently useful and register it in RULES.md's Topic Index.
- Route cross-project, domain-independent behavioral principles to shared RULES.md.
- Before writing, read the destination and semantically compare existing rules. Update an existing rule when it covers the lesson, add missing conditions when it partially covers it, and add a new entry only when it is genuinely distinct. If scope or conflict cannot be resolved, ask the user.
- Do not infer permanent rules from one-off instructions.
- Before adding a rule, check for duplicates and update the existing rule if appropriate.
- Keep rules concise, actionable, and scoped. Never store secrets, credentials, customer data,
  patient data, or private transcripts.

After adding a rule to RULES.md, if the file exceeds the suggested 80-line soft budget, mention that the user may want to review its organization. Do not split files automatically.

## Workflow is not the agent harness

This file describes the work procedure and behavioral conventions. It is not an agent runtime
harness: it does not implement the agent loop, tool execution, context management, state
management, permissions, or orchestration. Those remain the responsibility of each agent's
actual harness/runtime.
