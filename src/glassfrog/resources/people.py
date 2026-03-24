"""Operations for GlassFrog people."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError
from glassfrog.models import Person


def list_people(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Person]:
    """Return all people, optionally filtered by circle_id."""
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/people", params=params or None)
    return [Person.model_validate(item) for item in data.get("people", [])]


def get_person(client: GlassFrogClient, person_id: int) -> Person:
    """Return a single person by ID."""
    data = client.get(f"/people/{person_id}")
    return Person.model_validate(data["people"][0])


def get_person_by_email(client: GlassFrogClient, email: str) -> Person | None:
    """Find a person by email (case-insensitive). Returns None if not found."""
    people = list_people(client)
    normalized = email.lower()
    for person in people:
        if person.email is not None and person.email.lower() == normalized:
            return person
    return None


def create_person(client: GlassFrogClient, name: str, email: str) -> Person:
    """Create a new person and return the created model."""
    data = client.post("/people", body={"people": [{"name": name, "email": email}]})
    return Person.model_validate(data["people"][0])


def update_person(client: GlassFrogClient, person_id: int, **fields: object) -> None:
    """Update an existing person's fields."""
    client.patch(f"/people/{person_id}", body={"people": [fields]})


def delete_person(
    client: GlassFrogClient, person_id: int, *, force: bool = False
) -> Person:
    """Delete a person. Backs up first; requires force=True to proceed."""
    person = get_person(client, person_id)
    backup_record("people", person)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="people", record=person.model_dump()
        )
    client.delete(f"/people/{person_id}")
    return person
