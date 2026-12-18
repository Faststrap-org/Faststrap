# GSAP Motion API → Docs → Example → Evidence Ledger



**Audit baseline:** `d34854c2129452cba61a77ceb7e811dbd7ba04ab` (`v0.10.3`) plus the v0.11.0 candidate working tree verified 2026-12-18.

**Status:** Candidate source/docs/test inventory with local browser evidence; not a release sign-off.

**Working plan:** [`GSAP_MOTION_DOCS_AND_V011_RELEASE_PLAN.md`](GSAP_MOTION_DOCS_AND_V011_RELEASE_PLAN.md)



> **Reconciliation:** The symbol/plugin tables below began as a gap register before the candidate docs and 2026-12-18 tests were completed. Rows that say “document”, “add example”, or “verify playback” describe the originally observed gap and are not all current open actions. Current docs are [overview](../docs/integrations/gsap.md), [quick start](../docs/integrations/gsap/quickstart.md), [scroll/interactions](../docs/integrations/gsap/scroll-and-interactions.md), [timelines](../docs/integrations/gsap/timelines.md), [plugin matrix](../docs/integrations/gsap/plugins.md), [runtime](../docs/integrations/gsap/runtime.md), [API reference](../docs/integrations/gsap/api-reference.md), and [migration](../docs/integrations/gsap/migration.md). Use the “Remaining inventory/evidence boundaries” section as the live gap list; earlier rows retain audit rationale.



### Status meanings



- **Documented partly** — symbol is named or briefly shown, but does not yet meet the per-feature documentation contract in the active plan.

- **Evidence partly** — relevant tests exist, but either only Python markup/stubs are tested or the full advertised behavior/boundaries are not evidenced.

- **Inventory only** — identified in source, but this first ledger pass has not yet traced behavior to matching tests/examples.

- **Disposition needed** — must be explicitly supported, limited, or unadvertised before the release documentation is considered complete.



## Public Python API inventory



All following names are exported through `faststrap` and `faststrap.integrations` at the audited working-tree baseline. Their user guidance is split across the integration pages linked above; this source inventory keeps symbol names and audit rationale together.



| Public symbol | Source role | Current docs | Runnable example | Evidence observed | Status / required action |

|---|---|---|---|---|---|

| `Gsap.fade`, `fade_up`, `fade_down`, `slide_left`, `slide_right`, `scale`, `pop` | Class-level string constants for preset names | Preset strings listed, constants not explained | Examples use both string values and constants | Preset validation tests | Document these as strings, not constructors or animation instances |

| `GSAP_VERSION`, `GSAP_CDN_URL` | Pinned GSAP version and default CDN URL | Version named; no update/compatibility guidance | All demos use default assets | URL construction tests; browser tests use local pinned assets | Document pin policy, override risks, asset match; verify the pinned release at candidate time |

| `gsap_assets()` | Returns GSAP, selected plugin, optional runtime tags | Mentioned in API list/autodoc | Demos normally use `add_gsap` | URL/plugin/static URL unit tests | Document signature, tag order/defer, `include_init`, `cdn_url`, `asset_base`, `static_url`, plugin list and usage without app helper |

| `add_gsap()` | App-level asset registration, idempotency and plugin merge warning | Basic no-plugin call; claims idempotent | Most demos | Unit tests for once/warning; browser integration setup | Correct docs with exact plugin requirement; explain single setup, repeated calls/config mismatch, asset hosting and placement |

| `Gsap.attrs()` | Generic target/preset/method/vars/timing/trigger declaration | One short example; `Gsap.pop` is a valid preset constant with value `"pop"` | Motion playground, many demos | Python serialization/validation; browser lifecycle/real engine partial | Document every parameter/default, selector/target scope, JSON compatibility, from/fromTo, keyframes, mobile/reduced-motion and trigger behavior |

| `Gsap.reveal`, `Gsap.reveal_attrs` | Backward-compatible aliases of `Gsap.attrs` | Omitted | No alias-specific sample | Source alias; generic attrs tests | Document aliases or mark as legacy; keep behavior/signature parity explicit |

| `Gsap.fade_attrs()` | Fade preset shortcut | Name only | Some recipes | Named preset tests | Add focused example or table entry with defaults/overrides and equivalence to generic attrs |

