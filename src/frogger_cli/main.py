"""Frogger CLI entrypoint."""

from __future__ import annotations

from importlib import metadata

import click

from glassfrog.client import GlassFrogClient

try:
    __version__ = metadata.version("frogger-cli")
except metadata.PackageNotFoundError:  # running from a source tree without install
    __version__ = "0.0.0+dev"


class FroggerContext:
    """Shared state passed to all CLI commands."""

    def __init__(self) -> None:
        self.client: GlassFrogClient | None = None
        self.use_json: bool = False
        self.no_backup: bool = False
        self.dry_run: bool = False
        self.verbose: bool = False


pass_ctx = click.make_pass_decorator(FroggerContext, ensure=True)


@click.group()
@click.version_option(version=__version__, prog_name="frogger")
@click.option("--json", "use_json", is_flag=True, help="Output as JSON")
@click.option("--no-backup", is_flag=True, help="Skip full-backup prompt on writes")
@click.option("--dry-run", is_flag=True, help="Show what would happen without executing")
@click.option("--verbose", is_flag=True, help="Show HTTP request details")
@click.option("--api-key", default=None, help="Override API key")
@click.pass_context
def cli(
    ctx: click.Context,
    use_json: bool,
    no_backup: bool,
    dry_run: bool,
    verbose: bool,
    api_key: str | None,
) -> None:
    """Frogger: GlassFrog CLI for Holacracy management."""
    fctx = FroggerContext()
    fctx.use_json = use_json
    fctx.no_backup = no_backup
    fctx.dry_run = dry_run
    fctx.verbose = verbose
    if api_key:
        fctx.client = GlassFrogClient(api_key=api_key)
    else:
        try:
            fctx.client = GlassFrogClient.from_key_file()
        except FileNotFoundError:
            pass  # Will fail when command runs if client is needed
    if verbose and fctx.client is not None:
        import httpx
        import logging

        logging.basicConfig(level=logging.DEBUG)
        logging.getLogger("httpx").setLevel(logging.DEBUG)
        logging.getLogger("httpcore").setLevel(logging.DEBUG)
    ctx.obj = fctx


# ── Register command groups ──────────────────────────────────────

from frogger_cli.commands.actions import actions  # noqa: E402
from frogger_cli.commands.assignments import assignments  # noqa: E402
from frogger_cli.commands.backup import backup  # noqa: E402
from frogger_cli.commands.checklist_items import checklist_items  # noqa: E402
from frogger_cli.commands.circles import circles  # noqa: E402
from frogger_cli.commands.custom_fields import custom_fields  # noqa: E402
from frogger_cli.commands.domains import domains  # noqa: E402
from frogger_cli.commands.metrics import metrics  # noqa: E402
from frogger_cli.commands.org import org  # noqa: E402
from frogger_cli.commands.people import people  # noqa: E402
from frogger_cli.commands.policies import policies  # noqa: E402
from frogger_cli.commands.projects import projects  # noqa: E402
from frogger_cli.commands.proposals import proposals  # noqa: E402
from frogger_cli.commands.roles import roles  # noqa: E402
from frogger_cli.commands.tensions import tensions  # noqa: E402

cli.add_command(circles)
cli.add_command(roles)
cli.add_command(people)
cli.add_command(assignments)
cli.add_command(projects)
cli.add_command(metrics)
cli.add_command(checklist_items, name="checklist-items")
cli.add_command(custom_fields, name="custom-fields")
cli.add_command(policies)
cli.add_command(domains)
cli.add_command(actions)
cli.add_command(tensions)
cli.add_command(proposals)
cli.add_command(backup)
cli.add_command(org)
