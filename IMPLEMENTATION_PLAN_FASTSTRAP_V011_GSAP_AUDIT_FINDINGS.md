# Faststrap v0.11 GSAP Audit Findings — Implementation Plan

**Status:** Implementation slice completed; release closure remains open  
**Baseline:** `v0.11.0a1` (`4bf87af`) and checkout HEAD `1c1fc68`, audited 2026-12-18  
**Inputs:** `FASTSTRAP_V0110A1_GSAP_INDEPENDENT_AUDIT.md` and the user-provided Gemini audit text.  
**Scope:** Resolve actionable runtime/API defects, close verification gaps, and align claims with demonstrated behavior. Keep GSAP optional, Python-first, HTMX-compatible and progressively enhanced. No broad architecture rewrite, new animation engine, bundler, or unrelated Three.js work.

## 1. Recommendation

Use a staged, behavior-first remediation. Preserve the current architecture unless a minimal fix cannot meet the contract. First reproduce and classify each report finding with regression tests; then fix high-confidence correctness/lifecycle issues; then verify assets, CSP and packaging; finally reconcile docs, independent evidence and release gates. Do not start the full runtime refactor before the interaction/cleanup tests establish which paths actually leak or conflict.

The Gemini review contributes several concrete candidates absent from the first audit: static runtime delivery when Bootstrap CDN mode is used; `Gsap.merge()` accepting incompatible declarations; media-query re-entry ownership; global teardown on history snapshot; asynchronous triggers escaping context; ignored `type_text(speed)`; and the single-branch feature dispatcher. These are not all equally established. The plan treats them as **reproduce first**, rather than copying their severity labels as fact.

## 2. Design constraints

- Keep public imports, names, call signatures and current documented defaults unless a confirmed defect makes the behavior unusable. Where changing experimental behavior, state the migration consequence.
- Keep ordinary server-rendered content available with JavaScript disabled, missing GSAP/plugins, malformed declarations and reduced motion.
- Preserve explicit plugin selection and avoid bundling third-party GSAP/plugin files into Faststrap.
- A Faststrap-owned animation/listener/observer/trigger must have one owner, a cleanup path, and a repeatable mount/destroy contract.
- HTMX append must preserve existing nodes; replace/remove must clean the replaced subtree; history save must not permanently disable unrelated retained nodes.
- Distinguish GSAP’s external executable-script CSP requirements from its inline-style animation behavior.
- Tests should assert visible/computed browser behavior and resource counts, not only generated markup.
- Keep all changes in the v0.11 motion scope. Do not alter Three.js or unrelated components.

## 3. Finding reconciliation

Severity reflects likely user impact after reproduction, not the Gemini audit’s severity labels. Items marked **verify** need a minimal proof before selecting a code fix.