| `Gsap.fade_up_attrs()` | Fade-up shortcut | Example and name | All flagships | Named preset tests; browser examples | Explain defaults, visible initial state, duration override and `Fx` choice |

| `Gsap.fade_down_attrs()` | Fade-down shortcut | Name only | Recipe usage needs ledger cross-check | Named preset tests | Add API row and exact behavior/defaults |

| `Gsap.slide_left_attrs()` | Slide-left shortcut | Name only | HTMX/gallery recipes | Named preset tests | Add API row and exact behavior/defaults |

| `Gsap.slide_right_attrs()` | Slide-right shortcut | Name only | Recipe usage needs ledger cross-check | Named preset tests | Add API row and exact behavior/defaults |

| `Gsap.scale_attrs()` | Scale shortcut | Name only | Photography recipe | Named preset tests | Add API row and exact behavior/defaults |

| `Gsap.pop_attrs()` | Pop shortcut | Name only | Ecommerce, HTMX, dashboard | Named preset tests | Add API row and exact behavior/defaults |

| `Gsap.stagger_attrs()` | Applies a preset across selected children | Brief example | SaaS, agency, dashboard, gallery | Python test; lifecycle/runtime coverage | Document default selector, parent/child scope, stagger timing, child visibility and responsive behavior |

| `Gsap.effect()` | Named effect configuration / effect registry route | Name only | No clear dedicated recipe | Unit serialization tests; custom disposer lifecycle evidence | Document registry contract, options, plugin registration and cleanup; state supported extension boundary |

| `Gsap.custom_ease()` | Registers custom ease configuration | Name only | No clear dedicated recipe | Python tests; plugin gates for CustomEase | Document path/name constraints, CustomEase setup, registration ordering, and failure behavior |

| `Gsap.control_attrs()` | Declarative timeline control element | Name only | SaaS and timeline lab | Python tests; lifecycle listener cleanup tests | Document supported action names, timeline id lookup, seek/progress/timeScale values, keyboard semantics and teardown |

| `Gsap.on_scroll()` | Scroll-triggered element declaration | Mentioned | Restaurant and flagship use | Python markup; test report says current real scroll behavior evidence needs reconciling | Document exact ScrollTrigger requirement, defaults/options/refresh and verify actual trigger behavior before unqualified claim |

| `Gsap.scroll_batch()` | Batch selector scroll reveals | Mentioned | Many demos | Python and browser integration coverage; report has historical status contradictions | Document selector scope, batch settings, plugin requirement, one-shot/repeat behavior and cleanup |

| `Gsap.scroll_to()` | Scroll target action on a control | Mentioned | Most landing pages | Python serialization; real ScrollTo browser gate | Document target syntax, ScrollToPlugin requirement, click/keyboard behavior, offset and failure fallback |

| `Gsap.split_attrs()` | SplitText declarations | Mentioned | SaaS, agency, editorial | Python tests; real plugin gate includes nested anchor/aria-label | Document split modes, re-splitting/cleanup, accessible source text, selectors and SplitText asset requirement |

| `Gsap.scramble_text()` | ScrambleText declaration | Mentioned | No dedicated gallery example confirmed | Python/runtime browser gate | Add runnable example; document original text, duration, plugin dependency, reduced-motion and assistive-technology output |

| `Gsap.type_text()` | TextPlugin declaration | Mentioned | No dedicated gallery example confirmed | Python/runtime browser gate including text safety | Add runnable example; document text-only safety, plugin dependency, content semantics and reduced-motion behavior |

| `Gsap.draw_svg()` | DrawSVG declaration | Mentioned | Education recipe | Python tests; real GSAP plugin gate present; prior report marked partial | Verify visible playback and SVG requirements; document DrawSVGPlugin dependency, dash setup and fallback |

| `Gsap.morph_svg()` | MorphSVG declaration | Mentioned | Education recipe | Python tests; real GSAP plugin gate present; prior report marked partial | Verify compatible path behavior and failure modes; document MorphSVGPlugin dependency and provide runnable markup |

| `Gsap.motion_path()` | MotionPath declaration | Mentioned | No obvious recipe confirmed | Python tests/browser gate needs mapping | Add runnable path example; document MotionPathPlugin dependency, alignment/rotation and path coordinate assumptions |

