"""Quality gates for the Markdown deliverables buyers will read and install."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from tests.helpers import PRODUCT_ROOT, SRC

from agency_estimator.config import DEFAULTS

REQUIRED_COMMANDS = {"audit-security", "generate-pr", "client-report", "db-migrate", "write-tests"}
STACKS = ("nextjs", "fastapi", "shopify")
PLACEHOLDER_PATTERN = re.compile(r"\b(TODO|FIXME|TBD|XXX|lorem ipsum)\b(?!\.md)", re.IGNORECASE)


def shipped_text_files() -> list[Path]:
    files = [path for path in SRC.rglob("*") if path.is_file() and path.suffix in {".md", ".py", ".sh", ".json"} and "__pycache__" not in path.parts]
    files.extend([PRODUCT_ROOT / ".env.example", PRODUCT_ROOT / "README.md"])
    files.extend((PRODUCT_ROOT / "demo-data").rglob("*.json"))
    return files


class ContentTests(unittest.TestCase):
    def test_all_five_slash_commands_exist(self) -> None:
        names = {path.stem for path in (SRC / "commands").glob("*.md")}
        self.assertEqual(names, REQUIRED_COMMANDS)

    def test_commands_have_frontmatter_and_use_arguments(self) -> None:
        for path in (SRC / "commands").glob("*.md"):
            with self.subTest(command=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"), "missing frontmatter")
                frontmatter = text.split("---\n", 2)[1]
                self.assertRegex(frontmatter, r"(?m)^description: .{20,}$")
                self.assertRegex(frontmatter, r"(?m)^argument-hint: ")
                self.assertIn("$ARGUMENTS", text)
                self.assertGreater(len(text.split()), 250, "command prompt is too thin to be useful")

    def test_claude_md_templates_exist_for_each_stack(self) -> None:
        for stack in STACKS:
            with self.subTest(stack=stack):
                text = (SRC / "claude-md" / stack / "CLAUDE.md").read_text(encoding="utf-8")
                self.assertIn("{{PROJECT_NAME}}", text)
                self.assertIn("{{CLIENT_NAME}}", text)
                for command in REQUIRED_COMMANDS:
                    self.assertIn(f"/{command}", text)
                self.assertNotRegex(text.replace("{{PROJECT_NAME}}", "").replace("{{CLIENT_NAME}}", ""), r"\{\{")

    def test_no_placeholder_markers_in_shipped_files(self) -> None:
        for path in shipped_text_files():
            with self.subTest(path=str(path.relative_to(PRODUCT_ROOT))):
                self.assertTrue(path.is_file(), f"{path} is missing")
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(PLACEHOLDER_PATTERN.search(text), f"placeholder marker in {path.name}")

    def test_no_secrets_in_shipped_files(self) -> None:
        secret_pattern = re.compile(r"(sk_live_[0-9a-zA-Z]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|ghp_[0-9A-Za-z]{30,})")
        for path in shipped_text_files():
            with self.subTest(path=path.name):
                self.assertIsNone(secret_pattern.search(path.read_text(encoding="utf-8")))

    def test_docs_deliverables_exist(self) -> None:
        sow = (SRC / "docs" / "sample-sow.md").read_text(encoding="utf-8")
        self.assertIn("Statement of Work", sow)
        self.assertNotRegex(sow, r"\$[a-z_]+")
        checklist = (SRC / "docs" / "handoff-checklist.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(checklist.count("- [ ]"), 40)

    def test_readme_documents_every_setting_and_command(self) -> None:
        readme = (PRODUCT_ROOT / "README.md").read_text(encoding="utf-8")
        for key in DEFAULTS:
            self.assertIn(f"`{key}`", readme, f"README does not document {key}")
        for command in REQUIRED_COMMANDS:
            self.assertIn(f"/{command}", readme)
        self.assertIn("```mermaid", readme)
        self.assertIn("Quickstart", readme)
        self.assertIn("Troubleshooting", readme)


if __name__ == "__main__":
    unittest.main()
