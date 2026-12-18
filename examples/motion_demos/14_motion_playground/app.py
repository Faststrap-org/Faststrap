"""DEMO-14: Interactive Motion Effects Playground."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import (
    H2,
    Code,
    Div,
    FastHTML,
    Option,
    P,
    Pre,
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
    Button,
    Card,
    Container,
    FormGroup,
    Gsap,
    Input,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app)

STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Container(
            H2("Faststrap Motion Playground (DEMO-14)", cls="fw-bold py-4 mb-1"),
            P(
                "Configure preset, duration, delay, and easing using the live Faststrap Motion API.",
                cls="text-muted mb-4",
            ),
            Div(
                FormGroup(
                    FTSelect(
                        Option("fade-up", value="fade-up"),
                        Option("pop", value="pop"),
                        Option("scale", value="scale"),
                        Option("slide-left", value="slide-left"),
                        Option("slide-right", value="slide-right"),
                        Option("fade", value="fade"),
                        name="preset",
                        cls="form-select",
                    ),
                    label="Preset",
                ),
                FormGroup(
                    Input("duration", value="0.5", input_type="number", step="0.1", min="0"),
                    label="Duration (s)",
                ),
                FormGroup(
                    Input("delay", value="0.0", input_type="number", step="0.1", min="0"),
                    label="Delay (s)",
                ),
                FormGroup(
                    FTSelect(
                        Option("power2.out", value="power2.out"),
                        Option("power3.out", value="power3.out"),
                        Option("back.out(1.7)", value="back.out(1.7)"),
                        Option("none", value="none"),
                        name="ease",
                        cls="form-select",
                    ),
                    label="Ease",
                ),
                Button(
                    "Run Preview",
                    variant="primary",
                    hx_get="/preview",
                    hx_include="[name='preset'],[name='duration'],[name='delay'],[name='ease']",
                    hx_target="#preview-stage",
                    hx_swap="outerHTML",
                ),
                cls="d-flex gap-3 align-items-end flex-wrap mb-4",
            ),
            _stage("fade-up", 0.5, 0.0, "power2.out"),
            cls="py-3",
        ),
    )


def _stage(preset: str, duration: float, delay: float, ease: str) -> Div:
    snippet = f"Gsap.attrs({preset!r}, duration={duration}, delay={delay}, ease={ease!r})"
    return Div(
        Card(
            H2(f"Preview: {preset}", cls="h4"),
            P(f"duration={duration}s • delay={delay}s • ease={ease}", cls="text-muted"),
            Pre(Code(snippet), cls="bg-body-tertiary p-2 rounded small mb-0"),
            **Gsap.attrs(preset, duration=duration, delay=delay, ease=ease),  # type: ignore[arg-type]
            cls="p-4 border-primary w-100",
        ),
        id="preview-stage",
        cls="playground-stage p-4 d-flex align-items-center",
    )


@app.get("/preview")
def preview(
    preset: str = "fade-up", duration: float = 0.5, delay: float = 0.0, ease: str = "power2.out"
):
    return _stage(preset, duration, delay, ease)


if __name__ == "__main__":
    serve()
