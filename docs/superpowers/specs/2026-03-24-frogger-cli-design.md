# Frogger: GlassFrog CLI, SDK, and MCP Server

**Date:** 2026-03-24
**Status:** Approved

## Overview

Frogger is a three-layer Python project for interacting with the GlassFrog API v3:

1. **`glassfrog` SDK** — Pure Python client library with Pydantic models
2. **`frogger` CLI** — Click-based CLI for human use
3. **`glassfrog_mcp`** — FastMCP server exposing SDK operations as MCP tools for AI agents

The primary use case is managing Holacracy governance at Precision Nutrition's "PN Company" organization, including proposing new policies. The CLI and MCP tools support full CRUD where the API allows, with safety-first deletion (backup + `--force` required).

## API Surface

**Base URL:** `https://api.glassfrog.com/api/v3`
**Auth:** `X-Auth-Token` header with API key
**Key location:** `~/.config/glassfrog/api_key.txt` (fallback: `GLASSFROG_API_KEY` env var)

### CRUD Availability

| Resource | List | Get | Create | Update | Delete |
|---|---|---|---|---|---|
| circles | yes | yes | no | no | no |
| roles | yes | yes | no | no | no |
| people | yes | yes | yes | yes | yes* |
| assignments | yes | no | yes | yes | yes* |
| projects | yes | no | yes | yes | yes* |
| metrics | yes | no | yes | yes | yes* |
| checklist_items | yes | no | yes | yes | yes* |
| custom_fields | yes | no | yes | yes | yes* |
| policies | yes | no | no | no | no |
| domains | yes | no | no | no | no |
| actions | yes | no | yes | yes | yes* |
| tensions | yes | no | yes | yes | no |
| proposals | yes | no | yes | no | no |

*\* = requires `--force`, automatically backs up before executing*

Resources with no create/update/delete (circles, roles, policies, domains) are read-only in the upstream GlassFrog API — not a limitation of this project.

### Query Filters

Most list endpoints support `circle_id` filtering. Assignments also support `person_id`. People support `circle_id`.

## Project Structure

```
frogger/
├── pyproject.toml
├── src/
│   ├── glassfrog/                  # SDK package
│   │   ├── __init__.py
│   │   ├── client.py               # GlassFrogClient - HTTP + auth
│   │   ├── models.py               # Pydantic v2 models (frozen)
│   │   ├── exceptions.py           # Typed exceptions
│   │   ├── resources/              # One module per resource
│   │   │   ├── __init__.py
│   │   │   ├── circles.py
│   │   │   ├── roles.py
│   │   │   ├── people.py
│   │   │   ├── assignments.py
│   │   │   ├── projects.py
│   │   │   ├── metrics.py
│   │   │   ├── checklist_items.py
│   │   │   ├── custom_fields.py
│   │   │   ├── policies.py
│   │   │   ├── domains.py
│   │   │   ├── actions.py
│   │   │   ├── tensions.py
│   │   │   └── proposals.py
│   │   └── backup.py               # Full + per-record backup
│   ├── frogger_cli/                # CLI package
│   │   ├── __init__.py
│   │   ├── main.py                 # Click entrypoint
│   │   ├── output.py               # Table + JSON formatting
│   │   ├── commands/               # One module per resource group
│   │   │   ├── __init__.py
│   │   │   ├── circles.py
│   │   │   ├── roles.py
│   │   │   ├── people.py
│   │   │   ├── assignments.py
│   │   │   ├── projects.py
│   │   │   ├── metrics.py
│   │   │   ├── checklist_items.py
│   │   │   ├── custom_fields.py
│   │   │   ├── policies.py
│   │   │   ├── domains.py
│   │   │   ├── actions.py
│   │   │   ├── tensions.py
│   │   │   └── proposals.py
│   │   └── policy_proposal.py      # Generate policy proposal markdown
│   └── glassfrog_mcp/              # MCP server package
│       ├── __init__.py
│       └── server.py               # FastMCP tool registration
├── docs/
│   ├── superpowers/specs/          # Design specs
│   └── mcp-setup.md               # MCP server setup guide
├── tests/
│   ├── unit/                       # Mock-based tests
│   ├── integration/                # Live GET tests
│   └── conftest.py
└── .agents/skills/
    └── frogger.md                  # Agent skill for using the CLI
```

