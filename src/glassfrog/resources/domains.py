"""Read-only operations for GlassFrog domains."""

from __future__ import annotations

from glassfrog.client import GlassFrogClient
from glassfrog.models import Domain


def list_domains(client: GlassFrogClient) -> list[Domain]:
    """Return all domains."""
    data = client.get("/domains")
    return [Domain.model_validate(item) for item in data.get("domains", [])]
