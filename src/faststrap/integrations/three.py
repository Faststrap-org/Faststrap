"""Optional Three.js 3D & simulation integration for Faststrap (experimental).

This integration is CDN-first and opt-in, following the same pattern as
``faststrap.integrations.chartjs`` and ``faststrap.integrations.gsap``.
Core Faststrap remains zero-JS-framework-dependency unless ``add_three(app)``
or ``three_assets()`` is explicitly enabled.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any, Literal

from fasthtml.common import H4, Canvas, Div, NotStr, P, Script, Span

from ..core._stability import experimental
from ..core.base import merge_classes
from ..utils.attrs import convert_attrs

THREE_VERSION = "0.170.0"
THREE_CDN_URL = f"https://cdn.jsdelivr.net/npm/three@{THREE_VERSION}/build/three.module.js"
THREE_ADDONS_CDN_URL = f"https://cdn.jsdelivr.net/npm/three@{THREE_VERSION}/examples/jsm/"

ThreeGeometry = Literal["box", "sphere", "cylinder", "plane", "torus", "cone"]
ThreeLightKind = Literal["ambient", "directional", "point"]

VALID_THREE_GEOMETRIES = {"box", "sphere", "cylinder", "plane", "torus", "cone"}
VALID_THREE_LIGHTS = {"ambient", "directional", "point"}

THREE_INIT_SCRIPT = """
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

