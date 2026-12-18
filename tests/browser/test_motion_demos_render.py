"""Responsive and JavaScript-disabled smoke coverage for all motion demos."""

from __future__ import annotations

import socket
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

playwright_sync = pytest.importorskip("playwright.sync_api")

REPO = Path(__file__).resolve().parents[2]
DEMOS = sorted((REPO / "examples/motion_demos").glob("[0-9][0-9]_*/app.py")) + [
    REPO / "examples/motion_demos/gallery.py"
]
VIEWPORTS = [(375, 800), (768, 1024), (1280, 800)]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.browser
@pytest.mark.parametrize("demo_file", DEMOS, ids=lambda path: path.parent.name)
def test_motion_demo_responsive_and_without_javascript(tmp_path: Path, demo_file: Path) -> None:
    app_module = tmp_path / "demo_app.py"
    app_module.write_text(
        textwrap.dedent(
            f"""
            from runpy import run_path
            app = run_path({str(demo_file)!r})["app"]
            """
        ),
        encoding="utf-8",
    )
    port = _free_port()
    env = dict(__import__("os").environ)
    env["PYTHONPATH"] = str(REPO / "src")
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "demo_app:app",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=tmp_path,
        env=env,
    )
    url = f"http://127.0.0.1:{port}/"
    try:
        for _ in range(60):
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            except OSError:
                time.sleep(0.2)
        else:
            pytest.fail(f"{demo_file.parent.name} server did not start")

        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(reduced_motion="reduce")
            page.route(
                "**/*",
                lambda route: (
                    route.abort()
                    if route.request.url.startswith(("https://", "http://"))
                    and "127.0.0.1" not in route.request.url
                    else route.continue_()
                ),
            )
            for width, height in VIEWPORTS:
                page.set_viewport_size({"width": width, "height": height})
                response = page.goto(url, wait_until="domcontentloaded", timeout=15000)
                assert (
                    response and response.status == 200
                ), f"{demo_file.parent.name}: HTTP response missing/failed"
                assert (
                    page.locator("body").inner_text().strip()
                ), f"{demo_file.parent.name}: empty rendered body"
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
                ), f"{demo_file.parent.name}: horizontal overflow at {width}px"
            no_js = browser.new_context(
                java_script_enabled=False, viewport={"width": 375, "height": 800}
            )
            no_js_page = no_js.new_page()
            response = no_js_page.goto(url, wait_until="domcontentloaded", timeout=15000)
            assert (
                response and response.status == 200
            ), f"{demo_file.parent.name}: no-JS route failed"
            assert (
                no_js_page.locator("body").inner_text().strip()
            ), f"{demo_file.parent.name}: no-JS body is empty"
            no_js.close()
            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)
