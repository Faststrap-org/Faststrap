"""Phase 4 Showcase: Experimental Three.js 3D Science & Education Simulations.

Run with: python examples/09_integrations/three_simulation_demo.py
"""

from __future__ import annotations

from fasthtml.common import H1, P, Div, FastHTML, Input, Label, serve

from faststrap import Button, Col, Container, Row, add_bootstrap
from faststrap.integrations import (
    SceneCamera,
    SceneLight,
    SceneObject,
    SimulationScene,
    SimulationSpec,
    add_three,
)

app = FastHTML()
add_bootstrap(app, theme="indigo-night", mode="dark")
add_three(app)


def _orbital_spec() -> dict:
    return SimulationSpec(
        objects=[
            SceneObject(
                "star",
                geometry="sphere",
                params={"radius": 0.9},
                position=(0.0, 0.0, 0.0),
                color="#f59e0b",
                roughness=0.3,
                animation={"type": "rotate_y", "speed": 0.4},
            ),
            SceneObject(
                "planet",
                geometry="sphere",
                params={"radius": 0.35},
                position=(2.4, 0.2, 0.0),
                color="#38bdf8",
                animation={"type": "oscillate_y", "speed": 2.0, "amplitude": 0.45},
            ),
            SceneObject(
                "ring",
                geometry="torus",
                params={"radius": 2.4, "tube": 0.03},
                rotation=(1.57, 0.0, 0.0),
                color="#64748b",
            ),
        ],
        camera=SceneCamera(position=(0.0, 3.2, 6.2), target=(0.0, 0.0, 0.0), fov=45.0),
        lights=[
            SceneLight("ambient", intensity=0.7),
            SceneLight("directional", intensity=1.4, position=(5.0, 8.0, 5.0)),
        ],
        background="#0b1120",
        grid=True,
    )


def _geometry_lab_spec(shape: str = "torus", color: str = "#a855f7") -> dict:
    return SimulationSpec(
        objects=[
            SceneObject(
                "specimen",
                geometry=shape,  # type: ignore[arg-type]
                position=(0.0, 0.8, 0.0),
                color=color,
                metalness=0.25,
                roughness=0.35,
                animation={"type": "rotate_y", "speed": 1.1},
            )
        ],
        camera=SceneCamera(position=(2.8, 2.2, 4.2), target=(0.0, 0.6, 0.0), fov=45.0),
        background="#111827",
        grid=True,
        axes=True,
    )


@app.route("/")
def home():
    return Container(
        Div(
            H1("Phase 4: Three.js 3D Simulation Showcase (Experimental)", cls="h3 mb-1"),
            P(
                "Interactive WebGL scenes built purely in Python using SimulationSpec, "
                "SimulationScene, and zero-reload parameter sliders.",
                cls="text-body-secondary mb-4",
            ),
            cls="pt-4",
        ),
        Row(
            Col(
                SimulationScene(
                    "orbital-lab",
                    title="1. Orbital & Harmonic Motion",
                    description="Drag to orbit, scroll to zoom, and adjust planet scale or oscillation speed.",
                    scene_config=_orbital_spec(),
                    height="380px",
                    telemetry=Div(
                        "Orbit radius: 2.4 AU · Tilt: 90° · Mode: WebGL + OrbitControls",
                        cls="small text-body-secondary",
                    ),
                    controls=Row(
                        Col(
                            Label("Planet Scale", cls="form-label small mb-1"),
                            Input(
                                type="range",
                                min="0.4",
                                max="2.2",
                                step="0.1",
                                value="1.0",
                                cls="form-range",
                                data_fs_three_target="orbital-lab",
                                data_fs_three_param="planet.scale",
                            ),
                            md=6,
                        ),
                        Col(
                            Label("Oscillation Speed", cls="form-label small mb-1"),
                            Input(
                                type="range",
                                min="0.2",
                                max="6.0",
                                step="0.2",
                                value="2.0",
                                cls="form-range",
                                data_fs_three_target="orbital-lab",
                                data_fs_three_param="planet.animation.speed",
                            ),
                            md=6,
                        ),
                    ),
                ),
                lg=6,
                cls="mb-4",
            ),
            Col(
                Div(
                    SimulationScene(
                        "geometry-lab",
                        title="2. HTMX Geometry Swap Lab",
                        description="Switch 3D specimens via HTMX to verify WebGL mount & cleanup.",
                        scene_config=_geometry_lab_spec("torus", "#a855f7"),
                        height="380px",
                        controls=Div(
                            Button(
                                "Torus",
                                hx_get="/specimen/torus",
                                hx_target="#geometry-lab-wrap",
                                hx_swap="innerHTML",
                                size="sm",
                                variant="primary",
                            ),
                            Button(
                                "Cone",
                                hx_get="/specimen/cone",
                                hx_target="#geometry-lab-wrap",
                                hx_swap="innerHTML",
                                size="sm",
                                variant="outline-light",
                            ),
                            Button(
                                "Cylinder",
                                hx_get="/specimen/cylinder",
                                hx_target="#geometry-lab-wrap",
                                hx_swap="innerHTML",
                                size="sm",
                                variant="outline-light",
                            ),
                            cls="d-flex gap-2",
                        ),
                    ),
                    id="geometry-lab-wrap",
                ),
                lg=6,
                cls="mb-4",
            ),
        ),
        cls="pb-5",
    )


@app.route("/specimen/{shape}")
def specimen(shape: str):
    colors = {"torus": "#a855f7", "cone": "#22c55e", "cylinder": "#ef4444"}
    safe_shape = shape if shape in colors else "torus"
    return SimulationScene(
        f"geometry-lab-{safe_shape}",
        title=f"2. HTMX Geometry Swap Lab ({safe_shape.title()})",
        description="Swapped via HTMX — FaststrapThree re-mounted cleanly.",
        scene_config=_geometry_lab_spec(safe_shape, colors[safe_shape]),
        height="380px",
        controls=Div(
            Button(
                "Torus",
                hx_get="/specimen/torus",
                hx_target="#geometry-lab-wrap",
                hx_swap="innerHTML",
                size="sm",
                variant="primary" if safe_shape == "torus" else "outline-light",
            ),
            Button(
                "Cone",
                hx_get="/specimen/cone",
                hx_target="#geometry-lab-wrap",
                hx_swap="innerHTML",
                size="sm",
                variant="primary" if safe_shape == "cone" else "outline-light",
            ),
            Button(
                "Cylinder",
                hx_get="/specimen/cylinder",
                hx_target="#geometry-lab-wrap",
                hx_swap="innerHTML",
                size="sm",
                variant="primary" if safe_shape == "cylinder" else "outline-light",
            ),
            cls="d-flex gap-2",
        ),
    )


if __name__ == "__main__":
    serve(port=5013)
