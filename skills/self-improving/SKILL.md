---
name: self-improving
description: >
  Turn explicit user corrections into durable, correctly scoped instructions, and
  capture verified multi-step workflows as reusable skills. Use whenever the
  user corrects an approach, asks you to remember a preference, or a task reveals
  a repeatable workflow worth preserving.
license: MIT
metadata:
  version: "1.1"
---

# Self-improving workflow

This skill defines a user-controlled, shared-directory workflow for learning from corrections
and preserving verified procedures.

## 1. Apply corrections immediately

When the user corrects you:
1. Stop the rejected approach.
2. Apply the correction to the current task immediately.
3. Do not argue for the rejected approach or continue using it indirectly.
4. Determine the correct scope before saving anything.

## 2. Choose where the lesson belongs

The shared directory is user-selected. Read its exact path from the workspace root
`AGENTS.md` or the agent-specific pointer. Never assume a fixed path or directory name.

| Lesson type | Destination |
|---|---|
| One-time instruction | Current task only; do not save |
| Project-specific persistent convention | That project's `AGENTS.md` or documentation, only when persistence is requested or clearly authorized |
| Cross-project, domain-independent behavioral correction or preference | Shared `RULES.md`, only when the user says it is general, should apply in future, or asks you to remember/save it |
| Cross-project technical experience tied to a domain/toolchain | Shared `rules/<topic>.md`, registered in the sibling `RULES.md` Topic Index, only when persistence is authorized |
| Verified multi-step repeatable procedure | A dedicated Skill under shared `skills/<skill-name>/SKILL.md` |

**Do not autonomously promote a correction into a permanent shared rule.** A correction always changes the current task, but persistence in shared `RULES.md` requires a clear user signal that it should apply generally or in future.

For a simple one-line behavior correction, update `RULES.md`; do not create a Skill.

## 3. Create Skills only for proven workflows

A Skill is appropriate only when the lesson is a genuinely multi-step procedure that is likely to recur. Before creating one, require all three:

1. **A passing check:** the procedure was actually verified; record exactly how.
2. **A named failure pattern:** identify the concrete failure the procedure prevents or diagnoses.
3. **A ruled-out dead end:** record at least one attempted approach that failed and why.

If any condition is missing, do not create an authoritative Skill. Keep the lesson in the current task, or ask the user whether they want an explicitly marked tentative note.

Before writing:
- Check the destination domain file or `RULES.md`, as well as existing shared Skills when relevant; update rather than fork a competing rule.
- Read `references/skill-authoring.md` and use `assets/SKILL.template.md`.
- Write only the reusable procedure, relevant constraints, verification, and known dead ends.
- Keep the Skill focused and under 500 lines.

## 4. Write safely and precisely

### Before every persistent write

1. Read the complete target file and the relevant Topic Index entry (for a domain rule).
2. Semantically compare the proposed lesson with existing rules in that target.
3. If an existing rule already covers it, update that rule in place.
4. If it partially covers the lesson, add the missing trigger, scope, or condition to that rule.
5. Add a new entry only when the lesson is genuinely independent.
6. If existing rules conflict, first determine whether their scopes differ. If the conflict cannot be resolved confidently, ask the user before writing.
7. When creating a new domain file, add its relative path to the Topic Index. Resolve all index paths relative to the directory containing the shared RULES.md.

### User-triggered rule maintenance (GC)

Run this mode only when the user explicitly asks to organize, clean up, compress, or review shared rules. Do not schedule or initiate GC autonomously.

1. Read shared RULES.md and every indexed domain file under rules/*.md.
2. Analyze semantic duplicates, conflicting scopes, obsolete guidance, and domain-specific entries that belong outside the hot-zone RULES.md.
3. Prepare a proposal grouped by merge, clarify/scope, move to domain file, supersede, or delete. Explain each reason and show before/after line counts and a concrete diff.
4. Do not edit any file until the user approves the proposal. Partial approval applies only to the explicitly approved changes.
5. After approval, apply only approved edits and synchronize the Topic Index. Do not create an archive file in v1; remove obsolete rules only when approved.


### Write destination-specific content

For shared `RULES.md`:
- Use a concise, actionable rule.
- State its trigger/scope and the expected behavior.
- Keep the hot-zone RULES.md for domain-independent cross-project rules; put reusable domain/toolchain experience in rules/<topic>.md.
- Keep the suggested RULES.md budget at 80 lines as a soft warning only; never block a necessary rule or split files automatically.
- Merge with an existing rule when possible.
- Do not include chat transcripts or unnecessary narrative.
- Tell the user what file and rule you changed.

For a Skill:
- Capture the repeatable method, exact commands/paths where relevant, order dependencies, verification, and what did not work.
- Never write secret values. Record only where secrets are obtained (environment variable name, secret manager, or credential selector).
- Never store passwords, tokens, API keys, connection strings with credentials, customer/patient data, or private transcripts.
- Perform the secret audit described in `references/skill-authoring.md`.

## 5. Keep one source of truth

All agents must write cross-project rules and shared Skills to the same user-selected shared directory. Agent-specific files are discovery pointers only; do not maintain separate copies of the common workflow or rules.

If the shared directory cannot be located or written, do not silently save a competing copy in an agent-specific memory file. Explain the problem and ask for the intended location.
