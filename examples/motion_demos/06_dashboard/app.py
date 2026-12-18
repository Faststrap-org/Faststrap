"""DEMO-06: Flagship Live Operations — A Dashboard That Changes Safely."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import H2, H4, Div, FastHTML, Input, P, Span, Style, serve
from fasthtml.svg import Path as SvgPath
from fasthtml.svg import Rect, Svg

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Button,
    Col,
    Container,
    Gsap,
    GsapReveal,
    MetricCard,
    ModernToast,
    ModernToastStack,
    Row,
    StatusBadge,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, theme="teal-oasis", mode="dark", include_modern_toast=True)
add_gsap(app)

STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")

EVENTS = [
    ("Model inference batch #482", "Healthy", "success"),
    ("HTMX edge cache sync", "Active", "info"),
    ("Queue shard rebalance", "Warn", "warning"),
    ("Artifact mirror verification", "Healthy", "success"),
    ("Regional failover drill", "Active", "info"),
    ("Worker memory threshold", "Warn", "warning"),
]


def _trend_svg() -> Svg:
    return Svg(
        Rect(x="0", y="0", width="400", height="90", rx="8", fill="#0f172a"),
        SvgPath(
            d="M 16 70 L 76 58 L 136 62 L 196 36 L 256 42 L 316 20 L 384 26",
            stroke="#14b8a6",
            stroke_width="3",
            fill="none",
        ),
        viewBox="0 0 400 90",
        cls="w-100 h-auto",
        role="img",
        aria_label="Throughput trend sparkline (sample telemetry)",
    )


def _kpi_grid(latency: str, throughput: str, errors: str) -> Row:
    return Row(
        Col(MetricCard("P95 Latency", latency, delta="-6 ms"), span=12, md=4),
        Col(MetricCard("Throughput", throughput, delta="+8%"), span=12, md=4),
        Col(MetricCard("Error Rate", errors, delta="Nominal"), span=12, md=4),
        id="kpi-grid",
        **Gsap.stagger_attrs("pop", stagger=0.07),
        cls="g-3",
    )


def _event_rows(filter_kind: str = "all", query: str = "") -> Div:
    needle = query.strip().casefold()
    items = [
        e
        for e in EVENTS
        if (filter_kind == "all" or e[2] == filter_kind)
        and (not needle or needle in e[0].casefold())
    ]
    if not items:
        return Div(
            P("No events match. Try another search or filter.", cls="text-secondary mb-0"),
            id="event-list",
            role="status",
        )
    return Div(
        *[
            Div(
                Span(title),
                StatusBadge(label, variant=variant),  # type: ignore[arg-type]
                cls="ops-event",
            )
            for title, label, variant in items
        ],
        id="event-list",
        role="status",
        **Gsap.stagger_attrs("fade-up", stagger=0.05),
    )


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Container(
            Div(
                Row(
                    Col(
                        Div(
                            Span("NORTHSTAR / OPERATIONS", cls="fw-bold d-block mb-3"),
                            Badge("Sample Data", variant="secondary", cls="mb-3"),
                            Div(
                                Button(
                                    "All Events",
                                    variant="outline-light",
                                    size="sm",
                                    cls="w-100 mb-2",
                                    hx_get="/events?kind=all",
                                    hx_target="#event-list",
                                    hx_swap="outerHTML",
                                ),
                                Button(
                                    "Healthy Only",
                                    variant="outline-success",
                                    size="sm",
                                    cls="w-100 mb-2",
                                    hx_get="/events?kind=success",
                                    hx_target="#event-list",
                                    hx_swap="outerHTML",
                                ),
                                Button(
                                    "Warnings Only",
                                    variant="outline-warning",
                                    size="sm",
                                    cls="w-100",
                                    hx_get="/events?kind=warning",
                                    hx_target="#event-list",
                                    hx_swap="outerHTML",
                                ),
                                Div(
                                    H4("Motion ownership", cls="h6 fw-semibold mb-2 mt-4"),
                                    P(
                                        "The KPI region owns metric entrance motion. The event list owns filter and search updates. Refreshing one region leaves the other untouched.",
                                        cls="small mb-2",
                                    ),
                                    Span(
                                        "Reduced motion follows your device preference",
                                        cls="small",
                                    ),
                                    cls="ops-inspector p-3 mt-4",
                                ),
                            ),
                            cls="ops-sidebar p-3 h-100",
                        ),
                        span=12,
                        lg=3,
                    ),
                    Col(
                        Div(
                            H2("Systems, in motion.", cls="ops-heading fw-bold mb-0"),
                            Button(
                                "Refresh Metrics",
                                variant="primary",
                                hx_get="/metrics",
                                hx_target="#kpi-grid",
                                hx_swap="outerHTML",
                            ),
                            cls="d-flex justify-content-between align-items-center mb-4 flex-wrap gap-2",
                        ),
                        _kpi_grid(latency="42 ms", throughput="1,940 req/s", errors="0.02%"),
                        Div(
                            H4("Throughput Trend", cls="h6 fw-semibold mb-3"),
                            _trend_svg(),
                            cls="ops-panel p-3 mt-4",
                        ),
                        GsapReveal(
                            Div(
                                Input(
                                    name="q",
                                    placeholder="Search events…",
                                    aria_label="Search activity events",
                                    cls="form-control mb-3",
                                    hx_get="/events",
                                    hx_trigger="keyup changed delay:250ms",
                                    hx_target="#event-list",
                                    hx_swap="outerHTML",
                                ),
                                H4("Live Activity Stream", cls="h6 fw-semibold mb-3"),
                                _event_rows(),
                                cls="ops-panel p-3 mt-4",
                            ),
                            preset="fade-up",
                            delay=0.1,
                        ),
                        span=12,
                        lg=9,
                    ),
                    cls="g-4 py-4",
                ),
                cls="ops-shell",
            ),
            ModernToastStack(id="toast-container"),
        ),
    )


@app.get("/metrics")
def refresh_metrics():
    return (
        _kpi_grid(latency="38 ms", throughput="2,110 req/s", errors="0.01%"),
        ModernToast(
            "Metrics Updated",
            "Live snapshot refreshed via HTMX.",
            intent="success",
            hx_swap_oob="afterbegin:#toast-container",
        ),
    )


@app.get("/events")
def filter_events(kind: str = "all", q: str = ""):
    return _event_rows(kind, q)


if __name__ == "__main__":
    serve()
