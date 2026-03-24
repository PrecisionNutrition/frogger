# GlassFrog MCP Server Setup

Connect the GlassFrog API to Claude via the Model Context Protocol (MCP).

## Prerequisites

1. **Install the package** (from the project root):

   ```bash
   pip install -e .
   ```

2. **Store your GlassFrog API key**:

   ```bash
   mkdir -p ~/.config/glassfrog
   echo "YOUR_API_KEY_HERE" > ~/.config/glassfrog/api_key.txt
   chmod 600 ~/.config/glassfrog/api_key.txt
   ```

3. **Verify the server loads**:

   ```bash
   python -c "from glassfrog_mcp.server import mcp; print('MCP server ready')"
   ```

## Claude Code Setup

### Project scope (recommended)

Run from the project directory:

```bash
claude mcp add glassfrog -- python -m glassfrog_mcp
```

### User scope (available in all projects)

```bash
claude mcp add --scope user glassfrog -- python -m glassfrog_mcp
```

### Verify

```bash
claude mcp list
```

You should see `glassfrog` listed with its transport type.

## Claude Desktop Setup (macOS)

Edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "glassfrog": {
      "command": "python",
      "args": ["-m", "glassfrog_mcp"],
      "cwd": "/path/to/frogger"
    }
  }
}
```

Replace `/path/to/frogger` with the absolute path to the project directory
where the package is installed.

After saving, restart Claude Desktop to pick up the new server.

## Tool Reference

### Read Tools

| Tool | Parameters | Description |
|------|-----------|-------------|
| `glassfrog_circles_list` | `circle_id?` | List circles, optionally by parent |
| `glassfrog_circles_get` | `circle_id` | Get a single circle |
| `glassfrog_roles_list` | `circle_id?` | List roles, optionally by circle |
| `glassfrog_roles_get` | `role_id` | Get a single role |
| `glassfrog_people_list` | `circle_id?` | List people, optionally by circle |
| `glassfrog_people_get` | `person_id?`, `email?` | Get person by ID or email |
| `glassfrog_assignments_list` | `circle_id?`, `person_id?` | List assignments with filters |
| `glassfrog_projects_list` | `circle_id?` | List projects |
| `glassfrog_metrics_list` | `circle_id?` | List metrics |
| `glassfrog_checklist_items_list` | `circle_id?` | List checklist items |
| `glassfrog_custom_fields_list` | *(none)* | List custom fields |
| `glassfrog_policies_list` | `circle_id?` | List policies |
| `glassfrog_domains_list` | *(none)* | List domains |
| `glassfrog_actions_list` | `circle_id?` | List actions/tasks |
| `glassfrog_tensions_list` | `circle_id?` | List tensions |
| `glassfrog_proposals_list` | *(none)* | List proposals |

### Write Tools

| Tool | Parameters | Description |
|------|-----------|-------------|
| `glassfrog_people_create` | `name`, `email` | Create a person |
| `glassfrog_people_update` | `person_id`, `name?`, `email?` | Update a person |
| `glassfrog_people_delete` | `person_id`, `force` | Delete (backs up first) |
| `glassfrog_assignments_create` | `person_id`, `role_id`, `focus?`, `exclude_from_meetings?` | Create assignment |
| `glassfrog_assignments_update` | `assignment_id`, `focus?`, `exclude_from_meetings?` | Update assignment |
| `glassfrog_assignments_delete` | `assignment_id`, `force` | Delete (backs up first) |
| `glassfrog_projects_create` | `description`, `circle_id`, `role_id`, `person_id`, `status?` | Create project |
| `glassfrog_projects_update` | `project_id`, `description?`, `status?` | Update project |
| `glassfrog_projects_delete` | `project_id`, `force` | Delete (backs up first) |
| `glassfrog_metrics_create` | `description`, `circle_id`, `role_id`, `frequency?`, `link?`, `is_global?` | Create metric |
| `glassfrog_metrics_update` | `metric_id`, `description?`, `frequency?`, `link?` | Update metric |
| `glassfrog_metrics_delete` | `metric_id`, `force` | Delete (backs up first) |
| `glassfrog_checklist_items_create` | `description`, `frequency`, `circle_id`, `role_id`, `link?`, `is_global?` | Create checklist item |
| `glassfrog_checklist_items_update` | `checklist_item_id`, `description?`, `frequency?`, `link?` | Update checklist item |
| `glassfrog_checklist_items_delete` | `checklist_item_id`, `force` | Delete (backs up first) |
| `glassfrog_custom_fields_create` | `field_name`, `field_value`, `role_id` | Create custom field |
| `glassfrog_custom_fields_update` | `custom_field_id`, `field_name?`, `field_value?` | Update custom field |
| `glassfrog_custom_fields_delete` | `custom_field_id`, `force` | Delete (backs up first) |
| `glassfrog_actions_create` | `description`, `circle_id`, `person_id` | Create action |
| `glassfrog_actions_update` | `action_id`, `description?` | Update action |
| `glassfrog_actions_delete` | `action_id`, `force` | Delete (backs up first) |
| `glassfrog_tensions_create` | `agenda_label`, `circle_id`, `person_id`, `body?` | Create tension |
| `glassfrog_tensions_update` | `tension_id`, `agenda_label?`, `body?` | Update tension |
| `glassfrog_proposals_create` | `proposal_data` (dict) | Create governance proposal |

### Utility Tools

| Tool | Parameters | Description |
|------|-----------|-------------|
| `glassfrog_backup` | *(none)* | Full timestamped backup of all data |

### Prompt

| Prompt | Description |
|--------|-------------|
| `glassfrog_guide` | Comprehensive guide with circle IDs, workflows, and safety rules |

## Example Workflows

### Look up a person and their role assignments

```
1. glassfrog_people_get(email="jane@precisionnutrition.com")
   -> Returns person with id=42

2. glassfrog_assignments_list(person_id=42)
   -> Returns all roles Jane is assigned to
```

### Explore a circle's governance

```
1. glassfrog_circles_get(circle_id=272)
   -> PN Company circle details

2. glassfrog_roles_list(circle_id=272)
   -> All roles in PN Company

3. glassfrog_policies_list(circle_id=272)
   -> All policies governing PN Company

4. glassfrog_domains_list()
   -> All domains across the org
```

### Back up before making changes

```
1. glassfrog_backup()
   -> Creates ~/.config/glassfrog/backups/20260324T120000Z/

2. glassfrog_projects_create(
       description="Q2 OKR review",
       circle_id=272,
       role_id=500,
       person_id=42
   )
```

## Troubleshooting

**"No API key found"** -- Ensure `~/.config/glassfrog/api_key.txt` exists and
contains your key with no extra whitespace.

**"Connection refused"** -- The MCP server runs as a subprocess managed by
Claude. Ensure `python -m glassfrog_mcp` works in your terminal first.

**"Tool not found"** -- Run `claude mcp list` to confirm the server is
registered. Restart Claude Code if you just added it.
