"""Tests for glassfrog.resources.checklist_items."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import ChecklistItem
from glassfrog.resources.checklist_items import (
    create_checklist_item,
    delete_checklist_item,
    list_checklist_items,
    update_checklist_item,
)

BASE = "https://api.glassfrog.com/api/v3"

CHECKLIST_DATA = {
    "checklist_items": [
        {"id": 500, "description": "Review PRs", "frequency": "Daily", "global": True},
        {"id": 501, "description": "Update board", "frequency": "Weekly", "global": False},
    ]
}


class TestListChecklistItems:
    def test_returns_checklist_item_models(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{BASE}/checklist_items", json=CHECKLIST_DATA
        )
        client = GlassFrogClient(api_key="k")
        result = list_checklist_items(client)
        assert len(result) == 2
        assert all(isinstance(c, ChecklistItem) for c in result)
        assert result[0].description == "Review PRs"
        assert result[0].is_global is True
        assert result[1].is_global is False

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=CHECKLIST_DATA)
        client = GlassFrogClient(api_key="k")
        list_checklist_items(client, circle_id=4)
        req = httpx_mock.get_request()
        assert "circle_id=4" in str(req.url)


class TestCreateChecklistItem:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "checklist_items": [
                {"id": 502, "description": "Deploy check", "frequency": "Daily", "global": False}
            ]
        }
        httpx_mock.add_response(url=f"{BASE}/checklist_items", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_checklist_item(
            client,
            description="Deploy check",
            frequency="Daily",
            circle_id=1,
            role_id=10,
        )
        assert isinstance(result, ChecklistItem)
        assert result.id == 502
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "checklist_items": [
                {
                    "description": "Deploy check",
                    "frequency": "Daily",
                    "circle_id": 1,
                    "role_id": 10,
                    "link": "",
                    "global": False,
                }
            ]
        }


class TestUpdateChecklistItem:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/checklist_items/500", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_checklist_item(client, 500, description="Updated")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"checklist_items": [{"description": "Updated"}]}


class TestDeleteChecklistItem:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/checklist_items", json=CHECKLIST_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_checklist_item(client, 500)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/checklist_items", json=CHECKLIST_DATA)
        httpx_mock.add_response(url=f"{BASE}/checklist_items/500", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_checklist_item(client, 500, force=True)
        assert isinstance(result, ChecklistItem)
        assert result.id == 500
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/checklist_items", json=CHECKLIST_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_checklist_item(client, 500)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
