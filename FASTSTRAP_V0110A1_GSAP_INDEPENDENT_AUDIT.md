# Faststrap v0.11.0a1 — Independent GSAP Implementation Audit

**Audit date:** 2026-12-18 (Africa/Lagos)  
**Repository:** `C:\Users\Meshell\Desktop\FastHTML\Faststrap`  
**Audited revision:** HEAD `1c1fc68` (`docs: clarify SimpleToast dismissal behavior`), following tag `v0.11.0a1` at `4bf87af`; no tracked working-tree changes were present. Untracked `output/` and two pytest scratch directories were left untouched.  
**Scope:** Read-only source, docs, requirements, tests/configuration, release metadata and available artifact inspection. This is an independent source review, not a claim of fresh test completion or external release approval.

## 1. Executive assessment

The current source is a substantial, deliberately opt-in GSAP 3.15.1 integration rather than the earlier small inline-script bridge. Its strongest architectural decisions are sound: Python emits JSON/data-attribute declarations; GSAP and Faststrap runtime are external assets; integration is separately enabled; a browser runtime owns GSAP contexts and teardown; plugin files are selected explicitly; reduced-motion branches and a bounded reveal timer exist; timeline authoring has a genuine GSAP timeline path; and browser tests use both deterministic stubs and real pinned GSAP/HTMX assets.

The architecture is **fundamentally sound for an experimental pre-release**. It is **not yet independently proven production-ready**. A real browser test verifies GSAP animation under one explicit same-origin script/style CSP policy; that evidence does not generalize to every deployment policy. This implementation slice now has broader local evidence, including the full local suite and a development wheel/sdist install check, but lifecycle coverage is not a complete compatibility guarantee and the built package was not a frozen release candidate.

**Release recommendation:** keep `v0.11.0a1` as a pre-release; do not promote the integration to stable or make an unqualified strict-CSP/production claim from this evidence. The architecture does not require redesign. Verify the CSP scope, then execute the project’s required CI/browser matrix on the exact release commit and obtain the already identified independent, physical-device and assistive-technology evidence.

Strongest decisions:

- Python-to-browser boundary is explicit and avoids serializing Python callables.
- Opt-in assets and separately loaded plugins keep GSAP optional for ordinary Faststrap apps.
- Root-inclusive mounting, per-element state, a GSAP context, cleanup callbacks and deduplicated setup are materially better than global repeated scans without ownership.
- The feature contract, coverage ledger, source docs, stub tests, real-engine gates and HTMX 2/4 fixture make limitations visible instead of equating registry presence with support.

Weakest decisions:

- CSP behavior is verified only for the explicit tested policy `default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'self'` in Chromium. This does not establish compatibility with every CSP/browser/plugin deployment.
- The runtime is a large, dense single IIFE with many feature-specific branches and broad input surfaces. Existing organization is still auditable, but additions should be gated by per-feature real behavior and lifecycle evidence rather than registry/API breadth.
- Release evidence is local to this checkout. Remote CI, independent sign-off, screen-reader review and physical-device performance remain open; package verification used a development build from the audited baseline plus uncommitted changes.

## 2. Architecture map

