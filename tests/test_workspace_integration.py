import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALL_SCRIPT = ROOT / "install.sh"
WORKSPACE_SCRIPT = ROOT / "scripts" / "integrate_workspace.py"
GLOBALS_SCRIPT = ROOT / "scripts" / "integrate_agent_globals.py"


def run(script, *args, env=None):
    command = ["bash", str(script)] if str(script).endswith(".sh") else [sys.executable, str(script)]
    return subprocess.run(command + list(map(str, args)), text=True, capture_output=True, env=env)


class WorkspaceIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.workspace = self.base / "workspace"
        self.shared = self.base / "user chosen rules directory"
        self.workspace.mkdir()
        self.shared.mkdir()

    def run_workspace(self, *extra):
        return run(WORKSPACE_SCRIPT, "--workspace", self.workspace,
                   "--shared-dir", self.shared, *extra)

    def test_workspace_pointers_separate_shared_and_local_context(self):
        agents = self.workspace / "AGENTS.md"
        agents.write_text("# My workspace rules\n\nKeep this text.\n", encoding="utf-8")
        result = self.run_workspace()
        self.assertEqual(result.returncode, 0, result.stderr)
        content = agents.read_text(encoding="utf-8")
        self.assertIn("Keep this text.", content)
        self.assertIn(str(self.shared / "WORKFLOW.md"), content)
        self.assertIn(str(self.shared / "RULES.md"), content)
        self.assertIn("Topic Index", content)
        self.assertIn("relative to the directory containing the", content)
        self.assertIn("`PROJECTS.md` in this workspace root", content)
        self.assertNotIn(str(self.shared / "PROJECTS.md"), content)
        cursor = self.workspace / ".cursor/rules/shared-agent.mdc"
        grok = self.workspace / ".grok/rules/shared-agent.md"
        self.assertIn("alwaysApply: true", cursor.read_text(encoding="utf-8"))
        self.assertIn(str(self.shared / "RULES.md"), cursor.read_text(encoding="utf-8"))
        self.assertNotIn(str(self.shared / "PROJECTS.md"), cursor.read_text(encoding="utf-8"))
        self.assertIn("PROJECTS.md` in this workspace root", grok.read_text(encoding="utf-8"))

    def test_is_idempotent(self):
        self.assertEqual(self.run_workspace().returncode, 0)
        paths = [
            self.workspace / "AGENTS.md",
            self.workspace / ".cursor/rules/shared-agent.mdc",
            self.workspace / ".grok/rules/shared-agent.md",
        ]
        first = [path.read_text(encoding="utf-8") for path in paths]
        self.assertEqual(self.run_workspace().returncode, 0)
        second = [path.read_text(encoding="utf-8") for path in paths]
        self.assertEqual(first, second)

    def test_unmanaged_agent_specific_files_are_not_overwritten(self):
        cursor = self.workspace / ".cursor/rules/shared-agent.mdc"
        cursor.parent.mkdir(parents=True)
        cursor.write_text("user-owned cursor rule\n", encoding="utf-8")
        result = self.run_workspace()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(cursor.read_text(encoding="utf-8"), "user-owned cursor rule\n")

    def test_existing_workspace_agents_content_is_preserved_around_managed_section(self):
        agents = self.workspace / "AGENTS.md"
        original = "# User-owned workspace instructions\n\nDo not change these rules.\n"
        agents.write_text(original, encoding="utf-8")
        result = self.run_workspace()
        self.assertEqual(result.returncode, 0, result.stderr)
        updated = agents.read_text(encoding="utf-8")
        self.assertTrue(updated.startswith(original))
        self.assertEqual(updated.count("<!-- SHARED-AGENT-WORKING:BEGIN -->"), 1)
        self.assertEqual(updated.count("<!-- SHARED-AGENT-WORKING:END -->"), 1)
        self.assertIn("most specific applicable local instruction", updated)

    def test_existing_grok_workspace_rule_is_skipped_without_modification(self):
        grok = self.workspace / ".grok/rules/shared-agent.md"
        grok.parent.mkdir(parents=True)
        original = "# User-owned Grok rules\nKeep this unchanged.\n"
        grok.write_text(original, encoding="utf-8")
        result = self.run_workspace()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(grok.read_text(encoding="utf-8"), original)
        self.assertIn("SKIPPED existing user file", result.stdout)

    def test_invalid_root_markers_refuse_to_edit(self):
        agents = self.workspace / "AGENTS.md"
        original = "<!-- SHARED-AGENT-WORKING:BEGIN -->\n"
        agents.write_text(original, encoding="utf-8")
        result = self.run_workspace()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(agents.read_text(encoding="utf-8"), original)

    def test_dry_run_does_not_write(self):
        result = self.run_workspace("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.workspace / "AGENTS.md").exists())


class GlobalIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.shared = self.base / "arbitrary" / "named" / "rules"
        self.home.mkdir()
        self.shared.mkdir(parents=True)

    def run_globals(self, *extra):
        return run(GLOBALS_SCRIPT, "--home", self.home,
                   "--shared-dir", self.shared, *extra)

    def test_creates_global_pointers_without_workspace_map_dependency(self):
        result = self.run_globals()
        self.assertEqual(result.returncode, 0, result.stderr)
        targets = [
            self.home / ".codex/AGENTS.md",
            self.home / ".config/opencode/AGENTS.md",
            self.home / ".pi/agent/AGENTS.md",
            self.home / ".grok/AGENTS.md",
        ]
        for target in targets:
            content = target.read_text(encoding="utf-8")
            self.assertIn(str(self.shared / "WORKFLOW.md"), content)
            self.assertIn(str(self.shared / "RULES.md"), content)
            self.assertIn("Topic Index", content)
            self.assertIn("relative to the shared RULES.md directory", content)
            self.assertNotIn("PROJECTS.md", content)
        manifest = self.home / ".cursor/plugins/local/shared-agent-working/.cursor-plugin/plugin.json"
        rule = self.home / ".cursor/plugins/local/shared-agent-working/rules/shared-agent.mdc"
        manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(manifest_data["name"], "shared-agent-working")
        self.assertEqual(manifest_data["rules"], ["rules/*.mdc"])
        rule_content = rule.read_text(encoding="utf-8")
        self.assertIn("alwaysApply: true", rule_content)
        self.assertIn(str(self.shared / "WORKFLOW.md"), rule_content)
        self.assertNotIn("PROJECTS.md", rule_content)

    def test_global_integration_is_idempotent(self):
        self.assertEqual(self.run_globals().returncode, 0)
        targets = [
            self.home / ".codex/AGENTS.md",
            self.home / ".config/opencode/AGENTS.md",
            self.home / ".pi/agent/AGENTS.md",
            self.home / ".grok/AGENTS.md",
            self.home / ".cursor/plugins/local/shared-agent-working/rules/shared-agent.mdc",
        ]
        first = [p.read_text(encoding="utf-8") for p in targets]
        self.assertEqual(self.run_globals().returncode, 0)
        second = [p.read_text(encoding="utf-8") for p in targets]
        self.assertEqual(first, second)

    def test_existing_global_instructions_are_preserved_outside_managed_markers(self):
        target = self.home / ".codex/AGENTS.md"
        target.parent.mkdir(parents=True)
        original = "# Existing global rules\nKeep me exactly.\n"
        target.write_text(original, encoding="utf-8")
        result = self.run_globals()
        self.assertEqual(result.returncode, 0, result.stderr)
        content = target.read_text(encoding="utf-8")
        self.assertTrue(content.startswith(original))
        self.assertEqual(content.count("<!-- SHARED-AGENT-GLOBAL:BEGIN -->"), 1)
        self.assertEqual(content.count("<!-- SHARED-AGENT-GLOBAL:END -->"), 1)

    def test_invalid_global_markers_refuse_to_edit(self):
        target = self.home / ".codex/AGENTS.md"
        target.parent.mkdir(parents=True)
        original = "<!-- SHARED-AGENT-GLOBAL:BEGIN -->\n"
        target.write_text(original, encoding="utf-8")
        result = self.run_globals()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(target.read_text(encoding="utf-8"), original)

    def test_existing_global_instructions_are_preserved(self):
        target = self.home / ".codex/AGENTS.md"
        target.parent.mkdir(parents=True)
        target.write_text("# Existing global rules\nKeep me.\n", encoding="utf-8")
        result = self.run_globals()
        self.assertEqual(result.returncode, 0, result.stderr)
        content = target.read_text(encoding="utf-8")
        self.assertIn("Keep me.", content)
        self.assertIn(str(self.shared / "RULES.md"), content)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.workspace = self.base / "workspace"
        self.shared = self.base / "custom" / "named" / "shared"
        self.home.mkdir()
        self.workspace.mkdir()
        self.shared.mkdir(parents=True)

    def run_install(self):
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        return subprocess.run(
            ["bash", str(INSTALL_SCRIPT), "--shared-dir", str(self.shared),
             "--workspace", str(self.workspace)],
            text=True, capture_output=True, env=env,
        )

    def test_installs_shared_files_and_workspace_only_project_map(self):
        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue((self.shared / "WORKFLOW.md").is_file())
        self.assertTrue((self.shared / "RULES.md").is_file())
        self.assertTrue((self.shared / "rules").is_dir())
        self.assertFalse((self.shared / "PROJECTS.md").exists())
        self.assertTrue((self.workspace / "PROJECTS.md").is_file())
        self.assertIn("this workspace only", (self.workspace / "PROJECTS.md").read_text(encoding="utf-8"))
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())
        self.assertTrue((self.home / ".gemini/GEMINI.md").is_file())
        self.assertTrue((self.workspace / "CLAUDE.md").is_file())
        self.assertTrue((self.workspace / "GEMINI.md").is_file())
        self.assertTrue((self.workspace / ".github/copilot-instructions.md").is_file())
        self.assertTrue((self.workspace / ".agents/skills/self-improving").is_symlink())

    def test_migrates_legacy_files_without_losing_workspace_map(self):
        legacy_workflow = self.shared / "HARNESS.md"
        legacy_workflow.write_text("# My customized workflow\\n", encoding="utf-8")
        legacy_map = self.shared / "PROJECTS.md"
        legacy_map.write_text("# My real project map\\n", encoding="utf-8")
        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual((self.shared / "WORKFLOW.md").read_text(encoding="utf-8"),
                         "# My customized workflow\\n")
        self.assertFalse(legacy_workflow.exists())
        self.assertEqual((self.workspace / "PROJECTS.md").read_text(encoding="utf-8"),
                         "# My real project map\\n")
        self.assertFalse(legacy_map.exists())

    def test_reinstall_preserves_user_owned_shared_and_workspace_files(self):
        workflow = self.shared / "WORKFLOW.md"
        workflow.write_text("# User workflow\n", encoding="utf-8")
        rules_file = self.shared / "RULES.md"
        rules_file.write_text("# Custom rules and Topic Index\n\n## Topic Index\n- `rules/python.md`: Custom.\n", encoding="utf-8")
        domain_dir = self.shared / "rules"
        domain_dir.mkdir()
        domain_file = domain_dir / "python.md"
        domain_file.write_text("# Custom Python rules\n\n- Preserve this rule.\n", encoding="utf-8")
        project_map = self.workspace / "PROJECTS.md"
        project_map.write_text("# My actual workspace map\n", encoding="utf-8")
        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(workflow.read_text(encoding="utf-8"), "# User workflow\n")
        self.assertEqual(rules_file.read_text(encoding="utf-8"), "# Custom rules and Topic Index\n\n## Topic Index\n- `rules/python.md`: Custom.\n")
        self.assertEqual(domain_file.read_text(encoding="utf-8"), "# Custom Python rules\n\n- Preserve this rule.\n")
        self.assertEqual(project_map.read_text(encoding="utf-8"), "# My actual workspace map\n")


if __name__ == "__main__":
    unittest.main()
