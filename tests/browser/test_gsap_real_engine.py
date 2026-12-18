"""Exercise timeline behavior against the pinned upstream GSAP distribution."""

from __future__ import annotations

import json
import os
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from faststrap import Gsap, GsapReveal, GsapTimeline, Label, NestedTimeline, Scroll, Step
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
        "Set FASTSTRAP_GSAP_DIST to the pinned GSAP dist directory.", allow_module_level=True
    )


@pytest.mark.browser
def test_timeline_plays_with_real_pinned_gsap(tmp_path: Path) -> None:
    """Prove Faststrap's timeline output executes through actual GSAP, not a stub."""
    source_dist = Path(GSAP_DIST)
    assert (source_dist / "gsap.min.js").is_file(), source_dist
    webroot = tmp_path / "site"
    webroot.mkdir()
    shutil.copy2(source_dist / "gsap.min.js", webroot / "gsap.min.js")
    plugin_names = (
        "ScrollTrigger",
        "ScrollToPlugin",
        "SplitText",
        "Draggable",
        "InertiaPlugin",
        "Observer",
        "Flip",
        "ScrollSmoother",
        "DrawSVGPlugin",
        "MorphSVGPlugin",
        "MotionPathPlugin",
    )
    plugin_scripts = []
    for name in plugin_names:
        filename = GSAP_PLUGINS[name]
        assert (source_dist / filename).is_file(), f"Missing pinned plugin asset: {filename}"
        shutil.copy2(source_dist / filename, webroot / filename)
        plugin_scripts.append(f'<script src="/{filename}"></script>')
    runtime = Path(__file__).resolve().parents[2] / "src/faststrap/static/js/faststrap-gsap.js"
    shutil.copy2(runtime, webroot / "faststrap-gsap.js")

    timeline = GsapTimeline(
        steps=[
            Label("start", at=0),
            Step(
                "#fromto",
                method="fromTo",
                vars={"x": 0, "opacity": 0},
                to_vars={"x": 100, "opacity": 1},
                duration=0.1,
                at="start",
            ),
            Step(
                "#keyframes",
                method="to",
                keyframes=[{"y": 30}, {"y": 0}],
                duration=0.1,
                at="<",
            ),
            NestedTimeline(
                steps=[Step("#nested", method="to", vars={"x": 50}, duration=0.05)],
                at="start+=0.05",
            ),
        ],
        timeline_id="real-timeline",
        paused=True,
    )
    config = json.loads(timeline.attrs["data-fs-gsap-config"])
    from fasthtml.common import Div, to_xml
    from fasthtml.svg import Path as SvgPath
    from fasthtml.svg import Svg

    helper_markup = to_xml(
        Div(
            Svg(
                SvgPath(d="M0 0 L20 0", stroke="#000", fill="none"),
                width="30",
                height="10",
                id="draw-helper-svg",
                **Gsap.draw_svg("0%", "100%", duration=0.1),
            ),
            Svg(
                SvgPath(
                    d="M0 0 L20 0 L20 20 Z",
                    id="morph-helper-path",
                    **Gsap.morph_svg("#morph-helper-target", duration=0.1),
                ),
                SvgPath(d="M0 0 L20 10 L0 20 Z", id="morph-helper-target"),
                width="30",
                height="30",
                id="morph-helper-svg",
            ),
            Div(
                "path mover",
                id="motion-helper",
                **Gsap.motion_path([{"x": 0, "y": 0}, {"x": 80, "y": 20}], duration=0.1),
            ),
        )
    )
    reveal_markup = to_xml(
        GsapReveal("Visible after its entrance", id="default-reveal", duration=10)
    )
    responsive_markup = to_xml(
        GsapTimeline(
            Div("Responsive child", cls="responsive-item"),
            steps=[Step(".responsive-item", "fade", duration=0.1)],
            timeline_id="responsive-timeline",
            mobile="simple",
            paused=True,
        )
    )
    combined_markup = to_xml(
        Div(
            "Combined fade and magnetic behavior",
            id="combined-fade-magnetic",
            **Gsap.merge(Gsap.fade_attrs(duration=10), Gsap.magnetic()),
        )
    )
    typed_markup = to_xml(
        Div(
            "Old copy",
            id="typed-text",
            **Gsap.type_text("Typed", speed=50, scroll=Scroll(start="top 85%")),
        )
    )
    hover_markup = to_xml(
        Div("Hover trigger", id="hover-trigger", **Gsap.on_hover("pop", duration=10))
    )
    (webroot / "test.css").write_text(
        "#real-scroll { height: 20px; }",
        encoding="utf-8",
    )
    document = f"""<!doctype html>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'self'">
<link rel="stylesheet" href="/test.css">
<div id="timeline" data-fs-gsap-timeline="true" data-fs-gsap-id="{timeline.attrs['data-fs-gsap-id']}"
 data-fs-gsap-config='{json.dumps(config, separators=(',', ':'))}'>
  <div id="fromto"></div><div id="keyframes"></div><div id="nested"></div>
</div>
{helper_markup}
{reveal_markup}
{combined_markup}
{typed_markup}
{responsive_markup}
{hover_markup}
<div id="real-scroll"></div>
<div id="real-batch"><div></div><div></div></div>
<div id="real-split">Split this text</div>
<div id="real-drag"></div><div id="real-observer"></div>
<div id="real-smooth-wrapper"><div id="real-smooth-content"><div id="real-smooth">Smooth</div></div></div>
<script src="/gsap.min.js"></script>{''.join(plugin_scripts)}<script src="/faststrap-gsap.js"></script>
"""
    (webroot / "index.html").write_text(document, encoding="utf-8")

    handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(  # noqa: E731
        *args, directory=str(webroot), **kwargs
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            errors: list[str] = []
            csp_violations: list[str] = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.on(
                "console",
                lambda msg: (
                    csp_violations.append(msg.text)
                    if "Content Security Policy" in msg.text or "Refused" in msg.text
                    else None
                ),
            )
            page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="load")
            page.wait_for_timeout(100)
            state = page.evaluate(
                """() => ({
              runtime: Boolean(window.FaststrapGsap), gsap: window.gsap?.version,
              init: document.querySelector('#timeline').dataset.fsGsapInit,
              record: Boolean(window.FaststrapGsap?.get('real-timeline')),
            })"""
            )
            assert state["record"], f"Runtime did not mount timeline: {state}; errors={errors}"
            result = page.evaluate(
                """() => {
              const tl = window.FaststrapGsap.get('real-timeline');
              const duration = tl.duration();
              tl.seek(duration);
              return {
                version: window.gsap.version,
                duration,
                fromToX: window.gsap.getProperty(document.querySelector('#fromto'), 'x'),
                fromToOpacity: window.gsap.getProperty(document.querySelector('#fromto'), 'opacity'),
                keyframeY: window.gsap.getProperty(document.querySelector('#keyframes'), 'y'),
                nestedX: window.gsap.getProperty(document.querySelector('#nested'), 'x'),
                labels: tl.labels,
              };
            }"""
            )
            assert result["version"] == "3.15.1"
            assert result["duration"] >= 0.1
            assert float(result["fromToX"]) == pytest.approx(100, abs=1)
            assert float(result["fromToOpacity"]) == pytest.approx(1, abs=0.01)
            assert float(result["keyframeY"]) == pytest.approx(0, abs=1)
            page.evaluate(
                """() => {
              const el = document.createElement('div');
              el.id = 'named-quick-setter';
              el.dataset.fsGsapId = 'named-quick-setter';
              el.dataset.fsGsapQuickSetter = JSON.stringify({ prop: 'x', unit: 'px' });
              document.body.appendChild(el);
              window.FaststrapGsap.init(el);
              window.__namedSetterFirst = window.FaststrapGsap.get('named-quick-setter');
              window.FaststrapGsap.destroy(el);
              window.__namedSetterCleared = window.FaststrapGsap.get('named-quick-setter') === null;
              window.FaststrapGsap.init(el);
              window.__namedSetterSecond = window.FaststrapGsap.get('named-quick-setter');
            }"""
            )
            assert page.evaluate("() => typeof window.__namedSetterFirst") == "function"
            assert page.evaluate("() => window.__namedSetterCleared") is True
            assert page.evaluate("() => typeof window.__namedSetterSecond") == "function"

            reveal = page.evaluate(
                """() => {
              const el = document.querySelector('#default-reveal');
              const tween = window.gsap.getTweensOf(el)[0];
              if (tween) tween.progress(0.5);
              const halfwayOpacity = Number(getComputedStyle(el).opacity);
              if (tween) tween.progress(1);
              return { halfwayOpacity, opacity: getComputedStyle(el).opacity, y: window.gsap.getProperty(el, 'y') };
            }"""
            )
            assert 0 < reveal["halfwayOpacity"] < 1
            assert float(reveal["opacity"]) == pytest.approx(1, abs=0.01)
            combo_state = page.evaluate(
                """() => {
                  const el = document.querySelector('#combined-fade-magnetic');
                  return { attrs: { ...el.dataset }, vars: window.gsap.getTweensOf(el).map(tween => tween.vars) };
                }"""
            )
            assert any("opacity" in tween for tween in combo_state["vars"]), combo_state
            page.wait_for_function(
                """() => window.ScrollTrigger.getAll().some(
              trigger => trigger.trigger === document.querySelector('#typed-text')
            )"""
            )
            page.locator("#typed-text").scroll_into_view_if_needed()
            page.wait_for_function(
                "() => document.querySelector('#typed-text').textContent === 'Typed'"
            )
            assert page.evaluate(
                """() => window.ScrollTrigger.getAll().some(
              trigger => trigger.trigger === document.querySelector('#typed-text')
            )"""
            )
            page.evaluate(
                "() => { window.__desktopResponsiveTimeline = window.FaststrapGsap.get('responsive-timeline'); }"
            )
            page.set_viewport_size({"width": 375, "height": 800})
            page.wait_for_timeout(100)
            assert not page.evaluate(
                "() => window.FaststrapGsap.get('responsive-timeline') === window.__desktopResponsiveTimeline"
            )
            page.evaluate(
                "() => { window.__mobileResponsiveTimeline = window.FaststrapGsap.get('responsive-timeline'); }"
            )
            page.set_viewport_size({"width": 1280, "height": 800})
            page.wait_for_timeout(100)
            assert not page.evaluate(
                "() => window.FaststrapGsap.get('responsive-timeline') === window.__mobileResponsiveTimeline"
            )
            page.locator("#hover-trigger").hover()
            assert page.evaluate(
                "() => window.gsap.getTweensOf(document.querySelector('#hover-trigger')).length > 0"
            )
            page.evaluate(
                "() => window.FaststrapGsap.destroy(document.querySelector('#hover-trigger'))"
            )
            assert page.evaluate(
                "() => window.gsap.getTweensOf(document.querySelector('#hover-trigger')).length === 0"
            )
            assert float(result["nestedX"]) == pytest.approx(50, abs=1)
            assert result["labels"]["start"] == 0
            helper_result = page.evaluate(
                """() => {
                  const draw = document.querySelector('#draw-helper-svg');
                  const morph = document.querySelector('#morph-helper-path');
                  const mover = document.querySelector('#motion-helper');
                  [draw, morph, mover].forEach((el) => {
                    const tween = window.gsap.getTweensOf(el)[0];
                    if (tween) tween.progress(1);
                  });
                  return {
                    drawDash: draw.querySelector('path').style.strokeDasharray,
                    drawOffset: draw.querySelector('path').style.strokeDashoffset,
                    morph: morph.getAttribute('d'),
                    motionX: window.gsap.getProperty(mover, 'x'),
                    motionY: window.gsap.getProperty(mover, 'y'),
                  };
                }"""
            )
            assert helper_result["drawDash"]
            assert helper_result["drawOffset"] in ("0px", "0")
            assert helper_result["morph"] != "M0 0 L20 0 L20 20 Z"
            assert float(helper_result["motionX"]) == pytest.approx(80, abs=1)
            assert float(helper_result["motionY"]) == pytest.approx(20, abs=1)
            page.evaluate(
                """() => {
              const scroll = document.querySelector('#real-scroll');
              scroll.dataset.fsGsap = 'fade';
              scroll.dataset.fsGsapPlugins = 'ScrollTrigger';
              scroll.dataset.fsGsapScroll = JSON.stringify({ trigger: '#real-scroll', start: 'top bottom' });
              const batch = document.querySelector('#real-batch');
              batch.dataset.fsGsapPlugins = 'ScrollTrigger';
              batch.dataset.fsGsapBatch = JSON.stringify({ selector: '> div', once: true });
              const split = document.querySelector('#real-split');
              split.dataset.fsGsapPlugins = 'SplitText';
              split.dataset.fsGsapSplit = JSON.stringify({ type: 'words' });
              const drag = document.querySelector('#real-drag');
              window.gsap.set(drag, { x: 12, y: 7 });
              drag.dataset.fsGsapId = 'real-drag-instance';
              drag.dataset.fsGsapPlugins = 'Draggable,InertiaPlugin';
              drag.dataset.fsGsapDraggable = JSON.stringify({ type: 'x', inertia: true });
              const observer = document.querySelector('#real-observer');
              observer.dataset.fsGsapId = 'real-observer-instance';
              observer.dataset.fsGsapPlugins = 'Observer';
              observer.dataset.fsGsapObserver = JSON.stringify({ type: 'wheel,touch' });
              const smoother = document.querySelector('#real-smooth');
              smoother.dataset.fsGsapId = 'real-smoother-instance';
              smoother.dataset.fsGsapPlugins = 'ScrollTrigger,ScrollSmoother';
              smoother.dataset.fsGsapSmoother = JSON.stringify({ wrapper: '#real-smooth-wrapper', content: '#real-smooth-content', smooth: 0.1 });
              window.FaststrapGsap.init(document);
              window.ScrollTrigger.refresh();
            }"""
            )
            plugin_state = page.evaluate(
                """() => ({
              triggers: window.ScrollTrigger.getAll().length,
              batchInitialized: document.querySelector('#real-batch').dataset.fsGsapInit === 'true',
              splitChanged: document.querySelector('#real-split').innerHTML !== 'Split this text',
              drag: Boolean(window.Draggable.get(document.querySelector('#real-drag'))),
              inertia: window.Draggable.get(document.querySelector('#real-drag'))?.vars.inertia,
              observer: window.Observer.getAll().length,
              smoother: Boolean(window.ScrollSmoother.get()),
            })"""
            )
            assert plugin_state["triggers"] >= 1
            assert plugin_state["batchInitialized"]
            assert plugin_state["splitChanged"]
            assert plugin_state["drag"] and plugin_state["inertia"]
            assert plugin_state["observer"] >= 1
            assert plugin_state["smoother"]
            page.locator("#real-drag").focus()
            page.keyboard.press("ArrowUp")
            page.wait_for_timeout(250)
            assert page.evaluate(
                "() => window.gsap.getProperty(document.querySelector('#real-drag'), 'y')"
            ) == pytest.approx(7, abs=0.5)
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(250)
            assert page.evaluate(
                "() => window.gsap.getProperty(document.querySelector('#real-drag'), 'x')"
            ) == pytest.approx(36, abs=0.5)
            page.evaluate(
                """() => {
                  ['typed-text', 'real-scroll', 'real-batch', 'real-split', 'real-drag', 'real-observer', 'real-smooth'].forEach(id =>
                window.FaststrapGsap.destroy(document.querySelector(`#${id}`))
              );
            }"""
            )
            page.wait_for_function("() => window.ScrollTrigger.getAll().length === 0")
            cleanup_state = page.evaluate(
                """() => ({
              splitRestored: document.querySelector('#real-split').textContent === 'Split this text',
              drag: Boolean(window.Draggable.get(document.querySelector('#real-drag'))),
              observer: window.Observer.getAll().length,
              smoother: Boolean(window.ScrollSmoother.get()),
            })"""
            )
            assert cleanup_state == {
                "splitRestored": True,
                "drag": False,
                "observer": 0,
                "smoother": False,
            }
            page.emulate_media(reduced_motion="no-preference")
            page.evaluate(
                """() => {
              const el = document.createElement('div');
              el.id = 'live-preference';
              el.dataset.fsGsap = 'fade';
              el.dataset.fsGsapDuration = '10';
              document.body.appendChild(el);
              window.FaststrapGsap.init(el);
            }"""
            )
            assert page.evaluate(
                "() => window.gsap.getTweensOf(document.querySelector('#live-preference')).length > 0"
            )
            page.emulate_media(reduced_motion="reduce")
            page.wait_for_function(
                "() => window.gsap.getTweensOf(document.querySelector('#live-preference')).length === 0"
            )
            assert page.evaluate(
                "() => getComputedStyle(document.querySelector('#live-preference')).opacity !== '0'"
            )
            assert not errors
            assert not csp_violations, csp_violations
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


