"""Output formatting for the Frogger CLI."""

from __future__ import annotations

import json
from typing import Any


def format_table(
    rows: list[dict[str, Any]],
    columns: list[str],
    headers: dict[str, str] | None = None,
) -> str:
    """Format rows as an aligned text table.

    Returns 'No results found.' when *rows* is empty.
    """
    if not rows:
        return "No results found."

    headers = headers or {c: c.upper().replace("_", " ") for c in columns}

    col_widths: dict[str, int] = {}
    for col in columns:
        header_width = len(headers[col])
        max_val_width = max(len(str(row.get(col, ""))) for row in rows)
        col_widths[col] = max(header_width, max_val_width)

    header_line = "  ".join(
        headers[col].ljust(col_widths[col]) for col in columns
    )
    separator = "  ".join("-" * col_widths[col] for col in columns)

    lines = [header_line, separator]
    for row in rows:
        line = "  ".join(
            str(row.get(col, "")).ljust(col_widths[col]) for col in columns
        )
        lines.append(line)

    return "\n".join(lines)


def format_json(data: Any) -> str:
    """Format data as indented JSON."""
    return json.dumps(data, indent=2, default=str)
