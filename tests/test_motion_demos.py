"""Smoke tests verifying all 14 Faststrap Motion demonstration apps."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from starlette.testclient import TestClient

DEMO_ROOT = Path(__file__).resolve().parent.parent / "examples" / "motion_demos"
DEMO_DIRS = sorted(p for p in DEMO_ROOT.iterdir() if p.is_dir() and (p / "app.py").exists())


def _load_demo_app(demo_dir: Path):
    spec = importlib.util.spec_from_file_location(
        f"motion_demo_{demo_dir.name}", demo_dir / "app.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.app


@pytest.mark.parametrize("demo_dir", DEMO_DIRS, ids=[d.name for d in DEMO_DIRS])
def test_motion_demo_renders_cleanly(demo_dir: Path) -> None:
    app = _load_demo_app(demo_dir)
    client = TestClient(app)
    res = client.get("/")
    assert res.status_code == 200
    assert "faststrap-gsap.js" in res.text
    assert "data-fs-gsap" in res.text


def test_motion_demo_htmx_routes() -> None:
    assert len(DEMO_DIRS) == 14
    for demo_dir in DEMO_DIRS:
        assert (demo_dir / "styles.css").is_file(), f"Missing styles.css in {demo_dir.name}"
        assert (demo_dir / "README.md").is_file(), f"Missing README.md in {demo_dir.name}"

    gallery_spec = importlib.util.spec_from_file_location(
        "motion_gallery", DEMO_ROOT / "gallery.py"
    )
    assert gallery_spec is not None and gallery_spec.loader is not None
    gallery_mod = importlib.util.module_from_spec(gallery_spec)
    gallery_spec.loader.exec_module(gallery_mod)
    gallery = TestClient(gallery_mod.app).get("/")
    assert gallery.status_code == 200
    assert "FLAGSHIP / 01" in gallery.text
    assert "python examples/motion_demos/13_timeline_showcase/app.py" in gallery.text

    c01 = TestClient(_load_demo_app(DEMO_ROOT / "01_saas_landing"))
    assert "eu-central-1" in c01.get("/workspace?region=eu-central-1").text

    c04 = TestClient(_load_demo_app(DEMO_ROOT / "04_ecommerce"))
    assert c04.post("/cart/add").status_code == 200

    c06 = TestClient(_load_demo_app(DEMO_ROOT / "06_dashboard"))
    assert "faststrap-modern-toast" in c06.get("/metrics").text
    assert "Queue shard rebalance" in c06.get("/events?kind=warning").text
    assert "Worker memory threshold" in c06.get("/events?q=memory").text
    assert "No events match" in c06.get("/events?q=not-found").text

    c13 = TestClient(_load_demo_app(DEMO_ROOT / "13_timeline_showcase"))
    lab = c13.get("/")
    assert lab.status_code == 200
    assert "story-tl" in lab.text
    assert "data-fs-gsap" in lab.text
    assert "Synchronized Timeline Lane" in lab.text
    assert 'aria-label="Scrub timeline progress"' in lab.text
    assert "Copy source" in lab.text
    configured = c13.get("/scene?duration=1.1&ease=power3.out")
    assert configured.status_code == 200
    assert "power3.out" in configured.text
    assert "1.1" in configured.text

    c11 = TestClient(_load_demo_app(DEMO_ROOT / "11_pricing"))
    assert "$24" in c11.get("/tiers?billing=annual").text

    c12 = TestClient(_load_demo_app(DEMO_ROOT / "12_htmx_content"))
    assert 'hx-swap-oob="true"' in c12.get("/replace").text
    assert "Appended Item" in c12.get("/append").text

    c14 = TestClient(_load_demo_app(DEMO_ROOT / "14_motion_playground"))
    assert 'data-fs-gsap="pop"' in c14.get("/preview?preset=pop&duration=0.3").text
