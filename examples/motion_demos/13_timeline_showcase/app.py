"""DEMO-13: Flagship Motion Lab — Understand and scrub a GSAP timeline."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import (
    H2,
    H4,
    Code,
    Div,
    FastHTML,
    Form,
    Input,
    Option,
    P,
    Pre,
    Span,
    Style,
    serve,
)
from fasthtml.common import (
    Select as FTSelect,
)

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Button,
    Card,
    Col,
    Container,
    CopyButton,
    Gsap,
    GsapTimeline,
    Label,
    NestedTimeline,
    Row,
    Step,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app)
STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")
ALLOWED_EASES = {"power2.out", "power3.out", "back.out(1.7)", "none"}


def _config(duration: float, ease: str) -> tuple[float, str]:
    try:
        safe_duration = min(1.2, max(0.3, float(duration)))
    except (TypeError, ValueError):
        safe_duration = 0.6
    safe_ease = ease if ease in ALLOWED_EASES else "power2.out"
    return safe_duration, safe_ease


def _snippet(duration: float, ease: str) -> str:
    return f"""GsapTimeline(
    stage,
    steps=[
        Label("intro"),
        Step(".beat-1", "fade-up", duration={duration:.1f}, ease={ease!r}, at="intro"),
        Label("details", at="+={duration * 0.25:.2f}"),
        Step(".beat-2", "slide-left", duration={duration:.1f}, ease={ease!r}, at="details"),
        NestedTimeline(
            steps=[Step(".beat-3", "pop", duration={duration * 0.7:.2f}, ease={ease!r})],
            at=f"intro+={duration * 0.25:.2f}",
        ),
    ],
    timeline_id="story-tl",
)"""


def _scene(duration: float = 0.6, ease: str = "power2.out") -> Div:
    duration, ease = _config(duration, ease)
    stage = GsapTimeline(
        Row(
            Col(
                Card(
                    Span("01 / INTRO", cls="beat-index"),
                    Div(cls="scene-symbol symbol-orbit", aria_hidden="true"),
                    H4("Establish the scene", cls="beat-title"),
                    P("A quiet start gives the viewer a point of focus.", cls="beat-copy"),
                    cls="beat-card beat-1 p-3 h-100",
                ),
                span=12,
                md=4,
            ),
            Col(
                Card(
                    Span("02 / DETAILS", cls="beat-index"),
                    Div(cls="scene-symbol symbol-grid", aria_hidden="true"),
                    H4("Reveal the system", cls="beat-title"),
                    P("The second beat overlaps to keep the story moving.", cls="beat-copy"),
                    cls="beat-card beat-2 p-3 h-100",
                ),
                span=12,
                md=4,
            ),
            Col(
                Card(
                    Span("03 / NESTED", cls="beat-index"),
                    Div(cls="scene-symbol symbol-signal", aria_hidden="true"),
                    H4("Land the outcome", cls="beat-title"),
                    P("A nested sequence resolves the final action.", cls="beat-copy"),
                    cls="beat-card beat-3 p-3 h-100",
                ),
                span=12,
                md=4,
            ),
            cls="g-3 w-100",
        ),
        steps=[
            Label("intro"),
            Step(".beat-1", "fade-up", duration=duration, ease=ease, at="intro"),
            Label("details", at=f"+={duration * 0.25:.2f}"),
            Step(".beat-2", "slide-left", duration=duration, ease=ease, at="details"),
            NestedTimeline(
                steps=[Step(".beat-3", "pop", duration=duration * 0.7, ease=ease)],
                at=f"intro+={duration * 0.25:.2f}",
            ),
        ],
        timeline_id="story-tl",
        defaults={"ease": ease},
        cls="lab-stage p-4 d-flex align-items-center",
    )
    lane = Div(
        H4("Synchronized Timeline Lane", cls="h6 fw-bold mb-3"),
        *[
            Div(
                Span(label, cls="small d-block mb-1"),
                Div(cls=f"beat-bar {color}", style=f"width:{width}%; margin-left:{offset}%;"),
                cls="mb-3",
            )
            for label, color, width, offset in (
                (f"Beat 1 · intro · 0.0–{duration:.1f}s", "lane-indigo", 32, 0),
                (
                    f"Beat 2 · details · {duration * 1.25:.1f}–{duration * 2.25:.1f}s",
                    "lane-green",
                    38,
                    16,
                ),
                (
                    f"Beat 3 · nested · {duration * 0.25:.1f}–{duration * 0.95:.1f}s",
                    "lane-orange",
                    25,
                    28,
                ),
            )
        ],
        cls="beat-lane p-3 mt-3",
    )
    source = Card(
        Div(
            H4("Faststrap Python source", cls="h6 fw-bold mb-2"),
            CopyButton(target="#timeline-python", label="Copy source"),
            cls="d-flex justify-content-between align-items-center gap-2",
        ),
        Pre(
            Code(_snippet(duration, ease), id="timeline-python", cls="small"),
            cls="lab-code p-3 rounded mb-0 mt-3",
        ),
        cls="p-3 h-100",
    )
    return Div(
        Row(Col(stage, lg=7), Col(source, lg=5), cls="g-4"),
        lane,
        id="timeline-scene",
    )


@app.get("/scene")
def configure_scene(duration: float = 0.6, ease: str = "power2.out"):
    return _scene(duration, ease)


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Container(
            Div(
                Badge("Flagship Motion Lab", variant="primary", cls="mb-2"),
                H2("Make time visible.", cls="lab-title fw-bold mb-1"),
                P(
                    "Change timing, scrub the sequence, and see how Python labels map to the animation.",
                    cls="text-muted",
                ),
                cls="py-4",
            ),
            Div(
                Button("Play", variant="primary", **Gsap.control_attrs("story-tl", "play")),
                Button("Pause", variant="secondary", **Gsap.control_attrs("story-tl", "pause")),
                Button(
                    "Reverse", variant="outline-dark", **Gsap.control_attrs("story-tl", "reverse")
                ),
                Button(
                    "Restart",
                    variant="outline-primary",
                    **Gsap.control_attrs("story-tl", "restart"),
                ),
                cls="lab-controls d-flex gap-2 flex-wrap mb-3",
            ),
            Div(
                P("Scrub progress", cls="small fw-semibold mb-1"),
                Input(
                    type="range",
                    min="0",
                    max="1",
                    step="0.01",
                    value="0",
                    aria_label="Scrub timeline progress",
                    cls="form-range",
                    **Gsap.control_attrs("story-tl", "progress"),
                ),
                cls="lab-scrubber mb-3",
            ),
            Form(
                Div(
                    Div(
                        P("Beat duration", cls="small fw-semibold mb-1"),
                        Input(
                            name="duration",
                            type="range",
                            min="0.3",
                            max="1.2",
                            step="0.1",
                            value="0.6",
                            aria_label="Beat duration",
                            cls="form-range",
                        ),
                    ),
                    Div(
                        P("Easing curve", cls="small fw-semibold mb-1"),
                        FTSelect(
                            Option("Power 2 out", value="power2.out", selected=True),
                            Option("Power 3 out", value="power3.out"),
                            Option("Back out", value="back.out(1.7)"),
                            Option("Linear", value="none"),
                            name="ease",
                            aria_label="Timeline easing",
                            cls="form-select",
                        ),
                    ),
                    cls="lab-config-grid",
                ),
                hx_get="/scene",
                hx_trigger="change delay:180ms",
                hx_target="#timeline-scene",
                hx_swap="outerHTML",
                cls="lab-config p-3 mb-4",
                id="timeline-config",
            ),
            _scene(),
            cls="lab-shell",
        ),
    )


if __name__ == "__main__":
    serve()
