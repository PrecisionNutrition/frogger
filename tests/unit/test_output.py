"""Tests for frogger_cli.output formatting functions."""

from __future__ import annotations

import json

from frogger_cli.output import format_json, format_table


class TestFormatTable:
    """Tests for format_table."""

    def test_empty_rows_returns_no_results(self) -> None:
        result = format_table([], columns=["id", "name"])
        assert result == "No results found."

    def test_single_row(self) -> None:
        rows = [{"id": 1, "name": "Alice"}]
        result = format_table(rows, columns=["id", "name"])
        lines = result.split("\n")
        assert len(lines) == 3  # header, separator, data
        assert "ID" in lines[0]
        assert "NAME" in lines[0]
        assert "1" in lines[2]
        assert "Alice" in lines[2]

    def test_multiple_rows(self) -> None:
        rows = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
            {"id": 3, "name": "Charlie"},
        ]
        result = format_table(rows, columns=["id", "name"])
        lines = result.split("\n")
        assert len(lines) == 5  # header + separator + 3 data rows

    def test_separator_is_dashes(self) -> None:
        rows = [{"id": 1, "name": "X"}]
        result = format_table(rows, columns=["id", "name"])
        separator = result.split("\n")[1]
        assert all(c in ("-", " ") for c in separator)

    def test_custom_headers(self) -> None:
        rows = [{"id": 1, "name": "Alice"}]
        headers = {"id": "Identifier", "name": "Full Name"}
        result = format_table(rows, columns=["id", "name"], headers=headers)
        first_line = result.split("\n")[0]
        assert "Identifier" in first_line
        assert "Full Name" in first_line

    def test_default_headers_uppercase_underscores(self) -> None:
        rows = [{"short_name": "eng"}]
        result = format_table(rows, columns=["short_name"])
        first_line = result.split("\n")[0]
        assert "SHORT NAME" in first_line

    def test_missing_key_renders_empty(self) -> None:
        rows = [{"id": 1}]
        result = format_table(rows, columns=["id", "name"])
        data_line = result.split("\n")[2]
        assert "1" in data_line

    def test_column_width_adapts_to_long_values(self) -> None:
        rows = [{"id": 1, "name": "A very long name indeed"}]
        result = format_table(rows, columns=["id", "name"])
        data_line = result.split("\n")[2]
        assert "A very long name indeed" in data_line

    def test_column_width_adapts_to_long_header(self) -> None:
        rows = [{"x": "a"}]
        headers = {"x": "EXTREMELY LONG HEADER"}
        result = format_table(rows, columns=["x"], headers=headers)
        header_line = result.split("\n")[0]
        separator = result.split("\n")[1]
        assert len(header_line) == len(separator)


class TestFormatJson:
    """Tests for format_json."""

    def test_dict_output(self) -> None:
        data = {"id": 1, "name": "Alice"}
        result = format_json(data)
        parsed = json.loads(result)
        assert parsed == data

    def test_list_output(self) -> None:
        data = [{"id": 1}, {"id": 2}]
        result = format_json(data)
        parsed = json.loads(result)
        assert parsed == data

    def test_indent_is_two_spaces(self) -> None:
        data = {"a": 1}
        result = format_json(data)
        assert '  "a": 1' in result

    def test_non_serializable_uses_str(self) -> None:
        from datetime import date

        data = {"d": date(2025, 1, 15)}
        result = format_json(data)
        parsed = json.loads(result)
        assert parsed["d"] == "2025-01-15"
