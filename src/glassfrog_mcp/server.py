"""FastMCP server wrapping all GlassFrog SDK operations as MCP tools."""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from glassfrog.backup import backup_full
from glassfrog.client import GlassFrogClient
from glassfrog.resources import (
    actions,
    assignments,
    checklist_items,
    circles,
    custom_fields,
    domains,
    metrics,
    people,
    policies,
    projects,
    proposals,
    roles,
    tensions,
)

mcp = FastMCP("glassfrog")
_client: GlassFrogClient | None = None


def get_client() -> GlassFrogClient:
    """Lazily initialise and return the GlassFrog API client."""
    global _client  # noqa: PLW0603
    if _client is None:
        _client = GlassFrogClient.from_key_file()
    return _client


# ---------------------------------------------------------------------------
# Prompt: describe server capabilities
# ---------------------------------------------------------------------------


@mcp.prompt()
def glassfrog_guide() -> str:
    """Guide for using GlassFrog MCP tools to manage Holacracy governance."""
    return """# GlassFrog MCP Tools Guide

You have access to the GlassFrog API for managing Holacracy governance at Precision Nutrition.

## Key Circle IDs
- 272: PN Company (top-level)
- 432: Financial Operations
- 1281: People Operations
- 7215: Coaching and Education Operations
- 100741: Growth & Customer Experience
- 100747: Technology

## Common Workflows

### Get all policies for a circle
Use glassfrog_policies_list with the circle_id parameter.
Example: glassfrog_policies_list(circle_id=272) returns all PN Company policies.

### Find a person and their assignments
1. glassfrog_people_get(email="someone@precisionnutrition.com")
2. Use the person's ID: glassfrog_assignments_list(person_id=<id>)

### Explore circle structure
1. glassfrog_circles_list() to see all circles
2. glassfrog_roles_list(circle_id=<id>) to see roles in a circle
3. glassfrog_people_list(circle_id=<id>) to see who's in a circle

### Generate a policy proposal
1. glassfrog_policies_list(circle_id=<id>) to review existing policies
2. glassfrog_circles_get(circle_id=<id>) to get circle context
3. Draft the proposal text based on the context

## Safety Rules
- ALWAYS run glassfrog_backup() before making batch changes
- Delete operations require force=True and automatically back up the record
- When in doubt, use read operations first to understand the current state

## Available Tools

### Read (all resources)
- glassfrog_circles_list / glassfrog_circles_get
- glassfrog_roles_list / glassfrog_roles_get
- glassfrog_people_list / glassfrog_people_get (supports email lookup)
- glassfrog_assignments_list (filter by circle_id or person_id)
- glassfrog_projects_list
- glassfrog_metrics_list
- glassfrog_checklist_items_list
- glassfrog_custom_fields_list
- glassfrog_policies_list
- glassfrog_domains_list
- glassfrog_actions_list
- glassfrog_tensions_list
- glassfrog_proposals_list

### Write (where supported)
- glassfrog_{resource}_create -- Create records
- glassfrog_{resource}_update -- Update records
- glassfrog_{resource}_delete -- Delete with backup (requires force=True)

### Utility
- glassfrog_backup -- Full backup of all data
"""


