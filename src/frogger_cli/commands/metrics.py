"""CLI commands for metrics (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.metrics import (
    create_metric,
    delete_metric,
    list_metrics,
    update_metric,
)


@click.group()
def metrics() -> None:
    """Manage metrics."""


@metrics.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all metrics."""
    results = list_metrics(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "description", "frequency"]))


@metrics.command("create")
@click.option("--description", required=True, help="Metric description")
@click.option("--circle-id", required=True, type=int, help="Circle ID")
@click.option("--role-id", required=True, type=int, help="Role ID")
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
    """Create a new metric."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create metric with description={description}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_metric(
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
        click.echo(f"Created metric {result.id}")


@metrics.command("update")
@click.argument("metric_id", type=int)
@click.option("--description", default=None, help="New description")
@click.option("--frequency", default=None, help="New frequency")
@pass_ctx
def update_cmd(ctx, metric_id: int, description: str | None, frequency: str | None) -> None:
    """Update an existing metric."""
    fields: dict[str, str] = {}
    if description is not None:
        fields["description"] = description
    if frequency is not None:
        fields["frequency"] = frequency
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update metric {metric_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_metric(ctx.client, metric_id, **fields)
    click.echo(f"Updated metric {metric_id}")


@metrics.command("delete")
@click.argument("metric_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, metric_id: int, force: bool) -> None:
    """Delete a metric."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete metric {metric_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_metric(ctx.client, metric_id, force=True)
    click.echo(f"Deleted metric {metric_id}. Record backed up locally.")
