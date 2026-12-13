# ML Diagnostics & Server-Backed DataTable

## `DataTableState`, `DataTable.from_request()`, and `DataTable.from_query()`

Parse and allow-list query parameters (`sort`, `direction`, `q`, `page`, `per_page`, `filters`) directly from Starlette/FastHTML requests:

```python
from faststrap import DataTable

state = DataTable.from_request(
    request,
    allowed_sort={"name", "accuracy", "created_at"},
    default_sort="created_at",
    default_direction="desc",
    filter_keys={"status"},
)
```

For SQLAlchemy / SQLModel queries (`Select` + `session` or 1.x `Query`), `DataTable.from_query(...)` applies search, sorting, total count, and pagination lazily without adding SQLAlchemy to core dependencies.

## `ConfusionMatrix`

Accessible, theme-aware HTML table heatmap supporting `normalize="none" | "true" | "pred" | "all"`, `show_counts`, and `show_totals`.

```python
from faststrap import ConfusionMatrix

ConfusionMatrix([[42, 3], [4, 38]], labels=["Cat", "Dog"], normalize="true", title="Validation Matrix")
```

## `LogViewer`

Scrollable monospace log viewer supporting plain strings, structured `{timestamp, level, message}` dicts, `live=True` (`aria-live="polite"`), and HTMX polling (`endpoint`, `poll_interval`).

```python
from faststrap import LogViewer

LogViewer([{"timestamp": "12:00:01", "level": "INFO", "message": "Epoch 1 complete"}], title="Worker Logs")
```
