# GSAP Motion Documentation and v0.11.0 Readiness Plan



**Status:** Candidate verification completed locally; pushed Actions run and independent review remain release gates

**Created:** 2026-12-18

**Purpose:** Turn the current GSAP integration into a comprehensively documented, evidence-backed release candidate. This plan covers documentation and release readiness; it does not publish a package or authorize a GitHub release.



## Executive recommendation



Do not publish v0.11.0 from the present checkout. Use v0.11.0 as the requested target, subject to the first gate below: the latest repository tag is v0.10.3, there is no v0.11.x tag, and the Motion implementation, tests, gallery, and engineering bundle currently exist as uncommitted working-tree changes. First settle the version path and exact source snapshot, then audit and document that snapshot, close evidence gaps for the capabilities we intend to advertise, and run release gates on the exact candidate commit. Publishing remains a separate final action.



This is the only active plan for the GSAP documentation and candidate-readiness slice. `CAPABILITY_ROADMAP_AND_PRERELEASE_PLAN.md` remains a backlog, while audit reports and older prompts/checklists are evidence or references. Do not start parallel feature-expansion plans during this pass.



## Execution snapshot



| Phase | State on 2026-12-18 | Evidence / remaining work |

|---|---|---|

| 0. Version and baseline | **Resolved for candidate** | v0.10.3 is latest tag; v0.11.0 target and `v0.11.0a1` recommendation are recorded. Candidate commit will be frozen by the pending commit/push. |

| 1. API/behavior audit | **Locally reconciled with limits** | Export, helper, runtime, and plugin inventories cross-reference docs/examples/evidence in the ledger; the remaining behavior boundaries are named rather than presented as complete support. |

| 2. Claim evidence | **Local gates passed; external checks open** | Real-engine tests now verify helper-generated DrawSVG/MorphSVG/MotionPath playback. Dev-tool interactions, physical-device and assistive-technology review remain partial. |

| 3. Full docs | **Candidate docs built** | Overview, quick start, scroll/interactions, timelines, plugins/assets, runtime, API reference, and migration are in navigation. LLM docs regenerated; strict MkDocs passed. Individual documentation code blocks are source-backed, while full examples are exercised by the repository suite. |

| 4. Candidate verification | **Local gates complete** | 1,190 tests and 26 browser tests passed; Black, Ruff, mypy, strict docs, JS syntax, diff check and wheel/sdist build passed. A current 0.11 wheel tag will be checked after the prerelease tag. |

| 5. Release decision | **Pending remote gates** | No tag/publication. GitHub Actions must pass on pushed commit; independent reviewer, physical-device and assistive-tech checks remain outstanding. |



The strict documentation build validates navigation and links. The full test suite and real-browser checks validate the tested helper examples and runtime paths. Neither establishes all plugin workflows, all app-specific visual behavior, assistive-technology usability, physical-device performance, or release approval.



## 1. Repository snapshot and audit boundary



### Observed repository state



- Latest tag at audit: `v0.10.3` (`v0.10.2`, `v0.10.1`, `v0.10.0`, `v0.9.1`, `v0.9.0` are also tagged); no `v0.11.x` tag was found.

- The v0.9.x comparison baseline is `v0.9.1`; the current tagged comparison point is `v0.10.3`.

- The feature implementation and supporting evidence are not part of the tagged `v0.10.3` commit yet. The working tree contains modified source/docs/tests and untracked GSAP runtime, browser tests, demos, and the motion engineering bundle. Preserve those changes and audit the exact candidate tree; do not describe them as released or shipped.

- The package uses VCS-derived versioning (`hatch-vcs`), supports Python >=3.10, and has an empty `gsap` extra. GSAP browser assets are loaded separately through Faststrap helpers.

- The current docs nav contains `docs/integrations/gsap.md`, but that page is an overview, not full user or API documentation.



### Required baseline diff



Before editing user-facing docs, prepare a source-backed change map for `v0.9.1..v0.10.3` and the current working tree. Include:



1. Public exports added, removed, renamed, or behaviorally changed.

2. New/changed components, presets, integrations, static assets, scripts, and setup requirements.

3. Changed minimum dependencies, Python/ FastHTML/HTMX assumptions, package files, and release metadata.

4. Existing core `Fx` behavior and where it overlaps visually with GSAP.

5. Tests and evidence added since v0.9.1, separating unit/static, mocked-runtime, real-browser, visual, device, and remote-CI evidence.

6. Migration impact for a user upgrading from v0.9.x and a user already on v0.10.x.



Use source, exports, tests, changelog, package metadata, and actual rendered docs as evidence. Historical plans/specifications are requirements or context, not proof of current behavior. Record the commit/tag or dirty-tree identity used for every audit result.



