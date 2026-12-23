"""Tests for Phase 3 features: DataTableState/ORM bridge, ML diagnostics, Offline PWA, and Agent UI."""

from __future__ import annotations

import pytest
from fasthtml.common import Div, Span, to_xml

from faststrap import (
    AgentTrace,
    ConfusionMatrix,
    DataTable,
    DataTableState,
    EvalResultCard,
    LogViewer,
    MessageThread,
    OfflineBanner,
    PendingChangesList,
    ReasoningTimeline,
    SyncQueueBadge,
    SyncStatusIndicator,
    ThreadMessage,
    ToolCallCard,
    list_components,
)


class _DummyRequest:
    def __init__(self, query_params: dict[str, str]) -> None:
        self.query_params = query_params


class _MappingRequest(dict):  # type: ignore[type-arg]
    """Simulates Starlette Request (HTTPConnection inherits from Mapping)."""

    def __init__(self, query_params: dict[str, str]) -> None:
        super().__init__(type="http", path="/items")
        self.query_params = query_params


class _FakeQuery:
    def __init__(self, rows: list[dict[str, object]]) -> None:
        self._rows = rows
        self._offset = 0
        self._limit = len(rows)

    def count(self) -> int:
        return len(self._rows)

    def offset(self, n: int) -> _FakeQuery:
        self._offset = n
        return self

    def limit(self, n: int) -> _FakeQuery:
        self._limit = n
        return self

    def all(self) -> list[dict[str, object]]:
        return self._rows[self._offset : self._offset + self._limit]


def test_datatable_state_from_request_validates_and_clamps() -> None:
    req = _DummyRequest(
        {
            "sort": "invalid_col",
            "direction": "DESC",
            "q": "  alice  ",
            "page": "-3",
            "per_page": "500",
            "status": "active",
            "ignored": "foo",
        }
    )
    state = DataTable.from_request(
        req,
        allowed_sort={"name", "created_at"},
        default_sort="created_at",
        max_per_page=100,
        filter_keys={"status"},
    )
    assert isinstance(state, DataTableState)
    assert state.sort == "created_at"
    assert state.direction == "desc"
    assert state.search == "alice"
    assert state.page == 1
    assert state.per_page == 100
    assert state.filters == {"status": "active"}

    params = state.to_query_params()
    assert params["sort"] == "created_at"
    assert params["q"] == "alice"
    assert params["status"] == "active"

    # Starlette Request is a Mapping over ASGI scope; query_params must take precedence
    starlette_like = _MappingRequest({"sort": "name", "direction": "desc", "task": "coding"})
    st_state = DataTable.from_request(
        starlette_like,
        allowed_sort={"name"},
        filter_keys={"task"},
    )
    assert st_state.sort == "name"
    assert st_state.direction == "desc"
    assert st_state.filters == {"task": "coding"}


def test_datatable_state_filter_mapping_is_defensive_and_read_only() -> None:
    source = {"team": "ops"}
    state = DataTableState(filters=source)
    source["team"] = "sales"
    assert state.filters["team"] == "ops"
    with pytest.raises(TypeError):
        state.filters["team"] = "sales"  # type: ignore[index]


def test_datatable_from_query_supports_duck_typed_query() -> None:
    rows = [
        {"name": "Alpha", "score": 10},
        {"name": "Beta", "score": 20},
        {"name": "Gamma", "score": 30},
    ]
    state = DataTableState(page=2, per_page=1, sort="name", direction="asc")
    dt = DataTable.from_query(_FakeQuery(rows), state=state, endpoint="/items")
    html = to_xml(dt)
    assert "Beta" in html
    assert "Alpha" not in html
    assert "page=3" in html


def test_confusion_matrix_raw_and_normalized() -> None:
    raw_html = to_xml(
        ConfusionMatrix(
            [[18, 2], [3, 17]],
            labels=["Cat", "Dog"],
            title="Validation Confusion Matrix",
            show_totals=True,
        )
    )
    assert "Validation Confusion Matrix" in raw_html
    assert 'scope="col"' in raw_html
    assert 'scope="row"' in raw_html
    assert "Total" in raw_html
    assert "18" in raw_html

    norm_html = to_xml(
        ConfusionMatrix(
            [[9, 1], [2, 8]],
            labels=["Neg", "Pos"],
            normalize="true",
            show_counts=True,
        )
    )
    assert "90.0%" in norm_html
    assert "(9)" in norm_html

    with pytest.raises(ValueError, match="square"):
        ConfusionMatrix([[1, 2]])


