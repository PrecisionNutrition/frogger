"""Operations for GlassFrog assignments."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError, GlassFrogNotFoundError
from glassfrog.models import Assignment


def list_assignments(
    client: GlassFrogClient,
    circle_id: int | None = None,
    person_id: int | None = None,
) -> list[Assignment]:
    """Return all assignments, optionally filtered by person_id. circle_id not supported by API."""
    params: dict[str, int] = {}
    if person_id is not None:
        params["person_id"] = person_id
    data = client.get("/assignments", params=params or None)
    return [
        Assignment.model_validate(item)
        for item in data.get("assignments", [])
    ]


def create_assignment(
    client: GlassFrogClient,
    person_id: int,
    role_id: int,
    focus: str = "",
    exclude_from_meetings: bool = False,
) -> Assignment:
    """Create a new assignment and return the created model."""
    data = client.post(
        "/assignments",
        body={
            "assignments": [
                {
                    "person_id": person_id,
                    "role_id": role_id,
                    "focus": focus,
                    "exclude_from_meetings": exclude_from_meetings,
                }
            ]
        },
    )
    return Assignment.model_validate(data["assignments"][0])


def update_assignment(
    client: GlassFrogClient, assignment_id: int, **fields: object
) -> None:
    """Update an existing assignment's fields."""
    client.patch(f"/assignments/{assignment_id}", body={"assignments": [fields]})


def delete_assignment(
    client: GlassFrogClient, assignment_id: int, *, force: bool = False
) -> Assignment:
    """Delete an assignment. Backs up first; requires force=True to proceed."""
    all_assignments = list_assignments(client)
    assignment = next((a for a in all_assignments if a.id == assignment_id), None)
    if assignment is None:
        raise GlassFrogNotFoundError(f"Assignment {assignment_id} not found")
    backup_record("assignments", assignment)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="assignments", record=assignment.model_dump()
        )
    client.delete(f"/assignments/{assignment_id}")
    return assignment
