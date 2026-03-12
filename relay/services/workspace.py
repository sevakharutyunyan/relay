"""Workspace management — temp directory creation and cleanup."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

def create_workspace() -> str:
    """Create a temporary workspace directory.

    Returns:
        Absolute path to the new workspace.
    """
    return tempfile.mkdtemp(prefix="relay_")


def cleanup_workspace(workspace: str) -> None:
    """Remove the workspace directory and all its contents.

    Args:
        workspace: Absolute path to the workspace to remove.
    """
    path = Path(workspace)
    if path.exists() and path.is_dir():
        shutil.rmtree(workspace)
