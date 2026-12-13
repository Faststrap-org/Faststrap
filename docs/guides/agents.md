# Agent-Native Discovery (`faststrap.agents`)

Zero-dependency helpers for exposing structured app actions, form schemas, and table schemas to AI agents (`@beta`):

- `@agent_action(name, description=..., requires_confirmation=..., tags=...)`: Annotates FastHTML route handlers without changing runtime behavior.
- `export_form_schema(...)` / `export_table_schema(...)`: Exports JSON-serializable field and `DataTable` schemas.
- `build_agent_manifest(app, ...)` & `mount_agent_manifest(app)`: Serves `GET /.well-known/faststrap-agent.json`.

```python
from fasthtml.common import FastHTML
from faststrap.agents import agent_action, mount_agent_manifest

app = FastHTML()

@app.post("/items/archive")
@agent_action("archive_items", description="Archive selected items", requires_confirmation=True)
def archive_items(ids: str) -> str:
    return f"archived:{ids}"

mount_agent_manifest(app, name="Inventory App")
```
