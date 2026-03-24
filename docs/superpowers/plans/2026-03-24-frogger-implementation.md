# Frogger Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI, SDK, and MCP server for full CRUD interaction with the GlassFrog API v3.

**Architecture:** Three-layer monorepo — `glassfrog` SDK (Pydantic models + httpx client), `frogger_cli` (Click CLI), `glassfrog_mcp` (FastMCP server). SDK is the shared core; CLI and MCP both consume it.

**Tech Stack:** Python 3.12+, httpx, pydantic v2, click, fastmcp, pytest, pytest-httpx

**Spec:** `docs/superpowers/specs/2026-03-24-frogger-cli-design.md`

**Safety:** Integration tests are GET-only. No POST/PATCH/DELETE in tests. Test against person ID 1082 (Alaina Hardie).

---

## File Structure

```
frogger/
├── pyproject.toml                          # Monorepo: all 3 packages
├── .gitignore
├── src/
│   ├── glassfrog/
│   │   ├── __init__.py                     # Re-exports client, models, exceptions
│   │   ├── client.py                       # GlassFrogClient with retry + auth
│   │   ├── models.py                       # All Pydantic models (frozen)
│   │   ├── exceptions.py                   # GlassFrogAuthError, NotFoundError, APIError, DeleteRequiresForceError
│   │   ├── backup.py                       # backup_record + backup_full
│   │   └── resources/
│   │       ├── __init__.py                 # Re-exports all resource modules
│   │       ├── circles.py                  # list_circles, get_circle
│   │       ├── roles.py                    # list_roles, get_role
│   │       ├── people.py                   # list/get/get_by_email/create/update/delete
│   │       ├── assignments.py              # list/create/update/delete
│   │       ├── projects.py                 # list/create/update/delete
│   │       ├── metrics.py                  # list/create/update/delete
│   │       ├── checklist_items.py          # list/create/update/delete
│   │       ├── custom_fields.py            # list/create/update/delete
│   │       ├── policies.py                 # list_policies
│   │       ├── domains.py                  # list_domains
│   │       ├── actions.py                  # list/create/update/delete
│   │       ├── tensions.py                 # list/create/update
│   │       └── proposals.py               # list/create
│   ├── frogger_cli/
│   │   ├── __init__.py
│   │   ├── main.py                         # Click entrypoint + global options
│   │   ├── output.py                       # format_table + format_json
│   │   ├── policy_proposal.py              # Generate proposal markdown
│   │   └── commands/
│   │       ├── __init__.py                 # Registers all command groups
│   │       ├── circles.py
│   │       ├── roles.py
│   │       ├── people.py
│   │       ├── assignments.py
│   │       ├── projects.py
│   │       ├── metrics.py
│   │       ├── checklist_items.py
│   │       ├── custom_fields.py
│   │       ├── policies.py
│   │       ├── domains.py
│   │       ├── actions.py
│   │       ├── tensions.py
│   │       ├── proposals.py
│   │       ├── backup.py
│   │       └── org.py
│   └── glassfrog_mcp/
│       ├── __init__.py
│       ├── __main__.py                     # python -m glassfrog_mcp
│       └── server.py                       # FastMCP tool registration
├── docs/
│   └── mcp-setup.md                        # Setup guide for Claude Code + Desktop
├── tests/
│   ├── conftest.py                         # Shared fixtures (mock client, real client)
│   ├── unit/
│   │   ├── test_client.py
│   │   ├── test_models.py
│   │   ├── test_backup.py
│   │   ├── test_output.py
│   │   ├── test_policy_proposal.py
│   │   └── resources/
│   │       ├── test_circles.py
│   │       ├── test_roles.py
│   │       ├── test_people.py
│   │       ├── test_assignments.py
│   │       ├── test_projects.py
│   │       ├── test_metrics.py
│   │       ├── test_checklist_items.py
│   │       ├── test_custom_fields.py
│   │       ├── test_policies.py
│   │       ├── test_domains.py
│   │       ├── test_actions.py
│   │       ├── test_tensions.py
│   │       └── test_proposals.py
│   └── integration/
│       └── test_live_gets.py               # All GET endpoints against live API
└── .agents/skills/
    └── frogger.md                          # Agent skill
```

---

## Chunk 1: Project Bootstrap + SDK Core

### Task 1: Initialize Python project

**Files:**
- Create: `pyproject.toml`
- Modify: `.gitignore`

- [ ] **Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "frogger"
version = "0.1.0"
description = "GlassFrog API v3 CLI, SDK, and MCP server"
requires-python = ">=3.12"
dependencies = [
    "httpx>=0.27",
    "pydantic>=2.0",
    "click>=8.0",
    "fastmcp>=2.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-httpx>=0.30",
    "pytest-asyncio>=0.23",
]

[project.scripts]
frogger = "frogger_cli.main:cli"

