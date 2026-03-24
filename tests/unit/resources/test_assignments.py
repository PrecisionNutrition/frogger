"""Tests for glassfrog.resources.assignments."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import Assignment
from glassfrog.resources.assignments import (
    create_assignment,
    delete_assignment,
    list_assignments,
    update_assignment,
)

BASE = "https://api.glassfrog.com/api/v3"

ASSIGNMENT_DATA = {
    "assignments": [
        {"id": 200, "focus": "Backend", "links": {"person": 100, "role": 10}},
        {"id": 201, "focus": "Frontend", "links": {"person": 101, "role": 11}},
    ]
}


class TestListAssignments:
    def test_returns_assignment_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/assignments", json=ASSIGNMENT_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_assignments(client)
        assert len(result) == 2
        assert all(isinstance(a, Assignment) for a in result)
        assert result[0].focus == "Backend"

    def test_with_person_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=ASSIGNMENT_DATA)
        client = GlassFrogClient(api_key="k")
        list_assignments(client, person_id=100)
        req = httpx_mock.get_request()
        assert "person_id=100" in str(req.url)


class TestCreateAssignment:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "assignments": [{"id": 202, "focus": "DevOps", "links": {"person": 100, "role": 12}}]
        }
        httpx_mock.add_response(url=f"{BASE}/assignments", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_assignment(client, person_id=100, role_id=12, focus="DevOps")
        assert isinstance(result, Assignment)
        assert result.id == 202
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "assignments": [
                {"person_id": 100, "role_id": 12, "focus": "DevOps", "exclude_from_meetings": False}
            ]
        }


class TestUpdateAssignment:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/assignments/200", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_assignment(client, 200, focus="Updated Focus")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"assignments": [{"focus": "Updated Focus"}]}


class TestDeleteAssignment:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/assignments", json=ASSIGNMENT_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_assignment(client, 200)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/assignments", json=ASSIGNMENT_DATA)
        httpx_mock.add_response(url=f"{BASE}/assignments/200", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_assignment(client, 200, force=True)
        assert isinstance(result, Assignment)
        assert result.id == 200
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/assignments", json=ASSIGNMENT_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_assignment(client, 200)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
