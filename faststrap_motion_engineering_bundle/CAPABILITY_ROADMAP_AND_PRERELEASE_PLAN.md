# Faststrap Motion Capability Roadmap and Pre-release Plan



**Status:** Proposed roadmap; no new capability implementation or package release is authorized by this document alone.

**Purpose:** Map the capability list discussed during planning to today's Faststrap surface, define what “at that level” means in verifiable terms, and order the work toward a scoped pre-release.



## Recommendation



Build toward the breadth of the pasted GSAP capability list, but do not wait for a wrapper around every GSAP API before publishing. First make the currently advertised surface honest, usable, and repeatably verified; then publish a clearly labelled alpha/beta release with a capability map and explicit limitations. Grow the API and examples in compatible releases.



Faststrap is Python-first, not Python-only. Python should make common GSAP work concise and discoverable, while a documented browser-side escape hatch keeps new or specialized GSAP features usable without inventing a parallel animation language. “Premium-looking” describes what a developer can build with good art direction and assets; it is not a framework guarantee.



## Capability map



Status refers to this checkout's implementation and recorded local evidence, not every possible browser, plugin combination, or production deployment.



| Capability from the planning list | Current Faststrap surface | Status and boundary | Roadmap action |

|---|---|---|---|

| Simple fades, slides, hover lift/scale, loading and decorative CSS motion | Core `Fx` classes in `faststrap-fx.css` | **Already shipped without GSAP.** Fixed CSS timing, reduced-motion CSS, no animation runtime. GSAP convenience presets may look similar, but they are not replacements for `Fx`. | Keep `Fx` as the default for simple effects. Do not add duplicate CSS/GSAP component families or apply both to one element for the same effect. |

| Start timing, duration, easing, sequencing, overlap | `Gsap.attrs`, `GsapTimeline`, `Step`, `Label`, `NestedTimeline`, position parameters | **Supported.** Common configurations serialize from Python; browser behavior has timeline coverage. | Keep contract stable; add recipes showing common timing patterns. |

| Repeat, reverse, pause, resume, seek/progress, synchronization | Timeline options, `Gsap.control_attrs`, named timeline via `FaststrapGsap.get()` | **Supported with API caveat.** Timeline control and nested sequences exist; not every GSAP callback/control overload is represented by Python. | Document exact supported operations and add control examples/coverage for public contract. |

| Scroll reveals, pinning, scrubbing, parallax, horizontal stories | `Scroll`, `Gsap.on_scroll`, `scroll_batch`, `motion_path`, `scroll_to` | **Partial-to-strong.** Primitives exist; the catalogue has a scrubbed/pinned recipe. Rich coordinated scenes still require author composition and browser validation. | Add complete scrubbed product story and horizontal chapter recipe; verify teardown, mobile fallback, and keyboard alternatives. |

| Interaction triggers and stagger | `trigger` load/hover/click/focus/in-view, `on_hover`, `on_click`, `on_focus`, `stagger_attrs`, Observer | **Supported for listed interaction patterns.** Complex pointer/ticker interactions remain custom work. | Add menu, modal, drag, and pointer recipes with keyboard/reduced-motion equivalents. |

| Position, size, transform, opacity, color, filters, shadows, CSS variables, SVG/DOM attributes | Generic `vars` and `to_vars` are forwarded to GSAP; `Step` accepts vars and keyframes | **Core path exists, examples and type guidance are incomplete.** It is not a typed Python property catalogue. | Add documented safe examples for CSS custom properties, transforms, filters, SVG attributes, and object targets; test serialization and real browser results. |

| Stagger configuration and keyframes | `stagger` accepts scalar/dict; `Step`/`Gsap.attrs` support keyframes | **Supported with incomplete demonstrated breadth.** GSAP owns semantics; Faststrap should not reimplement them. | Map accepted GSAP config and add real-engine cases for grid/from/ease and keyframe sequencing where supported by current GSAP. |

| Text effects and typography | SplitText, ScrambleTextPlugin, TextPlugin helpers | **Supported, plugin-dependent.** License/asset availability and progressive enhancement must be considered. | Complete recipes for lines/words/scramble/type; retain accessible source text and plugin fallback. |

