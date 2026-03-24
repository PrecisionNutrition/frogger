"""CLI commands for checklist items (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.checklist_items import (
    create_checklist_item,
    delete_checklist_item,
    list_checklist_items,
    update_checklist_item,
)


@click.group()
def checklist_items() -> None:
    """Manage checklist items."""


@checklist_items.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all checklist items."""
    results = list_checklist_items(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "description", "frequency"]))


@checklist_items.command("create")
@click.option("--description", required=True, help="Checklist item description")
@click.option("--circle-id", required=True, type=int, help="Circle ID")
@click.option("--role-id", default=0, type=int, help="Role ID")
@click.option("--frequency", default="Weekly", help="Reporting frequency")
@click.option("--link", default="", help="URL link")
@pass_ctx
def create_cmd(
    ctx,
    description: str,
    circle_id: int,
    role_id: int,
    frequency: str,
    link: str,
) -> None:
    """Create a new checklist item."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create checklist item with description={description}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_checklist_item(
        ctx.client,
        description=description,
        frequency=frequency,
        circle_id=circle_id,
        role_id=role_id,
        link=link,
    )
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created checklist item {result.id}")


@checklist_items.command("update")
@click.argument("item_id", type=int)
@click.option("--description", default=None, help="New description")
@click.option("--frequency", default=None, help="New frequency")
@pass_ctx
def update_cmd(ctx, item_id: int, description: str | None, frequency: str | None) -> None:
    """Update an existing checklist item."""
    fields: dict[str, str] = {}
    if description is not None:
        fields["description"] = description
    if frequency is not None:
        fields["frequency"] = frequency
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update checklist item {item_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_checklist_item(ctx.client, item_id, **fields)
    click.echo(f"Updated checklist item {item_id}")


@checklist_items.command("delete")
@click.argument("item_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, item_id: int, force: bool) -> None:
    """Delete a checklist item."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete checklist item {item_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_checklist_item(ctx.client, item_id, force=True)
    click.echo(f"Deleted checklist item {item_id}. Record backed up locally.")
