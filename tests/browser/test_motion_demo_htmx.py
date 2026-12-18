"""DEMO-12 lifecycle integration against the real HTMX 2 and 4 browser runtimes."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

try:
    from playwright import sync_api as playwright_sync
except ImportError as err:
    if os.environ.get("FASTSTRAP_REQUIRE_BROWSER") == "1":
        raise RuntimeError("Playwright is required for browser tests in CI") from err
    pytest.skip("Playwright is not installed", allow_module_level=True)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.browser
@pytest.mark.parametrize("htmx", ["2", "4"])
@pytest.mark.parametrize("viewport", [(375, 800), (768, 1024), (1280, 800)])
def test_demo12_lifecycle_and_responsive_baseline(
    tmp_path: Path, htmx: str, viewport: tuple[int, int]
) -> None:
    htmx_dist = os.environ.get(f"FASTSTRAP_HTMX{htmx}_DIST")
    gsap_dist = os.environ.get("FASTSTRAP_GSAP_DIST")
    morphdom_dist = os.environ.get("FASTSTRAP_MORPHDOM_DIST")
    if not htmx_dist or not gsap_dist or (htmx == "2" and not morphdom_dist):
        if os.environ.get("FASTSTRAP_REQUIRE_BROWSER") == "1":
            pytest.fail("CI must set HTMX, GSAP, and morphdom distribution paths")
        pytest.skip("Set FASTSTRAP_HTMX2_DIST, FASTSTRAP_HTMX4_DIST, and FASTSTRAP_GSAP_DIST")

    repo = Path(__file__).resolve().parents[2]
    app_file = tmp_path / "demo12_app.py"
    app_file.write_text(
        textwrap.dedent(
            f"""
    import sys
    sys.path.insert(0, {str(repo / 'src')!r})
    from fasthtml.common import Button, Div, FastHTML, Script
    from faststrap import Card, Gsap, add_bootstrap, add_gsap
    app = FastHTML(htmx4={htmx == '4'!r})
    add_bootstrap(app, htmx4={htmx == '4'!r}, htmx_compat={htmx == '4'!r})
    add_gsap(app)
    if {htmx == '2'!r}:
        app.hdrs.extend((
            Script(src="https://cdn.jsdelivr.net/npm/morphdom@2.7.4/dist/morphdom-umd.min.js"),
            Script(src="https://cdn.jsdelivr.net/npm/htmx.org@2.0.7/dist/ext/morphdom-swap.js"),
        ))
    count = 0
    @app.get("/")
    def home():
        morph_ext = {{"hx_ext": "morphdom-swap"}} if {htmx == '2'!r} else {{}}
        return Div(
            Button("Replace", hx_get="/replace", hx_target="#replace-box", hx_swap="outerHTML"),
            Button("Append", hx_get="/append", hx_target="#append-list", hx_swap="beforeend"),
            Button("Morph", hx_get="/morph", hx_target="#morph-box", hx_swap={('innerMorph' if htmx == '4' else 'morphdom')!r}, **morph_ext),
            Button("Navigate", hx_get="/page2", hx_target="#page-content", hx_swap="innerHTML", hx_push_url="true"),
            Div("Persistent header motion", id="retained-motion", **Gsap.fade_attrs()),
            Div("Initial page", id="page-content"),
            Card("Before", id="replace-box", **Gsap.fade_up_attrs()),
            Div(Card("Item 0", **Gsap.pop_attrs()), id="append-list"),
            Div("Keep me", id="morph-box"),
            Div("Initial status", id="oob-status"),
        )
    @app.get("/replace")
    def replace():
        return (Card("After", id="replace-box", **Gsap.pop_attrs()),
                Div("Updated status", id="oob-status", hx_swap_oob="true", **Gsap.fade_attrs()))
    @app.get("/append")
    def append():
        global count
        count += 1
        return Card(f"Added {{count}}", **Gsap.slide_left_attrs())
    @app.get("/morph")
    def morph():
        if {htmx == '4'!r}:
            return Div("Morphed in", id="morph-new", **Gsap.pop_attrs())
        return Div("Keep me", Div("Morphed in", id="morph-new", **Gsap.pop_attrs()), id="morph-box")
    @app.get("/page2")
    def page2():
        return Div("Second page", id="page-content")
    """
        ),
        encoding="utf-8",
    )
    port = _free_port()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(repo / "src")
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "demo12_app:app",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=tmp_path,
        env=env,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            except OSError:
                time.sleep(0.2)

        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(
                viewport={"width": viewport[0], "height": viewport[1]}, reduced_motion="reduce"
            )
            page.set_default_timeout(7000)
            page_errors: list[str] = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))

            def localize(route):
                url = route.request.url
                if "morphdom@" in url:
                    route.fulfill(path=str(Path(morphdom_dist) / "dist/morphdom-umd.min.js"))
                elif "morphdom-swap.js" in url:
                    route.fulfill(path=str(Path(htmx_dist) / "ext/morphdom-swap.js"))
                elif "htmx.org@" in url:
                    route.fulfill(path=str(Path(htmx_dist) / "htmx.min.js"))
                elif "gsap@" in url and url.endswith("gsap.min.js"):
                    route.fulfill(path=str(Path(gsap_dist) / "gsap.min.js"))
                elif "gsap@" in url and url.endswith("Flip.min.js"):
                    route.fulfill(path=str(Path(gsap_dist) / "Flip.min.js"))
                elif (
                    "fasthtml-js" in url
                    or "surreal" in url
                    or "css-scope-inline" in url
                    or "htmx-2-compat" in url
                ):
                    route.abort()
                else:
                    route.continue_()

            page.route("**/*", localize)
            page.goto(base, wait_until="load")
            page.wait_for_function("window.htmx && window.FaststrapGsap")
            page.get_by_role("button", name="Replace").click()
            page.get_by_text("After").wait_for()
            page.wait_for_function(
                "document.querySelector('#replace-box')?.hasAttribute('data-fs-gsap-init')"
            )
            mounted_count = page.locator("[data-fs-gsap-init]").count()
            page.get_by_text("Updated status").wait_for()
            page.get_by_role("button", name="Replace").click()
            page.wait_for_function(
                "document.querySelector('#replace-box')?.hasAttribute('data-fs-gsap-init')"
            )
            assert page.locator("[data-fs-gsap-init]").count() == mounted_count
            assert page.locator("#replace-box").count() == 1
            page.locator("button", has_text="Append").click()
            page.get_by_text("Added 1").wait_for()
            page.wait_for_function(
                "document.querySelector('#append-list [data-fs-gsap]')?.hasAttribute('data-fs-gsap-init')"
            )
            with page.expect_response("**/morph") as morph_response:
                page.get_by_role("button", name="Morph").click()
            assert morph_response.value.status == 200
            page.get_by_text("Morphed in").wait_for()
            page.wait_for_function(
                "document.querySelector('#morph-new')?.hasAttribute('data-fs-gsap-init')"
            )
            page.evaluate(
                """() => {
              window.__retainedMountsAfterSnapshot = 0;
              document.querySelector('#retained-motion').addEventListener('fs:gsap:mount', () => {
                window.__retainedMountsAfterSnapshot++;
              });
            }"""
            )
            page.get_by_role("button", name="Navigate").click()
            page.get_by_text("Second page").wait_for()
            page.wait_for_url("**/page2")
            assert page.locator("#retained-motion").get_attribute("data-fs-gsap-init") == "true"
            assert page.evaluate("window.__retainedMountsAfterSnapshot") == 0
            page.go_back()
            page.wait_for_function(
                "location.pathname === '/' && !document.body.innerText.includes('Second page')"
            )
            restored_text = page.locator("body").inner_text()
            assert (
                ("Morphed in" in restored_text) if htmx == "2" else ("Before" in restored_text)
            ), (f"history back did not restore the prior view: {page.url}: " f"{restored_text}")
            page.wait_for_function(
                "document.querySelector('#replace-box')?.hasAttribute('data-fs-gsap-init')"
            )
            page.go_forward()
            page.get_by_text("Second page").wait_for()
            assert not page_errors, f"browser JavaScript errors: {page_errors}"
            assert page.evaluate(
                "document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"
            )
            browser.close()
    finally:
        proc.terminate()
        proc.wait(timeout=10)