| Plan ID | Finding | Source | Initial priority | Disposition |
|---|---|---|---|---|
| M-01 | Default `from` preset may animate to opacity 0 / preset start state | Independent audit F-01 | Closed — not a defect | Real GSAP 3.15.1 browser test seeks `GsapReveal` to completion and observes computed opacity 1. The original audit misread GSAP `from()` semantics; no runtime change is appropriate. Regression retained. |
| M-02 | Faststrap runtime URL may 404 when `add_bootstrap(use_cdn=True)` or standalone `add_gsap()` | Gemini F-01 | Fixed in current working tree | Reproduced with TestClient (404); `add_gsap()` now mounts Faststrap static files if needed. Route test passes. |
| M-03 | `Gsap.merge()` may accept declarations that runtime dispatch silently drops | Gemini F-02 | Fixed for supported combinations | Magnetic is explicitly orthogonal and now composes with the primary tween; conflicting primary declarations raise `ValueError`. Merge and real-browser regressions pass. |
| M-04 | `gsap.matchMedia()` re-entry may leave stale `namedInstances` and duplicate/leaked owned resources | Gemini F-03 | Fixed for owned mount records | Responsive activation cleanup now replaces named timeline ownership; repeated viewport transitions return the current timeline. Timeline re-entry verified; Draggable/Observer/pointer resource-count matrix remains a coverage gap. |
| M-05 | History save globally destroys animations outside partial swap target | Gemini F-04 | Fixed for tested HTMX history path | Snapshot handler temporarily removes Faststrap initialization markers from HTMX 2's history element for the synchronous snapshot and restores them without destroying/replaying live animations. Persistent retained animation survives tested history navigation under HTMX 2 and 4; broader cache/OOB/morph combinations remain open. |
| M-06 | Async hover/click/focus/in-view tweens may be outside GSAP context and may stack/restart badly | Gemini F-05 | Fixed for owned trigger animations | Trigger-created tweens are added to the active context and existing target animation is killed before retrigger. Real-engine hover teardown regression passes; every trigger type is not individually browser-tested. |
| M-07 | `type_text(speed=...)` may serialize but runtime ignore it; helper requires TextPlugin although implementation uses custom character tween | Gemini F-06 | Fixed in current working tree | `speed` now means characters/second; invalid non-positive/non-finite values fail validation; helper no longer requests unused TextPlugin. Python and real-engine text tests pass. |
| M-08 | Mixed feature declarations dispatch through early-return chain; orthogonal behaviors may not compose | Gemini F-02 | Fixed with explicit composition boundary | One primary declaration is allowed per merged element; magnetic is supported as an orthogonal enhancer. Other mixed primary declarations are rejected instead of silently dropped. |
| M-09 | Runtime and tests overstate “strict CSP-safe” because `style-src` is not tested | Independent audit F-02 | Resolved for tested policy | Real GSAP browser test passes with explicit `script-src 'self'` and `style-src 'self'`, observes intermediate computed opacity and completion, with no CSP console violations. Runtime docs now state this tested policy; do not generalize beyond it. |
| M-10 | Draggable keyboard path ignores configured axes/current transform and lacks usage instructions | Independent audit F-05 | Runtime behavior fixed; docs/accessibility boundary remains | Keyboard motion starts from current GSAP x/y and changes only configured axes. Regression covers nonzero position and x-only movement. This remains an accessibility aid, not a complete accessible drag widget; app instructions and assistive-technology review remain. |
| M-11 | Generic Python JSON vars do not support callable callbacks; internal completion handler owns `onComplete` | Independent audit F-06 | P2 | Specify callback boundary; use named DOM events or external JS custom effects. |
| M-12 | Per-element failure isolation may allow one invalid declaration/control to interrupt a whole `init()` pass | Independent audit F-04 and third Gemini audit | Fixed and browser-verified | A registered effect throws; its content stays visible/uninitialized while a valid sibling mounts. |
| M-13 | Candidate wheel/sdist inclusion and installed runtime serving unverified | Independent audit F-03 | Verified on current working-tree build; exact release commit remains gated | Built wheel/sdist, inspected both for the runtime, installed the wheel into a clean target and fetched the runtime route (200). This is a development artifact, not a frozen release candidate. |
| M-14 | Real test/static/browser checks and human/device validation not independently closed | Both audits | Local code gates passed; remote/human/device evidence remains release-gated | Final full local suite: 1193 passed, 9 warnings. Black, Ruff, mypy, Node syntax, diff check, strict docs build, wheel/sdist and clean-install route check passed. `gh` is unavailable; remote `main` remains at `1c1fc68`, and local `main` contains two unpushed commits beyond it. Independent review, physical-device performance and assistive-technology review remain open. |
| M-15 | Plugin registry can be mistaken for full helper/workflow support or redistribution permission | Both audits and third Gemini audit | Documentation boundary retained; current terms reviewed | Docs distinguish helper-backed, browser API-only and development-oriented entries. The current official standard license was reviewed and linked; Faststrap does not bundle GSAP files. |

### Gemini findings not accepted without proof

- **“`add_gsap()` definitely 404s under CDN mode”:** static URL code needs a direct integration check with the actual FastHTML routing and `resolve_static_url()` behavior. Confirm `GET /static/js/faststrap-gsap.js` in both CDN and standalone setups before assigning defect status.
- **“All async tween calls are outside context”:** GSAP contexts can record work created during context-bound callbacks; verify the runtime’s exact `currentCtx` and matchMedia callback timing with real GSAP before changing it.
- **“history save always breaks partial navigation”:** the global `destroy(document)` is direct evidence of broad teardown, but prove whether this event fires for partial `hx-push-url` and whether restored/reinitialized page behavior recovers. Do not assume history semantics are identical across HTMX 2 and 4.
- **“`type_text()` requires TextPlugin”:** source currently implements typing by animating a JS count and assigning `textContent`; the Python helper requests TextPlugin and emits `speed`, while runtime uses duration and ignores speed. The mismatch is real; the intended contract needs a decision before changing API/plugin behavior.