| Layer | Current implementation | Boundary / observation |
|---|---|---|
| Python public facade | `src/faststrap/integrations/gsap.py`; exported from `faststrap` and integration package | `Gsap` attributes/helpers, `GsapTimeline`, `Step`, `Label`, `NestedTimeline`, `Scroll`, setup/assets and aliases. Many advanced public methods are explicitly `@experimental`. |
| Declaration serialization | FastHTML attributes such as `data-fs-gsap-*`; compact JSON for vars/timeline/plugin config | JSON-compatible data only; Python callbacks do not cross into the browser. `convert_attrs` bridges Python/FastHTML attribute conventions. |
| Runtime | `src/faststrap/static/js/faststrap-gsap.js` (external IIFE) | `window.FaststrapGsap` exposes `init`, `destroy`, `refresh`, `register`, `get`, plus `flipCapture`, `utils`, `defaults`; per-element GSAP contexts and owned cleanup callbacks. |
| GSAP integration | GSAP CDN default 3.15.1 or `asset_base`/custom core `cdn_url`; plugin files resolved from same version/base | `gsap_assets()` returns tags; `add_gsap()` registers headers once and warns/merges plugin additions. CDN-first; Faststrap does not package GSAP. |
| Plugins | Registry in Python; declaration stores required plugin metadata; app supplies full plugin set | No runtime plugin download. Missing plugin warns and keeps element visible. Some registry entries are escape-hatch/dev-only, not a Python feature wrapper. |
| HTMX lifecycle | Runtime listens through `FaststrapHtmx` when present, otherwise HTMX 2/4 event names, OOB, history events and `pageshow` | Before-swap destroys outgoing resources, after-swap initializes root/descendants, refresh batches to rAF. Tests cover selected HTMX 2/4 swap paths, not every history-cache/morph/application pattern. |
| Components | No evidence of broad coupling into unrelated components; generic helpers return attrs and `GsapReveal` is a convenience wrapper | Component composition is largely declarative. `Gsap.merge()` provides conflict checks for selected primary attributes. |
| Package | Hatchling + hatch-vcs, wheel `artifacts = ["static/**/*"]`, sdist explicitly includes `/src` | Configuration appears to include JS in wheel and source tree in sdist; fresh wheel/sdist inspection was unavailable. Current `dist/` files are stale and not evidence. |
| Tests/docs | Python API tests; runtime stub lifecycle browser test; real GSAP plugin/timeline gates; HTMX 2/4 demo lifecycle; docs split into quickstart, APIs, timelines, plugins, runtime, scroll/interactions and migration | Browser runs require Playwright and external/local distribution paths. Project CI workflow defines a browser job installing pinned assets. Accessibility/device and whole-gallery visual claims remain bounded. |

## 3. Findings

### F-01 — Withdrawn — Default `from` preset endpoint

The original claim that the default reveal ends hidden was incorrect. A real GSAP 3.15.1 Chromium test seeks `GsapReveal` to completion and observes computed opacity `1`. GSAP `from()` treats supplied values as the initial state and animates toward the element's CSS state. A regression now protects this behavior; no runtime correction is indicated.

### F-02 — Resolved for tested policy — CSP execution path

**Initial evidence:** Runtime header calls itself “External CSP-Safe”; the original browser test omitted `style-src`. Runtime mutates element styles and GSAP animates CSS/transform properties.

**Resolution evidence:** The real-engine test now runs GSAP 3.15.1 in Chromium with `default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'self'`. It verifies intermediate computed opacity, final opacity and absence of CSP console violations. It passes without `unsafe-inline`.

**Disposition:** Runtime documentation names the tested policy and still requires app-specific CDN/script origins. This verifies one Chromium policy; it is not a blanket guarantee for every CSP/browser/plugin combination.

**Compatibility:** Compatible test and documentation clarification. **Next release:** no blocker for the tested policy; retain the exact policy boundary.

### F-03 — P2 — Audit cannot independently close packaging verification

**Evidence:** `pyproject.toml` has static assets in wheel artifacts and sdist `/src`, which is plausible and likely correct. Existing `dist/` artifacts are dated 2025 and identify old `0.2.x` versions. `.venv` has no pip/pytest; system pytest cannot parse project `--cov` flags because pytest-cov is unavailable.

**Impact / reproduction:** A user installing the release depends on the wheel containing `static/js/faststrap-gsap.js`; current source config suggests it will, but no exact candidate artifact was inspected. Source-tree success would not alone prove wheel behavior.

**Correction:** In a clean build environment at the frozen release commit, build wheel and sdist; inspect archive paths and install wheel into an isolated environment, then import/use `gsap_assets()` and request the static runtime route. Preserve results/artifact hashes in release evidence.

**Compatibility:** No API change. **Next release:** release gate for publishing a package; not a source defect established by this audit.

### F-04 — P2 — Runtime helpers can throw through browser-facing calls and lose later declarations in a mount scope