| `Gsap.flip()` | FLIP state transition declaration | Mentioned | Ecommerce/HTMX | Python tests; real Flip and demo HTMX evidence | Document capture/mutate/apply sequence, plugin requirement, state ownership and when to use `flipCapture()` |

| `Gsap.draggable()` | Draggable declaration | Mentioned | No focused user guide | Python validation; real Draggable/Inertia gate | Document axis/bounds/inertia, exact plugin pair, keyboard alternative and cleanup |

| `Gsap.observer()` | Gesture/wheel/pointer Observer declaration | Mentioned | Photography recipe | Python/runtime and plugin gate | Document event names, tolerance, preventDefault risks, Observer plugin, keyboard alternative and cleanup |

| `Gsap.magnetic()` | Pointer attraction effect | Mentioned | Ecommerce/SaaS | Python tests and browser gate inventory | Document pointer-only behavior, touch/keyboard fallback, strength bounds and reduced motion |

| `Gsap.scroll_smoother()` | Opt-in global smooth scrolling | Mentioned | No complete verified landing recipe | Real creation/cleanup test; prior report W-14 partial | Document required wrapper/content structure, ScrollTrigger+ScrollSmoother, accessibility/browser tradeoffs and native-scroll default; limit claim if recipe remains absent |

| `Gsap.quick_setter()` | QuickSetter declaration/config | Not named in current page helper list | No clear user example | Python tests; real GSAP gate | Document advanced use case, target/property constraints, performance rationale and required browser setup |

| `Gsap.on_hover()` | Hover trigger shortcut | Not listed | No dedicated example | Python tests | Document pointer limitations, trigger equivalence, keyboard/focus alternative, and validation of chosen preset |

| `Gsap.on_click()` | Click trigger shortcut | Not listed | No dedicated example | Python tests | Document activation semantics, keyboard support, trigger behavior and preset options |

| `Gsap.on_focus()` | Focus trigger shortcut | Not listed | No dedicated example | Python tests | Document focus/blur behavior, focus-visible implications and accessibility expectations |

| `Gsap.merge()` | Merges FastHTML attrs with deterministic conflict error | Not listed | No dedicated example | Unit tests | Document conflict behavior and show composition with component attrs |

| `GsapPreset`, `MotionPreset` | Literal/type aliases for seven presets | Names and seven values listed | Examples use strings | Python type/API tests | Document as typing aids, not runtime objects; define compatibility/stability |

| `GsapReveal` | Wrapper attaching reveal behavior to children | Brief wrapper example | No flagship relies on it | Python wrapper tests; runtime through generic attrs | Document rendered structure, prop forwarding, child scope, fallback and when direct attrs are simpler |

| `Motion` | Alias for `GsapReveal` | Alias note | Short wrapper example | Alias equality test | Document alias stability and same behavior/signature as `GsapReveal` |

| `Scroll` | Scroll config dataclass | Type named only | Used by timeline/scroll code; needs focused example | Serialization/unit tests | Document all fields, defaults, accepted values and plugin dependency |

| `Step` | Timeline step dataclass | Name only | Timeline showcase, several demos | Unit and real timeline playback test | Document fields, precedence, `target`, `scope`, `at`, methods, vars/to_vars/keyframes and serialization limits |

| `Label` | Timeline label value | Name only | Timeline showcase | Unit and real timeline playback test | Document time/position syntax and ordering/errors |

| `NestedTimeline` | Nested timeline value | Name only | Timeline showcase | Unit and real playback test | Document nested positions/default inheritance and supported nesting depth/shape |

| `GsapTimeline()` | Declarative timeline builder | Mentioned, no real sequence walkthrough | Timeline showcase and SaaS | Python tests; real GSAP timeline playback test | Document complete signature/config, child steps/labels/nesting/scroll, control ids, repeat/yoyo, dev tools and `on_complete_event`; distinguish unsupported Python callbacks |



## Browser runtime API



The runtime is exposed as `window.FaststrapGsap` from `src/faststrap/static/js/faststrap-gsap.js`. The landing page currently documents only five methods.



| Runtime method | Current docs | Example/evidence | Required disposition |

