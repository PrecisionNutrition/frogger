"""
Live integration tests — GET endpoints only.
Run with: pytest tests/integration/ -m integration -v -s
SAFETY: No POST/PATCH/DELETE calls. Read-only.
"""
import pytest
from glassfrog.resources import (
    circles, roles, people, assignments, projects, metrics,
    checklist_items, custom_fields, policies, domains, actions,
    tensions, proposals,
)

pytestmark = pytest.mark.integration


# --- Circles ---

def test_list_circles(real_client):
    result = circles.list_circles(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} circles")
    for c in result[:5]:
        print(f"    {c.id}: {c.name}")


def test_get_circle_pn_company(real_client):
    result = circles.get_circle(real_client, 272)
    assert result.name == "PN Company"
    assert result.organization_id == 50
    print(f"\n  Circle: {result.name}")
    print(f"  Strategy: {result.strategy[:80]}...")


def test_list_circles_filtered(real_client):
    all_c = circles.list_circles(real_client)
    filtered = circles.list_circles(real_client, circle_id=272)
    assert len(filtered) == 1
    assert filtered[0].id == 272
    print(f"\n  All: {len(all_c)}, filtered by 272: {len(filtered)}")


# --- Roles ---

def test_list_roles(real_client):
    result = roles.list_roles(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} roles")


def test_list_roles_by_circle(real_client):
    result = roles.list_roles(real_client, circle_id=272)
    assert len(result) > 0
    print(f"\n  Found {len(result)} roles in PN Company:")
    for r in result[:5]:
        print(f"    {r.id}: {r.name} (core={r.is_core})")


def test_get_role(real_client):
    result = roles.get_role(real_client, 2671)
    assert result.name == "Secretary"
    print(f"\n  Role: {result.name_with_circle_for_core_roles}")
    print(f"  Purpose: {result.purpose[:80]}")


# --- People ---

def test_list_people(real_client):
    result = people.list_people(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} people")


def test_list_people_by_circle(real_client):
    result = people.list_people(real_client, circle_id=272)
    assert len(result) > 0
    print(f"\n  Found {len(result)} people in PN Company:")
    for p in result[:5]:
        print(f"    {p.id}: {p.name} ({p.email})")


def test_get_person_by_id(real_client):
    result = people.get_person(real_client, 1082)
    assert result.name == "Alaina Hardie"
    assert result.email == "alaina@precisionnutrition.com"
    print(f"\n  Person: {result.name} ({result.email})")
    print(f"  Circles: {result.links.circles}")


def test_get_person_by_email(real_client):
    result = people.get_person_by_email(real_client, "alaina@precisionnutrition.com")
    assert result is not None
    assert result.id == 1082
    print(f"\n  Found by email: {result.name} (id={result.id})")


def test_get_person_by_email_not_found(real_client):
    result = people.get_person_by_email(real_client, "nobody@example.com")
    assert result is None
    print("\n  Correctly returned None for unknown email")


# --- Assignments ---

def test_list_assignments(real_client):
    result = assignments.list_assignments(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} assignments")


def test_list_assignments_by_person(real_client):
    result = assignments.list_assignments(real_client, person_id=1082)
    assert len(result) > 0
    print(f"\n  Found {len(result)} assignments for Alaina:")
    for a in result[:5]:
        print(f"    assignment {a.id}: role={a.links.role}, focus='{a.focus}'")


def test_list_assignments_all(real_client):
    """Assignments don't support circle_id filter, just verify list works."""
    result = assignments.list_assignments(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} total assignments")


# --- Projects ---

def test_list_projects(real_client):
    result = projects.list_projects(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} projects")


def test_list_projects_by_circle(real_client):
    result = projects.list_projects(real_client, circle_id=272)
    print(f"\n  Found {len(result)} projects in PN Company")
    for p in result[:3]:
        print(f"    {p.id}: {p.description[:60]} ({p.status})")


# --- Metrics ---

def test_list_metrics(real_client):
    result = metrics.list_metrics(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} metrics")


def test_list_metrics_by_circle(real_client):
    result = metrics.list_metrics(real_client, circle_id=272)
    assert len(result) > 0
    print(f"\n  Found {len(result)} metrics in PN Company:")
    for m in result[:5]:
        print(f"    {m.id}: {m.description} ({m.frequency})")


# --- Checklist Items ---

def test_list_checklist_items(real_client):
    result = checklist_items.list_checklist_items(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} checklist items")


def test_list_checklist_items_by_circle(real_client):
    result = checklist_items.list_checklist_items(real_client, circle_id=272)
    print(f"\n  Found {len(result)} checklist items in PN Company")


# --- Custom Fields ---

def test_list_custom_fields(real_client):
    result = custom_fields.list_custom_fields(real_client)
    print(f"\n  Found {len(result)} custom fields")
    for cf in result[:3]:
        print(f"    {cf.id}: {cf.field_name} = {cf.field_value[:50] if cf.field_value else 'None'}...")


# --- Policies ---

def test_list_policies(real_client):
    result = policies.list_policies(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} policies total")


def test_list_policies_by_circle(real_client):
    result = policies.list_policies(real_client, circle_id=272)
    assert len(result) > 0
    print(f"\n  Found {len(result)} policies in PN Company:")
    for p in result:
        print(f"    {p.id}: {p.title}")


# --- Domains ---

def test_list_domains(real_client):
    result = domains.list_domains(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} domains")
    for d in result[:5]:
        print(f"    {d.id}: {d.description[:60]}")


# --- Actions ---

def test_list_actions(real_client):
    result = actions.list_actions(real_client)
    assert len(result) > 0
    print(f"\n  Found {len(result)} actions")


# --- Tensions ---

def test_list_tensions(real_client):
    result = tensions.list_tensions(real_client)
    print(f"\n  Found {len(result)} tensions")


# --- Proposals ---

def test_list_proposals(real_client):
    result = proposals.list_proposals(real_client)
    print(f"\n  Found {len(result)} proposals")


# --- End-to-end workflow ---

def test_workflow_find_pn_company_policies(real_client):
    """Simulates the agent workflow: find circle by name, get its policies."""
    # Step 1: List circles, find PN Company
    all_circles = circles.list_circles(real_client)
    pn = next((c for c in all_circles if c.name == "PN Company"), None)
    assert pn is not None, "PN Company circle not found"
    print(f"\n  Step 1: Found circle '{pn.name}' (id={pn.id})")

    # Step 2: Get policies for that circle
    pn_policies = policies.list_policies(real_client, circle_id=pn.id)
    assert len(pn_policies) > 0
    print(f"  Step 2: Found {len(pn_policies)} policies:")
    for p in pn_policies:
        body_preview = (p.body or "")[:60].replace("\n", " ")
        print(f"    - {p.title}: {body_preview}...")


def test_workflow_find_person_assignments(real_client):
    """Simulates: find person by email, get their assignments."""
    # Step 1: Find Alaina
    person = people.get_person_by_email(real_client, "alaina@precisionnutrition.com")
    assert person is not None
    print(f"\n  Step 1: Found {person.name} (id={person.id})")

    # Step 2: Get assignments
    person_assignments = assignments.list_assignments(real_client, person_id=person.id)
    assert len(person_assignments) > 0
    print(f"  Step 2: Found {len(person_assignments)} assignments:")
    for a in person_assignments[:5]:
        print(f"    role={a.links.role}, focus='{a.focus}'")
