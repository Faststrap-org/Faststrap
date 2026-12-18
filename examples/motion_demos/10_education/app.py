"""DEMO-10: Course & Education Landing Page."""

# Prefer this checkout when examples are launched from a machine with an older
# Faststrap already present on PYTHONPATH.
import sys
from pathlib import Path

from fasthtml.common import (
    H1,
    H2,
    Div,
    FastHTML,
    P,
    serve,
)  # noqa: I001 -- checkout path bootstrap intentionally splits imports
from fasthtml.svg import Path as SvgPath
from fasthtml.svg import Svg

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir():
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
add_bootstrap(app, theme="teal-oasis", mode="light")
add_gsap(app, plugins=("ScrollTrigger", "DrawSVGPlugin", "MorphSVGPlugin"))


@app.get("/")
def home():
    return Container(
        Div(
            Badge("6-Week Cohort", variant="primary", cls="mb-2"),
            H1(
                "Full-Stack Python Web Engineering", cls="display-5 fw-bold", **Gsap.fade_up_attrs()
            ),
            P("Master FastHTML, HTMX, and progressive UI architecture.", cls="lead text-muted"),
            Svg(
                SvgPath(d="M 10 30 Q 95 5 180 30", stroke="#0d9488", stroke_width="3", fill="none"),
                width="190",
                height="40",
                **Gsap.draw_svg("0%", "100%", duration=1.2),
            ),
            Svg(
                SvgPath(
                    d="M10,10 L30,10 L20,30 Z",
                    fill="#0d9488",
                    **Gsap.morph_svg("#morph-target", duration=0.9),
                ),
                SvgPath(
                    d="M10,20 A10,10 0 1,0 30,20 A10,10 0 1,0 10,20",
                    id="morph-target",
                    style="visibility:hidden",
                ),
                width="40",
                height="40",
            ),
            cls="py-5",
        ),
        H2("Curriculum Modules", cls="h4 fw-bold mb-3"),
        Row(
            Col(Card("Week 1: FastHTML Routing & Components", cls="p-3 h-100"), md=4),
            Col(Card("Week 2: HTMX Swaps & OOB Patterns", cls="p-3 h-100"), md=4),
            Col(Card("Week 3: Motion & Accessibility", cls="p-3 h-100"), md=4),
            **Gsap.scroll_batch("> div", preset="fade-up", stagger=0.08),
            cls="g-3 pb-5",
        ),
    )


if __name__ == "__main__":
    serve()
