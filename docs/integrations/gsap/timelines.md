# GSAP Timelines

`GsapTimeline()` renders a container plus JSON configuration. Each `Step` targets elements inside that container by default, keeping selectors local to the component. Use a timeline when order, overlap, labels, or playback controls are part of the interaction. The Python timeline API is currently marked experimental.

## A sequence with overlap

```python
from fasthtml.common import Button, Div, H1
from faststrap import GsapTimeline, Label, Step

hero = GsapTimeline(
    H1("Make the sequence readable", cls="hero-title"),
    Div("Then reveal the supporting action", cls="hero-action"),
    steps=[
        Label("intro"),
        Step(".hero-title", preset="fade-up", duration=0.6, at="intro"),
        Step(".hero-action", preset="pop", duration=0.35, at="<0.2"),
    ],
    timeline_id="hero-story",
    defaults={"ease": "power3.out"},
)
```

`at="<0.2"` positions the second step relative to the start of the most recently added animation, with a 0.2 second offset. GSAP position strings and numeric positions are passed through the serialized timeline configuration. A `Label` adds a named position; `NestedTimeline` places child steps at a position in the parent.

## Add playback controls

```python
from fasthtml.common import Button, Div, H1
from faststrap import Gsap, GsapTimeline, Step

story = Div(
    GsapTimeline(
        H1("Controlled sequence", cls="story-title"),
        steps=[Step(".story-title", preset="fade-up", duration=1.0)],
        timeline_id="controlled-story",
        paused=True,
    ),
    Button("Play", type="button", **Gsap.control_attrs("controlled-story", "play")),
    Button("Reverse", type="button", **Gsap.control_attrs("controlled-story", "reverse")),
)
```

Controls target a timeline by its `timeline_id`. Supported actions are `play`, `pause`, `resume`, `reverse`, `restart`, `seek`, `progress`, and `timeScale`. Actions that take a value use `value=`; refer to the API reference for the exact accepted form. `control_attrs()` is currently marked experimental.

## Nested timelines and defaults

```python
from faststrap import GsapTimeline, Label, NestedTimeline, Step

sequence = GsapTimeline(
    steps=[
        Label("begin"),
        Step(".title", "fade-up", duration=0.6, at="begin"),
        NestedTimeline(
            steps=[Step(".detail", "fade", duration=0.3), Step(".button", "pop")],
            defaults={"ease": "power2.out"},
            repeat=1,
            at="<0.15",
        ),
    ],
    defaults={"ease": "power3.out"},
)
```

Each `Step` supports `target`, optional `preset`, `method`, `vars`, `to_vars`, `keyframes`, `duration`, `delay`, `ease`, `stagger`, `at`, `label`, and `scope`. `scope="component"` is the default; `scope="global"` deliberately searches outside the timeline container and should be used sparingly.

## Completion events

Python callbacks cannot be serialized into the timeline's HTML. Instead, set `on_complete_event="my:animation:done"`. On completion the runtime dispatches that bubbling custom event from the timeline root, with `event.detail.element` and `event.detail.id`; it also emits `fs:gsap:complete`. Bind application event handlers in your external JavaScript file to remain compatible with strict Content Security Policy.

## Scroll-controlled timelines

Pass a `Scroll(...)` configuration to `GsapTimeline(scroll=...)`; this automatically adds ScrollTrigger to the timeline element's required-plugin metadata. You must still include `"ScrollTrigger"` in the app's `add_gsap(..., plugins=(...))` call so the script is loaded. `Scroll` controls trigger, start/end, scrub, pin, snap, toggle actions, markers, pin spacing, horizontal mode, container animation and scroller.

## Reduced motion and content

The server-rendered children must make sense without JavaScript. Under `prefers-reduced-motion: reduce`, the runtime reveals the timeline root and does not require the sequence to finish before the content is usable. Do not hide required text, status, or controls behind a timeline.

See `examples/motion_demos/13_timeline_showcase/` in the source repository for the interactive timeline lab. Its local browser evidence does not replace accessibility review with assistive technology.
