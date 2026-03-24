"""Operations for GlassFrog metrics."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError, GlassFrogNotFoundError
from glassfrog.models import Metric


def list_metrics(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Metric]:
    """Return all metrics, optionally filtered by circle_id.

    Uses Metric.from_api() to handle the 'global' -> 'is_global' rename.
    """
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/metrics", params=params or None)
    return [Metric.from_api(item) for item in data.get("metrics", [])]


def create_metric(
    client: GlassFrogClient,
    description: str,
    frequency: str,
    circle_id: int,
    role_id: int,
    link: str = "",
    is_global: bool = False,
) -> Metric:
    """Create a new metric and return the created model."""
    data = client.post(
        "/metrics",
        body={
            "metrics": [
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
    return Metric.from_api(data["metrics"][0])


def update_metric(
    client: GlassFrogClient, metric_id: int, **fields: object
) -> None:
    """Update an existing metric's fields."""
    client.patch(f"/metrics/{metric_id}", body={"metrics": [fields]})


def delete_metric(
    client: GlassFrogClient, metric_id: int, *, force: bool = False
) -> Metric:
    """Delete a metric. Backs up first; requires force=True to proceed."""
    all_metrics = list_metrics(client)
    metric = next((m for m in all_metrics if m.id == metric_id), None)
    if metric is None:
        raise GlassFrogNotFoundError(f"Metric {metric_id} not found")
    backup_record("metrics", metric)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="metrics", record=metric.model_dump()
        )
    client.delete(f"/metrics/{metric_id}")
    return metric