|---|---|---|---|

| `init(root)` | Mentioned | Lifecycle tests and HTMX demos | Document root inclusion semantics, idempotency, retry after plugin arrival, and call timing |

| `destroy(root)` | Mentioned | Lifecycle/resource cleanup tests | Document what is owned/destroyed, root semantics, external resources not owned, and safe remount |

| `refresh(root)` | Mentioned | Scroll refresh/runtime tests | Document refresh scope, coalescing and when application code should call it |

| `register(name, factory)` | Mentioned | Custom effect/plugin tests and Physics examples | Document signature, registration order, disposer contract, error behavior and example |

| `get(id)` | Mentioned | Timeline control paths | Document return type, missing id behavior and lifecycle validity |

| `flipCapture(root)` | Omitted | Browser test has real capture path; HTMX demo uses FLIP | Document timing relative to DOM mutation, return value/state ownership and pairing with `init` |

| `utils()` | Omitted | Real GSAP gate invokes `random()` | Document pass-through scope and that returned GSAP utilities are browser-only |

| `defaults()` | Omitted | Python/runtime tests | Document read/set behavior, global side effects, scoping and restore expectations |



Runtime callable shapes from source: `init(root=document)`, `destroy(root=document)`, `refresh()` (coalesced to an animation frame), `register(name, factory)`, `get(id)`, `flipCapture(root=document)`, `utils()`, `defaults(vars)`. `register` factories receive `(element, parsedOptions, gsapContext)` and may return an animation-like object or a cleanup function; that distinction is part of the public extension contract and needs a documented, tested example.



**Contract needing source/runtime trace before publication:** Python configuration is JSON encoded into HTML attributes. Python callable values cannot cross this boundary. Confirm runtime event detail/name and `on_complete_event` dispatch before documenting; use browser-side APIs for function-valued GSAP vars and describe the ownership/security boundary.



### Stability metadata that affects the release promise



The source decorates the following public APIs with `@experimental`, and `src/faststrap/core/_stability.py` defines this as an API that is likely to change. That conflicts with describing the entire integration as a settled stable v0.11.0 contract unless the project deliberately changes the markers or clearly scopes the stable promise. Before release, choose explicitly whether to:



- promote selected, sufficiently verified APIs to stable and preserve their signatures through minor versions;

- retain experimental status and document those APIs as experimental, while limiting the stable claim to the core verified subset; or

- publish v0.11.0 as a pre-release if the integration as a whole is not yet ready for stable compatibility.



Currently decorated: `Gsap.effect`, `custom_ease`, `control_attrs`, `on_scroll`, `scroll_batch`, `scroll_to`, `split_attrs`, `scramble_text`, `type_text`, `draw_svg`, `morph_svg`, `motion_path`, `flip`, `draggable`, `observer`, `magnetic`, `scroll_smoother`, `quick_setter`, `on_hover`, `on_click`, `on_focus`, `merge`, and the `Scroll`, `Step`, `Label`, `NestedTimeline`, and `GsapTimeline` types/builders. The list must be regenerated from source at the frozen candidate commit.



## Plugin registry inventory



Registry presence means Faststrap can request the matching script; it does not by itself mean a dedicated Python helper exists or that every plugin behavior is release-verified. Current `add_gsap(app)` does not infer plugin names from declarations.



| Plugin name | Helper or supported path | Exact setup needed | Example | Evidence/disposition |

|---|---|---|---|---|

| `ScrollTrigger` | `on_scroll`, `scroll_batch`, timeline scroll, `scroll_smoother` | Include in `add_gsap(..., plugins=("ScrollTrigger",))` | Many scroll demos | Real plugin lifecycle evidence exists; map scroll semantics and stale report rows |

| `ScrollToPlugin` | `scroll_to` | Explicit plugin | Landing, restaurant | Browser gate; document click and reduced-motion behavior |

| `SplitText` | `split_attrs` | Explicit plugin | SaaS, agency, editorial | Real plugin gate; accessibility details required |

| `ScrambleTextPlugin` | `scramble_text` | Explicit plugin | No focused gallery example confirmed | Real gate listed; add runnable docs example or do not advertise as beginner feature |

