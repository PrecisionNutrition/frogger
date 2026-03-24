"""CLI commands for people (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.people import (
    create_person,
    delete_person,
    get_person,
    get_person_by_email,
    list_people,
    update_person,
)


@click.group()
def people() -> None:
    """Manage people."""


@people.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all people."""
    results = list_people(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "name", "email"]))


@people.command("get")
@click.argument("id_or_email")
@pass_ctx
def get_cmd(ctx, id_or_email: str) -> None:
    """Get a person by ID or email address."""
    if "@" in id_or_email:
        result = get_person_by_email(ctx.client, id_or_email)
        if result is None:
            click.echo(f"No person found with email: {id_or_email}")
            raise SystemExit(1)
    else:
        result = get_person(ctx.client, int(id_or_email))
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(format_table(
            [result.model_dump()],
            columns=["id", "name", "email"],
        ))


@people.command("create")
@click.option("--name", required=True, help="Person's name")
@click.option("--email", required=True, help="Person's email")
@pass_ctx
def create_cmd(ctx, name: str, email: str) -> None:
    """Create a new person."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would create person with name={name}, email={email}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_person(ctx.client, name=name, email=email)
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created person {result.id}")


@people.command("update")
@click.argument("person_id", type=int)
@click.option("--name", default=None, help="New name")
@click.option("--email", default=None, help="New email")
@pass_ctx
def update_cmd(ctx, person_id: int, name: str | None, email: str | None) -> None:
    """Update an existing person."""
    fields: dict[str, str] = {}
    if name is not None:
        fields["name"] = name
    if email is not None:
        fields["email"] = email
    if not fields:
        click.echo("Error: no fields to update. Provide --name or --email.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update person {person_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_person(ctx.client, person_id, **fields)
    click.echo(f"Updated person {person_id}")


@people.command("delete")
@click.argument("person_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, person_id: int, force: bool) -> None:
    """Delete a person."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete person {person_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_person(ctx.client, person_id, force=True)
    click.echo(f"Deleted person {person_id}. Record backed up locally.")
