"""DEMO-09: Minimalist Photography Portfolio."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import H1, Div, FastHTML, P, Style, serve
from fasthtml.svg import Circle, Line, Polygon, Rect, Svg

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Col,
    Container,
    Gsap,
    GsapTimeline,
    Row,
    Step,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="dark")
add_gsap(app, plugins=("ScrollTrigger", "Observer"))

STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")


def _plate_art(variant: int, label: str) -> Svg:
    if variant == 1:
        shapes = (
            Rect(x="0", y="0", width="320", height="180", fill="#18181b"),
            Circle(cx="210", cy="64", r="28", fill="#e4e4e7"),
            Line(x1="40", y1="20", x2="40", y2="160", stroke="#52525b", stroke_width="2"),
            Line(x1="90", y1="20", x2="90", y2="160", stroke="#3f3f46", stroke_width="2"),
        )
    else:
        shapes = (
            Rect(x="0", y="0", width="320", height="180", fill="#18181b"),
            Polygon(points="30,150 140,45 290,150", fill="#3f3f46"),
            Polygon(points="110,150 205,70 300,150", fill="#71717a"),
        )
    return Svg(
        *shapes,
        viewBox="0 0 320 180",
        cls="w-100 h-auto rounded mb-3",
        role="img",
        aria_label=label,
    )


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Container(
            GsapTimeline(
                H1("Monochrome Studies", cls="display-4 fw-bold photo-title"),
                P(
                    "Light, geometry, and silence across 35mm film.",
                    cls="lead text-secondary-emphasis photo-sub",
                ),
                steps=[
                    Step(".photo-title", "fade-up", duration=0.6),
                    Step(".photo-sub", "fade", duration=0.5, at="<0.2"),
                ],
                cls="py-5",
            ),
            Div(
                Row(
                    Col(
                        Div(
                            _plate_art(1, "Plate 01 — Kyoto Rain"),
                            P("Plate 01 — Kyoto Rain", cls="mb-0 fw-semibold"),
                            cls="photo-plate p-3",
                        ),
                        md=6,
                    ),
                    Col(
                        Div(
                            _plate_art(2, "Plate 02 — Concrete Dawn"),
                            P("Plate 02 — Concrete Dawn", cls="mb-0 fw-semibold"),
                            cls="photo-plate p-3",
                        ),
                        md=6,
                    ),
                    **Gsap.scroll_batch("> div", preset="scale", stagger=0.12),
                    cls="g-4 pb-5",
                ),
                **Gsap.observer(
                    "wheel,touch", on_down_event="gallery:next", on_up_event="gallery:prev"
                ),
            ),
        ),
    )


if __name__ == "__main__":
    serve()
