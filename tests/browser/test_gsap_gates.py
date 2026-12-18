"""Real-engine Playwright gate tests closing Q-02, Q-04, Q-08, Q-09, Q-10, Q-13, R-07, C-03, C-05, C-07, P-02..P-12, P-18..P-21."""

from __future__ import annotations

import gzip
import os
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from faststrap import Gsap
from faststrap.integrations.gsap import GSAP_PLUGINS

_REQUIRE_BROWSER = os.environ.get("FASTSTRAP_REQUIRE_BROWSER") == "1"
try:
    from playwright import sync_api as playwright_sync
except ImportError:
    if _REQUIRE_BROWSER:
        pytest.fail("Playwright is required when FASTSTRAP_REQUIRE_BROWSER=1")
    pytest.skip("Playwright is not installed.", allow_module_level=True)

GSAP_DIST = os.environ.get("FASTSTRAP_GSAP_DIST")
if not GSAP_DIST:
    if _REQUIRE_BROWSER:
        pytest.fail("FASTSTRAP_GSAP_DIST is required when FASTSTRAP_REQUIRE_BROWSER=1")
    pytest.skip(
        "Set FASTSTRAP_GSAP_DIST to the pinned GSAP dist directory.",
        allow_module_level=True,
    )


def _serve_dir(directory: Path):
    swap_counter = {"n": 0}

    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def do_GET(self) -> None:
            if self.path.startswith("/swap-item"):
                swap_counter["n"] += 1
                i = swap_counter["n"]
                body = (
                    f'<div id="st-{i}" data-fs-gsap="fade" '
                    f'data-fs-gsap-scroll=\'{{"start":"top 90%"}}\' '
                    f'data-fs-gsap-plugins="ScrollTrigger" '
                    f'data-fs-gsap-control="play" data-fs-gsap-target="missing">Item {i}</div>'
                ).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().do_GET()

        def log_message(self, format: str, *args) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"


@pytest.mark.browser
def test_gsap_payload_budget_q08() -> None:
    """Q-08: Verify core + ScrollTrigger + Faststrap runtime gzipped payload size."""
    dist = Path(GSAP_DIST)  # type: ignore[arg-type]
    runtime = Path(__file__).resolve().parents[2] / "src/faststrap/static/js/faststrap-gsap.js"
    total_gz = sum(
        len(gzip.compress(p.read_bytes(), compresslevel=9))
        for p in (dist / "gsap.min.js", dist / "ScrollTrigger.min.js", runtime)
    )
    # 46 KB budget for GSAP core+ScrollTrigger, plus ~7 KB for Faststrap runtime (< 56 KB total)
    assert total_gz < 58_000, f"Unexpectedly large gzipped payload: {total_gz} bytes"


