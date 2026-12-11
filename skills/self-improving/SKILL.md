---
name: self-improving
description: >
  Apply user corrections immediately and help preserve reusable experience at the correct
  Global, Workspace, or Project scope, with user approval.
license: MIT
metadata:
  version: "2.0"
---

# Learning from user corrections

Use this guidance when the user corrects your approach, asks you to remember a preference,
or identifies a reusable lesson during work.

1. **Apply the correction now.** Stop the rejected approach and follow the user's correction
   for the current task.
2. **Identify its scope.**
   - One-time: current task only; do not save.
   - Project: the current project's instructions or documentation.
   - Workspace: the workspace-root `projects.md`.
   - Global: the user-selected shared `rules.md`.
3. **Check the destination.** Read the relevant file and update an existing rule rather than
   creating a duplicate.
4. **Propose the lesson.** Briefly explain what should be saved and where.
5. **Wait for approval.** Never turn a correction or inferred preference into permanent knowledge
   without the user's approval or explicit request to remember it.
6. **Save and reuse.** Write concise, actionable guidance to the approved destination and apply
   it on future relevant tasks.

Do not save secrets, credentials, private customer/patient data, or private transcripts.
Do not create extra agent-specific copies. The user's Markdown files remain the source of truth.