(() => {
  const scenes = new Map();

  const createGeometry = (spec) => {
    const p = spec.params || {};
    switch (spec.geometry) {
      case "sphere":
        return new THREE.SphereGeometry(p.radius ?? 0.8, p.widthSegments ?? 32, p.heightSegments ?? 24);
      case "cylinder":
        return new THREE.CylinderGeometry(
          p.radiusTop ?? 0.5,
          p.radiusBottom ?? 0.5,
          p.height ?? 1.4,
          p.radialSegments ?? 24
        );
      case "plane":
        return new THREE.PlaneGeometry(p.width ?? 6, p.height ?? 6);
      case "torus":
        return new THREE.TorusGeometry(p.radius ?? 0.8, p.tube ?? 0.25, p.radialSegments ?? 16, p.tubularSegments ?? 48);
      case "cone":
        return new THREE.ConeGeometry(p.radius ?? 0.6, p.height ?? 1.4, p.radialSegments ?? 24);
      case "box":
      default:
        return new THREE.BoxGeometry(p.width ?? 1, p.height ?? 1, p.depth ?? 1);
    }
  };

  const applyVec3 = (target, values, fallback) => {
    const v = Array.isArray(values) && values.length === 3 ? values : fallback;
    target.set(Number(v[0]) || 0, Number(v[1]) || 0, Number(v[2]) || 0);
  };

  const setNestedProp = (entry, path, rawValue) => {
    const [objId, ...rest] = String(path || "").split(".");
    const mesh = entry.objects.get(objId);
    if (!mesh || rest.length === 0) return;

    const val = Number.isFinite(Number(rawValue)) && rawValue !== "" ? Number(rawValue) : rawValue;
    const key = rest.join(".");
    if (key === "position.x") mesh.position.x = Number(val);
    else if (key === "position.y") mesh.position.y = Number(val);
    else if (key === "position.z") mesh.position.z = Number(val);
    else if (key === "rotation.x") mesh.rotation.x = Number(val);
    else if (key === "rotation.y") mesh.rotation.y = Number(val);
    else if (key === "rotation.z") mesh.rotation.z = Number(val);
    else if (key === "scale.x") mesh.scale.x = Number(val);
    else if (key === "scale.y") mesh.scale.y = Number(val);
    else if (key === "scale.z") mesh.scale.z = Number(val);
    else if (key === "scale") mesh.scale.setScalar(Number(val));
    else if (key === "color" && mesh.material?.color) mesh.material.color.set(String(val));
    else if (key === "wireframe" && mesh.material) mesh.material.wireframe = Boolean(val);
    else if (key === "animation.speed" && mesh.userData.animation) {
      mesh.userData.animation.speed = Number(val);
    }
  };

  const disposeEntry = (entry) => {
    if (!entry) return;
    if (entry.rafId) cancelAnimationFrame(entry.rafId);
    entry.resizeObserver?.disconnect();
    entry.controls?.dispose();
    entry.renderer?.dispose();
  };

  const dispose = (sceneId, expectedEntry = null) => {
    const current = scenes.get(sceneId);
    if (expectedEntry) {
      disposeEntry(expectedEntry);
      if (current === expectedEntry) scenes.delete(sceneId);
      return;
    }
    if (!current) return;
    disposeEntry(current);
    scenes.delete(sceneId);
  };

  const mount = (sceneId) => {
    const wrapper = document.querySelector(`[data-fs-three-id="${CSS.escape(sceneId)}"]`);
    const canvas = document.getElementById(sceneId);
    const configEl = document.getElementById(`${sceneId}-config`);
    if (!wrapper || !canvas) return;
    if (canvas.dataset.fsThreeInit === "true" && scenes.has(sceneId)) return;
    if (scenes.has(sceneId)) dispose(sceneId);

    let config = {};
    const rawConfig = wrapper.dataset.fsThreeConfig || (configEl ? configEl.textContent : "");
    if (rawConfig) {
      try {
        config = JSON.parse(rawConfig);
      } catch (_err) {
        config = {};
      }
    }

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas,
        antialias: config.antialias !== false,
        alpha: !config.background,
      });
    } catch (_err) {
      const fallback = wrapper.querySelector("[data-fs-three-fallback]");
      if (fallback) fallback.classList.remove("d-none");
      canvas.classList.add("d-none");
      return;
    }

    canvas.dataset.fsThreeInit = "true";
    const scene = new THREE.Scene();
    if (config.background) {
      scene.background = new THREE.Color(config.background);
    }

    const width = wrapper.clientWidth || 640;
    const height = wrapper.clientHeight || 420;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);

    const camSpec = config.camera || {};
    const camera = new THREE.PerspectiveCamera(
      Number(camSpec.fov ?? 50),
      width / Math.max(height, 1),
      0.1,
      1000
    );
    applyVec3(camera.position, camSpec.position, [0, 2, 6]);
    const target = camSpec.target || [0, 0, 0];
    camera.lookAt(Number(target[0]) || 0, Number(target[1]) || 0, Number(target[2]) || 0);

    let controls = null;
    if (config.orbit_controls !== false) {
      controls = new OrbitControls(camera, canvas);
      controls.enableDamping = true;
      controls.target.set(Number(target[0]) || 0, Number(target[1]) || 0, Number(target[2]) || 0);
    }

    const lights = Array.isArray(config.lights) && config.lights.length > 0
      ? config.lights
      : [
          { kind: "ambient", color: "#ffffff", intensity: 0.7 },
          { kind: "directional", color: "#ffffff", intensity: 1.2, position: [5, 8, 5] },
        ];
    for (const lightSpec of lights) {
      const color = lightSpec.color || "#ffffff";
      const intensity = Number(lightSpec.intensity ?? 1.0);
      let light;
      if (lightSpec.kind === "ambient") {
        light = new THREE.AmbientLight(color, intensity);
      } else if (lightSpec.kind === "point") {
        light = new THREE.PointLight(color, intensity);
        applyVec3(light.position, lightSpec.position, [0, 4, 0]);
      } else {
        light = new THREE.DirectionalLight(color, intensity);
        applyVec3(light.position, lightSpec.position, [5, 8, 5]);
      }
      scene.add(light);
    }

    if (config.grid) scene.add(new THREE.GridHelper(10, 10));
    if (config.axes) scene.add(new THREE.AxesHelper(2));

    const objects = new Map();
    for (const objSpec of config.objects || []) {
      const geometry = createGeometry(objSpec);
      const material = new THREE.MeshStandardMaterial({
        color: objSpec.color || "#0d6efd",
        wireframe: Boolean(objSpec.wireframe),
        metalness: Number(objSpec.metalness ?? 0.1),
        roughness: Number(objSpec.roughness ?? 0.6),
      });
      const mesh = new THREE.Mesh(geometry, material);
      applyVec3(mesh.position, objSpec.position, [0, 0, 0]);
      applyVec3(mesh.rotation, objSpec.rotation, [0, 0, 0]);
      applyVec3(mesh.scale, objSpec.scale, [1, 1, 1]);
      if (objSpec.animation) {
        mesh.userData.animation = { ...objSpec.animation };
        mesh.userData.basePosition = mesh.position.clone();
      }
      if (objSpec.id) objects.set(objSpec.id, mesh);
      scene.add(mesh);
    }

    const resizeObserver = typeof ResizeObserver !== "undefined"
      ? new ResizeObserver(() => {
          const w = wrapper.clientWidth || 640;
          const h = wrapper.clientHeight || 420;
          camera.aspect = w / Math.max(h, 1);
          camera.updateProjectionMatrix();
          renderer.setSize(w, h, false);
        })
      : null;
    resizeObserver?.observe(wrapper);

    const entry = { scene, camera, renderer, controls, objects, resizeObserver, rafId: 0 };
    scenes.set(sceneId, entry);

    const clock = new THREE.Clock();
    const animate = () => {
      if (!document.body.contains(canvas) || scenes.get(sceneId) !== entry) {
        dispose(sceneId, entry);
        return;
      }
      const delta = clock.getDelta();
      const elapsed = clock.elapsedTime;
      for (const mesh of objects.values()) {
        const anim = mesh.userData.animation;
        if (!anim) continue;
        const speed = Number(anim.speed ?? 1.0);
        if (anim.type === "rotate_y") mesh.rotation.y += delta * speed;
        else if (anim.type === "rotate_x") mesh.rotation.x += delta * speed;
        else if (anim.type === "oscillate_y") {
          const base = mesh.userData.basePosition;
          const amp = Number(anim.amplitude ?? 0.4);
          mesh.position.y = base.y + Math.sin(elapsed * speed) * amp;
        }
      }
      controls?.update();
      renderer.render(scene, camera);
      entry.rafId = requestAnimationFrame(animate);
    };
    entry.rafId = requestAnimationFrame(animate);
  };

  const initAll = (scope = document) => {
    const root = scope && scope.querySelectorAll ? scope : document;
    root.querySelectorAll("[data-fs-three-id]").forEach((el) => {
      const sceneId = el.getAttribute("data-fs-three-id");
      if (sceneId) mount(sceneId);
    });
  };

  document.addEventListener("input", (event) => {
    const target = event.target;
    if (!(target instanceof HTMLElement)) return;
    const sceneId = target.dataset.fsThreeTarget;
    const paramPath = target.dataset.fsThreeParam;
    if (!sceneId || !paramPath) return;
    const entry = scenes.get(sceneId);
    if (!entry) return;
    const val = target instanceof HTMLInputElement && target.type === "checkbox"
      ? target.checked
      : target.value;
    setNestedProp(entry, paramPath, val);
  });

  window.FaststrapThree = {
    mount,
    dispose,
    update(sceneId, patch) {
      const entry = scenes.get(sceneId);
      if (!entry || !patch || typeof patch !== "object") return;
      for (const [path, value] of Object.entries(patch)) {
        setNestedProp(entry, path, value);
      }
    },
    init: initAll,
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initAll(document));
  } else {
    initAll(document);
  }

  if (window.FaststrapHtmx) {
    window.FaststrapHtmx.onSwap((_event, elt) => {
      requestAnimationFrame(() => initAll(elt || document));
    });
  } else {
    document.addEventListener("htmx:afterSwap", (event) => {
      requestAnimationFrame(() => initAll(event.target || document));
    });
  }
})();
"""


def three_assets(
    *,
    version: str = THREE_VERSION,
    cdn_url: str | None = None,
    addons_url: str | None = None,
    include_init: bool = True,
) -> tuple[Any, ...]:
    """Return importmap and module script tags required by Three.js."""
    core_url = cdn_url or f"https://cdn.jsdelivr.net/npm/three@{version}/build/three.module.js"
    addons = addons_url or f"https://cdn.jsdelivr.net/npm/three@{version}/examples/jsm/"
    importmap = json.dumps(
        {"imports": {"three": core_url, "three/addons/": addons}},
        separators=(",", ":"),
    )
    assets: list[Any] = [Script(NotStr(importmap), type="importmap")]
    if include_init:
        assets.append(Script(NotStr(THREE_INIT_SCRIPT), type="module"))
    return tuple(assets)


def add_three(
    app: Any,
    *,
    version: str = THREE_VERSION,
    cdn_url: str | None = None,
    addons_url: str | None = None,
    include_init: bool = True,
) -> None:
    """Attach Three.js ESM importmap and runtime bootstrap to a FastHTML app once."""
    if getattr(app, "_faststrap_three_loaded", False):
        return
    app.hdrs.extend(
        three_assets(
            version=version,
            cdn_url=cdn_url,
            addons_url=addons_url,
            include_init=include_init,
        )
    )
    app._faststrap_three_loaded = True


@experimental
def SceneCamera(
    *,
    position: tuple[float, float, float] = (0.0, 2.0, 6.0),
    target: tuple[float, float, float] = (0.0, 0.0, 0.0),
    fov: float = 50.0,
) -> dict[str, Any]:
    """Create a declarative camera configuration for ``ThreeCanvas``."""
    return {"position": list(position), "target": list(target), "fov": fov}


@experimental
def SceneLight(
    kind: ThreeLightKind = "directional",
    *,
    color: str = "#ffffff",
    intensity: float = 1.0,
    position: tuple[float, float, float] = (5.0, 8.0, 5.0),
) -> dict[str, Any]:
    """Create a declarative light configuration for ``ThreeCanvas``."""
    if kind not in VALID_THREE_LIGHTS:
        raise ValueError(f"Unknown light kind {kind!r}")
    return {
        "kind": kind,
        "color": color,
        "intensity": intensity,
        "position": list(position),
    }


@experimental
def SceneObject(
    object_id: str,
    *,
    geometry: ThreeGeometry = "box",
    params: dict[str, Any] | None = None,
    position: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    color: str = "#0d6efd",
    wireframe: bool = False,
    metalness: float = 0.1,
    roughness: float = 0.6,
    animation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a declarative 3D mesh specification for ``ThreeCanvas``."""
    if geometry not in VALID_THREE_GEOMETRIES:
        raise ValueError(f"Unknown geometry {geometry!r}")
    return {
        "id": object_id,
        "geometry": geometry,
        "params": params or {},
        "position": list(position),
        "rotation": list(rotation),
        "scale": list(scale),
        "color": color,
        "wireframe": wireframe,
        "metalness": metalness,
        "roughness": roughness,
        "animation": animation,
    }