| `TextPlugin` | `type_text` | Explicit plugin | No focused gallery example confirmed | Real gate includes XSS-safe text handling; add runnable example and explain text-only output |

| `DrawSVGPlugin` | `draw_svg` | Explicit plugin | Education | Real-engine browser test renders helper markup and checks stroke drawing state; SVG visual/device review remains |

| `MorphSVGPlugin` | `morph_svg` | Explicit plugin | Education | Real-engine browser test verifies source path changes with a compatible target; broader SVG compatibility remains |

| `MotionPathPlugin` | `motion_path` | Explicit plugin | Browser helper fixture | Real-engine browser test renders helper markup and checks final x/y coordinates; selector-path variant is not separately exercised |

| `CustomEase` | `custom_ease` / ease configuration | Explicit plugin | No docs recipe | Real gate includes custom ease families; clarify ordering and authored path format |

| `CustomBounce` | Browser registration / generic advanced path | Explicit plugin | No user recipe | Real gate checks plugin; mark advanced/browser-side unless a Python helper is added |

| `CustomWiggle` | Browser registration / generic advanced path | Explicit plugin | No user recipe | Real gate checks plugin; mark advanced/browser-side unless a Python helper is added |

| `EasePack` | Browser registration / built-in eases | Explicit plugin | No user recipe | Real gate checks registration; list actual supported use and avoid implying Python helper |

| `Flip` | `flip`, `flipCapture` | Explicit plugin | Ecommerce, HTMX, gallery | Real plugin and HTMX tests; document full capture/mutate/play recipe |

| `Draggable` | `draggable` | Explicit plugin | No focused recipe | Real gate with Inertia; document keyboard alternative and bounds |

| `InertiaPlugin` | `draggable(inertia=True)` | Explicit alongside Draggable | No focused recipe | Real gate; verify exact dependency semantics and setup error |

| `Observer` | `observer` | Explicit plugin | Photography | Real plugin gate; document wheel/touch implications and keyboard path |

| `ScrollSmoother` | `scroll_smoother` | Explicit with ScrollTrigger | No complete verified recipe | Creation/cleanup test; prior self-validation partial recipe; keep opt-in and state limitations |

| `Physics2DPlugin` | Browser escape hatch (`register`/raw GSAP) | Explicit plugin | No Python-helper demo | Real gate invokes it; document no dedicated declarative wrapper and safe browser-only example or mark not advertised |

| `PhysicsPropsPlugin` | Browser escape hatch (`register`/raw GSAP) | Explicit plugin | No Python-helper demo | Real gate registers it; document no dedicated declarative wrapper and safe browser-only example or mark not advertised |

| `GSDevTools` | `GsapTimeline(dev_tools=True)` | Explicit plugin (builder may request it; verify exact behavior) | Timeline lab | Load/API gate only; interactive scrubber UI remains partial; label development-only |

| `MotionPathHelper` | Browser escape hatch / development tooling | Explicit plugin | No user recipe | Load/API gate only; interactive editor remains partial; label development-only |

| `CSSRulePlugin` | Excluded | Rejected by registry | None | Explicitly unsupported; explain CSS variables/normal properties alternative |

| `EaselPlugin` | Excluded | Rejected by registry | None | Explicitly unsupported |

| `PixiPlugin` | Deferred | Rejected by registry | None | Not in current scope; do not imply support |



## Current docs page inventory



| Area | Existing page or artifact | Current coverage | Gap |

|---|---|---|---|

| Integration overview | `docs/integrations/gsap.md` | `Fx` choice table, optional/runtime boundaries, setup/plugin rules, license guidance | Site build passed; broader accessibility and app visual review remain outside automated evidence |

| Quick start | `docs/integrations/gsap/quickstart.md` | Install, app wiring, preset, explicit plugin setup, failure checks | Source-backed sample; Python/API/full-suite and browser checks pass |

| Timelines | `docs/integrations/gsap/timelines.md` | Sequence, overlap, controls, nested timelines, completion events and scroll timelines | Timeline playback/labels/children tested against real GSAP; specific standalone docs app is not independently launched |

| Plugins | `docs/integrations/gsap/plugins.md` | Helper-to-plugin table, asset loading, self-hosting, licensing caveat, unsupported entries | 21 plugin assets checked by suite; workflow evidence varies and is labelled per plugin |

