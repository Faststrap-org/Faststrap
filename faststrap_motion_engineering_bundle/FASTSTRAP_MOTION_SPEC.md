# Faststrap Motion

## Complete GSAP Integration & Capability Contract (v2)



**Status:** Merged engineering contract (v2 — GPT architecture + Claude acceptance IDs)

**Priority:** GSAP integration maturity

**Out of scope:** Expanding Three.js or introducing another animation engine

**Traceability:** Every requirement carries a stable ID (`L-*`, `R-*`, `A-*`, `C-*`, `P-*`, `W-*`, `Q-*`, `T-*`). Both Builder and Validator MUST report each in-scope ID as **pass**, **fail**, or **not verified** with evidence.



---



## 1. Mission



Build a mature, reliable, Python-first interface to GSAP that allows Faststrap developers to create polished production websites—from simple reveal effects to coordinated timelines, scroll-driven storytelling, text effects, layout transitions, and interactive motion.



Faststrap Motion should feel native to Faststrap and FastHTML. It should reduce repetitive JavaScript without hiding GSAP's power or inventing a restrictive parallel animation language.



### Success criteria



A developer should be able to:



- Add a tasteful entrance or interaction animation with a concise Python API.

- Compose precise multi-step motion with timelines.

- Use advanced GSAP features without leaving the Faststrap ecosystem.

- Use HTMX to replace or append content without broken or duplicated animations.

- Respect reduced-motion preferences and clean up animations when content is removed.

- Ship without React, a bundler, or a mandatory JavaScript toolchain.



## 2. Scope and non-goals



### In scope



- GSAP core: tweens, timelines, stagger, keyframes, callbacks, eases, utilities.

- ScrollTrigger, ScrollToPlugin, and optional ScrollSmoother.

- SplitText, ScrambleText, and TextPlugin.

- DrawSVG, MorphSVG, MotionPath, and MotionPathHelper where licensing and availability permit.

- Flip, Draggable, InertiaPlugin, and Observer.

- Physics2DPlugin and PhysicsPropsPlugin for stylized animation effects.

- Faststrap presets and declarative Python configuration.

- Selective plugin loading, lifecycle management, HTMX support, accessibility, tests, examples, and documentation.



### Explicitly out of scope



- Expanding or redesigning the existing Three.js integration.

- Building a physics-accurate scientific simulation engine.

- Replacing GSAP with another animation library.

- A visual no-code animation editor.

- Requiring React, Vue, Svelte, Tailwind, shadcn, or a Node build pipeline.

- Rewriting unrelated Faststrap components or changing framework design conventions.



Three.js remains frozen at its current state for this initiative. Do not let optional future simulation ambitions expand the GSAP scope.



## 3. Existing integration: preserve, inspect, then improve



The prior repository review identified the following existing surface. The audit must confirm every item against the current checkout before relying on it:



- `src/faststrap/integrations/gsap.py`

- `GSAP_VERSION` and `GSAP_CDN_URL`

- `GsapPreset`, `MotionPreset`, `Gsap`, `GsapReveal`, and `Motion`

- `gsap_assets()` and `add_gsap()`

- Seven reveal presets

- Configurable duration, delay, easing, and stagger

- Data-attribute-based browser initialization

- Reduced-motion awareness

- HTMX `afterSwap` integration

- Idempotent app registration

- GSAP CDN loading; previously observed pin was `3.12.5`



Potential lifecycle defect previously identified: an initializer using only `scope.querySelectorAll(...)` does not include `scope` itself. An HTMX-inserted root element carrying an animation declaration can therefore be missed. Verify this with a regression test before changing the implementation.



Preserve names, signatures, import paths, and observable behaviour unless the audit proves they are broken or an approved migration says otherwise. Add deprecation paths rather than silently breaking users.



## 4. Product and API design principles



1. **Python-first, not Python-only.** Python creates markup and configuration; the browser executes GSAP.

2. **GSAP-native concepts.** Do not create a competing animation abstraction that cannot express GSAP.

3. **Three access levels:**

   - Convenience presets/components for common cases.

   - Declarative Python APIs for timelines, scroll triggers, text, and interaction.

   - Explicit JavaScript escape hatch for advanced or newly released GSAP capabilities.

4. **Progressive enhancement.** Content must remain readable and usable if scripts fail or animations are disabled.

5. **Optional integration.** Applications not using motion should not pay for unnecessary assets or runtime work.

6. **Selective loading.** Load only core and the plugins actually requested.

7. **Lifecycle correctness.** Every created animation/trigger must have an owner and a cleanup path.

8. **Accessibility by default.** Reduced motion, focus, keyboard, and semantic content must be considered.

9. **No hidden global side effects.** Avoid uncontrolled global selectors, duplicate listeners, or repeated plugin registration.

10. **Backward compatibility.** Existing Faststrap motion APIs remain supported unless an explicit versioned breaking change is approved.



## 5. Architecture



Use the current repository conventions after the audit. The following is a conceptual separation, not an instruction to create these exact files blindly.



### Python layer



Responsibilities:



- Typed configuration objects and validation.

- Public FastHTML-friendly components/helpers.

- Safe serialization of configuration to HTML attributes or JSON script data.

