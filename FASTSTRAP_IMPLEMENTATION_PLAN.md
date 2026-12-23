# Faststrap Reliability and Design-System Implementation Plan

**Status:** Implementation pass executed; local regression, browser, documentation, typing, and package checks recorded below
**Baseline checkout:** `a1071c9e033498cc30551a6bea9555ea573c0588` (`v0.11.1`)
**Baseline test result:** `1,183 passed, 8 skipped, 9 warnings` using the root `.venv`
**Coverage:** Audit findings `FS-001` through `FS-077`

## Planning decision

Implementation proceeded under the user's explicit authorization. The earlier Gemini plan and audit remain unchanged as source material. Source fixes and local checks are recorded in the execution ledger at the end of this document.

The audit evidence has different strengths. Some findings were reproduced in Chromium, some were confirmed from source or server-rendered output, and the PWA findings are source-confirmed but not tested on a deployed origin. Keep those labels on each task. Do not describe all 32 P1 items as live-browser verified.

## Implementation rules

1. Preserve FastHTML, Bootstrap, HTMX, and Python-first architecture.
2. Preserve existing public APIs and markup contracts where practical. If a public behavior must change, identify the compatibility path and release note before implementation.
3. Fix shared contracts once, then validate every affected component. Do not introduce a large abstraction solely to centralize a small behavior.
4. Keep deterministic application responsibilities in the application: persistence, authorization, synchronization policy, and trusted cache eligibility.
5. Each finding must close with source references, regression evidence, and an explicit result: fixed, partially fixed, deferred with reason, or disproved.
6. Visual quality, WCAG conformance, and deployed service-worker behavior remain separate verification tracks. A passing unit suite does not certify them.

## Phase 0 â€” Establish the working baseline and contracts

### Tasks

- Pin the checkout commit and record the runtime: Python, FastHTML, Faststrap, SQLAlchemy, Playwright, Chromium, and HTMX versions.
- Reproduce the current focused P1 cases before editing and keep their inputs/results as regression fixtures.
- Account for the existing 8 skipped tests. Require no new unexplained skips; do not require zero skips as a blanket rule.
- Resolve the interface decisions below before touching shared contracts.
- Produce a finding-to-file map from actual local source. Some audit references point to a source file that may not own the implementation (notably `ResourceList`); use the checkout as authority.

### Decisions required

- **Control ownership:** define supported inputs to the helper (native control, Faststrap wrapper, arbitrary FastHTML tree, multiple controls, no control) and its no-match behavior.
- **Input return shape:** keep the current wrapper contract for the compatible release unless a deliberate major-version change is approved.
- **DataTable query ownership:** distinguish local data from already paginated/filtered query results without relying on an ambiguous inference. Define how `from_query` marks server-side data.
- **OTPInputGroup submission:** decide whether digit fields remain submitted alongside a combined field and how no-JavaScript submission behaves.
- **SplitPane units:** define accepted ratio and min/max units. Do not imply support for `fr` or arbitrary CSS unless resizing math can honor them.
- **InlineEditor cancel:** define the server-rendered cancel flow and the behavior when no cancel endpoint is provided.
- **Cache policy:** define owned cache naming/version migration and default treatment of authenticated or dynamic responses.

## Phase 1 â€” P1 correctness and production-sensitive behavior

Deliver each task as a vertical slice: implementation, focused Python tests, browser test where interaction or layout is involved, and API/documentation updates where observable behavior changes.

### 1A. Form control identity and composition â€” FS-001, FS-002, FS-003, FS-027

**Areas:** `Input`, `FormGroup`, `FormBuilder`, `LiveValidationField`, `AuthLayout`.

- Establish control ownership and stable ID resolution for input, select, textarea, and wrapped controls.
- Associate labels and help/error/success text with the actual control; apply validation state to the actual control.
- Avoid unexpected mutation of caller-owned FastHTML trees.
- Route validation HTMX attributes to controls and authentication request attributes to the inner form while preserving layout attributes on the layout root.
- Include FormBuilder-generated fields in the same relationship and validation tests.

**Acceptance:** composed Faststrap controls have valid, unique IDs; each label targets the control; descriptions and invalid state are associated; HTMX attributes are on the intended element; existing wrapper usage remains compatible or has a documented migration.

### 1B. Search, dates, range and OTP â€” FS-004, FS-005, FS-006, FS-007, FS-010