def test_log_viewer_renders_strings_dicts_and_empty_state() -> None:
    html = to_xml(
        LogViewer(
            [
                "Starting training...",
                {"timestamp": "12:00:01", "level": "INFO", "message": "Epoch 1 complete"},
                {"level": "ERROR", "message": "NaN loss"},
            ],
            title="Worker Logs",
            endpoint="/logs",
            poll_interval=5,
        )
    )
    assert "Worker Logs" in html
    assert 'role="log"' in html
    assert 'hx-get="/logs"' in html
    assert "Epoch 1 complete" in html
    assert "text-danger" in html

    empty_html = to_xml(LogViewer([], empty_text="No logs yet."))
    assert "No logs yet." in empty_html


def test_offline_pwa_primitives() -> None:
    banner_hidden = to_xml(OfflineBanner())
    assert 'data-fs-offline-banner="true"' in banner_hidden
    assert "d-none" in banner_hidden

    banner_shown = to_xml(OfflineBanner("Offline mode", show=True, dismissible=True))
    assert "Offline mode" in banner_shown
    assert "btn-close" in banner_shown

    badge_zero = to_xml(SyncQueueBadge(0))
    assert "d-none" in badge_zero
    badge_three = to_xml(SyncQueueBadge(3, label="queued"))
    assert "3 queued" in badge_three

    status_html = to_xml(SyncStatusIndicator("syncing", last_synced="2m ago"))
    assert 'data-fs-sync-status="syncing"' in status_html
    assert "fx-spin" in status_html
    assert "2m ago" in status_html

    pending_html = to_xml(
        PendingChangesList(
            [{"title": "Update profile", "subtitle": "Queued offline", "retry_href": "/retry/1"}],
            on_retry_all="/sync/retry-all",
            hx_target="#pending-panel",
        )
    )
    assert "Update profile" in pending_html
    assert 'hx-post="/sync/retry-all"' in pending_html
    assert "Retry" in pending_html


def test_agent_ui_primitives() -> None:
    thread_html = to_xml(
        MessageThread(
            ThreadMessage("How is accuracy?", role="user", sender="Researcher"),
            ThreadMessage(
                Div("Accuracy is 94.2%."),
                role="assistant",
                timestamp="15:00",
                streaming=True,
                avatar=Span("AI"),
            ),
            label="Eval Chat",
        )
    )
    assert 'role="log"' in thread_html
    assert 'aria-label="Eval Chat"' in thread_html
    assert 'aria-busy="true"' in thread_html
    assert "Accuracy is 94.2%." in thread_html

    trace_html = to_xml(
        AgentTrace(
            ReasoningTimeline(
                {"title": "Fetch metrics", "detail": "Querying latest run", "status": "done"},
                {"title": "Compare baseline", "status": "running"},
                title="Plan",
            ),
            ToolCallCard(
                "query_metrics",
                status="success",
                arguments={"run_id": "run-42"},
                result={"accuracy": 0.942},
                duration="120ms",
                expanded=True,
            ),
            total_duration="340ms",
        )
    )
    assert "Agent Trace" in trace_html
    assert "query_metrics" in trace_html
    assert "run-42" in trace_html
    assert "340ms" in trace_html

    eval_html = to_xml(
        EvalResultCard(
            "MMLU STEM",
            0.842,
            passed=True,
            baseline="80.0%",
            threshold="82.0%",
            notes="Exceeds release gate",
            metrics={"Latency": "1.2s"},
        )
    )
    assert "MMLU STEM" in eval_html
    assert "84.2%" in eval_html
    assert "Pass" in eval_html
    assert "1.2s" in eval_html


def test_phase3_components_are_registered() -> None:
    registered = set(list_components())
    assert {
        "ConfusionMatrix",
        "LogViewer",
        "OfflineBanner",
        "SyncQueueBadge",
        "SyncStatusIndicator",
        "PendingChangesList",
        "ThreadMessage",
        "MessageThread",
        "ToolCallCard",
        "AgentTrace",
        "ReasoningTimeline",
        "EvalResultCard",
    }.issubset(registered)