@experimental
def SimulationSpec(
    objects: Sequence[dict[str, Any]] = (),
    *,
    camera: dict[str, Any] | None = None,
    lights: Sequence[dict[str, Any]] = (),
    background: str | None = None,
    grid: bool = False,
    axes: bool = False,
) -> dict[str, Any]:
    """Assemble a JSON-serializable 3D simulation scene specification."""
    return {
        "objects": list(objects),
        "camera": camera or SceneCamera(),
        "lights": list(lights),
        "background": background,
        "grid": grid,
        "axes": axes,
    }


@experimental
def ThreeCanvas(
    scene_id: str,
    *,
    scene_config: dict[str, Any] | None = None,
    height: str = "420px",
    width: str = "100%",
    background: str | None = None,
    orbit_controls: bool = True,
    antialias: bool = True,
    fallback_text: str = "WebGL is required to view this 3D scene.",
    **kwargs: Any,
) -> Div:
    """Render an experimental Three.js WebGL canvas with declarative JSON scene config."""
    config = dict(scene_config or {})
    if background is not None:
        config["background"] = background
    config["orbit_controls"] = orbit_controls
    config["antialias"] = antialias
    config_json = json.dumps(config, separators=(",", ":"))

    user_cls = kwargs.pop("cls", "")
    user_style = kwargs.pop("style", "")
    wrapper_style = f"width: {width}; height: {height};"
    if user_style:
        wrapper_style = f"{wrapper_style} {user_style}"

    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-three-canvas position-relative overflow-hidden rounded border bg-body-tertiary",
            user_cls,
        ),
        "style": wrapper_style,
        "role": "region",
        "aria_label": kwargs.pop("aria_label", f"3D scene {scene_id}"),
        "data_fs_three": "true",
        "data_fs_three_id": scene_id,
        "data_fs_three_config": config_json,
    }
    attrs.update(convert_attrs(kwargs))

    return Div(
        Canvas(id=scene_id, cls="w-100 h-100 d-block"),
        Div(
            fallback_text,
            cls="d-none p-4 text-center text-body-secondary small",
            data_fs_three_fallback="true",
        ),
        **attrs,
    )


