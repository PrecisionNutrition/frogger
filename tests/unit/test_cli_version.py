"""Tests for the --version flag."""

import re

from click.testing import CliRunner

from frogger_cli.main import cli


def test_version_flag_prints_version_and_exits_zero():
    result = CliRunner().invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert re.match(r"^frogger, version \d+\.\d+\.\d+", result.output)
