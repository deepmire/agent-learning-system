import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "install_dual_store.py"


class DualStoreInstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / "home"
        self.workspace = self.base / "workspace"
        self.global_store = self.base / "custom-global"
        self.home.mkdir()
        self.workspace.mkdir()
        self.env = os.environ.copy()
        self.env["HOME"] = str(self.home)

    def run_installer(self, *extra):
        return subprocess.run(
            [sys.executable, str(INSTALLER), "--global-dir", str(self.global_store),
             "--workspace", str(self.workspace), *extra],
            text=True, capture_output=True, env=self.env,
        )

    def test_installs_separate_global_and_workspace_stores(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue((self.global_store / "PROFILE.md").is_file())
        self.assertTrue((self.global_store / "WORKFLOW.md").is_file())
        self.assertTrue((self.global_store / "RULES.md").is_file())
        self.assertTrue((self.global_store / "candidates").is_dir())
        self.assertTrue((self.global_store / "skills/self-improving/SKILL.md").is_file())
        workspace_store = self.workspace / ".ALS"
        self.assertTrue((workspace_store / "PROJECTS.md").is_file())
        self.assertTrue((workspace_store / "RULES.md").is_file())
        self.assertTrue((workspace_store / "docs/INDEX.md").is_file())
        self.assertTrue((workspace_store / "candidates").is_dir())
        self.assertFalse((self.workspace / ".ALS/WORKFLOW.md").exists())

    def test_global_pointer_is_global_only_and_workspace_pointer_inherits_global(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        global_pointer = (self.home / ".config/opencode/AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(str(self.global_store / "WORKFLOW.md"), global_pointer)
        self.assertNotIn(str(self.workspace), global_pointer)
        workspace_pointer = (self.workspace / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(str(self.global_store / "RULES.md"), workspace_pointer)
        self.assertIn(str(self.global_store / "skills/self-improving/SKILL.md"), workspace_pointer)
        self.assertNotIn(str(self.workspace / ".ALS/WORKFLOW.md"), workspace_pointer)
        self.assertIn(str(self.workspace / ".ALS/RULES.md"), workspace_pointer)
        self.assertIn(str(self.workspace / ".ALS/PROJECTS.md"), workspace_pointer)
        self.assertLess(workspace_pointer.index(str(self.global_store / "WORKFLOW.md")),
                        workspace_pointer.index(str(self.workspace / ".ALS/RULES.md")))
        self.assertLess(workspace_pointer.index(str(self.workspace / ".ALS/RULES.md")),
                        workspace_pointer.index("Then read the relevant project's README, AGENTS.md"))

    def test_existing_user_knowledge_is_never_overwritten(self):
        self.global_store.mkdir()
        (self.global_store / "PROFILE.md").write_text("# My profile\n", encoding="utf-8")
        workspace_store = self.workspace / ".ALS"
        workspace_store.mkdir()
        (workspace_store / "RULES.md").write_text("# My workspace rules\n", encoding="utf-8")
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual((self.global_store / "PROFILE.md").read_text(encoding="utf-8"),
                         "# My profile\n")
        self.assertEqual((workspace_store / "RULES.md").read_text(encoding="utf-8"),
                         "# My workspace rules\n")

    def test_legacy_root_project_map_is_preserved_and_not_shadowed(self):
        legacy = self.workspace / "PROJECTS.md"
        legacy.write_text("# Existing project map\n", encoding="utf-8")
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(legacy.read_text(encoding="utf-8"), "# Existing project map\n")
        self.assertFalse((self.workspace / ".ALS/PROJECTS.md").exists())
        pointer = (self.workspace / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("fall back to workspace-root PROJECTS.md", pointer)

    def test_dry_run_creates_nothing(self):
        result = self.run_installer("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertFalse(self.global_store.exists())
        self.assertFalse((self.workspace / ".ALS").exists())
        self.assertFalse((self.workspace / "AGENTS.md").exists())

    def test_refuses_symlinked_skill_directory(self):
        self.global_store.mkdir()
        outside = self.base / "outside"
        outside.mkdir()
        (self.global_store / "skills").symlink_to(outside, target_is_directory=True)
        result = self.run_installer()
        self.assertEqual(result.returncode, 2)
        self.assertFalse((outside / "self-improving").exists())

    def test_global_and_workspace_store_cannot_overlap(self):
        result = subprocess.run(
            [sys.executable, str(INSTALLER), "--global-dir", str(self.workspace / ".ALS"),
             "--workspace", str(self.workspace)],
            text=True, capture_output=True, env=self.env,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be separate", result.stderr)


if __name__ == "__main__":
    unittest.main()
