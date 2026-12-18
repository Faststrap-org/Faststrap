# Scroll and interaction recipes

This page shows the main browser-driven patterns. The markup and content are still rendered by FastHTML; motion enhances those elements after load. The examples assume the app has one `add_gsap()` call configured with the union of plugins used across routes.

## Scroll reveal and batch

```python
from fasthtml.common import Div, H2, P
from faststrap import Gsap

Div(
    H2("A section enters as it reaches the reader", **Gsap.on_scroll("fade-up")),
    P("Keep this copy useful when animation is unavailable."),
)

Div(
    *(Div(title) for title in ["One", "Two", "Three"]),
    **Gsap.scroll_batch(selector="> *", stagger=0.1),
)
```

Configure `add_gsap(app, plugins=("ScrollTrigger",))` once during app setup. `on_scroll` creates a per-element trigger; `scroll_batch` creates one batch for matching children. Use `start`, `end`, `scrub`, and `pin` only when scroll position is part of the interaction. Pinned sections need enough content and a tested small-screen layout. When application code changes page geometry after load, call `FaststrapGsap.refresh()` from an external script.

## Text and accessible splitting

```python
from fasthtml.common import H1
from faststrap import Gsap

H1("Small details, clearly introduced", **Gsap.split_attrs(by="words", stagger=0.04))
```

Add `SplitText` to app setup. The runtime asks SplitText to maintain accessible text and sets a full-text label when the heading has no interactive descendants. Live screen-reader behavior still needs assistive-technology review. `scramble_text()` and `type_text()` update text content; they do not render HTML. Keep the server-rendered text understandable and avoid making the animation the only way to discover it.

`type_text()` also accepts `scroll=Scroll(...)` to start its text update at a ScrollTrigger boundary. This opts the element into the ScrollTrigger plugin. The server-rendered final text remains available when motion is disabled.

## SVG drawing, morphing, and paths

```python
from fasthtml.common import Div
from fasthtml.svg import Path, Svg
from faststrap import Gsap

Div(
    Svg(Path(d="M0 20 L20 0 L40 20", stroke="currentColor", fill="none"),
        width="40", height="24", **Gsap.draw_svg()),
    Svg(
        Path(d="M0 0 L20 0 L20 20 Z", **Gsap.morph_svg("#target-shape")),
        Path(d="M0 0 L20 10 L0 20 Z", id="target-shape"),
        width="24", height="24",
    ),
)
```

Load `DrawSVGPlugin` and `MorphSVGPlugin` explicitly. The source shape for morphing must be a supported SVG shape/path and compatible with its target; keep an intelligible static SVG if the plugin is unavailable. `motion_path(path=...)` accepts a path selector or JSON-compatible coordinate points and requires `MotionPathPlugin`. These three helpers have real-engine Chromium playback checks, but the plugin-specific examples have not had a broad browser/device visual review.

## Keyboard-operable dragging

```python
from fasthtml.common import Div
from faststrap import Gsap

Div("Move with pointer or arrow keys", tabindex="0", **Gsap.draggable(drag_type="x", keyboard_step=20))
```

Load `Draggable`; include `InertiaPlugin` as well when `inertia=True`. Keep the item focusable and provide a visible state or equivalent controls so pointer movement is not the only interaction path. `magnetic()` is pointer-oriented and needs a separate non-pointer equivalent where it affects access to a control.

## FLIP after a state change

FLIP needs a before-state capture before your code changes layout, followed by `FaststrapGsap.init()` after the new state is in the DOM. The runtime's HTMX bridge performs ownership and cleanup for supported swaps; for non-HTMX changes, use the browser API from an external script and load `Flip`. See the working variant/cart and HTMX patterns in `examples/motion_demos/04_ecommerce/` and `12_htmx_content/`.

## Example gallery and evidence boundary

Run `python examples/motion_demos/gallery.py` from the repository root to list and launch the fourteen examples. Each app has a focused README. The local browser suite checks selected routes, widths, reduced-motion/no-JavaScript rendering, and DEMO-12 lifecycle behavior. It is not a full visual design, screen-reader, physical-device, or every-demo-interaction audit.