## 2. Source-backed current Motion surface



The current Python integration in `src/faststrap/integrations/gsap.py` includes:



- Setup/assets: `GSAP_VERSION`, `GSAP_CDN_URL`, `gsap_assets()`, `add_gsap()`; optional plugin names are passed explicitly.

- Generic declarations and presets: `Gsap.attrs()`, named preset helpers, `stagger_attrs()`, `effect()`, `custom_ease()`, `merge()`.

- Controls and scroll: `control_attrs()`, `on_scroll()`, `scroll_batch()`, `scroll_to()`, `Scroll` configuration.

- Text/SVG/path helpers: `split_attrs()`, `scramble_text()`, `type_text()`, `draw_svg()`, `morph_svg()`, `motion_path()`.

- Interaction helpers: `flip()`, `draggable()`, `observer()`, `magnetic()`, `on_hover()`, `on_click()`, `on_focus()`.

- Advanced helpers: `scroll_smoother()`, `quick_setter()`.

- Declarative sequencing: `Step`, `Label`, `NestedTimeline`, `GsapTimeline()` and its scroll/mobile/dev-tools options.

- Convenience wrappers and aliases: `GsapReveal`, `Motion`, `GsapPreset`, `MotionPreset`.

- Browser runtime API in `src/faststrap/static/js/faststrap-gsap.js`: `init`, `destroy`, `refresh`, `register`, `get`, `flipCapture`, `utils`, and `defaults`.

- Plugin registry currently includes 21 names: ScrollTrigger, ScrollToPlugin, SplitText, ScrambleTextPlugin, TextPlugin, DrawSVGPlugin, MorphSVGPlugin, MotionPathPlugin, CustomEase, CustomBounce, CustomWiggle, EasePack, Flip, Draggable, InertiaPlugin, Observer, ScrollSmoother, Physics2DPlugin, PhysicsPropsPlugin, GSDevTools, and MotionPathHelper. CSSRulePlugin and EaselPlugin are explicitly excluded; PixiPlugin is deferred.



The core `Fx` API remains the lightweight CSS path. Similar appearance does not make it duplicate functionality: GSAP adds configurable properties/timing, sequencing, triggers, plugins, and managed lifecycle. Docs must give a practical selection rule and prevent stacking both APIs on one element for the same effect.



## 3. Audit findings and documentation/evidence gaps



Treat each item as open until the relevant code and rendered user docs are reconciled:



1. **Setup currently hides a critical plugin requirement.** `add_gsap(app)` loads core GSAP plus the Faststrap runtime; it does not infer plugins from helpers or markup. A demo using SplitText, Flip, ScrollTrigger, DrawSVG, and similar functionality must call `add_gsap(app, plugins=(...))` with the exact required names. The quickstart and every recipe need to show this correctly.

2. **Installation wording is misleading/incomplete.** `faststrap[gsap]` is an empty extra; the Python integration ships in Faststrap and browser GSAP assets are separate CDN/self-hosted assets. Explain when no extra is needed and how an offline/self-hosted deployment supplies the complete matching asset set.

3. **The page omits large public surfaces.** It does not provide complete signatures/options for `GsapTimeline`, `Step`, `Label`, `NestedTimeline`, `Scroll`, helper methods, or the runtime API. There is no helper-to-plugin matrix, full recipe guide, error guide, or migration guide.

4. **Serialization is a contract that needs precision.** Python helpers JSON-serialize configuration into HTML attributes. Document accepted JSON-compatible values, escaping/attribute constraints, selector and target semantics, and that Python callables cannot be serialized as GSAP callbacks. The current timeline surface exposes `on_complete_event`; document its actual browser event contract. For function-valued GSAP options use the documented browser-side extension path only after its contract is verified.

5. **The current API itself marks much of the Motion surface experimental.** `@experimental` is defined to mean the API will likely change. For the intended v0.11.0 pre-release, preserve those warnings and state the compatibility boundary. Before any later stable compatibility promise, explicitly promote only the verified subset and decide which experimental APIs remain outside that promise.

6. **Runtime API docs are incomplete.** `flipCapture`, `utils`, and `defaults` are present in the runtime and need supported signatures, ownership, cleanup, and examples. Do not document internal implementation details as stable public APIs without a compatibility decision.

7. **Physics has registry but no dedicated Python helper.** Physics2DPlugin and PhysicsPropsPlugin can be registered through the browser escape hatch, but there is no narrow declarative Python helper. Recommend documenting these as advanced browser-side plugin usage for this release, with an explicit no-wrapper statement; defer helper implementation unless a real user case cannot be handled safely through the generic/escape-hatch layer.

