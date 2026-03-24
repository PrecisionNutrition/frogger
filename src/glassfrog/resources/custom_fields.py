"""Operations for GlassFrog custom fields."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError, GlassFrogNotFoundError
from glassfrog.models import CustomField


def list_custom_fields(client: GlassFrogClient) -> list[CustomField]:
    """Return all custom fields."""
    data = client.get("/custom_fields")
    return [
        CustomField.model_validate(item)
        for item in data.get("custom_fields", [])
    ]


def create_custom_field(
    client: GlassFrogClient,
    field_name: str,
    field_value: str,
    role_id: int,
) -> CustomField:
    """Create a new custom field and return the created model."""
    data = client.post(
        "/custom_fields",
        body={
            "custom_fields": [
                {
                    "field_name": field_name,
                    "field_value": field_value,
                    "role_id": role_id,
                }
            ]
        },
    )
    return CustomField.model_validate(data["custom_fields"][0])


def update_custom_field(
    client: GlassFrogClient, custom_field_id: int, **fields: object
) -> None:
    """Update an existing custom field's fields."""
    client.patch(
        f"/custom_fields/{custom_field_id}",
        body={"custom_fields": [fields]},
    )


def delete_custom_field(
    client: GlassFrogClient, custom_field_id: int, *, force: bool = False
) -> CustomField:
    """Delete a custom field. Backs up first; requires force=True to proceed."""
    all_fields = list_custom_fields(client)
    field = next((f for f in all_fields if f.id == custom_field_id), None)
    if field is None:
        raise GlassFrogNotFoundError(
            f"CustomField {custom_field_id} not found"
        )
    backup_record("custom_fields", field)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="custom_fields", record=field.model_dump()
        )
    client.delete(f"/custom_fields/{custom_field_id}")
    return field
