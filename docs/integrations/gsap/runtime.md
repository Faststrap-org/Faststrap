# Browser Runtime and Lifecycle

Faststrap serves `static/js/faststrap-gsap.js` as an external JavaScript file. The runtime scans the initial document, manages mounted animations, and listens for supported HTMX swap/history events. It is optional; without the runtime, server-rendered markup remains present.

## Runtime API

The integration exposes `window.FaststrapGsap`:

| Method | Behavior |
|---|---|
| `init(root=document)` | Mount declarations on `root` and its descendants; a matching root itself is included. Repeated mounting is guarded. |
| `destroy(root=document)` | Kill Faststrap-owned contexts/animations/listeners for declarations inside the root and remove their mount markers for safe remount. |
| `refresh()` | Coalesces a `ScrollTrigger.refresh()` call to an animation frame when ScrollTrigger is present. |
| `get(id)` | Returns the named timeline/instance, or `null` when it is not registered. |
| `register(name, factory)` | Registers a browser-side custom effect. Factory receives `(element, parsedOptions, gsapContext)` and may return an animation-like object or a cleanup function. |
| `flipCapture(root=document)` | Captures current Flip state for declared roots before application code mutates the DOM. |
| `utils()` | Returns `gsap.utils` when GSAP is loaded, otherwise `null`. |
| `defaults(vars)` | Calls `gsap.defaults(vars)` when GSAP is loaded, otherwise `null`; setting defaults affects GSAP globally. |

These runtime methods are browser APIs. They are not Python callbacks and must be called from your external JavaScript module after the runtime and GSAP are available.

## Custom effect

Register the effect before its declaration is initialized. Keep this code in an external JS file for strict CSP deployments:

```javascript
window.FaststrapGsap.register('pulse-once', (element, options, context) => {
  const tween = window.gsap.to(element, {
    scale: options.scale ?? 1.05,
    duration: 0.2,
    yoyo: true,
    repeat: 1,
  });
  return () => tween.kill();
});
```

Then declare it in Python:

```python
Gsap.effect("pulse-once", options={"scale": 1.04})
```

Use `add_gsap(app)` to load core GSAP, or include any plugin the custom effect requires in `add_gsap(app, plugins=(...))` and in `Gsap.effect(..., plugins=(...))`. The returned cleanup function is called when Faststrap destroys that element. The `context` is the element's GSAP context; use it to scope work that should be reverted with the element.

## HTMX lifecycle

The runtime listens for supported HTMX 2/4 swap, out-of-band swap and history events. It destroys outgoing element resources and initializes inserted content. Append-style swaps preserve existing content; declined swaps and sibling-position swaps do not destroy the target. Before an HTMX 2 history snapshot, Faststrap temporarily removes its internal mount markers from the snapshot element and restores them on the live page on the next task, without replaying its animations. If application code changes layout outside those events (for example, after an image/font load), call `FaststrapGsap.refresh()` when scroll positions need recalculation.

The exact behavior depends on the HTMX version and swap style. The repository has automated browser coverage for selected replacement, append, OOB and history flows; physical-device and every application-specific history/cache pattern are not implied by that coverage. See the active API ledger for the tested matrix.

## Reduced motion and failure behavior

When reduced motion is requested, animations are skipped and content is revealed. The runtime also reveals content when GSAP or a required plugin is unavailable, when declaration JSON is malformed, or when mounting throws. Load-triggered animations have a bounded visibility failsafe; ScrollTrigger and paused timelines keep their configured start state until activation. For in-view effects, content remains visible until the runtime starts the animation, so a small visual change can occur at trigger time. Do not add CSS that permanently hides essential content while waiting for JavaScript.

`Draggable` can provide an Arrow-key interaction path through its `keyboard_step` option. Other pointer-only effects, such as `magnetic`, need an equivalent non-pointer way to access the action or information. Motion itself must not carry meaning.

## Content Security Policy

The Faststrap runtime is an external file and does not use `eval` or `new Function`. Keep your own custom-effect code external too. Your CSP must allow the selected CDN or self-hosted script origin, and your deployment must serve the Faststrap runtime asset at the configured `static_url`. A browser test verifies real GSAP animation with `script-src 'self'` and `style-src 'self'`, without `unsafe-inline`; keep your actual directives aligned with the script origins you use.

## Troubleshooting checklist

1. Inspect the browser console for `FaststrapGsap` warnings.
2. Confirm the GSAP core script loads before the Faststrap runtime and that each required plugin script loads before an element mounts.
3. Confirm `add_gsap()` is called once with the full plugin set; a later configuration change warns and does not replace the original CDN/version settings.
4. Check selectors against the rendered DOM and timeline container scope.
5. Verify the page with reduced motion enabled and JavaScript disabled; essential content must remain available.
6. For self-hosted files, check exact filenames, version consistency, MIME types and CSP/network errors.