**Evidence:** `mountElement()` wraps the whole GSAP context creation and feature setup in a catch, which safely reveals the failing element. However several public runtime helpers (`register` throws TypeError for invalid inputs by design; `flipCapture` selector handling; initialization iteration) do not have a per-target isolation wrapper at `init()`—`targets.forEach(mountElement)` can be interrupted if a pre-context operation throws. Plugin setup and malformed JSON mostly have defensive behavior, but GSAP static APIs and user-registered factories remain extension code.

**Impact / reproduction:** A malformed selector/config path or custom factory throwing is contained when invoked inside mount’s try; externally invoking methods or a selector parse exception outside that boundary should be checked. A thrown error while collecting or setting up interactive declarations may prevent later targets in the same init call from mounting. Current tests emphasize normal and malformed JSON paths, not all hostile/throwing extension shapes.

**Correction:** Add a focused browser test with one throwing custom effect followed by a valid declaration and assert the latter mounts; keep per-element exception boundaries around init/control binding. Validate selector strings at Python declaration boundaries where feasible, otherwise catch selector exceptions locally.

**Compatibility:** Compatible hardening. **Next release:** medium priority; lower risk than F-01/F-02.

### F-05 — P2 — Keyboard fallback is not a complete Draggable interaction contract

**Evidence:** `draggable()` adds tabindex and Arrow-key translation in runtime, independent of the configured drag axis. Runtime Arrow keys change both x and y for all declarations; it does not add role/name/instructions, and it updates internal `kx/ky` from zero rather than current draggable position. Docs correctly call it a keyboard path and say pointer-only magnetic effects need another path.

**Impact / reproduction:** For `drag_type="x"`, vertical arrows still move the item. If it starts at a nonzero transform, first key press can jump. A keyboard user is not told that arrows move it or what object/control is focused. This is a usable primitive, not a complete accessible draggable widget.

**Correction:** Respect configured axes, initialize from current GSAP transform, and document/add an optional label/instructions or provide an accessible control pattern. Test keyboard behavior with configured x-only/y-only, initial transform, and reduced motion.

**Compatibility:** Axis correction is compatible with declared constraints; extra instructions should be opt-in. **Next release:** medium, and do not market Draggable as fully accessible based solely on current key handler.

### F-06 — P2 — User `vars` can override internal completion/reveal behavior

**Evidence:** Generic vars are merged into runtime `vars`, then the runtime unconditionally replaces `onComplete` with a function that clears failsafe, reveals and emits event. This protects reveal, but means user-supplied `onComplete` in JSON cannot run (and serialized Python callbacks are impossible). For `fromTo`, config keys are copied into end vars with internal completion callback; runtime behavior must be documented. API specification mentions callbacks “where safe”, but public API docs need precise accepted/ignored semantics.

**Impact / reproduction:** Supply JSON-compatible callback-like values: a function cannot serialize; string callback is not executed as code (correctly). A developer may reasonably expect JS callback config to work from GSAP-native vars and it will not. `on_complete_event` is the explicit timeline event path. This is primarily discoverability/contract inconsistency, not code execution vulnerability.

**Correction:** Clearly list callback vars as unsupported in Python JSON declarations and point to external browser custom effects/runtime; alternatively add named DOM-event completion only. Test that user values cannot replace internal lifecycle handling.

**Compatibility:** Docs-only is compatible. **Next release:** medium, avoid advertising all arbitrary GSAP vars.

### F-07 — P2 — “All plugins are registered/exposed” must remain carefully scoped

**Evidence:** Python registry lists 21 names, but docs correctly separate Helper, browser-side APIs and dev tooling. `add_gsap()` explicitly loads plugin scripts; it does not dynamically infer plugins. `Physics2DPlugin`/`PhysicsPropsPlugin` have no dedicated helper; `GSDevTools` and `MotionPathHelper` are development-oriented; licensing/distribution differs among GSAP plugin offerings.

**Impact / reproduction:** Registry membership alone means URL generation and declaration validation, not interoperable complete feature support or redistribution permission. User can request a script unavailable/unauthorized in their delivery arrangement, causing failure at runtime.

**Correction:** Preserve the plugin matrix’s distinctions. Recheck authoritative current terms and exact self-hosting rights for every plugin before publishing distribution instructions; do not bundle GSAP/plugin files in Faststrap artifacts.

