"""Project briefs: the client's requested scope, expressed as catalog features."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .catalog import COMPLEXITY_MULTIPLIERS, Catalog
from .errors import EstimatorError, ValidationError


@dataclass(frozen=True)
class FeatureRequest:
    feature_id: str
    complexity: str
    quantity: int
    notes: str


@dataclass(frozen=True)
class CustomItem:
    """Scope that is not in the catalog, estimated by hand."""

    name: str
    hours: Decimal
    notes: str


@dataclass(frozen=True)
class ProjectBrief:
    client: str
    project: str
    stack: str
    summary: str
    rush: bool
    start_date: date | None
    features: tuple[FeatureRequest, ...]
    custom_items: tuple[CustomItem, ...]
    assumptions: tuple[str, ...]
    out_of_scope: tuple[str, ...]


def _required_text(data: dict[str, Any], key: str, problems: list[str]) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        problems.append(f"'{key}' is required and must be a non-empty string")
        return ""
    return value.strip()


def _optional_text(data: dict[str, Any], key: str, label: str, problems: list[str]) -> str:
    value = data.get(key, "")
    if not isinstance(value, str):
        problems.append(f"{label} must be a string")
        return ""
    return value.strip()


def _text_list(data: dict[str, Any], key: str, problems: list[str]) -> tuple[str, ...]:
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        problems.append(f"'{key}' must be a list of strings")
        return ()
    return tuple(item.strip() for item in value if item.strip())


def _parse_feature_request(index: int, raw: Any, stack: str, catalog: Catalog, problems: list[str]) -> FeatureRequest | None:
    label = f"features[{index}]"
    if isinstance(raw, str):
        raw = {"id": raw}
    if not isinstance(raw, dict):
        problems.append(f"{label} must be a feature id string or an object with an 'id'")
        return None
    feature_id = raw.get("id")
    if not isinstance(feature_id, str) or not feature_id.strip():
        problems.append(f"{label}.id is required")
        return None
    feature_id = feature_id.strip()
    feature = catalog.features.get(feature_id)
    if feature is None:
        problems.append(f"{label}.id {feature_id!r} is not in the catalog (run: python3 src/estimate.py catalog)")
    elif stack and stack in catalog.stack_multipliers and not feature.supports(stack):
        problems.append(f"{label}.id {feature_id!r} is not available for stack {stack!r} (supports: {', '.join(feature.stacks)})")

    complexity = raw.get("complexity", "medium")
    if complexity not in COMPLEXITY_MULTIPLIERS:
        problems.append(f"{label}.complexity must be one of {', '.join(COMPLEXITY_MULTIPLIERS)}, got {complexity!r}")
        complexity = "medium"

    quantity = raw.get("quantity", 1)
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
        problems.append(f"{label}.quantity must be a whole number of at least 1, got {quantity!r}")
        quantity = 1

    return FeatureRequest(
        feature_id=feature_id,
        complexity=str(complexity),
        quantity=quantity,
        notes=_optional_text(raw, "notes", f"{label}.notes", problems),
    )


def _parse_custom_item(index: int, raw: Any, problems: list[str]) -> CustomItem | None:
    label = f"custom_items[{index}]"
    if not isinstance(raw, dict):
        problems.append(f"{label} must be an object with 'name' and 'hours'")
        return None
    name = raw.get("name")
    if not isinstance(name, str) or not name.strip():
        problems.append(f"{label}.name is required")
        return None
    raw_hours = raw.get("hours")
    hours = Decimal(0)
    if isinstance(raw_hours, bool) or not isinstance(raw_hours, (int, float)):
        problems.append(f"{label}.hours must be a number")
    else:
        try:
            hours = Decimal(str(raw_hours))
        except InvalidOperation:
            problems.append(f"{label}.hours must be a number")
        if not hours.is_finite() or hours <= 0:
            problems.append(f"{label}.hours must be greater than 0, got {raw_hours!r}")
    return CustomItem(name=name.strip(), hours=hours, notes=_optional_text(raw, "notes", f"{label}.notes", problems))


def parse_brief(data: Any, catalog: Catalog, source: str = "brief") -> ProjectBrief:
    """Validate brief data against the catalog. Raises ValidationError with every problem found."""
    if not isinstance(data, dict):
        raise ValidationError(source, ["the brief must be a JSON object"])
    problems: list[str] = []

    client = _required_text(data, "client", problems)
    project = _required_text(data, "project", problems)
    stack = _required_text(data, "stack", problems)
    if stack and stack not in catalog.stack_multipliers:
        problems.append(f"'stack' must be one of {', '.join(catalog.stacks)}, got {stack!r}")

    rush = data.get("rush", False)
    if not isinstance(rush, bool):
        problems.append(f"'rush' must be true or false, got {rush!r}")
        rush = False

    start_date: date | None = None
    raw_start = data.get("start_date")
    if raw_start is not None:
        try:
            start_date = date.fromisoformat(str(raw_start))
        except ValueError:
            problems.append(f"'start_date' must be YYYY-MM-DD, got {raw_start!r}")

    raw_features = data.get("features", [])
    raw_custom = data.get("custom_items", [])
    features: list[FeatureRequest] = []
    custom_items: list[CustomItem] = []
    if not isinstance(raw_features, list):
        problems.append("'features' must be a list")
    else:
        for index, raw in enumerate(raw_features):
            request = _parse_feature_request(index, raw, stack, catalog, problems)
            if request is not None:
                features.append(request)
    if not isinstance(raw_custom, list):
        problems.append("'custom_items' must be a list")
    else:
        for index, raw in enumerate(raw_custom):
            item = _parse_custom_item(index, raw, problems)
            if item is not None:
                custom_items.append(item)
    if isinstance(raw_features, list) and isinstance(raw_custom, list) and not raw_features and not raw_custom:
        problems.append("the brief needs at least one entry in 'features' or 'custom_items'")

    summary = _optional_text(data, "summary", "'summary'", problems)
    assumptions = _text_list(data, "assumptions", problems)
    out_of_scope = _text_list(data, "out_of_scope", problems)

    if problems:
        raise ValidationError(source, problems)
    return ProjectBrief(
        client=client,
        project=project,
        stack=stack,
        summary=summary,
        rush=rush,
        start_date=start_date,
        features=tuple(features),
        custom_items=tuple(custom_items),
        assumptions=assumptions,
        out_of_scope=out_of_scope,
    )


def load_brief(path: Path, catalog: Catalog) -> ProjectBrief:
    if not path.is_file():
        raise EstimatorError(f"brief not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise EstimatorError(f"{path} is not valid JSON: {error.msg} at line {error.lineno}, column {error.colno}") from error
    return parse_brief(data, catalog, source=str(path))


def skeleton_brief(client: str, project: str, stack: str, catalog: Catalog) -> dict[str, Any]:
    """A ready-to-edit brief pre-filled with sensible starting features for the stack."""
    starters = ["project-setup", "env-config", "db-schema", "observability", "handoff-docs"]
    if stack == "shopify":
        starters.insert(2, "shopify-oauth")
    else:
        starters.insert(2, "auth-email")
    chosen = [feature_id for feature_id in starters if feature_id in catalog.features and catalog.features[feature_id].supports(stack)]
    return {
        "client": client,
        "project": project,
        "stack": stack,
        "summary": f"{project} for {client}.",
        "start_date": None,
        "rush": False,
        "features": [{"id": feature_id, "complexity": "medium"} for feature_id in chosen],
        "custom_items": [],
        "assumptions": [
            "Client provides brand assets and copy before design starts.",
            "One round of revisions per milestone is included.",
        ],
        "out_of_scope": ["Ongoing hosting costs and third-party subscription fees."],
    }
