---
name: self-improving
description: >
  Learn from user corrections and reusable work experience across AI agents.
  Use when the user corrects an approach, asks you to remember something, a
  failure reveals a reusable lesson, or a verified successful workflow may be
  worth preserving.
license: MIT
metadata:
  version: "2.0"
---

# Self-improving workflow

The goal is to help every compatible agent inherit the same user-approved experience.
Apply corrections now; preserve reusable lessons through a user-controlled candidate process.

## 1. Learn during the task

When corrected:
1. Stop the rejected approach.
2. Apply the correction to the current task immediately.
3. Re-evaluate the task using the corrected understanding.
4. Consider whether the correction expresses a durable preference, reusable rule, or project fact.

Also consider proposing a lesson when a failure recurs or a non-obvious successful method has been verified. Do not turn ordinary trial and error into permanent knowledge.

## 2. Decide whether a candidate is worthwhile

Propose a candidate only for:
- A reusable user correction or working preference.
- A recurring failure and its proven prevention.
- A verified, reusable solution or workflow.
- A durable agreement or an explicit request to remember something.

Do not propose:
- One-off task instructions.
- Unverified guesses or accidental success.
- Temporary troubleshooting details with no expected reuse.
- Knowledge already covered by an existing rule.
- Secrets, credentials, private conversations, or identifiable patient/customer data.

Before proposing, check the relevant existing knowledge to avoid duplicates. Update an existing source when the lesson belongs there; do not create parallel copies.

## 3. Choose the narrowest correct scope

| Knowledge | Destination |
|---|---|
| User preferences and cross-workspace working habits | Global `PROFILE.md` or Global rules |
| Cross-workspace technical experience | Global `rules/` |
| Current workspace conventions and shared technical facts | Workspace `.ALS/` |
| Project architecture, business rules, and project-specific procedures | Project-native `AGENTS.md`, README, docs, tests, or native Skills |

Project knowledge stays in the project. Do not create a Project `.ALS/` directory or copy project facts into Global/Workspace stores.

A Project candidate is kept in the current Workspace `.ALS/candidates/` until the user approves it. If there is no Workspace Store, ask where the candidate should be kept; do not silently put project knowledge in Global.

When proposing promotion to a broader scope, explain why it applies beyond the current scope. Upward promotion requires user approval, reusable evidence, and removal of project-specific or sensitive details.

## 4. Create a pending candidate

A candidate is a proposal, not approved knowledge.

1. Explain the reusable lesson briefly, including its evidence and intended scope.
2. State the exact destination and the proposed change.
3. Create a concise pending candidate in the appropriate Store's `candidates/` directory, using a stable, human-readable unique filename. A pending candidate is a proposal, not approved knowledge.
4. Include the lesson, reason/evidence, target scope, intended destination, current status, and updated date. Do not impose a large metadata schema.
5. Tell the user what the candidate proposes and ask whether to approve or reject it. If no suitable Store is available, present the candidate inline instead of writing it elsewhere.

Never approve your own candidate. A user's general correction does not automatically authorize writing it to a permanent file unless the user explicitly asks you to save it or approves the proposed candidate and destination.

## 5. Promote only after user approval

When the user approves:
1. Confirm that the approval matches the proposed lesson, scope, and destination.
2. Mark the candidate `approved` before attempting promotion.
3. For a Project destination, require explicit authorization to modify the named project file; candidate approval alone is not permission to edit unrelated project files.
4. Re-read the destination and check for duplicates or conflicts.
5. Write the approved knowledge to the correct source of truth.
6. Append a concise entry to that Store's `CHANGELOG.md`.
7. Only after the write and change record succeed, mark the candidate `promoted`.

If the write fails, leave the candidate `approved` but not `promoted` and report the failure. Never claim that knowledge was saved when it was not.

If the user rejects a candidate, retain it as rejected with the reason when practical; do not repeatedly propose the same lesson. To revise a rejected or already approved proposal, create a new candidate that references the earlier one.

## 6. Keep knowledge useful and safe

- Prefer updating an existing rule or document over creating duplicates.
- Give each new ALS-managed knowledge file a stable human-readable identity, scope, lifecycle status, source/evidence, and updated date. The protocol does not mandate specific field names or YAML.
- Keep Global, Workspace, and Project knowledge separate.
- Do not store passwords, tokens, API keys, credential-bearing connection strings, private transcripts, or identifiable patient/customer data.
- Ask the user when scope, sensitivity, or instruction conflicts are unclear.
- Distinguish:
  - **Saved:** the knowledge was written to its durable destination.
  - **Retrieved:** the agent actually read it.
  - **Applied:** the agent used it in the task.
  - **Verified:** evidence confirms the expected result.
- A pointer is not proof of retrieval. A file's existence is not proof of application. One successful task is not proof that a general rule is verified.

## 7. Report the result

Tell the user whether the lesson was:
- Applied only to the current task.
- Proposed as a pending candidate.
- Approved but not yet written.
- Promoted to a named durable file.
- Rejected.

Name the file when a persistent write actually occurred. Never imply that a proposal has already become long-term knowledge.