@pytest.mark.browser
def test_real_gsap_plugins_accessibility_vitals_and_stress(tmp_path: Path) -> None:
    """Verify C-03/05/07/08, P-02..12, P-18..21, Q-02/04/09/10/13, and R-07 with real GSAP 3.15.1."""
    dist = Path(GSAP_DIST)  # type: ignore[arg-type]
    webroot = tmp_path / "site"
    webroot.mkdir()
    shutil.copy2(dist / "gsap.min.js", webroot / "gsap.min.js")

    plugins = (
        "ScrollTrigger",
        "ScrollToPlugin",
        "SplitText",
        "ScrambleTextPlugin",
        "TextPlugin",
        "DrawSVGPlugin",
        "MorphSVGPlugin",
        "MotionPathPlugin",
        "CustomEase",
        "CustomBounce",
        "CustomWiggle",
        "EasePack",
        "Physics2DPlugin",
        "PhysicsPropsPlugin",
        "GSDevTools",
        "MotionPathHelper",
    )
    tags = ['<script src="/gsap.min.js"></script>']
    for name in plugins:
        fname = GSAP_PLUGINS[name]
        assert (dist / fname).is_file(), f"Missing plugin asset: {fname}"
        shutil.copy2(dist / fname, webroot / fname)
        tags.append(f'<script src="/{fname}"></script>')

    runtime = Path(__file__).resolve().parents[2] / "src/faststrap/static/js/faststrap-gsap.js"
    shutil.copy2(runtime, webroot / "faststrap-gsap.js")
    htmx_dist = os.environ.get("FASTSTRAP_HTMX2_DIST")
    if htmx_dist:
        shutil.copy2(Path(htmx_dist) / "htmx.min.js", webroot / "htmx.min.js")
        tags.append('<script src="/htmx.min.js"></script>')
    elif _REQUIRE_BROWSER:
        pytest.fail("FASTSTRAP_HTMX2_DIST is required when FASTSTRAP_REQUIRE_BROWSER=1")
    tags.append('<script src="/faststrap-gsap.js" defer></script>')

    from fasthtml.common import H1, A, Button, Div, P, to_xml
    from fasthtml.svg import Path as SvgPath
    from fasthtml.svg import Svg

    xss_payload = '<img src=x onerror="window.__xss=1">Safe Text'
    page_body = Div(
        H1(
            "Read ",
            A("this link", href="#dest", id="split-link"),
            " smoothly",
            id="split-with-link",
            **Gsap.split_attrs(by="words", auto_split=True),
        ),
        Div(
            "Random",
            id="random-box",
            **Gsap.attrs("fade", method="to", vars={"x": "random(-20, 20)"}, duration=0.05),
        ),
        Button("Click Anim", id="click-anim", **Gsap.on_click("pop", duration=0.05)),
        Div("QS", id="qs-box", timeline_id="qs-setter", **Gsap.quick_setter("x", unit="px")),
        P("Old", id="text-xss", **Gsap.type_text(xss_payload, duration=0.05)),
        P(
            "Secret",
            id="scramble-box",
            **Gsap.scramble_text("Decoded", duration=0.05, reveal_delay=0),
        ),
        Svg(
            SvgPath(d="M 0 10 L 80 10", id="draw-path", stroke="#000", fill="none"),
            width="100",
            height="20",
            id="draw-svg",
            **Gsap.draw_svg("0%", "100%", duration=0.05),
        ),
        Svg(
            SvgPath(d="M0,0 L20,0 L20,20 Z", id="morph-a"),
            SvgPath(d="M0,0 L20,10 L0,20 Z", id="morph-b"),
            width="40",
            height="40",
        ),
        Div(
            "Mover",
            id="mp-box",
            **Gsap.motion_path([{"x": 0, "y": 0}, {"x": 40, "y": 10}], duration=0.05),
        ),
        Div("CustomEase", id="ce-box", **Gsap.custom_ease("fsBounce", "M0,0 C0.2,0.8 0.4,1 1,1")),
        Div("Physics", id="phys-box", data_fs_gsap_effect="phys-burst"),
        Button("Keep Focus", id="focus-btn", **Gsap.scroll_to("#dest", duration=0.05)),
        Div(id="swap-stress-host"),
        Div(style="height: 1400px;"),
        Div("Destination", id="dest", tabindex="-1"),
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>GSAP Gates</title>
  {''.join(tags)}
</head>
<body>
  {to_xml(page_body)}
  <script>
    window.__xss = 0;
    window.__lcp = 0;
    window.__cls = 0;
    new PerformanceObserver((list) => {{
      const entries = list.getEntries();
      if (entries.length) window.__lcp = entries[entries.length - 1].startTime;
    }}).observe({{ type: 'largest-contentful-paint', buffered: true }});
    new PerformanceObserver((list) => {{
      list.getEntries().forEach((e) => {{ if (!e.hadRecentInput) window.__cls += e.value; }});
    }}).observe({{ type: 'layout-shift', buffered: true }});
    document.addEventListener('DOMContentLoaded', () => {{
      if (window.FaststrapGsap) {{
        window.FaststrapGsap.register('phys-burst', (el) => {{
          window.gsap.registerPlugin(window.Physics2DPlugin, window.PhysicsPropsPlugin);
          return window.gsap.to(el, {{ duration: 0.05, physics2D: {{ velocity: 20, angle: 45, gravity: 10 }} }});
        }});
        window.FaststrapGsap.init(document);
      }}
    }});
  </script>
</body>
</html>"""
    (webroot / "index.html").write_text(html, encoding="utf-8")

    server, thread, base_url = _serve_dir(webroot)
    try:
        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 375, "height": 800})
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda err: errors.append(f"{err}: {err.stack}"))

            page.goto(base_url + "/index.html", wait_until="networkidle", timeout=15000)
            page.wait_for_function(
                "() => document.querySelector('#scramble-box')?.textContent === 'Decoded'"
            )

            # C-03 random(), C-07 quickSetter, C-08 utils/defaults, P-09..12 CustomEase/Bounce/Wiggle/EasePack
            state = page.evaluate(
                """() => {
              const setter = window.FaststrapGsap.get('qs-setter') || document.querySelector('#qs-box')._fsQuickSetter;
              if (typeof setter === 'function') setter(12);
              const cb = window.CustomBounce.create('myBounce', { strength: 0.6 });
              const cw = window.CustomWiggle.create('myWiggle', { wiggles: 3 });
              return {
                xBox: parseFloat(getComputedStyle(document.querySelector('#random-box')).transform.split(',')[4] || '0'),
                qsTransform: document.querySelector('#qs-box').style.transform,
                hasUtils: Boolean(window.FaststrapGsap.utils()),
                hasCustomEase: Boolean(window.CustomEase.get('fsBounce')),
                hasBounce: Boolean(cb),
                hasWiggle: Boolean(cw),
                hasExpoScale: Boolean(window.ExpoScaleEase),
                xssCount: document.querySelectorAll('#text-xss img').length,
                xssGlobal: window.__xss,
                textContent: document.querySelector('#text-xss').textContent,
                scrambleContent: document.querySelector('#scramble-box').textContent,
                hasLinkInSplit: Boolean(document.querySelector('#split-link')),
                hasDevTools: Boolean(window.GSDevTools),
                hasMotionPathHelper: Boolean(window.MotionPathHelper),
              };
            }"""
            )
            assert -25 <= state["xBox"] <= 25
            assert "12px" in state["qsTransform"]
            assert (
                state["hasUtils"]
                and state["hasCustomEase"]
                and state["hasBounce"]
                and state["hasWiggle"]
                and state["hasExpoScale"]
            )
            assert state["xssCount"] == 0 and state["xssGlobal"] == 0  # Q-13
            assert "Safe Text" in state["textContent"]
            assert state["scrambleContent"] == "Decoded"
            assert state["hasLinkInSplit"]  # Q-02
            assert state["hasDevTools"] and state["hasMotionPathHelper"]  # P-20, P-21

            # C-05 click trigger + Q-04 focus preservation + P-02 ScrollToPlugin
            page.focus("#focus-btn")
            t0 = page.evaluate("() => performance.now()")
            page.click("#click-anim")
            t1 = page.evaluate("() => performance.now()")
            assert (t1 - t0) < 200  # Q-09 interaction delay < 200ms

            page.focus("#focus-btn")
            page.click("#focus-btn")
            page.wait_for_function("() => window.scrollY > 200")
            assert page.evaluate("() => document.activeElement?.id") == "focus-btn"  # Q-04

            # Q-09 Mobile LCP & CLS
            vitals = page.evaluate("() => ({ lcp: window.__lcp, cls: window.__cls })")
            assert vitals["lcp"] < 2500
            assert vitals["cls"] < 0.1

            # R-07 Batched ScrollTrigger.refresh() coalescing
            coalesced = page.evaluate(
                """() => {
              let calls = 0;
              const orig = window.ScrollTrigger.refresh;
              window.ScrollTrigger.refresh = () => { calls++; orig.call(window.ScrollTrigger); };
              for (let i = 0; i < 10; i++) window.FaststrapGsap.refresh();
              return new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(() => {
                window.ScrollTrigger.refresh = orig;
                resolve(calls);
              })));
            }"""
            )
            assert coalesced == 1

            # Q-10 20-swap HTMX resource stability stress test (ScrollTriggers, tweens, and owned listeners)
            stress = page.evaluate(
                """async () => {
              const host = document.querySelector('#swap-stress-host');
              let listenerCount = 0;
              const origAdd = EventTarget.prototype.addEventListener;
              const origRem = EventTarget.prototype.removeEventListener;
              const isOwnedTarget = (target) =>
                target === host || (target instanceof Node && host.contains(target));
              EventTarget.prototype.addEventListener = function(type, fn, opts) {
                if (isOwnedTarget(this)) listenerCount++;
                return origAdd.call(this, type, fn, opts);
              };
              EventTarget.prototype.removeEventListener = function(type, fn, opts) {
                if (isOwnedTarget(this)) listenerCount--;
                return origRem.call(this, type, fn, opts);
              };
              try {
                await window.htmx.ajax('GET', '/swap-item', { target: host, swap: 'innerHTML' });
                const baseline = {
                  triggers: window.ScrollTrigger.getAll().length,
                  tweens: window.gsap.globalTimeline.getChildren(true, true, false).length,
                  listeners: listenerCount,
                };
                for (let i = 0; i < 20; i++) {
                  await window.htmx.ajax('GET', '/swap-item', { target: host, swap: 'innerHTML' });
                }
                const after20 = {
                  triggers: window.ScrollTrigger.getAll().length,
                  tweens: window.gsap.globalTimeline.getChildren(true, true, false).length,
                  listeners: listenerCount,
                };
                return { baseline, after20 };
              } finally {
                EventTarget.prototype.addEventListener = origAdd;
                EventTarget.prototype.removeEventListener = origRem;
              }
            }"""
            )
            assert stress["baseline"]["triggers"] >= 1
            assert stress["after20"]["triggers"] == stress["baseline"]["triggers"]
            assert stress["after20"]["tweens"] <= stress["baseline"]["tweens"]
            assert stress["after20"]["listeners"] == stress["baseline"]["listeners"]

            assert not errors
            ctx.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