| Scroll and interactions | `docs/integrations/gsap/scroll-and-interactions.md` | Scroll, text/SVG/path, dragging, FLIP and gallery guidance | Selected helper behavior verified in real browser; accessibility/device limits remain |

| Browser runtime | `docs/integrations/gsap/runtime.md` | Runtime API, custom effects, HTMX lifecycle, failure/reduced motion, CSP | Real browser matrix passed; untested history/tool/device limits retained |

| API reference | `docs/integrations/gsap/api-reference.md` | Public signatures and helper summaries, including controls and value semantics | Strict build and tests passed; advanced options still refer to experimental APIs and official GSAP docs |

| Migration | `docs/integrations/gsap/migration.md` | v0.10.3 boundary, `Fx` choice, adoption and rollout steps | Candidate only; no published install version until tag |

| Core effects | `docs/effects.md` | CSS effect catalogue and `Fx` vs GSAP selection guidance | Updated and strict-build verified |

| Generated model references | `docs/llms.txt`, `docs/llms-full.txt` | Regenerated from live registry after docs/nav update | Complete for this candidate generation |

| Demo source docs | `examples/motion_demos/README.md`, each demo README | Launch/catalog information varies by demo | Consolidate prerequisites, plugin list, skills, expected behavior and verified boundaries |

| Demo gallery | `examples/motion_demos/gallery.py` | Three flagship links plus remaining recipes | Add docs catalog with concept and verification mapping |

| Engineering tracker | `REMEDIATION_TRACKER.md` | Extensive historical RM claims and work log | Reconcile stale claims with current tests and separate implementation completion from release evidence |

| Self-validation | `SELF_VALIDATION_REPORT.md` | 88 requirement dispositions; known partials | Reconcile W-xx demo status, test snapshots and claims against current gallery/source |



## Evidence map and outstanding source audit



### What changed since the v0.9.x baseline



The Git review confirms that the framework documentation was not simply frozen at v0.9.0. Between `v0.9.1` and the `v0.10.3` tag, Git records **115 changed files, 10,658 insertions and 288 deletions**. The tagged releases added the v0.10 mobile component wave, responsive collections/DataTable work, ML diagnostics, offline PWA components, agent UI/protocol, additional layouts/utilities, a Three.js integration, tests, and documentation/discovery updates. The tagged changelog says component/API counts and six docs pages were synchronized for v0.10.3. This resolves the historical docs question in part: the baseline docs did receive major updates, but the GSAP page remained shallow.



The actual `v0.10.3` GSAP implementation still pins **3.12.5** and has no `GsapTimeline`/Faststrap external motion runtime in that tag. The current uncommitted working tree changes the integration to GSAP **3.15.1**, adds the external CSP-oriented runtime, timeline DSL and helpers, browser tests, and fourteen motion demos. Therefore the v0.11 release notes need a clean boundary: v0.10.0–v0.10.3 framework changes are already tagged history, while Motion work belongs to the candidate only if it is deliberately included in the eventual candidate commit.



### Source/test assertion crosswalk (source-reviewed; current browser suite rerun 2026-12-18)



| Evidence file | What its assertions cover | What they do not establish |

|---|---|---|

| `tests/test_integrations_gsap.py` | Asset URL construction and plugin validation; app header setup; generated attrs; preset aliases; serialization; Python-side validation; timeline markup; helper metadata and wrappers | Browser behavior, visual correctness, actual plugin playback, keyboard behavior, accessibility audit |

| `tests/browser/test_gsap_lifecycle.py` | Faststrap orchestration using deterministic browser fakes: scoped timeline calls, positions/fromTo/keyframes/nesting, root mounting, HTMX teardown, controls, plugin object lifecycle, custom effect cleanup, reduced motion/no-JS/CSP response | Real GSAP semantics for each helper or complete user-visible plugin output |

| `tests/browser/test_gsap_real_engine.py` | Real GSAP 3.15.1 timeline playback, labels/nested/tweened values; helper-generated DrawSVG/MorphSVG/MotionPath playback; real ScrollTrigger, batch, SplitText, Draggable+Inertia, Observer, ScrollSmoother; teardown and reduced-motion transitions | Full accessible interaction; every real browser/HTMX version/device; selector-based MotionPath variant |

