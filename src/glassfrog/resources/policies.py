"""Read-only operations for GlassFrog policies."""

from __future__ import annotations

from glassfrog.client import GlassFrogClient
from glassfrog.models import Policy


def list_policies(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Policy]:
    """Return all policies, optionally filtered by circle_id."""
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/policies", params=params or None)
    return [Policy.model_validate(item) for item in data.get("policies", [])]
