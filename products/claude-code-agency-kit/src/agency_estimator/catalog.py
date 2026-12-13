"""The feature catalog: reusable line items with base hours, grouped by category."""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .errors import EstimatorError, ValidationError

# Multipliers applied to a feature's base hours for the requested complexity.
COMPLEXITY_MULTIPLIERS: dict[str, Decimal] = {
    "low": Decimal("0.75"),
    "medium": Decimal("1.0"),
    "high": Decimal("1.5"),
}

ALL_STACKS = "all"


@dataclass(frozen=True)
class Feature:
    """One estimable unit of work, e.g. 'Stripe subscription billing'."""

    id: str
    name: str
    category: str
    base_hours: Decimal
    description: str
    stacks: tuple[str, ...]

    def supports(self, stack: str) -> bool:
        return ALL_STACKS in self.stacks or stack in self.stacks


@dataclass(frozen=True)
class Catalog:
    version: str
    stack_multipliers: dict[str, Decimal]
    features: dict[str, Feature]
    path: Path

    @property
    def stacks(self) -> list[str]:
        return sorted(self.stack_multipliers)

    @property
    def categories(self) -> list[str]:
        return sorted({feature.category for feature in self.features.values()})

    def filter(self, category: str | None = None, stack: str | None = None) -> list[Feature]:
        """Features matching an optional category and stack, in catalog order."""
        return [
            feature
            for feature in self.features.values()
            if (category is None or feature.category == category)
            and (stack is None or feature.supports(stack))
        ]


def _positive_decimal(raw: object, label: str, problems: list[str]) -> Decimal:
    if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
        problems.append(f"{label} must be a number")
        return Decimal(0)
    try:
        value = Decimal(str(raw))
    except InvalidOperation:
        problems.append(f"{label} must be a number, got {raw!r}")
        return Decimal(0)
    if not value.is_finite() or value <= 0:
        problems.append(f"{label} must be greater than 0, got {raw!r}")
    return value


def _parse_feature(index: int, raw: Any, problems: list[str]) -> Feature | None:
    label = f"features[{index}]"
    if not isinstance(raw, dict):
        problems.append(f"{label} must be an object")
        return None
    missing = [key for key in ("id", "name", "category", "base_hours", "stacks") if key not in raw]
    if missing:
        problems.append(f"{label} is missing: {', '.join(missing)}")
        return None
    text_fields = {key: raw[key] for key in ("id", "name", "category")}
    for key, value in text_fields.items():
        if not isinstance(value, str) or not value.strip():
            problems.append(f"{label}.{key} must be a non-empty string")
            return None
    stacks = raw["stacks"]
    if not isinstance(stacks, list) or not stacks or not all(isinstance(item, str) for item in stacks):
        problems.append(f"{label}.stacks must be a non-empty list of strings")
        return None
    description = raw.get("description", "")
    return Feature(
        id=str(raw["id"]).strip(),
        name=str(raw["name"]).strip(),
        category=str(raw["category"]).strip(),
        base_hours=_positive_decimal(raw["base_hours"], f"{label}.base_hours", problems),
        description=description if isinstance(description, str) else "",
        stacks=tuple(stacks),
    )


def load_catalog(path: Path) -> Catalog:
    """Load and validate a feature catalog JSON file."""
    if not path.is_file():
        raise EstimatorError(f"feature catalog not found: {path} (set CATALOG_PATH in .env)")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise EstimatorError(f"{path} is not valid JSON: {error.msg} at line {error.lineno}, column {error.colno}") from error
    if not isinstance(data, dict):
        raise EstimatorError(f"{path} must contain a JSON object with 'stack_multipliers' and 'features'")

    problems: list[str] = []
    raw_multipliers = data.get("stack_multipliers")
    multipliers: dict[str, Decimal] = {}
    if not isinstance(raw_multipliers, dict) or not raw_multipliers:
        problems.append("stack_multipliers must be a non-empty object such as {\"nextjs\": 1.0}")
    else:
        for stack, raw_value in raw_multipliers.items():
            multipliers[str(stack)] = _positive_decimal(raw_value, f"stack_multipliers.{stack}", problems)

    raw_features = data.get("features")
    features: dict[str, Feature] = {}
    if not isinstance(raw_features, list) or not raw_features:
        problems.append("features must be a non-empty list")
    else:
        for index, raw_feature in enumerate(raw_features):
            feature = _parse_feature(index, raw_feature, problems)
            if feature is None:
                continue
            if feature.id in features:
                problems.append(f"features[{index}].id {feature.id!r} is a duplicate")
                continue
            unknown = [stack for stack in feature.stacks if stack != ALL_STACKS and stack not in multipliers]
            if multipliers and unknown:
                problems.append(f"features[{index}] ({feature.id}) lists unknown stacks: {', '.join(unknown)}")
            features[feature.id] = feature

    if problems:
        raise ValidationError(str(path), problems)
    version = data.get("version", "unversioned")
    return Catalog(version=str(version), stack_multipliers=multipliers, features=features, path=path)
