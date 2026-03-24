"""CLI commands for assignments (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.assignments import (
    create_assignment,
    delete_assignment,
    list_assignments,
    update_assignment,
)


def _flatten_assignment(row: dict) -> dict:
    """Add person_id and role_id from nested links."""
    links = row.get("links", {})
    return {
        **row,
        "person_id": links.get("person"),
        "role_id": links.get("role"),
    }


@click.group()
def assignments() -> None:
    """Manage assignments."""


@assignments.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@click.option("--person-id", type=int, default=None, help="Filter by person ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None, person_id: int | None) -> None:
    """List all assignments."""
    results = list_assignments(ctx.client, circle_id=circle_id, person_id=person_id)
    rows = [_flatten_assignment(r.model_dump()) for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(
            rows,
            columns=["id", "focus", "person_id", "role_id"],
        ))


@assignments.command("create")
@click.option("--person-id", required=True, type=int, help="Person ID")
@click.option("--role-id", required=True, type=int, help="Role ID")
@click.option("--focus", default="", help="Focus area")
@click.option("--exclude-from-meetings", is_flag=True, help="Exclude from meetings")
@pass_ctx
def create_cmd(
    ctx,
    person_id: int,
    role_id: int,
    focus: str,
    exclude_from_meetings: bool,
) -> None:
    """Create a new assignment."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create assignment with "
            f"person_id={person_id}, role_id={role_id}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_assignment(
        ctx.client,
        person_id=person_id,
        role_id=role_id,
        focus=focus,
        exclude_from_meetings=exclude_from_meetings,
    )
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created assignment {result.id}")


@assignments.command("update")
@click.argument("assignment_id", type=int)
@click.option("--focus", default=None, help="New focus")
@click.option("--exclude-from-meetings", type=bool, default=None, help="Exclude flag")
@pass_ctx
def update_cmd(
    ctx,
    assignment_id: int,
    focus: str | None,
    exclude_from_meetings: bool | None,
) -> None:
    """Update an existing assignment."""
    fields: dict[str, object] = {}
    if focus is not None:
        fields["focus"] = focus
    if exclude_from_meetings is not None:
        fields["exclude_from_meetings"] = exclude_from_meetings
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update assignment {assignment_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_assignment(ctx.client, assignment_id, **fields)
    click.echo(f"Updated assignment {assignment_id}")


@assignments.command("delete")
@click.argument("assignment_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, assignment_id: int, force: bool) -> None:
    """Delete an assignment."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete assignment {assignment_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_assignment(ctx.client, assignment_id, force=True)
    click.echo(f"Deleted assignment {assignment_id}. Record backed up locally.")