## 4. Phased implementation sequence

### Phase 0 — Freeze baseline and write failing reproductions

**Goal:** convert report claims into executable observations before mutation.

1. Record exact commit, tag, `git status`, Python/Node/Playwright versions, configured CI commands and local GSAP/HTMX distribution paths.
2. Establish a working test environment without touching unrelated files; run focused Python GSAP tests and relevant browser suites with fail-closed browser environment variables.
3. Add or stage regressions for M-01 through M-12 in dedicated test cases. Prefer Playwright real GSAP for animation state/lifecycle; use HTMX 2 and 4 pinned runtime assets for lifecycle; stubs remain useful for exceptional/error paths.
4. For each candidate finding, record reproduction result, severity, and intended behavior. A Gemini-only claim that does not reproduce becomes “not confirmed” with evidence rather than a code change.

**Exit gate:** each source-level defect has a failing regression or a written reason it is not reproducible. No implementation starts while the affected API contract remains ambiguous.

**Progress:** baseline identity was captured at HEAD `1c1fc68452cfe20114916d14135bb0a706186a3e`. Temporary Playwright and pinned GSAP/HTMX distributions were installed outside the repository; cached Chrome was explicitly selected. M-01 was withdrawn after real-browser verification. M-02, M-03 and M-07 were reproduced before correction. The implementation and verification outcomes are tracked below; broad trigger/resource-count, failure-isolation, complete HTMX lifecycle, and exact frozen-candidate release evidence remain bounded/open.

### Phase 1 — Core tween and API contract correctness

M-01 is closed as a false positive by real-browser verification. Continue this phase with M-07 and M-11.

1. Preserve the passing real-engine regression for the default visible `from` endpoint; no change is needed for M-01.
2. Resolve `type_text`: either implement the documented `speed` behavior with deterministic timing or remove the unused parameter through an experimental API deprecation path. Align `plugins=` requirement with actual runtime implementation; test no unnecessary plugin request and missing plugin fallback where appropriate.
3. Document JSON-serializable vars, unsupported function callbacks, and supported lifecycle events. Preserve Faststrap's internal completion callback; do not evaluate serialized strings as functions.

**Exit gate:** each accepted text option affects observable behavior; docs and signatures match actual browser execution.

**Progress:** M-07 implemented. `speed` is characters per second, `duration` remains used when speed is omitted, invalid speed is rejected, and the helper no longer declares a TextPlugin dependency. The plugin and API docs were aligned. Focused Python suite (36 tests) and real-browser/HTMX suite (9 tests) pass at this checkpoint.

M-11's existing Python/JSON boundary was confirmed and clarified in the API documentation: callables are not serialized; use runtime named events or a custom effect. No callback API change was needed.

### Phase 2 — Declaration composition and runtime dispatch

Handle M-03 and M-08.

1. Enumerate declaration families: primary animation (preset/timeline/batch/split/text/SVG/FLIP/effect) and orthogonal behavior (interaction bindings, quick setter, scroll-to/control, plugin requirements).
2. Define a compatibility table for combinations. `Gsap.merge()` must either compose supported orthogonal features or raise a clear `ValueError` for incompatible primary declarations.
3. Update Python merge validation and runtime dispatch together. Avoid a large refactor unless tests show the early-return structure cannot safely support the intended combinations.
4. Add tests for the existing combined magnetic + draw + scroll-to case, preset + magnetic, every forbidden primary pair, plugin union and attribute collision behavior.

**Exit gate:** no combination documented as supported is silently ignored; unsupported pairs fail during Python construction where possible and are safely isolated in browser runtime otherwise.

**Progress:** magnetic pointer binding was moved ahead of primary dispatch. `Gsap.merge()` now rejects multiple primary declarations while allowing the supported magnetic enhancer. Python tests cover conflicting declarations, and a real-GSAP regression verifies the merged fade + magnetic element owns both quick tweens and its opacity tween. This is the declared composition boundary for this slice; other bespoke manually authored attribute combinations are not promised.

### Phase 3 — Lifecycle ownership, responsive changes, repeated triggers

Handle M-04, M-05 and M-06.

**Progress:** responsive cleanup now replaces named timeline references on re-entry; retained-page animation is reinitialized after HTMX history snapshots; async trigger tweens are context-owned and killed on retrigger/teardown. Real-browser checks cover responsive named timeline identity, persistent nodes through HTMX 2/4 history navigation, and hover cleanup. Draggable/Observer/pointer resource-count stress testing and all trigger variants remain unverified.

