"""Output formats: terminal text, Markdown, JSON, CSV and a full Statement of Work."""

from __future__ import annotations

import csv
import io
import json
import re
from decimal import Decimal
from pathlib import Path
from string import Template
from typing import Any

from .engine import Estimate

SOW_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "sow.md"

CURRENCY_SYMBOLS: dict[str, str] = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "CAD": "CA$",
    "AUD": "A$",
    "NZD": "NZ$",
    "JPY": "¥",
    "INR": "₹",
    "SGD": "S$",
    "TWD": "NT$",
}

STACK_LABELS: dict[str, str] = {
    "nextjs": "Next.js (TypeScript, React)",
    "fastapi": "Python FastAPI",
    "shopify": "Shopify app (Remix, Polaris, Shopify APIs)",
}

FORMATS = ("text", "markdown", "json", "csv", "sow")


def money(amount: Decimal, currency: str) -> str:
    symbol = CURRENCY_SYMBOLS.get(currency)
    formatted = f"{amount:,.2f}"
    return f"{symbol}{formatted}" if symbol else f"{formatted} {currency}"


def hours(value: Decimal) -> str:
    """Render hours without a trailing .0 for whole numbers."""
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def reference(estimate: Estimate) -> str:
    """A stable quote reference such as EST-20261213-BRIGHTLINE."""
    slug = re.sub(r"[^A-Z0-9]+", "-", estimate.brief.client.upper()).strip("-")[:20] or "CLIENT"
    return f"EST-{estimate.generated_on:%Y%m%d}-{slug}"


def _bullets(items: tuple[str, ...], fallback: str) -> str:
    return "\n".join(f"- {item}" for item in items) if items else f"- {fallback}"


def render_text(estimate: Estimate) -> str:
    brief = estimate.brief
    currency = estimate.settings.currency
    width = max([len(line.label) for line in estimate.lines] + [24])
    lines = [
        f"{brief.project} — {brief.client}",
        f"Stack: {STACK_LABELS.get(brief.stack, brief.stack)}   Ref: {reference(estimate)}",
        "",
        f"{'Deliverable'.ljust(width)}  {'Complexity':<10}  {'Qty':>3}  {'Hours':>7}",
        f"{'-' * width}  {'-' * 10}  {'-' * 3}  {'-' * 7}",
    ]
    for line in estimate.lines:
        lines.append(f"{line.label.ljust(width)}  {line.complexity:<10}  {line.quantity:>3}  {hours(line.hours):>7}")
    summary_rows = [
        ("Build hours", hours(estimate.build_hours)),
        (f"AI efficiency (-{estimate.settings.ai_acceleration_pct}%)", f"-{hours(estimate.ai_savings_hours)}"),
        (f"QA ({estimate.settings.qa_pct}%)", hours(estimate.qa_hours)),
        (f"Project management ({estimate.settings.pm_pct}%)", hours(estimate.pm_hours)),
        (f"Contingency ({estimate.settings.contingency_pct}%)", hours(estimate.contingency_hours)),
        ("TOTAL HOURS", hours(estimate.total_hours)),
    ]
    lines.append("")
    lines.extend(f"{label:<34} {value:>9}" for label, value in summary_rows)
    rate_note = " (rush)" if estimate.rush else ""
    lines.extend(
        [
            "",
            f"Hourly rate:      {money(estimate.hourly_rate, currency)}{rate_note}",
            f"Fixed fee:        {money(estimate.total_cost, currency)}",
            f"Expected range:   {money(estimate.low_cost, currency)} – {money(estimate.high_cost, currency)}"
            f"  ({hours(estimate.low_hours)}–{hours(estimate.high_hours)} h)",
            f"Timeline:         {estimate.weeks} week(s) at {hours(estimate.settings.hours_per_week)} h/week"
            f" x {estimate.settings.team_size} developer(s)",
            "",
            "Payment schedule:",
        ]
    )
    lines.extend(f"  {m.name:<30} {hours(m.percent):>4}%  {money(m.amount, currency):>14}" for m in estimate.milestones)
    return "\n".join(lines) + "\n"


def render_markdown(estimate: Estimate) -> str:
    brief = estimate.brief
    currency = estimate.settings.currency
    out = [
        f"# Estimate: {brief.project}",
        "",
        f"**Client:** {brief.client}  ",
        f"**Stack:** {STACK_LABELS.get(brief.stack, brief.stack)}  ",
        f"**Reference:** {reference(estimate)}  ",
        f"**Valid until:** {estimate.valid_until.isoformat()}",
        "",
        "| Deliverable | Category | Complexity | Qty | Hours |",
        "|---|---|---|---:|---:|",
    ]
    out.extend(
        f"| {line.label} | {line.category} | {line.complexity} | {line.quantity} | {hours(line.hours)} |" for line in estimate.lines
    )
    out.extend(
        [
            "",
            "| Summary | Hours |",
            "|---|---:|",
            f"| Build | {hours(estimate.build_hours)} |",
            f"| AI efficiency saving | −{hours(estimate.ai_savings_hours)} |",
            f"| QA | {hours(estimate.qa_hours)} |",
            f"| Project management | {hours(estimate.pm_hours)} |",
            f"| Contingency | {hours(estimate.contingency_hours)} |",
            f"| **Total** | **{hours(estimate.total_hours)}** |",
            "",
            f"**Fixed fee:** {money(estimate.total_cost, currency)} at {money(estimate.hourly_rate, currency)}/h  ",
            f"**Expected range:** {money(estimate.low_cost, currency)} – {money(estimate.high_cost, currency)}  ",
            f"**Timeline:** {estimate.weeks} week(s)",
            "",
        ]
    )
    return "\n".join(out)