8. **Some plugin behavior is not equally evidenced.** The self-validation report marks real DrawSVG/MorphSVG/MotionPath behavior partial, GSDevTools interaction partial, and MotionPathHelper editing partial. Loading a script is not proof of feature behavior. For each capability either add a focused real-browser verification plus a runnable example, or clearly label it experimental/advanced and state the tested boundary. Do not claim full plugin support from registry presence.

9. **The current evidence report has historical/stale rows.** Reconcile it with current gallery files and tests, particularly older W-xx recipe statuses. Keep physical Android, remote CI, screen-reader/focus, HTMX history-cache, and interactive dev-tool boundaries explicit if still not evidenced.

10. **Asset, license, and deployment details require fresh verification.** Confirm the exact pinned GSAP version, plugin filenames/availability, CDN and self-host behavior, and current official licensing terms for the intended use immediately before release. Do not copy an old license summary as timeless advice.

11. **Repeat registration/configuration semantics need an example.** `add_gsap()` warns when called again with different settings and merges plugin names using earlier configuration; document the preferred one-time app setup and explain the warning/merge behavior.

12. **Accessibility/progressive enhancement needs a complete guide.** Define server-rendered state, no-JS behavior, reduced-motion behavior, keyboard/focus behavior for interactions, text/SVG state, and how to keep essential content visible if scripts/plugins fail.

13. **The `Fx` and GSAP overlap needs an explicit guide.** Include a decision table showing CSS `Fx` vs GSAP and a migration example, rather than presenting parallel preset catalogues that make the APIs look redundant.



## 4. Required documentation deliverables



Use the existing `docs/integrations/gsap.md` route as the landing page and split deep content into focused pages under `docs/integrations/gsap/`. Update `mkdocs.yml` so the navigation follows a beginner-to-advanced path, and update generated LLM docs only after the final pages are stable.



### Page sequence (least to highest detail)



1. **Choose motion in Faststrap** — `Fx` vs GSAP, when to use each, what Motion does and does not promise, browser requirement, progressive-enhancement rule.

2. **Quick start** — install/import, minimal app setup, correct `add_gsap()` placement, first visible animation, run instructions, expected behavior, and common setup failure checks.

3. **Core tween recipes** — presets, `from`/`to`/`fromTo`/`set`, vars, duration/delay/ease, stagger, scoped selectors, reusable effect and custom ease.

4. **Timelines** — `GsapTimeline`, `Step`, labels, nested timelines, position syntax, defaults, repeat/yoyo, play state, controls, completion events, and limits on Python callbacks.

5. **Scroll motion** — `Scroll`, ScrollTrigger setup, scroll batch, scroll-to, mobile mode, start/end/scrub/pin/refresh behavior, layout and reduced-motion guidance.

6. **Interaction and dynamic content** — hover/click/focus, Draggable/Observer, FLIP capture/apply, HTMX lifecycle, repeated swaps, cleanup and event ownership.

7. **Text, SVG, and paths** — SplitText, ScrambleText, TextPlugin, DrawSVG, MorphSVG, MotionPath. Include exact plugin setup, markup constraints, visible fallback, tested browser behavior, and accessible text requirements.

8. **Advanced plugins and browser escape hatch** — custom plugin registration/effects, Physics2D/Props usage, ScrollSmoother, GSDevTools, MotionPathHelper, `FaststrapGsap` API, advanced configuration. Explicitly separate end-user production APIs from development-only tools and unsupported plugins.

9. **API reference** — every exported public function/class/type and runtime method with signature, defaults, accepted values, generated attributes/events, required plugin assets, serialization constraints, lifecycle, accessibility, errors, and stability status.

10. **Deployment, assets, CSP, and troubleshooting** — CDN vs self-host, `asset_base`, custom `cdn_url`, static URL resolution, script order/defer, CSP headers/nonces policy, offline deployments, fail-closed symptoms, duplicate app setup, plugin/version mismatch, selectors, refresh/lifecycle and performance diagnostics.

11. **Upgrade from v0.9.x / v0.10.x** — version/path decision, changed exports and behavior, CSS effects relationship, migration examples, removed/deferred functionality, and known limitations.

12. **Complete example gallery** — retain the three flagship demos and eleven recipes, but add a catalog with skill level, prerequisite plugins, code links, routes/launch commands, motion concepts illustrated, no-JS/reduced-motion behavior, and verified status per example.



### Per-feature documentation contract



For every public helper, plugin, or runtime method, the page/API reference must answer:



- What it is for and when to choose it.

- Exact import and callable signature, parameter types/defaults, accepted enum values, validation and errors.

