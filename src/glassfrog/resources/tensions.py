"""Operations for GlassFrog tensions."""

from __future__ import annotations

from glassfrog.client import GlassFrogClient
from glassfrog.models import Tension


def list_tensions(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Tension]:
    """Return all tensions, optionally filtered by circle_id."""
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/tensions", params=params or None)
    return [Tension.model_validate(item) for item in data.get("tensions", [])]


def create_tension(
    client: GlassFrogClient,
    agenda_label: str,
    circle_id: int,
    person_id: int,
    body: str = "",
) -> Tension:
    """Create a new tension and return the created model."""
    data = client.post(
        "/tensions",
        body={
            "tensions": [
                {
                    "agenda_label": agenda_label,
                    "circle_id": circle_id,
                    "person_id": person_id,
                    "body": body,
                }
            ]
        },
    )
    return Tension.model_validate(data["tensions"][0])


def update_tension(
    client: GlassFrogClient, tension_id: int, **fields: object
) -> None:
    """Update an existing tension's fields."""
    client.patch(f"/tensions/{tension_id}", body={"tensions": [fields]})
