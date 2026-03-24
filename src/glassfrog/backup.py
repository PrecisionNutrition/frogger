"""Backup utilities for GlassFrog data."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import BaseModel

from glassfrog.exceptions import GlassFrogAuthError

if TYPE_CHECKING:
    from glassfrog.client import GlassFrogClient

BACKUP_DIR = Path.home() / ".config" / "glassfrog" / "backups"

_RESOURCE_ENDPOINTS = (
    "circles",
    "roles",
    "people",
    "assignments",
    "projects",
    "metrics",
    "checklist_items",
    "custom_fields",
    "policies",
    "domains",
    "actions",
    "tensions",
    "proposals",
)


def _timestamp() -> str:
    """Return a filesystem-safe UTC timestamp."""
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def backup_record(resource_type: str, record: BaseModel) -> Path:
    """Save a single record to BACKUP_DIR/records/{resource}/{id}-{timestamp}.json.

    Returns the path to the created file.
    """
    data = record.model_dump(mode="json")
    record_id = data.get("id", "unknown")
    dest_dir = BACKUP_DIR / "records" / resource_type
    dest_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{record_id}-{_timestamp()}.json"
    dest = dest_dir / filename
    dest.write_text(json.dumps(data, indent=2))
    return dest


def backup_full(client: GlassFrogClient) -> Path:
    """GET all resources and save to BACKUP_DIR/{timestamp}/ with one JSON per resource.

    Returns the path to the timestamped backup directory.
    """
    dest_dir = BACKUP_DIR / _timestamp()
    dest_dir.mkdir(parents=True, exist_ok=True)

    for endpoint in _RESOURCE_ENDPOINTS:
        try:
            response = client.get(f"/{endpoint}")
        except GlassFrogAuthError:
            raise  # Auth errors should not be silently swallowed
        except Exception:
            # Skip resources that fail (e.g., endpoint not available)
            continue

        dest = dest_dir / f"{endpoint}.json"
        dest.write_text(json.dumps(response, indent=2))

    return dest_dir