- A minimal copy-pastable FastHTML example and complete setup requirements.

- Whether it emits JSON/HTML data attributes, event names/details, selectors, or direct browser calls.

- Required GSAP plugin name(s) and asset scripts; whether it is core-only, plugin-dependent, browser escape hatch, development-only, experimental, partial, or unsupported.

- Lifecycle behavior on initial render, HTMX swap/history navigation, refresh, and destroy; cleanup/ownership requirements.

- No-JS, missing-runtime/plugin, reduced-motion, keyboard, screen-reader, focus, and visible-content behavior, or a clear statement of unverified boundaries.

- Known incompatibilities, performance tradeoffs, browser assumptions, and links to runnable verified examples/tests.



No helper counts or representative samples count as complete documentation. Maintain an API-to-doc-to-example-to-evidence ledger with one row per exported symbol and registered plugin; each row must be marked `documented + evidenced`, `documented limitation`, or `not advertised` with an owner/action. Do not mark a row complete just because a nearby feature is described.



## 5. Example quality standard



Every public recipe must be a self-contained, runnable FastHTML example or link to a runnable gallery route. It must include imports, app setup, the exact plugin list, required markup/assets, launch command, and expected result. Each example should explain the visual intent and the GSAP concepts being demonstrated, not merely show an attribute dump.



At minimum, the gallery must demonstrate:



- A first-animation entrance and a clear `Fx` alternative.

- Sequential and overlapping timeline steps, labels, and controls.

- Staggered cards or list content.

- Scroll-triggered section/reading flow, with mobile and reduced-motion policy.

- HTMX replacement that proves no duplicated triggers/listeners/timelines after repeated swaps.

- One keyboard-operable interaction and one FLIP state change.

- Text and SVG examples only where their real plugin behavior is verified.

- One advanced plugin/escape-hatch example clearly labeled for senior developers.



All demos must keep essential text/content visible if GSAP or a plugin fails, avoid relying on motion to communicate meaning, and avoid overlapping CSS `Fx` and GSAP on the same element for the same effect. Document known test limitations beside each demo.



## 6. Execution phases and completion gates



### Phase 0 — Freeze scope and establish the candidate baseline



- Record the user's correction: v0.11.0 is the intended next version after v0.10.3. The absent v0.11 tag is expected because this candidate has not been released; it is no longer an open version-path question.

- Earlier planning in this thread favored a pre-release for real-world evaluation while maturity work continues. Keep that as the working recommendation for v0.11.0; choose alpha vs beta after the API-stability audit, and only recommend a stable release if the evidence and compatibility contract support it. Identify the exact source tree/commit to document; separate existing user changes from candidate release changes without discarding anything.

- Decide and document maturity labels for individual new GSAP APIs and align README classifiers, changelog, docs, and version metadata with the selected pre-release channel.

- Declare included and deferred capabilities. Recommended: document/verify the existing scope; do not add broad new motion APIs in the docs pass.



**Gate:** one immutable audit baseline and a written release scope exist.



### Phase 1 — Complete API and behavior audit



- Diff v0.9.1 to v0.10.3 and the candidate working tree.

- Inventory `faststrap.__all__`, integration exports, runtime public methods, plugin registry, demos, and package artifacts.

- Trace each helper through Python generation, HTML attributes, browser runtime, plugin registration, HTMX lifecycle, errors, and tests.

- Build the API-to-doc-to-example-to-evidence ledger; resolve discrepancies in source or narrow claims before drafting docs.

- Reconcile `REMEDIATION_TRACKER.md`, `SELF_VALIDATION_REPORT.md`, current tests, and gallery statuses against the frozen baseline.



**Gate:** no undocumented exported Motion symbol or registry plugin is silently treated as supported; all open items have a documented disposition.



### Phase 2 — Close release-claim evidence gaps



- Add or update focused checks/examples only for capabilities selected for v0.11.0 claims.

- Prioritize real-browser behavior for SplitText/Scramble/Text, DrawSVG/MorphSVG/MotionPath, Flip, Draggable/Observer, ScrollTrigger/ScrollSmoother, controls, and repeated HTMX swaps as applicable.

- Verify plugin loading with exact CDN/self-host assets and fail-closed behavior; test server-rendered visibility and reduced motion.

- Record physical-device, screen-reader, remote CI, HTMX 4/history-cache, and interactive tooling checks as pending unless actually exercised.

- If evidence cannot be completed, mark the capability limitation and do not imply broad support in marketing or docs.



**Gate:** every advertised example has runtime evidence appropriate to its claim; limitations remain visible.



### Phase 3 — Write the full documentation set