| SVG drawing, morphing, path motion | DrawSVG, MorphSVG, MotionPath helpers and plugin registry | **Supported, plugin-dependent.** Some advanced path-editing workflows are only partial in the self-validation record. | Add composed logo/illustration example; verify real playback, cleanup, accessibility labels, and plugin requirements. |

| Dragging, inertia, magnetic and gesture input | Draggable, optional InertiaPlugin, `magnetic`, Observer | **Supported primitives.** Inertia requires the plugin; use must remain keyboard accessible. | Add an interactive portfolio-board recipe and verify bounds, snapping, focus, touch, and teardown. |

| Physics-like motion | Physics plugins in registry and real-engine plugin registration evidence | **Partial.** Plugin files/registering are covered; no dedicated declarative Physics2D/PhysicsProps helper or showcase recipe is present. | Add narrowly scoped helper(s) or document `vars`/custom effect as the supported path; prove real property change and cleanup. Do not build a physics simulation framework. |

| Layout transitions and FLIP across HTMX | `Gsap.flip`, lifecycle bridge and HTMX 2/4 handling | **Supported primitive; patterns are under-demonstrated.** A helper is not a full router or shared-element navigation system. | Build catalog filter/sort and card-to-detail transition recipes; assert state capture, swap behavior, focus, and cleanup under supported HTMX versions. |

| Page transitions/navigation | Low-level GSAP/Flip building blocks; no full navigation abstraction | **Partial/not a built-in system.** Cross-route transitions require app-level navigation and history design. | Provide a documented recipe only after ordinary navigation, browser back/forward, reduced motion, and progressive fallback work. |

| GSAP utilities and advanced/new GSAP APIs | Runtime `utils()`/`defaults()`, `get()`, `register()`, custom effects, `quick_setter()` | **Escape hatches exist, Python surface is intentionally incomplete.** Raw JS is required for callbacks and APIs not serializable from Python. | Document browser API contract, examples, ownership rules, and stability. Add typed helpers only for repeated, high-value use cases. |

| 3D rendering | Existing Three.js integration | **Outside this roadmap.** GSAP can coordinate properties; it is not a 3D renderer. | Keep frozen; state the boundary in docs. |



### Claims allowed after the pre-release gate



Use wording like:



> Faststrap Motion is a Python-first integration for building motion-rich FastHTML sites with GSAP. It provides helpers for tweens, timelines, scroll interactions, selected text/SVG/layout plugins, and HTMX lifecycle management, plus a browser-side escape hatch for advanced GSAP APIs. Plugin availability and coverage vary by feature; it is not a complete wrapper for every GSAP API.



Do not claim full GSAP parity, universal plugin support, production readiness across all devices, or that Faststrap alone guarantees premium design.



## Delivery sequence



### Stage 0 — Freeze the release candidate scope



- Reconcile this map against `FASTSTRAP_MOTION_SPEC.md`, `SELF_VALIDATION_REPORT.md`, source, and actual tests.

- Resolve contradictory/stale report wording; distinguish implemented, unit-tested, stub-tested, real-browser-tested, and unverified behavior.

- Identify the exact pre-release version and supported FastHTML, Python, HTMX 2/4, and GSAP version matrix. Do not change the GSAP pin without checking official current docs/assets and compatibility.

- Publish the capability map with the docs and examples. Keep unsupported claims explicitly partial/deferred.



**Exit:** every marketing/API claim has a source path and test/evidence pointer; no known critical or high-severity defect remains open.



### Stage 1 — Close the highest-value capability gaps



1. Physics2D/PhysicsProps: decide whether generic GSAP vars are adequate or whether small typed helpers are justified. Add one concise example for each supported plugin and real-engine assertions of resulting values and teardown.

2. CSS/SVG property recipes: demonstrate custom properties, transforms, filters, SVG attributes, and object-valued tweens using generic vars. Test escaping/serialization; avoid generating a method for every GSAP property.

3. Timeline contract: explicitly document supported `Step` vars, callbacks/serialization limits, repeat/yoyo, positions, keyframes, timeline controls, and named-instance access. Add missing real-engine assertions only where contract evidence is absent.

