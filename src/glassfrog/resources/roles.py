"""Read-only operations for GlassFrog roles."""

from __future__ import annotations

from glassfrog.client import GlassFrogClient
from glassfrog.models import Role


def list_roles(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Role]:
    """Return all roles, optionally filtered by circle_id."""
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/roles", params=params or None)
    return [Role.model_validate(item) for item in data.get("roles", [])]


def get_role(client: GlassFrogClient, role_id: int) -> Role:
    """Return a single role by ID."""
    data = client.get(f"/roles/{role_id}")
    return Role.model_validate(data["roles"][0])
