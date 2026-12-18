"""DEMO-07: Restaurant & Hospitality Website."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import H1, H2, Div, FastHTML, P, Style, serve
from fasthtml.svg import Circle, Line, Rect, Svg

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import Button, Col, Container, Gsap, Row, add_bootstrap, add_gsap  # noqa: E402, I001

app = FastHTML()
add_bootstrap(app, mode="dark")
add_gsap(app, plugins=("ScrollTrigger", "ScrollToPlugin"))

STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")


def _plate_svg(accent: str, label: str) -> Svg:
    return Svg(
        Rect(x="0", y="0", width="240", height="120", rx="10", fill="#14110f"),
        Circle(cx="120", cy="60", r="42", fill="#29231e", stroke=accent, stroke_width="2"),
        Circle(cx="120", cy="60", r="24", fill=accent, opacity="0.25"),
        Line(x1="95", y1="60", x2="145", y2="60", stroke=accent, stroke_width="2"),
        viewBox="0 0 240 120",
        cls="w-100 h-auto mb-3",
        role="img",
        aria_label=label,
    )


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Container(
            Div(
                H1("Osteria Solare", cls="display-3 fw-bold", **Gsap.fade_up_attrs()),
                P(
                    "Wood-fired seasonal plates & natural wines.",
                    cls="lead text-secondary-emphasis mb-4",
                ),
                Button("Explore Menu", variant="warning", **Gsap.scroll_to("#menu")),
                cls="py-5 text-center",
            ),
            H2("Tasting Highlights", id="menu", cls="h4 fw-bold mb-3", **Gsap.on_scroll("fade-up")),
            Row(
                Col(
                    Div(
                        _plate_svg("#f59e0b", "Charred Leeks"),
                        P("Charred Leeks & Hazelnut — $18", cls="mb-0 fw-semibold"),
                        cls="menu-card p-3 h-100",
                    ),
                    md=4,
                ),
                Col(
                    Div(
                        _plate_svg("#ef4444", "Tagliolini"),
                        P("Hand-Rolled Tagliolini — $28", cls="mb-0 fw-semibold"),
                        cls="menu-card p-3 h-100",
                    ),
                    md=4,
                ),
                Col(
                    Div(
                        _plate_svg("#a855f7", "Fig Tart"),
                        P("Roasted Fig Tart — $14", cls="mb-0 fw-semibold"),
                        cls="menu-card p-3 h-100",
                    ),
                    md=4,
                ),
                **Gsap.scroll_batch("> div", preset="pop", stagger=0.08),
                cls="g-3 pb-5",
            ),
        ),
    )


if __name__ == "__main__":
    serve()
