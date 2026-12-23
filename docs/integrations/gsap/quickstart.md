# GSAP Motion Quick Start

This guide creates one entrance tween. GSAP is optional: the app still starts and its HTML remains visible if you do not configure animation assets.

## 1. Install Faststrap

```bash
pip install faststrap
```

The `faststrap[gsap]` extra is currently empty. You do not need it for the Python integration. The browser loads the pinned GSAP files separately, by CDN by default.

## 2. Add assets to the FastHTML app

```python
from fasthtml.common import FastHTML, H1, Main, P, serve
from faststrap import Gsap, add_bootstrap, add_gsap

app = FastHTML()
add_bootstrap(app)
add_gsap(app)  # Core GSAP + Faststrap's external runtime.


@app.get("/")
def home():
    return Main(
        H1("A useful page, with a gentle entrance", **Gsap.fade_up_attrs(duration=0.55)),
        P("This text is ordinary server-rendered HTML."),
        cls="container py-5",
    )


serve()
```

Run the file with `python app.py`, then open the local URL printed by FastHTML. `add_gsap()` belongs in app setup, before serving requests. Call it once with the complete plugin list needed by the app.

## 3. Add a plugin only when a helper needs it

For example, `Gsap.on_scroll()` marks its HTML declaration as requiring ScrollTrigger, but it cannot add the ScrollTrigger script to your app header. If your app uses it, put the plugin in the original app setup call:

```python
# In app setup, use this instead of the earlier add_gsap(app) line:
add_gsap(app, plugins=("ScrollTrigger",))


@app.get("/story")
def story():
    return Main(
        H1("A story revealed on entry", **Gsap.on_scroll("fade-up", start="top 85%")),
        cls="container py-5",
    )
```

Do not keep both setup calls in the same app. For a page using more than one plugin, include all of them in the single app setup call, for example `plugins=("ScrollTrigger", "SplitText")`. See the [full plugin matrix](plugins.md) for exact names and helper mappings.

## What to expect

- Without GSAP or a required plugin, the runtime logs a warning and leaves the element visible without running that animation.
- With reduced motion enabled, the runtime skips animation and reveals the content. Text helpers configured with final text reveal that text immediately.
- `Gsap.attrs()` accepts JSON-compatible values in `vars`, `to_vars`, `keyframes`, and `stagger`. Do not pass Python callables; functions do not serialize into HTML.
- The tween helpers and their options are currently experimental. Review the [API reference](api-reference.md) and the current stability labels before treating a signature as stable.

## Common setup problems

| Symptom | Check |
|---|---|
| Content is visible but does not animate | Browser console for a missing GSAP/plugin warning; verify `add_gsap()` and the exact plugin name |
| A helper's markup renders, but a plugin feature does nothing | Add that plugin to `add_gsap(app, plugins=(...))`; helper-generated metadata does not download the script |
| Plugin script returns 404 when self-hosted | Confirm `asset_base` points to the directory containing `gsap.min.js` and the exact plugin filenames from the same GSAP distribution |
| Faststrap static runtime returns 404 | Confirm app static setup and `static_url`; use the Faststrap asset routing described in [Browser runtime](runtime.md) |
| Local HTML works but production does not | Check CSP, CDN access, static paths, deployment network policy and browser console on the deployed origin |

## Next

- [Choose among tween options and presets](api-reference.md)
- [Build a timeline](timelines.md)
- [Self-host assets and understand plugin limits](plugins.md)
