import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTER_SCRIPT = ROOT / "scripts" / "integrate_agent_adapters.py"


class AgentAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.workspace = self.base / "workspace"
        self.shared = self.base / "shared"
        self.home.mkdir()
        self.workspace.mkdir()
        skill = self.shared / "skills/self-improving"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("# self-improving\n", encoding="utf-8")
        (self.shared / "WORKFLOW.md").write_text("# Workflow\n", encoding="utf-8")
        (self.shared / "RULES.md").write_text("# Rules\n", encoding="utf-8")

    def run_adapter(self, *extra):
        return subprocess.run(
            [sys.executable, str(ADAPTER_SCRIPT), "--home", str(self.home),
             "--shared-dir", str(self.shared), "--workspace", str(self.workspace), *extra],
            text=True, capture_output=True,
        )

    def test_installs_global_and_workspace_native_pointers(self):
        result = self.run_adapter()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        expected = [
            self.home / ".claude/CLAUDE.md",
            self.home / ".gemini/GEMINI.md",
            self.home / ".codeium/windsurf/memories/global_rules.md",
            self.workspace / "CLAUDE.md",
            self.workspace / "GEMINI.md",
            self.workspace / ".windsurf/rules/als-shared.md",
            self.workspace / ".github/copilot-instructions.md",
        ]
        for path in expected:
            self.assertTrue(path.is_file(), path)
            content = path.read_text(encoding="utf-8")
            if path in {self.workspace / "CLAUDE.md", self.workspace / "GEMINI.md"} or path.name in {"als-shared.md", "copilot-instructions.md"}:
                self.assertIn("workspace-root AGENTS.md", content)
            else:
                self.assertIn(str(self.shared / "WORKFLOW.md"), content)
                self.assertIn(str(self.shared / "RULES.md"), content)

    def test_creates_native_skill_discovery_links(self):
        result = self.run_adapter()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        expected = [
            self.home / ".claude/skills/self-improving",
            self.home / ".gemini/skills/self-improving",
            self.home / ".gemini/config/skills/self-improving",
            self.workspace / ".agents/skills/self-improving",
            self.workspace / ".claude/skills/self-improving",
            self.workspace / ".gemini/skills/self-improving",
            self.workspace / ".github/skills/self-improving",
        ]
        for path in expected:
            self.assertTrue(path.is_symlink(), path)
            self.assertEqual(path.resolve(), (self.shared / "skills/self-improving").resolve())

    def test_existing_unmanaged_files_and_skill_paths_are_preserved(self):
        claude = self.home / ".claude/CLAUDE.md"
        claude.parent.mkdir(parents=True)
        claude.write_text("# User Claude instructions\n", encoding="utf-8")
        skill_path = self.workspace / ".claude/skills/self-improving"
        skill_path.mkdir(parents=True)
        (skill_path / "SKILL.md").write_text("# User skill\n", encoding="utf-8")
        result = self.run_adapter()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(claude.read_text(encoding="utf-8"), "# User Claude instructions\n")
        self.assertEqual((skill_path / "SKILL.md").read_text(encoding="utf-8"), "# User skill\n")
        self.assertIn("SKIPPED existing user file", result.stdout)
        self.assertIn("SKIPPED existing skill path", result.stdout)

    def test_managed_files_are_idempotent(self):
        first = self.run_adapter()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        targets = [
            self.home / ".claude/CLAUDE.md",
            self.home / ".gemini/GEMINI.md",
            self.workspace / "CLAUDE.md",
            self.workspace / "GEMINI.md",
        ]
        before = [path.read_text(encoding="utf-8") for path in targets]
        second = self.run_adapter()
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        after = [path.read_text(encoding="utf-8") for path in targets]
        self.assertEqual(before, after)

    def test_invalid_managed_markers_fail_without_overwriting(self):
        target = self.home / ".claude/CLAUDE.md"
        target.parent.mkdir(parents=True)
        original = "<!-- ALS_CLAUDE_GLOBAL:BEGIN -->\n"
        target.write_text(original, encoding="utf-8")
        result = self.run_adapter()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(target.read_text(encoding="utf-8"), original)

    def test_reversed_managed_markers_fail_without_overwriting(self):
        target = self.home / ".claude/CLAUDE.md"
        target.parent.mkdir(parents=True)
        original = "<!-- ALS_CLAUDE_GLOBAL:END -->\\n<!-- ALS_CLAUDE_GLOBAL:BEGIN -->\\n"
        target.write_text(original, encoding="utf-8")
        result = self.run_adapter()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(target.read_text(encoding="utf-8"), original)

    def test_dry_run_does_not_create_targets(self):
        result = self.run_adapter("--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())
        self.assertFalse((self.workspace / "CLAUDE.md").exists())
        self.assertFalse((self.workspace / ".agents/skills/self-improving").exists())

    def test_workspace_is_optional_for_global_only_install(self):
        result = subprocess.run(
            [sys.executable, str(ADAPTER_SCRIPT), "--home", str(self.home),
             "--shared-dir", str(self.shared)],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.home / ".claude/CLAUDE.md").is_file())
        self.assertFalse((self.workspace / "CLAUDE.md").exists())


if __name__ == "__main__":
    unittest.main()
