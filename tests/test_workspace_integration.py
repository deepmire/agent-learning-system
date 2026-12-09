from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "integrate_workspace.py"


class WorkspaceIntegrationTests(unittest.TestCase):
    def run_script(self, workspace: Path, als_home: Path, *args: str) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        env["ALS_HOME"] = str(als_home)
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--workspace", str(workspace), *args],
            text=True, capture_output=True, env=env, check=False,
        )

    def test_dry_run_does_not_change_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "develop"
            (workspace / "agents").mkdir(parents=True)
            original = "# Workspace rules\n"
            (workspace / "AGENTS.md").write_text(original, encoding="utf-8")
            result = self.run_script(workspace, root / "als-home", "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((workspace / "AGENTS.md").read_text(encoding="utf-8"), original)

    def test_managed_block_is_idempotent_and_project_files_are_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "develop"
            (workspace / "agents" / "sample-project").mkdir(parents=True)
            root_agents = workspace / "AGENTS.md"
            domain_agents = workspace / "agents" / "AGENTS.md"
            project_agents = workspace / "agents" / "sample-project" / "AGENTS.md"
            root_agents.write_text("# Root rules\n", encoding="utf-8")
            domain_agents.write_text("# Agent domain rules\n", encoding="utf-8")
            project_agents.write_text("# Project-specific rules\n", encoding="utf-8")
            als_home = root / "als-home"

            first = self.run_script(workspace, als_home)
            self.assertEqual(first.returncode, 0, first.stderr)
            root_content = root_agents.read_text(encoding="utf-8")
            self.assertEqual(root_content.count("<!-- ALS:BEGIN -->"), 1)
            self.assertIn("# Root rules", root_content)
            self.assertEqual(project_agents.read_text(encoding="utf-8"), "# Project-specific rules\n")
            self.assertTrue(list((als_home / "backups" / "workspace-integration").rglob("AGENTS.md")))

            second = self.run_script(workspace, als_home)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(root_agents.read_text(encoding="utf-8").count("<!-- ALS:BEGIN -->"), 1)
            self.assertEqual(domain_agents.read_text(encoding="utf-8").count("<!-- ALS:BEGIN -->"), 1)

    def test_unbalanced_markers_fail_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "develop"
            workspace.mkdir()
            target = workspace / "AGENTS.md"
            original = "# Existing\n<!-- ALS:BEGIN -->\n"
            target.write_text(original, encoding="utf-8")
            result = self.run_script(workspace, root / "als-home")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
