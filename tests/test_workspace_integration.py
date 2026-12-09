import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "integrate_workspace.py"


class WorkspaceIntegrationTests(unittest.TestCase):
    def run_script(self, workspace, *args, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--workspace", str(workspace), *args],
            text=True, capture_output=True, env=env,
        )

    def test_adds_pointer_and_preserves_existing_instructions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents = root / "AGENTS.md"
            agents.write_text("# My workspace rules\n\nKeep this text.\n", encoding="utf-8")
            result = self.run_script(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            content = agents.read_text(encoding="utf-8")
            self.assertIn("Keep this text.", content)
            self.assertIn("HARNESS.md", content)
            self.assertIn("RULES.md", content)

    def test_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(self.run_script(root).returncode, 0)
            first = (root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(self.run_script(root).returncode, 0)
            second = (root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(first, second)
            self.assertEqual(first.count("SHARED-AGENT-WORKING:BEGIN"), 1)

    def test_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = self.run_script(root, "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((root / "AGENTS.md").exists())

    def test_invalid_markers_refuse_to_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents = root / "AGENTS.md"
            agents.write_text("<!-- SHARED-AGENT-WORKING:BEGIN -->\n", encoding="utf-8")
            result = self.run_script(root)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(agents.read_text(encoding="utf-8"), "<!-- SHARED-AGENT-WORKING:BEGIN -->\n")


if __name__ == "__main__":
    unittest.main()
