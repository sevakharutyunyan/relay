"""Filesystem MCP server — read, write, and list files within a workspace.

All paths are validated to be within the workspace root to prevent
path traversal attacks.

Usage:
    python -m relay.mcp_servers.filesystem_server
"""

from __future__ import annotations

import os
from pathlib import Path

from fastmcp import FastMCP

mcp = FastMCP("filesystem")

# Workspace root is set via environment variable at server startup.
_WORKSPACE: str = os.getenv("RELAY_WORKSPACE", "/tmp/relay_workspace")


def _safe_path(path: str) -> Path:
    """Resolve *path* and ensure it lives inside the workspace.

    Raises:
        ValueError: If the resolved path escapes the workspace root.
    """
    workspace = Path(_WORKSPACE).resolve()
    resolved = (workspace / path).resolve()
    if not str(resolved).startswith(str(workspace)):
        raise ValueError(f"Path traversal blocked: {path!r} resolves outside workspace")
    return resolved


@mcp.tool
def read_file(path: str) -> str:
    """Read the contents of a file within the workspace.

    Args:
        path: Relative path from the workspace root.

    Returns:
        The file contents as a string.
    """
    target = _safe_path(path)
    if not target.exists():
        return f"ERROR: File not found: {path}"
    if not target.is_file():
        return f"ERROR: Not a file: {path}"
    return target.read_text(encoding="utf-8")


@mcp.tool
def write_file(path: str, content: str) -> str:
    """Write content to a file within the workspace. Creates parent dirs if needed.

    Args:
        path: Relative path from the workspace root.
        content: The text content to write.

    Returns:
        Confirmation message.
    """
    target = _safe_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"OK: Wrote {len(content)} chars to {path}"


@mcp.tool
def list_dir(path: str = ".") -> str:
    """List files and directories within a workspace directory.

    Args:
        path: Relative path from the workspace root. Defaults to root.

    Returns:
        Newline-separated list of entries with type indicators (/ for dirs).
    """
    target = _safe_path(path)
    if not target.exists():
        return f"ERROR: Directory not found: {path}"
    if not target.is_dir():
        return f"ERROR: Not a directory: {path}"
    entries: list[str] = []
    for entry in sorted(target.iterdir()):
        name = entry.name + ("/" if entry.is_dir() else "")
        entries.append(name)
    return "\n".join(entries) if entries else "(empty directory)"


if __name__ == "__main__":
    mcp.run()
