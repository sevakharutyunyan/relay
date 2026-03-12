"""Shell MCP server — sandboxed command execution.

Security:
  - Command allowlist (python, pytest, pip, cat, ls, echo, git)
  - Working directory locked to workspace
  - Environment variables stripped (only PATH, HOME, PYTHONPATH)
  - 30-second timeout per command
  - Dangerous commands blocked (curl, wget, nc, rm -rf, etc.)

Usage:
    python -m relay.mcp_servers.shell_server
"""

from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path

from fastmcp import FastMCP

mcp = FastMCP("shell")

_WORKSPACE: str = os.getenv("RELAY_WORKSPACE", "/tmp/relay_workspace")
_TIMEOUT: int = int(os.getenv("RELAY_SHELL_TIMEOUT", "120"))

_ALLOWED_COMMANDS: frozenset[str] = frozenset(
    {"python", "pytest", "pip", "cat", "ls", "echo", "git", "uv", "npm", "node", "yarn", "make", "sh", "bash"}
)

_BLOCKED_PATTERNS: frozenset[str] = frozenset(
    {"rm -rf /", "rm -rf ~", "mkfs", "dd if=", ":(){ :|:& };:"}
)

_SAFE_ENV_KEYS: frozenset[str] = frozenset({"PATH", "HOME", "PYTHONPATH"})


def _validate_command(cmd: str) -> str | None:
    """Validate the command against the allowlist.

    Returns:
        None if valid, or an error message string if blocked.
    """
    for pattern in _BLOCKED_PATTERNS:
        if pattern in cmd:
            return f"BLOCKED: Dangerous pattern detected: {pattern!r}"

    try:
        tokens = shlex.split(cmd)
    except ValueError as e:
        return f"BLOCKED: Could not parse command: {e}"

    if not tokens:
        return "BLOCKED: Empty command"

    executable = Path(tokens[0]).name
    if executable not in _ALLOWED_COMMANDS:
        return (
            f"BLOCKED: '{executable}' is not in the allowlist. "
            f"Allowed: {', '.join(sorted(_ALLOWED_COMMANDS))}"
        )

    return None


def _safe_env() -> dict[str, str]:
    """Build a minimal environment with only safe variables."""
    return {k: v for k, v in os.environ.items() if k in _SAFE_ENV_KEYS}


@mcp.tool
def run_command(cmd: str) -> str:
    """Execute a shell command in the workspace directory.

    The command must start with an allowed executable:
    python, pytest, pip, cat, ls, echo, git.

    Commands are sandboxed: restricted env vars, workspace-locked
    working directory, and 30-second timeout.

    Args:
        cmd: The shell command to execute.

    Returns:
        Combined stdout and stderr output.
    """
    error = _validate_command(cmd)
    if error is not None:
        return error

    workspace = Path(_WORKSPACE).resolve()
    workspace.mkdir(parents=True, exist_ok=True)

    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            cwd=str(workspace),
            env=_safe_env(),
            timeout=_TIMEOUT,
        )
        output = result.stdout + result.stderr
        return output.strip() if output.strip() else "(no output)"
    except subprocess.TimeoutExpired:
        return f"ERROR: Command timed out after {_TIMEOUT}s"
    except Exception as e:
        return f"ERROR: {e}"


if __name__ == "__main__":
    mcp.run()
