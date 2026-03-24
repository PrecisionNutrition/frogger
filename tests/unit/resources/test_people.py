"""Tests for glassfrog.resources.people."""

import json

import pytest

from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import Person
from glassfrog.resources.people import (
    create_person,
    delete_person,
    get_person,
    get_person_by_email,
    list_people,
    update_person,
)

BASE = "https://api.glassfrog.com/api/v3"

PEOPLE_DATA = {
    "people": [
        {"id": 100, "name": "Alice Smith", "email": "alice@example.com"},
        {"id": 101, "name": "Bob Jones", "email": "bob@example.com"},
    ]
}


class TestListPeople:
    def test_returns_person_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/people", json=PEOPLE_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_people(client)
        assert len(result) == 2
        assert all(isinstance(p, Person) for p in result)
        assert result[0].name == "Alice Smith"

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=PEOPLE_DATA)
        client = GlassFrogClient(api_key="k")
        list_people(client, circle_id=3)
        req = httpx_mock.get_request()
        assert "circle_id=3" in str(req.url)


class TestGetPerson:
    def test_returns_single_person(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{BASE}/people/100",
            json={"people": [{"id": 100, "name": "Alice Smith"}]},
        )
        client = GlassFrogClient(api_key="k")
        result = get_person(client, 100)
        assert isinstance(result, Person)
        assert result.id == 100


class TestGetPersonByEmail:
    def test_found_case_insensitive(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/people", json=PEOPLE_DATA)
        client = GlassFrogClient(api_key="k")
        result = get_person_by_email(client, "ALICE@EXAMPLE.COM")
        assert result is not None
        assert result.id == 100

    def test_not_found_returns_none(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/people", json=PEOPLE_DATA)
        client = GlassFrogClient(api_key="k")
        result = get_person_by_email(client, "nobody@example.com")
        assert result is None


class TestCreatePerson:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "people": [{"id": 102, "name": "Carol Tester", "email": "carol@example.com"}]
        }
        httpx_mock.add_response(url=f"{BASE}/people", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_person(client, name="Carol Tester", email="carol@example.com")
        assert isinstance(result, Person)
        assert result.id == 102
        assert result.name == "Carol Tester"
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {"people": [{"name": "Carol Tester", "email": "carol@example.com"}]}


class TestUpdatePerson:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/people/100", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_person(client, 100, name="Alice Updated")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"people": [{"name": "Alice Updated"}]}


class TestDeletePerson:
    def test_without_force_backs_up_and_raises(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(
            url=f"{BASE}/people/100",
            json={"people": [{"id": 100, "name": "Alice Smith", "email": "alice@example.com"}]},
        )
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_person(client, 100)
        # Backup file should exist
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_with_force_backs_up_and_deletes(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        # GET for fetch
        httpx_mock.add_response(
            url=f"{BASE}/people/100",
            json={"people": [{"id": 100, "name": "Alice Smith", "email": "alice@example.com"}]},
        )
        # DELETE
        httpx_mock.add_response(url=f"{BASE}/people/100", status_code=204)
        client = GlassFrogClient(api_key="k")
        result = delete_person(client, 100, force=True)
        assert isinstance(result, Person)
        assert result.id == 100
        # Verify DELETE was called
        requests = httpx_mock.get_requests()
        assert requests[-1].method == "DELETE"
        # Backup file should exist
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1

    def test_always_calls_backup(self, httpx_mock, monkeypatch, tmp_path):
        import glassfrog.backup as backup_mod

        monkeypatch.setattr(backup_mod, "BACKUP_DIR", tmp_path)
        httpx_mock.add_response(
            url=f"{BASE}/people/100",
            json={"people": [{"id": 100, "name": "Alice Smith"}]},
        )
        client = GlassFrogClient(api_key="k")
        with pytest.raises(DeleteRequiresForceError):
            delete_person(client, 100)
        backup_files = list(tmp_path.rglob("*.json"))
        assert len(backup_files) == 1
