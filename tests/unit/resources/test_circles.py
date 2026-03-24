"""Tests for glassfrog.resources.circles."""

from glassfrog.client import GlassFrogClient
from glassfrog.models import Circle
from glassfrog.resources.circles import get_circle, list_circles

BASE = "https://api.glassfrog.com/api/v3"

CIRCLE_DATA = {
    "circles": [
        {"id": 1, "name": "General Company", "short_name": "GCC"},
        {"id": 2, "name": "Engineering", "short_name": "ENG"},
    ]
}


class TestListCircles:
    def test_returns_circle_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/circles", json=CIRCLE_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_circles(client)
        assert len(result) == 2
        assert all(isinstance(c, Circle) for c in result)
        assert result[0].name == "General Company"
        assert result[1].id == 2

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=CIRCLE_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_circles(client, circle_id=1)
        assert len(result) == 1
        assert result[0].id == 1

    def test_without_filter_sends_no_params(self, httpx_mock):
        httpx_mock.add_response(json=CIRCLE_DATA)
        client = GlassFrogClient(api_key="k")
        list_circles(client)
        req = httpx_mock.get_request()
        assert "circle_id" not in str(req.url)


class TestGetCircle:
    def test_returns_single_circle(self, httpx_mock):
        httpx_mock.add_response(
            url=f"{BASE}/circles/1",
            json={"circles": [{"id": 1, "name": "General Company"}]},
        )
        client = GlassFrogClient(api_key="k")
        result = get_circle(client, 1)
        assert isinstance(result, Circle)
        assert result.id == 1
        assert result.name == "General Company"