## Layer 1: SDK (`glassfrog`)

### `client.py`

```python
class GlassFrogClient:
    def __init__(self, api_key: str, base_url: str = "https://api.glassfrog.com/api/v3"):
        ...

    def get(self, path: str, params: dict | None = None) -> dict: ...
    def post(self, path: str, body: dict) -> dict: ...
    def patch(self, path: str, body: dict) -> dict: ...
    def delete(self, path: str) -> None: ...
```

- Uses `httpx` for HTTP with configurable timeout (default 30s)
- Auth via `X-Auth-Token` header
- Raises typed exceptions: `GlassFrogAuthError`, `GlassFrogNotFoundError`, `GlassFrogAPIError`
- Immutable — configuration set at construction, never mutated
- Retry with exponential backoff (3 attempts, 1s/2s/4s) on 429 and 5xx responses
- Auto-pagination: list methods follow pages transparently, returning all results

### `models.py`

Pydantic v2 `BaseModel` with `model_config = ConfigDict(frozen=True)` for all resource types:

```python
class Circle(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: int
    name: str
    short_name: str
    strategy: str | None = None
    organization_id: int
    links: CircleLinks

class Person(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: int
    name: str
    email: str
    links: PersonLinks
    # ... etc
```

One model per resource, plus `*Links` models for the nested `links` objects.

### Resource Modules

Each module in `resources/` exposes functions taking a client:

```python
# Example: resources/circles.py
def list_circles(client: GlassFrogClient, circle_id: int | None = None) -> list[Circle]: ...
def get_circle(client: GlassFrogClient, circle_id: int) -> Circle: ...

# Example: resources/people.py
def list_people(client: GlassFrogClient, circle_id: int | None = None) -> list[Person]: ...
def get_person(client: GlassFrogClient, person_id: int) -> Person: ...
def get_person_by_email(client: GlassFrogClient, email: str) -> Person | None: ...
def create_person(client: GlassFrogClient, name: str, email: str) -> Person: ...
def update_person(client: GlassFrogClient, person_id: int, **fields) -> Person: ...
def delete_person(client: GlassFrogClient, person_id: int, force: bool = False) -> Person: ...
```

Delete functions always:
1. Fetch the full record
2. Save it via `backup.backup_record()` (mandatory — cannot be skipped)
3. If `force=False`: raise `DeleteRequiresForceError` with the record data attached
4. If `force=True`: execute DELETE
5. Return the backed-up record

### `backup.py`

```python
def backup_record(resource_type: str, record: BaseModel) -> Path:
    """Save single record to ~/.config/glassfrog/backups/records/{resource}/{id}-{timestamp}.json"""

def backup_full(client: GlassFrogClient) -> Path:
    """GET every resource, save to ~/.config/glassfrog/backups/{timestamp}/ with one JSON per resource.
    Returns the backup directory path."""
```

## Layer 2: CLI (`frogger_cli`)

### Global Options

```
--json          Machine-readable JSON output
--no-backup     Skip the full-backup prompt on write operations (per-record backup on delete is ALWAYS mandatory)
--dry-run       Show what would happen without executing (write/delete operations only)
--verbose       Show HTTP request/response details for debugging
--api-key TEXT  Override API key
```

### Command Grammar

```
frogger <resource> list [--circle-id N] [--person-id N] [--json]
frogger <resource> get <id_or_email> [--json]
frogger <resource> create <fields...>
frogger <resource> update <id> <fields...>
frogger <resource> delete <id> --force
```

Only subcommands that exist per the CRUD map are registered.

### Special Commands

```
frogger backup                              # Full timestamped backup
frogger org                                 # Show organization info
frogger policy propose <circle_id> --title "..." --body "..."
```

### People Lookup by Email

