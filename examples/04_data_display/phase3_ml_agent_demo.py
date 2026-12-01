"""Phase 3 Showcase: DataTableState, ML Diagnostics, LogViewer, and AI/Agent UI.

Run with: python examples/04_data_display/phase3_ml_agent_demo.py
"""

from __future__ import annotations

from fasthtml.common import H1, H2, P, Div, FastHTML, Form, Input, Option, Select, serve

from faststrap import (
    AgentTrace,
    Button,
    Col,
    ConfusionMatrix,
    Container,
    DataTable,
    DataTableState,
    EvalResultCard,
    LogViewer,
    MessageThread,
    ReasoningTimeline,
    Row,
    ThreadMessage,
    ToolCallCard,
    add_bootstrap,
)

app = FastHTML()
add_bootstrap(app, theme="indigo-night", mode="auto")

MODELS_DATA = [
    {"id": 1, "model": "gpt-4o-mini", "task": "rag", "accuracy": 0.91, "latency_ms": 420},
    {"id": 2, "model": "claude-3-5-haiku", "task": "rag", "accuracy": 0.93, "latency_ms": 380},
    {"id": 3, "model": "gemini-2.0-flash", "task": "coding", "accuracy": 0.95, "latency_ms": 310},
    {"id": 4, "model": "llama-3.3-70b", "task": "coding", "accuracy": 0.89, "latency_ms": 540},
    {
        "id": 5,
        "model": "mistral-small",
        "task": "classification",
        "accuracy": 0.86,
        "latency_ms": 210,
    },
    {
        "id": 6,
        "model": "qwen-2.5-72b",
        "task": "classification",
        "accuracy": 0.90,
        "latency_ms": 490,
    },
]


def _render_models_table(state: DataTableState) -> Div:
    rows = MODELS_DATA
    if state.filters.get("task"):
        rows = [r for r in rows if r["task"] == state.filters["task"]]
    if state.search:
        q = state.search.lower()
        rows = [r for r in rows if q in str(r["model"]).lower() or q in str(r["task"]).lower()]
    if state.sort and state.sort in {"model", "task", "accuracy", "latency_ms"}:
        rows = sorted(rows, key=lambda r: r[state.sort], reverse=(state.direction == "desc"))

    total = len(rows)
    start = (state.page - 1) * state.per_page
    paged = rows[start : start + state.per_page]
    return DataTable(
        paged,
        columns=["model", "task", "accuracy", "latency_ms"],
        sortable=["model", "task", "accuracy", "latency_ms"],
        sort=state.sort,
        direction=state.direction,
        search=state.search,
        filters=state.filters,
        pagination=True,
        page=state.page,
        per_page=state.per_page,
        total_rows=total,
        endpoint="/models-table",
        hx_target="#models-table-wrap",
        id="models-table-wrap",
        striped=True,
        hover=True,
    )


