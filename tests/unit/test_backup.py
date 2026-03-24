"""Tests for glassfrog.backup module."""

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from glassfrog.models import Circle, CircleLinks, Role, RoleLinks
import glassfrog.backup as backup_module
from glassfrog.backup import backup_record, backup_full


@pytest.fixture(autouse=True)
def _use_tmp_backup_dir(tmp_path, monkeypatch):
    """Redirect BACKUP_DIR to tmp_path for all tests."""
    monkeypatch.setattr(backup_module, "BACKUP_DIR", tmp_path)


class TestBackupRecord:
    def test_creates_file(self, tmp_path):
        circle = Circle(
            id=100,
            name="General",
            short_name="GCC",
            organization_id=1,
            links=CircleLinks(roles=[10]),
        )
        path = backup_record("circles", circle)
        assert path.exists()
        assert path.suffix == ".json"

    def test_preserves_data(self, tmp_path):
        circle = Circle(
            id=42,
            name="Test Circle",
            organization_id=1,
            links=CircleLinks(),
        )
        path = backup_record("circles", circle)
        data = json.loads(path.read_text())
        assert data["id"] == 42
        assert data["name"] == "Test Circle"

    def test_file_in_correct_directory(self, tmp_path):
        role = Role(
            id=200,
            name="Lead Link",
            is_core=True,
            links=RoleLinks(circle=100),
        )
        path = backup_record("roles", role)
        assert "records" in str(path)
        assert "roles" in str(path)
        assert "200-" in path.name


class TestBackupFull:
    def test_creates_timestamped_directory(self, tmp_path):
        mock_client = MagicMock()
        mock_client.get.return_value = {
            "circles": [{"id": 1, "name": "GCC"}],
            "linked": {},
        }
        path = backup_full(mock_client)
        assert path.is_dir()
        # Should have created json files in the directory
        json_files = list(path.glob("*.json"))
        assert len(json_files) > 0

    def test_saves_all_resources(self, tmp_path):
        mock_client = MagicMock()
        mock_client.get.return_value = {
            "circles": [{"id": 1}],
            "roles": [{"id": 2}],
            "linked": {},
        }
        path = backup_full(mock_client)
        files = {f.stem for f in path.glob("*.json")}
        assert "circles" in files
