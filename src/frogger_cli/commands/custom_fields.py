"""CLI commands for custom fields (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.custom_fields import (
    create_custom_field,
    delete_custom_field,
    list_custom_fields,
    update_custom_field,
)


@click.group()
def custom_fields() -> None:
    """Manage custom fields."""


@custom_fields.command("list")
@pass_ctx
def list_cmd(ctx) -> None:
    """List all custom fields."""
    results = list_custom_fields(ctx.client)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "field_name", "field_value"]))


@custom_fields.command("create")
@click.option("--field-name", required=True, help="Field name")
@click.option("--role-id", required=True, type=int, help="Role ID")
@click.option("--field-value", default="", help="Field value")
@pass_ctx
def create_cmd(ctx, field_name: str, role_id: int, field_value: str) -> None:
    """Create a new custom field."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create custom field with field_name={field_name}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_custom_field(
        ctx.client,
        field_name=field_name,
        field_value=field_value,
        role_id=role_id,
    )
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created custom field {result.id}")


@custom_fields.command("update")
@click.argument("field_id", type=int)
@click.option("--field-name", default=None, help="New field name")
@click.option("--field-value", default=None, help="New field value")
@pass_ctx
def update_cmd(ctx, field_id: int, field_name: str | None, field_value: str | None) -> None:
    """Update an existing custom field."""
    fields: dict[str, str] = {}
    if field_name is not None:
        fields["field_name"] = field_name
    if field_value is not None:
        fields["field_value"] = field_value
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update custom field {field_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_custom_field(ctx.client, field_id, **fields)
    click.echo(f"Updated custom field {field_id}")


@custom_fields.command("delete")
@click.argument("field_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, field_id: int, force: bool) -> None:
    """Delete a custom field."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete custom field {field_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_custom_field(ctx.client, field_id, force=True)
    click.echo(f"Deleted custom field {field_id}. Record backed up locally.")