- Asset and plugin registration.

- App-level opt-in and integration setup.

- Public exports and documentation.



Potential logical modules:



- `integrations/gsap.py`: backwards-compatible facade and registration.

- `integrations/motion/config.py`: validated configuration and serialization.

- `integrations/motion/presets.py`: named presets.

- `integrations/motion/timeline.py`: timeline declarations.

- `integrations/motion/scroll.py`: scroll declarations.

- `integrations/motion/plugins.py`: plugin registry and asset selection.



Do not split modules merely to match this list. Follow the actual project size and style.



### Browser runtime (CSP-Safe External Asset)



The browser runtime MUST live in an external, versioned static asset (`src/faststrap/static/js/faststrap-gsap.js`), served like Faststrap's other scripts (`faststrap-init.js`, `modern-toast.js`, `faststrap-htmx.js`):



- **No Python-generated inline executable JavaScript** (`Script(NotStr(...))` must be replaced).

- **No `eval()`** or dynamically evaluated source (`Q-11`, `A-03`).

- Configuration is passed strictly through validated `data-fs-gsap*` HTML attributes or JSON data.

- Works under a strict Content Security Policy (CSP) that disallows `'unsafe-inline'`.



Responsibilities:



- Resolve declarations and **component-scoped selectors** (`A-04`: selectors in a timeline/step resolve inside their own component, never across the whole page).

- Register only required plugins (`Q-07`).

- Initialize root and descendant elements (`R-01`).

- Build each animation inside its own `gsap.context()` and `gsap.matchMedia()` (`C-06`).

- Maintain ownership of contexts, timelines, ScrollTriggers, observers, and listeners (`R-03`, `R-04`).

- Support initial page load, HTMX 2/4 swaps, OOB swaps, and history restoration (`R-05`, `R-06`).

- Revert or kill resources on replacement/removal without touching unrelated app animations.

- Handle responsive changes, reduced motion, and progressive-enhancement anti-flash (`R-08`..`R-10`).

- Avoid duplicate initialization (`R-02`).



#### Public Browser API (`window.FaststrapGsap`)



`window.FaststrapGsap` MUST expose:



- `init(root)` — mount root and matching descendants idempotently.

- `destroy(root)` — revert owned contexts, ScrollTriggers, SplitText DOM, Draggables, Observers, and listeners within `root`.

- `refresh()` — batched `ScrollTrigger.refresh()`.

- `register(name, factory)` — register custom JS effects (`C-08`), where `factory(element, validatedOptions, context)` runs inside the element's `gsap.context()`.

- `get(id)` — retrieve a named timeline/instance so Python-rendered controls can `play()`, `pause()`, `reverse()`, or `seek()` it.



It MUST emit `fs:gsap:mount`, `fs:gsap:complete`, and `fs:gsap:destroy` DOM events.



The runtime should be small, auditable, and independently testable. Do not add a general-purpose client framework.



### Dependency strategy



- Pin a verified stable GSAP 3 release; do not adopt a beta for production.

- The prior research snapshot identified GSAP `3.15.1` as stable and `4.0.0-beta.6` as beta. Recheck current official release/package metadata before updating.

- Existing repository pin was previously observed as `3.12.5`; audit the actual source and test upgrade compatibility.

- Keep CDN and self-hosted/static-asset options aligned with existing Faststrap asset conventions.

- If using CDN URLs, make version and plugin URL generation deterministic and testable.

- Do not load every plugin globally by default.



## 6. GSAP core capability contract



The Python API should expose generic GSAP-compatible vars instead of adding a Python method for every animatable property.



### Tweens



Support the meaningful GSAP operations:



- `to`

- `from`

- `from_to`

- `set`

- `delayed_call` where appropriate

- Duration, delay, repeat, repeat delay, yoyo, paused, reversed, overwrite, immediate render, and callbacks where safe and useful.

- CSS properties, transforms, SVG attributes, DOM attributes, and generic JavaScript object properties as supported by GSAP.



Do not claim that arbitrary Python objects can be animated in the browser. The targets are browser-side elements or JS objects.



### Timelines



Timelines are first-class, not an afterthought.



Support:



- Ordered sequencing.

- Position parameters and relative offsets.

- Labels and label-relative placement.

- Nested timelines.

- Defaults.

- Staggered children.

- Pause, play, reverse, restart, progress, time scale, and kill/revert semantics where exposed.

- Callback hooks with safe, documented serialization constraints.



Do not reduce a timeline to a list of independent entrance effects. The API must preserve GSAP's sequencing model.



### Stagger and keyframes



Support GSAP's native stagger configuration, including amount/each, from, grid, axis, ease, and repeat where appropriate. Support keyframes and percentage-based sequencing where the public API can represent them without ambiguous serialization.



### Eases and utilities



Expose built-in ease names and allow custom ease expressions only through a clearly documented advanced path. Provide a safe route to GSAP utility methods when needed: distribute, wrap, wrapYoyo, mapRange, normalize, clamp, interpolate, random, snap, pipe, and unitize.



Do not attempt to reimplement GSAP utilities in Python.



### Ticker and performance controls