```
frogger people get 1082                           # by ID
frogger people get alaina@precisionnutrition.com  # by email (detects @)
```

### Table Output

Each resource defines its own column set. Example:

```
ID       Name                Email
1082     Alaina Hardie       alaina@precisionnutrition.com
552659   Erin Weiss-Trainor  erin@precisionnutrition.com
```

### Write Operation Flow

1. Prompt: "Run a full backup first? [y/N]" (unless `--no-backup`)
2. Execute the operation
3. Display the created/updated record

### Delete Flow

1. Fetch and display the full record
2. Prompt: "Run a full backup first? [y/N]" (unless `--no-backup`)
3. Refuse without `--force`
4. Automatically back up the individual record
5. Execute delete
6. Confirm with record ID and backup file location

### Policy Proposal Generator

`frogger policy propose <circle_id> --title "..." --body "..."`

Generates a markdown file at `./proposals/YYYY-MM-DD-<slug>.md` containing:
- Circle context (name, strategy, existing policies)
- Proposed policy title and body
- Ready to paste into GlassFrog governance

## Layer 3: MCP Server (`glassfrog_mcp`)

### Tool Naming

`glassfrog_{resource}_{action}` — e.g., `glassfrog_circles_list`, `glassfrog_people_get`

### Client Management

The MCP server creates a single `GlassFrogClient` instance on first tool call and caches it for the process lifetime. The API key is read once from `~/.config/glassfrog/api_key.txt`.

### Tool Registration

```python
mcp = FastMCP("glassfrog")

@mcp.tool()
def glassfrog_circles_list(circle_id: int | None = None) -> list[dict]:
    """List all circles, optionally filtered by parent circle_id."""
    client = get_client()  # cached singleton
    return [c.model_dump() for c in circles.list_circles(client, circle_id=circle_id)]

@mcp.tool()
def glassfrog_people_get(person_id: int | None = None, email: str | None = None) -> dict:
    """Get a person by ID or email. Provide exactly one."""
    client = get_client()
    if email:
        person = people.get_person_by_email(client, email)
    else:
        person = people.get_person(client, person_id)
    return person.model_dump()
```

### Write Tool Safety

- `backup_first: bool = True` parameter on all write tools
- `force: bool = False` required for delete tools
- API key read from `~/.config/glassfrog/api_key.txt`

### Setup

**Claude Code:**
```bash
claude mcp add --transport stdio glassfrog -- python -m glassfrog_mcp
# Or user-wide:
claude mcp add --transport stdio --scope user glassfrog -- python -m glassfrog_mcp
```

**Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "glassfrog": {
      "command": "python",
      "args": ["-m", "glassfrog_mcp"],
      "env": {}
    }
  }
}
```

## Agent Skill (`.agents/skills/frogger.md`)

Teaches agents how to use the CLI:
- Command reference with examples
- How to chain commands (find circle by name → get policies by circle_id)
- Always pass `--json` for machine-readable output
- Never delete without `--force`
- Common workflows: "get all policies for PN Company circle"

## Testing Strategy

### Unit Tests (mock-based)
- All SDK resource functions with mocked HTTP responses
- CLI command output formatting
- Backup file creation and structure
- Policy proposal generation
- Delete safety (refuses without force, backs up before executing)

### Integration Tests (live GETs only)
- Every GET endpoint against live API
- Filtered queries (circle_id, person_id)
- Single resource lookups by ID
- People lookup by email
- No POST/PATCH/DELETE in integration tests

### Coverage Target
80%+ across all three packages.

## Dependencies

- `httpx` — HTTP client
- `pydantic` v2 — models and validation
- `click` — CLI framework
- `fastmcp` — MCP server
- `pytest` — testing
- `pytest-httpx` — mock HTTP in unit tests

## Safety Rules

1. DELETE requires `--force` flag — always
2. Every delete backs up the full record locally before executing
3. All write operations prompt for full backup unless `--no-backup`
4. Integration tests never use POST/PATCH/DELETE
5. API key never stored in source code or config files that get committed
