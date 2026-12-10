from pathlib import Path
import tempfile
import unittest

from scripts.check_rules_health import inspect


class RulesHealthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.shared = Path(self.tmp.name)
        (self.shared / "rules").mkdir()
        (self.shared / "RULES.md").write_text(
            "# Shared Rules\n\n## Rules\n\n## Topic Index\n"
            "- `rules/python.md`: Python environments and pytest.\n",
            encoding="utf-8",
        )
        (self.shared / "rules/python.md").write_text(
            "# Python Rules\n\n- Use the project virtual environment.\n",
            encoding="utf-8",
        )

    def test_valid_index_and_domain_file(self):
        errors, warnings = inspect(self.shared)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_missing_indexed_file(self):
        (self.shared / "rules/python.md").unlink()
        errors, _ = inspect(self.shared)
        self.assertTrue(any("does not exist" in item for item in errors))

    def test_orphan_domain_file(self):
        (self.shared / "rules/git.md").write_text(
            "# Git Rules\n\n- Inspect status before committing.\n", encoding="utf-8"
        )
        errors, _ = inspect(self.shared)
        self.assertTrue(any("unindexed domain file" in item for item in errors))

    def test_rejects_path_traversal(self):
        (self.shared / "RULES.md").write_text(
            "# Shared Rules\n\n## Topic Index\n- `rules/../../outside.md`: bad.\n",
            encoding="utf-8",
        )
        errors, _ = inspect(self.shared)
        self.assertTrue(any("unsafe Topic Index path" in item for item in errors))

    def test_exact_duplicate_rule_items(self):
        (self.shared / "RULES.md").write_text(
            "# Shared Rules\n\n- Use the project virtual environment.\n"
            "\n## Topic Index\n- `rules/python.md`: Python.\n",
            encoding="utf-8",
        )
        errors, _ = inspect(self.shared)
        self.assertTrue(any("exact duplicate rule entry" in item for item in errors))

    def test_markdown_conventions(self):
        (self.shared / "rules/python.md").write_text("No heading or list.\n", encoding="utf-8")
        errors, _ = inspect(self.shared)
        self.assertTrue(any("level-one heading" in item for item in errors))
        self.assertTrue(any("Markdown rule-list item" in item for item in errors))

    def test_budget_overrun_is_warning_only(self):
        (self.shared / "RULES.md").write_text(
            "# Shared Rules\n\n## Topic Index\n"
            "- `rules/python.md`: Python.\n" + "\n".join(f"<!-- {i} -->" for i in range(85)),
            encoding="utf-8",
        )
        errors, warnings = inspect(self.shared)
        self.assertEqual(errors, [])
        self.assertTrue(any("soft budget" in item for item in warnings))


if __name__ == "__main__":
    unittest.main()
