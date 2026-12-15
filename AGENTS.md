# ALS Repository Instructions

ALS is a lightweight, cross-agent Markdown knowledge system. Keep the implementation minimal,
vendor-neutral, and Soft Mode by default.

Architecture:
- The self-improving Skill is the single learning entry point.
- The configured global ALS home stores Global knowledge under rules/global.md.
- Each workspace stores Workspace knowledge at .als/workspace/knowledge.md.
- Each workspace stores Project knowledge centrally under
  .als/projects/<project-relative-path>/knowledge.md; individual projects do not contain
  .als directories.
- The workspace Skill is installed once at .agents/skills/self-improving/; no user-level
  Skill copies or symbolic links are created.

Do not add hooks, forced injection, gates, databases, background services, or a standalone
runtime unless the user explicitly approves a separate future design.

Preserve user-owned files. Install only missing knowledge files and leave existing Skill
directories untouched. Verify behavior with the test suite.
