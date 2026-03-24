"""Tests for glassfrog.resources.domains."""

from glassfrog.client import GlassFrogClient
from glassfrog.models import Domain
from glassfrog.resources.domains import list_domains

BASE = "https://api.glassfrog.com/api/v3"

DOMAIN_DATA = {
    "domains": [
        {"id": 800, "description": "Company website"},
        {"id": 801, "description": "Internal tools"},
    ]
}


class TestListDomains:
    def test_returns_domain_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/domains", json=DOMAIN_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_domains(client)
        assert len(result) == 2
        assert all(isinstance(d, Domain) for d in result)
        assert result[0].description == "Company website"

    def test_no_filter_params(self, httpx_mock):
        httpx_mock.add_response(json=DOMAIN_DATA)
        client = GlassFrogClient(api_key="k")
        list_domains(client)
        req = httpx_mock.get_request()
        assert "circle_id" not in str(req.url)
