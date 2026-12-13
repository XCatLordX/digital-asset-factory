"""Command-line interface.

    python3 src/estimate.py estimate demo-data/briefs/saas-mvp-nextjs.json
    python3 src/estimate.py estimate BRIEF --format sow --output sow.md
    python3 src/estimate.py validate demo-data/briefs/*.json
    python3 src/estimate.py catalog --stack shopify
    python3 src/estimate.py new-brief --client "Acme" --project "Portal" --stack nextjs -o brief.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import __version__
from .brief import load_brief, skeleton_brief
from .catalog import Catalog, load_catalog
from .config import Settings, load_settings
from .engine import estimate
from .errors import EstimatorError
from .render import FORMATS, hours, render


def _positive_decimal_arg(raw: str) -> Decimal:
    try:
        value = Decimal(raw)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError(f"expected a number, got {raw!r}") from error
    if not value.is_finite() or value <= 0:
        raise argparse.ArgumentTypeError(f"expected a number greater than 0, got {raw!r}")
    return value


def _date_arg(raw: str) -> date:
    try:
        return date.fromisoformat(raw)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"expected YYYY-MM-DD, got {raw!r}") from error


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="estimate.py",
        description="Turn a client project brief into a priced estimate and Statement of Work.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--env", type=Path, help="path to a .env file (default: ./.env, then the kit's .env)")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    run = commands.add_parser("estimate", help="price a project brief")
    run.add_argument("brief", type=Path, help="path to a brief JSON file")
    run.add_argument("-f", "--format", choices=FORMATS, default="text", help="output format (default: text)")
    run.add_argument("-o", "--output", type=Path, help="write to this file instead of the terminal")
    run.add_argument("--rate", type=_positive_decimal_arg, help="override HOURLY_RATE for this quote")
    run.add_argument("--rush", action="store_true", help="apply RUSH_MULTIPLIER even if the brief does not request it")
    run.add_argument("--as-of", type=_date_arg, help="issue date for the quote (default: today)")

    validate = commands.add_parser("validate", help="check one or more briefs without pricing them")
    validate.add_argument("briefs", type=Path, nargs="+", help="brief JSON files")

    catalog = commands.add_parser("catalog", help="list features you can put in a brief")
    catalog.add_argument("--category", help="only show this category")
    catalog.add_argument("--stack", help="only show features available for this stack")
    catalog.add_argument("-f", "--format", choices=("text", "json"), default="text")

    new = commands.add_parser("new-brief", help="create a starter brief to edit")
    new.add_argument("--client", required=True, help="client name")
    new.add_argument("--project", required=True, help="project name")
    new.add_argument("--stack", required=True, help="nextjs, fastapi or shopify (see: catalog)")
    new.add_argument("-o", "--output", type=Path, help="write to this file instead of the terminal")
    new.add_argument("--force", action="store_true", help="overwrite --output if it already exists")
    return parser


def _write(text: str, output: Path | None, force: bool = True) -> None:
    if output is None:
        sys.stdout.write(text)
        return
    if output.exists() and not force:
        raise EstimatorError(f"{output} already exists (use --force to overwrite)")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    print(f"Wrote {output}", file=sys.stderr)


def _cmd_estimate(args: argparse.Namespace, settings: Settings, catalog: Catalog) -> int:
    brief = load_brief(args.brief, catalog)
    result = estimate(brief, catalog, settings, generated_on=args.as_of, rate_override=args.rate, force_rush=args.rush)
    _write(render(result, args.format), args.output)
    return 0


def _cmd_validate(args: argparse.Namespace, catalog: Catalog) -> int:
    failures = 0
    for path in args.briefs:
        try:
            brief = load_brief(path, catalog)
        except EstimatorError as error:
            failures += 1
            print(f"FAIL {error}", file=sys.stderr)
            continue
        item_count = len(brief.features) + len(brief.custom_items)
        print(f"OK   {path} ({brief.client} / {brief.project}, {item_count} line items)")
    return 1 if failures else 0


def _cmd_catalog(args: argparse.Namespace, catalog: Catalog) -> int:
    if args.stack is not None and args.stack not in catalog.stack_multipliers:
        raise EstimatorError(f"unknown stack {args.stack!r}; choose from: {', '.join(catalog.stacks)}")
    if args.category is not None and args.category not in catalog.categories:
        raise EstimatorError(f"unknown category {args.category!r}; choose from: {', '.join(catalog.categories)}")
    features = catalog.filter(category=args.category, stack=args.stack)
    if args.format == "json":
        payload = [
            {
                "id": f.id,
                "name": f.name,
                "category": f.category,
                "base_hours": float(f.base_hours),
                "stacks": list(f.stacks),
                "description": f.description,
            }
            for f in features
        ]
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
        return 0
    id_width = max([len(f.id) for f in features] + [2])
    current_category = ""
    for feature in sorted(features, key=lambda f: (f.category, f.id)):
        if feature.category != current_category:
            current_category = feature.category
            print(f"\n[{current_category}]")
        print(f"  {feature.id.ljust(id_width)}  {hours(feature.base_hours):>5} h  {feature.name}")
    print(f"\n{len(features)} feature(s). Stacks: {', '.join(catalog.stacks)}. Complexity: low x0.75, medium x1.0, high x1.5.")
    return 0


def _cmd_new_brief(args: argparse.Namespace, catalog: Catalog) -> int:
    if args.stack not in catalog.stack_multipliers:
        raise EstimatorError(f"unknown stack {args.stack!r}; choose from: {', '.join(catalog.stacks)}")
    brief = skeleton_brief(args.client.strip(), args.project.strip(), args.stack, catalog)
    _write(json.dumps(brief, indent=2) + "\n", args.output, force=args.force)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings(env_file=args.env)
        catalog = load_catalog(settings.catalog_path)
        if args.command == "estimate":
            return _cmd_estimate(args, settings, catalog)
        if args.command == "validate":
            return _cmd_validate(args, catalog)
        if args.command == "catalog":
            return _cmd_catalog(args, catalog)
        return _cmd_new_brief(args, catalog)
    except EstimatorError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except BrokenPipeError:
        # Output piped into `head` or similar; not an error for the user.
        return 0
