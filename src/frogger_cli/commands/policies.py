"""CLI commands for policies (read-only + propose)."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import click

from frogger_cli.main import pass_ctx
from frogger_cli.output import format_json, format_table
from glassfrog.resources.policies import list_policies


@click.group()
def policies() -> None:
    """Manage policies."""


@policies.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by circle ID")
@pass_ctx
def list_cmd(ctx, circle_id: int | None) -> None:
    """List all policies."""
    results = list_policies(ctx.client, circle_id=circle_id)
    rows = [r.model_dump() for r in results]
    if ctx.use_json:
        click.echo(format_json(rows))
    else:
        click.echo(format_table(rows, columns=["id", "title"]))


@policies.command("propose")
@click.argument("circle_id", type=int)
@click.option("--title", required=True, help="Proposal title")
@click.option("--body", required=True, help="Proposal body text")
@pass_ctx
def propose_cmd(ctx, circle_id: int, title: str, body: str) -> None:
    """Generate a policy proposal document."""
    from frogger_cli.policy_proposal import generate_proposal
    from glassfrog.resources.circles import get_circle

    circle = get_circle(ctx.client, circle_id)
    existing = list_policies(ctx.client, circle_id=circle_id)
    content = generate_proposal(
        circle.name,
        circle.strategy,
        [p.model_dump() for p in existing],
        title,
        body,
    )
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    proposals_dir = Path("proposals")
    proposals_dir.mkdir(exist_ok=True)
    filepath = proposals_dir / f"{date.today().isoformat()}-{slug}.md"
    filepath.write_text(content)
    click.echo(f"Proposal saved to: {filepath}")