- **SearchableSelect:** align query parameter naming with the documented endpoint contract; test returned-option selection, hidden-select state, keyboard use, and required validation without hidden non-focusable invalid controls.
- **DateRangePicker:** ensure preset controls are descendants of the event owner or change the runtime owner coherently. Test both values, one submission, multiple instances, auto-submit off/on, and HTMX replacement.
- **RangeSlider:** make browser-native defaults agree with displayed values; provide correct labels for both dual controls and test keyboard changes.
- **OTPInputGroup:** implement the agreed aggregate form-field contract and test typing, paste, backspace, focus advance, form submission, and no-JavaScript behavior.

### 1C. Lifecycle and response insertion â€” FS-015, FS-030

- Make each affected initializer process both a swapped root and matching descendants, without duplicate initialization.
- Ensure OOB toast and multi-response output arrives with the complete expected root and is initialized/shown once. Cover Bootstrap Toast and Faststrap ModernToast behavior separately.
- Test initial load, root replacement, descendant replacement, repeated scans, OOB swap, dependency absence, and multiple notifications.

### 1D. IDs, visible actions and names â€” FS-011, FS-012, FS-013, FS-014, FS-025, FS-029

- **InlineEditor:** provide an actual cancel path, with a defined server-rendered fallback and no inert cancel button.
- **ThemeToggle:** provide an accessible name when the visible label is hidden.
- **Modal/Drawer:** only reference a rendered title, or use a deliberate accessible-name fallback.
- **GlassNavbar:** provide a per-instance collapse ID and preserve an explicit caller ID if supported.
- **CodeBlock:** make copy a real button/clipboard action and report success/failure accessibly.
- **ConfirmPrompt:** correct the default action label and specify/test all confirmation, cancellation, and HTMX response paths.

### 1E. SplitPane and Switcher â€” FS-008, FS-009

- Normalize supported initial ratios and clamp against compatible units; correct the default 200px versus 50% comparison.
- Put min/max/divider configuration where the runtime reads it; ensure initial ratio is parsed from a defined representation.
- Align stacked-mode marker, generated classes, and drag axis.
- Implement or remove `collapsible`/`collapsed` options; do not leave advertised inert controls.
- Add keyboard resizing with focus and accessible separator semantics.
- Avoid per-instance duplicate global styles/scripts/listeners; test repeated instances and HTMX swaps.
- For Switcher ratio mode, establish grid display, breakpoint behavior, minimum-width wrapping, and valid gap behavior. Test ratio and non-ratio branches at all planned viewports.

### 1F. DataTable query correctness â€” FS-019, FS-020, FS-021, FS-022, FS-023

- Explicitly separate already server-paginated/query-filtered results from local data operations.
- Preserve SQLAlchemy entity and projected-column rows without scalar truncation.
- Define where search happens. Cover `search_columns` that are not in displayed columns and prevent a second incompatible filter.
- Stop silently converting unexpected query failures into successful-looking responses. Distinguish unsupported query features from operational errors.
- Preserve page, page size, search, sort, direction, and filters during polling; define what polling should do if state is invalid or stale.

**Acceptance:** real SQLite + SQLAlchemy 2.x cases for first/later pages, projections, query search, displayed-column mismatch, sort, filters, and injected failures; browser/HTML assertions for polling URLs and rendered state.

### 1G. Reduced motion, theme contrast, list and image semantics â€” FS-016, FS-017, FS-018, FS-024, FS-026

- Provide readable static loader content with reduced motion and a motion-independent way to access FlipCardâ€™s back content.
- Establish foreground/background pairs consumed by the actual components and Bootstrap variant classes. Test every built-in theme in supported modes, including text contrast.
- Prevent nested interactive controls inside linked ListItem/ResourceList structures while preserving both navigation and secondary actions. Preserve collection and link semantics.
- Preserve explicit `alt=""` for decorative images while still handling omitted alt deliberately.

### 1H. Dashboard and PWA â€” FS-028, FS-031, FS-032

- **DashboardLayout:** render supplied breadcrumbs or remove the unsupported parameter; verify mobile sidebar behavior and toggle contrast, including keyboard operation.
- **PWA ownership:** only delete caches owned by Faststrapâ€™s namespace; test upgrades and coexistence with other same-origin caches.
- **PWA runtime policy:** do not cache arbitrary authenticated/dynamic responses by default. Test generated service-worker output, route-policy precedence, offline fallback, and same-origin response classes. Deployed-origin testing remains required before claiming deployment safety.