1. Create real-engine resize tests switching desktop/mobile repeatedly for a named timeline, Draggable, Observer, magnetic and `mobile="off"/"simple"`. Assert `get(id)` returns the live instance, listeners/instances do not grow, and destroy removes only owned resources.
2. Place lifecycle updates/cleanup at the actual `matchMedia` callback boundary. Keep the current public runtime API and preserve remount behavior.
3. Exercise repeated hover/click/focus/in-view activation, rapid retrigger, teardown before completion, and reduced-motion preference changes. Define play/restart/reverse semantics; ensure created animations are context-owned or explicitly killed.
4. Reproduce partial HTMX history saves. Change history handling so retained page elements remain active and cached DOM is restored without stale inline mutation or duplicate listeners. Test HTMX 2 snapshot and HTMX 4 restore separately, including cache hit/miss where the supported runtime provides it.
5. Keep normal append, outerHTML replace, OOB, morph and 20+ repeated swaps as regression cases. Verify mounted resource counts and outside-target continuity.

**Exit gate:** repeated resize/swap/history/trigger cycles have stable listener, animation and ScrollTrigger counts; controls target current timelines; unrelated retained elements continue working.

### Phase 4 — Asset delivery and failure isolation

Handle M-02 and M-12.

**Progress:** M-02 is fixed and route-tested for CDN Bootstrap/standalone setup. Failure isolation was reviewed and remains a targeted release test gap; no broad handler rewrite was made without a reproduced cross-element failure.

1. Test `add_gsap()` after `add_bootstrap(use_cdn=True)`, after local Bootstrap setup, under a custom static prefix, and standalone. Request the emitted Faststrap runtime URL and assert successful content response.
2. Reuse existing static URL/mount conventions. If standalone setup cannot provide a local route, either mount safely without duplicate mounts or require/document explicit `static_url`/external runtime setup; do not silently emit a dead default URL.
3. Add test for one throwing custom effect or invalid selector followed by a valid declaration; verify the second mounts and the failed element remains visible.
4. Check missing GSAP/plugin behavior, malformed JSON, absent runtime route and runtime load ordering. Keep failure logs useful and deduplicated.

**Exit gate:** supported setup modes serve the runtime and fail independently per declaration; ordinary page content stays usable on asset failure.

### Phase 5 — CSP, keyboard behavior and accessibility boundary

Handle M-09 and M-10.

**Progress:** the explicit same-origin `script-src`/`style-src` CSP policy passes in real Chromium with intermediate and final animation states and no CSP console violation. Draggable keyboard fallback now respects configured axes and existing transform; documentation and manual assistive-technology scope remain.

1. Rename/narrow “CSP-safe” claims to “external executable JS; no eval/new Function” unless the tested policy establishes more. Document that GSAP animates style properties and the application must choose a compatible `style-src` policy.
2. Add browser CSP tests with explicit `script-src` and `style-src`, recording blocked events/console errors and computed output. Test CDN and self-hosted script origins separately where practical.
3. Make Draggable keyboard movement respect x/y axes and current transform. Provide optional accessible instructions/label support only if it fits the current API; otherwise document app responsibility and that this helper is not a complete accessible drag widget.
4. Test keyboard focus, arrow keys, configured axes, initial transform, reduced motion, touch scroll behavior and screen-reader text path. Record manual assistive-technology testing separately from automated assertions.

**Exit gate:** claims precisely match the demonstrated CSP policy and interaction support; keyboard movement does not jump or move disabled axes.

### Phase 6 — Package, docs, plugin scope and release evidence

Handle M-13, M-14 and M-15.

