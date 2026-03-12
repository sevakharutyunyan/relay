"""Notion MCP server — wraps the Notion API via the `notion-client` Python library.

Exposes tools for reading tasks, listing tasks by status, adding comments,
and updating task status.

Usage:
    python -m relay.mcp_servers.notion_server
"""

from __future__ import annotations

import json
import os

from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("notion")

_NOTION_API_TOKEN: str = os.getenv("NOTION_API_TOKEN", "")
_NOTION_DATABASE_ID: str = os.getenv("NOTION_DATABASE_ID", "")
_NOTION_READY_STATUS: str = os.getenv("RELAY_NOTION_READY_STATUS", "Ready for AI")
_NOTION_STATUS_PROPERTY: str = os.getenv("RELAY_NOTION_STATUS_PROPERTY", "Status")


def _get_client():
    """Lazy-init the Notion client."""
    from notion_client import Client

    return Client(auth=_NOTION_API_TOKEN)


def _get_data_source_id(client) -> str:
    """Get the first data source ID from the database."""
    db = client.databases.retrieve(database_id=_NOTION_DATABASE_ID)
    data_sources = db.get("data_sources", [])
    if data_sources:
        return data_sources[0]["id"]
    return _NOTION_DATABASE_ID


def _extract_title(properties: dict) -> str:
    """Extract the title text from a Notion page's properties."""
    for prop in properties.values():
        if prop.get("type") == "title":
            title_items = prop.get("title", [])
            return "".join(item.get("plain_text", "") for item in title_items)
    return ""


def _extract_rich_text(properties: dict, name: str) -> str:
    """Extract plain text from a rich_text property."""
    prop = properties.get(name, {})
    items = prop.get("rich_text", [])
    return "".join(item.get("plain_text", "") for item in items)


def _extract_status(properties: dict) -> str:
    """Extract the status name from a Status property."""
    prop = properties.get(_NOTION_STATUS_PROPERTY, {})
    status = prop.get("status")
    if status:
        return status.get("name", "")
    return ""


def _extract_page_content(client, page_id: str) -> str:
    """Read all paragraph blocks from a page and concatenate their text."""
    blocks = client.blocks.children.list(block_id=page_id)
    parts: list[str] = []
    for block in blocks.get("results", []):
        block_type = block.get("type", "")
        block_data = block.get(block_type, {})
        rich_text = block_data.get("rich_text", [])
        text = "".join(item.get("plain_text", "") for item in rich_text)
        if text:
            parts.append(text)
    return "\n".join(parts)


@mcp.tool
def get_task(task_id: str) -> str:
    """Read a Notion page (task) and return its details as JSON.

    Args:
        task_id: The Notion page ID (UUID).

    Returns:
        JSON string with task_id, title, description, status, and acceptance_criteria.
    """
    try:
        client = _get_client()
        page = client.pages.retrieve(page_id=task_id)
        properties = page.get("properties", {})

        title = _extract_title(properties)
        status = _extract_status(properties)
        acceptance_criteria = _extract_rich_text(properties, "Acceptance Criteria")
        description = _extract_page_content(client, task_id)

        return json.dumps(
            {
                "task_id": task_id,
                "title": title,
                "description": description,
                "status": status,
                "acceptance_criteria": acceptance_criteria,
            }
        )
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool
def list_tasks(
    status: str = "",
    project: str = "",
) -> str:
    """List Notion database pages matching a status filter.

    Args:
        status: Filter by status name. Defaults to 'Ready for AI'.
        project: Unused (kept for interface compatibility).

    Returns:
        JSON array of page IDs.
    """
    status = status or _NOTION_READY_STATUS
    try:
        client = _get_client()
        data_source_id = _get_data_source_id(client)
        response = client.data_sources.query(
            data_source_id=data_source_id,
            filter={
                "property": _NOTION_STATUS_PROPERTY,
                "status": {"equals": status},
            },
        )
        page_ids = [page["id"] for page in response.get("results", [])]
        return json.dumps(page_ids)
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool
def update_task(task_id: str, comment: str) -> str:
    """Add a comment to a Notion page.

    Args:
        task_id: The Notion page ID (UUID).
        comment: The comment text to add.

    Returns:
        Confirmation or error message.
    """
    try:
        client = _get_client()
        client.comments.create(
            parent={"page_id": task_id},
            rich_text=[{"type": "text", "text": {"content": comment}}],
        )
        return json.dumps({"status": "ok", "task_id": task_id})
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool
def transition_task(task_id: str, status: str) -> str:
    """Update a Notion page's Status property.

    Args:
        task_id: The Notion page ID (UUID).
        status: Target status name (e.g., 'In Progress', 'Done').

    Returns:
        Confirmation or error message.
    """
    try:
        client = _get_client()
        client.pages.update(
            page_id=task_id,
            properties={
                _NOTION_STATUS_PROPERTY: {"status": {"name": status}},
            },
        )
        return json.dumps({"status": "ok", "task_id": task_id, "new_status": status})
    except Exception as e:
        return json.dumps({"error": str(e)})


if __name__ == "__main__":
    mcp.run()