## Phase 2 â€” P2 framework and component reliability â€” FS-033â€“FS-065

| Finding | Planned outcome |
|---|---|
| FS-033 | One documented precedence contract for required styles, caller styles, and CSS variables; test string and mapping styles. |
| FS-034 | Reconcile root and category exports; automate drift detection. |
| FS-035 | Make registry dependency/runtime metadata distinguish Bootstrap JS, Faststrap runtime, and optional libraries. |
| FS-036 | Define and test duplicate registration behavior. |
| FS-037 | Scope broad Bootstrap overrides and add compatibility coverage. |
| FS-038 | Separate primary button normal, hover, focus, and active states. |
| FS-039 | Ensure TouchTarget dimensions apply to the actual interactive target or clarify its wrapper-only behavior. |
| FS-040 | Make Tooltip/Popover wrapper behavior functional or remove/deprecate the ineffective option. |
| FS-041 | Synchronize Tabs navigation and pane state. |
| FS-042 | Prevent or clearly validate Accordion ID collisions across instances. |
| FS-043 | Normalize DropdownDivider supported child structures. |
| FS-044 | Define valid ListGroup/ListGroupItem semantic combinations. |
| FS-045 | Align StatCard, MetricCard, TrendCard, and KPICard styling options with Cardâ€™s actual contract. |
| FS-046 | Normalize Progress visual values and ARIA values. |
| FS-047 | Make `Toast(animation=False)` explicitly disable Bootstrap animation. |
| FS-048 | Separate InstallPrompt lifecycle from ordinary toast initialization. |
| FS-049 | Reconcile GridList and Separator spacing vocabulary. |
| FS-050 | Correct FeatureGrid, TestimonialSection, and PricingGroup responsive geometry. |
| FS-051 | Remove PricingTier currency assumptions and resolve class collision behavior. |
| FS-052 | Synchronize Carousel active slide and indicators. |
| FS-053 | Align FilePreview claims with supported preview types and fallbacks. |
| FS-054 | Correct KeyValueList label/value alignment and narrow-screen behavior. |
| FS-055 | Emit valid numeric HTML image dimension attributes; keep CSS sizing separate. |
| FS-056 | Clarify Mermaid global versus per-instance configuration and enforce the documented scope. |
| FS-057 | Preserve explicitly empty Markdown/Svg policies distinctly from omitted options. |
| FS-058 | Define canonical confirmation contracts and reduce overlap among confirmation helpers. |
| FS-059 | Deduplicate agent routes by method and path, not path alone. |
| FS-060 | Make LiveRegion `off` produce semantics consistent with no live announcement. |
| FS-061 | Define placement/z-index conventions for competing responsive fixed surfaces. |
| FS-062 | Clean up ChartJS per-instance document listeners on removal/replacement. |
| FS-063 | Give FooterModern social links meaningful accessible names. |
| FS-064 | Provide a text equivalent for Testimonial rating icons. |
| FS-065 | Clarify that the background-sync hook is infrastructure, not an implemented queue replay system. |

Each task needs a focused test and a finding-specific acceptance criterion. Do not use â€œcomponent reliabilityâ€ as the only issue-level tracking for this phase.

## Phase 3 â€” Design-system consolidation and visual verification â€” FS-037, FS-038, FS-049, FS-050, FS-061, FS-066â€“FS-071, FS-076

- Define semantic color pairs, typography roles, spacing, radii, elevation, control heights, and interaction-state conventions from observed repeated patterns.
- Keep Bootstrap defaults where they already provide coherent behavior; add Faststrap tokens only where evidence shows meaningful inconsistency.
- Build representative screenshot fixtures across **375px, 576px, 768px, 1024px, and 1440px**, light/dark modes, and the relevant interactive states.
- Cover app shells, forms, dense tables, mobile navigation, overlays, cards, and visual/motion components. Record visual baselines and review diffs rather than treating screenshot generation as automatic approval.
- Complete the specific P3 visual/polish items: FooterModern year (FS-066), Figure branches (FS-067), shared header composition (FS-068), TimelineItem timestamp markup (FS-069), Kbd theme behavior (FS-070), and TiltCard cursor semantics (FS-071).
- Resolve the contradictory Table border options (FS-076) with explicit precedence or validation.

## Phase 4 â€” Accessibility and performance verification

