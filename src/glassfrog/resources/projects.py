"""Operations for GlassFrog projects."""

from __future__ import annotations

from glassfrog.backup import backup_record
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import DeleteRequiresForceError, GlassFrogNotFoundError
from glassfrog.models import Project


def list_projects(
    client: GlassFrogClient,
    circle_id: int | None = None,
) -> list[Project]:
    """Return all projects, optionally filtered by circle_id."""
    params: dict[str, int] = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/projects", params=params or None)
    return [Project.model_validate(item) for item in data.get("projects", [])]


def create_project(
    client: GlassFrogClient,
    description: str,
    circle_id: int,
    role_id: int,
    person_id: int,
    status: str = "Current",
) -> Project:
    """Create a new project and return the created model."""
    data = client.post(
        "/projects",
        body={
            "projects": [
                {
                    "description": description,
                    "circle_id": circle_id,
                    "role_id": role_id,
                    "person_id": person_id,
                    "status": status,
                }
            ]
        },
    )
    return Project.model_validate(data["projects"][0])


def update_project(
    client: GlassFrogClient, project_id: int, **fields: object
) -> None:
    """Update an existing project's fields."""
    client.patch(f"/projects/{project_id}", body={"projects": [fields]})


def delete_project(
    client: GlassFrogClient, project_id: int, *, force: bool = False
) -> Project:
    """Delete a project. Backs up first; requires force=True to proceed."""
    all_projects = list_projects(client)
    project = next((p for p in all_projects if p.id == project_id), None)
    if project is None:
        raise GlassFrogNotFoundError(f"Project {project_id} not found")
    backup_record("projects", project)
    if not force:
        raise DeleteRequiresForceError(
            resource_type="projects", record=project.model_dump()
        )
    client.delete(f"/projects/{project_id}")
    return project
