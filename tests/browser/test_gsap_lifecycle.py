"""Playwright browser lifecycle tests for Faststrap Motion (Wave 0).

Serves a local GSAP stub/runtime so tests do not depend on a CDN (T-09).
Skipped automatically when Playwright is not installed in the active environment.
Run explicitly with: pytest tests/browser/ -m browser
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

playwright_sync = pytest.importorskip("playwright.sync_api")


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.browser
def test_gsap_wave0_lifecycle_in_browser(tmp_path: Path) -> None:
    """Verify R-01..R-10, Q-01, Q-11 in a real headless Chromium browser."""
    vendor_dir = tmp_path / "vendor"
    vendor_dir.mkdir()
    # Local GSAP runtime stub implementing context(), matchMedia(), and from()
    # so browser lifecycle tests run deterministically offline (T-09).
    (vendor_dir / "ScrollTrigger.min.js").write_text(
        """
window.ScrollTrigger = {
  batchCount: 0,
  refreshed: 0,
  batch(targets, opts) { window.ScrollTrigger.batchCount += targets.length; return []; },
  refresh() { window.ScrollTrigger.refreshed++; }
};
""",
        encoding="utf-8",
    )
    (vendor_dir / "ScrollToPlugin.min.js").write_text(
        """
window.ScrollToPlugin = { name: "ScrollToPlugin" };
""",
        encoding="utf-8",
    )
    (vendor_dir / "SplitText.min.js").write_text(
        """
window.__fsSplitStats = { created: 0, reverted: 0 };
window.SplitText = {
  create(el, opts) {
    window.__fsSplitStats.created++;
    const inst = {
      words: [el],
      chars: [el],
      lines: [el],
      revert() { window.__fsSplitStats.reverted++; }
    };
    if (opts && typeof opts.onSplit === 'function') opts.onSplit(inst);
    return inst;
  }
};
""",
        encoding="utf-8",
    )
    (vendor_dir / "Draggable.min.js").write_text(
        """
window.__fsDragStats = { created: 0, killed: 0 };
window.Draggable = {
  create(el, opts) {
    window.__fsDragStats.created++;
    window.__fsDragStats.options = opts;
    return [{ kill() { window.__fsDragStats.killed++; } }];
  }
};
""",
        encoding="utf-8",
    )
    (vendor_dir / "Observer.min.js").write_text(
        """
window.__fsObsStats = { created: 0, killed: 0 };
window.Observer = {
  create(opts) {
    window.__fsObsStats.created++;
    return { kill() { window.__fsObsStats.killed++; } };
  }
};
window.__fsSmootherStats = { created: 0, killed: 0 };
window.ScrollSmoother = {
  create(opts) {
    window.__fsSmootherStats.created++;
    window.__fsSmootherStats.options = opts;
    return { kill() { window.__fsSmootherStats.killed++; } };
  }
};
window.InertiaPlugin = { name: "InertiaPlugin" };
window.ScrambleTextPlugin = { name: "ScrambleTextPlugin" };
window.TextPlugin = { name: "TextPlugin" };
window.DrawSVGPlugin = { name: "DrawSVGPlugin" };
window.MorphSVGPlugin = { name: "MorphSVGPlugin" };
window.MotionPathPlugin = { name: "MotionPathPlugin" };
window.CustomEase = { created: 0, create() { window.CustomEase.created++; } };
window.CustomBounce = { create() {} };
window.CustomWiggle = { create() {} };
window.__fsFlipStats = { captured: 0, played: 0 };
window.Flip = {
  getState(targets) { window.__fsFlipStats.captured++; return { targets }; },
  from() { window.__fsFlipStats.played++; return { kill() {} }; }
};
""",
        encoding="utf-8",
    )
    (vendor_dir / "gsap.min.js").write_text(
        """
