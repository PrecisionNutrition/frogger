"""CLI commands for domains (read-only)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.domains import list_domains


@click.group()
def domains() -> None:
    """Manage domains."""


@domains.command("list")
@pass_ctx
def list_cmd(ctx) -> None:
    """List all domains."""
    results = list_domains(ctx.client)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "description"]))