@pytest.mark.browser
def test_scroll_reveal_failsafe_does_not_clear_scroll_trigger_start(tmp_path: Path) -> None:
    """A below-fold reveal stays in its GSAP start state until its trigger fires."""
    from fasthtml.common import Div, to_xml

    source_dist = Path(GSAP_DIST)
    webroot = tmp_path / "site"
    webroot.mkdir()
    shutil.copy2(source_dist / "gsap.min.js", webroot / "gsap.min.js")
    shutil.copy2(source_dist / GSAP_PLUGINS["ScrollTrigger"], webroot / "ScrollTrigger.min.js")
    runtime = Path(__file__).resolve().parents[2] / "src/faststrap/static/js/faststrap-gsap.js"
    shutil.copy2(runtime, webroot / "faststrap-gsap.js")
    reveal = to_xml(Div("Far below the fold", id="scroll-reveal", **Gsap.on_scroll()))
    (webroot / "index.html").write_text(
        f"""<!doctype html><meta charset='utf-8'>
<div style='height: 2200px'></div>{reveal}
<script src='/gsap.min.js'></script><script src='/ScrollTrigger.min.js'></script>
<script src='/faststrap-gsap.js'></script>""",
        encoding="utf-8",
    )
    handler = lambda *args, **kwargs: SimpleHTTPRequestHandler(  # noqa: E731
        *args, directory=str(webroot), **kwargs
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="load")
            page.wait_for_timeout(1400)
            state = page.evaluate(
                """() => {
              const el = document.querySelector('#scroll-reveal');
              return { inlineOpacity: el.style.opacity, top: el.getBoundingClientRect().top,
                initialized: el.dataset.fsGsapInit, triggerCount: window.ScrollTrigger.getAll().length };
            }"""
            )
            assert state["initialized"] == "true" and state["triggerCount"] > 0, state
            assert state["top"] > 800, state
            assert state["inlineOpacity"] == "0", state
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