| `tests/browser/test_gsap_gates.py` | Real plugin distribution loading; random/quickSetter/utils, custom ease families, ScrambleText/Text safety, SplitText link preservation, ScrollTo/focus, coalesced refresh, performance budget thresholds, 20-swap resource counts; presence of GSDevTools/MotionPathHelper globals | It creates DrawSVG/MorphSVG/MotionPath markup but does not assert their resulting animation. Presence of DevTools globals does not prove their interactive workflows. Its emulated 375px Chromium performance is not physical Android evidence. |

| `tests/browser/test_motion_demo_htmx.py` | Selected DEMO-12 replacement/OOB/append behavior with HTMX 2 and 4 and responsive/reduced-motion checks | All examples' distinct controls, all app-specific route states, history-cache edge cases beyond those assertions |

| `tests/browser/test_motion_demos_render.py` | Demo routes render at selected viewport widths/reduced motion; JS-disabled server content remains | Full visual design review, every animation/control, assistive technology |

| `tests/test_motion_demos.py` | Demo route/component structure and declared requirements | Browser appearance or actual animation playback |



This crosswalk combines source review with the 2026-12-18 local run: the dedicated browser matrix passed **26 tests** against pinned local assets. Full-suite and static quality results are recorded in the current project status once their runs finish.



### Exact callable signatures at the audited source tree



These are source-derived (`src/faststrap/integrations/gsap.py`), with `**kwargs` included because it is part of the accepted public call shape. The final docs should use rendered, human-readable API tables and explanations rather than expose this raw inventory alone.



```text

gsap_assets(*, version=GSAP_VERSION, cdn_url=None, include_init=True, defer=True,

            plugins=(), asset_base=None, static_url="/static")

add_gsap(app, *, version=GSAP_VERSION, cdn_url=None, include_init=True, defer=True,

         plugins=(), asset_base=None, static_url="/static")

Gsap.attrs(preset="fade-up", *, duration=None, delay=None, ease=None, stagger=None,

           method="from", vars=None, to_vars=None, keyframes=None, repeat=None,

           yoyo=None, mobile=None, timeline_id=None, trigger="load", **kwargs)

Gsap.fade_attrs(**kwargs); Gsap.fade_up_attrs(**kwargs); Gsap.fade_down_attrs(**kwargs)

Gsap.slide_left_attrs(**kwargs); Gsap.slide_right_attrs(**kwargs)

Gsap.scale_attrs(**kwargs); Gsap.pop_attrs(**kwargs)

Gsap.stagger_attrs(preset="fade-up", *, stagger=0.08, **kwargs)

Gsap.effect(name, *, options=None, plugins=(), mobile=None, **kwargs)

Gsap.custom_ease(name, path, **kwargs)

Gsap.control_attrs(timeline_id, action="play", *, value=None, **kwargs)

Gsap.on_scroll(preset="fade-up", *, start="top 85%", end=None, scrub=False, pin=False,

               once=True, toggle_actions="play none none none", markers=False,

               container_animation=None, mobile=None, duration=None, delay=None,

               ease=None, vars=None, **kwargs)

Gsap.scroll_batch(selector="> *", *, preset="fade-up", start="top 85%", interval=0.1,

                  batch_max=None, stagger=0.08, once=True, duration=0.45,

                  ease="power2.out", mobile=None, **kwargs)

Gsap.scroll_to(target, *, duration=0.8, offset_y=0, ease="power2.inOut",

               auto_kill=True, **kwargs)

Gsap.split_attrs(by="words", *, preset="fade-up", stagger=0.06, duration=0.5,

                delay=None, ease="power2.out", mask=False, auto_split=True,

                scroll=None, mobile=None, **kwargs)

Gsap.scramble_text(text=None, *, chars="upperAndLowerCase", speed=0.6,

                   duration=0.9, reveal_delay=0.1, delay=None, mobile=None, **kwargs)

Gsap.type_text(text, *, duration=1.0, delimiter="", speed=None, delay=None,

               mobile=None, **kwargs)

Gsap.draw_svg(from_value="0%", to_value="100%", *, duration=1.0, delay=None,

              ease="power2.inOut", stagger=None, scroll=None, mobile=None, **kwargs)

Gsap.morph_svg(target_shape, *, duration=0.8, delay=None, ease="power2.inOut",

               shape_index=None, scroll=None, mobile=None, **kwargs)

Gsap.motion_path(path, *, align=None, align_origin=None, auto_rotate=False,

                 start=0.0, end=1.0, duration=2.0, repeat=0, yoyo=False,

                 ease="none", scroll=None, mobile=None, **kwargs)

Gsap.flip(targets="> *", *, duration=0.5, ease="power2.inOut", stagger=0.04,

          scale=True, absolute=False, fade=True, mobile=None, **kwargs)

Gsap.draggable(drag_type="x,y", *, bounds=None, inertia=False,

               edge_resistance=0.65, snap=None, trigger=None, keyboard_step=24,

               mobile=None, **kwargs)

Gsap.observer(observe_type="wheel,touch,pointer", *, on_up_event=None,

              on_down_event=None, on_left_event=None, on_right_event=None,

              tolerance=10, prevent_default=False, mobile=None, **kwargs)

Gsap.magnetic(strength=0.35, *, duration=0.35, ease="power3.out", **kwargs)

Gsap.scroll_smoother(*, smooth=1.2, effects=True, content="#smooth-content",

                     wrapper=None, **kwargs)

Gsap.quick_setter(prop="x", *, unit="px", **kwargs)

Gsap.on_hover(preset="pop", **kwargs); Gsap.on_click(preset="pop", **kwargs)

Gsap.on_focus(preset="pop", **kwargs); Gsap.merge(*attr_dicts)

GsapTimeline(*children, steps, timeline_id=None, defaults=None, repeat=0,

             repeat_delay=None, yoyo=False, paused=False, reversed=False,

             time_scale=None, scroll=None, mobile=None, dev_tools=False,

             on_complete_event=None, **kwargs)

```



