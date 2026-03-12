"""Click CLI — run the relay pipeline for a single Notion task."""

from __future__ import annotations

import click


@click.group()
def cli() -> None:
    """Relay — AI Dev Relay. Notion to merged PR, fully automated."""


@cli.command()
@click.argument("task_id")
def run(task_id: str) -> None:
    """Run the full pipeline for a Notion task.

    TASK_ID is the Notion page UUID.
    """
    from relay.main import RelayFlow

    flow = RelayFlow()
    flow.kickoff(inputs={"task_id": task_id})


@cli.command(name="list")
@click.option("--status", default="", help="Filter by Notion status.")
def list_tasks(status: str) -> None:
    """List Notion tasks matching a status filter."""
    import json

    from relay.mcp_servers.notion_server import list_tasks as notion_list

    tasks = json.loads(notion_list(status=status))

    if isinstance(tasks, dict) and "error" in tasks:
        click.echo(f"Error: {tasks['error']}", err=True)
        raise SystemExit(1)

    if not tasks:
        click.echo("No tasks found.")
        return

    for task_id in tasks:
        click.echo(task_id)
