import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "install.sh"


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.home = self.base / "home"
        self.home.mkdir()
        self.workspace = self.base / "workspace"
        self.workspace.mkdir()
        self.project = self.workspace / "service-a"
        self.project.mkdir()
        self.global_dir = self.base / "custom-global"

    def run_installer(self, *args):
        env = os.environ.copy()
        env["HOME"] = str(self.home)
        return subprocess.run(
            ["bash", str(INSTALLER), *map(str, args)],
            text=True, capture_output=True, env=env,
        )

    def test_default_install_creates_global_store_and_skill_links(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        global_dir = self.home / ".als"
        self.assertTrue((global_dir / "rules/global.md").is_file())
        skill = global_dir / "skills/self-improving"
        self.assertTrue((skill / "SKILL.md").is_file())
        for relative in (
            ".agents/skills/self-improving",
            ".claude/skills/self-improving",
            ".codex/skills/self-improving",
            ".cursor/skills/self-improving",
            ".config/opencode/skills/self-improving",
            ".pi/agent/skills/self-improving",
        ):
            target = self.home / relative
            self.assertTrue(target.is_symlink(), relative)
            self.assertEqual(target.resolve(), skill.resolve())

    def test_workspace_and_project_scopes_are_centralized(self):
        result = self.run_installer(
            "--global-dir", self.global_dir,
            "--workspace", self.workspace,
            "--project", self.project,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue((self.workspace / ".als/workspace/knowledge.md").is_file())
        self.assertTrue((self.workspace / ".als/projects/service-a/knowledge.md").is_file())
        workspace_skill = self.workspace / ".agents/skills/self-improving"
        self.assertTrue((workspace_skill / "SKILL.md").is_file())
        self.assertTrue((workspace_skill / "LICENSE").is_file())
        self.assertFalse((self.home / ".agents/skills/self-improving").exists())
        self.assertFalse((self.home / ".claude/skills/self-improving").exists())
        self.assertFalse((self.project / ".als").exists())

    def test_project_requires_workspace(self):
        result = self.run_installer("--global-dir", self.global_dir, "--project", self.project)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--project requires --workspace", result.stderr)
        self.assertFalse((self.project / ".als").exists())

    def test_project_must_be_inside_workspace(self):
        outside = self.base / "outside"
        outside.mkdir()
        result = self.run_installer("--workspace", self.workspace, "--project", outside)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Project must be inside", result.stderr)
        self.assertFalse((outside / ".als").exists())

    def test_legacy_project_knowledge_is_copied_to_central_store(self):
        legacy = self.project / ".als/projects/knowledge.md"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("# Existing project knowledge\\n", encoding="utf-8")
        result = self.run_installer("--workspace", self.workspace, "--project", self.project)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        centralized = self.workspace / ".als/projects/service-a/knowledge.md"
        self.assertEqual(centralized.read_text(encoding="utf-8"), legacy.read_text(encoding="utf-8"))
        self.assertTrue(legacy.exists())

    def test_legacy_global_rules_are_copied_without_deleting_original(self):
        self.global_dir.mkdir()
        legacy = self.global_dir / "rules.md"
        legacy.write_text("# Existing global knowledge\n", encoding="utf-8")
        result = self.run_installer("--global-dir", self.global_dir)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(
            (self.global_dir / "rules/global.md").read_text(encoding="utf-8"),
            "# Existing global knowledge\n",
        )
        self.assertTrue(legacy.exists())

    def test_legacy_workspace_map_is_copied_without_deleting_original(self):
        legacy = self.workspace / "projects.md"
        legacy.write_text("# Existing workspace map\n", encoding="utf-8")
        result = self.run_installer("--workspace", self.workspace)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        migrated = self.workspace / ".als/workspace/knowledge.md"
        self.assertEqual(migrated.read_text(encoding="utf-8"), legacy.read_text(encoding="utf-8"))
        self.assertTrue(legacy.exists())

    def test_existing_knowledge_and_skill_paths_are_preserved(self):
        global_dir = self.home / ".als"
        (global_dir / "rules").mkdir(parents=True)
        existing_rules = global_dir / "rules/global.md"
        existing_rules.write_text("# User knowledge\n", encoding="utf-8")
        existing_skill = self.home / ".claude/skills/self-improving"
        existing_skill.mkdir(parents=True)
        marker = existing_skill / "custom.txt"
        marker.write_text("keep", encoding="utf-8")
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(existing_rules.read_text(encoding="utf-8"), "# User knowledge\n")
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
        self.assertFalse(existing_skill.is_symlink())

    def test_reinstall_is_idempotent(self):
        first = self.run_installer("--global-dir", self.global_dir, "--workspace", self.workspace)
        self.assertEqual(first.returncode, 0, first.stderr + first.stdout)
        paths = [
            self.global_dir / "rules/global.md",
            self.workspace / ".agents/skills/self-improving/SKILL.md",
            self.workspace / ".als/workspace/knowledge.md",
        ]
        before = [p.read_text(encoding="utf-8") for p in paths]
        second = self.run_installer("--global-dir", self.global_dir, "--workspace", self.workspace)
        self.assertEqual(second.returncode, 0, second.stderr + second.stdout)
        self.assertEqual(before, [p.read_text(encoding="utf-8") for p in paths])

    def test_shared_dir_remains_legacy_alias(self):
        result = self.run_installer("--shared-dir", self.global_dir)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue((self.global_dir / "rules/global.md").is_file())

    def test_missing_workspace_is_rejected(self):
        result = self.run_installer("--workspace", self.base / "missing")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Workspace does not exist", result.stderr)


if __name__ == "__main__":
    unittest.main()