Expose global ticker controls only where they have a clear Faststrap use case. Avoid encouraging application-wide ticker mutation from individual components. Document lag smoothing and cleanup implications.



## 7. Capability & Plugin Decision Matrix



Every script/capability in GSAP `3.15.1` has an explicit delivery decision (**Helper** = Python API, **Registry** = via `FaststrapGsap.register`, **Dev** = development only, **Excluded** = not shipped, **Deferred** = later stage).



### Core (`C-01`..`C-08`)



| ID | Capability | Delivery | Phase |

|---|---|---|---|

| `C-01` | `to`, `from`, `fromTo`, `set` on transforms, opacity, colours, filters, CSS vars, SVG attrs | Helper | 1–2 |

| `C-02` | Eases, staggers (grid, from-centre), repeat, yoyo, delay | Helper | 2 |

| `C-03` | Keyframes and random values | Helper | 2 |

| `C-04` | **First-class Timelines**: sequencing, position params, labels, nesting, `play`/`pause`/`reverse`/`seek` via `get(id)` | Helper | 2 |

| `C-05` | Triggers: load, scroll, hover, click, focus, in-view, HTMX event | Helper | 1–5 |

| `C-06` | `matchMedia` and `context` | Built into runtime | 1 |

| `C-07` | `quickTo`, `quickSetter` (magnetic buttons, cursor followers, pointer tilt) | Helper | 5 |

| `C-08` | `registerEffect`, `defaults`, utilities, `ticker`, modifiers, snap | Registry | 1 |



### Plugins (`P-01`..`P-24`)



| ID | Plugin | Delivery | Phase | Notes |

|---|---|---|---|---|

| `P-01` | `ScrollTrigger` | Helper | 3 | Includes `ScrollTrigger.batch()` for card grids and `containerAnimation` for horizontal scroll |

| `P-02` | `ScrollToPlugin` | Helper | 3 | Smooth section jumps |

| `P-03` | `SplitText` | Helper | 4 | Must support `autoSplit` and `onSplit` for font-load and resize re-splitting |

| `P-04` | `ScrambleTextPlugin` | Helper | 4 | Decoding text |

| `P-05` | `TextPlugin` | Helper | 4 | Typing / text replacement (`textContent` only, never `innerHTML` — `Q-13`) |

| `P-06` | `DrawSVGPlugin` | Helper | 4 | Stroke drawing |

| `P-07` | `MorphSVGPlugin` | Helper | 4 | Shape/icon morphing |

| `P-08` | `MotionPathPlugin` | Helper | 4 | Movement along curves |

| `P-09` | `CustomEase` | Helper | 2 | Brand motion feel |

| `P-10` | `CustomBounce` | Helper | 2 | Requires `CustomEase` |

| `P-11` | `CustomWiggle` | Helper | 2 | Requires `CustomEase` |

| `P-12` | `EasePack` | Helper | 2 | Rough, slow-mo, expo-scale eases |

| `P-13` | `Flip` | Helper | 5 | Filter/sort/expand transitions |

| `P-14` | `Draggable` | Helper | 5 | Must have keyboard alternative (`Q-03`) |

| `P-15` | `InertiaPlugin` | Helper | 5 | Momentum throw |

| `P-16` | `Observer` | Helper | 5 | Swipe and wheel gestures |

| `P-17` | `ScrollSmoother` | Helper | 3 / 5 | Opt-in only; native scroll default |

| `P-18` | `Physics2DPlugin` | Registry | 5 | Stylized bursts only |

| `P-19` | `PhysicsPropsPlugin` | Registry | 5 | Stylized velocity/friction |

| `P-20` | `GSDevTools` | Dev | 2 | Development timeline scrubber |

| `P-21` | `MotionPathHelper` | Dev | 4 | Development path editor |

| `P-22` | `CSSRulePlugin` | **Excluded** | — | CSS variables handle pseudo-elements better |

| `P-23` | `EaselPlugin` | **Excluded** | — | Legacy EaselJS canvas library |

| `P-24` | `PixiPlugin` | **Deferred** | — | Deferred to future Pixi stage |



### Premium Website Recipes (`W-01`..`W-14`)



Each recipe requires a runnable example, mobile layout, and reduced-motion fallback:



- `W-01` Scroll reveal + `ScrollTrigger.batch` card grid · `W-02` Scroll progress bar, parallax, section-aware navbar

- `W-03` Cinematic hero headline + CTA (`SplitText` + `Timeline`) · `W-04` Logo draw + icon morph

- `W-05` Pinned product story with scrubbed steps · `W-06` Stat counters + process timeline

- `W-07` Filterable portfolio + card-to-detail `Flip` · `W-08` Magnetic buttons / cursor follower (`quickTo`, pointer devices only)

- `W-09` Draggable testimonial carousel + buttons · `W-10` Full-screen swipe sections + mobile menu (`Observer`)

- `W-11` Horizontal gallery (`containerAnimation`) · `W-12` Logo marquee with pause control (`Q-05`)

- `W-13` HTMX page-to-page transitions (`Flip` / View Transitions) · `W-14` Opt-in smooth-scrolling landing page



All plugins below are optional and should be loaded only when requested. Verify current availability, package path, license terms, and version compatibility before implementing.