**Compatibility:** No code break. **Next release:** no blocker for experimental release if claims and user license responsibilities stay explicit.

### F-08 — P2 — Current release evidence is not independently reproducible in this environment

**Evidence:** `GSAP_MOTION_DOCS_AND_V011_RELEASE_PLAN.md` records 1,190 full tests, 26 browser tests and static/docs/package checks as locally passing; `SELF_VALIDATION_REPORT.md` calls itself self-validation and states CI/independent review open. The current `.github/workflows/test.yml` does define Python 3.10–3.12 tests and pinned GSAP 3.15.1 + HTMX 2.0.7/4.0.0 browser setup. This audit’s attempted focused pytest command failed before collection because configured pytest-cov options were unrecognized; the repo `.venv` lacks pytest and pip.

**Impact:** The prior recorded pass is useful evidence but not independently reproduced here; audit must not report those as this turn’s tests passing. Remote Actions is the authoritative run on the candidate commit.

**Correction:** Run workflow-equivalent checks in clean configured environment and capture commit SHA, dependency assets, counts and CI URL. The final docs claim only the measured matrix.

**Compatibility:** None. **Next release:** external release gate.

## 4. Requirements traceability

The contract is broad. This table summarizes important families; the checked-in coverage ledger contains finer IDs and must remain the detailed status source. “Partial” means source exists but either advertised extent or independent evidence is incomplete.

| Requirement / capability | Evidence | Status | Finding |
|---|---|---|---|
| A-01 preserve existing public API; aliases and exports | `gsap.py`, `faststrap/__init__.py`, tests | Pass by source/test inventory | Candidate retains prior names and adds broad opt-in surface; experimental markings remain. |
| A-02 validation / A-05 composability | `_validate_*`, `_normalize_plugins`, `Gsap.merge`, unit tests | Partial | Common enums/ranges validated; generic serialized vars necessarily leave much GSAP semantics to browser. |
| A-03 safe JSON boundary / Q-11 no eval | compact JSON attrs and external runtime; source search | Pass for executable-JS/eval boundary | Does not prove restrictive `style-src` CSP compatibility (F-02). |
| A-04 scoped selector behavior | `resolveStepTargets()` scopes to timeline container by default; browser fixture | Pass for timeline steps | Some ScrollTrigger string resolution intentionally falls back to document; document this distinction. |
| C-01..03 core tweens, timeline sequencing, keyframes | runtime maps `gsap[method]`, `buildTimeline`; real pinned GSAP test | Partial | Default reveal reaches its visible CSS endpoint in real-engine verification; not every arbitrary var/callback semantics are supported. |
| C-04 timeline labels/nesting/controls | `GsapTimeline`, `Step`, `Label`, `NestedTimeline`, real-engine sequence test | Pass for tested subset | Position syntax is delegated to GSAP; no Python callback serialization; control id uniqueness is application responsibility. |
| C-05 triggers and C-06 context/matchMedia | runtime triggers/context/matchMedia; stub and browser tests | Partial | Good foundation; trigger repeated activation and full responsive interaction matrix not exhaustively evidenced. |
| C-07 quickTo/quickSetter and C-08 registry/utilities | helpers/runtime pass-through | Partial | quickSetter creates callable stored on DOM property/named map; no general per-element typed API; extension behaviors have boundaries. |
| P-01..P-21 plugins | registry and plugin matrix; local real-engine gate per ledger | Partial by design | Helper vs registry vs dev-only distinction matters; no blanket claim every workflow is supported. Premium plugin licensing must be checked at release. |
| R-01 root and descendant init / R-02 idempotency | `collectTargets`, WeakMap/marker, lifecycle tests | Pass for covered cases | Initial load and root inclusion are explicit. |
| R-03/R-04 ownership and teardown | GSAP contexts, cleanup callbacks, destroy and detached-node pruning | Pass for covered cases | Resource lifetime architecture is a strength; user-created work outside context is not automatically owned. |
| R-05 swaps / R-06 history restoration | HTMX event hooks; selected HTMX 2 and 4 tests | Partial | HTMX 4 `history-cache` extension and broad history/morph behavior remain open per project report. |
| R-07 refresh / R-08..10 progressive enhancement | coalesced refresh, reduced motion, visible fallback/failsafe | Partial | Real-engine test confirms default `GsapReveal` reaches computed opacity 1; CSP style policy remains unverified. |
| Q-03 keyboard alternative | Draggable keydown handler | Partial | Axis/current-position/focus-instruction issues (F-05); not a full accessible widget. |
| Q-09 performance / mobile | browser emulation and payload threshold recorded | Partial | No physical-device measurement or broad gallery review independently performed. |
| T-xx tests | Python tests, stub browser test, real engine tests, HTMX matrix, workflow | Partial evidence available | This audit could not rerun suites; independent screen-reader/manual accessibility is absent. |
| Package/release | Hatch config and stale dist listing | Not verified for candidate artifact | F-03. |
| Documentation | docs pages and examples; ledger | Partial to strong | API docs substantially expanded; explicit claim boundaries exist. Cross-check that overview and release messaging do not turn experimental registry into stable/full plugin support. |