def to_dict(estimate: Estimate) -> dict[str, Any]:
    brief = estimate.brief

    def num(value: Decimal) -> float:
        return float(value)

    return {
        "reference": reference(estimate),
        "generated_on": estimate.generated_on.isoformat(),
        "valid_until": estimate.valid_until.isoformat(),
        "catalog_version": estimate.catalog_version,
        "client": brief.client,
        "project": brief.project,
        "stack": brief.stack,
        "rush": estimate.rush,
        "currency": estimate.settings.currency,
        "lines": [
            {
                "label": line.label,
                "category": line.category,
                "complexity": line.complexity,
                "quantity": line.quantity,
                "hours": num(line.hours),
                "notes": line.notes,
            }
            for line in estimate.lines
        ],
        "hours": {
            "build": num(estimate.build_hours),
            "ai_savings": num(estimate.ai_savings_hours),
            "dev": num(estimate.dev_hours),
            "qa": num(estimate.qa_hours),
            "pm": num(estimate.pm_hours),
            "contingency": num(estimate.contingency_hours),
            "total": num(estimate.total_hours),
            "low": num(estimate.low_hours),
            "high": num(estimate.high_hours),
        },
        "pricing": {
            "hourly_rate": num(estimate.hourly_rate),
            "total": num(estimate.total_cost),
            "low": num(estimate.low_cost),
            "high": num(estimate.high_cost),
        },
        "timeline": {
            "weeks": estimate.weeks,
            "start_date": brief.start_date.isoformat() if brief.start_date else None,
            "end_date": estimate.end_date.isoformat() if estimate.end_date else None,
        },
        "milestones": [{"name": m.name, "percent": num(m.percent), "amount": num(m.amount)} for m in estimate.milestones],
    }


def render_json(estimate: Estimate) -> str:
    return json.dumps(to_dict(estimate), indent=2, ensure_ascii=False) + "\n"


def render_csv(estimate: Estimate) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["label", "category", "complexity", "quantity", "hours", "notes"])
    for line in estimate.lines:
        writer.writerow([line.label, line.category, line.complexity, line.quantity, hours(line.hours), line.notes])
    writer.writerow(["TOTAL (incl. QA, PM, contingency)", "", "", "", hours(estimate.total_hours), ""])
    return buffer.getvalue()


def render_sow(estimate: Estimate, template_path: Path = SOW_TEMPLATE_PATH) -> str:
    brief = estimate.brief
    settings = estimate.settings
    currency = settings.currency
    scope_rows = "\n".join(
        f"| {index} | **{line.label}** — {line.notes} | {line.complexity} | {line.quantity} | {hours(line.hours)} |"
        for index, line in enumerate(estimate.lines, start=1)
    )
    milestone_rows = "\n".join(f"| {m.name} | {hours(m.percent)}% | {money(m.amount, currency)} |" for m in estimate.milestones)
    values = {
        "project": brief.project,
        "client": brief.client,
        "agency_name": settings.agency_name,
        "agency_email": settings.agency_email,
        "reference": reference(estimate),
        "generated_on": estimate.generated_on.isoformat(),
        "valid_until": estimate.valid_until.isoformat(),
        "summary": brief.summary or f"{brief.project} for {brief.client}.",
        "stack_label": STACK_LABELS.get(brief.stack, brief.stack),
        "scope_rows": scope_rows,
        "ai_pct": hours(settings.ai_acceleration_pct),
        "build_hours": hours(estimate.build_hours),
        "ai_savings_hours": hours(estimate.ai_savings_hours),
        "qa_hours": hours(estimate.qa_hours),
        "pm_hours": hours(estimate.pm_hours),
        "contingency_hours": hours(estimate.contingency_hours),
        "total_hours": hours(estimate.total_hours),
        "assumptions": _bullets(brief.assumptions, "No additional assumptions."),
        "out_of_scope": _bullets(brief.out_of_scope, "Anything not listed in Section 2."),
        "weeks": str(estimate.weeks),
        "start_date": brief.start_date.isoformat() if brief.start_date else "To be agreed on signature",
        "end_date": estimate.end_date.isoformat() if estimate.end_date else f"{estimate.weeks} week(s) after start",
        "hourly_rate": money(estimate.hourly_rate, currency),
        "rush_note": " (priority scheduling rate)" if estimate.rush else "",
        "total_cost": money(estimate.total_cost, currency),
        "low_cost": money(estimate.low_cost, currency),
        "high_cost": money(estimate.high_cost, currency),
        "milestone_rows": milestone_rows,
    }
    return Template(template_path.read_text(encoding="utf-8")).substitute(values)


def render(estimate: Estimate, output_format: str) -> str:
    renderers = {
        "text": render_text,
        "markdown": render_markdown,
        "json": render_json,
        "csv": render_csv,
        "sow": render_sow,
    }
    return renderers[output_format](estimate)