Data class fields/defaults:



- `Scroll(trigger=None, start="top 85%", end=None, scrub=False, pin=False, snap=None, toggle_actions="play none none none", once=False, markers=False, pin_spacing=True, horizontal=False, container_animation=None, scroller=None)`.

- `Step(target, preset=None, method="from", vars=None, to_vars=None, keyframes=None, duration=None, delay=None, ease=None, stagger=None, at=None, label=None, scope="component")`.

- `Label(name, at=None)`.

- `NestedTimeline(steps=(), defaults=None, repeat=0, yoyo=False, at=None)`.



`GsapPreset` and `MotionPreset` are aliases over `fade`, `fade-up`, `fade-down`, `slide-left`, `slide-right`, `scale`, `pop`. The docs describe the JSON serialization boundary, experimental stability, core validation constraints, and where behavior remains dependent on GSAP/browser semantics.



Observed test modules: `tests/test_integrations_gsap.py`, `tests/browser/test_gsap_gates.py`, `tests/browser/test_gsap_lifecycle.py`, `tests/browser/test_gsap_real_engine.py`, `tests/browser/test_motion_demo_htmx.py`, `tests/browser/test_motion_demos_render.py`, and `tests/test_motion_demos.py`.



The current candidate run passed **1,190 full-suite tests** and **26 required browser tests** with pinned local GSAP/HTMX/morphdom assets. Black, Ruff, mypy, strict MkDocs, JS syntax, diff check, wheel and sdist checks also passed. The legacy report's partial boundaries remain where current evidence still does not close them.



Remaining inventory/evidence boundaries (not blockers to pushing a pre-release candidate, but not to be represented as verified):



1. Physical-device performance and assistive-technology review.

2. HTMX 4 `history-cache` extension behavior and broad history patterns.

3. Interactive GSDevTools and MotionPathHelper workflows (currently development-oriented and not broadly advertised).

4. Complete visual review of all fourteen examples at additional browsers/devices; current matrix checks selected routes, widths, lifecycle, and reduced-motion/no-JS rendering.

5. Independent checklist sign-off and remote Actions on the pushed candidate commit.

6. Verify distribution version after the agreed `v0.11.0a1` tag; the pre-tag local build naturally reports the next dev version from `v0.10.3`.