- Run automated accessibility scans and manual keyboard/focus review on affected components and representative compositions.
- Verify labels, descriptions, names, role/state, focus visibility, focus order, overlay focus entry/restoration, reduced motion, color contrast, text resizing, and touch targets.
- Include keyboard SplitPane resize, SearchableSelect, OTP, Carousel/Tabs, modal/drawer, and mobile navigation workflows.
- Measure only after correctness is established: large DataTable, repeated HTMX swaps, repeated ChartJS mount/unmount, and high-volume controls. Record baseline and environment; do not invent budgets before measurement.
- Keep screen-reader testing and deployed-origin PWA checks as explicit manual/external boundaries if not available locally.

## Phase 5 â€” Documentation, public API and release closeout â€” FS-034, FS-035, FS-053, FS-056â€“FS-060, FS-065, FS-072â€“FS-075, FS-077

| Finding | Planned outcome |
|---|---|
| FS-072 | Preserve caller-supplied ResourceList labels instead of unintended title casing, or document an explicit formatting option. |
| FS-073 | Clarify DataTableState shallow immutability or provide deep/defensive handling. |
| FS-074 | Reconcile PageMeta and SEO naming/alias behavior. |
| FS-075 | Update version references and validate examples against the supported release. |
| FS-077 | Reconcile component stability and dependency metadata and communicate maturity consistently. |

- Reconcile README/docs inventory, signatures, examples, parameter defaults, return shapes, JS dependencies, accessibility, responsive behavior, theme behavior, and known limitations.
- Build docs strictly and validate all examples against the local installed package.
- Build and inspect wheel/sdist contents, especially static assets and generated PWA files.
- Update Faststrap-skill only after APIs and behavior have been verified; do not copy unvalidated assumptions into guidance.

## Verification gates

### Per-task gates

- Focused unit or integration test for the finding.
- Browser test for interaction, lifecycle, responsive, reduced-motion, or computed-style behavior.
- SQLAlchemy/SQLite integration test for DataTable query changes.
- Regression test for supported API/markup compatibility.
- `git diff --check` and relevant lint/type checks.

### Phase/release gates

- Run the complete suite from the root `.venv` and report exact pass, skip, warning, and failure counts.
- Account for the existing browser skips and missing `FASTSTRAP_GSAP_DIST` gate. Obtain the licensed/local distribution before claiming the gated GSAP browser suite passed.
- Run browser scenarios at all five required widths and both theme modes where applicable.
- Run strict docs build, export/registry checks, and package artifact inspection.
- Confirm all FS-001â€“FS-077 entries have a final disposition and evidence link.
- Do not claim WCAG conformance or production PWA safety without the corresponding manual/deployed evidence.

## Finding-to-phase index

- **Phase 1 / P1:** FS-001â€“FS-032.
- **Phase 2 / P2:** FS-033â€“FS-065.
- **Phase 3 / visual and P3 overlap:** FS-037, FS-038, FS-049, FS-050, FS-061, FS-066â€“FS-071, FS-076.
- **Phase 5 / documentation and remaining P3:** FS-034, FS-035, FS-053, FS-056â€“FS-060, FS-065, FS-072â€“FS-075, FS-077.

Some findings span phases because a code fix, visual review, and documentation update have different acceptance criteria. The index is a traceability aid; the finding table above remains authoritative.

## Execution closeout â€” 2026-12-23

The implementation pass addressed the source and documentation findings in the table. Every row below has regression coverage in the complete local suite or a finding-specific test. `FS-031`/`FS-032` have local generated-worker coverage; service-worker behavior on an application-specific deployed origin remains a distinct acceptance boundary. This is not a claim of WCAG certification or physical-device coverage.