window.__fsTestStats = { tweens: 0, fromToCalls: [], reverts: 0, timelines: 0, played: 0, paused: 0, scopedSteps: [], timelineOps: [], timelineOptions: [], scrollToCalls: 0, killed: 0 };
window.gsap = {
  plugins: {},
  utils: {
    selector(root) {
      return (sel) => Array.from(root.querySelectorAll(sel));
    }
  },
  registerPlugin() {},
  quickTo() { return () => {}; },
  getProperty() { return 0; },
  context(fn) {
    const cleanups = [];
    const ctx = {
      add(cb) { const ret = cb(); cleanups.push(typeof ret === 'function' ? ret : cb); },
      revert() { window.__fsTestStats.reverts++; cleanups.forEach(c => { try { c(); } catch {} }); }
    };
    fn(ctx);
    return ctx;
  },
  matchMedia() {
    return {
      add(query, fn) {
        if (window.matchMedia(query).matches) fn();
      }
    };
  },
  from(target, vars) {
    window.__fsTestStats.tweens++;
    if (vars && typeof vars.onComplete === 'function') vars.onComplete();
    return { play() {}, pause() {}, reverse() {}, seek() {} };
  },
  fromTo(target, fromVars, toVars) {
    window.__fsTestStats.fromToCalls.push({ fromVars, toVars });
    return { play() {}, pause() {}, reverse() {}, seek() {} };
  },
  to(target, vars) {
    if (vars && vars.scrollTo) window.__fsTestStats.scrollToCalls++;
    return { play() {}, pause() {}, reverse() {}, seek() {}, kill() { window.__fsTestStats.killed++; } };
  },
  timeline(opts) {
    window.__fsTestStats.timelines++;
    const timelineId = window.__fsTestStats.timelines;
    window.__fsTestStats.timelineOptions.push(opts);
    const callbacks = {};
    const tl = {
      from(targets, vars, pos) { window.__fsTestStats.scopedSteps.push(Array.from(targets).map(t => t.id)); window.__fsTestStats.timelineOps.push({ timelineId, method: 'from', targets: Array.from(targets).map(t => t.id), vars, pos }); return tl; },
      to(targets, vars, pos) { window.__fsTestStats.scopedSteps.push(Array.from(targets).map(t => t.id)); window.__fsTestStats.timelineOps.push({ timelineId, method: 'to', targets: Array.from(targets).map(t => t.id), vars, pos }); return tl; },
      fromTo(targets, fromV, toV, pos) { window.__fsTestStats.scopedSteps.push(Array.from(targets).map(t => t.id)); window.__fsTestStats.timelineOps.push({ timelineId, method: 'fromTo', targets: Array.from(targets).map(t => t.id), fromVars: fromV, toVars: toV, pos }); return tl; },
      set(targets, vars, pos) { window.__fsTestStats.timelineOps.push({ timelineId, method: 'set', targets: Array.from(targets).map(t => t.id), vars, pos }); return tl; },
      addLabel(name, pos) { window.__fsTestStats.timelineOps.push({ timelineId, method: 'addLabel', name, pos }); return tl; },
      add(child, pos) { window.__fsTestStats.timelineOps.push({ timelineId, method: 'add', childTimelineCount: child.__testTimelineId, pos }); return tl; },
      timeScale() { return tl; },
      eventCallback(name, fn) { callbacks[name] = fn; return tl; },
      play() { window.__fsTestStats.played++; return tl; },
      pause() { window.__fsTestStats.paused++; return tl; },
      reverse() { return tl; },
      seek() { return tl; }
    };
    tl.__testTimelineId = timelineId;
    return tl;
  }
};
""",
        encoding="utf-8",
    )

    app_file = tmp_path / "gsap_wave0_app.py"
    app_file.write_text(
        f"""
from pathlib import Path
from fasthtml.common import Button, Div, FastHTML, H1
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.staticfiles import StaticFiles
from faststrap import Gsap, GsapReveal, GsapTimeline, Label, NestedTimeline, Step, add_bootstrap, add_gsap

app = FastHTML()
app.mount("/vendor", StaticFiles(directory=r"{vendor_dir}"), name="vendor")
add_bootstrap(app)
add_gsap(app, asset_base="/vendor", plugins=("ScrollTrigger", "ScrollToPlugin", "SplitText", "Draggable", "InertiaPlugin", "Observer", "ScrollSmoother", "ScrambleTextPlugin", "TextPlugin", "DrawSVGPlugin", "MorphSVGPlugin", "MotionPathPlugin", "CustomEase", "CustomBounce", "CustomWiggle", "Flip"))

class CspProbeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if request.url.path == "/csp":
            response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'"
        return response

app.add_middleware(CspProbeMiddleware)

