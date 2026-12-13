"""Tests for zero-dependency faststrap.agents discovery & schema protocol."""

from __future__ import annotations

from fasthtml.common import FastHTML
from starlette.testclient import TestClient

from faststrap.agents import (
    AgentManifest,
    agent_action,
    build_agent_manifest,
    export_form_schema,
    export_table_schema,
    mount_agent_manifest,
)


def test_agent_action_and_manifest_discovery() -> None:
    app = FastHTML()

    @app.post("/items/create")
    @agent_action(
        "create_item",
        description="Create a new inventory item",
        requires_confirmation=True,
        tags=("inventory", "write"),
    )
    def create_item(title: str, quantity: int = 1) -> str:
        return f"created:{title}:{quantity}"

    # Original callable behavior is preserved
    assert create_item("Widget", 3) == "created:Widget:3"

    form_schema = export_form_schema(
        [
            {"name": "title", "type": "text", "required": True, "label": "Item Title"},
            {"name": "quantity", "type": "number", "default": 1},
        ],
        form_id="create-item-form",
        action="/items/create",
    )
    table_schema = export_table_schema(
        ["id", "title", "quantity"],
        table_id="items-table",
        endpoint="/items",
        sortable=["title", "quantity"],
        searchable=True,
        filters=["status"],
    )

    manifest = build_agent_manifest(
        app,
        name="Inventory App",
        version="0.1.0",
        forms=[form_schema],
        tables=[table_schema],
    )
    assert isinstance(manifest, AgentManifest)
    data = manifest.to_dict()
    assert data["name"] == "Inventory App"
    assert len(data["actions"]) == 1
    action = data["actions"][0]
    assert action["name"] == "create_item"
    assert action["path"] == "/items/create"
    assert action["requires_confirmation"] is True
    assert action["params"]["title"]["required"] is True
    assert action["params"]["quantity"]["type"] == "integer"
    assert data["forms"][0]["fields"][0]["name"] == "title"
    assert data["tables"][0]["sortable"] == ["title", "quantity"]


def test_mount_agent_manifest_endpoint() -> None:
    app = FastHTML()

    @app.post("/ping")
    @agent_action("ping", description="Health ping")
    def ping() -> str:
        return "pong"

    mount_agent_manifest(app, name="Ping Service")
    # Calling twice is idempotent
    mount_agent_manifest(app, name="Ping Service")

    client = TestClient(app)
    resp = client.get("/.well-known/faststrap-agent.json")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["name"] == "Ping Service"
    assert payload["actions"][0]["name"] == "ping"
    assert payload["actions"][0]["path"] == "/ping"
