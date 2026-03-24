"""Tests for glassfrog.resources.proposals."""

import json

from glassfrog.client import GlassFrogClient
from glassfrog.models import Proposal
from glassfrog.resources.proposals import create_proposal, list_proposals

BASE = "https://api.glassfrog.com/api/v3"

PROPOSAL_DATA = {
    "proposals": [
        {"id": 1100, "status": "Open", "received_response_count": 3},
        {"id": 1101, "status": "Closed", "received_response_count": 5},
    ]
}


class TestListProposals:
    def test_returns_proposal_models(self, httpx_mock):
        httpx_mock.add_response(url=f"{BASE}/proposals", json=PROPOSAL_DATA)
        client = GlassFrogClient(api_key="k")
        result = list_proposals(client)
        assert len(result) == 2
        assert all(isinstance(p, Proposal) for p in result)
        assert result[0].status == "Open"

    def test_no_filter_params(self, httpx_mock):
        httpx_mock.add_response(json=PROPOSAL_DATA)
        client = GlassFrogClient(api_key="k")
        list_proposals(client)
        req = httpx_mock.get_request()
        assert "circle_id" not in str(req.url)


class TestCreateProposal:
    def test_sends_post_and_returns_model(self, httpx_mock):
        response_data = {
            "proposals": [{"id": 1102, "status": "Open", "received_response_count": 0}]
        }
        httpx_mock.add_response(url=f"{BASE}/proposals", json=response_data)
        client = GlassFrogClient(api_key="k")
        result = create_proposal(client, {"circle_id": 1, "description": "New role"})
        assert isinstance(result, Proposal)
        assert result.id == 1102
        req = httpx_mock.get_request()
        assert req.method == "POST"
        body = json.loads(req.content)
        assert body == {
            "proposals": [{"circle_id": 1, "description": "New role"}]
        }
