"""End-to-end: simulate a buyer who unzips the kit and follows the README Quickstart."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import clean_env, fresh_install, run_cli


class FreshInstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.kit = fresh_install(Path(self.tmp.name))
        self.script = self.kit / "src" / "estimate.py"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_shipped_files_are_present(self) -> None:
        for relative in (".env.example", "README.md", "src/estimate.py", "src/install.sh", "src/docs/sample-sow.md", "src/docs/handoff-checklist.md", "demo-data/feature-catalog.json"):
            with self.subTest(path=relative):
                self.assertTrue((self.kit / relative).is_file(), f"{relative} missing from shipped files")

    def test_quickstart_works_without_env_file(self) -> None:
        result = run_cli(["estimate", "demo-data/briefs/saas-mvp-nextjs.json"], cwd=self.kit, script=self.script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Fixed fee:", result.stdout)

    def test_quickstart_with_copied_env_file(self) -> None:
        shutil.copy(self.kit / ".env.example", self.kit / ".env")
        env_file = self.kit / ".env"
        env_file.write_text(env_file.read_text(encoding="utf-8").replace("HOURLY_RATE=120", "HOURLY_RATE=140"), encoding="utf-8")
        result = run_cli(["estimate", "demo-data/briefs/saas-mvp-nextjs.json", "-f", "json"], cwd=self.kit, script=self.script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"hourly_rate": 140.0', result.stdout)

    def test_kit_env_and_catalog_found_from_any_directory(self) -> None:
        (self.kit / ".env").write_text("HOURLY_RATE=155\n", encoding="utf-8")
        elsewhere = Path(self.tmp.name) / "client-work"
        elsewhere.mkdir()
        brief = self.kit / "demo-data" / "briefs" / "shopify-subscription-app.json"
        result = run_cli(["estimate", str(brief), "-f", "json"], cwd=elsewhere, script=self.script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"hourly_rate": 155.0', result.stdout)

    def test_full_quote_workflow(self) -> None:
        brief = self.kit / "clients" / "orbit.json"
        steps = [
            ["new-brief", "--client", "Orbit Labs", "--project", "Partner API", "--stack", "fastapi", "-o", str(brief)],
            ["validate", str(brief)],
            ["estimate", str(brief), "-f", "sow", "-o", str(self.kit / "clients" / "orbit-sow.md")],
        ]
        for args in steps:
            with self.subTest(step=args[0]):
                result = run_cli(args, cwd=self.kit, script=self.script)
                self.assertEqual(result.returncode, 0, result.stderr)
        sow = (self.kit / "clients" / "orbit-sow.md").read_text(encoding="utf-8")
        self.assertIn("Orbit Labs", sow)
        self.assertIn("Payment Schedule", sow)

    def test_installer_from_shipped_kit(self) -> None:
        target = Path(self.tmp.name) / "acme-portal"
        result = subprocess.run(
            ["bash", str(self.kit / "src" / "install.sh"), "--stack", "nextjs", "--target", str(target), "--client", "Acme"],
            capture_output=True,
            text=True,
            env=clean_env(),
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "CLAUDE.md").is_file())
        self.assertEqual(len(list((target / ".claude" / "commands").glob("*.md"))), 5)


if __name__ == "__main__":
    unittest.main()
