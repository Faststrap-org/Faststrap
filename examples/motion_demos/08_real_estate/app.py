"""DEMO-08: Real Estate Property Discovery Website."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import H1, H4, Div, FastHTML, P, Style, serve
from fasthtml.svg import Polygon, Rect, Svg

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Card,
    Col,
    Container,
    Gsap,
    Row,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app, plugins=("ScrollTrigger",))

STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")


def _elevation_svg(roof: str, label: str) -> Svg:
    return Svg(
        Rect(x="0", y="0", width="280", height="130", fill="#e2e8f0"),
        Polygon(points="30,70 140,22 250,70", fill=roof),
        Rect(x="50", y="70", width="180", height="50", fill="#ffffff", stroke="#94a3b8"),
        Rect(x="120", y="85", width="40", height="35", fill="#334155"),
        viewBox="0 0 280 130",
        cls="w-100 h-auto rounded mb-3",
        role="img",
        aria_label=label,
    )


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Container(
            Div(
                H1("Architectural Homes", cls="display-5 fw-bold", **Gsap.fade_up_attrs()),
                P(
                    "Curated residences with natural light and quiet courtyards.",
                    cls="lead text-muted",
                ),
                cls="py-5",
            ),
            Row(
                Col(
                    Card(
                        _elevation_svg("#3b82f6", "Glass Pavilion"),
                        Badge("Featured", variant="primary"),
                        H4("Glass Pavilion — $1.8M", cls="h5 mt-2"),
                        P("4 bed • 3.5 bath", cls="text-muted mb-0"),
                        cls="property-card p-3 h-100",
                    ),
                    md=4,
                ),
                Col(
                    Card(
                        _elevation_svg("#10b981", "Cedar Ridge"),
                        Badge("New", variant="success"),
                        H4("Cedar Ridge — $1.2M", cls="h5 mt-2"),
                        P("3 bed • 2 bath", cls="text-muted mb-0"),
                        cls="property-card p-3 h-100",
                    ),
                    md=4,
                ),
                Col(
                    Card(
                        _elevation_svg("#0ea5e9", "Harbor Loft"),
                        Badge("Open House", variant="info"),
                        H4("Harbor Loft — $940K", cls="h5 mt-2"),
                        P("2 bed • 2 bath", cls="text-muted mb-0"),
                        cls="property-card p-3 h-100",
                    ),
                    md=4,
                ),
                **Gsap.scroll_batch("> div", preset="fade-up", stagger=0.09),
                cls="g-4 pb-5",
            ),
        ),
    )


if __name__ == "__main__":
    serve()
