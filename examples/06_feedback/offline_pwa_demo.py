"""Phase 3 Showcase: M2 Offline PWA Primitives.

Run with: python examples/06_feedback/offline_pwa_demo.py
"""

from __future__ import annotations

from fasthtml.common import H1, H2, P, Div, FastHTML, serve

from faststrap import (
    Button,
    Card,
    Col,
    Container,
    OfflineBanner,
    PendingChangesList,
    Row,
    SyncQueueBadge,
    SyncStatusIndicator,
    add_bootstrap,
)

app = FastHTML()
add_bootstrap(app, theme="teal-oasis", mode="auto")

PENDING_QUEUE = [
    {
        "title": "Save Lab Observation #14",
        "subtitle": "POST /api/observations",
        "timestamp": "2m ago",
        "retry_href": "/retry-all",
    },
    {
        "title": "Update Student Quiz Score",
        "subtitle": "PATCH /api/grades/42",
        "timestamp": "35s ago",
        "retry_href": "/retry-all",
    },
]


@app.route("/")
def home():
    return Container(
        Div(
            H1("Phase 3: Offline PWA Primitives", cls="h3 mb-1"),
            P(
                "Demonstrates OfflineBanner (auto-toggles on navigator.onLine), "
                "SyncStatusIndicator, SyncQueueBadge, and PendingChangesList.",
                cls="text-body-secondary mb-3",
            ),
            cls="pt-4",
        ),
        # Auto-reactive banner (hidden while online, shows automatically when offline)
        OfflineBanner(dismissible=True, cls="mb-3"),
        # Always-visible preview banner for visual inspection while online
        Div(
            H2("Offline Banner Preview (simulated)", cls="h6 text-body-secondary mb-2"),
            Div(
                "You are currently offline. Changes will sync when reconnected.",
                cls="alert alert-warning mb-4",
                role="status",
            ),
        ),
        Row(
            Col(
                Card(
                    Div(
                        SyncStatusIndicator("synced", last_synced="just now"),
                        SyncStatusIndicator("syncing"),
                        SyncStatusIndicator("offline"),
                        SyncStatusIndicator("error"),
                        SyncQueueBadge(len(PENDING_QUEUE), label="queued"),
                        cls="d-flex flex-wrap gap-2 align-items-center",
                    ),
                    header="Sync Status & Queue Badges",
                ),
                md=5,
                cls="mb-4",
            ),
            Col(
                Div(
                    PendingChangesList(
                        PENDING_QUEUE,
                        on_retry_all="/retry-all",
                        hx_target="#pending-changes-wrap",
                    ),
                    id="pending-changes-wrap",
                ),
                md=7,
                cls="mb-4",
            ),
        ),
        Button("Reset Queue", hx_post="/reset-queue", hx_target="#pending-changes-wrap", size="sm"),
        cls="pb-5",
    )


@app.route("/retry-all", methods=["POST"])
def retry_all():
    return Div(
        PendingChangesList([], empty_text="All queued changes synced!"),
        id="pending-changes-wrap",
    )


@app.route("/reset-queue", methods=["POST"])
def reset_queue():
    return Div(
        PendingChangesList(
            PENDING_QUEUE,
            on_retry_all="/retry-all",
            hx_target="#pending-changes-wrap",
        ),
        id="pending-changes-wrap",
    )


if __name__ == "__main__":
    serve(port=5012)