### Scroll-driven motion



**ScrollTrigger**

- Trigger/start/end configuration.

- Scrub, pin, snap, toggle actions.

- Markers for development.

- Callback hooks.

- Refresh and kill lifecycle.

- Batch support where useful.

- Responsive setup through `matchMedia`.

- Custom scroller support only when validated with Faststrap.



**ScrollToPlugin**

- Animate to an element or position.

- Offset support.

- Auto-kill/interruption behaviour.

- Respect reduced-motion and native navigation semantics.



**ScrollSmoother**

- Optional enhancement only; native scrolling is the default.

- Must not be automatically enabled by the framework.

- Document wrapper/content requirements, fixed-position constraints, focus behaviour, mobile behaviour, and interaction with sticky elements.

- Test keyboard navigation, anchors, browser history, and touch scrolling.



### Text motion



**SplitText**

- Split by lines, words, and characters.

- Mask/reveal patterns.

- Responsive re-splitting and `autoSplit` where supported by the installed version.

- Revert original DOM and preserve accessible text.

- Avoid splitting or hiding content in a way that makes screen readers announce fragmented text.



**ScrambleText**

- Scramble/reveal text effects with predictable final text and reduced-motion fallback.



**TextPlugin**

- Animate text content for supported use cases.

- Clearly document when text is replaced versus progressively revealed.



Text effects must not compromise semantic content, selection, copy/paste, or assistive technology.



### SVG and path motion



**DrawSVG**

- Animate SVG stroke drawing.

- Validate supported SVG structures and browser behaviour.



**MorphSVG**

- Morph compatible SVG shapes.

- Document shape compatibility and preparation requirements.



**MotionPath**

- Move elements along paths, align/rotate to paths, and support path-based motion.

- Keep path helpers and authoring/debugging tools optional.



**MotionPathHelper**

- Treat as a development aid, not a production dependency.



### Layout and interaction



**Flip**

- Animate state/layout changes between DOM states.

- Support safe capture/getState/from patterns.

- Integrate with HTMX only where old/new DOM state can be captured reliably.

- Avoid promising automatic FLIP for every arbitrary server-rendered replacement.



**Draggable**

- Pointer/touch dragging with bounds, axis, edge resistance, snapping, and callbacks as supported.

- Keyboard-accessible alternatives must exist for meaningful controls.

- Do not make drag the only way to perform an action.



**InertiaPlugin**

- Optional momentum/deceleration for Draggable and supported motion.

- Verify licensing/availability and test interruption.



**Observer**

- Normalize and observe wheel, touch, pointer, and scroll input.

- Provide explicit cleanup and avoid hijacking native browser gestures by default.



### Stylized physics



**Physics2DPlugin / PhysicsPropsPlugin**

- Optional stylized effects for velocity, gravity, acceleration, and property motion as supported by GSAP.

- Clearly label as animation-oriented/stylized physics.

- Do not present these as a scientifically accurate physics engine or use them as a substitute for Three.js or a simulation library.



### Specialized/legacy plugins



PixiPlugin and EaselPlugin should not drive the Faststrap Motion roadmap. Document them only if there is a real supported integration use case. React-specific `useGSAP` is not part of the Faststrap core API.



## 8. Faststrap developer experience



Provide a graduated API, with naming consistent with existing Faststrap conventions.



### Level A — convenience presets



Keep and improve existing helpers such as `Gsap`, `GsapReveal`, and `Motion` if confirmed by audit. Presets should cover common production patterns:



- fade in / fade out

- fade + vertical or horizontal movement

- scale in

- slide from each edge

- staggered children

- reveal on scroll

- text reveal

- image reveal

- hover lift / subtle emphasis

- section entrance

- modal or panel entrance

- list/card cascade



Presets should be configurable and composable. Avoid a huge catalogue of near-duplicate names.



### Level B — declarative composition



Provide clear Python representations for:



- tween declarations

- timeline declarations

- scroll-trigger declarations

- text effects

- interaction declarations

- plugin selection and options



Possible API names such as `GsapTimeline`, `GsapScroll`, `GsapText`, or `GsapInteraction` are suggestions only. First inspect existing naming conventions and avoid API sprawl.



### Level C — JavaScript escape hatch



Advanced users must be able to access full GSAP capability without waiting for Faststrap to wrap every feature. Provide a documented, explicit mechanism to attach custom JS initialization or call GSAP directly.



The escape hatch must not undermine lifecycle cleanup. Where possible, provide a context or cleanup callback contract.



### Generic GSAP vars



Prefer a small number of methods accepting GSAP-native configuration dictionaries over a large matrix of Python methods for `x`, `y`, `opacity`, `rotation`, `scale`, and every CSS property.



Validate known structural fields, but do not reject valid GSAP properties merely because Faststrap has not enumerated them.



### API Contract Rules (`A-01`..`A-09`)



- **`A-01`**: `add_gsap`, `gsap_assets`, `Gsap` and all its current methods, `GsapReveal`, `Motion`, `GsapPreset`, `MotionPreset`, `GSAP_VERSION`, `GSAP_CDN_URL`, and existing `data-fs-gsap*` attributes keep their names and behaviour.

