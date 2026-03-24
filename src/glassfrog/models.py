"""Frozen Pydantic v2 models for all GlassFrog API v3 resources."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class _FrozenModel(BaseModel):
    """Base model: frozen (immutable) and ignores extra fields."""

    model_config = ConfigDict(frozen=True, extra="ignore")


# ── Links models ─────────────────────────────────────────────────


class CircleLinks(_FrozenModel):
    roles: list[int] = []
    policies: list[int] = []
    domain: list[int] = []
    supported_role: int | None = None


class RoleLinks(_FrozenModel):
    circle: int | None = None
    supporting_circle: int | None = None
    domains: list[int] = []
    accountabilities: list[int] = []
    people: list[int] = []


class PersonLinks(_FrozenModel):
    circles: list[int] = []
    organizations: list[int] = []


class AssignmentLinks(_FrozenModel):
    person: int | None = None
    role: int | None = None


class ProjectLinks(_FrozenModel):
    person: int | None = None
    circle: int | None = None
    role: int | None = None
    accountability: int | None = None


class MetricLinks(_FrozenModel):
    circle: int | None = None
    role: int | None = None


class ChecklistItemLinks(_FrozenModel):
    circle: int | None = None
    role: int | None = None


class CustomFieldLinks(_FrozenModel):
    role: int | None = None


class PolicyLinks(_FrozenModel):
    role: int | None = None
    circle: int | None = None
    domain: int | None = None


class ActionLinks(_FrozenModel):
    person: int | None = None
    circle: int | None = None
    role: int | None = None


class TensionLinks(_FrozenModel):
    person: int | None = None
    circle: int | None = None


class OrganizationLinks(_FrozenModel):
    circles: list[int] = []


# ── Resource models ──────────────────────────────────────────────


class Circle(_FrozenModel):
    id: int
    name: str
    short_name: str | None = None
    strategy: str | None = None
    organization_id: int | None = None
    links: CircleLinks = CircleLinks()


class Role(_FrozenModel):
    id: int
    name: str
    name_with_circle_for_core_roles: str | None = None
    purpose: str | None = None
    organization_id: int | None = None
    is_core: bool = False
    elected_until: str | None = None
    tag_names: list[str] = []
    links: RoleLinks = RoleLinks()


class Person(_FrozenModel):
    id: int
    name: str
    email: str | None = None
    external_id: str | None = None
    tag_names: list[str] = []
    links: PersonLinks = PersonLinks()


class Assignment(_FrozenModel):
    id: int
    election: str | None = None
    exclude_from_meetings: bool = False
    focus: str | None = None
    links: AssignmentLinks = AssignmentLinks()


class Project(_FrozenModel):
    id: int
    description: str | None = None
    status: str | None = None
    link: str | None = None
    value: float | None = None
    effort: float | None = None
    private_to_circle: bool = False
    note: str | None = None
    roi: float | None = None
    archived_at: str | None = None
    type: str | None = None
    created_at: str | None = None
    links: ProjectLinks = ProjectLinks()


class Metric(_FrozenModel):
    id: int
    description: str | None = None
    frequency: str | None = None
    link: str | None = None
    is_global: bool = False
    links: MetricLinks = MetricLinks()

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> Metric:
        """Construct from raw API data, renaming 'global' to 'is_global'."""
        cleaned = {k: v for k, v in data.items() if k != "global"}
        if "global" in data:
            cleaned["is_global"] = data["global"]
        return cls(**cleaned)


class ChecklistItem(_FrozenModel):
    id: int
    description: str | None = None
    frequency: str | None = None
    link: str | None = None
    is_global: bool = False
    links: ChecklistItemLinks = ChecklistItemLinks()

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> ChecklistItem:
        """Construct from raw API data, renaming 'global' to 'is_global'."""
        cleaned = {k: v for k, v in data.items() if k != "global"}
        if "global" in data:
            cleaned["is_global"] = data["global"]
        return cls(**cleaned)


class CustomField(_FrozenModel):
    id: int
    field_name: str | None = None
    field_value: str | None = None
    linked_field_value: str | None = None
    links: CustomFieldLinks = CustomFieldLinks()


class Policy(_FrozenModel):
    id: int
    title: str | None = None
    body: str | None = None
    tag_names: list[str] = []
    links: PolicyLinks = PolicyLinks()


class Domain(_FrozenModel):
    id: int
    description: str | None = None


class Action(_FrozenModel):
    id: int
    description: str | None = None
    completed_at: str | None = None
    note: str | None = None
    position: int | None = None
    private_to_circle: bool = False
    trigger: str | bool | None = None
    trigger_event: str | bool | None = None
    links: ActionLinks = ActionLinks()


class Tension(_FrozenModel):
    id: int
    agenda_label: str | None = None
    created_at: str | None = None
    impacted_role_id: int | None = None
    label: str | None = None
    meeting_type: str | None = None
    proposal_status: str | None = None
    body: str | None = None
    links: TensionLinks = TensionLinks()


class Proposal(_FrozenModel):
    id: int
    status: str | None = None
    received_response_count: int = 0
    expected_response_count: int = 0
    current_responders: list[int] = []
    possible_responders: list[int] = []
    proposed_at: str | None = None
    escalated_at: str | None = None


class Organization(_FrozenModel):
    id: int
    name: str
    preferred_locale: str | None = None
    links: OrganizationLinks = OrganizationLinks()
