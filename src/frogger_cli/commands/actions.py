"""CLI commands for actions (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.actions import (
    create_action,
    delete_action,
    list_actions,
    update_action,
)


@click.group()
def actions() -> None:
    """Manage actions."""


@actions.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all actions."""
    results = list_actions(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(
            rows,
            columns=["id", "description", "completed_at"],
        ))


@actions.command("create")
@click.option("--description", required=True, help="Action description")
@click.option("--circle-id", required=True, type=int, help="Circle ID")
@click.option("--person-id", required=True, type=int, help="Person ID")
@pass_ctx
def create_cmd(ctx, description: str, circle_id: int, person_id: int) -> None:
    """Create a new action."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create action with description={description}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_action(
        ctx.client,
        description=description,
        circle_id=circle_id,
        person_id=person_id,
    )
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created action {result.id}")


@actions.command("update")
@click.argument("action_id", type=int)
@click.option("--description", default=None, help="New description")
@pass_ctx
def update_cmd(ctx, action_id: int, description: str | None) -> None:
    """Update an existing action."""
    fields: dict[str, str] = {}
    if description is not None:
        fields["description"] = description
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update action {action_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_action(ctx.client, action_id, **fields)
    click.echo(f"Updated action {action_id}")


@actions.command("delete")
@click.argument("action_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, action_id: int, force: bool) -> None:
    """Delete an action."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete action {action_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_action(ctx.client, action_id, force=True)
    click.echo(f"Deleted action {action_id}. Record backed up locally.")