1. Build wheel and sdist from the frozen candidate revision in a clean environment. Inspect archives for `faststrap/static/js/faststrap-gsap.js`, install wheel in a fresh environment, and fetch runtime through the supported FastHTML setup.
2. Run all project CI jobs on exact commit: Python 3.10/3.11/3.12 suite, Black, Ruff, mypy, real Chromium browser job with pinned GSAP 3.15.1, HTMX 2.0.7/4.0.0 and morphdom, strict MkDocs, JS syntax and packaging checks used by the release process.
3. Update docs for corrected defaults, composition constraints, callback rules, type_text behavior, lifecycle ownership, history semantics, asset setup, CSP, Draggable limitations and tested browser matrix.
4. Reconcile `GSAP_MOTION_API_COVERAGE_LEDGER.md`, `SELF_VALIDATION_REPORT.md`, `REMEDIATION_TRACKER.md`, release plan, changelog and migration guide. Mark each capability Helper/Registry/Dev/Excluded/Deferred and Pass/Partial/Fail/Not verified from fresh evidence.
5. Verify official current GSAP version and licensing/distribution conditions for the exact plugins to be documented. Faststrap should continue not bundling third-party plugin files.
6. Complete independent reviewer checklist, physical mobile performance sample and assistive-technology review; if not completed, state these as explicit alpha boundaries rather than silently closing them.

**Progress:** built wheel and sdist from the current dirty working tree, confirmed both contain `faststrap-gsap.js`, installed the wheel into a temporary target and fetched the runtime successfully (HTTP 200). Full local suite passed **1191 tests, 9 warnings**. Black, Ruff, mypy, Node syntax, `git diff --check`, and `mkdocs build --strict` passed. The generated artifacts were a development build from baseline commit `1c1fc68`, not a frozen release artifact. Remote CI, independent review, physical-device performance, screen-reader testing, exhaustive plugin terms, and broad HTMX stress/cache variants remain open.

**Exit gate:** clean-install asset test passes; exact commit has green local/remote CI; docs and ledger agree; no open P1; human/device gaps have owner and explicit release disposition.

## 5. Test matrix

| Area | Minimum evidence |
|---|---|
| Python API | Validation, aliases, plugin normalization, serialization, `merge()` allowed/forbidden combinations, registration idempotency and warnings |
| Real GSAP browser | Final computed tween states; from/to/fromTo/set; timeline labels/nesting/control; helper behavior; reduced motion |
| Context/responsive | Repeated desktop/mobile transitions, preference changes, named instance freshness, cleanup counts |
| Interaction | Repeated trigger and destroy-before-complete for hover/click/focus/in-view; axis-aware Draggable keyboard behavior |
| HTMX 2/4 | outerHTML, innerHTML, append, OOB, morph, partial history push, history save/restore, cache hit/miss if enabled, 20–100 repeated swaps |
| Fault isolation | Missing assets/plugins, malformed JSON, invalid selector, throwing custom effect followed by valid sibling |
| CSP | External script policy and explicit style policy; no eval/inline executable JS; measured browser violation events |
| Packaging | Fresh wheel/sdist archive inspection, wheel install, static runtime route check |
| Accessibility/performance | Reduced-motion/no-JS visibility, keyboard focus path, screen-reader review, physical device/mobile metrics |

## 6. Change and release sequencing

Recommended implementation order is Phases 0–5 in one or two narrowly scoped implementation slices, followed by Phase 6 on the exact frozen commit. Keep public API corrections in experimental scope where possible. Do not bump version or publish as part of remediation planning. If a correction changes an observable default, note it in changelog/migration notes even when behavior becomes more intuitive.

Suggested slice boundaries:

1. **Correctness:** M-01, M-07, M-11.
2. **Composition and lifecycle:** M-03 through M-06, M-08, M-12.
3. **Deployment and accessible behavior:** M-02, M-09, M-10, M-13.
4. **Evidence and release closure:** M-14, M-15 plus docs/ledger/manual gates.

The plan does not presume every Gemini finding is correct. Findings that fail reproduction should be closed with test evidence and a scoped explanation; findings that reproduce must not be dismissed because earlier self-validation reported broad passes.

## Follow-up Gemini audit — 2026-12-18

The user supplied a second Gemini audit targeting commit `898be0e`. Its verification environment differed from the prior implementation run: Python API checks passed there, while browser and package checks could not execute because Playwright and Hatchling were unavailable. Treat its source-level findings as candidates and its unexecuted runtime claims as unverified. Initial source review confirmed the issues below in the committed tree. Corrections and the verification status are recorded per finding.