## 5. Capability classification

| Capability | Audit classification | Notes |
|---|---|---|
| `gsap.to/from/fromTo/set` | Implemented with limits | Generic helper selects method; real-engine test confirms default `from` reveal reaches opacity 1. `set` timing/options remain GSAP semantics. |
| Timelines, labels, nesting, position strings, controls | Implemented for declarative JSON subset | Real GSAP timeline tests provide meaningful evidence. Python callbacks are not serializable. |
| Duration/delay/ease/repeat/yoyo/stagger/keyframes | Implemented with limits | JSON-safe values; not every GSAP function-valued field; callbacks cannot cross serialization. |
| ScrollTrigger and batch | Implemented for tested/helper subset | Explicit plugin loading required; reflow refresh; browser/device breadth incomplete. |
| ScrollToPlugin | Helper exists and real browser gate reported | User must load plugin; verify focus/keyboard semantics for application navigation. |
| SplitText with autoSplit/onSplit | Helper/runtime exists | Cleanup and real plugin exercised; screen-reader/complex typography behavior remains limited. |
| ScrambleText/Text | Helper/runtime exists | Text is textContent based; plugin available only if explicitly loaded. |
| DrawSVG/MorphSVG/MotionPath | Helper/runtime exists | Real playback claims recorded in current ledger; compatible SVG/path shapes required; selector-path variant remains less exercised. |
| Flip | Helper/runtime + capture method | State capture must happen before app DOM mutation; not automatic merely because markup has `Gsap.flip`. |
| Draggable/Inertia/Observer | Implemented with limits | Axis keyboard fallback issue; gesture behavior can affect scroll/touch and requires app-specific accessible alternative. |
| ScrollSmoother | Opt-in helper/runtime | Requires ScrollTrigger and specific wrapper/content markup; native scroll default. Device review remains. |
| quickTo/quickSetter | Partial helper/runtime | `magnetic` is pointer-only; quickSetter exposes a browser callable. Not a declarative generalized event-binding API. |
| Physics plugins | Registry/escape hatch | No dedicated Python helper; not same as first-class Python API. |
| GSDevTools/MotionPathHelper | Dev-oriented registry | Presence/load check does not prove interactive tool workflow; not a general production feature. |
| Context/matchMedia/reduced motion | Runtime foundation present | Responsive lifecycle is a strength, but content final-state defect and manual accessibility evidence matter. |
| `containerAnimation` | Configuration surfaced | Depends on valid associated timeline and ScrollTrigger restrictions; examples/tests should define supported path. |
| JavaScript disabled / GSAP missing | Progressive fallback intent implemented | Ordinary HTML remains; baseline is visible absent author-supplied hiding CSS. Default `from` animation can make final state wrong after JS runs. |

## 6. Verification performed in this audit

