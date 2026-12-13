"""Shared test helpers. Tests use only the standard library (unittest)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

PRODUCT_ROOT = Path(__file__).resolve().parents[1]
SRC = PRODUCT_ROOT / "src"
DEMO = PRODUCT_ROOT / "demo-data"
BRIEFS = sorted((DEMO / "briefs").glob("*.json"))

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agency_estimator.config import DEFAULTS  # noqa: E402

# Exactly what dist/<slug>-v1.0.0.zip ships to buyers.
SHIPPED_PATHS = ("src", "demo-data", "README.md", ".env.example")


def clean_env() -> dict[str, str]:
    """The current environment minus any estimator settings, so tests are not affected by the shell."""
    env = {key: value for key, value in os.environ.items() if key not in DEFAULTS}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def run_cli(args: list[str], cwd: Path, env: dict[str, str] | None = None, script: Path | None = None) -> subprocess.CompletedProcess[str]:
    entry = script or SRC / "estimate.py"
    return subprocess.run(
        [sys.executable, str(entry), *args],
        cwd=cwd,
        env=env if env is not None else clean_env(),
        capture_output=True,
        text=True,
        timeout=60,
    )


def fresh_install(destination: Path) -> Path:
    """Simulate a buyer unzipping the product: copy only the shipped files."""
    root = destination / "claude-code-agency-kit"
    root.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    for name in SHIPPED_PATHS:
        source = PRODUCT_ROOT / name
        if source.is_dir():
            shutil.copytree(source, root / name, ignore=ignore)
        elif source.is_file():
            shutil.copy2(source, root / name)
    return root
