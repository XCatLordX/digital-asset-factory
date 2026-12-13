"""The estimation engine: brief + catalog + settings -> priced, phased estimate.

Pipeline (all hours in Decimal to avoid float drift in client-facing numbers):

    build hours   = sum(base_hours x complexity x quantity x stack multiplier) + custom items
    AI savings    = build hours x AI_ACCELERATION_PCT
    dev hours     = build hours - AI savings
    QA            = dev hours x QA_PCT
    PM            = (dev + QA) x PM_PCT
    contingency   = (dev + QA + PM) x CONTINGENCY_PCT
    total         = dev + QA + PM + contingency, rounded UP to whole hours
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from .brief import ProjectBrief
from .catalog import COMPLEXITY_MULTIPLIERS, Catalog
from .config import Settings

TENTH = Decimal("0.1")
CENT = Decimal("0.01")
HUNDRED = Decimal(100)

# Confidence band shown to clients: estimates overrun more often than they underrun.
RANGE_LOW_FACTOR = Decimal("0.90")
RANGE_HIGH_FACTOR = Decimal("1.25")


@dataclass(frozen=True)
class LineEstimate:
    label: str
    category: str
    complexity: str
    quantity: int
    hours: Decimal
    notes: str


@dataclass(frozen=True)
class Milestone:
    name: str
    percent: Decimal
    amount: Decimal


@dataclass(frozen=True)
class Estimate:
    brief: ProjectBrief
    settings: Settings
    catalog_version: str
    generated_on: date
    lines: tuple[LineEstimate, ...]
    build_hours: Decimal
    ai_savings_hours: Decimal
    dev_hours: Decimal
    qa_hours: Decimal
    pm_hours: Decimal
    contingency_hours: Decimal
    total_hours: Decimal
    low_hours: Decimal
    high_hours: Decimal
    rush: bool
    hourly_rate: Decimal
    total_cost: Decimal
    low_cost: Decimal
    high_cost: Decimal
    weeks: int
    end_date: date | None
    valid_until: date
    milestones: tuple[Milestone, ...]


def _hours(value: Decimal) -> Decimal:
    return value.quantize(TENTH, rounding=ROUND_HALF_UP)


def _whole_hours_up(value: Decimal) -> Decimal:
    return value.quantize(Decimal(1), rounding=ROUND_CEILING)


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _milestone_names(count: int) -> list[str]:
    if count == 1:
        return ["Payment on signature"]
    names = ["Deposit on signature"]
    names.extend(f"Milestone {number} acceptance" for number in range(1, count - 1))
    names.append("Final delivery and handoff")
    return names


def build_milestones(total_cost: Decimal, schedule: tuple[Decimal, ...]) -> tuple[Milestone, ...]:
    """Split the total by the payment schedule. The last milestone absorbs rounding cents."""
    names = _milestone_names(len(schedule))
    milestones: list[Milestone] = []
    allocated = Decimal(0)
    for index, (name, percent) in enumerate(zip(names, schedule, strict=True)):
        is_last = index == len(schedule) - 1
        amount = total_cost - allocated if is_last else _money(total_cost * percent / HUNDRED)
        allocated += amount
        milestones.append(Milestone(name=name, percent=percent, amount=amount))
    return tuple(milestones)


def estimate(
    brief: ProjectBrief,
    catalog: Catalog,
    settings: Settings,
    generated_on: date | None = None,
    rate_override: Decimal | None = None,
    force_rush: bool = False,
) -> Estimate:
    today = generated_on or date.today()
    stack_multiplier = catalog.stack_multipliers[brief.stack]

    lines: list[LineEstimate] = []
    for request in brief.features:
        feature = catalog.features[request.feature_id]
        hours = feature.base_hours * COMPLEXITY_MULTIPLIERS[request.complexity] * request.quantity * stack_multiplier
        lines.append(
            LineEstimate(
                label=feature.name,
                category=feature.category,
                complexity=request.complexity,
                quantity=request.quantity,
                hours=_hours(hours),
                notes=request.notes or feature.description,
            )
        )
    for item in brief.custom_items:
        lines.append(
            LineEstimate(label=item.name, category="custom", complexity="custom", quantity=1, hours=_hours(item.hours), notes=item.notes)
        )

    build_hours = sum((line.hours for line in lines), Decimal(0))
    ai_savings = _hours(build_hours * settings.ai_acceleration_pct / HUNDRED)
    dev_hours = build_hours - ai_savings
    qa_hours = _hours(dev_hours * settings.qa_pct / HUNDRED)
    pm_hours = _hours((dev_hours + qa_hours) * settings.pm_pct / HUNDRED)
    contingency = _hours((dev_hours + qa_hours + pm_hours) * settings.contingency_pct / HUNDRED)
    total_hours = _whole_hours_up(dev_hours + qa_hours + pm_hours + contingency)
    low_hours = _whole_hours_up(total_hours * RANGE_LOW_FACTOR)
    high_hours = _whole_hours_up(total_hours * RANGE_HIGH_FACTOR)

    rush = brief.rush or force_rush
    base_rate = rate_override if rate_override is not None else settings.hourly_rate
    hourly_rate = _money(base_rate * settings.rush_multiplier) if rush else _money(base_rate)
    total_cost = _money(total_hours * hourly_rate)

    weekly_capacity = settings.hours_per_week * settings.team_size
    weeks = max(1, int(_whole_hours_up(total_hours / weekly_capacity)))
    end_date = brief.start_date + timedelta(weeks=weeks) if brief.start_date else None

    return Estimate(
        brief=brief,
        settings=settings,
        catalog_version=catalog.version,
        generated_on=today,
        lines=tuple(lines),
        build_hours=build_hours,
        ai_savings_hours=ai_savings,
        dev_hours=dev_hours,
        qa_hours=qa_hours,
        pm_hours=pm_hours,
        contingency_hours=contingency,
        total_hours=total_hours,
        low_hours=low_hours,
        high_hours=high_hours,
        rush=rush,
        hourly_rate=hourly_rate,
        total_cost=total_cost,
        low_cost=_money(low_hours * hourly_rate),
        high_cost=_money(high_hours * hourly_rate),
        weeks=weeks,
        end_date=end_date,
        valid_until=today + timedelta(days=settings.estimate_valid_days),
        milestones=build_milestones(total_cost, settings.payment_schedule),
    )
