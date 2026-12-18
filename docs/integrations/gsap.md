# GSAP Motion

Faststrap Motion is an **optional, experimental integration** for composing GSAP animations from FastHTML/Python. It adds Python helpers, timeline markup, an external browser runtime, and HTMX-aware mounting/cleanup. It does not wrap every GSAP feature, and plugins must be selected explicitly.

## Choose the right motion tool

| Use | Choose |
|---|---|
| A standard fade, slide, hover, spinner, shimmer, or other fixed effect | Faststrap `Fx` / CSS effects: no GSAP runtime or plugin assets |
| Custom tween properties, adjustable timing, reusable sequences, scroll triggers, or GSAP plugins | GSAP Motion |
| A visual result that looks like a preset but needs no sequencing or runtime control | Prefer `Fx`; do not apply both systems to the same element for the same effect |

Motion is progressive enhancement: render meaningful content on the server, keep it usable without JavaScript, and never rely on animation to communicate essential information. The runtime skips motion when `prefers-reduced-motion: reduce` is active and reveals text/ScrambleText final text where configured.

## Start here

1. [Quick start](gsap/quickstart.md) — install, app setup, first tween, plugin loading, and expected fallback.
2. [Timelines](gsap/timelines.md) — sequence, overlap, labels, nested timelines, controls, and completion events.
3. [Plugin and helper matrix](gsap/plugins.md) — exact script names and which helper requires each plugin.
4. [Browser runtime](gsap/runtime.md) — HTMX lifecycle, custom effects, cleanup, CSP, deployment and troubleshooting.
5. [API reference](gsap/api-reference.md) — public Python and JavaScript symbols, signatures, maturity and source links.

The repository's `examples/motion_demos/` directory has three flagship applications and eleven runnable recipes. Each example needs to be read with its stated plugin list and verification boundary.

## Important limits before adopting it

- Most advanced helpers and timeline data types currently carry Faststrap's `@experimental` marker. Their signatures may change before a stable API promise is made.
- `add_gsap(app)` loads core GSAP and Faststrap's runtime. It does not inspect your rendered page or infer which plugins its helpers need. Pass plugin names explicitly.
- Faststrap serializes Python options to JSON in HTML data attributes. Python functions/callbacks cannot be passed through those attributes; use a browser-side custom effect for function-valued GSAP behavior.
- Plugin registry support means the asset can be requested; it does not mean every plugin has a dedicated Python helper or has identical production-readiness evidence.
- The repository's old RM test counts refer to earlier working-tree snapshots. The release-readiness plan and API coverage ledger are internal engineering records, not part of this public guide or a release approval.

## License and deployment

The integration defaults to a pinned CDN asset. You may self-host matching GSAP and plugin files with `asset_base=`. Check GSAP's [current license terms](https://gsap.com/community/standard-license/) for your use case before deployment; this page does not replace legal advice or a review of the current terms. See [plugins and assets](gsap/plugins.md#licensing) for setup details.
