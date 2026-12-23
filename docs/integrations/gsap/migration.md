# Motion migration and adoption

## From Faststrap v0.10.3

Faststrap v0.11.1 includes the GSAP 3.15.1 integration, timeline DSL, managed external runtime, and motion examples. Treat this as an optional feature set; keep existing `Fx` effects when they meet the need.

Install with `pip install faststrap==0.11.1` or use the version your application pins. Python code imports from `faststrap`; browser GSAP core and plugin files are loaded separately by `add_gsap()` or `gsap_assets()`.

## Choose between `Fx` and GSAP

| Situation | Keep/use | Why |
|---|---|---|
| Fixed fade, slide, shimmer, or similar effect | `Fx` CSS effect | No GSAP download or browser lifecycle |
| Runtime-controlled duration, custom properties, sequence, scroll, plugins, or dynamic DOM | GSAP Motion | Timeline and plugin behavior with managed cleanup |
| Existing `Fx` element needs timeline sequencing | Move that element to GSAP deliberately | Avoid two systems writing the same transform/opacity |

There is no automatic conversion required. For example, replace an existing `cls=Fx.slide_up` with `**Gsap.fade_up_attrs(duration=0.5)` only when configurable GSAP behavior is needed. Remove the old `Fx` declaration from that element so both systems do not animate it simultaneously.

## Compatibility and stability

The integration is optional and does not add Python runtime dependencies. Faststrap v0.11.1 pins its default CDN URLs to GSAP 3.15.1, and advanced helpers currently marked `@experimental` may change. Use the matching core/plugin distribution, pass plugin names to one `add_gsap()` call, and keep server-rendered content usable without scripts. Review the [API reference](api-reference.md), [plugin matrix](plugins.md), and [runtime guide](runtime.md) for current behavior and known limits.

## Before upgrading a production app

1. Pin the selected published Faststrap version in a staging environment.
2. Confirm the complete plugin list for every enabled route and deployment asset/CSP configuration.
3. Exercise app-specific HTMX swaps, navigation, scroll pins, keyboard interactions, and `prefers-reduced-motion` behavior.
4. Keep `Fx` for fixed effects and remove only those declarations that conflict with GSAP on the same element.
5. Run your app's own visual, assistive-technology, and mobile-device checks before enabling new motion on production routes.
