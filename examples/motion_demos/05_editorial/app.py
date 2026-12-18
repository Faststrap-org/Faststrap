"""DEMO-05: Editorial Magazine Website with SplitText autoSplit."""

# Prefer this checkout when examples are launched from a machine with an older
# Faststrap already present on PYTHONPATH.
import sys
from pathlib import Path

from fasthtml.common import (
    H1,
    H3,
    Div,
    FastHTML,
    P,
    serve,
)  # noqa: I001 -- checkout path bootstrap intentionally splits imports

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
add_bootstrap(app, mode="light")
add_gsap(app, plugins=("ScrollTrigger", "SplitText"))


@app.get("/")
def home():
    return Container(
        Div(
            Badge("Issue 42 — Architecture", variant="dark", cls="mb-3"),
            H1(
                "The Return of Quiet Form in Modern Web Design",
                cls="display-4 fw-bold",
                **Gsap.split_attrs(by="lines,words", auto_split=True, stagger=0.04),
            ),
            P(
                "How progressive enhancement keeps typography fast, accessible, and expressive.",
                cls="lead text-muted mt-3",
            ),
            cls="py-5 border-bottom",
        ),
        Row(
            Col(
                Card(
                    H3("Grid Systems", cls="h5"),
                    P("Proportional rhythm across breakpoints.", cls="text-muted mb-0"),
                    cls="h-100",
                ),
                md=4,
            ),
            Col(
                Card(
                    H3("Readable Type", cls="h5"),
                    P("Accessible line-splitting for screen readers.", cls="text-muted mb-0"),
                    cls="h-100",
                ),
                md=4,
            ),
            Col(
                Card(
                    H3("Subtle Motion", cls="h5"),
                    P("Transform-only transitions.", cls="text-muted mb-0"),
                    cls="h-100",
                ),
                md=4,
            ),
            **Gsap.scroll_batch("> div", preset="fade-up", stagger=0.09),
            cls="g-4 py-5",
        ),
    )


if __name__ == "__main__":
    serve()
