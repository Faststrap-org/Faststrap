"""Zero-dependency agent-native discovery and schema primitives for Faststrap."""

from __future__ import annotations

import inspect
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, TypeVar

from starlette.responses import JSONResponse

from ..core._stability import beta

F = TypeVar("F", bound=Callable[..., Any])


def _infer_param_type(annotation: Any) -> str:
    if annotation is inspect.Parameter.empty:
        return "string"
    if annotation in (int, "int"):
        return "integer"
    if annotation in (float, "float"):
        return "number"
    if annotation in (bool, "bool"):
        return "boolean"
    return "string"


def agent_action(
    name: str | None = None,
    *,
    description: str = "",
    method: str = "POST",
    path: str | None = None,
    requires_confirmation: bool = False,
    tags: Sequence[str] = (),
    params: Mapping[str, Any] | None = None,
) -> Callable[[F], F]:
    """Mark a FastHTML route handler or callable as a structured agent action.

    Zero external dependencies; attaches ``__faststrap_agent_action__`` metadata
    without altering runtime handler behavior.
    """

    def decorator(func: F) -> F:
        sig = inspect.signature(func)
        inferred_params: dict[str, dict[str, Any]] = {}
        for param_name, param in sig.parameters.items():
            if param_name in {"request", "req", "session", "auth"}:
                continue
            entry: dict[str, Any] = {
                "type": _infer_param_type(param.annotation),
                "required": param.default is inspect.Parameter.empty,
            }
            if param.default is not inspect.Parameter.empty:
                entry["default"] = param.default
            inferred_params[param_name] = entry

        resolved_params = dict(params) if params is not None else inferred_params
        doc_summary = (inspect.getdoc(func) or "").splitlines()[0] if inspect.getdoc(func) else ""
        func.__faststrap_agent_action__ = {  # type: ignore[attr-defined]
            "name": name or func.__name__,
            "description": description or doc_summary,
            "method": method.upper(),
            "path": path,
            "requires_confirmation": requires_confirmation,
            "tags": list(tags),
            "params": resolved_params,
        }
        return func

    return decorator


def export_form_schema(
    fields: Sequence[Mapping[str, Any]],
    *,
    form_id: str | None = None,
    action: str | None = None,
    method: str = "POST",
) -> dict[str, Any]:
    """Export a JSON-serializable schema describing a Faststrap form's fields."""
    normalized_fields: list[dict[str, Any]] = []
    for item in fields:
        field_entry: dict[str, Any] = {
            "name": str(item.get("name", "")),
            "type": str(item.get("type", item.get("input_type", "text"))),
            "required": bool(item.get("required", False)),
        }
        if item.get("label") is not None:
            field_entry["label"] = str(item["label"])
        if item.get("options") is not None:
            field_entry["options"] = list(item["options"])
        if item.get("default") is not None:
            field_entry["default"] = item["default"]
        normalized_fields.append(field_entry)

    return {
        "kind": "form",
        "id": form_id,
        "action": action,
        "method": method.upper(),
        "fields": normalized_fields,
    }


def export_table_schema(
    columns: Sequence[str],
    *,
    table_id: str | None = None,
    endpoint: str | None = None,
    sortable: Sequence[str] = (),
    searchable: bool = False,
    filters: Sequence[str] = (),
) -> dict[str, Any]:
    """Export a JSON-serializable schema describing a ``DataTable`` contract."""
    return {
        "kind": "table",
        "id": table_id,
        "endpoint": endpoint,
        "columns": [str(col) for col in columns],
        "sortable": [str(col) for col in sortable],
        "searchable": bool(searchable),
        "filters": [str(f) for f in filters],
    }


@beta
@dataclass
class AgentManifest:
    """Structured JSON manifest describing an app's agent actions and schemas."""

    name: str
    version: str = "1.0.0"
    description: str = ""
    actions: list[dict[str, Any]] = field(default_factory=list)
    forms: list[dict[str, Any]] = field(default_factory=list)
    tables: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable dictionary representation."""
        return {
            "schema_version": "1.0",
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "actions": list(self.actions),
            "forms": list(self.forms),
            "tables": list(self.tables),
        }


def _extract_agent_meta(endpoint: Any) -> Mapping[str, Any] | None:
    meta = getattr(endpoint, "__faststrap_agent_action__", None)
    if isinstance(meta, Mapping):
        return meta
    wrapped = getattr(endpoint, "__wrapped__", None)
    if wrapped is not None:
        meta = getattr(wrapped, "__faststrap_agent_action__", None)
        if isinstance(meta, Mapping):
            return meta
    for cell in getattr(endpoint, "__closure__", ()) or ():
        try:
            inner = cell.cell_contents
        except ValueError:
            continue
        meta = getattr(inner, "__faststrap_agent_action__", None)
        if isinstance(meta, Mapping):
            return meta
    return None


@beta
def build_agent_manifest(
    app: Any,
    *,
    name: str = "Faststrap App",
    version: str = "1.0.0",
    description: str = "",
    forms: Sequence[dict[str, Any]] = (),
    tables: Sequence[dict[str, Any]] = (),
) -> AgentManifest:
    """Discover ``@agent_action`` routes on a FastHTML/Starlette app."""
    discovered_actions: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for route in getattr(app, "routes", ()):
        endpoint = getattr(route, "endpoint", None)
        meta = _extract_agent_meta(endpoint)
        if meta is None:
            continue
        route_path = meta.get("path") or getattr(route, "path", "/")
        methods = sorted(getattr(route, "methods", ()) or [meta.get("method", "POST")])
        method = meta.get("method") or methods[0]
        key = (str(meta.get("name", "")), str(route_path))
        if key in seen:
            continue
        seen.add(key)
        discovered_actions.append(
            {
                **meta,
                "path": route_path,
                "method": method,
            }
        )

    return AgentManifest(
        name=name,
        version=version,
        description=description,
        actions=discovered_actions,
        forms=list(forms),
        tables=list(tables),
    )


@beta
def mount_agent_manifest(
    app: Any,
    *,
    path: str = "/.well-known/faststrap-agent.json",
    name: str = "Faststrap App",
    version: str = "1.0.0",
    description: str = "",
    forms: Sequence[dict[str, Any]] = (),
    tables: Sequence[dict[str, Any]] = (),
) -> None:
    """Mount a JSON agent discovery endpoint on a FastHTML app."""
    if getattr(app, "_faststrap_agent_manifest_mounted", False):
        return

    @app.get(path)
    def _faststrap_agent_manifest() -> JSONResponse:
        manifest = build_agent_manifest(
            app,
            name=name,
            version=version,
            description=description,
            forms=forms,
            tables=tables,
        )
        return JSONResponse(manifest.to_dict())

    app._faststrap_agent_manifest_mounted = True
