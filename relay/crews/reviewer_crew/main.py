"""Standalone entry point for ReviewerCrew.

Run in isolation without the full Flow:
    uv run python -m relay.crews.reviewer_crew.main
"""

from __future__ import annotations

import tempfile

from relay.tools.deepwiki import deepwiki_adapter

from .crew import ReviewVerdict, ReviewerCrew


def run(
    plan: str = "Add a hello_world() function with a pytest test.",
    workspace: str = "",
) -> ReviewVerdict:
    """Run ReviewerCrew and return the verdict."""
    if not workspace:
        workspace = tempfile.mkdtemp(prefix="relay_")
    with deepwiki_adapter() as dw_tools:
        rev = ReviewerCrew()
        rev.deepwiki_tools = dw_tools
        result = rev.crew().kickoff(inputs={"plan": plan, "workspace": workspace})
    return result.pydantic  # type: ignore[return-value]


if __name__ == "__main__":
    verdict = run()
    print(verdict)
