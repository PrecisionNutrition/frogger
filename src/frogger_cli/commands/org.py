"""CLI command for organization info."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table


@click.command()
@pass_ctx
def org(ctx) -> None:
    """Show organization info."""
    data = ctx.client.get("/organizations")
    orgs = data.get("organizations", [])
    if ctx.use_json:
        click.echo(format_json(orgs))
    else:
        click.echo(format_table(orgs, columns=["id", "name", "preferred_locale"]))
