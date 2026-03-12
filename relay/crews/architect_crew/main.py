"""Standalone entry point for ArchitectCrew.

Run in isolation without the full Flow:
    uv run python -m relay.crews.architect_crew.main
"""

from __future__ import annotations

import tempfile

from relay.tools.deepwiki import deepwiki_adapter

from .crew import ArchitectCrew


def run(
    task: str = "Add a hello_world() function with a pytest test.",
    workspace: str = "",
) -> str:
    """Run ArchitectCrew and return the markdown plan."""
    if not workspace:
        workspace = tempfile.mkdtemp(prefix="relay_")
    with deepwiki_adapter() as dw_tools:
        crew = ArchitectCrew()
        crew.deepwiki_tools = dw_tools
        result = crew.crew().kickoff(inputs={"task": task, "workspace": workspace})
    return result.raw


if __name__ == "__main__":
    print(run())