- **`A-02`**: Every option is typed and validated in Python; unknown values raise `ValueError` naming allowed options.

- **`A-03`**: Python never sends executable JS source to the browser; callbacks are referenced by registered name only, with no `eval`.

- **`A-04`**: Selectors in a timeline/step resolve inside their own component, never across the whole page.

- **`A-05`**: Helpers compose with any FastStrap component via attributes (`hx_*`, `cls`, `id` preserved). Two effects on one element either merge cleanly or raise a clear error.

- **`A-06`**: Every helper accepts per-screen settings (e.g., disable or simplify on phones).

- **`A-07`**: Using a helper whose required plugin was not passed to `add_gsap(..., plugins=...)` emits a clear warning naming the plugin.

- **`A-08`**: Calling `add_gsap(app, ...)` again with different options MUST warn or merge cleanly (never silently ignore).

- **`A-09`**: New APIs start as `@experimental` and graduate to stable only after the production pilot.



## 9. Configuration and serialization



- Use typed Python configuration models consistent with the project (Pydantic only if it is already an appropriate dependency).

- Validate values that Faststrap owns: durations, delays, selectors, plugin names, lifecycle options, and preset identifiers.

- Keep GSAP vars extensible.

- Serialize safely; never interpolate untrusted strings into executable JavaScript.

- Use JSON encoding or safe HTML data attributes, not hand-built JS string concatenation.

- Document callback limitations: Python callables cannot be serialized into browser JavaScript. Use named event hooks, explicit JS callbacks, or another honest mechanism.

- Ensure stable and predictable configuration output for tests.

- Avoid duplicating large JSON config blobs unnecessarily.



### Configuration precedence



Support deterministic configuration precedence:



1. Explicit component configuration.

2. Local section or page configuration.

3. Application-wide configuration (`add_gsap(...)` / defaults).

4. Library defaults.



## 10. Plugin registry and asset loading



- Maintain a canonical registry of supported plugin identifiers and their asset locations.

- Register/load only requested plugins.

- Deduplicate assets and plugin registration.

- Detect unsupported or unavailable plugin names with actionable errors.

- Make the GSAP core version and plugin versions consistent.

- Support the existing Faststrap static asset strategy and any current CDN strategy.

- Avoid silently loading premium or restricted plugins without checking current availability and license conditions.

- Provide an explicit development/debug mode for markers and diagnostics.



## 11. Lifecycle, HTMX 2/4 Compatibility & Anti-Flash (`R-01`..`R-10`)



This is a major Faststrap differentiator and a release-critical area.



### Lifecycle Contract (`R-01`..`R-10`)



- **`R-01`**: Mounting MUST include the swapped root element itself (`scope.matches(...)`) as well as matching descendants (fixes the `outerHTML` swap defect).

- **`R-02`**: Mounting twice MUST NOT create duplicate animations, listeners, or triggers.

- **`R-03`**: Removing an element MUST revert its tweens, ScrollTriggers, SplitText DOM, Draggables, Observers, and event listeners.

- **`R-04`**: Cleanup MUST act only on removed elements. Appending content MUST NOT reset animations on existing elements.

- **`R-05`**: Behaviour MUST match on **HTMX 2** and **HTMX 4** (using/extending `window.FaststrapHtmx` for `htmx:afterSwap` / `htmx:after:swap`, `htmx:beforeSwap` / `htmx:before:swap`, `htmx:beforeRequest` / `htmx:before:request`, `outerHTML`, `append`, out-of-band swaps `htmx:oobAfterSwap`, and HTMX 4 morph swaps).

- **`R-06`**: History safety: before HTMX 2 saves a DOM snapshot (`htmx:beforeHistorySave`) or HTMX 4's optional `history-cache` extension caches DOM state, animations MUST be reverted so back/forward navigation never restores hidden or half-split content; history restoration MUST reinitialize cleanly.

- **`R-07`**: After a swap, image load, or font load changes page height, scroll positions (`ScrollTrigger.refresh()`) MUST be refreshed via batched/coalesced calls.

- **`R-08`**: A missing plugin, bad config, or script error MUST leave content visible, log one clear warning, and never break other elements.

- **`R-09` & `R-10` (Reconciled Progressive-Enhancement Anti-Flash Strategy)**:

  1. HTML content is **visible by default** (with JS off, content is 100% visible and usable — `R-10`).

  2. The runtime confirms GSAP and any required plugin are available.

  3. Only then may it apply an animation preparation state (preventing FOUC without risking permanent invisibility).

  4. A short, bounded timeout reveals the content if initialization fails or stalls.

  5. Reduced-motion users receive immediately visible content (`Q-01`).

  6. Missing scripts, invalid config, and missing plugins MUST never leave content hidden (`R-08`, `Q-09`).



### Required lifecycle events



Inspect current Faststrap HTMX integration before choosing hooks. The implementation should account for:



- Initial DOM ready.

- HTMX content insertion after swap.

- HTMX settle completion when layout measurements are needed.

- Content cleanup before replacement/removal.

- Browser back-forward cache / `pageshow` where applicable.

- Responsive breakpoint changes.

- Reduced-motion preference changes.



### Root plus descendants