4. Advanced escape hatch: document `FaststrapGsap.register`, context ownership/disposer behavior, `get`, `utils`, and `defaults`; include one custom plugin/effect example. Keep the external runtime CSP-safe and forbid `eval`.



**Exit:** each item marked supported has a runnable example and appropriate source/API plus browser evidence; deferred items remain clearly marked.



### Stage 2 — Complete high-value experience recipes



- Scrubbed/pinned product narrative with reduced-motion and narrow-screen alternatives.

- Horizontal story/portfolio section with ordinary vertical-scroll fallback and keyboard navigation.

- HTMX catalogue filtering/sorting with FLIP transitions, focus retention, and clean resource ownership.

- A composed typography/SVG scene and a draggable/inertial interaction with keyboard parity.

- Link these from the existing gallery; keep code copyable and no build step required.



**Exit:** each recipe has desktop/mobile screenshots, no-JS/reduced-motion rendering, primary interaction coverage, no console/page errors, and documented plugin/assets.



### Stage 3 — Pre-release candidate verification



- Run complete Python suite and fail-closed real-browser suite with pinned local GSAP and plugin distributions; run HTMX 2 and 4 where supported.

- Run Black, Ruff, mypy, JavaScript syntax, strict docs build, generated-reference checks, `git diff --check`, wheel and sdist builds, and clean-environment install/import/static-asset checks.

- Review screenshots at 375, 768, and 1280 CSS pixels; review keyboard-only and screen-reader behavior; measure a physical mid-range phone before claiming mobile performance targets.

- Review package metadata, changelog, version, license notices, plugin/CDN/self-host deployment guidance, and beta support policy.

- Get remote CI on the exact candidate commit and independent checklist review. Record commit SHA and artifacts.



**Exit:** all pre-release blocking checks pass or are explicitly waived in a signed release note; unresolved limitations are visible to users.



### Stage 4 — Publish a scoped pre-release



- Publish an alpha first if the public API is still changing; use beta only after the API and compatibility matrix are stable enough for real projects to evaluate.

- Prefer a PEP 440 pre-release such as `X.Y.0a1` or `X.Y.0b1`; choose the actual version from current tags/history at release time.

- Publish notes with install command, verified capabilities, plugin/license requirements, supported versions, known gaps, migration/API-stability expectations, and demo gallery links.

- Do not describe it as the final stable release. Gather user issues and compatibility reports before freezing APIs.



## Pre-release checklist



- [ ] Scope and public claim map reviewed against source and tests.

- [ ] No P0/P1 implementation gap open in this release scope.

- [ ] Physics helper/escape-hatch decision and coverage recorded.

- [ ] Required recipes and responsive/accessibility states reviewed.

- [ ] Full tests, real browser matrix, static checks, docs, package build and clean install pass.

- [ ] Remote CI passes on the exact candidate commit.

- [ ] Independent reviewer signs `AGENT_VALIDATION_CHECKLIST.md` or records exceptions.

- [ ] Physical mobile/accessibility evidence or explicit limitations recorded.

- [ ] Version/changelog/license/deployment/known-limitations notes are ready.

- [ ] Release owner approves publishing candidate artifacts.



Publishing is an external release action and remains the final explicit step after the candidate is reviewable.



## What is next



Start with Stage 0: perform a focused evidence reconciliation for this capability map and choose the release scope/version type. Then implement Stage 1 in this order: public contract clarity and raw-GSAP escape hatch docs; generic property examples; physics helper decision and tests. No package publication should happen before Stage 3's candidate gates.



## Authority and related files



- `FASTSTRAP_MOTION_SPEC.md` — engineering contract and stable requirement IDs.

- `SELF_VALIDATION_REPORT.md` — requirement-by-requirement self-validation and remaining conditions.

- `REMEDIATION_TRACKER.md` — local remediation evidence, CI and independent-review status.

- `FLAGSHIP_DEMO_EXAMPLES_PLAN.md` — curated three-flagship presentation work, completed locally.

- `PRACTICAL_DEMONSTRATION_EXAMPLES.md` — original fourteen-demo acceptance brief.
