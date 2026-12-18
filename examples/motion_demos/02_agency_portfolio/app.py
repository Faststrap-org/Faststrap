"""DEMO-02: Creative Agency Portfolio using Faststrap Motion."""

# Prefer this checkout when examples are launched from a machine with an older
# Faststrap already present on PYTHONPATH.
import sys
from pathlib import Path

from fasthtml.common import (
    H1,
    H2,
    H4,
    FastHTML,
    P,
    serve,
)  # noqa: I001 -- checkout path bootstrap intentionally splits imports

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir():
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Button,
    Card,
    Col,
    Container,
    Gsap,
    GsapTimeline,
    Label,
    Row,
    Step,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="dark")
add_gsap(app, plugins=("ScrollTrigger", "SplitText"))


@app.get("/")
def home():
    return Container(
        GsapTimeline(
            Badge("Studio North", variant="light", cls="mb-3 agency-kicker"),
            H1(
                "We Design Interactive Digital Flagships",
                cls="display-3 fw-bold mb-3 agency-h1",
                **Gsap.split_attrs(by="words"),
            ),
            P(
                "Editorial typography, SVG craft, and scroll choreography.",
                cls="lead text-muted mb-4 agency-lead",
            ),
            Button("View Selected Work", variant="light", **Gsap.scroll_to("#work")),
            steps=[
                Label("open"),
                Step(".agency-kicker", "fade", duration=0.3, at="open"),
                Step(".agency-lead", "fade-up", duration=0.5, at="open+=0.2"),
            ],
            timeline_id="agency-hero",
            cls="py-5",
        ),
        H2("Selected Projects", id="work", cls="h4 fw-bold mt-4 mb-3"),
        Row(
            Col(
                Card(
                    H4("Atelier K", cls="h5"),
                    P("Luxury brand overhaul", cls="text-muted mb-0"),
                    cls="h-100",
                ),
                md=4,
            ),
            Col(
                Card(
                    H4("Veloce Audio", cls="h5"),
                    P("3D product launch", cls="text-muted mb-0"),
                    cls="h-100",
                ),
                md=4,
            ),
            Col(
                Card(
                    H4("Monolith AI", cls="h5"),
                    P("Design system & motion", cls="text-muted mb-0"),
                    cls="h-100",
                ),
                md=4,
            ),
            **Gsap.scroll_batch("> div", preset="fade-up", stagger=0.1),
            cls="g-3 pb-5",
        ),
    )


if __name__ == "__main__":
    serve()