# ---------------------------------------------------------------------------
# READ TOOLS
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_circles_list(circle_id: int | None = None) -> list[dict]:
    """List all GlassFrog circles. Optionally filter by parent circle_id."""
    return [
        c.model_dump()
        for c in circles.list_circles(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_circles_get(circle_id: int) -> dict:
    """Get a single circle by ID. Returns name, strategy, linked roles/policies/domains."""
    return circles.get_circle(get_client(), circle_id).model_dump()


@mcp.tool()
def glassfrog_roles_list(circle_id: int | None = None) -> list[dict]:
    """List all roles. Optionally filter by circle_id."""
    return [
        r.model_dump()
        for r in roles.list_roles(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_roles_get(role_id: int) -> dict:
    """Get a single role by ID. Returns name, purpose, accountabilities, domains."""
    return roles.get_role(get_client(), role_id).model_dump()


@mcp.tool()
def glassfrog_people_list(circle_id: int | None = None) -> list[dict]:
    """List all people. Optionally filter by circle_id."""
    return [
        p.model_dump()
        for p in people.list_people(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_people_get(
    person_id: int | None = None,
    email: str | None = None,
) -> dict:
    """Get a person by ID or email. Provide exactly one."""
    client = get_client()
    if email:
        result = people.get_person_by_email(client, email)
        if result is None:
            return {"error": f"No person found with email: {email}"}
        return result.model_dump()
    if person_id is None:
        return {"error": "Provide either person_id or email"}
    return people.get_person(client, person_id).model_dump()


@mcp.tool()
def glassfrog_assignments_list(
    circle_id: int | None = None,
    person_id: int | None = None,
) -> list[dict]:
    """List assignments. Filter by circle_id and/or person_id."""
    return [
        a.model_dump()
        for a in assignments.list_assignments(
            get_client(), circle_id=circle_id, person_id=person_id
        )
    ]


@mcp.tool()
def glassfrog_projects_list(circle_id: int | None = None) -> list[dict]:
    """List all projects. Optionally filter by circle_id."""
    return [
        p.model_dump()
        for p in projects.list_projects(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_metrics_list(circle_id: int | None = None) -> list[dict]:
    """List all metrics. Optionally filter by circle_id."""
    return [
        m.model_dump()
        for m in metrics.list_metrics(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_checklist_items_list(circle_id: int | None = None) -> list[dict]:
    """List all checklist items. Optionally filter by circle_id."""
    return [
        c.model_dump()
        for c in checklist_items.list_checklist_items(
            get_client(), circle_id=circle_id
        )
    ]


@mcp.tool()
def glassfrog_custom_fields_list() -> list[dict]:
    """List all custom fields."""
    return [
        c.model_dump()
        for c in custom_fields.list_custom_fields(get_client())
    ]


@mcp.tool()
def glassfrog_policies_list(circle_id: int | None = None) -> list[dict]:
    """List all policies. Optionally filter by circle_id. Key circle: PN Company = 272."""
    return [
        p.model_dump()
        for p in policies.list_policies(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_domains_list() -> list[dict]:
    """List all domains."""
    return [
        d.model_dump()
        for d in domains.list_domains(get_client())
    ]


@mcp.tool()
def glassfrog_actions_list(circle_id: int | None = None) -> list[dict]:
    """List all actions/tasks. Optionally filter by circle_id."""
    return [
        a.model_dump()
        for a in actions.list_actions(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_tensions_list(circle_id: int | None = None) -> list[dict]:
    """List all tensions. Optionally filter by circle_id."""
    return [
        t.model_dump()
        for t in tensions.list_tensions(get_client(), circle_id=circle_id)
    ]


@mcp.tool()
def glassfrog_proposals_list() -> list[dict]:
    """List all async governance proposals."""
    return [
        p.model_dump()
        for p in proposals.list_proposals(get_client())
    ]


# ---------------------------------------------------------------------------
# WRITE TOOLS -- People
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_people_create(name: str, email: str) -> dict:
    """Create a new person."""
    return people.create_person(get_client(), name=name, email=email).model_dump()


@mcp.tool()
def glassfrog_people_update(
    person_id: int,
    name: str | None = None,
    email: str | None = None,
) -> str:
    """Update a person's details."""
    fields: dict[str, Any] = {
        k: v
        for k, v in {"name": name, "email": email}.items()
        if v is not None
    }
    people.update_person(get_client(), person_id, **fields)
    return f"Updated person {person_id}"


@mcp.tool()
def glassfrog_people_delete(person_id: int, force: bool = False) -> dict:
    """Delete a person. Requires force=True. Always backs up first."""
    return people.delete_person(get_client(), person_id, force=force).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Assignments
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_assignments_create(
    person_id: int,
    role_id: int,
    focus: str = "",
    exclude_from_meetings: bool = False,
) -> dict:
    """Create a new role assignment."""
    return assignments.create_assignment(
        get_client(),
        person_id=person_id,
        role_id=role_id,
        focus=focus,
        exclude_from_meetings=exclude_from_meetings,
    ).model_dump()


@mcp.tool()
def glassfrog_assignments_update(
    assignment_id: int,
    focus: str | None = None,
    exclude_from_meetings: bool | None = None,
) -> str:
    """Update an assignment's details."""
    fields: dict[str, Any] = {}
    if focus is not None:
        fields["focus"] = focus
    if exclude_from_meetings is not None:
        fields["exclude_from_meetings"] = exclude_from_meetings
    assignments.update_assignment(get_client(), assignment_id, **fields)
    return f"Updated assignment {assignment_id}"


@mcp.tool()
def glassfrog_assignments_delete(
    assignment_id: int,
    force: bool = False,
) -> dict:
    """Delete an assignment. Requires force=True. Always backs up first."""
    return assignments.delete_assignment(
        get_client(), assignment_id, force=force
    ).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Projects
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_projects_create(
    description: str,
    circle_id: int,
    role_id: int,
    person_id: int,
    status: str = "Current",
) -> dict:
    """Create a new project."""
    return projects.create_project(
        get_client(),
        description=description,
        circle_id=circle_id,
        role_id=role_id,
        person_id=person_id,
        status=status,
    ).model_dump()


@mcp.tool()
def glassfrog_projects_update(
    project_id: int,
    description: str | None = None,
    status: str | None = None,
) -> str:
    """Update a project's details."""
    fields: dict[str, Any] = {}
    if description is not None:
        fields["description"] = description
    if status is not None:
        fields["status"] = status
    projects.update_project(get_client(), project_id, **fields)
    return f"Updated project {project_id}"


@mcp.tool()
def glassfrog_projects_delete(
    project_id: int,
    force: bool = False,
) -> dict:
    """Delete a project. Requires force=True. Always backs up first."""
    return projects.delete_project(
        get_client(), project_id, force=force
    ).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Metrics
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_metrics_create(
    description: str,
    circle_id: int,
    role_id: int,
    frequency: str = "Weekly",
    link: str = "",
    is_global: bool = False,
) -> dict:
    """Create a new metric."""
    return metrics.create_metric(
        get_client(),
        description=description,
        frequency=frequency,
        circle_id=circle_id,
        role_id=role_id,
        link=link,
        is_global=is_global,
    ).model_dump()


@mcp.tool()
def glassfrog_metrics_update(
    metric_id: int,
    description: str | None = None,
    frequency: str | None = None,
    link: str | None = None,
) -> str:
    """Update a metric's details."""
    fields: dict[str, Any] = {}
    if description is not None:
        fields["description"] = description
    if frequency is not None:
        fields["frequency"] = frequency
    if link is not None:
        fields["link"] = link
    metrics.update_metric(get_client(), metric_id, **fields)
    return f"Updated metric {metric_id}"


@mcp.tool()
def glassfrog_metrics_delete(
    metric_id: int,
    force: bool = False,
) -> dict:
    """Delete a metric. Requires force=True. Always backs up first."""
    return metrics.delete_metric(
        get_client(), metric_id, force=force
    ).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Checklist Items
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_checklist_items_create(
    description: str,
    frequency: str,
    circle_id: int,
    role_id: int,
    link: str = "",
    is_global: bool = False,
) -> dict:
    """Create a new checklist item."""
    return checklist_items.create_checklist_item(
        get_client(),
        description=description,
        frequency=frequency,
        circle_id=circle_id,
        role_id=role_id,
        link=link,
        is_global=is_global,
    ).model_dump()


@mcp.tool()
def glassfrog_checklist_items_update(
    checklist_item_id: int,
    description: str | None = None,
    frequency: str | None = None,
    link: str | None = None,
) -> str:
    """Update a checklist item's details."""
    fields: dict[str, Any] = {}
    if description is not None:
        fields["description"] = description
    if frequency is not None:
        fields["frequency"] = frequency
    if link is not None:
        fields["link"] = link
    checklist_items.update_checklist_item(
        get_client(), checklist_item_id, **fields
    )
    return f"Updated checklist item {checklist_item_id}"


@mcp.tool()
def glassfrog_checklist_items_delete(
    checklist_item_id: int,
    force: bool = False,
) -> dict:
    """Delete a checklist item. Requires force=True. Always backs up first."""
    return checklist_items.delete_checklist_item(
        get_client(), checklist_item_id, force=force
    ).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Custom Fields
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_custom_fields_create(
    field_name: str,
    field_value: str,
    role_id: int,
) -> dict:
    """Create a new custom field."""
    return custom_fields.create_custom_field(
        get_client(),
        field_name=field_name,
        field_value=field_value,
        role_id=role_id,
    ).model_dump()


@mcp.tool()
def glassfrog_custom_fields_update(
    custom_field_id: int,
    field_name: str | None = None,
    field_value: str | None = None,
) -> str:
    """Update a custom field's details."""
    fields: dict[str, Any] = {}
    if field_name is not None:
        fields["field_name"] = field_name
    if field_value is not None:
        fields["field_value"] = field_value
    custom_fields.update_custom_field(get_client(), custom_field_id, **fields)
    return f"Updated custom field {custom_field_id}"


@mcp.tool()
def glassfrog_custom_fields_delete(
    custom_field_id: int,
    force: bool = False,
) -> dict:
    """Delete a custom field. Requires force=True. Always backs up first."""
    return custom_fields.delete_custom_field(
        get_client(), custom_field_id, force=force
    ).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Actions
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_actions_create(
    description: str,
    circle_id: int,
    person_id: int,
) -> dict:
    """Create a new action/task."""
    return actions.create_action(
        get_client(),
        description=description,
        circle_id=circle_id,
        person_id=person_id,
    ).model_dump()


@mcp.tool()
def glassfrog_actions_update(
    action_id: int,
    description: str | None = None,
) -> str:
    """Update an action's details."""
    fields: dict[str, Any] = {}
    if description is not None:
        fields["description"] = description
    actions.update_action(get_client(), action_id, **fields)
    return f"Updated action {action_id}"


@mcp.tool()
def glassfrog_actions_delete(
    action_id: int,
    force: bool = False,
) -> dict:
    """Delete an action. Requires force=True. Always backs up first."""
    return actions.delete_action(
        get_client(), action_id, force=force
    ).model_dump()


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Tensions (create and update only, no delete)
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_tensions_create(
    agenda_label: str,
    circle_id: int,
    person_id: int,
    body: str = "",
) -> dict:
    """Create a new tension."""
    return tensions.create_tension(
        get_client(),
        agenda_label=agenda_label,
        circle_id=circle_id,
        person_id=person_id,
        body=body,
    ).model_dump()


@mcp.tool()
def glassfrog_tensions_update(
    tension_id: int,
    agenda_label: str | None = None,
    body: str | None = None,
) -> str:
    """Update a tension's details."""
    fields: dict[str, Any] = {}
    if agenda_label is not None:
        fields["agenda_label"] = agenda_label
    if body is not None:
        fields["body"] = body
    tensions.update_tension(get_client(), tension_id, **fields)
    return f"Updated tension {tension_id}"


# ---------------------------------------------------------------------------
# WRITE TOOLS -- Proposals (create only)
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_proposals_create(proposal_data: dict[str, Any]) -> dict:
    """Create a new async governance proposal. Pass the full proposal body as a dict."""
    return proposals.create_proposal(
        get_client(), proposal_data=proposal_data
    ).model_dump()


# ---------------------------------------------------------------------------
# UTILITY TOOLS
# ---------------------------------------------------------------------------


@mcp.tool()
def glassfrog_backup() -> str:
    """Create a full timestamped backup of all GlassFrog data. Returns backup directory path."""
    path = backup_full(get_client())
    return str(path)
