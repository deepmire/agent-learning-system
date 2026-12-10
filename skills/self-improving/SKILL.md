---
name: self-improving
description: >
  Turn explicit user corrections into durable, correctly scoped instructions, and
  capture verified multi-step workflows as reusable skills. Use whenever the
  user corrects an approach, asks you to remember a preference, or a task succeeds
  only after multiple failed attempts or reveals a non-obvious, verified, reusable
  workflow worth preserving.
license: MIT
metadata:
  version: "1.2"
---

# Self-improving workflow

This skill defines a user-controlled, shared-directory workflow for learning from corrections
and preserving verified procedures.

## 1. Recognize proven golden paths

Beyond explicit user corrections, proactively recognize a potential **golden path** when:
- A complex task succeeds only after multiple failed attempts and the final approach is verified.
- The task reveals a non-obvious procedure, constraint, or sequence that is likely to be reusable.

Do not propose saving every ordinary trial-and-error sequence. The path must have succeeded, have a clear reusable value, and be meaningfully non-obvious. If it has not been verified or is unlikely to recur, do not propose it as a reusable Skill.

When a proven golden path is identified, briefly explain what was learned and proactively ask the user whether it should be preserved as a shared rule or Skill. This is a proposal only: **never persist it automatically**. Wait for the user's explicit authorization, then apply the scope and destination rules below. This approval requirement applies even when the Agent discovered the path independently rather than through a user correction.

## 2. Apply corrections immediately

When the user corrects you:
1. Stop the rejected approach.
2. Apply the correction to the current task immediately.
3. Do not argue for the rejected approach or continue using it indirectly.
4. Determine the correct scope before saving anything.

## 3. Choose where the lesson belongs

The shared directory is user-selected. Read its exact path from the workspace root
`AGENTS.md` or the agent-specific pointer. Never assume a fixed path or directory name.

| Lesson type | Destination |
|---|---|
| One-time instruction | Current task only; do not save |
| Project-specific persistent convention | That project's `AGENTS.md` or documentation, only when persistence is requested or clearly authorized |
| Cross-project, domain-independent behavioral correction or preference | Shared `RULES.md`, only when the user says it is general, should apply in future, or asks you to remember/save it |
| Cross-project technical experience tied to a domain/toolchain | Shared `rules/<topic>.md`, registered in the sibling `RULES.md` Topic Index, only when persistence is authorized |
| Verified multi-step repeatable procedure | A dedicated Skill under shared `skills/<skill-name>/SKILL.md` |

**Do not autonomously promote a correction or discovered golden path into a permanent shared rule or Skill.** A correction always changes the current task, but persistence requires a clear user signal or explicit approval of the proposed golden path.

For a simple one-line behavior correction, update `RULES.md`; do not create a Skill.

## 4. Create Skills only for proven workflows

A Skill is appropriate only when the lesson is a genuinely multi-step procedure that is likely to recur. Before creating one, require all three:

1. **A passing check:** the procedure was actually verified; record exactly how.
2. **A named failure pattern:** identify the concrete failure the procedure prevents or diagnoses.
3. **A ruled-out dead end:** record at least one attempted approach that failed and why.

If any condition is missing, do not create an authoritative Skill. Keep the lesson in the current task, or ask the user whether they want an explicitly marked tentative note.

Before writing:
- Check the destination domain file or `RULES.md`, as well as existing shared Skills; compare both sides and update the existing source of truth rather than creating competing content.
- If an existing Skill already documents the complete reusable procedure, update that Skill rather than duplicating the procedure in a domain rule. Keep only genuinely necessary domain constraints or a concise reference in the domain rule.
- If a domain rule contains constraints needed by a Skill, retain or reference those constraints in the Skill as appropriate; do not duplicate the full procedure across both.
- Read `references/skill-authoring.md` and use `assets/SKILL.template.md`.
- Write only the reusable procedure, relevant constraints, verification, and known dead ends.
- Keep the Skill focused and under 500 lines.

## 5. Write safely and precisely

### Before every persistent write

1. Read the complete target file and inspect both shared rule files and existing shared Skills relevant to the proposed lesson.
2. Semantically compare the proposed content across both destinations: shared `RULES.md`, the relevant `rules/<topic>.md`, and relevant `skills/*/SKILL.md` files.
3. If an existing rule or Skill already covers the lesson, update that source in place rather than creating a duplicate.
4. If coverage is partial, add only the missing trigger, scope, constraint, or procedural step to the appropriate source.
5. When a Skill already covers a complete workflow, prefer keeping the procedure in that Skill; put only independent domain constraints or a concise pointer in the domain rule.
6. When a domain rule contains important technical constraints that a Skill relies on, preserve those constraints in the rule and reference the rule from the Skill where useful. Do not copy the entire procedure into the rule.
7. Add a new rule or Skill only when the content is genuinely independent and has a clear source of truth.
8. If existing rules or Skills conflict, first determine whether their scopes differ. If the conflict cannot be resolved confidently, ask the user before writing.
9. When creating a new domain file, add its relative path to the Topic Index. Resolve all index paths relative to the directory containing the shared RULES.md.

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

## 6. Keep one source of truth

All agents must write cross-project rules and shared Skills to the same user-selected shared directory. Agent-specific files are discovery pointers only; do not maintain separate copies of the common workflow or rules.

If the shared directory cannot be located or written, do not silently save a competing copy in an agent-specific memory file. Explain the problem and ask for the intended location.
