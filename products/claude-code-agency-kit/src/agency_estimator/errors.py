"""Error types surfaced to the CLI as clean, actionable messages."""

from __future__ import annotations


class EstimatorError(Exception):
    """A user-facing error: bad input, bad config or a missing file."""


class ValidationError(EstimatorError):
    """One or more validation problems, reported together so users fix them in one pass."""

    def __init__(self, source: str, problems: list[str]) -> None:
        self.source = source
        self.problems = problems
        bullet_list = "\n".join(f"  - {problem}" for problem in problems)
        super().__init__(f"{source} has {len(problems)} problem(s):\n{bullet_list}")