Initialization must include the supplied scope element itself if it matches the declaration selector, plus matching descendants. A root-only HTMX insertion must not be missed.



### Idempotency



Repeated initialization of the same subtree must not create duplicate tweens, ScrollTriggers, observers, listeners, or duplicate effects.



Use explicit ownership/initialization markers or a WeakMap-like strategy. Do not rely only on global flags that prevent newly inserted content from initializing.



### Cleanup



Before HTMX removes or replaces content:



- Revert GSAP contexts where appropriate.

- Kill owned timelines/tweens/ScrollTriggers/observers.

- Remove event listeners.

- Revert SplitText DOM changes.

- Remove references to detached nodes.

- Avoid killing unrelated animations owned by application code.



Do not indiscriminately call global `gsap.killTweensOf("*")` or global ScrollTrigger cleanup.



### Context ownership



Prefer `gsap.context()` or a similarly scoped ownership strategy. Every integration-created animation must have a clear cleanup owner.



### Layout refresh



Call ScrollTrigger refresh only when necessary after content/layout changes. Avoid refresh storms during repeated swaps. Debounce/coalesce only if the project runtime supports it safely and tests prove behaviour.



## 12. Responsive behaviour and reduced motion



- Use `gsap.matchMedia()` or equivalent scoped responsive setup where appropriate.

- Revert breakpoint-specific animations when conditions stop matching.

- Use `prefers-reduced-motion: reduce` as a first-class condition.

- For reduced motion, avoid nonessential movement, parallax, large transforms, scrubbed motion, and long stagger sequences.

- Preserve visibility and content. Never leave content hidden because an animation was skipped.

- Provide a global opt-out and per-component opt-out if consistent with Faststrap conventions.

- Do not rely on CSS alone if the JS runtime can still create motion.

- Test preference changes while the page is open, not only initial page load.



## 13. Accessibility & Performance Targets (`Q-01`..`Q-14`)



- **`Q-01`**: With reduced motion on, no movement, pinning, scrubbing, smoothing, or auto-play runs; content shows in final state; live preference changes apply without reload.

- **`Q-02`**: SplitText reads as whole sentences to screen readers; links inside split text remain usable.

- **`Q-03`**: Every drag or swipe action has a button or keyboard equivalent.

- **`Q-04`**: Focus is never lost, hidden, or trapped by an animation, pin, or transition.

- **`Q-05`**: Motion lasting over 5 seconds (e.g. marquees) has a pause control; nothing flashes > 3 times/sec.

- **`Q-06`**: Movement uses transforms and opacity (animating layout properties requires a written reason).

- **`Q-07`**: Only declared plugins download; GSAP can be loaded on selected pages only.

- **`Q-08`**: Core + ScrollTrigger (~46 KB gzipped) is the normal payload ceiling; extra plugins must be justified by a recipe on the page.

- **`Q-09`**: On a mid-range Android phone: LCP < 2.5 s, CLS < 0.1, INP/interaction delay < 200 ms. The main headline is never held invisible waiting for scripts.

- **`Q-10`**: After 20 HTMX swaps, the count of ScrollTriggers, tweens, and listeners equals the count after 1 swap.

- **`Q-11`**: External runtime works without inline scripts (strict CSP).

- **`Q-12`**: GSAP URLs pin an exact version; self-hosting is supported via `asset_base`.

- **`Q-13`**: Text passed to text effects (`TextPlugin`, `ScrambleTextPlugin`) is inserted as text, never HTML.

- **`Q-14`**: Static export and `use_cdn=True` deployments work.



## 13.1 Detailed Accessibility requirements



- Motion must not be required to understand or use content.

- Keep semantic text available to assistive technologies.

- Do not make essential content `visibility:hidden` or `opacity:0` indefinitely if JS fails.

- Provide keyboard alternatives for drag/gesture interactions.

- Respect focus order and visible focus indicators.

- Avoid scroll hijacking.

- Ensure animated elements do not obscure focus targets or essential controls.

- Text splitting must preserve an accessible source or equivalent.

- Document author responsibility for vestibular-sensitive effects.



## 14. Performance requirements



- Avoid unnecessary layout reads/writes and repeated forced reflows.

- Prefer transform and opacity for common motion.

- Use `will-change` sparingly and remove it after animation where appropriate.

- Avoid creating a ScrollTrigger for every tiny decorative child when a batch or parent timeline is more efficient.

- Avoid per-frame Python/server interaction; animation is browser-side.

- Keep runtime payload small and plugin-specific.

- Clean up detached DOM references.

- Test large lists and repeated HTMX swaps.

- Do not enable smooth scrolling globally by default.

- Document when `quickTo`, `quickSetter`, batching, or other GSAP utilities are appropriate.



## 15. Testing Strategy & Acceptance Gates (`T-01`..`T-09`)



Tests must verify actual behaviour, not merely importability.



| Gate | Requirement |

|---|---|

| `T-01` | Python unit tests for every helper: output, validation errors, backward compatibility |

| `T-02` | Playwright browser tests for real behaviour at `375`, `768`, and `1280` px viewports |

| `T-03` | Lifecycle gates `R-01`..`R-10` on both **HTMX 2** and **HTMX 4** (including OOB, morph, and history back/forward) |