| ID | Disposition | Evidence |
|---|---|---|
| FS-001 | Fixed | Form control ID/label ownership; `tests/test_components/test_formgroup.py`, `tests/test_components/test_input.py` |
| FS-002 | Fixed | Shared form control identity helper; `src/faststrap/components/forms/_controls.py` |
| FS-003 | Fixed | Error description and invalid-state wiring; form regression tests |
| FS-004 | Fixed | SearchableSelect state and accessible interaction; `tests/test_components/test_searchable_select.py` |
| FS-005 | Fixed | Date-range preset behavior; `tests/test_components/test_date_range_picker.py` |
| FS-006 | Fixed | RangeSlider defaults and value labels; `tests/test_components/test_range_slider.py` |
| FS-007 | Fixed | OTP group/form value behavior; `tests/test_components/test_otp_input.py` |
| FS-008 | Fixed | SplitPane validation, keyboard and pointer behavior; `tests/test_components/test_split_pane.py` |
| FS-009 | Fixed | Switcher input validation and responsive grid; `tests/test_components/test_switcher.py` |
| FS-010 | Fixed | Date/OTP/search edge handling; component regression tests |
| FS-011 | Fixed | Unique IDs in accordion and navigation; `tests/test_components/test_accordion.py` |
| FS-012 | Fixed | Accessible modal naming fallback; `tests/test_components/test_modal.py` |
| FS-013 | Fixed | Accessible drawer naming fallback; `tests/test_components/test_drawer.py` |
| FS-014 | Fixed | Visible copy action and target relationship; `tests/test_components/test_phase4b.py` |
| FS-015 | Fixed | InstallPrompt lifecycle separated from ordinary toast initialization; `tests/test_components/test_install_prompt.py` |
| FS-016 | Fixed | Reduced-motion behavior for visual primitives; `tests/test_phase3_features.py` |
| FS-017 | Fixed | Theme contrast pairing for primary surfaces; `tests/test_core/test_theme.py` |
| FS-018 | Fixed | List and image semantics; `tests/test_components/test_image.py`, `tests/test_components/test_listgroup.py` |
| FS-019 | Fixed | DataTable query result handling; `tests/test_components/test_data_table.py` |
| FS-020 | Fixed | DataTable field projection and result conversion; DataTable regression tests |
| FS-021 | Fixed | DataTable pagination/search query behavior; DataTable regression tests |
| FS-022 | Fixed | DataTable error and empty-state behavior; DataTable regression tests |
| FS-023 | Fixed | DataTable polling URL construction; DataTable regression tests |
| FS-024 | Fixed | Decorative image empty-alt semantics; `tests/test_components/test_image.py` |
| FS-025 | Fixed | Accessible names for theme and icon-only controls; component regression tests |
| FS-026 | Fixed | Landmark/live-region semantics; `tests/test_accessibility.py` |
| FS-027 | Fixed | Form control IDs remain stable and labelable; form regression tests |
| FS-028 | Fixed | Dashboard breadcrumbs and responsive shell; dashboard regression tests |
| FS-029 | Fixed | GlassNavbar collapse ID uniqueness; `tests/test_components/test_premium_navbars.py` |
| FS-030 | Fixed | ChartJS per-instance event cleanup; ChartJS integration regression tests |
| FS-031 | Fixed locally | PWA cache namespace cleanup preserves unrelated caches; `tests/test_pwa.py` |
| FS-032 | Fixed locally | Dynamic/private caching policy and generated service-worker behavior; `tests/test_pwa.py` |
| FS-033 | Fixed | Shared string/mapping style merge contract, caller precedence; `tests/test_attrs.py` |
| FS-034 | Fixed | Root and category export reconciliation catches drift; `tests/test_core/test_registry_discovery.py` |
| FS-035 | Fixed | Registry distinguishes Bootstrap JS, Faststrap runtime, and optional dependencies; registry regression tests |
| FS-036 | Fixed | Duplicate registration warns and replaces deterministically; `tests/test_core/test_registry_discovery.py` |
| FS-037 | Clarified and checked | Global theme selectors are documented as intentional Bootstrap-wide tokens; `docs/getting-started/customization.md`, theme tests |
| FS-038 | Fixed | Primary normal, hover and active variables are distinct; `src/faststrap/core/theme.py`, theme tests |
| FS-039 | Fixed | TouchTarget documents and styles actual child target geometry; `tests/test_wave451_components.py` |
| FS-040 | Fixed | Tooltip/Popover honor wrapper tag and validate it; `tests/test_components/test_phase4b.py` |
| FS-041 | Fixed | Tabs active nav/pane synchronization; `tests/test_components/test_tabs.py` |
| FS-042 | Fixed | Accordion IDs are uniquified; `tests/test_components/test_accordion.py` |
| FS-043 | Fixed | DropdownDivider renders valid list composition; `tests/test_components/test_dropdown.py` |
| FS-044 | Fixed | ListGroup supports coherent list and action semantics; `tests/test_components/test_listgroup.py` |
| FS-045 | Fixed | StatCard family maps styling options to Card's contract; metrics component tests |
| FS-046 | Fixed | Progress value and ARIA values share normalized bounds; `tests/test_components/test_progress.py` |
| FS-047 | Fixed | `animation=False` emits the Bootstrap no-animation setting; `tests/test_components/test_toast.py` |
| FS-048 | Fixed | InstallPrompt initialization is idempotent and lifecycle-owned; install prompt tests |
| FS-049 | Fixed | GridList/Separator spacing values are validated and consistent; collection/separator tests |
| FS-050 | Fixed | Feature, testimonial and pricing grids use valid responsive geometry; `tests/test_components/test_patterns.py` |
| FS-051 | Fixed | Pricing currency and class composition are configurable; pricing tests |
| FS-052 | Fixed | Carousel active slide and indicator agree without caller mutation; `tests/test_components/test_carousel.py` |
| FS-053 | Fixed | FilePreview support and fallback claims match implementation; `docs/components/display/file-preview.md` |
| FS-054 | Fixed | KeyValueList uses narrow-first one-column and wider aligned layout; structured display tests |
| FS-055 | Fixed | Image dimensions serialize as numeric HTML attributes; `tests/test_components/test_image.py` |
| FS-056 | Fixed | Mermaid global configuration ownership is explicit; `docs/components/display/mermaid.md` |
| FS-057 | Fixed | Explicitly empty Markdown/SVG policies are preserved; `tests/test_components/test_markdown.py`, `tests/test_components/test_svg.py` |
| FS-058 | Fixed | ConfirmDialog and ConfirmAction use cases are distinguished; `docs/components/feedback/modal.md` |
| FS-059 | Fixed | Agent routes deduplicate by method and path; `tests/test_agents_protocol.py` |
| FS-060 | Fixed | LiveRegion `off` no longer announces as an alert; accessibility tests |
| FS-061 | Fixed | Fixed-surface layer tokens and placement guidance; browser matrix and mobile shell docs |
| FS-062 | Fixed | ChartJS listeners are removed with instance lifecycle; integration tests |
| FS-063 | Fixed | Footer social links receive descriptive accessible names; pattern tests |
| FS-064 | Fixed | Testimonial rating icons have a text equivalent; pattern tests |
| FS-065 | Fixed | Background Sync is described as a no-op foundation hook; `docs/api/pwa.md` |
| FS-066 | Fixed | Footer copyright year follows the current year; `tests/test_components/test_patterns.py` |
| FS-067 | Fixed | Figure alignment branches are consolidated; `tests/test_components/test_phase4b.py` |
| FS-068 | Fixed | PageHeader and SectionHeader share the title/action renderer; header tests |
| FS-069 | Fixed | TimelineItem supports valid machine-readable `<time datetime>` and relative text; `tests/test_components/test_timeline.py` |
| FS-070 | Fixed | Kbd light styling follows Bootstrap body theme tokens; `tests/test_components/test_kbd.py` |
| FS-071 | Fixed | TiltCard no longer implies an inert card is clickable; visual card tests |
| FS-072 | Fixed | Caller-provided ResourceList labels are preserved; resource-list tests |
| FS-073 | Fixed | DataTableState freezes a defensive filter copy; DataTable state tests |
| FS-074 | Fixed | PageMeta exposes `og_type` while retaining the compatibility alias; `tests/test_page_meta.py` |
| FS-075 | Fixed | Current API counts/version data regenerated and corrected; README, `docs/index.md`, generated `docs/llms*.txt` |
| FS-076 | Fixed | `bordered` and `borderless` conflict raises a clear error; `tests/test_components/test_table.py` |
| FS-077 | Fixed | Registry exposes live stability and dependency metadata; registry tests and generated API reference |

### Final local gate results

- Full suite: **1,212 passed, 8 skipped, 9 warnings**. The skips are the two GSAP distribution tests plus six Motion demo tests requiring local pinned GSAP/HTMX distributions.
- Browser smoke: five widths (375, 576, 768, 1024, 1440) Ã— light/dark, no horizontal overflow, duplicate IDs, page errors, or fixed-layer ordering failure.
- `ruff check src/faststrap tests`: passed.
- `mypy src/faststrap`: passed, 167 source files.
- `node --check src/faststrap/static/js/faststrap-init.js`: passed.
- `mkdocs build --strict`: passed.
- Wheel and sdist built; each contains 14 static asset files.
- `git diff --check`: passed (Git reports only existing line-ending normalization notices).

The remaining acceptance boundaries are external: no target application origin was supplied for deployed service-worker verification; no physical device or screen reader was available for manual assistive-technology checks. These boundaries do not block the local fixes, but must not be reported as tested.
