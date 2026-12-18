# GSAP Plugins and Assets

Faststrap helpers add required plugin names to the generated element metadata. They do **not** fetch plugin scripts. `add_gsap()` cannot inspect route output, so the app must list the plugins it uses.

## Helper-to-plugin matrix

| Plugin name for `add_gsap` | Faststrap helper/API | Notes |
|---|---|---|
| `ScrollTrigger` | `on_scroll`, `scroll_batch`, `GsapTimeline(scroll=...)`, `split_attrs(scroll=...)`, `draw_svg(scroll=...)`, `morph_svg(scroll=...)`, `motion_path(scroll=...)`, `scroll_smoother` | `scroll_smoother` also needs `ScrollSmoother` |
| `ScrollToPlugin` | `scroll_to` | Selector or numeric Y target |
| `SplitText` | `split_attrs` | Use `by="chars"`, `"words"`, `"lines"`, or a comma-separated combination |
| `ScrambleTextPlugin` | `scramble_text` | Helper writes final text using text content, not HTML |
| `TextPlugin` | Browser-side GSAP plugin API | `Gsap.type_text()` uses Faststrap's textContent-only counter tween and does not require TextPlugin; TextPlugin remains available for custom browser effects. |
| `DrawSVGPlugin` | `draw_svg` | Requires SVG stroke markup suitable for DrawSVG |
| `MorphSVGPlugin` | `morph_svg` | Target paths/shapes need to be compatible with MorphSVG |
| `MotionPathPlugin` | `motion_path` | Accepts a selector path or coordinate points |
| `CustomEase` | `custom_ease` | `Gsap.effect` may also declare it through `plugins=` |
| `Flip` | `flip`, `FaststrapGsap.flipCapture()` | Capture state before mutating the DOM, then allow the runtime to play the next state |
| `Draggable` | `draggable` | `inertia=True` also requires `InertiaPlugin` |
| `InertiaPlugin` | `draggable(inertia=True)` | Include together with `Draggable` |
| `Observer` | `observer` | Dispatches configured direction events |
| `ScrollSmoother` | `scroll_smoother` | Also requests `ScrollTrigger`; native scrolling remains the default |
| `GSDevTools` | `GsapTimeline(dev_tools=True)` | Development tool; interactive scrubber UX is not fully verified |
| `Physics2DPlugin`, `PhysicsPropsPlugin` | Browser-side custom effects via `FaststrapGsap.register()` | Registry only; no dedicated declarative Python physics helper |
| `CustomBounce`, `CustomWiggle`, `EasePack` | Browser-side plugin API | Registry only; use GSAP's browser API after loading the selected plugin |
| `MotionPathHelper` | Browser-side GSAP development API | Registry only; interactive editing workflow is not fully verified |

Faststrap also rejects `CSSRulePlugin` and `EaselPlugin`; `PixiPlugin` is deferred. These are not supported by the current integration.

## Load the required files

```python
add_gsap(app, plugins=("ScrollTrigger", "SplitText", "Flip"))
```

Use one setup call containing the union of plugins used by the app. For example, an app using `scroll_smoother`, `draggable(inertia=True)`, and `split_attrs()` needs `("ScrollTrigger", "ScrollSmoother", "Draggable", "InertiaPlugin", "SplitText")`.

If a required plugin is missing at mount time, Faststrap warns and leaves that element visible without running its motion. It does not dynamically download plugins based on HTML metadata.

## CDN and self-hosting

By default, Faststrap loads its pinned GSAP core and selected plugin files from jsDelivr. `asset_base` should point to a directory containing `gsap.min.js` and the selected plugin filenames from the same GSAP distribution:

```python
add_gsap(
    app,
    asset_base="/static/vendor/gsap",
    plugins=("ScrollTrigger", "SplitText"),
)
```

`gsap_assets()` returns the script tags without mutating app headers. Its options are `version`, `cdn_url`, `include_init`, `defer`, `plugins`, `asset_base`, and `static_url`. If you override `cdn_url` or `version`, make sure the plugin URLs refer to the same compatible distribution. If `include_init=False`, you are responsible for loading/invoking Faststrap's runtime yourself.

The Python extra `faststrap[gsap]` is currently empty: browser assets are not installed with pip. Self-host all permitted core/plugin files and the Faststrap `static/js/faststrap-gsap.js` runtime according to your deployment and CSP policy.

## Licensing

GSAP distribution and plugin terms can change. Review the [current official GSAP license](https://gsap.com/community/standard-license/) for the exact plugins and deployment model you intend to use. Faststrap does not bundle GSAP or grant rights to redistribute third-party GSAP files. This page is technical setup guidance, not legal advice.

## Verification boundary

The repository contains a real-engine Chromium gate for many registered plugin assets, but registry-load checks are not equivalent to complete plugin workflow verification. In particular, treat GSDevTools and MotionPathHelper as development-oriented. The package's public docs will identify each verified example; internal audit ledgers are not a substitute for those user-facing limits.
