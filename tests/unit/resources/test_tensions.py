"""Tests for glassfrog.resources.tensions."""

import json

from glassfrog.client import GlassFrogClient
from glassfrog.models import Tension
from glassfrog.resources.tensions import (
    create_tension,
    list_tensions,
    update_tension,
)

BASE = "https://api.glassfrog.com/api/v3"

TENSION_DATA = {
    "tensions": [
        {"id": 1000, "label": "Need more devs", "body": "We are understaffed"},
        {"id": 1001, "label": "Process unclear", "body": "Docs needed"},
    ]
}


class TestListTensions:
    def test_returns_tension_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/tensions", json=TENSION_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_tensions(client)
        assert len(result) == 2
        assert all(isinstance(t, Tension) for t in result)
        assert result[0].label == "Need more devs"

    def test_with_circle_id_filter(self, httpx_mock):
        httpx_mock.add_response(json=TENSION_DATA)
        client = GlassFrogClient(api_key="k")
        list_tensions(client, circle_id=3)
        req = httpx_mock.get_request()
        assert "circle_id=3" in str(req.url)


class TestCreateTension:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "tensions": [
                {"id": 1002, "agenda_label": "Hiring", "body": "Need to hire"}
            ]
        }
        httpx_mock.add_response(url=f"{BASE}/tensions", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_tension(
            client,
            agenda_label="Hiring",
            circle_id=1,
            person_id=100,
            body="Need to hire",
        )
        assert isinstance(result, Tension)
        assert result.id == 1002
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "tensions": [
                {
                    "agenda_label": "Hiring",
                    "circle_id": 1,
                    "person_id": 100,
                    "body": "Need to hire",
                }
            ]
        }


class TestUpdateTension:
    def test_sends_patch_body(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/tensions/1000", status_code=204)
        client = GlassFrogClient(api_key="k")
        update_tension(client, 1000, body="Updated body")
        req = httpx_mock.get_request()
        assert req.method == "PATCH"
        body = json.loads(req.content)
        assert body == {"tensions": [{"body": "Updated body"}]}