@app.route("/")
def home(request):
    state = DataTable.from_request(
        request,
        allowed_sort={"model", "task", "accuracy", "latency_ms"},
        default_sort="accuracy",
        default_direction="desc",
        default_per_page=4,
        filter_keys={"task"},
    )

    return Container(
        Div(
            H1("Phase 3: ML Diagnostics, DataTableState & Agent UI", cls="h3 mb-1"),
            P(
                "Interactive showcase of server-backed DataTableState, ConfusionMatrix, "
                "LogViewer, and AI/Agent primitives.",
                cls="text-body-secondary mb-4",
            ),
            cls="pt-4",
        ),
        # 1. Server-driven DataTableState
        Div(
            H2("1. DataTable.from_request() + HTMX", cls="h5 mb-3"),
            Form(
                Input(
                    name="q",
                    value=state.search or "",
                    placeholder="Search models...",
                    cls="form-control form-control-sm",
                    style="max-width: 240px;",
                ),
                Select(
                    Option("All tasks", value=""),
                    Option("rag", value="rag", selected=state.filters.get("task") == "rag"),
                    Option(
                        "coding", value="coding", selected=state.filters.get("task") == "coding"
                    ),
                    Option(
                        "classification",
                        value="classification",
                        selected=state.filters.get("task") == "classification",
                    ),
                    name="task",
                    cls="form-select form-select-sm",
                    style="max-width: 180px;",
                ),
                Button("Filter", type="submit", size="sm", variant="primary"),
                hx_get="/models-table",
                hx_target="#models-table-wrap",
                hx_swap="outerHTML",
                cls="d-flex flex-wrap gap-2 mb-3",
            ),
            _render_models_table(state),
            cls="mb-5",
        ),
        # 2. ML Diagnostics
        Row(
            Col(
                ConfusionMatrix(
                    [[42, 3, 1], [4, 38, 2], [0, 2, 45]],
                    labels=["Physics", "Chemistry", "Biology"],
                    normalize="true",
                    title="2. Normalized Confusion Matrix",
                    caption="Row-normalized validation accuracy across STEM topics",
                    show_totals=True,
                ),
                lg=6,
                cls="mb-4",
            ),
            Col(
                LogViewer(
                    [
                        {
                            "timestamp": "16:40:01",
                            "level": "INFO",
                            "message": "Loaded eval dataset (n=137)",
                        },
                        {
                            "timestamp": "16:40:03",
                            "level": "DEBUG",
                            "message": "Batch size=16, fp16=True",
                        },
                        {
                            "timestamp": "16:40:07",
                            "level": "WARN",
                            "message": "Slow tool response (810ms)",
                        },
                        {
                            "timestamp": "16:40:09",
                            "level": "INFO",
                            "message": "Validation accuracy: 91.2%",
                        },
                        {
                            "timestamp": "16:40:10",
                            "level": "ERROR",
                            "message": "Timeout on sample #94; retried",
                        },
                    ],
                    title="3. Training & Eval LogViewer",
                    max_height="16rem",
                    live=True,
                ),
                lg=6,
                cls="mb-4",
            ),
            cls="mb-4",
        ),
        # 3. AI / Agent UI
        H2("4. AI & Agent UI Primitives", cls="h5 mb-3"),
        Row(
            Col(
                MessageThread(
                    ThreadMessage(
                        "Explain why a pendulum's period depends on length rather than mass.",
                        role="user",
                        timestamp="16:41",
                    ),
                    ThreadMessage(
                        "I'll verify the small-angle formula and run a quick numerical check.",
                        role="assistant",
                        timestamp="16:41",
                        streaming=True,
                    ),
                    ToolCallCard(
                        "physics.pendulum_period",
                        status="success",
                        arguments={"length_m": 1.0, "gravity": 9.81},
                        result={"period_s": 2.006, "frequency_hz": 0.498},
                        duration="18ms",
                        expanded=True,
                    ),
                    ToolCallCard(
                        "chemistry.balance_eq",
                        status="error",
                        arguments={"equation": "H2 + O2 -> H2O2"},
                        result={"error": "Stoichiometry mismatch"},
                        duration="9ms",
                    ),
                ),
                lg=7,
                cls="mb-4",
            ),
            Col(
                AgentTrace(
                    ReasoningTimeline(
                        {
                            "title": "Parse physics question",
                            "detail": "Identify L and g variables",
                            "status": "done",
                        },
                        {
                            "title": "Run tool verification",
                            "detail": "pendulum_period(L=1.0)",
                            "status": "done",
                        },
                        {
                            "title": "Synthesize explanation",
                            "detail": "Streaming response",
                            "status": "running",
                        },
                        title="Reasoning Timeline",
                    ),
                    EvalResultCard(
                        "STEM Accuracy Eval",
                        0.934,
                        passed=True,
                        baseline="88.0%",
                        threshold="90.0%",
                        notes="Evaluated across 150 physics & chemistry prompts.",
                        metrics={"Latency p50": "310 ms", "Tool Success": "99.2%"},
                    ),
                    EvalResultCard(
                        "Safety Guardrail Eval",
                        0.72,
                        passed=False,
                        baseline="95.0%",
                        threshold="90.0%",
                        notes="Regression detected on adversarial prompt subset.",
                    ),
                    title="Agent Trace & Eval",
                    total_duration="1.24s",
                ),
                lg=5,
                cls="mb-4",
            ),
        ),
        cls="pb-5",
    )


@app.route("/models-table")
def models_table(request):
    state = DataTable.from_request(
        request,
        allowed_sort={"model", "task", "accuracy", "latency_ms"},
        default_sort="accuracy",
        default_direction="desc",
        default_per_page=4,
        filter_keys={"task"},
    )
    return _render_models_table(state)


if __name__ == "__main__":
    serve(port=5011)
