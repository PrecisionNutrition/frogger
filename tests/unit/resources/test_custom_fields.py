"""Tests for glassfrog.resources.custom_fields."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import CustomField
from glassfrog.resources.custom_fields import (
    create_custom_field,
    delete_custom_field,
    list_custom_fields,
    update_custom_field,
)

BASE = "https://api.glassfrog.com/api/v3"

CUSTOM_FIELD_DATA = {
    "custom_fields": [
        {"id": 600, "field_name": "Department", "field_value": "Engineering"},
        {"id": 601, "field_name": "Location", "field_value": "Remote"},
    ]
}


class TestListCustomFields:
    def test_returns_custom_field_models(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{BASE}/custom_fields", json=CUSTOM_FIELD_DATA
        )
        client = GlassFrogClient(api_key="k")
        result = list_custom_fields(client)
        assert len(result) == 2
        assert all(isinstance(cf, CustomField) for cf in result)
        assert result[0].field_name == "Department"

    def test_no_filter_params(self, httpx_mock):
        httpx_mock.add_response(json=CUSTOM_FIELD_DATA)
        client = GlassFrogClient(api_key="k")
        list_custom_fields(client)
        req = httpx_mock.get_request()
        assert "circle_id" not in str(req.url)


class TestCreateCustomField:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "custom_fields": [
                {"id": 602, "field_name": "Team", "field_value": "Platform"}
            ]
        }
        httpx_mock.add_response(url=f"{BASE}/custom_fields", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_custom_field(
            client, field_name="Team", field_value="Platform", role_id=10
        )
        assert isinstance(result, CustomField)
        assert result.id == 602
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "custom_fields": [
                {"field_name": "Team", "field_value": "Platform", "role_id": 10}
            ]
        }


class TestUpdateCustomField:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/custom_fields/600", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_custom_field(client, 600, field_value="Product")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"custom_fields": [{"field_value": "Product"}]}


class TestDeleteCustomField:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/custom_fields", json=CUSTOM_FIELD_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_custom_field(client, 600)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/custom_fields", json=CUSTOM_FIELD_DATA)
        httpx_mock.add_response(url=f"{BASE}/custom_fields/600", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_custom_field(client, 600, force=True)
        assert isinstance(result, CustomField)
        assert result.id == 600
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/custom_fields", json=CUSTOM_FIELD_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_custom_field(client, 600)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
