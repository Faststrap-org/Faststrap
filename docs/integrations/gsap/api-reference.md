# GSAP Motion API Reference

The Faststrap Python API is an ergonomic layer over selected GSAP behavior, not a complete Python mirror of GSAP. All declarations become HTML attributes/configuration and are consumed by the browser runtime. Options stored in JSON must be JSON-compatible; do not pass Python functions.

Many helpers below are currently marked `@experimental`. That means Faststrap may change their signatures or behavior. Check each helper's current maturity label before relying on a stable contract.

## Setup and assets

```python
gsap_assets(*, version=GSAP_VERSION, cdn_url=None, include_init=True,
            defer=True, plugins=(), asset_base=None, static_url="/static")
add_gsap(app, *, version=GSAP_VERSION, cdn_url=None, include_init=True,
         defer=True, plugins=(), asset_base=None, static_url="/static")
```

`gsap_assets()` returns script tags; `add_gsap()` appends them to app headers. Both accept an explicit plugin sequence. `add_gsap()` is a no-op for an identical repeated configuration. If called again with new plugins/configuration, it warns and appends new plugin scripts using the original app's CDN/version/asset settings; prefer one complete setup call.

## `Gsap.attrs()` and presets

```python
Gsap.attrs(
    preset="fade-up", *, duration=None, delay=None, ease=None, stagger=None,
    method="from", vars=None, to_vars=None, keyframes=None, repeat=None,
    yoyo=None, mobile=None, timeline_id=None, trigger="load", **html_attrs,
)
```

Supported presets are `fade`, `fade-up`, `fade-down`, `slide-left`, `slide-right`, `scale`, and `pop`. The same values are available as class constants such as `Gsap.pop`. Named shortcuts are `fade_attrs`, `fade_up_attrs`, `fade_down_attrs`, `slide_left_attrs`, `slide_right_attrs`, `scale_attrs`, and `pop_attrs`.

`method` is `from`, `to`, `fromTo`, or `set`. For `fromTo`, place starting values in `vars` and ending values in `to_vars`. `vars`, `to_vars`, `keyframes`, and object-form `stagger` are JSON-serialized. `mobile` accepts `"full"`, `"simple"`, `"off"`, booleans, or `None`; `trigger` accepts `load`, `hover`, `click`, `focus`, or `in-view`. Numeric duration and delay must be nonnegative.

Other tween helpers:

| Helper | Purpose / notable options |
|---|---|
| `stagger_attrs(preset="fade-up", *, stagger=0.08, **attrs)` | Reveal matching children in sequence; `stagger` may be numeric or GSAP stagger configuration. |
| `effect(name, *, options=None, plugins=(), mobile=None, **attrs)` | Bind to a browser effect registered with `FaststrapGsap.register()`. Experimental. |
| `custom_ease(name, path, **attrs)` | Create a CustomEase from an SVG path string; requires `CustomEase`. Experimental. |
| `on_hover(preset="pop", **attrs)` / `on_click(...)` / `on_focus(...)` | Trigger a preset on the corresponding event. Experimental. |
| `merge(*attr_dicts)` | Merge FastHTML/GSAP attributes and plugin requirements; supports one primary motion declaration plus the magnetic enhancer. Conflicting primary declarations raise `ValueError`. Experimental. |

## Scroll helpers

| Helper | Required plugin | Key options |
|---|---|---|
| `on_scroll(preset="fade-up", *, start="top 85%", end=None, scrub=False, pin=False, once=True, toggle_actions="play none none none", markers=False, container_animation=None, mobile=None, duration=None, delay=None, ease=None, vars=None, **attrs)` | ScrollTrigger | One element scroll reveal/scrub. Experimental. |
| `scroll_batch(selector="> *", *, preset="fade-up", start="top 85%", interval=0.1, batch_max=None, stagger=0.08, once=True, duration=0.45, ease="power2.out", mobile=None, **attrs)` | ScrollTrigger | Batch reveal for repeated children. Experimental. |
| `scroll_to(target, *, duration=0.8, offset_y=0, ease="power2.inOut", auto_kill=True, **attrs)` | ScrollToPlugin | Button/link action to a selector or numeric vertical position. Experimental. |
| `scroll_smoother(*, smooth=1.2, effects=True, content="#smooth-content", wrapper=None, **attrs)` | ScrollTrigger + ScrollSmoother | Optional site-level smoothing; native scrolling is default. Experimental. |

`Scroll` is an experimental data class accepted by timeline and plugin helpers: `trigger=None`, `start="top 85%"`, `end=None`, `scrub=False`, `pin=False`, `snap=None`, `toggle_actions="play none none none"`, `once=False`, `markers=False`, `pin_spacing=True`, `horizontal=False`, `container_animation=None`, and `scroller=None`.

## Text, SVG, path and interaction helpers

See the [plugin matrix](plugins.md) for which scripts each helper requires.

