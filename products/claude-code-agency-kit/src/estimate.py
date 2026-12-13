#!/usr/bin/env python3
"""Entry point for the Agency Estimator. Run: python3 src/estimate.py --help"""

from __future__ import annotations

import sys
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("Agency Estimator needs Python 3.11 or newer (found %d.%d)." % sys.version_info[:2])

# Make the bundled package importable no matter which directory the script is run from.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from agency_estimator.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
