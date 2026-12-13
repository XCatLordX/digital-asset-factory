from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tests.helpers import BRIEFS, DEMO

from agency_estimator.brief import load_brief, parse_brief, skeleton_brief
from agency_estimator.catalog import load_catalog
from agency_estimator.errors import EstimatorError, ValidationError

CATALOG = load_catalog(DEMO / "feature-catalog.json")


def minimal_brief(**overrides: Any) -> dict[str, Any]:
    brief: dict[str, Any] = {"client": "Test Co", "project": "Test Project", "stack": "nextjs", "features": ["project-setup"]}
    brief.update(overrides)
    return brief


class CatalogTests(unittest.TestCase):
    def test_demo_catalog_has_at_least_30_features(self) -> None:
        self.assertGreaterEqual(len(CATALOG.features), 30)

    def test_every_stack_has_a_meaningful_selection(self) -> None:
        for stack in CATALOG.stacks:
            with self.subTest(stack=stack):
                self.assertGreaterEqual(len(CATALOG.filter(stack=stack)), 15)

    def test_filter_by_category(self) -> None:
        payments = CATALOG.filter(category="payments")
        self.assertTrue(payments)
        self.assertTrue(all(feature.category == "payments" for feature in payments))

    def test_rejects_duplicate_ids_and_unknown_stacks(self) -> None:
        bad = {
            "stack_multipliers": {"nextjs": 1},
            "features": [
                {"id": "a", "name": "A", "category": "x", "base_hours": 1, "stacks": ["nextjs"]},
                {"id": "a", "name": "A2", "category": "x", "base_hours": 1, "stacks": ["nextjs"]},
                {"id": "b", "name": "B", "category": "x", "base_hours": -2, "stacks": ["rails"]},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalog.json"
            path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValidationError) as caught:
                load_catalog(path)
        joined = "\n".join(caught.exception.problems)
        self.assertIn("duplicate", joined)
        self.assertIn("rails", joined)
        self.assertIn("base_hours", joined)

    def test_missing_and_malformed_catalog_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.json"
            with self.assertRaisesRegex(EstimatorError, "CATALOG_PATH"):
                load_catalog(missing)
            broken = Path(tmp) / "broken.json"
            broken.write_text("{not json", encoding="utf-8")
            with self.assertRaisesRegex(EstimatorError, "line 1"):
                load_catalog(broken)


class BriefTests(unittest.TestCase):
    def test_all_demo_briefs_are_valid(self) -> None:
        self.assertGreaterEqual(len(BRIEFS), 5)
        stacks = set()
        for path in BRIEFS:
            with self.subTest(brief=path.name):
                brief = load_brief(path, CATALOG)
                stacks.add(brief.stack)
        self.assertEqual(stacks, set(CATALOG.stacks), "demo briefs should cover every stack")

    def test_feature_shorthand_string_defaults(self) -> None:
        brief = parse_brief(minimal_brief(), CATALOG)
        self.assertEqual(brief.features[0].complexity, "medium")
        self.assertEqual(brief.features[0].quantity, 1)
        self.assertFalse(brief.rush)

    def test_collects_all_problems(self) -> None:
        data = {
            "client": "",
            "stack": "rails",
            "rush": "yes",
            "start_date": "next monday",
            "features": [
                {"id": "does-not-exist"},
                {"id": "project-setup", "complexity": "extreme", "quantity": 0},
                {"id": "project-setup", "quantity": True},
                42,
            ],
            "custom_items": [{"name": "Thing", "hours": -3}, {"hours": 2}, {"name": "Str", "hours": "5"}],
        }
        with self.assertRaises(ValidationError) as caught:
            parse_brief(data, CATALOG)
        joined = "\n".join(caught.exception.problems)
        for expected in ("'client'", "'project'", "'stack'", "'rush'", "'start_date'", "does-not-exist", "complexity", "quantity", "features[3]", "custom_items[0].hours", "custom_items[1].name", "custom_items[2].hours"):
            self.assertIn(expected, joined)

    def test_rejects_feature_not_available_for_stack(self) -> None:
        with self.assertRaisesRegex(ValidationError, "not available for stack"):
            parse_brief(minimal_brief(stack="fastapi", features=["theme-app-extension"]), CATALOG)

    def test_rejects_empty_scope(self) -> None:
        with self.assertRaisesRegex(ValidationError, "at least one"):
            parse_brief(minimal_brief(features=[], custom_items=[]), CATALOG)

    def test_custom_items_only_is_valid(self) -> None:
        brief = parse_brief(minimal_brief(features=[], custom_items=[{"name": "Audit", "hours": 4}]), CATALOG)
        self.assertEqual(len(brief.custom_items), 1)

    def test_rejects_non_object_brief_and_bad_text_lists(self) -> None:
        with self.assertRaises(ValidationError):
            parse_brief(["not", "an", "object"], CATALOG)
        with self.assertRaisesRegex(ValidationError, "assumptions"):
            parse_brief(minimal_brief(assumptions="one string"), CATALOG)

    def test_skeleton_briefs_validate_for_every_stack(self) -> None:
        for stack in CATALOG.stacks:
            with self.subTest(stack=stack):
                data = skeleton_brief("Client", "Project", stack, CATALOG)
                brief = parse_brief(json.loads(json.dumps(data)), CATALOG)
                self.assertGreaterEqual(len(brief.features), 5)


if __name__ == "__main__":
    unittest.main()
