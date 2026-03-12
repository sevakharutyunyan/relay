"""Standalone entry point for EngineerCrew.

Run in isolation without the full Flow:
    uv run python -m relay.crews.engineer_crew.main
"""

from __future__ import annotations

import tempfile

from mcp import StdioServerParameters
from crewai_tools import MCPServerAdapter

from .crew import EngineerCrew

_SHELL_SERVER = StdioServerParameters(
    command="python",
    args=["-m", "relay.mcp_servers.shell_server"],
)


def run(
    plan: str = "Add a hello_world() function in src/hello.py with a pytest test.",
    workspace: str = "",
    review_feedback: str = "",
) -> str:
    """Run EngineerCrew and return the test results."""
    if not workspace:
        workspace = tempfile.mkdtemp(prefix="relay_")
    with MCPServerAdapter(_SHELL_SERVER) as shell_tools:
        eng = EngineerCrew()
        eng.shell_tools = list(shell_tools)
        result = eng.crew().kickoff(
            inputs={"plan": plan, "workspace": workspace, "review_feedback": review_feedback}
        )
    return result.raw


if __name__ == "__main__":
    print(run())
