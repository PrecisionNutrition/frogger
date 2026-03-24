"""CLI commands for circles (read-only)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.circles import get_circle, list_circles


@click.group()
def circles() -> None:
    """Manage circles."""


@circles.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by parent circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all circles."""
    results = list_circles(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "name", "short_name"]))


@circles.command("get")
@click.argument("circle_id", type=int)
@pass_ctx
def get_cmd(ctx, circle_id: int) -> None:
    """Get a circle by ID."""
    result = get_circle(ctx.client, circle_id)
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(format_table(
            [result.model_dump()],
            columns=["id", "name", "short_name", "strategy"],
        ))
