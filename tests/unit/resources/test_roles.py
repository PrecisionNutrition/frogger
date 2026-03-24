"""Tests for glassfrog.resources.roles."""

from glassfrog.client import GlassFrogClient
from glassfrog.models import Role
from glassfrog.resources.roles import get_role, list_roles

BASE = "https://api.glassfrog.com/api/v3"

ROLE_DATA = {
    "roles": [
        {"id": 10, "name": "Lead Link", "is_core": True},
        {"id": 11, "name": "Developer", "is_core": False},
    ]
}


class TestListRoles:
    def test_returns_role_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/roles", json=ROLE_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_roles(client)
        assert len(result) == 2
        assert all(isinstance(r, Role) for r in result)
        assert result[0].name == "Lead Link"

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=ROLE_DATA)
        client = GlassFrogClient(api_key="k")
        list_roles(client, circle_id=5)
        req = httpx_mock.get_request()
        assert "circle_id=5" in str(req.url)


class TestGetRole:
    def test_returns_single_role(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{BASE}/roles/10",
            json={"roles": [{"id": 10, "name": "Lead Link"}]},
        )
        client = GlassFrogClient(api_key="k")
        result = get_role(client, 10)
        assert isinstance(result, Role)
        assert result.id == 10
