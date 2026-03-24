"""Tests for glassfrog.resources.actions."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import Action
from glassfrog.resources.actions import (
    create_action,
    delete_action,
    list_actions,
    update_action,
)

BASE = "https://api.glassfrog.com/api/v3"

ACTION_DATA = {
    "actions": [
        {"id": 900, "description": "Fix bug", "completed_at": None},
        {"id": 901, "description": "Deploy v2", "completed_at": "2026-03-20"},
    ]
}


class TestListActions:
    def test_returns_action_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/actions", json=ACTION_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_actions(client)
        assert len(result) == 2
        assert all(isinstance(a, Action) for a in result)
        assert result[0].description == "Fix bug"

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=ACTION_DATA)
        client = GlassFrogClient(api_key="k")
        list_actions(client, circle_id=2)
        req = httpx_mock.get_request()
        assert "circle_id=2" in str(req.url)


class TestCreateAction:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "actions": [{"id": 902, "description": "Write tests", "completed_at": None}]
        }
        httpx_mock.add_response(url=f"{BASE}/actions", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_action(client, description="Write tests", circle_id=1, person_id=100)
        assert isinstance(result, Action)
        assert result.id == 902
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "actions": [
                {"description": "Write tests", "circle_id": 1, "person_id": 100}
            ]
        }


class TestUpdateAction:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/actions/900", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_action(client, 900, description="Fix critical bug")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"actions": [{"description": "Fix critical bug"}]}


class TestDeleteAction:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/actions", json=ACTION_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_action(client, 900)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/actions", json=ACTION_DATA)
        httpx_mock.add_response(url=f"{BASE}/actions/900", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_action(client, 900, force=True)
        assert isinstance(result, Action)
        assert result.id == 900
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/actions", json=ACTION_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_action(client, 900)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
