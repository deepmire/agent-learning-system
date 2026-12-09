import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_SCRIPT = ROOT / "scripts" / "integrate_workspace.py"
GLOBALS_SCRIPT = ROOT / "scripts" / "integrate_agent_globals.py"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *map(str, args)],
        text=True, capture_output=True,
    )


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

    def test_adds_all_project_pointers_and_preserves_root_instructions(self):
        agents = self.workspace / "AGENTS.md"
        agents.write_text("# My workspace rules\n\nKeep this text.\n", encoding="utf-8")
        result = self.run_workspace()
        self.assertEqual(result.returncode, 0, result.stderr)
        content = agents.read_text(encoding="utf-8")
        self.assertIn("Keep this text.", content)
        self.assertIn(str(self.shared / "HARNESS.md"), content)
        cursor = self.workspace / ".cursor/rules/shared-agent.mdc"
        grok = self.workspace / ".grok/rules/shared-agent.md"
        self.assertIn("alwaysApply: true", cursor.read_text(encoding="utf-8"))
        self.assertIn(str(self.shared / "RULES.md"), cursor.read_text(encoding="utf-8"))
        self.assertIn(str(self.shared / "RULES.md"), grok.read_text(encoding="utf-8"))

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

    def test_creates_agent_global_pointers_and_cursor_plugin(self):
        result = self.run_globals()
        self.assertEqual(result.returncode, 0, result.stderr)
        targets = [
            self.home / ".codex/AGENTS.md",
            self.home / ".config/opencode/AGENTS.md",
            self.home / ".pi/agent/AGENTS.md",
            self.home / ".grok/AGENTS.md",
        ]
        for target in targets:
            self.assertIn(str(self.shared / "RULES.md"), target.read_text(encoding="utf-8"))
        manifest = self.home / ".cursor/plugins/local/shared-agent-working/.cursor-plugin/plugin.json"
        rule = self.home / ".cursor/plugins/local/shared-agent-working/rules/shared-agent.mdc"
        manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(manifest_data["name"], "shared-agent-working")
        self.assertEqual(manifest_data["rules"], ["rules/*.mdc"])
        self.assertIn("alwaysApply: true", rule.read_text(encoding="utf-8"))
        self.assertIn(str(self.shared / "RULES.md"), rule.read_text(encoding="utf-8"))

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

    def test_existing_global_instructions_are_preserved(self):
        target = self.home / ".codex/AGENTS.md"
        target.parent.mkdir(parents=True)
        target.write_text("# Existing global rules\nKeep me.\n", encoding="utf-8")
        result = self.run_globals()
        self.assertEqual(result.returncode, 0, result.stderr)
        content = target.read_text(encoding="utf-8")
        self.assertIn("Keep me.", content)
        self.assertIn(str(self.shared / "RULES.md"), content)


if __name__ == "__main__":
    unittest.main()
