"""Settings loading: built-in defaults < .env file < real environment variables.

The defaults mirror `.env.example`, so the estimator works immediately after
unzipping even before the buyer creates a `.env` file.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .errors import EstimatorError, ValidationError

# src/agency_estimator/config.py -> parents[2] is the product root (where .env lives).
PRODUCT_ROOT = Path(__file__).resolve().parents[2]

DEFAULTS: dict[str, str] = {
    "AGENCY_NAME": "Acme Dev Studio",
    "AGENCY_EMAIL": "hello@acmedev.example",
    "HOURLY_RATE": "120",
    "CURRENCY": "USD",
    "AI_ACCELERATION_PCT": "20",
    "QA_PCT": "20",
    "PM_PCT": "12",
    "CONTINGENCY_PCT": "15",
    "RUSH_MULTIPLIER": "1.5",
    "HOURS_PER_WEEK": "30",
    "TEAM_SIZE": "1",
    "PAYMENT_SCHEDULE": "30,40,30",
    "ESTIMATE_VALID_DAYS": "30",
    "CATALOG_PATH": "demo-data/feature-catalog.json",
}


@dataclass(frozen=True)
class Settings:
    """Validated estimator settings. Percentages are stored as 0-100 values."""

    agency_name: str
    agency_email: str
    hourly_rate: Decimal
    currency: str
    ai_acceleration_pct: Decimal
    qa_pct: Decimal
    pm_pct: Decimal
    contingency_pct: Decimal
    rush_multiplier: Decimal
    hours_per_week: Decimal
    team_size: int
    payment_schedule: tuple[Decimal, ...]
    estimate_valid_days: int
    catalog_path: Path
    env_file: Path | None


def parse_env_file(text: str, source: str = ".env") -> dict[str, str]:
    """Parse dotenv syntax: KEY=VALUE, optional `export`, quotes and `#` comments."""
    values: dict[str, str] = {}
    problems: list[str] = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        key, separator, value = line.partition("=")
        key = key.strip()
        if not separator or not key:
            problems.append(f"line {line_number}: expected KEY=VALUE, got {raw_line.strip()!r}")
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        elif " #" in value:
            # Unquoted values may carry a trailing comment: KEY=10  # note
            value = value.split(" #", 1)[0].rstrip()
        values[key] = value
    if problems:
        raise ValidationError(source, problems)
    return values


def find_env_file(explicit: Path | None, cwd: Path) -> Path | None:
    """Return the .env file to load: an explicit path, ./.env, or <product>/.env."""
    if explicit is not None:
        if not explicit.is_file():
            raise EstimatorError(f"env file not found: {explicit}")
        return explicit
    for candidate in (cwd / ".env", PRODUCT_ROOT / ".env"):
        if candidate.is_file():
            return candidate
    return None


def resolve_data_path(raw: str, cwd: Path) -> Path:
    """Resolve a relative path against the working directory, then the product root."""
    path = Path(raw).expanduser()
    if path.is_absolute():
        return path
    from_cwd = cwd / path
    if from_cwd.exists():
        return from_cwd
    return PRODUCT_ROOT / path


def _decimal(
    values: Mapping[str, str],
    key: str,
    problems: list[str],
    minimum: Decimal,
    maximum: Decimal | None = None,
    exclusive_minimum: bool = False,
) -> Decimal:
    raw = values[key]
    try:
        number = Decimal(raw)
    except InvalidOperation:
        problems.append(f"{key} must be a number, got {raw!r}")
        return minimum
    if not number.is_finite():
        problems.append(f"{key} must be a finite number, got {raw!r}")
        return minimum
    too_low = number <= minimum if exclusive_minimum else number < minimum
    if too_low:
        comparison = "greater than" if exclusive_minimum else "at least"
        problems.append(f"{key} must be {comparison} {minimum}, got {raw}")
    if maximum is not None and number > maximum:
        problems.append(f"{key} must be at most {maximum}, got {raw}")
    return number


def _integer(values: Mapping[str, str], key: str, problems: list[str], minimum: int) -> int:
    raw = values[key]
    try:
        number = int(raw)
    except ValueError:
        problems.append(f"{key} must be a whole number, got {raw!r}")
        return minimum
    if number < minimum:
        problems.append(f"{key} must be at least {minimum}, got {raw}")
    return number


def _payment_schedule(raw: str, problems: list[str]) -> tuple[Decimal, ...]:
    parts = [part.strip() for part in raw.split(",") if part.strip()]
    try:
        schedule = tuple(Decimal(part) for part in parts)
    except InvalidOperation:
        problems.append(f"PAYMENT_SCHEDULE must be comma-separated percentages, got {raw!r}")
        return (Decimal(100),)
    if not schedule:
        problems.append("PAYMENT_SCHEDULE must contain at least one percentage")
        return (Decimal(100),)
    if any(not part.is_finite() or part <= 0 for part in schedule):
        problems.append(f"PAYMENT_SCHEDULE percentages must all be positive, got {raw!r}")
    elif sum(schedule) != 100:
        problems.append(f"PAYMENT_SCHEDULE must add up to 100, got {sum(schedule)} from {raw!r}")
    return schedule


def load_settings(
    env_file: Path | None = None,
    environ: Mapping[str, str] | None = None,
    cwd: Path | None = None,
) -> Settings:
    """Load and validate settings. Raises ValidationError listing every bad value."""
    environment = os.environ if environ is None else environ
    working_dir = Path.cwd() if cwd is None else cwd

    values = dict(DEFAULTS)
    loaded_from = find_env_file(env_file, working_dir)
    if loaded_from is not None:
        values.update(parse_env_file(loaded_from.read_text(encoding="utf-8"), str(loaded_from)))
    for key in DEFAULTS:
        if key in environment:
            values[key] = environment[key]

    problems: list[str] = []
    zero = Decimal(0)
    hundred = Decimal(100)

    currency = values["CURRENCY"].strip().upper()
    if len(currency) != 3 or not currency.isalpha():
        problems.append(f"CURRENCY must be a 3-letter ISO code such as USD, got {values['CURRENCY']!r}")
    agency_name = values["AGENCY_NAME"].strip()
    if not agency_name:
        problems.append("AGENCY_NAME must not be empty")

    settings = Settings(
        agency_name=agency_name,
        agency_email=values["AGENCY_EMAIL"].strip(),
        hourly_rate=_decimal(values, "HOURLY_RATE", problems, zero, exclusive_minimum=True),
        currency=currency,
        ai_acceleration_pct=_decimal(values, "AI_ACCELERATION_PCT", problems, zero, Decimal(90)),
        qa_pct=_decimal(values, "QA_PCT", problems, zero, hundred),
        pm_pct=_decimal(values, "PM_PCT", problems, zero, hundred),
        contingency_pct=_decimal(values, "CONTINGENCY_PCT", problems, zero, hundred),
        rush_multiplier=_decimal(values, "RUSH_MULTIPLIER", problems, Decimal(1), Decimal(5)),
        hours_per_week=_decimal(values, "HOURS_PER_WEEK", problems, zero, Decimal(80), exclusive_minimum=True),
        team_size=_integer(values, "TEAM_SIZE", problems, 1),
        payment_schedule=_payment_schedule(values["PAYMENT_SCHEDULE"], problems),
        estimate_valid_days=_integer(values, "ESTIMATE_VALID_DAYS", problems, 1),
        catalog_path=resolve_data_path(values["CATALOG_PATH"], working_dir),
        env_file=loaded_from,
    )
    if problems:
        raise ValidationError(f"configuration ({loaded_from or 'defaults'})", problems)
    return settings
