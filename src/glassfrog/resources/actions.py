"""Operations for GlassFrog actions."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError, GlassFrogNotFoundError
from glassfrog.models import Action


def list_actions(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Action]:
    """Return all actions, optionally filtered by circle_id."""
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/actions", params=params or None)
    return [Action.model_validate(item) for item in data.get("actions", [])]


def create_action(
    client: GlassFrogClient,
    description: str,
    circle_id: int,
    person_id: int,
) -> Action:
    """Create a new action and return the created model."""
    data = client.post(
        "/actions",
        body={
            "actions": [
                {
                    "description": description,
                    "circle_id": circle_id,
                    "person_id": person_id,
                }
            ]
        },
    )
    return Action.model_validate(data["actions"][0])


def update_action(
    client: GlassFrogClient, action_id: int, **fields: object
) -> None:
    """Update an existing action's fields."""
    client.patch(f"/actions/{action_id}", body={"actions": [fields]})


def delete_action(
    client: GlassFrogClient, action_id: int, *, force: bool = False
) -> Action:
    """Delete an action. Backs up first; requires force=True to proceed."""
    all_actions = list_actions(client)
    action = next((a for a in all_actions if a.id == action_id), None)
    if action is None:
        raise GlassFrogNotFoundError(f"Action {action_id} not found")
    backup_record("actions", action)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="actions", record=action.model_dump()
        )
    client.delete(f"/actions/{action_id}")
    return action
