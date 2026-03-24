"""Tests for glassfrog.resources.projects."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import Project
from glassfrog.resources.projects import (
    create_project,
    delete_project,
    list_projects,
    update_project,
)

BASE = "https://api.glassfrog.com/api/v3"

PROJECT_DATA = {
    "projects": [
        {"id": 300, "description": "Build SDK", "status": "Active"},
        {"id": 301, "description": "Write docs", "status": "Done"},
    ]
}


class TestListProjects:
    def test_returns_project_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/projects", json=PROJECT_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_projects(client)
        assert len(result) == 2
        assert all(isinstance(p, Project) for p in result)
        assert result[0].description == "Build SDK"

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=PROJECT_DATA)
        client = GlassFrogClient(api_key="k")
        list_projects(client, circle_id=2)
        req = httpx_mock.get_request()
        assert "circle_id=2" in str(req.url)


class TestCreateProject:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "projects": [{"id": 302, "description": "New project", "status": "Current"}]
        }
        httpx_mock.add_response(url=f"{BASE}/projects", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_project(
            client, description="New project", circle_id=1, role_id=10, person_id=100
        )
        assert isinstance(result, Project)
        assert result.id == 302
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "projects": [
                {
                    "description": "New project",
                    "circle_id": 1,
                    "role_id": 10,
                    "person_id": 100,
                    "status": "Current",
                }
            ]
        }


class TestUpdateProject:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/projects/300", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_project(client, 300, status="Done")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"projects": [{"status": "Done"}]}


class TestDeleteProject:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/projects", json=PROJECT_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_project(client, 300)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/projects", json=PROJECT_DATA)
        httpx_mock.add_response(url=f"{BASE}/projects/300", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_project(client, 300, force=True)
        assert isinstance(result, Project)
        assert result.id == 300
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(url=f"{BASE}/projects", json=PROJECT_DATA)
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_project(client, 300)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
