from __future__ import annotations

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from tests.helpers import PRODUCT_ROOT

from agency_estimator.config import DEFAULTS, PRODUCT_ROOT as CONFIG_ROOT, load_settings, parse_env_file
from agency_estimator.errors import EstimatorError, ValidationError


class EnvExampleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.example = (PRODUCT_ROOT / ".env.example").read_text(encoding="utf-8")
        self.values = parse_env_file(self.example)

    def test_env_example_declares_every_setting(self) -> None:
        self.assertEqual(set(self.values), set(DEFAULTS))

    def test_env_example_values_match_built_in_defaults(self) -> None:
        # Buyers who skip `cp .env.example .env` must get identical results.
        self.assertEqual(self.values, DEFAULTS)

    def test_every_setting_has_an_explanatory_comment(self) -> None:
        lines = self.example.splitlines()
        for index, line in enumerate(lines):
            if line and not line.startswith("#"):
                self.assertTrue(lines[index - 1].startswith("#"), f"no comment above {line!r}")

    def test_env_example_loads_into_valid_settings(self) -> None:
        settings = load_settings(env_file=PRODUCT_ROOT / ".env.example", environ={}, cwd=PRODUCT_ROOT)
        self.assertEqual(settings.agency_name, "Acme Dev Studio")
        self.assertEqual(settings.hourly_rate, Decimal("120"))
        self.assertEqual(settings.payment_schedule, (Decimal(30), Decimal(40), Decimal(30)))
        self.assertTrue(settings.catalog_path.is_file())

    def test_config_product_root_is_the_kit_folder(self) -> None:
        self.assertEqual(CONFIG_ROOT, PRODUCT_ROOT)


class ParseEnvFileTests(unittest.TestCase):
    def test_parses_quotes_export_and_inline_comments(self) -> None:
        text = 'export A=1\nB="two words"\nC=3  # note\nD=\'x # not a comment\'\n\n# comment\n'
        self.assertEqual(parse_env_file(text), {"A": "1", "B": "two words", "C": "3", "D": "x # not a comment"})

    def test_reports_malformed_lines_with_line_numbers(self) -> None:
        with self.assertRaises(ValidationError) as caught:
            parse_env_file("GOOD=1\nthis is wrong\n=novalue\n")
        self.assertEqual(len(caught.exception.problems), 2)
        self.assertIn("line 2", caught.exception.problems[0])
        self.assertIn("line 3", caught.exception.problems[1])


class LoadSettingsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write_env(self, text: str) -> Path:
        path = self.cwd / ".env"
        path.write_text(text, encoding="utf-8")
        return path

    def test_works_with_no_env_file(self) -> None:
        settings = load_settings(environ={}, cwd=self.cwd)
        self.assertEqual(settings.hourly_rate, Decimal(DEFAULTS["HOURLY_RATE"]))

    def test_env_file_in_cwd_overrides_defaults(self) -> None:
        self.write_env("HOURLY_RATE=200\nCURRENCY=eur\n")
        settings = load_settings(environ={}, cwd=self.cwd)
        self.assertEqual(settings.hourly_rate, Decimal(200))
        self.assertEqual(settings.currency, "EUR")
        self.assertEqual(settings.env_file, self.cwd / ".env")

    def test_environment_variables_override_env_file(self) -> None:
        self.write_env("HOURLY_RATE=200\n")
        settings = load_settings(environ={"HOURLY_RATE": "95"}, cwd=self.cwd)
        self.assertEqual(settings.hourly_rate, Decimal(95))

    def test_missing_explicit_env_file_is_an_error(self) -> None:
        with self.assertRaises(EstimatorError):
            load_settings(env_file=self.cwd / "nope.env", environ={}, cwd=self.cwd)

    def test_reports_every_invalid_value_at_once(self) -> None:
        self.write_env(
            "HOURLY_RATE=abc\nCURRENCY=dollars\nQA_PCT=150\nRUSH_MULTIPLIER=0.5\n"
            "TEAM_SIZE=0\nPAYMENT_SCHEDULE=50,40\nHOURS_PER_WEEK=0\nAI_ACCELERATION_PCT=95\nAGENCY_NAME=\n"
        )
        with self.assertRaises(ValidationError) as caught:
            load_settings(environ={}, cwd=self.cwd)
        joined = "\n".join(caught.exception.problems)
        for key in ("HOURLY_RATE", "CURRENCY", "QA_PCT", "RUSH_MULTIPLIER", "TEAM_SIZE", "PAYMENT_SCHEDULE", "HOURS_PER_WEEK", "AI_ACCELERATION_PCT", "AGENCY_NAME"):
            self.assertIn(key, joined)

    def test_payment_schedule_rejects_non_numbers_and_negatives(self) -> None:
        for raw in ("thirty,seventy", "120,-20", ","):
            with self.subTest(raw=raw), self.assertRaises(ValidationError):
                load_settings(environ={"PAYMENT_SCHEDULE": raw}, cwd=self.cwd)

    def test_rejects_non_finite_numbers(self) -> None:
        with self.assertRaises(ValidationError):
            load_settings(environ={"HOURLY_RATE": "Infinity"}, cwd=self.cwd)

    def test_relative_catalog_path_falls_back_to_kit_folder(self) -> None:
        settings = load_settings(environ={}, cwd=self.cwd)
        self.assertEqual(settings.catalog_path, PRODUCT_ROOT / "demo-data" / "feature-catalog.json")


if __name__ == "__main__":
    unittest.main()
