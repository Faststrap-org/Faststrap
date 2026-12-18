"""DEMO-12: HTMX 2 & 4 Lifecycle, OOB, Append, and Cleanup Showcase."""

# Prefer this checkout when examples are launched from a machine with an older
# Faststrap already present on PYTHONPATH.
import sys
from pathlib import Path

from fasthtml.common import (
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
    Button,
    Card,
    Container,
    Gsap,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app, plugins=("Flip",))

_counter = 0


@app.get("/")
def home():
    return Container(
        H2("HTMX Motion Lifecycle (DEMO-12)", cls="fw-bold py-4"),
        P(
            "Tests outerHTML swap roots, beforeend appends without resetting existing cards, and OOB updates.",
            cls="text-muted",
        ),
        Div(
            Button(
                "Replace Target (outerHTML)",
                hx_get="/replace",
                hx_target="#replace-box",
                hx_swap="outerHTML",
                variant="primary",
            ),
            Button(
                "Append Card (beforeend)",
                hx_get="/append",
                hx_target="#append-list",
                hx_swap="beforeend",
                variant="outline-primary",
            ),
            cls="d-flex gap-2 mb-4 flex-wrap",
        ),
        Card("Initial Replaceable Surface", id="replace-box", **Gsap.fade_up_attrs(), cls="mb-4"),
        Div(Card("Initial Item #0", cls="mb-2", **Gsap.pop_attrs()), id="append-list"),
        Div(id="oob-status", cls="mt-3 text-muted small"),
        cls="py-3",
    )


@app.get("/replace")
def replace():
    return (
        Card(
            "Replaced Root Surface (outerHTML animated!)",
            id="replace-box",
            **Gsap.pop_attrs(),
            cls="mb-4 border-primary",
        ),
        Div(
            "OOB Status: Replace swap completed and cleaned up prior context.",
            id="oob-status",
            hx_swap_oob="true",
            **Gsap.fade_attrs(),
        ),
    )


@app.get("/append")
def append():
    global _counter
    _counter += 1
    return Card(f"Appended Item #{_counter}", cls="mb-2", **Gsap.slide_left_attrs())


if __name__ == "__main__":
    serve()
