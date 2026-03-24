"""Tests for glassfrog.resources.policies."""

from glassfrog.client import GlassFrogClient
from glassfrog.models import Policy
from glassfrog.resources.policies import list_policies

BASE = "https://api.glassfrog.com/api/v3"

POLICY_DATA = {
    "policies": [
        {"id": 700, "title": "Travel Policy", "body": "Must get approval"},
        {"id": 701, "title": "Expense Policy", "body": "Max $500"},
    ]
}


class TestListPolicies:
    def test_returns_policy_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/policies", json=POLICY_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_policies(client)
        assert len(result) == 2
        assert all(isinstance(p, Policy) for p in result)
        assert result[0].title == "Travel Policy"

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=POLICY_DATA)
        client = GlassFrogClient(api_key="k")
        list_policies(client, circle_id=1)
        req = httpx_mock.get_request()
        assert "circle_id=1" in str(req.url)
