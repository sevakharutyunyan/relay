"""Click CLI — manual trigger and watch mode."""

from __future__ import annotations

import time

import click

from relay.config import DEFAULT_POLL_INTERVAL, log


@click.command()
@click.argument("task_id", required=False)
@click.option("--watch", is_flag=True, help="Poll Jira for 'Ready for AI' tasks.")
@click.option(
    "--poll-interval",
    default=DEFAULT_POLL_INTERVAL,
    show_default=True,
    help="Seconds between polls in watch mode.",
)
@click.option(
    "--max-revisions",
    default=3,
    show_default=True,
    help="Max code→test→review revision rounds.",
)
@click.option("--dry-run", is_flag=True, help="Plan only, skip PR and merge.")
@click.option(
    "--demo",
    is_flag=True,
    help="Demo mode — mock Jira/GitHub, no real API calls.",
)
@click.option(
    "--keep-workspace",
    is_flag=True,
    help="Keep temp workspace after run.",
)
def main(
    task_id: str | None,
    watch: bool,
    poll_interval: int,
    max_revisions: int,
    dry_run: bool,
    demo: bool,
    keep_workspace: bool,
) -> None:
    """Relay — AI Dev Relay. Jira to merged PR, fully automated."""
    from relay.workflows.relay_flow import RelayFlow

    if watch:
        log.info("watch_mode_started", poll_interval=poll_interval, demo=demo)
        _watch_loop(poll_interval, max_revisions, dry_run, demo, keep_workspace)
    elif task_id or demo:
        _run_single(
            task_id=task_id or "",
            description=task_id or "",
            max_revisions=max_revisions,
            dry_run=dry_run,
            demo=demo,
            keep_workspace=keep_workspace,
        )
    else:
        click.echo("Provide a TASK_ID or use --watch / --demo.")
        raise SystemExit(1)


def _watch_loop(
    poll_interval: int,
    max_revisions: int,
    dry_run: bool,
    demo: bool,
    keep_workspace: bool,
) -> None:
    """Poll Jira every N seconds for tasks with 'Ready for AI' status."""
    from relay.mcp_client import MCPClient

    jira_mcp = MCPClient.jira(demo=demo)
    while True:
        tasks = jira_mcp.call_tool("list_tasks")
        for task_id in tasks:
            log.info("picked_up_task", task_id=task_id)
            _run_single(
                task_id=task_id,
                description="",
                max_revisions=max_revisions,
                dry_run=dry_run,
                demo=demo,
                keep_workspace=keep_workspace,
            )
        time.sleep(poll_interval)


def _run_single(
    task_id: str,
    description: str,
    max_revisions: int,
    dry_run: bool,
    demo: bool,
    keep_workspace: bool,
) -> None:
    """Run the relay pipeline for a single task."""
    from relay.workflows.relay_flow import RelayFlow

    flow = RelayFlow()
    result = flow.kickoff(
        inputs={
            "task_id": task_id,
            "max_revisions": max_revisions,
            "dry_run": dry_run,
            "demo": demo,
            "keep_workspace": keep_workspace,
        }
    )
    log.info("relay_complete", task_id=task_id, result=result)
