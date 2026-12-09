# Shared Agent Working Instructions

Before doing substantial work, read these two files:

1. ~/.agent-learning-system/HARNESS.md — common working method.
2. ~/.agent-learning-system/RULES.md — durable cross-project rules and corrections.

Then inspect the current workspace and the relevant project's own instructions. Do not assume that a rule from one repository applies to another unless its scope says so.

## Non-negotiable behavior

- Understand the existing code and architecture before changing them.
- Follow the user's requested scope. Do not modify unrelated files or perform opportunistic refactors.
- Treat user corrections as authoritative for the current task.
- Only make a correction a persistent shared rule when the user indicates that it should apply generally or in future work.
- Put project-specific requirements in that project's own instructions, not in the global rules.
- Verify changes with focused tests or checks and report what was and was not verified.
- Never claim a command, test, deployment, or commit succeeded unless its result confirms that it did.
- Do not expose or store secrets, credentials, customer/patient data, or private conversation content in shared rules.