@experimental
def SimulationScene(
    scene_id: str,
    *,
    title: str | None = None,
    description: str | None = None,
    scene_config: dict[str, Any] | None = None,
    controls: Any | None = None,
    telemetry: Any | None = None,
    height: str = "420px",
    orbit_controls: bool = True,
    **kwargs: Any,
) -> Div:
    """Render a card-framed interactive 3D simulation scene with controls and telemetry."""
    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-simulation-scene card", user_cls),
        "data_fs_simulation_scene": scene_id,
    }
    attrs.update(convert_attrs(kwargs))

    sections: list[Any] = []
    if title or description:
        header_parts: list[Any] = []
        if title:
            header_parts.append(
                Div(
                    H4(title, cls="h6 mb-0"),
                    Span("3D Simulation", cls="badge text-bg-secondary"),
                    cls="d-flex align-items-center justify-content-between gap-2",
                )
            )
        if description:
            header_parts.append(P(description, cls="small text-body-secondary mb-0 mt-1"))
        sections.append(Div(*header_parts, cls="card-header py-2 px-3"))

    body_parts: list[Any] = [
        ThreeCanvas(
            scene_id,
            scene_config=scene_config,
            height=height,
            orbit_controls=orbit_controls,
        )
    ]
    if telemetry is not None:
        body_parts.append(Div(telemetry, cls="faststrap-simulation-telemetry mt-3"))
    if controls is not None:
        body_parts.append(Div(controls, cls="faststrap-simulation-controls mt-3"))

    sections.append(Div(*body_parts, cls="card-body"))
    return Div(*sections, **attrs)
