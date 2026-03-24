"""Tests for glassfrog.models — Pydantic v2 frozen models."""

import pytest
from pydantic import ValidationError

from glassfrog.models import (
    Circle,
    CircleLinks,
    Role,
    RoleLinks,
    Person,
    PersonLinks,
    Assignment,
    AssignmentLinks,
    Project,
    ProjectLinks,
    Metric,
    MetricLinks,
    ChecklistItem,
    ChecklistItemLinks,
    CustomField,
    CustomFieldLinks,
    Policy,
    PolicyLinks,
    Domain,
    Action,
    ActionLinks,
    Tension,
    TensionLinks,
    Proposal,
    Organization,
    OrganizationLinks,
)


# ── Circle ───────────────────────────────────────────────────────


class TestCircle:
    RAW = {
        "id": 100,
        "name": "General Company",
        "short_name": "GCC",
        "strategy": "Be awesome",
        "organization_id": 1,
        "links": {
            "roles": [10, 20],
            "policies": [5],
            "domain": [2],
            "supported_role": 10,
        },
    }

    def test_parse(self):
        c = Circle(**self.RAW)
        assert c.id == 100
        assert c.name == "General Company"
        assert c.links.roles == [10, 20]

    def test_frozen(self):
        c = Circle(**self.RAW)
        with pytest.raises(ValidationError):
            c.name = "New Name"

    def test_extra_ignored(self):
        data = {**self.RAW, "unknown_field": "xyz"}
        c = Circle(**data)
        assert not hasattr(c, "unknown_field")


# ── Role ─────────────────────────────────────────────────────────


class TestRole:
    RAW = {
        "id": 200,
        "name": "Lead Link",
        "name_with_circle_for_core_roles": "Lead Link (GCC)",
        "purpose": "Hold the purpose",
        "organization_id": 1,
        "is_core": True,
        "elected_until": None,
        "tag_names": ["leadership"],
        "links": {
            "circle": 100,
            "supporting_circle": 101,
            "domains": [3],
            "accountabilities": [4],
            "people": [50],
        },
    }

    def test_parse(self):
        r = Role(**self.RAW)
        assert r.id == 200
        assert r.is_core is True
        assert r.links.circle == 100

    def test_frozen(self):
        r = Role(**self.RAW)
        with pytest.raises(ValidationError):
            r.name = "Other"


# ── Person ───────────────────────────────────────────────────────


class TestPerson:
    RAW = {
        "id": 50,
        "name": "Alice Example",
        "email": "alice@example.com",
        "external_id": None,
        "tag_names": [],
        "links": {"circles": [100], "organizations": [1]},
    }

    def test_parse(self):
        p = Person(**self.RAW)
        assert p.email == "alice@example.com"
        assert p.links.circles == [100]


# ── Assignment ───────────────────────────────────────────────────


class TestAssignment:
    RAW = {
        "id": 300,
        "election": "2025-06-01",
        "exclude_from_meetings": False,
        "focus": "Strategy",
        "links": {"person": 50, "role": 200},
    }

    def test_parse(self):
        a = Assignment(**self.RAW)
        assert a.links.person == 50
        assert a.focus == "Strategy"


# ── Project ──────────────────────────────────────────────────────


class TestProject:
    RAW = {
        "id": 400,
        "description": "Build frogger CLI",
        "status": "active",
        "link": "https://github.com/example",
        "value": 5.0,
        "effort": 3.0,
        "private_to_circle": False,
        "note": "In progress",
        "roi": 1.67,
        "archived_at": None,
        "type": None,
        "created_at": "2025-01-01T00:00:00Z",
        "links": {
            "person": 50,
            "circle": 100,
            "role": 200,
            "accountability": None,
        },
    }

    def test_parse(self):
        p = Project(**self.RAW)
        assert p.description == "Build frogger CLI"
        assert p.links.circle == 100


# ── Metric (with from_api) ──────────────────────────────────────