- Read repository instructions, source, public exports, Python GSAP module, runtime lifecycle, package metadata, project specification, API coverage ledger, release plan, self-validation, docs, focused test definitions and workflow.
- Reviewed tag/history state and worktree status. No project files were changed. Existing untracked `output/` was preserved.
- Attempted focused tests with system `python -m pytest`; collection did not start because the global pytest invocation lacked pytest-cov while `pyproject.toml` supplies `--cov` options.
- Attempted repository `.venv` pytest; unavailable (`No module named pytest`). `.venv` pip is also unavailable, so package build could not be attempted.
- No candidate wheel/sdist exists in `dist/`; files there are 2025 `0.2.x` artifacts, so package inclusion is unverified here.
- Reviewed `.github/workflows/test.yml`: it configures unit/static tests plus a browser job installing pinned local GSAP 3.15.1, HTMX 2.0.7/4.0.0 and Playwright Chromium. This audit did not query a live Actions run.
- Browsed official GSAP docs for `gsap.matchMedia()` and ScrollTrigger; official HTMX v2 event reference and HTMX v4 event/lifecycle references; citations below identify current docs consulted. Did not establish plugin distribution/license terms exhaustively and make no legal conclusion.

## 7. Prioritized next steps

1. Keep the real-browser regression confirming default `from` reveals reach visible CSS state; no correction is indicated.
2. Reword CSP guarantee to executable-script CSP safety unless an explicit style-policy browser test proves a stricter promise. Add exact production CSP guidance.
3. On the frozen release commit, run complete CI-equivalent tests, strict docs, syntax/lint/type checks, real GSAP+HTMX browser matrix, and clean package build/install inspection.
4. Close or explicitly retain as prerelease limitations: HTMX 4 history-cache paths, assistive technology/screen reader, physical mobile, all-gallery visual checks, and plugin licensing/deployment scope.
5. Make Draggable axis/current-transform behavior and callback serialization semantics explicit; add focused regression tests.
6. Publish only the verified capability subset; keep advanced APIs and non-helper plugin registry entries marked experimental/advanced.

## 8. External references consulted

