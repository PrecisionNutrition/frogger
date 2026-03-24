"""Operations for GlassFrog proposals."""

from __future__ import annotations

from typing import Any

from glassfrog.client import GlassFrogClient
from glassfrog.models import Proposal


def list_proposals(client: GlassFrogClient) -> list[Proposal]:
    """Return all proposals."""
    data = client.get("/proposals")
    return [
        Proposal.model_validate(item) for item in data.get("proposals", [])
    ]


def create_proposal(
    client: GlassFrogClient,
    proposal_data: dict[str, Any],
) -> Proposal:
    """Create a new proposal and return the created model."""
    data = client.post(
        "/proposals",
        body={"proposals": [proposal_data]},
    )
    return Proposal.model_validate(data["proposals"][0])