class TestMetric:
    RAW_API = {
        "id": 500,
        "description": "Revenue",
        "frequency": "Weekly",
        "link": None,
        "global": True,
        "links": {"circle": 100, "role": 200},
    }

    def test_from_api_renames_global(self):
        m = Metric.from_api(self.RAW_API)
        assert m.is_global is True
        assert m.id == 500

    def test_direct_construction(self):
        m = Metric(
            id=500,
            description="Revenue",
            is_global=False,
            links=MetricLinks(circle=100, role=200),
        )
        assert m.is_global is False


# ── ChecklistItem (with from_api) ───────────────────────────────


class TestChecklistItem:
    RAW_API = {
        "id": 600,
        "description": "Update board",
        "frequency": "Weekly",
        "link": None,
        "global": False,
        "links": {"circle": 100, "role": 200},
    }

    def test_from_api_renames_global(self):
        ci = ChecklistItem.from_api(self.RAW_API)
        assert ci.is_global is False

    def test_frozen(self):
        ci = ChecklistItem.from_api(self.RAW_API)
        with pytest.raises(ValidationError):
            ci.description = "other"


# ── CustomField ──────────────────────────────────────────────────


class TestCustomField:
    RAW = {
        "id": 700,
        "field_name": "Department",
        "field_value": "Engineering",
        "linked_field_value": None,
        "links": {"role": 200},
    }

    def test_parse(self):
        cf = CustomField(**self.RAW)
        assert cf.field_name == "Department"


# ── Policy ───────────────────────────────────────────────────────


class TestPolicy:
    RAW = {
        "id": 800,
        "title": "Expense policy",
        "body": "All expenses over $500 need approval",
        "tag_names": ["finance"],
        "links": {"role": 200, "circle": 100, "domain": 2},
    }

    def test_parse(self):
        p = Policy(**self.RAW)
        assert p.title == "Expense policy"
        assert p.links.domain == 2


# ── Domain ───────────────────────────────────────────────────────


class TestDomain:
    def test_parse(self):
        d = Domain(id=2, description="Company finances")
        assert d.description == "Company finances"


# ── Action ───────────────────────────────────────────────────────


class TestAction:
    RAW = {
        "id": 900,
        "description": "Follow up with vendor",
        "completed_at": None,
        "note": None,
        "position": 1,
        "private_to_circle": False,
        "trigger": None,
        "trigger_event": None,
        "links": {"person": 50, "circle": 100, "role": 200},
    }

    def test_parse(self):
        a = Action(**self.RAW)
        assert a.id == 900
        assert a.links.person == 50


# ── Tension ──────────────────────────────────────────────────────


class TestTension:
    RAW = {
        "id": 1000,
        "agenda_label": "Budget discussion",
        "created_at": "2025-01-15T10:00:00Z",
        "impacted_role_id": 200,
        "label": "Budget",
        "meeting_type": "governance",
        "proposal_status": None,
        "body": "We need more budget",
        "links": {"person": 50, "circle": 100},
    }

    def test_parse(self):
        t = Tension(**self.RAW)
        assert t.body == "We need more budget"


# ── Proposal ─────────────────────────────────────────────────────


class TestProposal:
    RAW = {
        "id": 1100,
        "status": "open",
        "received_response_count": 3,
        "expected_response_count": 5,
        "current_responders": [50, 51],
        "possible_responders": [50, 51, 52, 53, 54],
        "proposed_at": "2025-02-01",
        "escalated_at": None,
    }

    def test_parse(self):
        p = Proposal(**self.RAW)
        assert p.received_response_count == 3
        assert len(p.possible_responders) == 5


# ── Organization ─────────────────────────────────────────────────


class TestOrganization:
    RAW = {
        "id": 1,
        "name": "Acme Corp",
        "preferred_locale": "en",
        "links": {"circles": [100, 101]},
    }

    def test_parse(self):
        o = Organization(**self.RAW)
        assert o.name == "Acme Corp"
        assert o.links.circles == [100, 101]
