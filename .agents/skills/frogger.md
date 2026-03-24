---
name: frogger
description: Use when the user asks about GlassFrog, Holacracy governance, circles, roles, policies, people, assignments, or PN Company organizational structure. Provides CLI commands and MCP tools for the GlassFrog API v3.
---

# Frogger: GlassFrog CLI & MCP Tools

You have access to the `frogger` CLI and `glassfrog_*` MCP tools for managing Holacracy governance at Precision Nutrition via the GlassFrog API v3.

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

### Create / Update / Delete
```bash
# Create
frogger people create --name "Jane Doe" --email "jane@example.com"
frogger projects create --description "New project" --circle-id 272 --role-id 2670 --person-id 1082

# Update
frogger people update 1082 --name "New Name"

# Delete (ALWAYS requires --force, always backs up first)
frogger people delete 12345 --force
```

### Special commands
```bash
frogger backup                    # Full timestamped backup of ALL data
frogger org                       # Show organization info
frogger policies propose 272 --title "Policy Name" --body "Policy text"
```

### Global flags
```
--json          Machine-readable JSON output
--no-backup     Skip the full-backup prompt (per-record backup on delete is ALWAYS mandatory)
--dry-run       Show what would happen without executing
--verbose       Show HTTP request details
--api-key TEXT  Override API key
```

## Key Circle IDs

| ID | Circle |
|---|---|
| 272 | PN Company (top-level) |
| 432 | Financial Operations |
| 1281 | People Operations |
| 7215 | Coaching and Education Operations |
| 100741 | Growth & Customer Experience |
| 100747 | Technology |
| 56233 | Product Integration |
| 56236 | Customer Sales & Support |
| 61912 | Risk & Compliance |

## Common Workflows

### Get all policies for the PN Company circle
```bash
frogger policies list --circle-id 272 --json
```

### Find a person and their role assignments
```bash
# Step 1: Find the person
frogger people get alaina@precisionnutrition.com --json
# Step 2: Get their assignments using the person ID from step 1
frogger assignments list --person-id 1082 --json
```

### Explore a circle's structure
```bash
# Get circle details
frogger circles get 272 --json
# See who's in it
frogger people list --circle-id 272 --json
# See its roles
frogger roles list --circle-id 272 --json
# See its policies
frogger policies list --circle-id 272 --json
# See its metrics
frogger metrics list --circle-id 272 --json
```

### Propose a new policy
```bash
# First review existing policies for context
frogger policies list --circle-id 272
# Then generate the proposal
frogger policies propose 272 --title "My New Policy" --body "The policy text goes here."
# The proposal is saved as a markdown file in ./proposals/
```

### Full backup before making changes
```bash
frogger backup
```

## Safety Rules

1. **NEVER delete without `--force`** — the CLI will refuse
2. Every delete automatically backs up the record to `~/.config/glassfrog/backups/`
3. Use `--dry-run` to preview write operations before executing
4. Run `frogger backup` before batch changes
5. Assignments do NOT support circle_id filtering — use person_id instead

## MCP Tools

If using MCP tools (via Claude Code or Claude Desktop), tools follow the pattern `glassfrog_{resource}_{action}`:

- `glassfrog_circles_list(circle_id?)`, `glassfrog_circles_get(circle_id)`
- `glassfrog_roles_list(circle_id?)`, `glassfrog_roles_get(role_id)`
- `glassfrog_people_list(circle_id?)`, `glassfrog_people_get(person_id?, email?)`
- `glassfrog_assignments_list(person_id?)`
- `glassfrog_policies_list(circle_id?)`
- `glassfrog_projects_list(circle_id?)`
- `glassfrog_metrics_list(circle_id?)`
- `glassfrog_checklist_items_list(circle_id?)`
- `glassfrog_custom_fields_list()`
- `glassfrog_domains_list()`
- `glassfrog_actions_list(circle_id?)`
- `glassfrog_tensions_list(circle_id?)`
- `glassfrog_proposals_list()`
- `glassfrog_backup()` — returns backup path

Write tools: `glassfrog_{resource}_create(...)`, `_update(...)`, `_delete(id, force=True)`

Use the `glassfrog_guide` prompt for a full capabilities overview.