@app.get("/")
def home():
    return Div(
        H1("Motion Ready", id="hero-title", **Gsap.fade_up_attrs()),
        H1("From To", id="from-to-title", **Gsap.attrs("fade", method="fromTo", vars={{"x": -20}}, to_vars={{"x": 0, "opacity": 1}}, duration=0.3)),
        H1("Scroll Reveal", id="scroll-title", **Gsap.on_scroll()),
        H1("Split Headline", id="split-title", **Gsap.split_attrs(by="words")),
        Div("Drag Me", id="drag-box", **Gsap.draggable("x", inertia=True, keyboard_step=20)),
        Div("Swipe Zone", id="obs-zone", **Gsap.observer("wheel,touch", on_down_event="fs:next")),
        Div("Smooth Content", id="smooth-box", **Gsap.scroll_smoother()),
        GsapReveal("Card One", id="card-1"),
        Div("Outside", cls="tl-item", id="outside-item"),
        GsapTimeline(
            Div("Inside", cls="tl-item", id="inside-item"),
            Div("From To", cls="tl-fromto", id="fromto-item"),
            Div("Keyframes", cls="tl-keyframes", id="keyframes-item"),
            Div("Nested", cls="tl-nested", id="nested-item"),
            steps=[
                Label("start", at=0.1),
                Step(".tl-item", "fade-up", duration=0.4, at="start"),
                Step(".tl-fromto", method="fromTo", vars={{"x": -30, "opacity": 0}}, to_vars={{"x": 0, "opacity": 1}}, duration=0.6, ease="power2.out", at="<"),
                Step(".tl-keyframes", method="to", keyframes=[{{"x": 10}}, {{"x": 0}}], duration=0.8, at=1.25),
                NestedTimeline(steps=[Step(".tl-nested", "pop", duration=0.2)], at="start+=0.5"),
            ],
            timeline_id="hero-tl",
            paused=True,
        ),
        Div(Div("B1"), Div("B2"), id="batch-grid", **Gsap.scroll_batch("> div")),
        Button("Scroll Jump", id="btn-scroll-to", **Gsap.scroll_to("#hero-title")),
        Button("Play TL", id="btn-play", **Gsap.control_attrs("hero-tl", "play")),
        Div(id="swap-zone"),
        Button("Swap Outer", hx_get="/outer", hx_target="#swap-zone", hx_swap="outerHTML", id="btn-outer"),
    )

@app.get("/csp")
def csp_probe():
    return Div("CSP Motion", id="csp-motion", **Gsap.fade_up_attrs())

@app.get("/outer")
def outer():
    return Div("Swapped Root", id="swap-zone", **Gsap.pop_attrs())