| Helper | Primary parameters |
|---|---|
| `split_attrs(by="words", *, preset="fade-up", stagger=0.06, duration=0.5, delay=None, ease="power2.out", mask=False, auto_split=True, scroll=None, mobile=None, **attrs)` | SplitText lines/words/chars reveal; supports comma-separated split types. Experimental. |
| `scramble_text(text=None, *, chars="upperAndLowerCase", speed=0.6, duration=0.9, reveal_delay=0.1, delay=None, mobile=None, **attrs)` | ScrambleText reveal; writes text content. Experimental. |
| `type_text(text, *, duration=1.0, delimiter="", speed=None, delay=None, scroll=None, mobile=None, **attrs)` | Text-content typing; writes text only. When supplied, `speed` is characters per second and determines duration; otherwise `duration` applies. Optional `scroll=Scroll(...)` uses ScrollTrigger. Does not require TextPlugin. Experimental. |
| `draw_svg(from_value="0%", to_value="100%", *, duration=1.0, delay=None, ease="power2.inOut", stagger=None, scroll=None, mobile=None, **attrs)` | Draw SVG stroke. Experimental. |
| `morph_svg(target_shape, *, duration=0.8, delay=None, ease="power2.inOut", shape_index=None, scroll=None, mobile=None, **attrs)` | Morph SVG shape. Experimental. |
| `motion_path(path, *, align=None, align_origin=None, auto_rotate=False, start=0.0, end=1.0, duration=2.0, repeat=0, yoyo=False, ease="none", scroll=None, mobile=None, **attrs)` | Animate along a path selector or coordinate list. Experimental. |
| `flip(targets="> *", *, duration=0.5, ease="power2.inOut", stagger=0.04, scale=True, absolute=False, fade=True, mobile=None, **attrs)` | FLIP layout transition; capture state before changing the DOM. Experimental. |
| `draggable(drag_type="x,y", *, bounds=None, inertia=False, edge_resistance=0.65, snap=None, trigger=None, keyboard_step=24, mobile=None, **attrs)` | Draggable; inertia adds `InertiaPlugin`; Arrow keys are supported by the runtime. Experimental. |
| `observer(observe_type="wheel,touch,pointer", *, on_up_event=None, on_down_event=None, on_left_event=None, on_right_event=None, tolerance=10, prevent_default=False, mobile=None, **attrs)` | Observer gesture dispatch. Experimental. |
| `magnetic(strength=0.35, *, duration=0.35, ease="power3.out", **attrs)` | Pointer-following quickTo interaction; provide a non-pointer alternative. Experimental. |
| `quick_setter(prop="x", *, unit="px", **attrs)` | Bind a GSAP quickSetter for high-frequency updates. Experimental. |

## Timelines

See the dedicated [timeline guide](timelines.md) for construction and controls. Public types are experimental:

- `Step(target, preset=None, method="from", vars=None, to_vars=None, keyframes=None, duration=None, delay=None, ease=None, stagger=None, at=None, label=None, scope="component")`.
- `Label(name, at=None)`.
- `NestedTimeline(steps=(), defaults=None, repeat=0, yoyo=False, at=None)`.
- `GsapTimeline(*children, steps, timeline_id=None, defaults=None, repeat=0, repeat_delay=None, yoyo=False, paused=False, reversed=False, time_scale=None, scroll=None, mobile=None, dev_tools=False, on_complete_event=None, **attrs)`.

`GsapPreset` and `MotionPreset` are typing aliases for the seven preset strings. `GsapReveal(*children, preset="fade-up", duration=None, delay=None, ease=None, stagger=None, **attrs)` wraps children; `Motion` is an alias. `Gsap.reveal` and `Gsap.reveal_attrs` are aliases of `Gsap.attrs`.

## Advanced browser APIs

### Timeline controls

`Gsap.control_attrs(timeline_id, action="play", *, value=None, **kwargs)` emits `data-fs-gsap-control`, `data-fs-gsap-target`, and (when supplied) `data-fs-gsap-control-value`. It binds a click handler; for an `<input type="range">`, it reads the current value on each `input` event instead. `timeline_id` must be non-empty and `action` must be one of `play`, `pause`, `resume`, `reverse`, `restart`, `seek`, `progress`, or `timeScale`; unsupported actions raise `ValueError`. The first five actions normally take no value. `seek(value)` accepts a GSAP timeline position (seconds or a label/position string), `progress(value)` accepts a number from 0 to 1, and `timeScale(value)` accepts a numeric playback multiplier. A nonnumeric string is passed through for actions such as `seek`. A control does nothing when its named timeline is not mounted. This helper is experimental.

```python
from fasthtml.common import Button, Input
from faststrap import Gsap

Button("Seek to intro", type="button", **Gsap.control_attrs("story", "seek", value="intro"))
Input(type="range", min="0", max="1", step="0.01", **Gsap.control_attrs("story", "progress"))
```

The [`FaststrapGsap` runtime API](runtime.md) covers `init`, `destroy`, `refresh`, `register`, `get`, `flipCapture`, `utils`, and `defaults`. Physics2D/PhysicsProps and the custom ease families are available through GSAP/browser plugin APIs after explicit asset loading; Faststrap has no dedicated Python declaration for them.

## Validation and stability

Helpers validate supported preset/method/mobile/trigger names and selected numeric constraints; they do not validate every GSAP option or selector against the browser DOM. Runtime configuration is JSON. Consult [plugins and assets](plugins.md) and [runtime lifecycle and fallback](runtime.md) for setup and known boundaries. Experimental markings and per-plugin evidence limits apply throughout this reference.
