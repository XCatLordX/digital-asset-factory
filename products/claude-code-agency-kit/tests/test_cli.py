from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tests.helpers import BRIEFS, DEMO, PRODUCT_ROOT, clean_env, run_cli

# A standard (non-rush) brief so rate assertions are predictable.
STANDARD_BRIEF = DEMO / "briefs" / "saas-mvp-nextjs.json"


class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_help_and_version(self) -> None:
        result = run_cli(["--help"], cwd=self.cwd)
        self.assertEqual(result.returncode, 0)
        for command in ("estimate", "validate", "catalog", "new-brief"):
            self.assertIn(command, result.stdout)
        version = run_cli(["--version"], cwd=self.cwd)
        self.assertIn("1.0.0", version.stdout)

    def test_estimate_text_output(self) -> None:
        result = run_cli(["estimate", str(STANDARD_BRIEF), "--as-of", "2026-12-13"], cwd=self.cwd)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("TOTAL HOURS", result.stdout)
        self.assertIn("Fixed fee:", result.stdout)

    def test_estimate_writes_each_format_to_file(self) -> None:
        for output_format, marker in (("markdown", "# Estimate:"), ("json", '"reference"'), ("csv", "label,category"), ("sow", "Statement of Work")):
            with self.subTest(format=output_format):
                out = self.cwd / f"out.{output_format}"
                result = run_cli(["estimate", str(STANDARD_BRIEF), "-f", output_format, "-o", str(out)], cwd=self.cwd)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(marker, out.read_text(encoding="utf-8"))
                self.assertIn("Wrote", result.stderr)

    def test_rate_and_rush_flags(self) -> None:
        result = run_cli(["estimate", str(STANDARD_BRIEF), "-f", "json", "--rate", "100", "--rush"], cwd=self.cwd)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["pricing"]["hourly_rate"], 150.0)
        self.assertTrue(payload["rush"])

    def test_env_flag_and_environment_override(self) -> None:
        env_file = self.cwd / "custom.env"
        env_file.write_text("HOURLY_RATE=200\nCURRENCY=GBP\n", encoding="utf-8")
        result = run_cli(["--env", str(env_file), "estimate", str(STANDARD_BRIEF), "-f", "json"], cwd=self.cwd)
        self.assertEqual(json.loads(result.stdout)["pricing"]["hourly_rate"], 200.0)
        env = clean_env()
        env["HOURLY_RATE"] = "90"
        result = run_cli(["--env", str(env_file), "estimate", str(STANDARD_BRIEF), "-f", "json"], cwd=self.cwd, env=env)
        self.assertEqual(json.loads(result.stdout)["pricing"]["hourly_rate"], 90.0)

    def test_validate_reports_pass_and_fail(self) -> None:
        bad = self.cwd / "bad.json"
        bad.write_text(json.dumps({"client": "X", "project": "Y", "stack": "nextjs", "features": ["nope"]}), encoding="utf-8")
        ok = run_cli(["validate", *map(str, BRIEFS)], cwd=self.cwd)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(ok.stdout.count("OK"), len(BRIEFS))
        mixed = run_cli(["validate", str(STANDARD_BRIEF), str(bad)], cwd=self.cwd)
        self.assertEqual(mixed.returncode, 1)
        self.assertIn("'nope' is not in the catalog", mixed.stderr)

    def test_catalog_listing_and_filters(self) -> None:
        listing = run_cli(["catalog"], cwd=self.cwd)
        self.assertEqual(listing.returncode, 0)
        self.assertIn("[payments]", listing.stdout)
        shopify = json.loads(run_cli(["catalog", "--stack", "shopify", "-f", "json"], cwd=self.cwd).stdout)
        self.assertTrue(all("shopify" in item["stacks"] or "all" in item["stacks"] for item in shopify))
        bad_stack = run_cli(["catalog", "--stack", "rails"], cwd=self.cwd)
        self.assertEqual(bad_stack.returncode, 1)
        self.assertIn("unknown stack", bad_stack.stderr)
        bad_category = run_cli(["catalog", "--category", "magic"], cwd=self.cwd)
        self.assertEqual(bad_category.returncode, 1)

    def test_new_brief_round_trip_and_overwrite_protection(self) -> None:
        brief = self.cwd / "briefs" / "new.json"
        created = run_cli(["new-brief", "--client", "Nova", "--project", "Portal", "--stack", "fastapi", "-o", str(brief)], cwd=self.cwd)
        self.assertEqual(created.returncode, 0, created.stderr)
        priced = run_cli(["estimate", str(brief)], cwd=self.cwd)
        self.assertEqual(priced.returncode, 0, priced.stderr)
        again = run_cli(["new-brief", "--client", "Nova", "--project", "Portal", "--stack", "fastapi", "-o", str(brief)], cwd=self.cwd)
        self.assertEqual(again.returncode, 1)
        self.assertIn("--force", again.stderr)
        forced = run_cli(["new-brief", "--client", "N", "--project", "P", "--stack", "fastapi", "-o", str(brief), "--force"], cwd=self.cwd)
        self.assertEqual(forced.returncode, 0)
        unknown = run_cli(["new-brief", "--client", "N", "--project", "P", "--stack", "rails"], cwd=self.cwd)
        self.assertEqual(unknown.returncode, 1)

    def test_errors_are_clean_messages_not_tracebacks(self) -> None:
        broken = self.cwd / "broken.json"
        broken.write_text("{", encoding="utf-8")
        cases = [
            ["estimate", str(self.cwd / "missing.json")],
            ["estimate", str(broken)],
            ["--env", str(self.cwd / "missing.env"), "catalog"],
        ]
        for args in cases:
            with self.subTest(args=args):
                result = run_cli(args, cwd=self.cwd)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(result.stderr.startswith("error:"), result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_invalid_config_is_reported(self) -> None:
        env = clean_env()
        env["PAYMENT_SCHEDULE"] = "50,20"
        result = run_cli(["catalog"], cwd=self.cwd, env=env)
        self.assertEqual(result.returncode, 1)
        self.assertIn("PAYMENT_SCHEDULE must add up to 100", result.stderr)

    def test_bad_argument_values_are_usage_errors(self) -> None:
        for args in (["estimate", str(STANDARD_BRIEF), "--rate", "-5"], ["estimate", str(STANDARD_BRIEF), "--as-of", "soon"], ["estimate", str(STANDARD_BRIEF), "-f", "pdf"]):
            with self.subTest(args=args):
                result = run_cli(args, cwd=self.cwd)
                self.assertEqual(result.returncode, 2)

    def test_runs_from_inside_the_kit_folder_with_relative_paths(self) -> None:
        result = run_cli(["estimate", "demo-data/briefs/" + STANDARD_BRIEF.name], cwd=PRODUCT_ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
