"""Operations for GlassFrog checklist items."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError, GlassFrogNotFoundError
from glassfrog.models import ChecklistItem


def list_checklist_items(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[ChecklistItem]:
    """Return all checklist items, optionally filtered by circle_id.

    Uses ChecklistItem.from_api() to handle the 'global' -> 'is_global' rename.
    """
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/checklist_items", params=params or None)
    return [
        ChecklistItem.from_api(item)
        for item in data.get("checklist_items", [])
    ]


def create_checklist_item(
    client: GlassFrogClient,
    description: str,
    frequency: str,
    circle_id: int,
    role_id: int,
    link: str = "",
    is_global: bool = False,
) -> ChecklistItem:
    """Create a new checklist item and return the created model."""
    data = client.post(
        "/checklist_items",
        body={
            "checklist_items": [
                {
                    "description": description,
                    "frequency": frequency,
                    "circle_id": circle_id,
                    "role_id": role_id,
                    "link": link,
                    "global": is_global,
                }
            ]
        },
    )
    return ChecklistItem.from_api(data["checklist_items"][0])


def update_checklist_item(
    client: GlassFrogClient, checklist_item_id: int, **fields: object
) -> None:
    """Update an existing checklist item's fields."""
    client.patch(
        f"/checklist_items/{checklist_item_id}",
        body={"checklist_items": [fields]},
    )


def delete_checklist_item(
    client: GlassFrogClient, checklist_item_id: int, *, force: bool = False
) -> ChecklistItem:
    """Delete a checklist item. Backs up first; requires force=True to proceed."""
    all_items = list_checklist_items(client)
    item = next((i for i in all_items if i.id == checklist_item_id), None)
    if item is None:
        raise GlassFrogNotFoundError(
            f"ChecklistItem {checklist_item_id} not found"
        )
    backup_record("checklist_items", item)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="checklist_items", record=item.model_dump()
        )
    client.delete(f"/checklist_items/{checklist_item_id}")
    return item
