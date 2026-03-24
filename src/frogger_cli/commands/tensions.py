"""CLI commands for tensions (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.tensions import (
    create_tension,
    list_tensions,
    update_tension,
)


@click.group()
def tensions() -> None:
    """Manage tensions."""


@tensions.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all tensions."""
    results = list_tensions(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "label", "meeting_type"]))


@tensions.command("create")
@click.option("--circle-id", required=True, type=int, help="Circle ID")
@click.option("--person-id", required=True, type=int, help="Person ID")
@click.option("--agenda-label", default="", help="Agenda label")
@click.option("--body", default="", help="Tension body text")
@pass_ctx
def create_cmd(
    ctx,
    circle_id: int,
    person_id: int,
    agenda_label: str,
    body: str,
) -> None:
    """Create a new tension."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create tension in circle {circle_id}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_tension(
        ctx.client,
        agenda_label=agenda_label,
        circle_id=circle_id,
        person_id=person_id,
        body=body,
    )
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created tension {result.id}")


@tensions.command("update")
@click.argument("tension_id", type=int)
@click.option("--agenda-label", default=None, help="New agenda label")
@click.option("--body", default=None, help="New body text")
@pass_ctx
def update_cmd(
    ctx,
    tension_id: int,
    agenda_label: str | None,
    body: str | None,
) -> None:
    """Update an existing tension."""
    fields: dict[str, str] = {}
    if agenda_label is not None:
        fields["agenda_label"] = agenda_label
    if body is not None:
        fields["body"] = body
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update tension {tension_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_tension(ctx.client, tension_id, **fields)
    click.echo(f"Updated tension {tension_id}")
