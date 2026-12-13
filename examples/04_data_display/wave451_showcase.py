"""Showcase for Wave #4, #5, #1, and High-Value Additions.

Run with: python examples/04_data_display/wave451_showcase.py
"""

from __future__ import annotations

from fasthtml.common import H1, H2, P, A, Div, FastHTML, Form, serve

from faststrap import (
    BulkActionBar,
    Button,
    CopyButton,
    DiffViewer,
    Input,
    MobileFilterSheet,
    PdfViewer,
    ResourceList,
    ResponsiveVisibility,
    Sidebar,
    TouchTarget,
    add_bootstrap,
)
from faststrap.agents import agent_action, export_table_schema, mount_agent_manifest

app = FastHTML()
add_bootstrap(app, theme="indigo-night", mode="auto")


@app.post("/resources/archive")
@agent_action(
    "archive_resources",
    description="Archive selected resources in batch",
    requires_confirmation=True,
    tags=("resources", "bulk"),
)
def archive_resources(resource_ids: str) -> str:
    return f"Archived: {resource_ids}"


mount_agent_manifest(
    app,
    name="Faststrap Wave #4/#5/#1 Showcase",
    version="0.10.3-dev",
    tables=[
        export_table_schema(
            ["name", "status", "updated"],
            table_id="resources-table",
            endpoint="/resources",
            sortable=["name", "updated"],
            searchable=True,
            filters=["status"],
        )
    ],
)


@app.route("/")
def home():
    main_content = Div(
        Div(
            H1("App-Shell, Docs, Mobile & Agent-Native Showcase", cls="h3 mb-1"),
            P(
                "Demonstrates Sidebar, PdfViewer, ResourceList, CopyButton, DiffViewer, "
                "BulkActionBar, MobileFilterSheet, TouchTarget, ResponsiveVisibility, and "
                "/.well-known/faststrap-agent.json.",
                cls="text-body-secondary mb-4",
            ),
        ),
        Div(
            MobileFilterSheet(
                Form(
                    Input("q", label="Filter resources", placeholder="Search..."),
                    Button("Apply", type="submit", variant="primary", cls="mt-2"),
                ),
                sheet_id="showcase-filters",
                active_count=1,
            ),
            TouchTarget(
                CopyButton(text="pip install faststrap", copied_label="Copied!"),
            ),
            ResponsiveVisibility(
                A(
                    "Inspect Agent Manifest JSON",
                    href="/.well-known/faststrap-agent.json",
                    cls="btn btn-sm btn-outline-info",
                ),
                show_on="sm",
                display="inline-block",
            ),
            cls="d-flex flex-wrap align-items-center gap-2 mb-4",
        ),
        H2("1. ResourceList & BulkActionBar", cls="h5 mb-3"),
        ResourceList(
            [
                {
                    "title": "model-eval-v3.pt",
                    "subtitle": "PyTorch checkpoint · 142 MB",
                    "icon": "box",
                    "status": "success",
                    "meta": "5m ago",
                },
                {
                    "title": "training-report.pdf",
                    "subtitle": "Quarterly ablation summary",
                    "icon": "file-earmark-pdf",
                    "status": "info",
                    "meta": "1h ago",
                },
            ],
            cls="mb-3",
        ),
        BulkActionBar(
            Button("Archive", size="sm", variant="primary"),
            Button("Export", size="sm", variant="secondary"),
            count=2,
            sticky=False,
            cls="mb-4",
        ),
        H2("2. DiffViewer", cls="h5 mb-3"),
        DiffViewer(
            "add_bootstrap(app, mode='light')\nreturn Div('hello')\n",
            "add_bootstrap(app, mode='auto')\nreturn Div('hello world')\n",
            title="app.py",
            cls="mb-4",
        ),
        H2("3. PdfViewer", cls="h5 mb-3"),
        PdfViewer(
            "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
            title="Sample PDF Report",
            height="360px",
        ),
        cls="p-4",
    )

    return Sidebar(
        A("Overview", href="#", cls="nav-link py-1"),
        A("Agent Manifest", href="/.well-known/faststrap-agent.json", cls="nav-link py-1"),
        header="Faststrap Shell",
        footer="v0.10.x",
        content=main_content,
        breakpoint="lg",
    )


if __name__ == "__main__":
    serve(port=5015)
