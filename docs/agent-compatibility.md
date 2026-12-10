# Agent compatibility

ALS integrates through each agent's native instruction-discovery mechanism and, where supported,
its Agent Skills discovery directory. It does not install Hooks, change agent settings, or replace
an agent's runtime.

## Supported adapters

| Agent / surface | Global instructions | Workspace instructions | Skill discovery |
|---|---|---|---|
| Codex | `~/.codex/AGENTS.md` | Workspace `AGENTS.md` | `~/.codex/skills` |
| OpenCode | `~/.config/opencode/AGENTS.md` | Workspace `AGENTS.md` | `~/.config/opencode/skills` |
| Pi | `~/.pi/agent/AGENTS.md` | Workspace `AGENTS.md` | `~/.pi/agent/skills` |
| Cursor | Local ALS plugin under `~/.cursor/plugins/local/` | `.cursor/rules/shared-agent.mdc` | `~/.cursor/skills` |
| Grok Build | `~/.grok/AGENTS.md` | `AGENTS.md` and `.grok/rules/` | Existing portable skill link where supported |
| Claude Code | `~/.claude/CLAUDE.md` | `CLAUDE.md` | `~/.claude/skills`, workspace `.claude/skills` |
| Gemini CLI | `~/.gemini/GEMINI.md` | `GEMINI.md` | `~/.gemini/skills`, workspace `.gemini/skills` |
| Google Antigravity | Shared `~/.gemini/GEMINI.md` | `AGENTS.md` / `GEMINI.md` | `~/.gemini/config/skills`, workspace `.agents/skills` |
| GitHub Copilot | Personal instructions are managed by the client UI; no global file is written | Workspace `AGENTS.md` plus a short `.github/copilot-instructions.md` pointer | Workspace `.github/skills` and portable `.agents/skills` |
| Windsurf Cascade (legacy) | `~/.codeium/windsurf/memories/global_rules.md` | `.windsurf/rules/als-shared.md` | No separate link is installed |

The table describes file locations created by the installer, not a guarantee that every client,
version, mode, or launch method loads them. Verify active context using each product's own
diagnostics or customization UI.

## Important compatibility notes

### Claude Code

Claude Code reads `CLAUDE.md` instructions and supports Agent Skills. ALS creates a global
`~/.claude/CLAUDE.md` pointer and a workspace-root `CLAUDE.md` pointer. The workspace pointer
delegates to the workspace-root `AGENTS.md`, where the single workspace ALS pointer lives;
this avoids duplicating the full shared instructions across native entry files. Existing
unmarked files are preserved and skipped rather than appended to, because ALS cannot safely
assume ownership of their content.

Official docs: [Claude Code memory and instruction files](https://code.claude.com/docs/en/memory)
and [Agent Skills](https://code.claude.com/docs/en/skills).

### Gemini CLI

Gemini CLI uses `GEMINI.md` by default and supports configurable context filenames. ALS creates
the default global and workspace filenames. The workspace `GEMINI.md` delegates to the
workspace-root `AGENTS.md` to avoid duplicating the shared instructions. ALS also links the
Skill into the documented user and workspace discovery directories.

Official docs: [GEMINI.md context files](https://geminicli.com/docs/cli/gemini-md/)
and [Agent Skills](https://geminicli.com/docs/cli/skills/).

### Google Antigravity

Antigravity supports `GEMINI.md` and `AGENTS.md` rules as well as Agent Skills. Its global
Skill directory is `~/.gemini/config/skills`; its workspace Skill directory is
`.agents/skills`. ALS shares the Gemini global context pointer rather than creating a second
copy of the same global instructions.

Official docs: [Rules](https://antigravity.google/docs/rules/)
and [Agent Skills](https://antigravity.google/docs/skills/).

### GitHub Copilot

Copilot supports workspace `AGENTS.md` in supported agent experiences and repository-wide
`.github/copilot-instructions.md`. ALS writes a short managed pointer in the latter that
directs Copilot to the workspace `AGENTS.md`; it does not duplicate the full shared workflow.
Copilot personal instructions are configured by the relevant client and are not written to an
undocumented global file path by this installer. The Skill link is created in workspace
`.github/skills` and the portable `.agents/skills` directory.

Official docs: [VS Code custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions)
and [Copilot Agent Skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills).

### Windsurf

The adapter currently targets the legacy Cascade file-based rules locations
(`global_rules.md` and `.windsurf/rules/`). The workspace rule delegates to the workspace-root
`AGENTS.md` to avoid duplicating its full instructions. Windsurf's product and agent surfaces
have been changing; this is best-effort backward compatibility, not a claim that the adapter
applies to every current Windsurf/Devin Desktop release. If the current client no longer reads
these paths, leave the files untouched and use its supported customization UI or request a
dedicated, version-verified adapter.

## Preservation and verification

- Missing files are created.
- Files with valid ALS markers are updated only inside the marked region and backed up first.
- Existing unmarked files and symlinks are left untouched.
- Skill paths are linked only when the destination does not already exist.
- Re-running the installer is idempotent for ALS-managed files and links.
- A created pointer proves only that the file exists; it does not prove that an agent loaded it.

For a new adapter, verify the vendor's current official documentation, add focused tests for
creation, idempotency, conflict preservation, and dry-run behavior, and document any UI-only
steps separately.
