from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import SRC, clean_env

INSTALL = SRC / "install.sh"
COMMANDS = sorted(path.name for path in (SRC / "commands").glob("*.md"))


def run_install(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["bash", str(INSTALL), *args], capture_output=True, text=True, env=clean_env(), timeout=60)


class InstallScriptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.target = Path(self.tmp.name) / "client-project"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_bash_syntax_is_valid(self) -> None:
        result = subprocess.run(["bash", "-n", str(INSTALL)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_installs_each_stack_with_rendered_names(self) -> None:
        for stack in ("nextjs", "fastapi", "shopify"):
            with self.subTest(stack=stack):
                target = Path(self.tmp.name) / stack
                result = run_install("--stack", stack, "--target", str(target), "--client", "Fern & Co / Ltd", "--project", "Ops|Hub")
                self.assertEqual(result.returncode, 0, result.stderr)
                claude_md = (target / "CLAUDE.md").read_text(encoding="utf-8")
                self.assertNotIn("{{", claude_md)
                self.assertIn("Fern & Co / Ltd", claude_md)
                self.assertIn("# Ops|Hub", claude_md)
                installed = sorted(path.name for path in (target / ".claude" / "commands").glob("*.md"))
                self.assertEqual(installed, COMMANDS)

    def test_default_project_name_is_target_folder(self) -> None:
        run_install("--stack", "fastapi", "--target", str(self.target) + "/")
        claude_md = (self.target / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("# client-project", claude_md)
        self.assertIn("Client: **Internal**", claude_md)

    def test_never_overwrites_without_force(self) -> None:
        self.target.mkdir()
        (self.target / "CLAUDE.md").write_text("my own rules\n", encoding="utf-8")
        result = run_install("--stack", "nextjs", "--target", str(self.target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skip", result.stdout)
        self.assertEqual((self.target / "CLAUDE.md").read_text(encoding="utf-8"), "my own rules\n")
        self.assertEqual(len(list((self.target / ".claude" / "commands").glob("*.md"))), 5)
        forced = run_install("--stack", "nextjs", "--target", str(self.target), "--force")
        self.assertEqual(forced.returncode, 0)
        self.assertIn("Next.js", (self.target / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_dry_run_writes_nothing(self) -> None:
        result = run_install("--stack", "shopify", "--target", str(self.target), "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("would", result.stdout)
        self.assertFalse(self.target.exists())

    def test_commands_only(self) -> None:
        result = run_install("--commands-only", "--target", str(self.target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.target / "CLAUDE.md").exists())
        self.assertEqual(len(list((self.target / ".claude" / "commands").glob("*.md"))), 5)

    def test_list_and_help(self) -> None:
        listing = run_install("--list")
        self.assertEqual(listing.returncode, 0)
        for name in ("nextjs", "fastapi", "shopify", "/audit-security", "/write-tests"):
            self.assertIn(name, listing.stdout)
        self.assertEqual(run_install("--help").returncode, 0)

    def test_rejects_bad_arguments(self) -> None:
        cases = [
            ("--stack", "rails", "--target", str(self.target)),
            ("--stack", "nextjs"),
            ("--target", str(self.target)),
            ("--bogus",),
            ("--stack",),
        ]
        for args in cases:
            with self.subTest(args=args):
                result = run_install(*args)
                self.assertEqual(result.returncode, 1)
                self.assertIn("error:", result.stderr)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