[tool.hatch.build.targets.wheel]
packages = ["src/glassfrog", "src/frogger_cli", "src/glassfrog_mcp"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
markers = [
    "integration: marks tests that hit the live GlassFrog API (deselect with '-m \"not integration\"')",
]
```

- [ ] **Step 2: Update .gitignore**

Append to existing `.gitignore`:
```
__pycache__/
*.pyc
*.egg-info/
dist/
.venv/
.pytest_cache/
proposals/
```

- [ ] **Step 3: Create virtual environment and install**

Run: `cd /Users/alaina/projects/frogger && python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"`

- [ ] **Step 4: Create package init files**

Create empty `__init__.py` files:
- `src/glassfrog/__init__.py`
- `src/glassfrog/resources/__init__.py`
- `src/frogger_cli/__init__.py`
- `src/frogger_cli/commands/__init__.py`
- `src/glassfrog_mcp/__init__.py`

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml .gitignore src/ tests/
git commit -m "chore: initialize frogger monorepo with project skeleton"
```

---

### Task 2: Exceptions module

**Files:**
- Create: `src/glassfrog/exceptions.py`
- Test: `tests/unit/test_client.py` (exceptions portion)

- [ ] **Step 1: Write failing test**

```python
# tests/unit/test_client.py
from glassfrog.exceptions import (
    GlassFrogError,
    GlassFrogAuthError,
    GlassFrogNotFoundError,
    GlassFrogAPIError,
    DeleteRequiresForceError,
)


def test_glassfrog_error_is_base():
    err = GlassFrogError("base")
    assert str(err) == "base"
    assert isinstance(err, Exception)


def test_auth_error_inherits():
    err = GlassFrogAuthError("bad key")
    assert isinstance(err, GlassFrogError)


def test_not_found_error_inherits():
    err = GlassFrogNotFoundError("missing")
    assert isinstance(err, GlassFrogError)


def test_api_error_has_status():
    err = GlassFrogAPIError("fail", status_code=422, body={"errors": []})
    assert err.status_code == 422
    assert err.body == {"errors": []}
    assert isinstance(err, GlassFrogError)


def test_delete_requires_force_has_record():
    err = DeleteRequiresForceError("people", {"id": 1, "name": "test"})
    assert err.resource_type == "people"
    assert err.record == {"id": 1, "name": "test"}
    assert "force" in str(err).lower()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd /Users/alaina/projects/frogger && source .venv/bin/activate && python -m pytest tests/unit/test_client.py -v`
Expected: FAIL (module not found)

- [ ] **Step 3: Write implementation**

```python
# src/glassfrog/exceptions.py
class GlassFrogError(Exception):
    """Base exception for all GlassFrog errors."""


class GlassFrogAuthError(GlassFrogError):
    """Raised on 401/403 responses."""


class GlassFrogNotFoundError(GlassFrogError):
    """Raised on 404 responses."""


class GlassFrogAPIError(GlassFrogError):
    """Raised on other API errors."""

    def __init__(self, message: str, status_code: int, body: dict | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class DeleteRequiresForceError(GlassFrogError):
    """Raised when delete is called without force=True."""

    def __init__(self, resource_type: str, record: dict):
        super().__init__(
            f"Delete requires --force. {resource_type} record backed up locally."
        )
        self.resource_type = resource_type
        self.record = record
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/unit/test_client.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/exceptions.py tests/unit/test_client.py
git commit -m "feat: add glassfrog exception types"
```

---

### Task 3: GlassFrogClient

**Files:**
- Create: `src/glassfrog/client.py`
- Modify: `tests/unit/test_client.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Write failing tests**

Append to `tests/unit/test_client.py`:

```python
import pytest
import httpx
from glassfrog.client import GlassFrogClient


def test_client_creation():
    client = GlassFrogClient(api_key="test-key")
    assert client.base_url == "https://api.glassfrog.com/api/v3"
    assert client.api_key == "test-key"


def test_client_custom_base_url():
    client = GlassFrogClient(api_key="k", base_url="https://custom.example.com")
    assert client.base_url == "https://custom.example.com"


def test_client_from_file(tmp_path):
    key_file = tmp_path / "api_key.txt"
    key_file.write_text("file-key-123\n")
    client = GlassFrogClient.from_key_file(key_file)
    assert client.api_key == "file-key-123"


def test_client_from_file_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        GlassFrogClient.from_key_file(tmp_path / "nope.txt")


def test_client_get_sends_auth_header(httpx_mock):
    httpx_mock.add_response(json={"circles": []})
    client = GlassFrogClient(api_key="my-key")
    client.get("/circles")
    request = httpx_mock.get_request()
    assert request.headers["X-Auth-Token"] == "my-key"


def test_client_get_with_params(httpx_mock):
    httpx_mock.add_response(json={"roles": []})
    client = GlassFrogClient(api_key="k")
    client.get("/roles", params={"circle_id": 272})
    request = httpx_mock.get_request()
    assert "circle_id=272" in str(request.url)


def test_client_get_raises_auth_error(httpx_mock):
    httpx_mock.add_response(status_code=401, json={"error": "unauthorized"})
    client = GlassFrogClient(api_key="bad")
    with pytest.raises(GlassFrogAuthError):
        client.get("/circles")


def test_client_get_raises_not_found(httpx_mock):
    httpx_mock.add_response(status_code=404, json={"error": "not found"})
    client = GlassFrogClient(api_key="k")
    with pytest.raises(GlassFrogNotFoundError):
        client.get("/circles/999999")


def test_client_get_raises_api_error(httpx_mock):
    httpx_mock.add_response(status_code=500, json={"error": "server error"})
    client = GlassFrogClient(api_key="k")
    with pytest.raises(GlassFrogAPIError) as exc_info:
        client.get("/circles")
    assert exc_info.value.status_code == 500


def test_client_post_sends_json(httpx_mock):
    httpx_mock.add_response(json={"projects": [{"id": 1}]})
    client = GlassFrogClient(api_key="k")
    result = client.post("/projects", body={"projects": [{"description": "test"}]})
    request = httpx_mock.get_request()
    assert request.headers["content-type"] == "application/json"
    assert result == {"projects": [{"id": 1}]}


def test_client_patch_sends_json(httpx_mock):
    httpx_mock.add_response(status_code=204)
    client = GlassFrogClient(api_key="k")
    client.patch("/projects/1", body={"projects": [{"description": "updated"}]})
    request = httpx_mock.get_request()
    assert request.method == "PATCH"


def test_client_delete(httpx_mock):
    httpx_mock.add_response(status_code=204)
    client = GlassFrogClient(api_key="k")
    client.delete("/projects/1")
    request = httpx_mock.get_request()
    assert request.method == "DELETE"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/unit/test_client.py -v`
Expected: FAIL (client module not found)

- [ ] **Step 3: Write implementation**

```python
# src/glassfrog/client.py
from pathlib import Path
import httpx
from glassfrog.exceptions import (
    GlassFrogAuthError,
    GlassFrogNotFoundError,
    GlassFrogAPIError,
)

_DEFAULT_BASE_URL = "https://api.glassfrog.com/api/v3"
_DEFAULT_KEY_PATH = Path.home() / ".config" / "glassfrog" / "api_key.txt"
_DEFAULT_TIMEOUT = 30.0
_MAX_RETRIES = 3
_RETRY_BACKOFF = [1.0, 2.0, 4.0]
_RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class GlassFrogClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: float = _DEFAULT_TIMEOUT,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._http = httpx.Client(
            base_url=self.base_url,
            headers={"X-Auth-Token": api_key},
            timeout=timeout,
        )

    @classmethod
    def from_key_file(cls, path: Path = _DEFAULT_KEY_PATH, **kwargs) -> "GlassFrogClient":
        key = Path(path).read_text().strip()
        return cls(api_key=key, **kwargs)

    def _raise_for_status(self, response: httpx.Response) -> None:
        if response.status_code in (401, 403):
            raise GlassFrogAuthError(f"Authentication failed: {response.status_code}")
        if response.status_code == 404:
            raise GlassFrogNotFoundError(f"Not found: {response.url}")
        if response.status_code >= 400:
            body = None
            try:
                body = response.json()
            except Exception:
                pass
            raise GlassFrogAPIError(
                f"API error: {response.status_code}",
                status_code=response.status_code,
                body=body,
            )

    def _request_with_retry(self, method: str, path: str, **kwargs) -> httpx.Response:
        import time
        last_response = None
        for attempt in range(_MAX_RETRIES):
            response = self._http.request(method, path, **kwargs)
            if response.status_code not in _RETRYABLE_STATUS:
                return response
            last_response = response
            if attempt < _MAX_RETRIES - 1:
                time.sleep(_RETRY_BACKOFF[attempt])
        return last_response

    def get(self, path: str, params: dict | None = None) -> dict:
        response = self._request_with_retry("GET", path, params=params)
        self._raise_for_status(response)
        return response.json()

    def post(self, path: str, body: dict) -> dict:
        response = self._request_with_retry("POST", path, json=body)
        self._raise_for_status(response)
        if response.status_code == 204:
            return {}
        return response.json()

    def patch(self, path: str, body: dict) -> dict | None:
        response = self._request_with_retry("PATCH", path, json=body)
        self._raise_for_status(response)
        if response.status_code == 204:
            return None
        return response.json()

    def delete(self, path: str) -> None:
        response = self._request_with_retry("DELETE", path)
        self._raise_for_status(response)

    def close(self) -> None:
        self._http.close()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/unit/test_client.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/client.py tests/unit/test_client.py
git commit -m "feat: add GlassFrogClient with retry and auth"
```

---

### Task 4: Pydantic models

**Files:**
- Create: `src/glassfrog/models.py`
- Create: `tests/unit/test_models.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/unit/test_models.py
import pytest
from pydantic import ValidationError
from glassfrog.models import (
    Circle, CircleLinks,
    Role, RoleLinks,
    Person, PersonLinks,
    Assignment, AssignmentLinks,
    Project, ProjectLinks,
    Metric, MetricLinks,
    ChecklistItem, ChecklistItemLinks,
    CustomField, CustomFieldLinks,
    Policy, PolicyLinks,
    Domain,
    Action, ActionLinks,
    Tension, TensionLinks,
    Proposal,
    Organization, OrganizationLinks,
)


def test_circle_from_api():
    data = {
        "id": 272,
        "name": "PN Company",
        "short_name": "PN Company",
        "strategy": "Grow revenue",
        "organization_id": 50,
        "links": {
            "roles": [2672, 4244],
            "policies": [1375],
            "domain": [15865559],
            "supported_role": 9984,
        },
    }
    circle = Circle.model_validate(data)
    assert circle.id == 272
    assert circle.name == "PN Company"
    assert circle.links.roles == [2672, 4244]


def test_circle_is_frozen():
    circle = Circle(
        id=1, name="Test", short_name="T", strategy=None,
        organization_id=50, links=CircleLinks(roles=[], policies=[], domain=[], supported_role=None),
    )
    with pytest.raises(ValidationError):
        circle.name = "changed"


def test_person_from_api():
    data = {
        "id": 1082,
        "name": "Alaina Hardie",
        "email": "alaina@precisionnutrition.com",
        "links": {"circles": [272, 1281], "organizations": [50]},
    }
    person = Person.model_validate(data)
    assert person.id == 1082
    assert person.email == "alaina@precisionnutrition.com"


def test_role_from_api():
    data = {
        "id": 2670,
        "name": "Lead Link",
        "name_with_circle_for_core_roles": "Lead Link (PN Company)",
        "purpose": "Build the next iteration",
        "organization_id": 50,
        "is_core": True,
        "tag_names": [],
        "links": {
            "circle": 272,
            "supporting_circle": None,
            "domains": [2741],
            "accountabilities": [28991],
            "people": [],
        },
    }
    role = Role.model_validate(data)
    assert role.is_core is True
    assert role.links.circle == 272


def test_assignment_from_api():
    data = {
        "id": 67825,
        "election": None,
        "exclude_from_meetings": False,
        "focus": "",
        "links": {"person": 819, "role": 52398},
    }
    assignment = Assignment.model_validate(data)
    assert assignment.links.person == 819


def test_project_from_api():
    data = {
        "id": 989970,
        "description": "AODA-compliant by July 31",
        "status": "Current",
        "created_at": "2021-03-09T18:09:41Z",
        "links": {"person": 1082, "circle": 61912, "role": 12436604, "accountability": None},
    }
    project = Project.model_validate(data)
    assert project.status == "Current"


def test_metric_from_api():
    data = {
        "id": 96,
        "description": "Sales",
        "frequency": "Monthly",
        "link": "https://example.com",
        "global": False,
        "links": {"circle": 272, "role": 4244},
    }
    metric = Metric.model_validate(data)
    assert metric.frequency == "Monthly"


def test_checklist_item_from_api():
    data = {
        "id": 14506,
        "description": "Next Tactical / Gov Scheduled",
        "frequency": "Monthly",
        "link": None,
        "global": False,
        "links": {"circle": 1281, "role": 14922},
    }
    item = ChecklistItem.model_validate(data)
    assert item.description == "Next Tactical / Gov Scheduled"


def test_custom_field_from_api():
    data = {
        "id": 9610,
        "field_name": "Principles",
        "field_value": "Be proactive",
        "linked_field_value": "Be proactive",
        "links": {"role": 13770033},
    }
    field = CustomField.model_validate(data)
    assert field.field_name == "Principles"


def test_policy_from_api():
    data = {
        "id": 1375,
        "title": "Coaching and Alignment Meeting",
        "body": "Lead Links must do an annual meeting.",
        "tag_names": [],
        "links": {"role": None, "circle": 272, "domain": None},
    }
    policy = Policy.model_validate(data)
    assert policy.title == "Coaching and Alignment Meeting"


def test_domain_from_api():
    data = {"id": 15865559, "description": "Company strategy"}
    domain = Domain.model_validate(data)
    assert domain.id == 15865559


def test_action_from_api():
    data = {
        "id": 1660,
        "description": "Review docs",
        "completed_at": None,
        "note": None,
        "position": 0,
        "private_to_circle": False,
        "trigger": None,
        "trigger_event": None,
        "links": {"person": 1082, "circle": 272, "role": 2670},
    }
    action = Action.model_validate(data)
    assert action.links.person == 1082


def test_tension_from_api():
    data = {
        "id": 11963086,
        "agenda_label": "Review policy",
        "created_at": "2024-01-01T00:00:00Z",
        "impacted_role_id": None,
        "label": "Policy tension",
        "meeting_type": "governance",
        "proposal_status": None,
        "body": "Need new policy",
        "links": {"person": 1082, "circle": 272},
    }
    tension = Tension.model_validate(data)
    assert tension.meeting_type == "governance"


def test_proposal_from_api():
    data = {
        "id": 6544,
        "status": "open",
        "received_response_count": 3,
        "expected_response_count": 5,
        "current_responders": [],
        "possible_responders": [],
        "proposed_at": "2024-01-01T00:00:00Z",
        "escalated_at": None,
    }
    proposal = Proposal.model_validate(data)
    assert proposal.status == "open"


def test_organization_from_api():
    data = {
        "id": 50,
        "name": "Precision Nutrition",
        "preferred_locale": "en",
        "links": {"circles": [272, 432]},
    }
    org = Organization.model_validate(data)
    assert org.name == "Precision Nutrition"


def test_models_allow_extra_fields():
    """API may return fields we don't model yet — ignore them."""
    data = {
        "id": 1,
        "name": "Test",
        "short_name": "T",
        "strategy": None,
        "organization_id": 50,
        "links": {"roles": [], "policies": [], "domain": [], "supported_role": None},
        "unknown_future_field": "should not crash",
    }
    circle = Circle.model_validate(data)
    assert circle.id == 1
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/unit/test_models.py -v`
Expected: FAIL (module not found)

- [ ] **Step 3: Write implementation**

```python
# src/glassfrog/models.py
from pydantic import BaseModel, ConfigDict


class _FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")


# --- Links models ---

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


# --- Resource models ---

class Circle(_FrozenModel):
    id: int
    name: str
    short_name: str
    strategy: str | None = None
    organization_id: int
    links: CircleLinks


class Role(_FrozenModel):
    id: int
    name: str
    name_with_circle_for_core_roles: str = ""
    purpose: str | None = None
    organization_id: int
    is_core: bool = False
    elected_until: str | None = None
    tag_names: list[str] = []
    links: RoleLinks


class Person(_FrozenModel):
    id: int
    name: str
    email: str
    external_id: str | None = None
    tag_names: list[str] = []
    links: PersonLinks


class Assignment(_FrozenModel):
    id: int
    election: str | None = None
    exclude_from_meetings: bool = False
    focus: str = ""
    links: AssignmentLinks


class Project(_FrozenModel):
    id: int
    description: str
    status: str | None = None
    link: str | None = None
    value: str | None = None
    effort: str | None = None
    private_to_circle: bool = False
    note: str | None = None
    roi: str | None = None
    archived_at: str | None = None
    type: str | None = None
    created_at: str | None = None
    links: ProjectLinks


class Metric(_FrozenModel):
    id: int
    description: str
    frequency: str | None = None
    link: str | None = None
    is_global: bool = False
    links: MetricLinks

    @classmethod
    def from_api(cls, data: dict) -> "Metric":
        """Handle 'global' being a reserved word."""
        cleaned = {**data, "is_global": data.pop("global", False)}
        return cls.model_validate(cleaned)


class ChecklistItem(_FrozenModel):
    id: int
    description: str
    frequency: str | None = None
    link: str | None = None
    is_global: bool = False
    links: ChecklistItemLinks

    @classmethod
    def from_api(cls, data: dict) -> "ChecklistItem":
        cleaned = {**data, "is_global": data.pop("global", False)}
        return cls.model_validate(cleaned)


class CustomField(_FrozenModel):
    id: int
    field_name: str
    field_value: str | None = None
    linked_field_value: str | None = None
    links: CustomFieldLinks


class Policy(_FrozenModel):
    id: int
    title: str
    body: str | None = None
    tag_names: list[str] = []
    links: PolicyLinks


class Domain(_FrozenModel):
    id: int
    description: str


class Action(_FrozenModel):
    id: int
    description: str | None = None
    completed_at: str | None = None
    note: str | None = None
    position: int | None = None
    private_to_circle: bool = False
    trigger: str | None = None
    trigger_event: str | None = None
    links: ActionLinks


class Tension(_FrozenModel):
    id: int
    agenda_label: str | None = None
    created_at: str | None = None
    impacted_role_id: int | None = None
    label: str | None = None
    meeting_type: str | None = None
    proposal_status: str | None = None
    body: str | None = None
    links: TensionLinks


class Proposal(_FrozenModel):
    id: int
    status: str | None = None
    received_response_count: int = 0
    expected_response_count: int = 0
    current_responders: list = []
    possible_responders: list = []
    proposed_at: str | None = None
    escalated_at: str | None = None


class Organization(_FrozenModel):
    id: int
    name: str
    preferred_locale: str | None = None
    links: OrganizationLinks
```

Note: Metric and ChecklistItem have a `from_api()` classmethod to handle the `global` keyword conflict. The test for metric uses the direct field name `global` which the model ignores via `extra="ignore"`, but `from_api()` is the proper entry point from resource modules.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/unit/test_models.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/models.py tests/unit/test_models.py
git commit -m "feat: add Pydantic models for all GlassFrog resources"
```

---

### Task 5: Backup module

**Files:**
- Create: `src/glassfrog/backup.py`
- Create: `tests/unit/test_backup.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/unit/test_backup.py
import json
from pathlib import Path
from glassfrog.backup import backup_record, backup_full, BACKUP_DIR
from glassfrog.models import Person, PersonLinks


def test_backup_record_creates_file(tmp_path, monkeypatch):
    monkeypatch.setattr("glassfrog.backup.BACKUP_DIR", tmp_path)
    person = Person(
        id=1082, name="Alaina", email="a@pn.com",
        links=PersonLinks(circles=[272], organizations=[50]),
    )
    path = backup_record("people", person)
    assert path.exists()
    data = json.loads(path.read_text())
    assert data["id"] == 1082
    assert data["name"] == "Alaina"
    assert "people" in str(path)
    assert "1082" in path.name


def test_backup_record_preserves_full_data(tmp_path, monkeypatch):
    monkeypatch.setattr("glassfrog.backup.BACKUP_DIR", tmp_path)
    person = Person(
        id=1082, name="Alaina", email="a@pn.com",
        links=PersonLinks(circles=[272, 1281], organizations=[50]),
    )
    path = backup_record("people", person)
    data = json.loads(path.read_text())
    assert data["links"]["circles"] == [272, 1281]


def test_backup_full_creates_directory(tmp_path, monkeypatch):
    monkeypatch.setattr("glassfrog.backup.BACKUP_DIR", tmp_path)

    class MockClient:
        def get(self, path, params=None):
            return {"circles": [{"id": 1, "name": "Test", "short_name": "T",
                    "strategy": None, "organization_id": 50,
                    "links": {"roles": [], "policies": [], "domain": [], "supported_role": None}}]}

    backup_path = backup_full(MockClient())
    assert backup_path.exists()
    assert (backup_path / "circles.json").exists()
    data = json.loads((backup_path / "circles.json").read_text())
    assert len(data) == 1


def test_backup_full_timestamps_directory(tmp_path, monkeypatch):
    monkeypatch.setattr("glassfrog.backup.BACKUP_DIR", tmp_path)

    class MockClient:
        def get(self, path, params=None):
            return {"circles": []}

    path1 = backup_full(MockClient())
    path2 = backup_full(MockClient())
    assert path1 != path2
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/unit/test_backup.py -v`
Expected: FAIL

- [ ] **Step 3: Write implementation**

```python
# src/glassfrog/backup.py
import json
from datetime import datetime, timezone
from pathlib import Path
from pydantic import BaseModel

BACKUP_DIR = Path.home() / ".config" / "glassfrog" / "backups"

_RESOURCE_KEYS = [
    "circles", "roles", "people", "assignments", "projects",
    "metrics", "checklist_items", "custom_fields", "policies",
    "domains", "actions", "tensions", "proposals", "organizations",
]


def backup_record(resource_type: str, record: BaseModel) -> Path:
    """Save a single record before deletion. Returns the backup file path."""
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    record_data = record.model_dump()
    record_id = record_data.get("id", "unknown")
    backup_dir = BACKUP_DIR / "records" / resource_type
    backup_dir.mkdir(parents=True, exist_ok=True)
    path = backup_dir / f"{record_id}-{timestamp}.json"
    path.write_text(json.dumps(record_data, indent=2, default=str))
    return path


def backup_full(client) -> Path:
    """Download all resources and save to a timestamped directory."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d-%H%M%S")
    backup_dir = BACKUP_DIR / timestamp
    backup_dir.mkdir(parents=True, exist_ok=True)

    for resource_key in _RESOURCE_KEYS:
        try:
            data = client.get(f"/{resource_key}")
            items = data.get(resource_key, [])
            path = backup_dir / f"{resource_key}.json"
            path.write_text(json.dumps(items, indent=2, default=str))
        except Exception:
            pass  # Skip resources that fail (some may not exist)

    return backup_dir
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/unit/test_backup.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/backup.py tests/unit/test_backup.py
git commit -m "feat: add backup module for records and full snapshots"
```

---

### Task 6: SDK __init__.py re-exports

**Files:**
- Modify: `src/glassfrog/__init__.py`

- [ ] **Step 1: Write __init__.py**

```python
# src/glassfrog/__init__.py
from glassfrog.client import GlassFrogClient
from glassfrog.exceptions import (
    GlassFrogError,
    GlassFrogAuthError,
    GlassFrogNotFoundError,
    GlassFrogAPIError,
    DeleteRequiresForceError,
)
from glassfrog.models import (
    Circle, Role, Person, Assignment, Project, Metric,
    ChecklistItem, CustomField, Policy, Domain, Action,
    Tension, Proposal, Organization,
)

__all__ = [
    "GlassFrogClient",
    "GlassFrogError", "GlassFrogAuthError", "GlassFrogNotFoundError",
    "GlassFrogAPIError", "DeleteRequiresForceError",
    "Circle", "Role", "Person", "Assignment", "Project", "Metric",
    "ChecklistItem", "CustomField", "Policy", "Domain", "Action",
    "Tension", "Proposal", "Organization",
]
```

- [ ] **Step 2: Verify imports work**

Run: `python -c "from glassfrog import GlassFrogClient, Circle, GlassFrogAuthError; print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add src/glassfrog/__init__.py
git commit -m "feat: add SDK re-exports from glassfrog package"
```

---

## Chunk 2: Resource Modules (Read-Only)

All 13 resource modules follow the same pattern. We build read-only resources first (list + get), then add write operations in Chunk 3.

### Task 7: Circles resource

**Files:**
- Create: `src/glassfrog/resources/circles.py`
- Create: `tests/unit/resources/test_circles.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/unit/resources/test_circles.py
from glassfrog.resources.circles import list_circles, get_circle
from glassfrog.models import Circle


def test_list_circles(httpx_mock):
    httpx_mock.add_response(json={
        "circles": [
            {"id": 272, "name": "PN Company", "short_name": "PN", "strategy": None,
             "organization_id": 50, "links": {"roles": [], "policies": [], "domain": [], "supported_role": None}},
        ]
    })
    from glassfrog.client import GlassFrogClient
    client = GlassFrogClient(api_key="test")
    result = list_circles(client)
    assert len(result) == 1
    assert isinstance(result[0], Circle)
    assert result[0].name == "PN Company"


def test_list_circles_with_filter(httpx_mock):
    httpx_mock.add_response(json={"circles": []})
    from glassfrog.client import GlassFrogClient
    client = GlassFrogClient(api_key="test")
    result = list_circles(client, circle_id=272)
    assert result == []
    request = httpx_mock.get_request()
    assert "circle_id=272" in str(request.url)


def test_get_circle(httpx_mock):
    httpx_mock.add_response(json={
        "circles": [
            {"id": 272, "name": "PN Company", "short_name": "PN", "strategy": None,
             "organization_id": 50, "links": {"roles": [], "policies": [], "domain": [], "supported_role": None}},
        ]
    })
    from glassfrog.client import GlassFrogClient
    client = GlassFrogClient(api_key="test")
    result = get_circle(client, 272)
    assert isinstance(result, Circle)
    assert result.id == 272
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/unit/resources/test_circles.py -v`

- [ ] **Step 3: Write implementation**

```python
# src/glassfrog/resources/circles.py
from glassfrog.client import GlassFrogClient
from glassfrog.models import Circle


def list_circles(client: GlassFrogClient, circle_id: int | None = None) -> list[Circle]:
    params = {}
    if circle_id is not None:
        params["circle_id"] = circle_id
    data = client.get("/circles", params=params or None)
    return [Circle.model_validate(c) for c in data.get("circles", [])]


def get_circle(client: GlassFrogClient, circle_id: int) -> Circle:
    data = client.get(f"/circles/{circle_id}")
    return Circle.model_validate(data["circles"][0])
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/unit/resources/test_circles.py -v`

- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/resources/circles.py tests/unit/resources/test_circles.py
git commit -m "feat: add circles resource module"
```

---

### Task 8: Remaining read-only resource modules

Build the same pattern for all other resources. Each resource module follows the exact same structure as circles. For brevity, the implementation pattern is:

**For each resource in: roles, people, assignments, projects, metrics, checklist_items, custom_fields, policies, domains, actions, tensions, proposals**

**Files per resource:**
- Create: `src/glassfrog/resources/{resource}.py`
- Create: `tests/unit/resources/test_{resource}.py`

Key differences per resource:

**roles.py:** `list_roles(client, circle_id=None)`, `get_role(client, role_id)`
**people.py:** `list_people(client, circle_id=None)`, `get_person(client, person_id)`, `get_person_by_email(client, email)` — email lookup fetches all people and filters client-side
**assignments.py:** `list_assignments(client, circle_id=None, person_id=None)` — no get-by-id
**projects.py:** `list_projects(client, circle_id=None)` — no get-by-id
**metrics.py:** `list_metrics(client, circle_id=None)` — uses `Metric.from_api()` for `global` field — no get-by-id
**checklist_items.py:** `list_checklist_items(client, circle_id=None)` — uses `ChecklistItem.from_api()` — no get-by-id
**custom_fields.py:** `list_custom_fields(client)` — no filters, no get-by-id
**policies.py:** `list_policies(client, circle_id=None)` — no get-by-id
**domains.py:** `list_domains(client)` — no filters, no get-by-id
**actions.py:** `list_actions(client, circle_id=None)` — no get-by-id
**tensions.py:** `list_tensions(client, circle_id=None)` — no get-by-id
**proposals.py:** `list_proposals(client)` — no get-by-id

- [ ] **Step 1: Write tests for all resource modules** (one test file per resource, same pattern as circles)
- [ ] **Step 2: Run all tests — expect failures**
- [ ] **Step 3: Implement all resource modules**
- [ ] **Step 4: Run all tests — expect passes**

Run: `python -m pytest tests/unit/resources/ -v`

- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/resources/ tests/unit/resources/
git commit -m "feat: add all read-only resource modules"
```

---

### Task 9: Resources __init__.py

**Files:**
- Modify: `src/glassfrog/resources/__init__.py`

- [ ] **Step 1: Write re-exports**

```python
# src/glassfrog/resources/__init__.py
from glassfrog.resources import (
    circles, roles, people, assignments, projects, metrics,
    checklist_items, custom_fields, policies, domains, actions,
    tensions, proposals,
)

__all__ = [
    "circles", "roles", "people", "assignments", "projects", "metrics",
    "checklist_items", "custom_fields", "policies", "domains", "actions",
    "tensions", "proposals",
]
```

- [ ] **Step 2: Verify**

Run: `python -c "from glassfrog.resources import circles; print('OK')"`

- [ ] **Step 3: Commit**

```bash
git add src/glassfrog/resources/__init__.py
git commit -m "feat: add resources package re-exports"
```

---

## Chunk 3: Write Operations (Create/Update/Delete)

### Task 10: Add write operations to resource modules

For each resource that supports writes (people, assignments, projects, metrics, checklist_items, custom_fields, actions, tensions, proposals), add create/update/delete functions.

**Pattern for create:**
```python
def create_person(client: GlassFrogClient, name: str, email: str) -> Person:
    data = client.post("/people", body={"people": [{"name": name, "email": email}]})
    return Person.model_validate(data["people"][0])
```

**Pattern for update:**
```python
def update_person(client: GlassFrogClient, person_id: int, **fields) -> None:
    client.patch(f"/people/{person_id}", body={"people": [fields]})
```

**Pattern for delete (with mandatory backup):**
```python
from glassfrog.backup import backup_record
from glassfrog.exceptions import DeleteRequiresForceError

def delete_person(client: GlassFrogClient, person_id: int, force: bool = False) -> Person:
    person = get_person(client, person_id)
    backup_path = backup_record("people", person)
    if not force:
        raise DeleteRequiresForceError("people", person.model_dump())
    client.delete(f"/people/{person_id}")
    return person
```

**Resources and their write operations:**

| Resource | Create fields | Update | Delete |
|---|---|---|---|
| people | name, email | yes | yes (force) |
| assignments | person_id, role_id, focus, exclude_from_meetings | yes | yes (force) |
| projects | description, status, circle_id, role_id, person_id | yes | yes (force) |
| metrics | description, frequency, circle_id, role_id, link, global | yes | yes (force) |
| checklist_items | description, frequency, circle_id, role_id, link, global | yes | yes (force) |
| custom_fields | field_name, field_value, role_id | yes | yes (force) |
| actions | description, circle_id, person_id | yes | yes (force) |
| tensions | agenda_label, circle_id, person_id, body | yes | no |
| proposals | (fields TBD from API probing) | no | no |

- [ ] **Step 1: Write unit tests for create/update/delete for each resource** (mock HTTP)
- [ ] **Step 2: Run tests — expect failures**
- [ ] **Step 3: Implement write functions**
- [ ] **Step 4: Run tests — expect passes**
- [ ] **Step 5: Commit**

```bash
git add src/glassfrog/resources/ tests/unit/resources/
git commit -m "feat: add create/update/delete to writable resources"
```

---

## Chunk 4: CLI Layer

### Task 11: CLI entrypoint and output formatting

**Files:**
- Create: `src/frogger_cli/main.py`
- Create: `src/frogger_cli/output.py`
- Create: `tests/unit/test_output.py`

- [ ] **Step 1: Write failing tests for output module**

```python
# tests/unit/test_output.py
from frogger_cli.output import format_table, format_json


def test_format_table_basic():
    rows = [{"id": 1, "name": "Test"}]
    columns = ["id", "name"]
    result = format_table(rows, columns)
    assert "id" in result.lower() or "ID" in result
    assert "Test" in result


def test_format_table_empty():
    result = format_table([], ["id", "name"])
    assert "no results" in result.lower() or result.strip() != ""


def test_format_json():
    rows = [{"id": 1, "name": "Test"}]
    result = format_json(rows)
    import json
    parsed = json.loads(result)
    assert parsed == rows
```

- [ ] **Step 2: Run tests — fail**
- [ ] **Step 3: Implement output.py**

```python
# src/frogger_cli/output.py
import json


def format_table(rows: list[dict], columns: list[str], headers: dict[str, str] | None = None) -> str:
    if not rows:
        return "No results found."
    headers = headers or {c: c.upper().replace("_", " ") for c in columns}
    col_widths = {c: max(len(headers[c]), max(len(str(row.get(c, ""))) for row in rows)) for c in columns}
    header_line = "  ".join(headers[c].ljust(col_widths[c]) for c in columns)
    separator = "  ".join("-" * col_widths[c] for c in columns)
    lines = [header_line, separator]
    for row in rows:
        line = "  ".join(str(row.get(c, "")).ljust(col_widths[c]) for c in columns)
        lines.append(line)
    return "\n".join(lines)


def format_json(data) -> str:
    return json.dumps(data, indent=2, default=str)
```

- [ ] **Step 4: Run tests — pass**
- [ ] **Step 5: Implement main.py**

```python
# src/frogger_cli/main.py
import click
from pathlib import Path
from glassfrog.client import GlassFrogClient

pass_client = click.make_pass_decorator(GlassFrogClient, ensure=True)


class FroggerContext:
    def __init__(self):
        self.client: GlassFrogClient | None = None
        self.use_json: bool = False
        self.no_backup: bool = False
        self.dry_run: bool = False
        self.verbose: bool = False


pass_ctx = click.make_pass_decorator(FroggerContext, ensure=True)


@click.group()
@click.option("--json", "use_json", is_flag=True, help="Output as JSON")
@click.option("--no-backup", is_flag=True, help="Skip full-backup prompt on writes")
@click.option("--dry-run", is_flag=True, help="Show what would happen without executing")
@click.option("--verbose", is_flag=True, help="Show HTTP request details")
@click.option("--api-key", default=None, help="Override API key")
@click.pass_context
def cli(ctx, use_json, no_backup, dry_run, verbose, api_key):
    """Frogger: GlassFrog CLI for Holacracy management."""
    fctx = FroggerContext()
    fctx.use_json = use_json
    fctx.no_backup = no_backup
    fctx.dry_run = dry_run
    fctx.verbose = verbose
    if api_key:
        fctx.client = GlassFrogClient(api_key=api_key)
    else:
        fctx.client = GlassFrogClient.from_key_file()
    ctx.obj = fctx


# Import and register command groups
from frogger_cli.commands import (
    circles, roles, people, assignments, projects, metrics,
    checklist_items, custom_fields, policies, domains, actions,
    tensions, proposals, backup, org,
)

cli.add_command(circles.circles)
cli.add_command(roles.roles)
cli.add_command(people.people)
cli.add_command(assignments.assignments)
cli.add_command(projects.projects)
cli.add_command(metrics.metrics)
cli.add_command(checklist_items.checklist_items, name="checklist-items")
cli.add_command(custom_fields.custom_fields, name="custom-fields")
cli.add_command(policies.policies)
cli.add_command(domains.domains)
cli.add_command(actions.actions)
cli.add_command(tensions.tensions)
cli.add_command(proposals.proposals)
cli.add_command(backup.backup)
cli.add_command(org.org)
```

- [ ] **Step 6: Commit**

```bash
git add src/frogger_cli/main.py src/frogger_cli/output.py tests/unit/test_output.py
git commit -m "feat: add CLI entrypoint and output formatting"
```

---

### Task 12: CLI command modules (read-only)

**Files per resource:** `src/frogger_cli/commands/{resource}.py`

Pattern for each read-only command group:

```python
# src/frogger_cli/commands/circles.py
import click
from frogger_cli.main import pass_ctx
from frogger_cli.output import format_table, format_json
from glassfrog.resources.circles import list_circles, get_circle


@click.group()
def circles():
    """Manage circles."""


@circles.command("list")
@click.option("--circle-id", type=int, default=None, help="Filter by parent circle ID")
@pass_ctx
def list_cmd(ctx, circle_id):
    """List all circles."""
    results = list_circles(ctx.client, circle_id=circle_id)
    if ctx.use_json:
        click.echo(format_json([r.model_dump() for r in results]))
    else:
        click.echo(format_table(
            [r.model_dump() for r in results],
            columns=["id", "name", "short_name"],
        ))


@circles.command("get")
@click.argument("circle_id", type=int)
@pass_ctx
def get_cmd(ctx, circle_id):
    """Get a circle by ID."""
    result = get_circle(ctx.client, circle_id)
    if ctx.use_json:
        click.echo(format_json(result.model_dump()))
    else:
        click.echo(format_table([result.model_dump()], columns=["id", "name", "short_name", "strategy"]))
```

**Column definitions per resource:**

| Resource | List columns | Get columns |
|---|---|---|
| circles | id, name, short_name | id, name, short_name, strategy |
| roles | id, name, is_core, purpose | all fields |
| people | id, name, email | all fields |
| assignments | id, focus, person (link), role (link) | all fields |
| projects | id, description, status | all fields |
| metrics | id, description, frequency | all fields |
| checklist_items | id, description, frequency | all fields |
| custom_fields | id, field_name, field_value | all fields |
| policies | id, title | id, title, body |
| domains | id, description | all fields |
| actions | id, description, completed_at | all fields |
| tensions | id, label, meeting_type | all fields |
| proposals | id, status, proposed_at | all fields |

**People special case:** `get` command detects `@` in argument for email lookup.

```python
@people.command("get")
@click.argument("id_or_email")
@pass_ctx
def get_cmd(ctx, id_or_email):
    if "@" in id_or_email:
        result = get_person_by_email(ctx.client, id_or_email)
    else:
        result = get_person(ctx.client, int(id_or_email))
    # ... format output
```

- [ ] **Step 1: Create all command modules with list + get (where applicable)**
- [ ] **Step 2: Create backup command and org command**

```python
# src/frogger_cli/commands/backup.py
import click
from frogger_cli.main import pass_ctx
from glassfrog.backup import backup_full

@click.command()
@pass_ctx
def backup(ctx):
    """Create a full timestamped backup of all GlassFrog data."""
    click.echo("Starting full backup...")
    path = backup_full(ctx.client)
    click.echo(f"Backup complete: {path}")
```

```python
# src/frogger_cli/commands/org.py
import click
from frogger_cli.main import pass_ctx
from frogger_cli.output import format_table, format_json

@click.command()
@pass_ctx
def org(ctx):
    """Show organization info."""
    data = ctx.client.get("/organizations")
    orgs = data.get("organizations", [])
    if ctx.use_json:
        click.echo(format_json(orgs))
    else:
        click.echo(format_table(orgs, columns=["id", "name", "preferred_locale"]))
```

- [ ] **Step 3: Verify CLI loads**

Run: `frogger --help`
Run: `frogger circles --help`

- [ ] **Step 4: Commit**

```bash
git add src/frogger_cli/commands/
git commit -m "feat: add all CLI command modules with read operations"
```

---

### Task 13: CLI write commands (create/update/delete)

For each writable resource, add create/update/delete subcommands.

**Delete pattern (all resources):**
```python
@resource.command("delete")
@click.argument("record_id", type=int)
@click.option("--force", is_flag=True, required=True, help="Required to execute deletion")
@pass_ctx
def delete_cmd(ctx, record_id, force):
    """Delete a record. Requires --force. Always backs up first."""
    if ctx.dry_run:
        click.echo(f"[dry-run] Would delete {resource_name} {record_id}")
        return
    if not ctx.no_backup:
        if click.confirm("Run a full backup first?", default=False):
            backup_full(ctx.client)
    result = delete_resource(ctx.client, record_id, force=force)
    click.echo(f"Deleted {resource_name} {record_id}. Backup saved.")
```

- [ ] **Step 1: Add create/update/delete to all writable command modules**
- [ ] **Step 2: Verify CLI help shows correct subcommands**

Run: `frogger people --help` (should show list, get, create, update, delete)
Run: `frogger circles --help` (should show list, get only)

- [ ] **Step 3: Commit**

```bash
git add src/frogger_cli/commands/
git commit -m "feat: add create/update/delete CLI commands with safety guards"
```

---

### Task 14: Policy proposal generator

**Files:**
- Create: `src/frogger_cli/policy_proposal.py`
- Create: `tests/unit/test_policy_proposal.py`
- Add `propose` subcommand to `src/frogger_cli/commands/policies.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/unit/test_policy_proposal.py
from frogger_cli.policy_proposal import generate_proposal


def test_generate_proposal_content():
    result = generate_proposal(
        circle_name="PN Company",
        circle_strategy="Grow revenue",
        existing_policies=[{"title": "Existing Policy", "body": "Do things."}],
        title="New Policy",
        body="We should do new things.",
    )
    assert "PN Company" in result
    assert "New Policy" in result
    assert "We should do new things." in result
    assert "Existing Policy" in result


def test_generate_proposal_no_existing():
    result = generate_proposal(
        circle_name="Test",
        circle_strategy=None,
        existing_policies=[],
        title="First Policy",
        body="The first one.",
    )
    assert "First Policy" in result
    assert "no existing policies" in result.lower() or "None" in result
```

- [ ] **Step 2: Run tests — fail**
- [ ] **Step 3: Implement**

```python
# src/frogger_cli/policy_proposal.py
from datetime import date


def generate_proposal(
    circle_name: str,
    circle_strategy: str | None,
    existing_policies: list[dict],
    title: str,
    body: str,
) -> str:
    lines = [
        f"# Policy Proposal: {title}",
        "",
        f"**Circle:** {circle_name}",
        f"**Date:** {date.today().isoformat()}",
        "",
    ]
    if circle_strategy:
        lines.extend(["## Circle Strategy", "", circle_strategy, ""])

    lines.extend(["## Existing Policies", ""])
    if existing_policies:
        for p in existing_policies:
            lines.append(f"### {p['title']}")
            lines.append("")
            lines.append(p.get("body", "") or "*(no body)*")
            lines.append("")
    else:
        lines.append("None — this would be the first policy for this circle.")
        lines.append("")

    lines.extend([
        "## Proposed Policy",
        "",
        f"### {title}",
        "",
        body,
        "",
        "---",
        "*Generated by frogger CLI. Submit via GlassFrog governance.*",
    ])
    return "\n".join(lines)
```

- [ ] **Step 4: Run tests — pass**
- [ ] **Step 5: Add `propose` subcommand to policies.py**
- [ ] **Step 6: Commit**

```bash
git add src/frogger_cli/policy_proposal.py tests/unit/test_policy_proposal.py src/frogger_cli/commands/policies.py
git commit -m "feat: add policy proposal generator"
```

---

## Chunk 5: MCP Server

### Task 15: MCP server with all tools

**Files:**
- Create: `src/glassfrog_mcp/server.py`
- Create: `src/glassfrog_mcp/__main__.py`

- [ ] **Step 1: Implement server.py**

```python
# src/glassfrog_mcp/server.py
from fastmcp import FastMCP
from glassfrog.client import GlassFrogClient
from glassfrog.resources import (
    circles, roles, people, assignments, projects, metrics,
    checklist_items, custom_fields, policies, domains, actions,
    tensions, proposals,
)
from glassfrog.backup import backup_full

mcp = FastMCP("glassfrog")
_client: GlassFrogClient | None = None


def get_client() -> GlassFrogClient:
    global _client
    if _client is None:
        _client = GlassFrogClient.from_key_file()
    return _client


# --- Circles ---
@mcp.tool()
def glassfrog_circles_list(circle_id: int | None = None) -> list[dict]:
    """List all GlassFrog circles. Optionally filter by parent circle_id."""
    return [c.model_dump() for c in circles.list_circles(get_client(), circle_id=circle_id)]

@mcp.tool()
def glassfrog_circles_get(circle_id: int) -> dict:
    """Get a single circle by ID."""
    return circles.get_circle(get_client(), circle_id).model_dump()

# --- Roles ---
@mcp.tool()
def glassfrog_roles_list(circle_id: int | None = None) -> list[dict]:
    """List all roles. Optionally filter by circle_id."""
    return [r.model_dump() for r in roles.list_roles(get_client(), circle_id=circle_id)]

@mcp.tool()
def glassfrog_roles_get(role_id: int) -> dict:
    """Get a single role by ID."""
    return roles.get_role(get_client(), role_id).model_dump()

# --- People ---
@mcp.tool()
def glassfrog_people_list(circle_id: int | None = None) -> list[dict]:
    """List all people. Optionally filter by circle_id."""
    return [p.model_dump() for p in people.list_people(get_client(), circle_id=circle_id)]

@mcp.tool()
def glassfrog_people_get(person_id: int | None = None, email: str | None = None) -> dict:
    """Get a person by ID or email. Provide exactly one."""
    client = get_client()
    if email:
        result = people.get_person_by_email(client, email)
    else:
        result = people.get_person(client, person_id)
    return result.model_dump()

# --- (same pattern for all remaining resources) ---
# Each resource gets: glassfrog_{resource}_list and glassfrog_{resource}_get (where available)
# Writable resources also get: glassfrog_{resource}_create, _update, _delete

# --- Backup ---
@mcp.tool()
def glassfrog_backup() -> str:
    """Create a full timestamped backup of all GlassFrog data. Returns backup path."""
    path = backup_full(get_client())
    return str(path)
```

- [ ] **Step 2: Create __main__.py**

```python
# src/glassfrog_mcp/__main__.py
from glassfrog_mcp.server import mcp

if __name__ == "__main__":
    mcp.run()
```

- [ ] **Step 3: Verify MCP server starts**

Run: `python -m glassfrog_mcp --help` or test that it loads without error.

- [ ] **Step 4: Commit**

```bash
git add src/glassfrog_mcp/
git commit -m "feat: add FastMCP server with all GlassFrog tools"
```

---

### Task 16: MCP setup documentation

**Files:**
- Create: `docs/mcp-setup.md`

- [ ] **Step 1: Write docs**

```markdown
# GlassFrog MCP Server Setup

## Prerequisites

1. Install frogger: `pip install -e .` (from the frogger repo)
2. Save your API key: `mkdir -p ~/.config/glassfrog && echo "YOUR_KEY" > ~/.config/glassfrog/api_key.txt`

## Claude Code

Add the MCP server (project-local):
\```bash
claude mcp add --transport stdio glassfrog -- python -m glassfrog_mcp
\```

Or user-wide (available in all projects):
\```bash
claude mcp add --transport stdio --scope user glassfrog -- python -m glassfrog_mcp
\```

## Claude Desktop

Edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

\```json
{
  "mcpServers": {
    "glassfrog": {
      "command": "python",
      "args": ["-m", "glassfrog_mcp"],
      "env": {}
    }
  }
}
\```

Restart Claude Desktop after saving.

## Available Tools

All tools follow the naming pattern `glassfrog_{resource}_{action}`.

### Read Tools
- `glassfrog_circles_list(circle_id?)` — List circles
- `glassfrog_circles_get(circle_id)` — Get a circle
- `glassfrog_roles_list(circle_id?)` — List roles
- `glassfrog_roles_get(role_id)` — Get a role
- `glassfrog_people_list(circle_id?)` — List people
- `glassfrog_people_get(person_id?, email?)` — Get a person by ID or email
- `glassfrog_assignments_list(circle_id?, person_id?)` — List assignments
- `glassfrog_projects_list(circle_id?)` — List projects
- `glassfrog_metrics_list(circle_id?)` — List metrics
- `glassfrog_checklist_items_list(circle_id?)` — List checklist items
- `glassfrog_custom_fields_list()` — List custom fields
- `glassfrog_policies_list(circle_id?)` — List policies
- `glassfrog_domains_list()` — List domains
- `glassfrog_actions_list(circle_id?)` — List actions
- `glassfrog_tensions_list(circle_id?)` — List tensions
- `glassfrog_proposals_list()` — List proposals

### Write Tools
- `glassfrog_{resource}_create(...)` — Create a record (where supported)
- `glassfrog_{resource}_update(id, ...)` — Update a record (where supported)
- `glassfrog_{resource}_delete(id, force=True)` — Delete with mandatory backup (where supported)

### Utility Tools
- `glassfrog_backup()` — Full backup of all data
```

- [ ] **Step 2: Commit**

```bash
git add docs/mcp-setup.md
git commit -m "docs: add MCP server setup guide"
```

---

## Chunk 6: Integration Tests (Live GETs Only)

### Task 17: Live GET integration tests

**Files:**
- Create: `tests/integration/test_live_gets.py`
- Create: `tests/conftest.py`

**SAFETY: These tests ONLY call GET endpoints. No POST/PATCH/DELETE.**

- [ ] **Step 1: Create conftest with real client fixture**

```python
# tests/conftest.py
import pytest
from pathlib import Path
from glassfrog.client import GlassFrogClient


@pytest.fixture
def real_client():
    """Client using real API key for integration tests."""
    key_path = Path.home() / ".config" / "glassfrog" / "api_key.txt"
    if not key_path.exists():
        # Fall back to .env in project root
        env_path = Path(__file__).parent.parent / ".env"
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                if line.startswith("GLASSFROG_API_KEY="):
                    key = line.split("=", 1)[1].strip()
                    return GlassFrogClient(api_key=key)
        pytest.skip("No API key available")
    return GlassFrogClient.from_key_file(key_path)
```

- [ ] **Step 2: Write integration tests**

```python
# tests/integration/test_live_gets.py
"""
Live integration tests — GET endpoints only.
Run with: pytest tests/integration/ -m integration -v
SAFETY: No POST/PATCH/DELETE calls.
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
    assert result[0].name  # has a name
    print(f"  Found {len(result)} circles")
    for c in result[:5]:
        print(f"    {c.id}: {c.name}")


def test_get_circle_pn_company(real_client):
    result = circles.get_circle(real_client, 272)
    assert result.name == "PN Company"
    assert result.organization_id == 50
    print(f"  Circle: {result.name} (strategy: {result.strategy[:50]}...)")


def test_list_circles_filtered(real_client):
    all_circles = circles.list_circles(real_client)
    # Just verify the call works with a filter
    filtered = circles.list_circles(real_client, circle_id=272)
    print(f"  All: {len(all_circles)}, filtered by 272: {len(filtered)}")


# --- Roles ---

def test_list_roles(real_client):
    result = roles.list_roles(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} roles")


def test_list_roles_by_circle(real_client):
    result = roles.list_roles(real_client, circle_id=272)
    assert len(result) > 0
    print(f"  Found {len(result)} roles in PN Company")
    for r in result[:5]:
        print(f"    {r.id}: {r.name} (core={r.is_core})")


def test_get_role(real_client):
    result = roles.get_role(real_client, 2670)
    assert result.name == "Lead Link"
    print(f"  Role: {result.name_with_circle_for_core_roles}")


# --- People ---

def test_list_people(real_client):
    result = people.list_people(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} people")


def test_list_people_by_circle(real_client):
    result = people.list_people(real_client, circle_id=272)
    assert len(result) > 0
    print(f"  Found {len(result)} people in PN Company")


def test_get_person_by_id(real_client):
    result = people.get_person(real_client, 1082)
    assert result.name == "Alaina Hardie"
    assert result.email == "alaina@precisionnutrition.com"
    print(f"  Person: {result.name} ({result.email})")


def test_get_person_by_email(real_client):
    result = people.get_person_by_email(real_client, "alaina@precisionnutrition.com")
    assert result is not None
    assert result.id == 1082
    print(f"  Found by email: {result.name} (id={result.id})")


def test_get_person_by_email_not_found(real_client):
    result = people.get_person_by_email(real_client, "nobody@example.com")
    assert result is None


# --- Assignments ---

def test_list_assignments(real_client):
    result = assignments.list_assignments(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} assignments")


def test_list_assignments_by_person(real_client):
    result = assignments.list_assignments(real_client, person_id=1082)
    assert len(result) > 0
    print(f"  Found {len(result)} assignments for Alaina")
    for a in result[:5]:
        print(f"    assignment {a.id}: role={a.links.role}, focus='{a.focus}'")


def test_list_assignments_by_circle(real_client):
    result = assignments.list_assignments(real_client, circle_id=272)
    print(f"  Found {len(result)} assignments in PN Company")


# --- Projects ---

def test_list_projects(real_client):
    result = projects.list_projects(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} projects")


def test_list_projects_by_circle(real_client):
    result = projects.list_projects(real_client, circle_id=272)
    print(f"  Found {len(result)} projects in PN Company")


# --- Metrics ---

def test_list_metrics(real_client):
    result = metrics.list_metrics(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} metrics")


def test_list_metrics_by_circle(real_client):
    result = metrics.list_metrics(real_client, circle_id=272)
    assert len(result) > 0
    print(f"  Found {len(result)} metrics in PN Company")
    for m in result[:5]:
        print(f"    {m.id}: {m.description} ({m.frequency})")


# --- Checklist Items ---

def test_list_checklist_items(real_client):
    result = checklist_items.list_checklist_items(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} checklist items")


def test_list_checklist_items_by_circle(real_client):
    result = checklist_items.list_checklist_items(real_client, circle_id=272)
    print(f"  Found {len(result)} checklist items in PN Company")


# --- Custom Fields ---

def test_list_custom_fields(real_client):
    result = custom_fields.list_custom_fields(real_client)
    print(f"  Found {len(result)} custom fields")


# --- Policies ---

def test_list_policies(real_client):
    result = policies.list_policies(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} policies")


def test_list_policies_by_circle(real_client):
    result = policies.list_policies(real_client, circle_id=272)
    assert len(result) > 0
    print(f"  Found {len(result)} policies in PN Company")
    for p in result:
        print(f"    {p.id}: {p.title}")


# --- Domains ---

def test_list_domains(real_client):
    result = domains.list_domains(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} domains")


# --- Actions ---

def test_list_actions(real_client):
    result = actions.list_actions(real_client)
    assert len(result) > 0
    print(f"  Found {len(result)} actions")


# --- Tensions ---

def test_list_tensions(real_client):
    result = tensions.list_tensions(real_client)
    print(f"  Found {len(result)} tensions")


# --- Proposals ---

def test_list_proposals(real_client):
    result = proposals.list_proposals(real_client)
    print(f"  Found {len(result)} proposals")


# --- End-to-end workflow: Find policies for PN Company ---

def test_workflow_find_pn_company_policies(real_client):
    """Simulates the agent workflow: find circle by name, get policies."""
    # Step 1: List circles, find PN Company
    all_circles = circles.list_circles(real_client)
    pn = next((c for c in all_circles if c.name == "PN Company"), None)
    assert pn is not None, "PN Company circle not found"
    print(f"  Found circle: {pn.name} (id={pn.id})")

    # Step 2: Get policies for that circle
    pn_policies = policies.list_policies(real_client, circle_id=pn.id)
    assert len(pn_policies) > 0
    print(f"  Found {len(pn_policies)} policies:")
    for p in pn_policies:
        print(f"    - {p.title}: {(p.body or '')[:80]}...")
```

- [ ] **Step 3: Set up API key file**

Run: `mkdir -p ~/.config/glassfrog && cp /Users/alaina/projects/frogger/.env /tmp/gf_env && grep GLASSFROG_API_KEY /tmp/gf_env | cut -d= -f2 > ~/.config/glassfrog/api_key.txt`

- [ ] **Step 4: Run integration tests**

Run: `python -m pytest tests/integration/ -m integration -v -s`
Expected: All PASS with printed output showing real data

- [ ] **Step 5: Commit**

```bash
git add tests/conftest.py tests/integration/
git commit -m "test: add live GET integration tests for all endpoints"
```

---

## Chunk 7: Agent Skill + Final Polish

### Task 18: Agent skill file

**Files:**
- Create: `.agents/skills/frogger.md`

- [ ] **Step 1: Write skill file**

```markdown
---
name: frogger
description: Use when the user asks about GlassFrog, Holacracy governance, circles, roles, policies, or PN Company structure. Provides CLI commands and MCP tools for the GlassFrog API.
---

# Frogger: GlassFrog CLI & MCP Tools

## Quick Reference

The `frogger` CLI and `glassfrog_*` MCP tools provide full access to the GlassFrog API v3 for Precision Nutrition's Holacracy structure.

## CLI Usage

Always pass `--json` when consuming output programmatically.

### List resources
```bash
frogger circles list --json
frogger roles list --circle-id 272 --json
frogger people list --circle-id 272 --json
frogger policies list --circle-id 272 --json
frogger assignments list --person-id 1082 --json
frogger metrics list --circle-id 272 --json
frogger checklist-items list --circle-id 272 --json
frogger custom-fields list --json
frogger domains list --json
frogger actions list --json
frogger tensions list --json
frogger proposals list --json
```

### Get a single resource
```bash
frogger circles get 272 --json
frogger roles get 2670 --json
frogger people get 1082 --json
frogger people get alaina@precisionnutrition.com --json
```

### Common Workflows

**Get all policies for PN Company circle:**
```bash
# PN Company circle ID is 272
frogger policies list --circle-id 272 --json
```

**Find a person and their assignments:**
```bash
frogger people get alaina@precisionnutrition.com --json
# Use the person ID from the result
frogger assignments list --person-id 1082 --json
```

**Find all roles in a circle:**
```bash
frogger roles list --circle-id 272 --json
```

**Generate a policy proposal:**
```bash
frogger policy propose 272 --title "New Policy Title" --body "Policy body text here"
```

**Full backup before any changes:**
```bash
frogger backup
```

### Key Circle IDs
- 272: PN Company (top-level)
- 432: Financial Operations
- 1281: People Operations
- 7215: Coaching and Education Operations
- 100741: Growth & Customer Experience
- 100747: Technology

## Safety Rules
- **NEVER** delete without `--force` flag
- Deletes always back up the record automatically
- Use `--dry-run` to preview write operations
- Run `frogger backup` before batch changes

## MCP Tools
If using MCP tools instead of CLI, the tools follow the pattern `glassfrog_{resource}_{action}`. Always use `glassfrog_backup()` before batch operations.
```

- [ ] **Step 2: Commit**

```bash
git add .agents/skills/frogger.md
git commit -m "feat: add frogger agent skill for CLI and MCP usage"
```

---

### Task 19: Run full test suite

- [ ] **Step 1: Run unit tests**

Run: `python -m pytest tests/unit/ -v`
Expected: All PASS

- [ ] **Step 2: Run integration tests**

Run: `python -m pytest tests/integration/ -m integration -v -s`
Expected: All PASS with live output

- [ ] **Step 3: Check coverage**

Run: `python -m pytest tests/unit/ --cov=src --cov-report=term-missing`
Expected: 80%+ coverage

- [ ] **Step 4: Test CLI end-to-end**

```bash
frogger circles list
frogger circles get 272
frogger roles list --circle-id 272
frogger people get 1082
frogger people get alaina@precisionnutrition.com
frogger policies list --circle-id 272
frogger assignments list --person-id 1082
frogger metrics list --circle-id 272
frogger backup
frogger org
frogger circles list --json
```

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "chore: final polish and verify full test suite"
```
