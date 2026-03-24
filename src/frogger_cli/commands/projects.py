"""CLI commands for projects (read/write)."""

from __future__ import annotations

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.projects import (
    create_project,
    delete_project,
    list_projects,
    update_project,
)


@click.group()
def projects() -> None:
    """Manage projects."""


@projects.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all projects."""
    results = list_projects(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "description", "status"]))


@projects.command("create")
@click.option("--description", required=True, help="Project description")
@click.option("--circle-id", required=True, type=int, help="Circle ID")
@click.option("--role-id", required=True, type=int, help="Role ID")
@click.option("--person-id", required=True, type=int, help="Person ID")
@click.option("--status", default="Current", help="Project status")
@pass_ctx
def create_cmd(
    ctx,
    description: str,
    circle_id: int,
    role_id: int,
    person_id: int,
    status: str,
) -> None:
    """Create a new project."""
    if ctx.dry_run:
        click.echo(
            f"[dry-run] Would create project with description={description}"
        )
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    result = create_project(
        ctx.client,
        description=description,
        circle_id=circle_id,
        role_id=role_id,
        person_id=person_id,
        status=status,
    )
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(f"Created project {result.id}")


@projects.command("update")
@click.argument("project_id", type=int)
@click.option("--description", default=None, help="New description")
@click.option("--status", default=None, help="New status")
@pass_ctx
def update_cmd(ctx, project_id: int, description: str | None, status: str | None) -> None:
    """Update an existing project."""
    fields: dict[str, str] = {}
    if description is not None:
        fields["description"] = description
    if status is not None:
        fields["status"] = status
    if not fields:
        click.echo("Error: no fields to update.")
        raise SystemExit(1)
    if ctx.dry_run:
        click.echo(f"[dry-run] Would update project {project_id} with {fields}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    update_project(ctx.client, project_id, **fields)
    click.echo(f"Updated project {project_id}")


@projects.command("delete")
@click.argument("project_id", type=int)
@click.option("--force", is_flag=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, project_id: int, force: bool) -> None:
    """Delete a project."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete project {project_id}")
        return
    if not force:
        click.echo("Error: --force is required for deletion.")
        raise SystemExit(1)
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            from glassfrog.backup import backup_full

            backup_full(ctx.client)
    delete_project(ctx.client, project_id, force=True)
    click.echo(f"Deleted project {project_id}. Record backed up locally.")
