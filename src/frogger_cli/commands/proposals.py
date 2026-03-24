"""CLI commands for proposals (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.proposals import create_proposal, list_proposals


@click.group()
def proposals() -> None:
    """Manage proposals."""


@proposals.command("list")
@pass_ctx
def list_cmd(ctx) -> None:
    """List all proposals."""
    results = list_proposals(ctx.client)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "status", "proposed_at"]))


@proposals.command("create")
@pass_ctx
def create_cmd(ctx) -> None:
    """Create a new proposal (minimal)."""
    if ctx.dry_run:
        click.echo("[dry-run] Would create proposal")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_proposal(ctx.client, {})
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created proposal {result.id}")