- Draft the twelve-page sequence above from the audited API, in beginner-to-advanced order.

- Add a complete API reference and per-helper/plugin matrix; avoid a symbol catalogue without explanations and runnable usage.

- Add complete example setup and exact plugin requirements; cross-link docs, gallery, API, source reference, and troubleshooting.

- Update navigation, integration landing page, README pointers, changelog draft, and LLM-generated docs.

- Review wording against source so experimental/partial/plugin-only behavior is not described as a Python helper or guaranteed feature.



**Gate:** the coverage ledger has no blank rows; all pages build, links resolve, and examples map to verified behavior or explicit limitations.



### Phase 4 — Documentation and package verification



- Build MkDocs with strict warnings; check internal links, anchors, navigation, and generated LLM pages.

- Run each documented example using the candidate package/source and exact assets it specifies; verify server render and real browser behavior where claimed.

- Build wheel and sdist, install into a clean environment, and inspect that all required runtime/static JS assets are included.

- Re-run the repository's full agreed local quality gates and fail-closed browser suite on the exact candidate commit. Record actual command lines, environment, counts, skips, and failures; do not reuse previous run claims.

- Obtain remote CI and independent review on the exact candidate commit; preserve any unverified boundary.



**Gate:** candidate source, docs, package contents, and evidence all refer to the same commit/version.



### Phase 5 — Release decision package



- Prepare final changelog and migration notes, version metadata/tag proposal, release notes, known limitations, GSAP asset/licensing/deployment statement checked against current official terms, and verification report.

- Confirm repository/worktree cleanliness for the candidate commit and ensure no unrelated local artifacts are included.

- Present the complete, reviewable release package for the user's final go/no-go. Only after explicit release authorization proceed with tag, publish, or announcement.



**Gate:** release authorization is the final step, not an assumption made by this plan.



## 7. Acceptance criteria



This pass is complete only when all conditions below are true:



1. The v0.9.1 → tagged history → candidate working-tree change map is complete and source-backed.

2. The version path and release stability label are explicitly resolved; v0.11.0 is not presented as published before it is.

3. Every public Motion export/runtime method and every plugin registry entry appears in the coverage ledger with an accurate status and disposition.

4. Each capability described as supported has a correct setup recipe, plugin list, fallback/accessibility behavior, runnable example, and suitable evidence; otherwise it is clearly limited or not advertised.

5. The docs teach beginner and advanced workflows from setup through deployment, troubleshooting, API limits, migration, and examples.

6. Core `Fx` remains clearly distinct and non-duplicated; docs give a practical selection rule.

7. MkDocs strict build, generated docs, package-content inspection, clean-install/example checks, local quality gates, remote CI, and independent review have recorded results against the same commit.

8. Remaining physical-device, assistive-technology, browser, lifecycle, or licensing boundaries are plainly stated rather than concealed by a passing aggregate test count.

9. Final changelog/release package is ready for review, and no external release action has occurred without final authorization.



## 8. Current next action



The user corrected the target line to v0.11.0 after v0.10.3 and favored a pre-release while maturity work continues. Recommend `v0.11.0a1` after the pushed candidate's GitHub Actions run succeeds. The source/docs/tests are currently being prepared as one candidate commit; no tag or publication has occurred. The 2026-12-18 local run passed 1,190 tests, 26 required browser tests, Black, Ruff, mypy, strict MkDocs, JavaScript syntax, diff checks, and wheel/sdist build. Physical-device/assistive technology, HTMX 4 history-cache, interactive dev-tool, independent review, and remote Actions remain open as documented in the status and ledger. Recheck all results against the exact pushed commit before the release tag.



## 9. Evidence sources to inspect during execution



- `src/faststrap/integrations/gsap.py`

- `src/faststrap/static/js/faststrap-gsap.js`

- `src/faststrap/__init__.py` and `src/faststrap/integrations/__init__.py`

- `src/faststrap/core/effects.py` and the shipped CSS effect assets

- `tests/test_integrations_gsap.py` and `tests/browser/test_gsap_*.py`

- `examples/motion_demos/` and `tests/test_motion_demos.py`

- `docs/integrations/gsap.md`, `mkdocs.yml`, `CHANGELOG.md`, `README.md`, `ROADMAP.md`

- `faststrap_motion_engineering_bundle/REMEDIATION_TRACKER.md`

- `faststrap_motion_engineering_bundle/SELF_VALIDATION_REPORT.md`

- `faststrap_motion_engineering_bundle/PRACTICAL_DEMONSTRATION_EXAMPLES.md`

- `pyproject.toml`, Git tags/history, build configuration, wheel/sdist contents
