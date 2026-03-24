"""CLI commands for roles (read-only)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.roles import get_role, list_roles


@click.group()
def roles() -> None:
    """Manage roles."""


@roles.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all roles."""
    results = list_roles(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "name", "is_core"]))


@roles.command("get")
@click.argument("role_id", type=int)
@pass_ctx
def get_cmd(ctx, role_id: int) -> None:
    """Get a role by ID."""
    result = get_role(ctx.client, role_id)
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(format_table(
            [result.model_dump()],
            columns=["id", "name", "is_core", "purpose"],
        ))
