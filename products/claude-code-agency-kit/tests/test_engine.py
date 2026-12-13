from __future__ import annotations

import dataclasses
import json
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from tests.helpers import BRIEFS, DEMO

from agency_estimator.brief import parse_brief
from agency_estimator.catalog import load_catalog
from agency_estimator.config import load_settings
from agency_estimator.engine import build_milestones, estimate
from agency_estimator.render import FORMATS, money, reference, render

CATALOG = load_catalog(DEMO / "feature-catalog.json")
TODAY = date(2026, 12, 13)


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = load_settings(environ={}, cwd=Path(self.tmp.name))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def brief(self, **overrides: object) -> object:
        data: dict[str, object] = {"client": "Test Co", "project": "Calc", "stack": "nextjs", "features": [{"id": "auth-email"}]}
        data.update(overrides)
        return parse_brief(data, CATALOG)

    def test_worked_example_matches_documented_formula(self) -> None:
        # auth-email = 10 base hours, medium, nextjs x1.0
        # build 10 -> AI -2 -> dev 8 -> QA 1.6 -> PM 1.152=1.2 -> contingency 1.62=1.6 -> 12.4 -> 13 h
        result = estimate(self.brief(), CATALOG, self.settings, generated_on=TODAY)  # type: ignore[arg-type]
        self.assertEqual(result.build_hours, Decimal("10.0"))
        self.assertEqual(result.ai_savings_hours, Decimal("2.0"))
        self.assertEqual(result.qa_hours, Decimal("1.6"))
        self.assertEqual(result.pm_hours, Decimal("1.2"))
        self.assertEqual(result.contingency_hours, Decimal("1.6"))
        self.assertEqual(result.total_hours, Decimal(13))
        self.assertEqual(result.total_cost, Decimal("1560.00"))
        self.assertEqual((result.low_hours, result.high_hours), (Decimal(12), Decimal(17)))
        self.assertEqual(result.weeks, 1)
        self.assertEqual(result.valid_until, date(2027, 1, 12))

    def test_complexity_quantity_and_stack_multipliers(self) -> None:
        brief = parse_brief(
            {"client": "C", "project": "P", "stack": "shopify", "features": [{"id": "crud-screen", "complexity": "high", "quantity": 2}]},
            CATALOG,
        )
        result = estimate(brief, CATALOG, self.settings, generated_on=TODAY)
        # 8 base x 1.5 high x 2 qty x 1.15 shopify = 27.6
        self.assertEqual(result.lines[0].hours, Decimal("27.6"))

    def test_rush_and_rate_override(self) -> None:
        rush = estimate(self.brief(rush=True), CATALOG, self.settings, generated_on=TODAY)  # type: ignore[arg-type]
        self.assertTrue(rush.rush)
        self.assertEqual(rush.hourly_rate, Decimal("180.00"))
        override = estimate(self.brief(), CATALOG, self.settings, generated_on=TODAY, rate_override=Decimal(150))  # type: ignore[arg-type]
        self.assertFalse(override.rush)
        self.assertEqual(override.hourly_rate, Decimal("150.00"))
        forced = estimate(self.brief(), CATALOG, self.settings, generated_on=TODAY, rate_override=Decimal(100), force_rush=True)  # type: ignore[arg-type]
        self.assertEqual(forced.hourly_rate, Decimal("150.00"))

    def test_zero_overheads_give_raw_build_hours(self) -> None:
        settings = dataclasses.replace(
            self.settings, ai_acceleration_pct=Decimal(0), qa_pct=Decimal(0), pm_pct=Decimal(0), contingency_pct=Decimal(0)
        )
        result = estimate(self.brief(), CATALOG, settings, generated_on=TODAY)  # type: ignore[arg-type]
        self.assertEqual(result.total_hours, Decimal(10))

    def test_timeline_uses_team_capacity_and_start_date(self) -> None:
        brief = parse_brief(
            {"client": "C", "project": "P", "stack": "nextjs", "start_date": "2027-01-04", "custom_items": [{"name": "Big", "hours": 100}]},
            CATALOG,
        )
        solo = estimate(brief, CATALOG, self.settings, generated_on=TODAY)
        team = estimate(brief, CATALOG, dataclasses.replace(self.settings, team_size=3), generated_on=TODAY)
        self.assertGreater(solo.weeks, team.weeks)
        self.assertEqual((solo.end_date - date(2027, 1, 4)).days, solo.weeks * 7)  # type: ignore[operator]

    def test_milestones_always_sum_to_total(self) -> None:
        for total in (Decimal("1000.00"), Decimal("1000.01"), Decimal("333.33"), Decimal("0.05")):
            for schedule in ((Decimal(100),), (Decimal(30), Decimal(40), Decimal(30)), (Decimal("33.3"), Decimal("33.3"), Decimal("33.4"))):
                with self.subTest(total=total, schedule=schedule):
                    milestones = build_milestones(total, schedule)
                    self.assertEqual(sum(m.amount for m in milestones), total)
                    self.assertEqual(len(milestones), len(schedule))

    def test_every_demo_brief_renders_in_every_format(self) -> None:
        for path in BRIEFS:
            brief = parse_brief(json.loads(path.read_text(encoding="utf-8")), CATALOG)
            result = estimate(brief, CATALOG, self.settings, generated_on=TODAY)
            self.assertGreater(result.total_cost, 0)
            for output_format in FORMATS:
                with self.subTest(brief=path.name, format=output_format):
                    text = render(result, output_format)
                    self.assertIn(brief.client if output_format != "csv" else "TOTAL", text)
                    self.assertNotIn("$project", text)

    def test_json_output_is_consistent(self) -> None:
        brief = parse_brief(json.loads(BRIEFS[0].read_text(encoding="utf-8")), CATALOG)
        result = estimate(brief, CATALOG, self.settings, generated_on=TODAY)
        payload = json.loads(render(result, "json"))
        self.assertAlmostEqual(sum(m["amount"] for m in payload["milestones"]), payload["pricing"]["total"], places=2)
        self.assertEqual(len(payload["lines"]), len(brief.features) + len(brief.custom_items))

    def test_sow_has_no_unfilled_placeholders(self) -> None:
        brief = parse_brief(json.loads(BRIEFS[0].read_text(encoding="utf-8")), CATALOG)
        sow = render(estimate(brief, CATALOG, self.settings, generated_on=TODAY), "sow")
        self.assertNotRegex(sow, r"\$[a-z_]+")
        self.assertIn("Statement of Work", sow)
        self.assertIn(self.settings.agency_name, sow)

    def test_money_formatting_and_reference(self) -> None:
        self.assertEqual(money(Decimal("1234.5"), "USD"), "$1,234.50")
        self.assertEqual(money(Decimal("99"), "CHF"), "99.00 CHF")
        brief = parse_brief({"client": "Ünïcode & Co!!", "project": "P", "stack": "nextjs", "features": ["project-setup"]}, CATALOG)
        result = estimate(brief, CATALOG, self.settings, generated_on=TODAY)
        self.assertRegex(reference(result), r"^EST-20261213-[A-Z0-9-]+$")


if __name__ == "__main__":
    unittest.main()
