# ALS Repository Instructions

ALS is a lightweight, cross-agent Markdown knowledge system. Keep the implementation minimal,
vendor-neutral, and Soft Mode by default.

Architecture:
- The self-improving Skill is the single learning entry point.
- The configured global ALS home stores Global knowledge under rules/global.md and the
  canonical Skill under skills/self-improving/.
- Each workspace stores Workspace knowledge at .als/workspace/knowledge.md.
- Each project stores Project knowledge at .als/projects/knowledge.md.
- Agent discovery directories contain links to the canonical Skill, not duplicated knowledge.

Do not add hooks, forced injection, gates, databases, background services, or a standalone
runtime unless the user explicitly approves a separate future design.

Preserve user-owned files. Install only missing knowledge files and leave existing Skill
directories untouched. Verify behavior with the test suite.
