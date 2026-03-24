"""Read-only operations for GlassFrog circles."""

from __future__ import annotations

from glassfrog.client import GlassFrogClient
from glassfrog.models import Circle


def list_circles(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Circle]:
    """Return all circles. If circle_id is provided, filters client-side (API does not support this param)."""
    data = client.get("/circles")
    all_circles = [Circle.model_validate(item) for item in data.get("circles", [])]
    if circle_id is not None:
        return [c for c in all_circles if c.id == circle_id]
    return all_circles


def get_circle(client: GlassFrogClient, circle_id: int) -> Circle:
    """Return a single circle by ID."""
    data = client.get(f"/circles/{circle_id}")
    return Circle.model_validate(data["circles"][0])