""",
        encoding="utf-8",
    )

    port = _free_port()
    repo_src = Path(__file__).resolve().parents[2] / "src"
    env = os.environ.copy()
    existing_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(repo_src) + (
        os.pathsep + existing_pythonpath if existing_pythonpath else ""
    )
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "gsap_wave0_app:app",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=str(tmp_path),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        server_ready = False
        for _ in range(40):
            if proc.poll() is not None:
                output = proc.communicate()[0]
                pytest.fail(f"Temporary GSAP test server exited before startup:\n{output}")
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                server_ready = True
                break
            except OSError:
                time.sleep(0.25)
        if not server_ready:
            proc.terminate()
            output = proc.communicate(timeout=5)[0]
            pytest.fail(f"Temporary GSAP test server did not bind port {port}:\n{output}")

        with playwright_sync.sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 375, "height": 800})
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda err: errors.append(str(err)))

            page.goto(base_url + "/", wait_until="load", timeout=15000)
            page.wait_for_function(
                "() => document.querySelector('#hero-title')?.dataset.fsGsapInit === 'true'",
                timeout=10000,
            )

            # R-02: repeated init must not duplicate tweens
            before = page.evaluate("() => window.__fsTestStats.tweens")
            from_to = page.evaluate("() => window.__fsTestStats.fromToCalls[0]")
            assert from_to["fromVars"]["opacity"] == 0
            assert from_to["fromVars"]["x"] == -20
            assert from_to["toVars"]["x"] == 0
            assert from_to["toVars"]["duration"] == 0.3
            page.evaluate("() => window.FaststrapGsap.init(document)")
            after = page.evaluate("() => window.__fsTestStats.tweens")
            assert before == after and before == 4
            assert page.get_attribute("#scroll-title", "data-fs-gsap-init") == "true"

            # Declined and sibling-position swaps must not tear down the target.
            assert page.evaluate(
                """() => {
              const target = document.querySelector('#scroll-title');
              const emit = (detail) => document.body.dispatchEvent(new CustomEvent('htmx:beforeSwap', {
                bubbles: true, detail: { elt: target, ...detail }
              }));
              emit({ shouldSwap: false, swapSpec: { swapStyle: 'outerHTML' } });
              const declinedKept = target.dataset.fsGsapInit === 'true';
              emit({ shouldSwap: true, swapSpec: { swapStyle: 'beforebegin scroll:top' } });
              return declinedKept && target.dataset.fsGsapInit === 'true';
            }"""
            )

            # R-01: outerHTML swap root itself mounts
            page.click("#btn-outer")
            page.wait_for_function(
                "() => document.querySelector('#swap-zone')?.dataset?.fsGsapInit === 'true'"
            )
            after_swap = page.evaluate("() => window.__fsTestStats.tweens")
            assert after_swap == 5

            # R-03: destroy reverts context
            page.evaluate(
                "() => window.FaststrapGsap.destroy(document.querySelector('#swap-zone'))"
            )
            assert page.evaluate("() => window.__fsTestStats.reverts") >= 1

            # A-04 & C-04: timeline steps are component-scoped and control buttons invoke FaststrapGsap.get(id)
            scoped = page.evaluate("() => window.__fsTestStats.scopedSteps")
            assert scoped == [["inside-item"], ["fromto-item"], ["keyframes-item"], ["nested-item"]]
            timeline_ops = page.evaluate("() => window.__fsTestStats.timelineOps")
            from_to_step = next(op for op in timeline_ops if op["method"] == "fromTo")
            assert from_to_step["targets"] == ["fromto-item"]
            assert from_to_step["fromVars"] == {"x": -30, "opacity": 0}
            assert from_to_step["toVars"]["x"] == 0
            assert from_to_step["toVars"]["duration"] == 0.6
            assert from_to_step["toVars"]["ease"] == "power2.out"
            assert "duration" not in from_to_step["fromVars"]
            assert from_to_step["pos"] == "<"
            keyframe_step = next(
                op
                for op in timeline_ops
                if op["method"] == "to" and op["targets"] == ["keyframes-item"]
            )
            assert keyframe_step["vars"]["keyframes"] == [{"x": 10}, {"x": 0}]
            assert keyframe_step["vars"]["duration"] == 0.8
            assert keyframe_step["pos"] == 1.25
            assert {op["name"]: op["pos"] for op in timeline_ops if op["method"] == "addLabel"} == {
                "start": 0.1
            }
            nested_add = next(op for op in timeline_ops if op["method"] == "add")
            assert nested_add["childTimelineCount"] == 2
            assert nested_add["pos"] == "start+=0.5"
            page.click("#btn-play")
            assert page.evaluate("() => window.__fsTestStats.played") == 1

            # P-01 & P-02: ScrollTrigger.batch and ScrollToPlugin work cleanly
            assert page.evaluate("() => window.ScrollTrigger.batchCount") == 2
            page.click("#btn-scroll-to")
            assert page.evaluate("() => window.__fsTestStats.scrollToCalls") == 1

            # P-03: SplitText mounts via onSplit and reverts on destroy
            assert page.evaluate("() => window.__fsSplitStats.created") == 1
            assert page.get_attribute("#split-title", "aria-label") == "Split Headline"
            page.evaluate(
                "() => window.FaststrapGsap.destroy(document.querySelector('#split-title'))"
            )
            assert page.evaluate("() => window.__fsSplitStats.reverted") == 1
            assert page.get_attribute("#split-title", "aria-label") is None

            # P-14 & P-16 & Q-03: Draggable + keyboard ArrowRight + Observer + cleanup
            assert page.evaluate("() => window.__fsDragStats.created") == 1
            assert page.evaluate("() => window.__fsDragStats.options.inertia") is True
            assert page.evaluate("() => window.__fsObsStats.created") == 1
            assert page.evaluate("() => window.__fsSmootherStats.created") == 1
            assert page.get_attribute("#drag-box", "tabindex") == "0"
            page.focus("#drag-box")
            page.keyboard.press("ArrowRight")
            assert page.evaluate("() => window.__fsTestStats.scrollToCalls") == 1
            page.evaluate("() => window.FaststrapGsap.destroy(document.querySelector('#drag-box'))")
            page.evaluate("() => window.FaststrapGsap.destroy(document.querySelector('#obs-zone'))")
            page.evaluate(
                "() => window.FaststrapGsap.destroy(document.querySelector('#smooth-box'))"
            )
            assert page.evaluate("() => window.__fsDragStats.killed") == 1
            assert page.evaluate("() => window.__fsObsStats.killed") == 1
            assert page.evaluate("() => window.__fsSmootherStats.killed") == 1
            page.evaluate(
                "() => window.FaststrapGsap.destroy(document.querySelector('#btn-scroll-to'))"
            )
            assert page.evaluate("() => window.__fsTestStats.killed") == 1
            page.click("#btn-scroll-to")
            assert page.evaluate("() => window.__fsTestStats.scrollToCalls") == 1
            page.evaluate("() => window.FaststrapGsap.destroy(document.querySelector('#btn-play'))")
            page.click("#btn-play")
            assert page.evaluate("() => window.__fsTestStats.played") == 1
            page.evaluate(
                """() => {
              const el = document.createElement('div');
              el.id = 'missing-plugin';
              el.dataset.fsGsap = 'fade';
              el.dataset.fsGsapPlugins = 'LatePlugin';
              document.body.appendChild(el);
              window.FaststrapGsap.init(el);
              window.__fsTestStats.missingPluginVisible = getComputedStyle(el).visibility !== 'hidden';
              window.LatePlugin = { name: 'LatePlugin' };
              window.FaststrapGsap.init(el);
              window.__fsTestStats.latePluginMounted = el.dataset.fsGsapInit === 'true';
            }"""
            )
            assert page.evaluate("() => window.__fsTestStats.missingPluginVisible") is True
            assert page.evaluate("() => window.__fsTestStats.latePluginMounted") is True
            page.evaluate(
                """() => {
              const add = (id, attrs) => {
                const el = document.createElement(id === 'real-flip' ? 'div' : 'div');
                el.id = id;
                Object.entries(attrs).forEach(([key, value]) => { el.dataset[key] = value; });
                el.textContent = id;
                if (id === 'real-flip') el.appendChild(document.createElement('span'));
                document.body.appendChild(el);
                return el;
              };
              const helperNodes = [
                add('real-scramble', { fsGsapScramble: JSON.stringify({ text: 'READY' }), fsGsapPlugins: 'ScrambleTextPlugin' }),
                add('real-text', { fsGsapText: JSON.stringify({ text: 'Ready' }), fsGsapPlugins: 'TextPlugin' }),
                add('real-draw', { fsGsapDraw: JSON.stringify({ from: '0%', to: '100%' }), fsGsapPlugins: 'DrawSVGPlugin' }),
                add('real-morph', { fsGsapMorph: JSON.stringify({ shape: '#next-shape' }), fsGsapPlugins: 'MorphSVGPlugin' }),
                add('real-motion-path', { fsGsapMotionPath: JSON.stringify({ motionPath: { path: '#motion-path' } }), fsGsapPlugins: 'MotionPathPlugin' }),
                add('real-magnetic', { fsGsapMagnetic: JSON.stringify({ strength: 0.2 }) }),
                add('real-custom-ease', { fsGsapCustomEase: JSON.stringify({ name: 'brand-ease', path: 'M0,0 C0.5,0 0.5,1 1,1' }), fsGsapPlugins: 'CustomEase' }),
                add('real-custom-effect', { fsGsapEffect: 'test-effect', fsGsapOptions: JSON.stringify({ marker: 1 }) }),
                add('real-flip', { fsGsapFlip: JSON.stringify({ targets: ':scope > span' }), fsGsapPlugins: 'Flip' }),
              ];
              window.FaststrapGsap.register('test-effect', (el, options, context) => {
                if (options.marker !== 1) throw new Error('custom effect options were lost');
                return () => { window.__fsTestStats.customEffectCleanups = (window.__fsTestStats.customEffectCleanups || 0) + 1; };
              });
              window.FaststrapGsap.flipCapture(document.querySelector('#real-flip'));
              helperNodes.forEach(el => window.FaststrapGsap.init(el));
              window.__fsTestStats.helperMounts = helperNodes.map(el => [el.id, el.dataset.fsGsapInit === 'true']);
              window.__fsTestStats.flipPlayed = window.__fsFlipStats.played;
              window.__fsTestStats.customEaseCreated = window.CustomEase.created;
            }"""
            )
            assert all(
                mounted
                for _name, mounted in page.evaluate("() => window.__fsTestStats.helperMounts")
            )
            assert page.evaluate("() => window.__fsTestStats.flipPlayed") == 1
            assert page.evaluate("() => window.__fsTestStats.customEaseCreated") == 1
            page.evaluate(
                "() => window.FaststrapGsap.destroy(document.querySelector('#real-custom-effect'))"
            )
            assert page.evaluate("() => window.__fsTestStats.customEffectCleanups") == 1
            before_reduced = page.evaluate("() => window.__fsTestStats.tweens")
            page.emulate_media(reduced_motion="reduce")
            page.evaluate(
                """() => {
              const el = document.createElement('div');
              el.id = 'reduced-motion';
              el.dataset.fsGsap = 'fade';
              el.style.opacity = '0';
              document.body.appendChild(el);
              window.FaststrapGsap.init(el);
              window.__fsTestStats.reducedVisible = getComputedStyle(el).opacity !== '0';
              window.__fsTestStats.reducedMountedWithoutTween = el.dataset.fsGsapInit === 'true';
              const malformed = document.createElement('div');
              malformed.id = 'malformed-motion';
              malformed.dataset.fsGsap = 'fade';
              malformed.dataset.fsGsapVars = '{';
              document.body.appendChild(malformed);
              window.FaststrapGsap.init(malformed);
              window.__fsTestStats.malformedStillMounted = malformed.dataset.fsGsapInit === 'true';
            }"""
            )
            assert page.evaluate("() => window.__fsTestStats.tweens") == before_reduced
            assert page.evaluate("() => window.__fsTestStats.reducedVisible") is True
            assert page.evaluate("() => window.__fsTestStats.reducedMountedWithoutTween") is True
            assert page.evaluate("() => window.__fsTestStats.malformedStillMounted") is True
            page.emulate_media(reduced_motion="no-preference")
            page.evaluate(
                """() => {
              const root = document.createElement('section');
              const bad = document.createElement('div');
              bad.id = 'throwing-effect';
              bad.dataset.fsGsapEffect = 'throws';
              bad.textContent = 'Still visible';
              const good = document.createElement('div');
              good.id = 'valid-neighbor';
              good.dataset.fsGsap = 'fade';
              good.textContent = 'Neighbor runs';
              root.append(bad, good);
              document.body.appendChild(root);
              window.FaststrapGsap.register('throws', () => { throw new Error('intentional effect failure'); });
              window.FaststrapGsap.init(root);
              window.__fsTestStats.failureIsolation = {
                badVisible: getComputedStyle(bad).visibility !== 'hidden' && bad.textContent === 'Still visible',
                badFailedOpen: bad.dataset.fsGsapInit !== 'true',
                goodMounted: good.dataset.fsGsapInit === 'true'
              };
            }"""
            )
            assert page.evaluate("() => window.__fsTestStats.failureIsolation") == {
                "badVisible": True,
                "badFailedOpen": True,
                "goodMounted": True,
            }
            page.evaluate(
                """() => {
              const gsap = window.gsap;
              const el = document.createElement('div');
              el.id = 'missing-gsap';
              el.dataset.fsGsap = 'fade';
              el.style.opacity = '0';
              document.body.appendChild(el);
              window.gsap = undefined;
              window.FaststrapGsap.init(el);
              window.__fsTestStats.missingGsapVisible = getComputedStyle(el).opacity !== '0';
              window.gsap = gsap;
              window.FaststrapGsap.init(el);
              window.__fsTestStats.gsapRetryMounted = el.dataset.fsGsapInit === 'true';
            }"""
            )
            assert page.evaluate("() => window.__fsTestStats.missingGsapVisible") is True
            assert page.evaluate("() => window.__fsTestStats.gsapRetryMounted") is True
            no_js = browser.new_context(java_script_enabled=False)
            no_js_page = no_js.new_page()
            no_js_page.goto(base_url + "/", wait_until="networkidle", timeout=15000)
            assert no_js_page.locator("#hero-title").inner_text() == "Motion Ready"
            assert (
                no_js_page.locator("#hero-title").evaluate("el => getComputedStyle(el).opacity")
                == "1"
            )
            no_js.close()
            csp_page = ctx.new_page()
            csp_console: list[str] = []
            csp_page.on("console", lambda msg: csp_console.append(msg.text))
            csp_response = csp_page.goto(base_url + "/csp", wait_until="load", timeout=15000)
            assert csp_response is not None
            assert csp_response.headers.get("content-security-policy", "").startswith(
                "default-src 'self'"
            )
            csp_page.wait_for_function(
                "() => document.querySelector('#csp-motion')?.dataset?.fsGsapInit === 'true'"
            )
            assert not any("Refused to execute inline script" in msg for msg in csp_console)
            assert not errors
            ctx.close()
            browser.close()
    finally:
        proc.terminate()
