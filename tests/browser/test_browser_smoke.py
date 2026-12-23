"""Playwright browser visual, layout, HTMX4, and accessibility smoke tests.

Skipped automatically when Playwright is not installed in the active environment.
Run explicitly with: pytest tests/browser/ -m browser
"""

from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

playwright_sync = pytest.importorskip("playwright.sync_api")

VIEWPORTS = {
    "phone": (375, 800),
    "small-tablet": (576, 900),
    "tablet": (768, 1024),
    "laptop": (1024, 900),
    "desktop": (1440, 900),
}

JS_LAYOUT_AUDIT = """() => {
  const vw = document.documentElement.clientWidth;
  const overflow = document.documentElement.scrollWidth > vw + 1;
  const seen = new Set();
  const dupIds = [];
  document.querySelectorAll('[id]').forEach((el) => {
    if (el.id && seen.has(el.id) && !dupIds.includes(el.id)) dupIds.push(el.id);
    if (el.id) seen.add(el.id);
  });
  return { overflow, scrollW: document.documentElement.scrollWidth, vw, dupIds };
}"""


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.browser
def test_mobile_and_htmx4_smoke_in_browser(tmp_path: Path) -> None:
    """Check representative components at the audit widths in both Bootstrap themes."""
    app_file = tmp_path / "smoke_app.py"
    app_file.write_text(
        """
from fasthtml.common import Button, Div, FastHTML, H2, P
from faststrap import (
    Chip,
    ChipGroup,
    DataTable,
    BottomNav,
    BottomNavItem,
    FloatingActionButton,
    MobileAppShell,
    MobileToolbar,
    SegmentedControl,
    Snackbar,
    StickyActionBar,
    add_bootstrap,
)

app = FastHTML(htmx4=True)
add_bootstrap(app, mode="auto", htmx4=True, htmx_compat=True)

@app.get("/")
def home():
    return MobileAppShell(
        Div(
            H2("Smoke Audit"),
            ChipGroup(Chip("All", selected=True), Chip("Active"), label="Filters"),
            SegmentedControl(Button("List"), Button("Grid"), active_index=0),
            DataTable(
                [{"name": "Alpha", "status": "ok"}, {"name": "Beta", "status": "warn"}],
                searchable=True,
                mobile_mode="cards",
            ),
            Snackbar("Ready", variant="info", placement="inline"),
            StickyActionBar(Button("Save", variant="primary")),
            FloatingActionButton(icon="plus", label="Create record"),
        ),
        mobile_toolbar=MobileToolbar("Smoke", variant="light", sticky=True),
        bottom_nav=BottomNav(
            BottomNavItem("Home", href="/", icon="house", active=True),
            BottomNavItem("Search", href="/search", icon="search"),
            label="Primary navigation",
        ),
    )
""",
        encoding="utf-8",
    )

    port = _free_port()
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "smoke_app:app",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=str(tmp_path),
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(40):
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            except OSError:
                time.sleep(0.25)

        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            for name, (width, height) in VIEWPORTS.items():
                for theme in ("light", "dark"):
                    ctx = browser.new_context(viewport={"width": width, "height": height})
                    page = ctx.new_page()
                    errors: list[str] = []
                    page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))
                    page.goto(base_url + "/", wait_until="load", timeout=15000)
                    page.locator("html").evaluate(
                        "(element, theme) => element.setAttribute('data-bs-theme', theme)", theme
                    )
                    audit = page.evaluate(JS_LAYOUT_AUDIT)
                    assert not audit[
                        "overflow"
                    ], f"{name}/{theme}: overflow {audit['scrollW']} > {audit['vw']}"
                    assert not audit["dupIds"], f"{name}/{theme}: duplicate IDs {audit['dupIds']}"
                    fab_z = page.locator(".faststrap-floating-action-button").evaluate(
                        "element => Number.parseInt(getComputedStyle(element).zIndex, 10)"
                    )
                    nav_z = page.locator(".fixed-bottom").evaluate(
                        "element => Number.parseInt(getComputedStyle(element).zIndex, 10)"
                    )
                    assert fab_z > nav_z, f"{name}/{theme}: FAB z-index {fab_z} <= nav {nav_z}"
                    assert not errors, f"{name}/{theme}: page errors {errors}"
                    ctx.close()
            browser.close()
    finally:
        proc.terminate()
