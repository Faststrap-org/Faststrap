"""Tests for the experimental Three.js / simulation integration."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from fasthtml.common import Div, Input, to_xml

from faststrap.integrations import (
    THREE_VERSION,
    SceneCamera,
    SceneLight,
    SceneObject,
    SimulationScene,
    SimulationSpec,
    ThreeCanvas,
    add_three,
    three_assets,
)


def test_three_assets_and_add_three_idempotent() -> None:
    assets = three_assets()
    html = "".join(to_xml(tag) for tag in assets)
    assert f"three@{THREE_VERSION}" in html
    assert 'type="importmap"' in html
    assert 'type="module"' in html
    assert "FaststrapThree" in html

    app = SimpleNamespace(hdrs=[])
    add_three(app)
    first_len = len(app.hdrs)
    add_three(app)
    assert first_len == 2
    assert len(app.hdrs) == first_len


def test_simulation_spec_builders_and_validation() -> None:
    spec = SimulationSpec(
        objects=[
            SceneObject(
                "pendulum-bob",
                geometry="sphere",
                params={"radius": 0.4},
                position=(0.0, 1.5, 0.0),
                color="#dc3545",
                animation={"type": "oscillate_y", "speed": 2.0, "amplitude": 0.5},
            )
        ],
        camera=SceneCamera(position=(0.0, 2.0, 7.0), target=(0.0, 1.0, 0.0), fov=45.0),
        lights=[
            SceneLight("ambient", intensity=0.6),
            SceneLight("directional", intensity=1.4, position=(4.0, 8.0, 4.0)),
        ],
        background="#0f172a",
        grid=True,
        axes=True,
    )
    assert spec["objects"][0]["id"] == "pendulum-bob"
    assert spec["camera"]["fov"] == 45.0
    assert len(spec["lights"]) == 2
    assert spec["grid"] is True

    with pytest.raises(ValueError, match="Unknown geometry"):
        SceneObject("bad", geometry="pyramid")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Unknown light kind"):
        SceneLight("spotlight")  # type: ignore[arg-type]


def test_three_canvas_and_simulation_scene_render() -> None:
    spec = SimulationSpec(
        objects=[SceneObject("cube", geometry="box", color="#0d6efd")],
        grid=True,
    )
    canvas = ThreeCanvas("demo-scene", scene_config=spec, height="360px", cls="shadow-sm")
    canvas_html = to_xml(canvas)
    assert 'id="demo-scene"' in canvas_html
    assert 'data-fs-three-id="demo-scene"' in canvas_html
    assert "height: 360px;" in canvas_html
    assert "WebGL is required" in canvas_html

    # Verify JSON config payload is valid JSON on data-fs-three-config
    import html as html_lib
    import re

    match = re.search(
        r"""data-fs-three-config=(["'])(.*?)\1""",
        canvas_html,
    )
    assert match is not None
    parsed = json.loads(html_lib.unescape(match.group(2)))
    assert parsed["objects"][0]["id"] == "cube"
    assert parsed["grid"] is True

    scene = SimulationScene(
        "lab-pendulum",
        title="Simple Pendulum",
        description="Adjust length and gravity to observe period changes.",
        scene_config=spec,
        telemetry=Div("Period: 2.01 s", cls="small text-body-secondary"),
        controls=Input(
            type="range",
            min="0.2",
            max="3.0",
            step="0.1",
            value="1.0",
            data_fs_three_target="lab-pendulum",
            data_fs_three_param="cube.scale",
        ),
    )
    scene_html = to_xml(scene)
    assert "Simple Pendulum" in scene_html
    assert "3D Simulation" in scene_html
    assert "Period: 2.01 s" in scene_html
    assert 'data-fs-three-target="lab-pendulum"' in scene_html
    assert 'data-fs-three-param="cube.scale"' in scene_html
    assert getattr(ThreeCanvas, "__faststrap_stability__", None) == "experimental"
    assert getattr(SimulationScene, "__faststrap_stability__", None) == "experimental"