- GSAP `gsap.matchMedia()` lifecycle and automatic revert behavior: [GSAP official documentation](https://gsap.com/docs/v3/GSAP/gsap.matchMedia%28/).
- GSAP ScrollTrigger capabilities and plugin usage: [GSAP official documentation](https://gsap.com/docs/v3/Plugins/ScrollTrigger/).
- HTMX 2 event details including `beforeHistorySave` and `historyRestore`: [HTMX official events reference](https://dev.htmx.org/events/).
- HTMX 4 swap and history lifecycle names/order: [HTMX 4 official events guide](https://four.htmx.org/docs/htmx-events-guide) and [before-swap reference](https://four.htmx.org/reference/events/htmx-before-swap/).

## 9. Final release-readiness verdict

**Architecture:** sound direction for optional progressive GSAP integration; no fundamental redesign indicated.  
**Implementation:** broad and thoughtfully layered, but not uniformly complete across every registry plugin or declared contract.  
**Production readiness:** not established; exact-package/CI verification, broader CSP/browser coverage, and open human/device validation remain.
**v0.11.0a1 status:** reasonable as an experimental pre-release with limitations disclosed.  
**Stable/publication recommendation:** hold promotion until CSP scope is accurate, exact-package and CI gates pass on the release commit, and open human/device validation is either completed or explicitly accepted as a prerelease boundary.

## Audit correction — 2026-12-18

The original F-01 claim that the default `from` preset ends at opacity 0 was incorrect. A real GSAP 3.15.1 Chromium test was added to `tests/browser/test_gsap_real_engine.py`; it seeks `GsapReveal` to completion and asserts computed opacity is 1. The focused test passed. GSAP `from()` interprets supplied values as the starting state and animates toward the element's existing CSS state. Do not implement a change for F-01.

A speculative Python assertion that DrawSVG/MorphSVG must raise was removed because that incompatibility policy is not an established API contract. Browser-level mixed-declaration behavior remains open for reproduction.

## Implementation progress — 2026-12-18

The user authorized implementation by phases. The working-tree slice fixes reproduced issues: Faststrap runtime static delivery under CDN/standalone setup, merged magnetic + primary tween dispatch, ignored `type_text(speed)`, responsive named-timeline ownership, retained-node remount after history save, async trigger cleanup, and Draggable keyboard axes/current position. `Gsap.merge()` now rejects competing primary declarations. The CSP test and docs cover one explicit same-origin script/style policy.

**Verification:** full local suite **1191 passed, 9 warnings**; Black, Ruff, mypy, Node syntax, `git diff --check` and strict MkDocs build passed. A development wheel and sdist contained `faststrap-gsap.js`; the installed wheel served the runtime with HTTP 200. The artifact is not from a frozen release commit. Remote CI, independent reviewer sign-off, physical-device performance, screen-reader testing, broad HTMX stress/cache scenarios, complete feature resource-count testing, and exhaustive current plugin terms remain open release boundaries. No version bump, tag or publication was made.

## Follow-up audit review — 2026-12-18

A second Gemini audit of commit `898be0e` identified additional concrete lifecycle and documentation candidates. Source review confirmed the below-fold ScrollTrigger failsafe, repeated `add_gsap()` ordering/late-init path, unconditional HTMX teardown for declined/non-replacing swaps, and the duplicate animation declarations in the `scroll_batch` example. It also identified quickSetter/named-instance cleanup gaps and the page-wide history teardown risk. These were addressed in the current working tree after the commit; the post-correction focused/browser rerun is pending and must not be inferred from the earlier 1191-test result.

For history snapshots, the current correction operates on HTMX 2's documented `event.detail.historyElt`: it temporarily removes Faststrap's internal initialization markers for the synchronous cache copy and restores the markers on the next task, without destroying and replaying live page animations. The real HTMX 2/4 browser matrix must verify this behavior. HTMX 4's OOB event mapping is not assumed to be equivalent by name; its normalized `after:swap` route should be covered by the matrix.

**Follow-up verification:** the below-fold ScrollTrigger regression, repeated `add_gsap()` ordering/late runtime regression, and focused Python/real-engine checks passed. After adding explicit before-swap and history no-remount assertions, the lifecycle and HTMX 2/4 browser matrix passed **7 tests**. Following a final responsive ownership adjustment, the focused API/real-GSAP/lifecycle/HTMX set passed **31 tests**. Black, Ruff, Node syntax, `git diff --check` and `mkdocs build --strict` passed. This second correction slice has not rerun the full repository suite or exact-candidate packaging; the previous **1191 passed** result applies to the prior committed slice only.

The follow-up report's local browser/package failures reflected its separate environment (Playwright/Hatchling unavailable there). In this checkout the third-party limitations were overcome using temporary local dependencies. The `scroll_batch` example no longer declares competing child animations. Additional follow-up work fixed the named QuickSetter lookup and cleanup path, added `type_text(scroll=Scroll(...))` support, restored Faststrap-added SplitText labels on destroy, and added a throwing-effect failure-isolation browser regression.

## Third Gemini follow-up — 2026-12-18

| Finding | Outcome |
|---|---|
| P1 release evidence incomplete | Local release evidence is now recorded: final full suite **1193 passed, 9 warnings**; strict documentation build passed; candidate wheel/sdist built, packaged runtime was present, and a clean target install served the runtime with HTTP 200. Remote CI cannot be queried because `gh` is absent. The remote `main` branch remains at `1c1fc68`; local `main` contains two unpushed commits beyond it. Independent reviewer sign-off, physical-device performance and assistive-technology review remain human release acceptance gates. |
| P2 failure isolation | Fixed/verified: a registered custom effect that throws does not prevent a valid sibling from mounting; content stays visible and the failing element is not marked mounted. |
| P2 plugin registry scope | Docs distinguish helper-backed plugins, browser API-only entries and development tools. The current official standard license was reviewed; plugin rights remain governed by its terms, and Faststrap does not redistribute GSAP files. |
| P2 unavailable tests/package in audit environment | Superseded by local required-browser full-suite and clean package evidence above. |

**Current disposition:** source-level findings from all supplied Gemini reports are fixed or have a documented non-defect/accepted-tradeoff disposition. The code and local release gates are complete. Publication readiness remains conditional on remote CI for the final commit and the listed human/device sign-offs. No tag or publication was made.
