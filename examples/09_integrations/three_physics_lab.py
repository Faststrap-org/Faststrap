"""Phase 4 Showcase 2: Interactive Physics & Molecular 3D Lab (Experimental).

Demonstrates standalone ThreeCanvas, SimulationScene, wireframe/color controls,
and multiple geometric primitives (cylinder, cone, torus, sphere, box).

Run with: python examples/09_integrations/three_physics_lab.py
"""

from __future__ import annotations

from fasthtml.common import H1, P, Div, FastHTML, Input, Label, serve

from faststrap import Col, Container, Row, add_bootstrap
from faststrap.integrations import (
    SceneCamera,
    SceneLight,
    SceneObject,
    SimulationScene,
    SimulationSpec,
    ThreeCanvas,
    add_three,
)

app = FastHTML()
add_bootstrap(app, theme="blue-ocean", mode="auto")
add_three(app)


def _lattice_spec() -> dict:
    return SimulationSpec(
        objects=[
            SceneObject(
                "nucleus",
                geometry="sphere",
                params={"radius": 0.65},
                position=(0.0, 0.0, 0.0),
                color="#ef4444",
                metalness=0.3,
                roughness=0.25,
            ),
            SceneObject(
                "electron-a",
                geometry="sphere",
                params={"radius": 0.22},
                position=(1.8, 0.0, 0.0),
                color="#38bdf8",
                animation={"type": "oscillate_y", "speed": 2.4, "amplitude": 0.7},
            ),
            SceneObject(
                "shell-a",
                geometry="torus",
                params={"radius": 1.8, "tube": 0.025},
                rotation=(1.57, 0.35, 0.0),
                color="#94a3b8",
                wireframe=False,
            ),
            SceneObject(
                "probe",
                geometry="cone",
                params={"radius": 0.3, "height": 0.8},
                position=(-1.8, 0.0, 0.0),
                color="#22c55e",
                animation={"type": "rotate_x", "speed": 1.5},
            ),
        ],
        camera=SceneCamera(position=(0.0, 2.4, 5.5), target=(0.0, 0.0, 0.0), fov=48.0),
        lights=[
            SceneLight("ambient", intensity=0.8),
            SceneLight("point", intensity=1.5, position=(3.0, 4.0, 3.0)),
        ],
        background="#0f172a",
        grid=True,
        axes=True,
    )


def _prism_spec() -> dict:
    return SimulationSpec(
        objects=[
            SceneObject(
                "prism",
                geometry="box",
                params={"width": 1.4, "height": 1.4, "depth": 1.4},
                color="#0d6efd",
                animation={"type": "rotate_y", "speed": 0.8},
            )
        ],
        camera=SceneCamera(position=(2.5, 2.0, 3.5), target=(0.0, 0.0, 0.0)),
        background="#1e293b",
    )


@app.route("/")
def home():
    return Container(
        Div(
            H1("Phase 4: Physics & Molecular 3D Lab", cls="h3 mb-1"),
            P(
                "Tests color picker, wireframe checkbox, position slider, and standalone ThreeCanvas.",
                cls="text-body-secondary mb-4",
            ),
            cls="pt-4",
        ),
        Row(
            Col(
                SimulationScene(
                    "atom-lab",
                    title="Atomic Lattice & Probe",
                    description="Live wireframe, color, and position controls.",
                    scene_config=_lattice_spec(),
                    height="360px",
                    controls=Row(
                        Col(
                            Label("Nucleus Color", cls="form-label small mb-1"),
                            Input(
                                type="color",
                                value="#ef4444",
                                cls="form-control form-control-color",
                                data_fs_three_target="atom-lab",
                                data_fs_three_param="nucleus.color",
                            ),
                            md=4,
                        ),
                        Col(
                            Label("Probe X Position", cls="form-label small mb-1"),
                            Input(
                                type="range",
                                min="-3.0",
                                max="-0.8",
                                step="0.1",
                                value="-1.8",
                                cls="form-range",
                                data_fs_three_target="atom-lab",
                                data_fs_three_param="probe.position.x",
                            ),
                            md=4,
                        ),
                        Col(
                            Div(
                                Input(
                                    type="checkbox",
                                    id="wireframe-toggle",
                                    cls="form-check-input",
                                    data_fs_three_target="atom-lab",
                                    data_fs_three_param="nucleus.wireframe",
                                ),
                                Label(
                                    "Wireframe Nucleus",
                                    fr="wireframe-toggle",
                                    cls="form-check-label small",
                                ),
                                cls="form-check mt-4",
                            ),
                            md=4,
                        ),
                    ),
                ),
                lg=7,
                cls="mb-4",
            ),
            Col(
                Div(
                    P(
                        "Standalone ThreeCanvas (no SimulationScene card)",
                        cls="small text-body-secondary mb-2",
                    ),
                    ThreeCanvas("prism-canvas", scene_config=_prism_spec(), height="360px"),
                ),
                lg=5,
                cls="mb-4",
            ),
        ),
        cls="pb-5",
    )


if __name__ == "__main__":
    serve(port=5014)
