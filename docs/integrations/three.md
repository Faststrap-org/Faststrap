# Three.js 3D & Simulation Integration (`@experimental`)

Opt-in, CDN-first ES-module integration in `faststrap.integrations.three` (zero Python dependencies).

```python
from fasthtml.common import FastHTML, Input
from faststrap import add_bootstrap
from faststrap.integrations import SceneCamera, SceneObject, SimulationScene, SimulationSpec, add_three

app = FastHTML()
add_bootstrap(app, mode="dark")
add_three(app)  # Injects Three.js importmap + FaststrapThree module once

spec = SimulationSpec(
    objects=[SceneObject("planet", geometry="sphere", color="#38bdf8", animation={"type": "rotate_y", "speed": 1.0})],
    camera=SceneCamera(position=(0, 2, 5)),
    grid=True,
)
```

Use `ThreeCanvas(scene_id, scene_config=spec)` for a standalone WebGL canvas or `SimulationScene(...)` for a card with controls and telemetry. Range/color/checkbox inputs with `data_fs_three_target` and `data_fs_three_param` update 3D object properties live without page reloads.
