"""CLI command for full backup."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx


@click.command()
@pass_ctx
def backup(ctx) -> None:
    """Create a full timestamped backup of all GlassFrog data."""
    click.echo("Starting full backup...")
    from glassfrog.backup import backup_full

    path = backup_full(ctx.client)
    click.echo(f"Backup complete: {path}")