| Follow-up ID | Finding | Initial disposition in this implementation slice |
|---|---|---|
| G2-P1-01 | Global failsafe reveals a below-fold `on_scroll` tween before entry | Fixed and verified: real pinned-GSAP browser test waits beyond 1200 ms and confirms the below-fold element remains in its start state with an active ScrollTrigger. |
| G2-P1-02 | Repeated `add_gsap()` appends plugin after runtime and cannot add runtime after `include_init=False` | Fixed and verified: Python regression confirms late plugin is ordered before runtime and a later `include_init=True` adds exactly one runtime script. |
| G2-P1-03 | History save destroys/replays live animations; HTMX 4 OOB/history compatibility claims need precision | Fixed for tested HTMX 2/4 path: snapshot handler no longer destroys the live document; it strips internal markers for the synchronous HTMX 2 snapshot and restores them next task. Persistent-node/history matrix passes both runtimes and asserts no remount during navigation. Broader HTMX 4 lifecycle remains bounded by tested cases. |
| G2-P1-04 | `beforeSwap` teardown ignores `shouldSwap=false` and non-replacing sibling swap positions | Fixed and verified in lifecycle browser test: declined outerHTML swap and modified `beforebegin` swap leave the existing target mounted. Append/prepend remain non-destructive. |
| G2-P1-05 | Official `scroll_batch` docs put per-child load animations on the same targets | Fixed docs: children no longer receive a competing `fade_up_attrs()` declaration. |
| G2-P2-01 | QuickSetter named instance is not deleted and lazy/split animation lookup is stale | Fixed and browser-verified: real GSAP test confirms `get(id)` returns the quickSetter, `destroy()` clears it, and remount registers it again. Lazy tween and SplitText paths update their mounted record at creation. |
| G2-P2-02 | Progressive-enhancement FOUC / in-view snap | Accepted progressive-enhancement tradeoff; runtime docs state content stays visible before initialization and reveal motion can start from visible state. No hidden-by-default CSS is used, so runtime failure cannot hide ordinary content. |
| G2-P2-03 | GSAP plugin registry key aliases and package artifact glob | No source defect reproduced: `hasPlugin()` checks the registered GSAP plugin key (`scrollTrigger`) as well as the UMD global. Wheel and sdist contain the runtime; clean target install serves it with HTTP 200. ESM bundler integration remains outside this browser test. |
| G2-P2-04 | API typing/validation gaps in `GsapReveal`, timelines, and `type_text(scroll=...)` | `GsapReveal` delegates to validated `Gsap.attrs`; timeline `Step` validates selectors, preset, method, timing and scope. Fixed the concrete `type_text(scroll=...)` gap: it now serializes ScrollTrigger config, declares the required plugin and runs against pinned GSAP; Python and browser regressions cover it. Other experimental timeline payload dictionaries intentionally pass GSAP vars through. |
| G2-P3-01 | SplitText-added aria label not reverted; interactive binding map overwrites multiple handlers | Fixed and browser-verified: destroy removes only the aria-label Faststrap added, preserving author-provided labels; interactive bindings retain and remove every registered handler. |

The second independent audit also repeated the existing failure-isolation, plugin-scope and release-evidence gates. No new evidence closes those items. Do not treat its “5 browser skips” or failed package build as current results for this checkout; the previous implementation run had installed temporary dependencies and passed local checks, while this follow-up correction slice must be rerun separately.

### Follow-up verification update

The second audit's local browser/package limitations do not describe this checkout. The current tree has pinned Playwright, GSAP, HTMX 2/4, and Chromium dependencies available from temporary directories outside the repository. The candidate wheel and sdist built successfully; both include the Faststrap runtime, and installing the wheel into a clean target serves `/static/js/faststrap-gsap.js` with HTTP 200. Strict MkDocs, Black, Ruff, Node syntax, and `git diff --check` passed. The final full suite passed **1193 tests with 9 warnings**, with browser tests required rather than skipped.

## Third Gemini audit follow-up — 2026-12-18

| Finding | Remediation / current evidence |
|---|---|
| Release evidence incomplete | Local code/test/package gates are being closed here. Remote CI cannot be queried because GitHub CLI is unavailable; independent sign-off, physical-device performance and screen-reader review need human/device access and remain pre-release acceptance gates. |
| Per-element failure isolation lacked browser regression | Lifecycle browser test makes a registered custom effect throw; the element remains visible and uninitialized while its valid sibling mounts. Passed in Chromium. |
| Plugin registry breadth can overstate support | Existing plugin matrix distinguishes first-party helpers, browser API only and development-oriented entries. Current official standard license was reviewed and remains linked; Faststrap does not bundle third-party GSAP binaries. |
| Browser/package checks unavailable in Gemini environment | This checkout has local pinned browser dependencies. Full test and package results here supersede that environment-specific limitation. |
