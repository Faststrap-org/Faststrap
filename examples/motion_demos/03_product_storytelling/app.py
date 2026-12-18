"""DEMO-03: Product Storytelling Website with Pinned Scrubbed ScrollTrigger."""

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

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir():
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Button,
    Card,
    Container,
    Gsap,
    GsapTimeline,
    Scroll,
    Step,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, theme="indigo-night", mode="dark")
add_gsap(app, plugins=("ScrollTrigger", "ScrollToPlugin"))


@app.get("/")
def home():
    return Container(
        Div(
            H1("AcoustiCore X1", cls="display-4 fw-bold"),
            P("Scroll to step through the acoustic chamber.", cls="lead text-muted"),
            Button("Jump to Story", variant="primary", **Gsap.scroll_to("#story")),
            cls="py-5 text-center",
        ),
        GsapTimeline(
            Card(
                Badge("01 — Driver", variant="primary"),
                H2("Titanium 40mm", cls="h4 mt-2"),
                cls="story-step-1 mb-3",
            ),
            Card(
                Badge("02 — Isolation", variant="info"),
                H2("-42 dB Active Seal", cls="h4 mt-2"),
                cls="story-step-2 mb-3",
            ),
            Card(
                Badge("03 — Battery", variant="success"),
                H2("48-Hour Playback", cls="h4 mt-2"),
                cls="story-step-3",
            ),
            steps=[
                Step(".story-step-1", "fade-up", duration=0.5),
                Step(".story-step-2", "slide-left", duration=0.5, at="+=0.2"),
                Step(".story-step-3", "pop", duration=0.5, at="+=0.2"),
            ],
            scroll=Scroll(pin=True, scrub=1, start="top top", end="+=900"),
            mobile="simple",
            id="story",
            cls="py-4",
        ),
        Div(cls="py-5", style="height: 60vh;"),
    )


if __name__ == "__main__":
    serve()