| `T-04` | Accessibility checks: reduced motion, keyboard equivalents, screen-reader text |

| `T-05` | Failure resilience: GSAP blocked, missing plugin, bad JSON, JS off -> content stays visible |

| `T-06` | Project CI checks: `pytest`, `mypy src/faststrap`, `black --check`, `ruff check` |

| `T-07` | Docs: every public API has a docstring, docs page entry, and runnable example |

| `T-08` | **Browser tests MUST run in CI** (update `.github/workflows/test.yml` or add a Playwright CI job, since `.[dev]` currently omits Playwright) |

| `T-09` | Browser tests serve GSAP locally so CI does not depend on a CDN |



### Python tests



- Public imports and backwards compatibility.

- Configuration defaults and validation.

- Preset output.

- Safe serialization and escaping.

- Plugin registry resolution.

- Asset deduplication.

- App registration idempotency.

- Existing API signatures and expected HTML output.



### JavaScript/runtime tests



- Root element plus descendant initialization.

- Repeated initialization does not duplicate resources.

- Cleanup is scoped to owned resources.

- HTMX swap and removal behaviour.

- SplitText revert.

- Responsive media-query revert.

- Reduced-motion initial state and live preference change.

- Plugin registration and missing plugin errors.

- ScrollTrigger refresh behaviour.

- Runtime failure leaves content readable.



Use the repository's existing JS test setup if one exists. Do not add a new test framework without justification.



### Browser tests



Use Playwright or the repository's established browser automation. Verify:



- Initial page load.

- HTMX append and replacement.

- Nested swaps.

- Repeated swaps.

- ScrollTrigger after content insertion.

- Browser back/forward cache where practical.

- Reduced-motion emulation.

- Keyboard navigation and focus.

- Console errors and duplicate listeners/triggers.

- Mobile viewport and touch behaviour for relevant features.



### Regression tests



At minimum, add a test for the scope-root initialization defect if confirmed. Add tests for any defect discovered in Phase 0 before or alongside its fix.



## 16. Documentation and examples



Documentation should include:



1. Installation and opt-in setup.

2. Minimal reveal example.

3. Preset reference.

4. Tween API.

5. Timeline API and position parameters.

6. Stagger and keyframes.

7. ScrollTrigger guide.

8. Text and SVG plugins.

9. Flip and HTMX transition patterns.

10. Draggable and Observer.

11. Reduced motion and accessibility.

12. Lifecycle and cleanup.

13. Plugin loading and asset hosting.

14. Debugging and common mistakes.

15. Advanced JavaScript escape hatch.

16. Migration notes and backwards compatibility.



Build a showcase page or examples covering at least:



- Hero entrance with timeline.

- Staggered feature cards.

- Scroll-triggered section reveal.

- Pinned storytelling section (optional demo, not default behaviour).

- SplitText heading reveal.

- Scramble text.

- SVG path draw.

- MotionPath.

- Flip layout transition.

- Draggable interaction.

- Observer-based gesture demo.

- Reduced-motion mode.

- HTMX append/replacement lifecycle.

- Custom GSAP escape-hatch example.



Every example must run against the actual public API. Do not publish pseudo-APIs as working examples.



## 17. API stability and compatibility



- Existing imports and documented APIs are compatibility-sensitive.

- Add new functionality without renaming or removing existing public symbols.

- If a redesign is necessary, introduce a compatibility facade and deprecation warnings.

- Keep optional dependencies optional.

- Do not require users to opt into unrelated integrations.

- Verify package exports, static files, wheel/sdist inclusion, and docs build.

- Test a clean install, not only a source checkout.



## 18. Licensing and distribution (`L-01`..`L-03`)



GSAP's standard license should be checked at implementation and release time: https://gsap.com/standard-license



- **`L-01` (CDN & Self-Hosting)**: Support both CDN URLs and self-hosted assets via `asset_base`. Verify current GSAP/Webflow terms for redistribution and packaging before ever bundling GSAP assets inside Faststrap's wheel (do not assume a blanket prohibition, and do not bundle without verifying).

- **`L-02` (No Competing Visual Builder)**: Faststrap MUST NOT ship a visual, no-code animation-building tool that competes with Webflow's visual animation capabilities without written permission. Do not automatically classify ordinary educational content editors in downstream apps as prohibited without examining what they actually allow users to build.

- **`L-03` (Notices & Docs)**: Docs MUST state that GSAP has its own license and link to it; proprietary notices stay intact.



Do not assume that every plugin is distributed identically or that every plugin is available from the same CDN path. Verify current plugin distribution and terms.



## 19. Implementation phases



Do not implement the whole contract in one pass.



### Phase 0 — read-only audit



- Inspect repository and current tests.

- Confirm current public API and actual implementation.

- Establish baseline test results.

- Identify lifecycle, serialization, asset, and compatibility risks.

- Produce a gap analysis and phased plan.

- No file modifications.



### Phase 1 — core reliability (Wave 0 Foundation)



- Move runtime to external CSP-safe `static/js/faststrap-gsap.js` with `window.FaststrapGsap` (`init`, `destroy`, `refresh`, `register`, `get`) and `fs:gsap:*` events (`Q-11`, `A-03`).

- Upgrade GSAP pin from `3.12.5` to verified stable `3.15.1` (`Q-12`).

- Fix `outerHTML` root-plus-descendant initialization defect (`R-01`).

- Add scoped `gsap.context()` / `gsap.matchMedia()` ownership and cleanup (`R-02`..`R-04`, `C-06`).

- Ensure HTMX 2 & 4 compatibility (normal, `outerHTML`, `append`, OOB, morph, history snapshot/cache) via `window.FaststrapHtmx` (`R-05`, `R-06`).

- Implement progressive-enhancement anti-flash with bounded timeout and reduced-motion handling (`R-08`..`R-10`).

- Fix `add_gsap` second-call warn/merge (`A-08`) and add Playwright browser tests to CI with local GSAP serving (`T-08`, `T-09`).



### Phase 2 — core composition API (First-Class Timelines)



- Mature tween (`C-01`..`C-03`) and **first-class timeline** abstractions (`C-04`: `GsapTimeline`, `Step`, position parameters, labels, nesting, named timeline `get(id)` access).

- Add `CustomEase` / `CustomBounce` / `CustomWiggle` / `EasePack` (`P-09`..`P-12`) and `GSDevTools` dev helper (`P-20`).

- Add generic GSAP vars, component-scoped selectors (`A-04`), per-screen settings (`A-06`), and `FaststrapGsap.register` escape hatch (`C-08`).

- Preserve old APIs (`A-01`).



### Phase 3 — scroll capabilities



- ScrollTrigger first.

- ScrollToPlugin next.

- ScrollSmoother only as a separately opt-in feature with documented constraints.



### Phase 4 — text and SVG capabilities



- SplitText, ScrambleText, TextPlugin.

- DrawSVG, MorphSVG, MotionPath.

- Confirm plugin availability and licence before each integration.



### Phase 5 — interaction and layout



- Flip.

- Draggable and optional Inertia.

- Observer.

- Keyboard/accessibility alternatives and lifecycle cleanup.



### Phase 6 — presets, docs, showcase



- Curate presets.

- Publish accurate API docs.

- Add working examples and showcase.

- Document advanced escape hatch and migration path.



### Phase 7 — release hardening



- Full test suite and browser matrix.

- Package build and clean-install test.

- CDN/static asset verification.

- Performance review.

- Changelog and release notes.

- Independent Antigravity sign-off.



Phases may be reordered only when repository evidence justifies it. Keep each change small and reviewable.



## 20. Definition of done



Faststrap Motion is not ready for release until:



- Existing public API compatibility is verified.

- Core and requested plugins load correctly and selectively.

- Root and descendant initialization both work.

- HTMX insert/replace/remove cycles are safe and idempotent.

- Owned animations and plugins clean up correctly.

- Responsive setups revert correctly.

- Reduced-motion users receive usable, readable content.

- Timelines are genuinely composable.

- Advanced users have a documented escape hatch.

- Python, runtime, and browser tests pass.

- Documentation examples run against the released API.

- Package artifacts include all required assets.

- A clean installation works.

- Antigravity has independently reviewed the implementation and test evidence.

- The GSAP license and plugin distribution have been rechecked.



## 21. Collaboration protocol



**Codex — implementation owner**

- Start with Phase 0 only.

- Do not edit files during the audit.

- Report exact paths, symbols, tests, and evidence.

- Implement only an approved phase.

- Keep changes scoped and report commands/results honestly.



**Antigravity — independent reviewer**

- Review the actual repository and diffs independently.

- Verify claims rather than trusting Codex's summary.

- Check compatibility, architecture, lifecycle, accessibility, tests, and documentation.

- Identify missing tests and false confidence.

- Do not silently make broad changes during review.



**Human owner**

- Approves the Phase 0 plan.

- Resolves trade-offs and scope changes.

- Approves phase transitions and release.



## 22. Official references



- GSAP docs: https://gsap.com/docs/v3/

- GSAP installation: https://gsap.com/docs/v3/Installation/

- GSAP tween: https://gsap.com/docs/v3/GSAP/gsap.to/

- GSAP timeline: https://gsap.com/docs/v3/GSAP/Timeline/

- GSAP utilities: https://gsap.com/docs/v3/GSAP/UtilityMethods/

- Plugin directory: https://gsap.com/docs/v3/Plugins/

- ScrollTrigger: https://gsap.com/docs/v3/Plugins/ScrollTrigger/

- SplitText: https://gsap.com/docs/v3/Plugins/SplitText/

- Flip: https://gsap.com/docs/v3/Plugins/Flip/

- `gsap.context()`: https://gsap.com/docs/v3/GSAP/gsap.context/

- `gsap.matchMedia()`: https://gsap.com/docs/v3/GSAP/gsap.matchMedia/

- ScrollSmoother: https://gsap.com/docs/v3/Plugins/ScrollSmoother/

- Observer: https://gsap.com/docs/v3/Plugins/Observer/

- Draggable: https://gsap.com/docs/v3/Plugins/Draggable/

- GSAP standard license: https://gsap.com/standard-license



Check URLs and current docs during implementation; plugin APIs can evolve.
